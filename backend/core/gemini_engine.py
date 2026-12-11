"""
PRAMAN-CORE Multi-Agent Orchestrator powered by Gemini 4 Hydrogen (gemini-4-hydrogen)
via the official Google GenAI Interactions API + local service account auth (store=False).
Shared across all vertical plugins (PRAMAN-BUILD, SOLAR, CLAIM, FREIGHT, AUTO, and future PRAMAN-xyz).
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from google import genai
from pydantic import BaseModel, Field

from core.base_pack import VerticalPack

DEFAULT_SA_PATH = "/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json"
MODEL_ID = "gemini-4-hydrogen"


def ensure_credentials_and_project() -> str:
    sa_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", DEFAULT_SA_PATH)
    if not Path(sa_path).exists():
        raise FileNotFoundError(f"Service account JSON not found at: {sa_path}")
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = sa_path
    with open(sa_path, "r", encoding="utf-8") as f:
        meta = json.load(f)
    project_id = meta.get("project_id")
    if not project_id:
        raise ValueError("Service account JSON missing 'project_id'")
    return project_id


def get_gemini_client() -> genai.Client:
    project_id = ensure_credentials_and_project()
    return genai.Client(
        enterprise=True,
        project=project_id,
        location="global",
    )


# ---------------------------------------------------------------------------
# Unified Structured Output Schemas (Work Across ALL Vertical Plugins)
# ---------------------------------------------------------------------------

class UniversalExtractionOutput(BaseModel):
    document_id: str = Field(description="Drawing number, BOQ/RFP reference, claim/job-card ID, or lane ID.")
    document_title: str = Field(description="Clear technical title of the asset, package, claim, or corridor.")
    primary_spec_detected: str = Field(description="Primary material grade, structural spec, solar module/soil spec, vehicle damage spec, or truck/warehouse spec.")
    recommended_dna_code: str = Field(description="Closest valid DNA Vault primary index code from the prompt.")
    category_group: str = Field(description="Sub-category or package classification.")
    envelope_or_scope_metric: str = Field(description="Primary physical envelope, built-up area, MW capacity, corridor distance, or damage zone summary.")
    primary_quantity_value: float = Field(description="Primary numeric quantity (e.g. built-up sq.ft, MWp, net kg, distance km, or claim line count).")
    critical_specs_and_tolerances: List[str] = Field(description="3-6 critical tolerances, codes, standards, FRT callouts, or structural/electrical specs read from the visual.")
    compliance_and_special_reqs: List[str] = Field(description="3-5 standards, coatings, testing, NDT, SOP rules, or statutory compliance notes.")
    extracted_cost_drivers: List[str] = Field(description="3-6 specific visual features or scope items driving cost.")
    ambiguities_and_leakage_risks: List[str] = Field(description="2-4 concrete scope ambiguities, over-specifications, SOP violations, or contractor/vendor padding traps.")
    vision_confidence_pct: float = Field(description="Confidence percentage (0-100) in visual extraction accuracy.")
    engineering_summary: str = Field(description="Concise 2-3 sentence expert domain summary.")


class ProposedLineItem(BaseModel):
    code: str = Field(description="Line item or operation code e.g. BOQ-01, OP10, BOS-01, FRT-01, RTE-01.")
    name: str = Field(description="Clear line item / operation / claim task description.")
    rate_code: str = Field(description="Exact valid DNA rate_code / machine_code / SOP item key from the prompt.")
    qty: float = Field(description="Quantity, cycle time, hours, area, km, or count.")
    factor: float = Field(default=1.0, description="Multiplier, cavities, wastage factor, or utilization factor.")
    secondary_param: float = Field(default=1.0, description="Secondary parameter (e.g. operators, setup_min, wastage_pct, or soil factor).")
    rationale: str = Field(description="Short technical justification for selecting this rate code and quantity.")


class ProposedSubItem(BaseModel):
    name: str = Field(description="Secondary bought-out component, deduction, toll plaza, transformer, or paint/consumable item.")
    qty: float = Field(description="Quantity.")
    unit_cost_inr: float = Field(description="Fair Indian benchmark unit cost in INR (negative for deductions).")


class UniversalRoutingOutput(BaseModel):
    primary_override_pct: float = Field(description="Primary percentage parameter (e.g. wastage %, scrap %, piling complexity %, backhaul %, or repair-vs-replace index).")
    secondary_capex_or_allowance_inr: float = Field(description="Secondary allowance, tooling capex, prelims, or fixed allowance in INR.")
    risk_or_rejection_pct: float = Field(description="Expected rejection, contingency, or risk percentage.")
    line_items: List[ProposedLineItem] = Field(description="Ordered breakdown of deterministic cost items mapped to valid DNA rate codes.")
    sub_items: List[ProposedSubItem] = Field(default_factory=list, description="Optional secondary items, child parts, deductions, or job-work lines.")
    strategy_notes: str = Field(description="Brief technical rationale for the bottom-up zero-based cost model.")


class VendorChallenge(BaseModel):
    vendor_name: str
    quoted_unit_value: float
    target_counter_offer: float
    primary_padding_exposed: str = Field(description="Specific technical/commercial padding or SOP violation exposed vs. deterministic should-cost.")
    negotiation_talking_points: List[str] = Field(description="3 sharp, quantitative challenges for the vendor/contractor/dealer negotiation table.")


class ValueEngineeringIdea(BaseModel):
    title: str
    engineering_change: str
    estimated_savings_unit: float = Field(description="Estimated unit cost reduction in the pack's primary unit.")
    estimated_total_savings_cr: float = Field(description="Estimated annual or package savings in INR Crores.")
    feasibility: str = Field(description="High, Medium, or Low")
    impact_note: str


class UniversalFactPackOutput(BaseModel):
    executive_verdict: str = Field(description="2-3 sentence executive decision recommendation for Mahindra / B2B leadership.")
    recommended_strategy: str = Field(description="Specific commercial award, counter-offer, or settlement strategy.")
    target_negotiated_unit_value: float = Field(description="Recommended final target rate in the pack's primary unit.")
    vendor_challenges: List[VendorChallenge]
    value_engineering_ideas: List[ValueEngineeringIdea] = Field(description="3-4 actionable Value Engineering / optimization ideas.")
    action_email_draft: str = Field(description="Ready-to-send crisp counter-offer email, QS audit notice, EPC brief, or Dealer Settlement Notice.")


# ---------------------------------------------------------------------------
# Shared Agent Execution Helpers
# ---------------------------------------------------------------------------

def _file_to_inline_block(file_bytes: bytes, mime_type: str) -> Dict[str, Any]:
    b64 = base64.b64encode(file_bytes).decode("utf-8")
    if mime_type == "application/pdf":
        return {"type": "document", "data": b64, "mime_type": "application/pdf"}
    return {"type": "image", "data": b64, "mime_type": mime_type}


def run_vision_extraction_agent(
    *,
    pack: VerticalPack,
    file_bytes: bytes,
    mime_type: str,
    dna: Dict[str, Any],
    context_hint: str = "",
) -> Dict[str, Any]:
    client = get_gemini_client()
    prompt = pack.build_extraction_prompt(dna=dna, context_hint=context_hint)
    interaction = client.interactions.create(
        model=MODEL_ID,
        input=[
            _file_to_inline_block(file_bytes, mime_type),
            {"type": "text", "text": prompt},
        ],
        generation_config={"thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": UniversalExtractionOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = UniversalExtractionOutput.model_validate_json(interaction.output_text)
    usage = getattr(interaction, "usage", None)
    return {
        "data": parsed.model_dump(),
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_scope_routing_agent(
    *,
    pack: VerticalPack,
    extraction: Dict[str, Any],
    dna: Dict[str, Any],
    cluster_id: str,
    params_hint: Dict[str, Any],
) -> Dict[str, Any]:
    client = get_gemini_client()
    prompt = pack.build_routing_prompt(
        extraction=extraction,
        dna=dna,
        cluster_id=cluster_id,
        params_hint=params_hint,
    )
    interaction = client.interactions.create(
        model=MODEL_ID,
        input=prompt,
        generation_config={"thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": UniversalRoutingOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = UniversalRoutingOutput.model_validate_json(interaction.output_text)
    usage = getattr(interaction, "usage", None)
    return {
        "data": parsed.model_dump(),
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_forensics_fact_pack_agent(
    *,
    pack: VerticalPack,
    item_meta: Dict[str, Any],
    extraction: Dict[str, Any],
    should_cost: Dict[str, Any],
    quote_analysis: Dict[str, Any],
) -> Dict[str, Any]:
    client = get_gemini_client()
    prompt = pack.build_forensics_prompt(
        item_meta=item_meta,
        extraction=extraction,
        should_cost=should_cost,
        quote_analysis=quote_analysis,
    )
    interaction = client.interactions.create(
        model=MODEL_ID,
        input=prompt,
        generation_config={"thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": UniversalFactPackOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = UniversalFactPackOutput.model_validate_json(interaction.output_text)
    usage = getattr(interaction, "usage", None)
    return {
        "data": parsed.model_dump(),
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_aven_copilot_chat(
    *,
    pack: VerticalPack,
    message: str,
    context_snapshot: Dict[str, Any],
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    client = get_gemini_client()
    hist_text = ""
    if history:
        turns = [f"{m.get('role', 'user').upper()}: {m.get('content', '')}" for m in history[-8:]]
        hist_text = "\n\nCONVERSATION HISTORY:\n" + "\n".join(turns)

    system_prompt = f"""You are Aven-M, the sovereign AI Cost-Intelligence & Commercial Forensics Copilot inside {pack.pack_code} ({pack.name} for {pack.mahindra_entity}) powered by Gemini 4 Hydrogen.
You operate 100% locally inside the enterprise network boundary. Be razor-sharp, quantitative (use exact INR figures, {pack.primary_unit_label}, and ₹ Crores), and grounded strictly in the live deterministic snapshot below. Never invent fake numbers when exact data is present; show quick transparent math.

ACTIVE VERTICAL PLUGIN: {pack.pack_code} — {pack.name} ({pack.mahindra_entity})
LIVE WORKBENCH SNAPSHOT:
{json.dumps(context_snapshot, indent=2)[:18000]}
{hist_text}

USER QUESTION / INSTRUCTION:
{message}"""

    interaction = client.interactions.create(
        model=MODEL_ID,
        input=system_prompt,
        generation_config={"thinking_level": "low"},
        store=False,
    )
    usage = getattr(interaction, "usage", None)
    return {
        "reply": interaction.output_text,
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }
