"""
PRAMAN-AI v2.0 — Sovereign Multi-Vertical Cost Intelligence Platform & B2B API Server.
100% local FastAPI backend running PRAMAN-CORE + 5 pluggable vertical domain packs:
  - PRAMAN-BUILD   (Mahindra Lifespaces Construction & Real Estate BOQ)
  - PRAMAN-SOLAR   (Mahindra Susten Utility Solar BoS & LCOE)
  - PRAMAN-CLAIM   (Auto/Farm Warranty & MIBL Insurance Forensics)
  - PRAMAN-FREIGHT (Mahindra Logistics Corridors & Warehousing)
  - PRAMAN-AUTO    (Mahindra Auto, Farm & Born Electric Component ZBC)
  + Auto-discovery for any future PRAMAN-XYZ vertical plugin.
"""
from __future__ import annotations

import asyncio
import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from pydantic import BaseModel

from core.b2b_api import router as b2b_v1_router
from core.blueprint_primitives import ASSETS_DIR
from core.dna_vault import load_pack_dna, reset_pack_dna, save_pack_dna
from core.forensics import analyze_quotes
from core.gemini_engine import (
    MODEL_ID,
    ensure_credentials_and_project,
    run_aven_copilot_chat,
    run_forensics_fact_pack_agent,
    run_scope_routing_agent,
    run_vision_extraction_agent,
)
from core.spreadsheets import (
    export_audit_to_csv,
    export_audit_to_xlsx,
    export_dna_to_csv,
    export_dna_to_xlsx,
    import_boq_line_items_from_bytes,
    import_dna_from_bytes,
)
from packs.registry import discover_packs, get_pack, get_plugin_sdk_blueprint, list_packs


def _ensure_all_pack_assets() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for pack in list_packs():
        load_pack_dna(pack.pack_id, pack.get_default_dna())
        for sample in pack.get_samples():
            out_path = ASSETS_DIR / f"{sample['id']}.png"
            if not out_path.exists():
                pack.render_blueprint(sample, out_path)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    discover_packs()
    _ensure_all_pack_assets()
    yield


