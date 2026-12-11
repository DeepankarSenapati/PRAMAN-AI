"""
PRAMAN-CORE External B2B SaaS & Headless REST API v1 (/api/v1/*).
Supports:
- Multi-tenant local API key simulation (isolated sovereign DNA vaults per customer)
- Headless POST /api/v1/audit & POST /api/v1/recalculate for SAP / Procore / Oracle / Guidewire
- Deterministic webhook event payload generation & local audit execution log
- Plugin Registry & Future PRAMAN-XYZ SDK introspection
"""
from __future__ import annotations

import json
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from core.dna_vault import DATA_DIR, load_pack_dna
from core.forensics import analyze_quotes
from core.gemini_engine import MODEL_ID, run_forensics_fact_pack_agent
from packs.registry import get_pack, get_plugin_sdk_blueprint, list_packs

TENANTS_FILE = DATA_DIR / "b2b_tenants.json"

DEFAULT_TENANTS_STATE: Dict[str, Any] = {
    "keys": [
        {
            "api_key": "pk_praman_mldl_lifespaces_local",
            "tenant_id": "mahindra_default",
            "tenant_name": "Mahindra Group Internal (Lifespaces / Susten / MLL / Auto)",
            "plan": "Sovereign Enterprise Internal",
            "erp_connector": "SAP S/4HANA + Procore",
            "allowed_packs": ["build", "solar", "claim", "freight", "auto"],
            "calls_count": 14,
            "created_at": "2026-12-01T09:00:00Z",
        },
        {
            "api_key": "pk_praman_b2b_external_sandbox",
            "tenant_id": "ext_developer_demo",
            "tenant_name": "External B2B SaaS Prospect (Isolated Tenant Vault)",
            "plan": "B2B Headless API — Usage Metered (₹250/audit)",
            "erp_connector": "Oracle Primavera / Guidewire / REST Webhook",
            "allowed_packs": ["build", "solar", "claim", "freight", "auto"],
            "calls_count": 3,
            "created_at": "2026-12-10T11:30:00Z",
        },
    ],
    "audit_logs": [],
}


