"""
Mahindra PRAMAN-AI — Sovereign Local AI Should-Costing & RFQ Execution Server.
100% local FastAPI backend + live SSE streaming of Aven-M multi-agent execution powered by Gemini 4 Hydrogen.
"""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from blueprint_generator import ASSETS_DIR, ensure_all_blueprints
from company_dna import (
    analyze_supplier_quotes,
    calculate_should_cost,
    load_company_dna,
    reset_company_dna,
    save_company_dna,
)
from gemini_agents import (
    MODEL_ID,
    _ensure_credentials_and_project,
    run_aven_copilot_chat,
    run_drawing_extraction_agent,
    run_negotiation_fact_pack_agent,
    run_process_routing_agent,
)
from sample_parts import SAMPLE_PARTS, get_part_by_id

app = FastAPI(
    title="Mahindra PRAMAN-AI — Sovereign ZBC & RFQ Execution Engine",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    load_company_dna()
    ensure_all_blueprints(SAMPLE_PARTS)


# ---------------------------------------------------------------------------
# Health & System Status
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    project_id = _ensure_credentials_and_project()
    return {
        "status": "online",
        "mode": "LOCAL_SOVEREIGN",
        "model": MODEL_ID,
        "auth_mode": "Local Service Account (Vertex / Gemini Platform Global)",
        "gcp_project": project_id,
        "cloud_storage_used": False,
        "local_dna_persistence": True,
    }


# ---------------------------------------------------------------------------
# Mahindra Benchmark Parts & Blueprint Assets
# ---------------------------------------------------------------------------

@app.get("/api/parts")
def list_parts():
    dna = load_company_dna()
    enriched = []
    for p in SAMPLE_PARTS:
        seed = p["baseline_seed"]
        sc = calculate_should_cost(
            dna=dna,
            cluster_id=p["cluster_id"],
            material_code=p["material_code"],
            net_weight_kg=seed["net_weight_kg"],
            scrap_pct=seed["scrap_pct"],
            operations=seed["operations"],
            bought_out_components=seed.get("bought_out_components", []),
            tooling_cost_inr=seed["tooling_cost_inr"],
            annual_volume=p["annual_volume"],
            program_years=p["program_years"],
            batch_size=p["batch_size"],
            rejection_pct=seed["rejection_pct"],
        )
        qa = analyze_supplier_quotes(sc, p["supplier_quotes"])
        enriched.append({
            **p,
            "blueprint_url": f"/api/blueprints/{p['id']}.png",
            "preview_should_cost_inr": sc["cost_buckets"]["should_cost_total_inr"],
            "preview_l1_inr": qa["l1_quoted_inr"],
            "preview_savings_cr": qa["avg_annual_savings_cr"],
        })
    return {"parts": enriched}


@app.get("/api/blueprints/{filename}")
def get_blueprint(filename: str):
    safe_name = Path(filename).name
    path = ASSETS_DIR / safe_name
    if not path.exists():
        ensure_all_blueprints(SAMPLE_PARTS)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Blueprint not found")
    return FileResponse(path, media_type="image/png")


# ---------------------------------------------------------------------------
# Company DNA Vault (100% Local JSON Persistence + Reset)
# ---------------------------------------------------------------------------

@app.get("/api/dna")
def get_dna():
    return load_company_dna()


@app.put("/api/dna")
def update_dna(payload: Dict[str, Any]):
    saved = save_company_dna(payload)
    return {"status": "saved", "dna": saved}


@app.post("/api/dna/reset")
def reset_dna_endpoint():
    return {"status": "reset", "dna": reset_company_dna()}


# ---------------------------------------------------------------------------
# Instant Deterministic What-If Recalculation
# ---------------------------------------------------------------------------

class RecalculateRequest(BaseModel):
    cluster_id: str
    material_code: str
    net_weight_kg: float
    scrap_pct: float
    operations: List[Dict[str, Any]]
    bought_out_components: List[Dict[str, Any]] = []
    tooling_cost_inr: float = 0.0
    annual_volume: int = 60000
    program_years: int = 5
    batch_size: int = 2500
    rejection_pct: float = 1.5
    material_rate_override: Optional[float] = None
    margin_pct_override: Optional[float] = None
    overhead_pct_override: Optional[float] = None
    sga_pct_override: Optional[float] = None
    oee_pct_override: Optional[float] = None
    supplier_quotes: List[Dict[str, Any]] = []


@app.post("/api/recalculate")
def recalculate_zbc(req: RecalculateRequest):
    dna = load_company_dna()
    sc = calculate_should_cost(
        dna=dna,
        cluster_id=req.cluster_id,
        material_code=req.material_code,
        net_weight_kg=req.net_weight_kg,
        scrap_pct=req.scrap_pct,
        operations=req.operations,
        bought_out_components=req.bought_out_components,
        tooling_cost_inr=req.tooling_cost_inr,
        annual_volume=req.annual_volume,
        program_years=req.program_years,
        batch_size=req.batch_size,
        rejection_pct=req.rejection_pct,
        material_rate_override=req.material_rate_override,
        margin_pct_override=req.margin_pct_override,
        overhead_pct_override=req.overhead_pct_override,
        sga_pct_override=req.sga_pct_override,
        oee_pct_override=req.oee_pct_override,
    )
    qa = analyze_supplier_quotes(sc, req.supplier_quotes) if req.supplier_quotes else None
    return {"should_cost": sc, "quote_analysis": qa}


# ---------------------------------------------------------------------------
# Aven-M Live Multi-Agent Pipeline (SSE Streaming!)
# ---------------------------------------------------------------------------

def _sse(event_type: str, payload: Dict[str, Any]) -> str:
    return f"event: {event_type}\ndata: {json.dumps(payload)}\n\n"


@app.post("/api/aven/analyze-sample/{part_id}")
async def analyze_sample_stream(part_id: str, cluster_override: Optional[str] = None):
    part = get_part_by_id(part_id)
    if not part:
        raise HTTPException(status_code=404, detail="Sample part not found")

    bp_path = ASSETS_DIR / f"{part['id']}.png"
    if not bp_path.exists():
        ensure_all_blueprints(SAMPLE_PARTS)
    file_bytes = bp_path.read_bytes()
    cluster_id = cluster_override or part["cluster_id"]

    async def event_stream():
        t0 = time.time()
        dna = load_company_dna()
        try:
            yield _sse("agent_status", {
                "step": 1,
                "agent": "Drawing & GD&T Vision Agent",
                "status": "running",
                "detail": f"Gemini 4 Hydrogen inspecting {part['part_number']} ISO CAD blueprint pixels...",
                "elapsed_s": 0.1,
            })
            ext_res = await asyncio.to_thread(
                run_drawing_extraction_agent,
                file_bytes=file_bytes,
                mime_type="image/png",
                part_context_hint=f"RFQ: {part['rfq_id']}, Program: {part['vehicle_program']}, Annual Volume: {part['annual_volume']}",
                dna=dna,
            )
            extraction = ext_res["data"]
            yield _sse("agent_result", {
                "step": 1,
                "agent": "Drawing & GD&T Vision Agent",
                "status": "done",
                "tokens": ext_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": extraction,
            })

            yield _sse("agent_status", {
                "step": 2,
                "agent": "Process Routing & ZBC Engine",
                "status": "running",
                "detail": f"Designing optimal operation routing against {dna['clusters'][cluster_id]['name']} Company DNA...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            route_res = await asyncio.to_thread(
                run_process_routing_agent,
                extraction=extraction,
                dna=dna,
                cluster_id=cluster_id,
                annual_volume=part["annual_volume"],
                seed_hint=part["baseline_seed"],
            )
            routing = route_res["data"]

            # Deterministic Python ZBC calculation (zero math hallucination!)
            mat_code = extraction.get("recommended_material_code") or part["material_code"]
            if mat_code not in dna["materials"]:
                mat_code = part["material_code"]

            should_cost = calculate_should_cost(
                dna=dna,
                cluster_id=cluster_id,
                material_code=mat_code,
                net_weight_kg=float(extraction.get("estimated_net_weight_kg") or part["target_weight_kg"]),
                scrap_pct=float(routing["recommended_scrap_pct"]),
                operations=routing["operations"],
                bought_out_components=routing.get("bought_out_components", []),
                tooling_cost_inr=float(routing["recommended_tooling_cost_inr"]),
                annual_volume=part["annual_volume"],
                program_years=part["program_years"],
                batch_size=part["batch_size"],
                rejection_pct=float(routing["recommended_rejection_pct"]),
            )
            quote_analysis = analyze_supplier_quotes(should_cost, part["supplier_quotes"])

            yield _sse("agent_result", {
                "step": 2,
                "agent": "Process Routing & ZBC Engine",
                "status": "done",
                "tokens": route_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": {
                    "routing": routing,
                    "should_cost": should_cost,
                    "quote_analysis": quote_analysis,
                },
            })

            yield _sse("agent_status", {
                "step": 3,
                "agent": "Quote Forensics & VAVE Advisor",
                "status": "running",
                "detail": "Exposing Tier-1 quote padding, computing ₹ Cr savings & generating negotiation fact pack...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            fact_res = await asyncio.to_thread(
                run_negotiation_fact_pack_agent,
                part_meta={
                    "part_number": part["part_number"],
                    "part_name": part["part_name"],
                    "vehicle_program": part["vehicle_program"],
                    "rfq_id": part["rfq_id"],
                    "annual_volume": part["annual_volume"],
                },
                extraction=extraction,
                should_cost=should_cost,
                quote_analysis=quote_analysis,
            )
            yield _sse("agent_result", {
                "step": 3,
                "agent": "Quote Forensics & VAVE Advisor",
                "status": "done",
                "tokens": fact_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": fact_res["data"],
            })

            total_tokens = sum(t or 0 for t in [ext_res["tokens"], route_res["tokens"], fact_res["tokens"]])
            yield _sse("complete", {
                "status": "completed",
                "model": MODEL_ID,
                "total_elapsed_s": round(time.time() - t0, 2),
                "total_tokens": total_tokens,
            })
        except Exception as e:
            yield _sse("error", {"message": str(e), "type": type(e).__name__})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/api/aven/analyze-upload")
async def analyze_custom_upload(
    file: UploadFile = File(...),
    cluster_id: str = Form("chakan_pune"),
    annual_volume: int = Form(60000),
    program_years: int = Form(5),
    supplier_quote_inr: Optional[float] = Form(None),
    supplier_name: str = Form("Custom Tier-1 Supplier Quote"),
    notes: str = Form(""),
):
    """Upload ANY real 2D engineering drawing PNG/JPG/WEBP or PDF and run the full Gemini 4 Hydrogen ZBC pipeline!"""
    content = await file.read()
    if len(content) > 25 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 25MB)")
    mime = file.content_type or "image/png"
    if mime not in {"image/png", "image/jpeg", "image/webp", "application/pdf"}:
        # Fallback guess by extension
        ext = Path(file.filename or "").suffix.lower()
        mime_map = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
        mime = mime_map.get(ext, "image/png")

    async def event_stream():
        t0 = time.time()
        dna = load_company_dna()
        try:
            yield _sse("agent_status", {
                "step": 1,
                "agent": "Drawing & GD&T Vision Agent",
                "status": "running",
                "detail": f"Gemini 4 Hydrogen reading uploaded file '{file.filename}' ({mime})...",
                "elapsed_s": 0.1,
            })
            ext_res = await asyncio.to_thread(
                run_drawing_extraction_agent,
                file_bytes=content,
                mime_type=mime,
                part_context_hint=f"Uploaded file: {file.filename}. Annual Vol: {annual_volume}. User Notes: {notes}",
                dna=dna,
            )
            extraction = ext_res["data"]
            yield _sse("agent_result", {
                "step": 1,
                "agent": "Drawing & GD&T Vision Agent",
                "status": "done",
                "tokens": ext_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": extraction,
            })

            yield _sse("agent_status", {
                "step": 2,
                "agent": "Process Routing & ZBC Engine",
                "status": "running",
                "detail": f"Synthesizing zero-based process routing in {dna['clusters'].get(cluster_id, dna['clusters']['chakan_pune'])['name']}...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            route_res = await asyncio.to_thread(
                run_process_routing_agent,
                extraction=extraction,
                dna=dna,
                cluster_id=cluster_id,
                annual_volume=annual_volume,
                seed_hint=None,
            )
            routing = route_res["data"]
            mat_code = extraction.get("recommended_material_code", "ADC12")
            if mat_code not in dna["materials"]:
                mat_code = "ADC12"

            should_cost = calculate_should_cost(
                dna=dna,
                cluster_id=cluster_id,
                material_code=mat_code,
                net_weight_kg=max(0.05, float(extraction.get("estimated_net_weight_kg") or 1.2)),
                scrap_pct=float(routing["recommended_scrap_pct"]),
                operations=routing["operations"],
                bought_out_components=routing.get("bought_out_components", []),
                tooling_cost_inr=float(routing["recommended_tooling_cost_inr"]),
                annual_volume=annual_volume,
                program_years=program_years,
                batch_size=max(500, annual_volume // 24),
                rejection_pct=float(routing["recommended_rejection_pct"]),
            )

            # Build synthetic comparison quote if user entered a supplier quote (or auto-benchmark +18% quote)
            sc_tot = should_cost["cost_buckets"]["should_cost_total_inr"]
            q_val = float(supplier_quote_inr) if supplier_quote_inr and supplier_quote_inr > 0 else round(sc_tot * 1.18, 2)
            ratio = q_val / max(1.0, sc_tot)
            b = should_cost["cost_buckets"]
            custom_quotes = [
                {
                    "supplier_id": "CUSTOM-01",
                    "supplier_name": supplier_name or "Submitted Tier-1 Quote",
                    "location": "India Domestic",
                    "lead_time_weeks": 12,
                    "quoted_total_inr": round(q_val, 2),
                    "material_and_bop_inr": round((b["net_material_inr"] + b["bought_out_parts_inr"]) * (1 + (ratio - 1) * 0.7), 2),
                    "conversion_and_oh_inr": round((b["conversion_inr"] + b["rejection_inr"] + b["overhead_inr"]) * (1 + (ratio - 1) * 1.35), 2),
                    "tooling_amort_inr": round(b["tooling_amort_inr"] * max(1.0, ratio), 2),
                    "commercial_margin_pkg_inr": round(q_val - (
                        round((b["net_material_inr"] + b["bought_out_parts_inr"]) * (1 + (ratio - 1) * 0.7), 2)
                        + round((b["conversion_inr"] + b["rejection_inr"] + b["overhead_inr"]) * (1 + (ratio - 1) * 1.35), 2)
                        + round(b["tooling_amort_inr"] * max(1.0, ratio), 2)
                    ), 2),
                    "supplier_notes": notes or "User-submitted quote benchmarked against Mahindra ZBC.",
                }
            ]
            quote_analysis = analyze_supplier_quotes(should_cost, custom_quotes)

            yield _sse("agent_result", {
                "step": 2,
                "agent": "Process Routing & ZBC Engine",
                "status": "done",
                "tokens": route_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": {
                    "routing": routing,
                    "should_cost": should_cost,
                    "quote_analysis": quote_analysis,
                },
            })

            yield _sse("agent_status", {
                "step": 3,
                "agent": "Quote Forensics & VAVE Advisor",
                "status": "running",
                "detail": "Building custom VAVE tear-down ideas & negotiation playbook...",
                "elapsed_s": round(time.time() - t0, 2),
            })
            fact_res = await asyncio.to_thread(
                run_negotiation_fact_pack_agent,
                part_meta={
                    "part_number": extraction.get("part_number", file.filename),
                    "part_name": extraction.get("part_name", "Custom Uploaded Drawing"),
                    "vehicle_program": "Mahindra Custom RFQ",
                    "rfq_id": "RFQ-CUSTOM-LOCAL",
                    "annual_volume": annual_volume,
                },
                extraction=extraction,
                should_cost=should_cost,
                quote_analysis=quote_analysis,
            )
            yield _sse("agent_result", {
                "step": 3,
                "agent": "Quote Forensics & VAVE Advisor",
                "status": "done",
                "tokens": fact_res["tokens"],
                "elapsed_s": round(time.time() - t0, 2),
                "data": fact_res["data"],
            })

            total_tokens = sum(t or 0 for t in [ext_res["tokens"], route_res["tokens"], fact_res["tokens"]])
            yield _sse("complete", {
                "status": "completed",
                "model": MODEL_ID,
                "total_elapsed_s": round(time.time() - t0, 2),
                "total_tokens": total_tokens,
            })
        except Exception as e:
            yield _sse("error", {"message": str(e), "type": type(e).__name__})

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# ---------------------------------------------------------------------------
# Aven-M Live Negotiation Copilot Chat
# ---------------------------------------------------------------------------

class CopilotRequest(BaseModel):
    message: str
    context_snapshot: Dict[str, Any] = {}
    history: List[Dict[str, str]] = []


@app.post("/api/aven/chat")
async def aven_chat(req: CopilotRequest):
    try:
        res = await asyncio.to_thread(
            run_aven_copilot_chat,
            message=req.message,
            context_snapshot=req.context_snapshot,
            history=req.history,
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