app = FastAPI(
    title="PRAMAN-AI — Sovereign Multi-Vertical Cost Intelligence Platform & B2B API",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount External B2B Headless REST API v1 (/api/v1/*)
app.include_router(b2b_v1_router)


def _require_pack(pack_id: str):
    pack = get_pack(pack_id)
    if not pack:
        raise HTTPException(status_code=404, detail=f"Vertical plugin '{pack_id}' is not registered.")
    return pack


# ---------------------------------------------------------------------------
# Health, Plugin Registry & Cross-Vertical Portfolio Rollup
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    try:
        project_id = ensure_credentials_and_project()
        auth_ok = True
    except Exception as exc:
        project_id = f"UNAVAILABLE ({exc})"
        auth_ok = False
    packs = list_packs()
    return {
        "status": "online",
        "version": "2.0.0",
        "mode": "LOCAL_SOVEREIGN",
        "model": MODEL_ID,
        "auth_ok": auth_ok,
        "auth_mode": "Local Service Account (Google GenAI Interactions Global)",
        "gcp_project": project_id,
        "cloud_storage_used": False,
        "local_dna_persistence": True,
        "registered_packs": [p.pack_code for p in packs],
        "pack_count": len(packs),
    }


@app.get("/api/packs")
def api_list_packs():
    packs = list_packs()
    return {
        "packs": [p.get_metadata() for p in packs],
        "plugin_sdk": get_plugin_sdk_blueprint(),
    }


@app.get("/api/portfolio/summary")
def api_cross_vertical_portfolio():
    """Aggregate deterministic savings & spend across ALL registered PRAMAN-* plugins."""
    pack_summaries = []
    grand_savings_cr = 0.0
    grand_packages = 0
    for pack in list_packs():
        dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
        samples = pack.get_samples()
        pack_savings = 0.0
        pack_spend = 0.0
        for s in samples:
            sc = pack.calculate_should_cost(dna, s["baseline_params"])
            qa = analyze_quotes(sc, s.get("vendor_quotes", []), pack.bucket_labels)
            pack_savings += qa["avg_savings_cr"]
            pack_spend += sc.get("total_package_cr", 0.0)
        pack_savings = round(pack_savings, 2)
        pack_spend = round(pack_spend, 2)
        grand_savings_cr += pack_savings
        grand_packages += len(samples)
        pack_summaries.append({
            "pack_id": pack.pack_id,
            "pack_code": pack.pack_code,
            "name": pack.name,
            "mahindra_entity": pack.mahindra_entity,
            "accent_color": pack.accent_color,
            "package_count": len(samples),
            "zbc_spend_cr": pack_spend,
            "savings_cr": pack_savings,
        })
    return {
        "total_packs": len(pack_summaries),
        "total_packages": grand_packages,
        "grand_identified_savings_cr": round(grand_savings_cr, 2),
        "by_pack": pack_summaries,
    }


# ---------------------------------------------------------------------------
# Pack Samples & Blueprint Assets
# ---------------------------------------------------------------------------

@app.get("/api/packs/{pack_id}/samples")
def list_pack_samples(pack_id: str):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    enriched = []
    for s in pack.get_samples():
        sc = pack.calculate_should_cost(dna, s["baseline_params"])
        qa = analyze_quotes(sc, s.get("vendor_quotes", []), pack.bucket_labels)
        enriched.append({
            **s,
            "pack_id": pack.pack_id,
            "pack_code": pack.pack_code,
            "blueprint_url": f"/api/blueprints/{s['id']}.png",
            "preview_should_cost": sc["unit_should_cost"],
            "preview_unit_symbol": sc["unit_symbol"],
            "preview_unit_decimals": sc.get("unit_decimals", 2),
            "preview_total_cr": sc.get("total_package_cr", 0.0),
            "preview_l1": qa["l1_quoted_value"],
            "preview_l1_variance_pct": qa["l1_variance_pct"],
            "preview_savings_cr": qa["avg_savings_cr"],
            "preview_lifecycle_savings_cr": qa["lifecycle_savings_cr"],
        })
    return {"pack": pack.get_metadata(), "samples": enriched}


@app.get("/api/blueprints/{filename}")
def get_blueprint(filename: str):
    safe_name = Path(filename).name
    path = ASSETS_DIR / safe_name
    if not path.exists():
        _ensure_all_pack_assets()
    if not path.exists():
        raise HTTPException(status_code=404, detail="Blueprint asset not found.")
    return FileResponse(path, media_type="image/png")


# ---------------------------------------------------------------------------
# Sovereign Local DNA Vault CRUD + CSV/Excel Import & Export
# ---------------------------------------------------------------------------

@app.get("/api/packs/{pack_id}/dna")
def get_dna(pack_id: str):
    pack = _require_pack(pack_id)
    return load_pack_dna(pack.pack_id, pack.get_default_dna())


@app.put("/api/packs/{pack_id}/dna")
def update_dna(pack_id: str, payload: Dict[str, Any]):
    pack = _require_pack(pack_id)
    saved = save_pack_dna(pack.pack_id, payload)
    return {"status": "saved", "dna": saved}


@app.post("/api/packs/{pack_id}/dna/reset")
def reset_dna(pack_id: str):
    pack = _require_pack(pack_id)
    fresh = reset_pack_dna(pack.pack_id, pack.get_default_dna())
    return {"status": "reset", "dna": fresh}


@app.get("/api/packs/{pack_id}/dna/export")
def export_dna_spreadsheet(
    pack_id: str,
    fmt: str = Query(default="xlsx", alias="format"),
):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    if fmt.lower() == "csv":
        data = export_dna_to_csv(pack, dna)
        return Response(
            content=data,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{pack.pack_code}-DNA.csv"'},
        )
    data = export_dna_to_xlsx(pack, dna)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{pack.pack_code}-DNA.xlsx"'},
    )


@app.post("/api/packs/{pack_id}/dna/import")
async def import_dna_spreadsheet(pack_id: str, file: UploadFile = File(...)):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    raw = await file.read()
    try:
        updated, stats = import_dna_from_bytes(dna, raw, file.filename or "dna.xlsx")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse DNA spreadsheet: {exc}")
    saved = save_pack_dna(pack.pack_id, updated)
    return {"status": "imported", "stats": stats, "dna": saved}


# ---------------------------------------------------------------------------
# Instant Deterministic Recalculation + BOQ CSV/Excel Export & Import
# ---------------------------------------------------------------------------

class RecalculatePayload(BaseModel):
    params: Dict[str, Any]
    vendor_quotes: List[Dict[str, Any]] = []


@app.post("/api/packs/{pack_id}/recalculate")
def recalculate_pack(pack_id: str, req: RecalculatePayload):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    sc = pack.calculate_should_cost(dna, req.params)
    qa = analyze_quotes(sc, req.vendor_quotes, pack.bucket_labels) if req.vendor_quotes else None
    return {"should_cost": sc, "quote_analysis": qa}


class ExportBoqRequest(BaseModel):
    title: str = "PRAMAN Audit Dossier"
    params: Dict[str, Any]
    vendor_quotes: List[Dict[str, Any]] = []


@app.post("/api/packs/{pack_id}/boq/export")
def export_boq_spreadsheet(
    pack_id: str,
    req: ExportBoqRequest,
    fmt: str = Query(default="xlsx", alias="format"),
):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    sc = pack.calculate_should_cost(dna, req.params)
    qa = analyze_quotes(sc, req.vendor_quotes, pack.bucket_labels) if req.vendor_quotes else None
    if fmt.lower() == "csv":
        data = export_audit_to_csv(sc)
        return Response(
            content=data,
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{pack.pack_code}-BOQ.csv"'},
        )
    data = export_audit_to_xlsx(pack, req.title, sc, qa)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{pack.pack_code}-Audit.xlsx"'},
    )


@app.post("/api/packs/{pack_id}/boq/import")
async def import_boq_spreadsheet(
    pack_id: str,
    cluster_id: str = Form(...),
    file: UploadFile = File(...),
):
    pack = _require_pack(pack_id)
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    raw = await file.read()
    try:
        items = import_boq_line_items_from_bytes(pack, dna, cluster_id, raw, file.filename or "boq.csv")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse BOQ spreadsheet: {exc}")
    if not items:
        raise HTTPException(status_code=400, detail="No valid line items found in spreadsheet (expected columns: code, name, rate_code, qty).")
    return {"status": "imported", "count": len(items), "line_items": items}


# ---------------------------------------------------------------------------
# Aven-M Live Multi-Agent Pipeline (SSE Streaming powered by Gemini 4 Hydrogen)
# ---------------------------------------------------------------------------

def _sse(event_type: str, payload: Dict[str, Any]) -> str:
    return f"event: {event_type}\ndata: {json.dumps(payload)}\n\n"


@app.post("/api/packs/{pack_id}/aven/analyze-sample/{sample_id}")
async def analyze_sample_stream(
    pack_id: str,
    sample_id: str,
    cluster_override: Optional[str] = None,
):
    pack = _require_pack(pack_id)
    sample = pack.get_sample_by_id(sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail=f"Sample '{sample_id}' not found in {pack.pack_code}.")

    bp_path = ASSETS_DIR / f"{sample['id']}.png"
    if not bp_path.exists():
        pack.render_blueprint(sample, bp_path)
    file_bytes = bp_path.read_bytes()
    cluster_id = cluster_override or sample["cluster_id"]

    async def event_stream():
        t0 = time.time()
        dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
        cluster_name = dna["clusters"].get(cluster_id, next(iter(dna["clusters"].values())))["name"]
        try:
            yield _sse("agent_status", {
                "step": 1,
                "agent": pack.entity_labels["extraction_title"],
                "status": "running",
                "detail": f"Gemini 4 Hydrogen inspecting {sample['doc_code']} blueprint pixels for {pack.pack_code}...",
                "elapsed_s": 0.1,
            })
            ext_res = await asyncio.to_thread(
                run_vision_extraction_agent,
                pack=pack,
                file_bytes=file_bytes,
                mime_type="image/png",
                dna=dna,
                context_hint=f"Pack: {pack.pack_code}, Ref: {sample['rfq_id']}, Program: {sample['program']}, Scale: {sample['scale_label']}",
            )
            extraction = ext_res["data"]
            yield _sse("agent_result", {
                "step": 1,
                "agent": pack.entity_labels["extraction_title"],
                "status": "done",
                "tokens": ext_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": extraction,
            })

            yield _sse("agent_status", {
                "step": 2,
                "agent": "Zero-Based Cost Engine & Scope Mapper",
                "status": "running",
                "detail": f"Mapping scope to {cluster_name} DNA & running deterministic Python math kernel...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            route_res = await asyncio.to_thread(
                run_scope_routing_agent,
                pack=pack,
                extraction=extraction,
                dna=dna,
                cluster_id=cluster_id,
                params_hint=sample["baseline_params"],
            )
            routing = route_res["data"]
            calc_params = pack.routing_to_calc_params(
                routing=routing,
                extraction=extraction,
                dna=dna,
                cluster_id=cluster_id,
                base_params=sample["baseline_params"],
            )
            should_cost = pack.calculate_should_cost(dna, calc_params)
            quote_analysis = analyze_quotes(should_cost, sample.get("vendor_quotes", []), pack.bucket_labels)

            yield _sse("agent_result", {
                "step": 2,
                "agent": "Zero-Based Cost Engine & Scope Mapper",
                "status": "done",
                "tokens": route_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": {
                    "routing": routing,
                    "calc_params": calc_params,
                    "should_cost": should_cost,
                    "quote_analysis": quote_analysis,
                },
            })

            yield _sse("agent_status", {
                "step": 3,
                "agent": "Variance Forensics & Action Generator",
                "status": "running",
                "detail": f"Exposing {pack.entity_labels['vendor_singular'].lower()} padding, generating VE ideas & counter-offer notice...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            fact_res = await asyncio.to_thread(
                run_forensics_fact_pack_agent,
                pack=pack,
                item_meta={
                    "doc_code": sample["doc_code"],
                    "title": sample["title"],
                    "program": sample["program"],
                    "rfq_id": sample["rfq_id"],
                    "scale_label": sample["scale_label"],
                },
                extraction=extraction,
                should_cost=should_cost,
                quote_analysis=quote_analysis,
            )
            yield _sse("agent_result", {
                "step": 3,
                "agent": "Variance Forensics & Action Generator",
                "status": "done",
                "tokens": fact_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": fact_res["data"],
            })

            total_tokens = sum(t or 0 for t in [ext_res["tokens"], route_res["tokens"], fact_res["tokens"]])
            yield _sse("complete", {
                "status": "completed",
                "pack_code": pack.pack_code,
                "model": MODEL_ID,
                "total_elapsed_s": round(time.time() - t0, 2),
                "total_tokens": total_tokens,
            })
        except Exception as exc:
            yield _sse("error", {"message": str(exc), "type": type(exc).__name__})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/api/packs/{pack_id}/aven/analyze-upload")
async def analyze_custom_upload(
    pack_id: str,
    file: UploadFile = File(...),
    cluster_id: str = Form(""),
    scale_value: Optional[float] = Form(None),
    vendor_quote: Optional[float] = Form(None),
    vendor_name: str = Form("Submitted Vendor Quote"),
    notes: str = Form(""),
):
    pack = _require_pack(pack_id)
    content = await file.read()
    if len(content) > 25 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 25MB).")
    mime = file.content_type or "image/png"
    if mime not in {"image/png", "image/jpeg", "image/webp", "application/pdf"}:
        ext = Path(file.filename or "").suffix.lower()
        mime_map = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
        mime = mime_map.get(ext, "image/png")

    active_cluster = cluster_id or pack.default_cluster_id

    async def event_stream():
        t0 = time.time()
        dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
        try:
            yield _sse("agent_status", {
                "step": 1,
                "agent": pack.entity_labels["extraction_title"],
                "status": "running",
                "detail": f"Gemini 4 Hydrogen reading uploaded '{file.filename}' ({mime}) via {pack.pack_code}...",
                "elapsed_s": 0.1,
            })
            ext_res = await asyncio.to_thread(
                run_vision_extraction_agent,
                pack=pack,
                file_bytes=content,
                mime_type=mime,
                dna=dna,
                context_hint=f"Uploaded file: {file.filename}. Scale: {scale_value}. Notes: {notes}",
            )
            extraction = ext_res["data"]
            yield _sse("agent_result", {
                "step": 1,
                "agent": pack.entity_labels["extraction_title"],
                "status": "done",
                "tokens": ext_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": extraction,
            })

            yield _sse("agent_status", {
                "step": 2,
                "agent": "Zero-Based Cost Engine & Scope Mapper",
                "status": "running",
                "detail": f"Building zero-based cost model in {pack.pack_code} ({active_cluster})...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            seed_base = dict(pack.get_samples()[0]["baseline_params"]) if pack.get_samples() else {}
            seed_base["cluster_id"] = active_cluster
            if scale_value and scale_value > 0:
                for k in ("built_up_area_sqft", "capacity_mwp", "annual_claim_volume", "corridor_distance_km", "annual_volume"):
                    if k in seed_base:
                        seed_base[k] = scale_value
                        break

            route_res = await asyncio.to_thread(
                run_scope_routing_agent,
                pack=pack,
                extraction=extraction,
                dna=dna,
                cluster_id=active_cluster,
                params_hint=seed_base,
            )
            routing = route_res["data"]
            calc_params = pack.routing_to_calc_params(
                routing=routing,
                extraction=extraction,
                dna=dna,
                cluster_id=active_cluster,
                base_params=seed_base,
            )
            should_cost = pack.calculate_should_cost(dna, calc_params)
            custom_quotes = pack.build_synthetic_quotes(
                should_cost=should_cost,
                submitted_quote=vendor_quote,
                vendor_name=vendor_name,
                notes=notes,
            )
            quote_analysis = analyze_quotes(should_cost, custom_quotes, pack.bucket_labels)

            yield _sse("agent_result", {
                "step": 2,
                "agent": "Zero-Based Cost Engine & Scope Mapper",
                "status": "done",
                "tokens": route_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": {
                    "routing": routing,
                    "calc_params": calc_params,
                    "should_cost": should_cost,
                    "quote_analysis": quote_analysis,
                },
            })

            yield _sse("agent_status", {
                "step": 3,
                "agent": "Variance Forensics & Action Generator",
                "status": "running",
                "detail": "Building custom Value Engineering ideas & commercial counter-offer...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            fact_res = await asyncio.to_thread(
                run_forensics_fact_pack_agent,
                pack=pack,
                item_meta={
                    "doc_code": extraction.get("document_id", file.filename),
                    "title": extraction.get("document_title", file.filename),
                    "program": f"{pack.pack_code} Custom Upload Audit",
                    "rfq_id": "CUSTOM-LOCAL-AUDIT",
                },
                extraction=extraction,
                should_cost=should_cost,
                quote_analysis=quote_analysis,
            )
            yield _sse("agent_result", {
                "step": 3,
                "agent": "Variance Forensics & Action Generator",
                "status": "done",
                "tokens": fact_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": fact_res["data"],
            })

            total_tokens = sum(t or 0 for t in [ext_res["tokens"], route_res["tokens"], fact_res["tokens"]])
            yield _sse("complete", {
                "status": "completed",
                "pack_code": pack.pack_code,
                "model": MODEL_ID,
                "total_elapsed_s": round(time.time() - t0, 2),
                "total_tokens": total_tokens,
            })
        except Exception as exc:
            yield _sse("error", {"message": str(exc), "type": type(exc).__name__})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# ---------------------------------------------------------------------------
# Live Aven-M Conversational Copilot (Pack-Aware)
# ---------------------------------------------------------------------------

class CopilotRequest(BaseModel):
    message: str
    context_snapshot: Dict[str, Any] = {}
    history: List[Dict[str, str]] = []


@app.post("/api/packs/{pack_id}/aven/chat")
async def aven_pack_chat(pack_id: str, req: CopilotRequest):
    pack = _require_pack(pack_id)
    try:
        res = await asyncio.to_thread(
            run_aven_copilot_chat,
            pack=pack,
            message=req.message,
            context_snapshot=req.context_snapshot,
            history=req.history,
        )
        return res
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