def _load_tenants_state() -> Dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not TENANTS_FILE.exists():
        _save_tenants_state(DEFAULT_TENANTS_STATE)
        return json.loads(json.dumps(DEFAULT_TENANTS_STATE))
    with open(TENANTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_tenants_state(state: Dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(TENANTS_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def _resolve_tenant(api_key: Optional[str]) -> Dict[str, Any]:
    state = _load_tenants_state()
    if not api_key:
        return state["keys"][0]
    for k in state["keys"]:
        if k["api_key"] == api_key:
            return k
    raise HTTPException(status_code=401, detail="Invalid X-PRAMAN-API-Key. Generate or copy a valid local tenant key in the B2B API Console.")


router = APIRouter(prefix="/api/v1", tags=["B2B Headless API v1"])


class CreateKeyRequest(BaseModel):
    tenant_name: str = Field(min_length=2)
    erp_connector: str = "SAP S/4HANA / REST Webhook"
    allowed_packs: List[str] = Field(default_factory=lambda: ["build", "solar", "claim", "freight", "auto"])


class HeadlessAuditRequest(BaseModel):
    pack_id: str = "build"
    cluster_id: Optional[str] = None
    sample_id: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    vendor_quotes: Optional[List[Dict[str, Any]]] = None
    run_ai_forensics: bool = False
    webhook_url: Optional[str] = "https://erp.customer-enterprise.in/webhooks/praman-audit"


class HeadlessRecalcRequest(BaseModel):
    pack_id: str
    params: Dict[str, Any]
    vendor_quotes: List[Dict[str, Any]] = Field(default_factory=list)


@router.get("/packs")
def v1_list_packs():
    packs = list_packs()
    return {
        "api_version": "v1",
        "runtime": "LOCAL_SOVEREIGN",
        "total_plugins": len(packs),
        "packs": [p.get_metadata() for p in packs],
        "plugin_sdk": get_plugin_sdk_blueprint(),
    }


@router.get("/packs/{pack_id}/schema")
def v1_pack_schema(pack_id: str):
    pack = get_pack(pack_id)
    if not pack:
        raise HTTPException(status_code=404, detail=f"Vertical pack '{pack_id}' not registered.")
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna())
    return {
        "pack": pack.get_metadata(),
        "clusters": list(dna["clusters"].keys()),
        "indices": list(dna["indices"].keys()),
        "sample_request": pack.get_api_sample_payload(),
        "endpoint": "POST /api/v1/audit",
        "auth_header": "X-PRAMAN-API-Key: pk_praman_mldl_lifespaces_local",
    }


@router.get("/keys")
def v1_list_keys():
    state = _load_tenants_state()
    return {"keys": state["keys"], "recent_audits_count": len(state.get("audit_logs", []))}


@router.post("/keys")
def v1_create_key(req: CreateKeyRequest):
    state = _load_tenants_state()
    slug = "".join(c if c.isalnum() else "_" for c in req.tenant_name.lower())[:20].strip("_") or "tenant"
    new_key = {
        "api_key": f"pk_praman_{slug}_{secrets.token_hex(4)}",
        "tenant_id": f"{slug}_{secrets.token_hex(2)}",
        "tenant_name": req.tenant_name,
        "plan": "B2B Sovereign Multi-Tenant Sandbox",
        "erp_connector": req.erp_connector,
        "allowed_packs": req.allowed_packs,
        "calls_count": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    state["keys"].append(new_key)
    _save_tenants_state(state)
    return {"status": "created", "key": new_key}


@router.get("/audit-logs")
def v1_audit_logs():
    state = _load_tenants_state()
    return {"audit_logs": state.get("audit_logs", [])[:25]}


@router.post("/recalculate")
def v1_recalculate(
    req: HeadlessRecalcRequest,
    x_praman_api_key: Optional[str] = Header(default=None),
):
    tenant = _resolve_tenant(x_praman_api_key)
    pack = get_pack(req.pack_id)
    if not pack:
        raise HTTPException(status_code=404, detail=f"Pack '{req.pack_id}' not found.")
    dna = load_pack_dna(pack.pack_id, pack.get_default_dna(), tenant_id=tenant["tenant_id"])
    sc = pack.calculate_should_cost(dna, req.params)
    qa = analyze_quotes(sc, req.vendor_quotes, pack.bucket_labels) if req.vendor_quotes else None
    return {
        "api_version": "v1",
        "tenant_id": tenant["tenant_id"],
        "pack_code": pack.pack_code,
        "should_cost": sc,
        "quote_analysis": qa,
    }


@router.post("/audit")
def v1_headless_audit(
    req: HeadlessAuditRequest,
    x_praman_api_key: Optional[str] = Header(default=None),
):
    """
    Headless B2B Cost-Intelligence & Commercial Forensics API.
    Runs 100% deterministic Python math kernel against tenant-isolated DNA vault,
    optionally invokes Gemini 4 Hydrogen forensics, and produces an ERP-ready webhook payload.
    """
    t0 = time.perf_counter()
    tenant = _resolve_tenant(x_praman_api_key)
    pack = get_pack(req.pack_id)
    if not pack:
        raise HTTPException(status_code=404, detail=f"Pack '{req.pack_id}' not registered.")
    if pack.pack_id not in tenant.get("allowed_packs", []):
        raise HTTPException(status_code=403, detail=f"Tenant '{tenant['tenant_name']}' is not licensed for {pack.pack_code}.")

    dna = load_pack_dna(pack.pack_id, pack.get_default_dna(), tenant_id=tenant["tenant_id"])

    sample = pack.get_sample_by_id(req.sample_id) if req.sample_id else (pack.get_samples()[0] if not req.params else None)
    calc_params = dict(sample["baseline_params"]) if sample else {}
    if req.params:
        calc_params.update(req.params)
    if req.cluster_id:
        calc_params["cluster_id"] = req.cluster_id

    should_cost = pack.calculate_should_cost(dna, calc_params)
    quotes = req.vendor_quotes if req.vendor_quotes is not None else (sample.get("vendor_quotes", []) if sample else [])
    if not quotes:
        quotes = pack.build_synthetic_quotes(should_cost)
    quote_analysis = analyze_quotes(should_cost, quotes, pack.bucket_labels)

    ai_fact_pack = None
    ai_tokens = 0
    if req.run_ai_forensics:
        res = run_forensics_fact_pack_agent(
            pack=pack,
            item_meta={"title": sample["title"] if sample else "API Audit Payload", "pack": pack.pack_code},
            extraction={"summary": sample["summary"] if sample else "Headless JSON API audit payload."},
            should_cost=should_cost,
            quote_analysis=quote_analysis,
        )
        ai_fact_pack = res["data"]
        ai_tokens = res.get("tokens") or 0

    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    audit_id = f"AUD-{pack.short_name}-{secrets.token_hex(4).upper()}"
    ts = datetime.now(timezone.utc).isoformat()

    # ERP / Procore / Guidewire Webhook Payload Preview
    l1_var = quote_analysis.get("l1_variance_pct") or 0.0
    recommended_action = "APPROVE_WITHIN_BAND" if l1_var <= 5.0 else ("NEGOTIATE_COUNTER_OFFER" if l1_var <= 15.0 else "HOLD_AND_AUDIT_LEAKAGE")
    webhook_payload = {
        "event": "praman.audit.completed",
        "audit_id": audit_id,
        "timestamp": ts,
        "destination_url": req.webhook_url,
        "tenant_id": tenant["tenant_id"],
        "pack_code": pack.pack_code,
        "verdict": {
            "recommended_action": recommended_action,
            "should_cost_unit": should_cost["unit_should_cost"],
            "unit_symbol": should_cost["unit_symbol"],
            "l1_quoted_unit": quote_analysis.get("l1_quoted_value"),
            "l1_variance_pct": l1_var,
            "identified_savings_cr": quote_analysis.get("avg_savings_cr", 0.0),
            "sop_checks_failed": sum(1 for c in should_cost.get("audit_checks", []) if c["status"] == "WARN"),
        },
        "erp_sync_ready": True,
    }

    # Persist meter & local audit log
    state = _load_tenants_state()
    for k in state["keys"]:
        if k["api_key"] == tenant["api_key"]:
            k["calls_count"] = int(k.get("calls_count", 0)) + 1
    state.setdefault("audit_logs", []).insert(0, {
        "audit_id": audit_id,
        "timestamp": ts,
        "tenant_name": tenant["tenant_name"],
        "pack_code": pack.pack_code,
        "cluster_id": should_cost["cluster_id"],
        "should_cost": f"{should_cost['unit_should_cost']} {should_cost['unit_symbol']}",
        "l1_variance_pct": l1_var,
        "savings_cr": quote_analysis.get("avg_savings_cr", 0.0),
        "recommended_action": recommended_action,
        "latency_ms": latency_ms,
        "ai_forensics": req.run_ai_forensics,
    })
    state["audit_logs"] = state["audit_logs"][:40]
    _save_tenants_state(state)

    return {
        "audit_id": audit_id,
        "api_version": "v1",
        "timestamp": ts,
        "latency_ms": latency_ms,
        "tenant": {
            "tenant_id": tenant["tenant_id"],
            "tenant_name": tenant["tenant_name"],
            "dna_isolation": "LOCAL_TENANT_VAULT",
        },
        "pack_code": pack.pack_code,
        "model": MODEL_ID if req.run_ai_forensics else "DETERMINISTIC_PYTHON_KERNEL_ONLY",
        "ai_tokens": ai_tokens,
        "recommended_action": recommended_action,
        "should_cost": should_cost,
        "quote_analysis": quote_analysis,
        "ai_fact_pack": ai_fact_pack,
        "webhook_preview": webhook_payload,
    }
