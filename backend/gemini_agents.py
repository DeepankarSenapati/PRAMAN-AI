"""
Aven-M Multi-Agent Orchestrator powered by Gemini 4 Hydrogen (gemini-4-hydrogen)
via the official Google GenAI Interactions API + local service account authentication.
"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from google import genai
from pydantic import BaseModel, Field

DEFAULT_SA_PATH = "/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json"
MODEL_ID = "gemini-4-hydrogen"


def _ensure_credentials_and_project() -> str:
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
    project_id = _ensure_credentials_and_project()
    return genai.Client(
        enterprise=True,
        project=project_id,
        location="global",
    )


# ---------------------------------------------------------------------------
# Pydantic Schemas for Strict Structured Output from Gemini 4 Hydrogen
# ---------------------------------------------------------------------------

class DrawingExtractionOutput(BaseModel):
    part_number: str = Field(description="Part number read from drawing title block or inferred.")
    part_name: str = Field(description="Engineering part name.")
    material_grade_detected: str = Field(description="Exact material specification read from the drawing.")
    recommended_material_code: str = Field(
        description="Closest Mahindra Company DNA material code: ADC12, A356_T6, 42CrMo4, HSLA_340, ETP_CU, PPS_GF40, or SG500_7."
    )
    commodity_group: str = Field(
        description="Primary commodity group e.g. Casting & Machining, Forging, Sheet Metal & Fabrication, Wiring Harness, or EV Power Electronics."
    )
    envelope_dimensions_mm: str = Field(description="Overall L x W x H bounding dimensions read from drawing in mm.")
    estimated_net_weight_kg: float = Field(description="Net finished part weight in kg from drawing title block or geometric estimate.")
    tightest_tolerances: List[str] = Field(description="List of critical GD&T callouts and tightest dimensional tolerances read from the blueprint.")
    surface_finishes_and_coatings: List[str] = Field(description="Surface finish Ra callouts, heat treatments, plating, E-coat, or NDT requirements.")
    key_manufacturing_features: List[str] = Field(description="Specific geometric features driving cost (bores, threads, ribs, welds, inserts, splices, creepage).")
    rfq_ambiguities_and_risks: List[str] = Field(description="Drawing ambiguities, missing specs, or cost-driving tolerance risks a buyer should clarify with R&D before releasing RFQ.")
    vision_confidence_pct: float = Field(description="Confidence percentage (0-100) in drawing extraction accuracy.")
    engineering_summary: str = Field(description="Concise 2-3 sentence manufacturing engineering summary of what this part does and how it must be produced.")


class ProposedOperation(BaseModel):
    op_no: str = Field(description="Operation code e.g. OP10, OP20, OP30.")
    name: str = Field(description="Clear manufacturing operation name.")
    machine_code: str = Field(description="Exact machine_code from the Mahindra Company DNA list provided in prompt.")
    cycle_time_sec: float = Field(description="Realistic cycle time in seconds per shot/cycle.")
    cavities: int = Field(description="Number of parts produced per cycle/load (integer >= 1).")
    operators: float = Field(description="Operators assigned to this station (e.g. 0.5, 1.0, 1.5, 2.0).")
    setup_time_min: float = Field(description="Setup / changeover time in minutes per batch.")
    rationale: str = Field(description="Short engineering justification for machine selection and cycle time.")


class ProposedBoughtOutItem(BaseModel):
    name: str = Field(description="Name of child part, insert, connector, resin shot, or job-work coating.")
    qty: float = Field(description="Quantity per assembly.")
    unit_cost_inr: float = Field(description="Fair Indian automotive benchmark unit cost in INR.")


class ProcessRoutingOutput(BaseModel):
    recommended_scrap_pct: float = Field(description="Realistic manufacturing scrap/runner/flash/skeleton percentage (e.g. 6 to 24).")
    recommended_tooling_cost_inr: float = Field(description="Estimated India Tier-1 die/mold/fixture tooling capex in INR.")
    recommended_rejection_pct: float = Field(description="Expected process rejection/PPM scrap allowance percentage (e.g. 0.8 to 2.0).")
    operations: List[ProposedOperation] = Field(description="Ordered sequence of manufacturing operations using valid Mahindra Company DNA machine codes.")
    bought_out_components: List[ProposedBoughtOutItem] = Field(description="Bought-out child parts, inserts, connectors, secondary coatings, or overmold resins if applicable.")
    routing_strategy_notes: str = Field(description="Brief justification of press/machine sizing and process flow optimization for Indian Tier-1 supply base.")


class SupplierChallenge(BaseModel):
    supplier_name: str
    quoted_total_inr: float
    target_counter_offer_inr: float
    primary_padding_exposed: str = Field(description="Specific technical/commercial cost padding exposed vs. Mahindra ZBC.")
    negotiation_talking_points: List[str] = Field(description="3 sharp, fact-based engineering questions/challenges for the supplier negotiation table.")


class VaveIdea(BaseModel):
    title: str
    engineering_change: str
    estimated_savings_per_part_inr: float
    feasibility: str = Field(description="High, Medium, or Low")
    impact_note: str


class NegotiationFactPackOutput(BaseModel):
    executive_verdict: str = Field(description="2-3 sentence executive sourcing recommendation for Mahindra leadership.")
    recommended_award_strategy: str = Field(description="Specific commercial strategy (e.g. target L1 negotiation, dual sourcing split, localization).")
    target_negotiated_price_inr: float = Field(description="Recommended final target landed price in INR/part.")
    supplier_challenges: List[SupplierChallenge]
    vave_teardown_ideas: List[VaveIdea] = Field(description="3 to 4 actionable Value Analysis / Value Engineering cost-reduction ideas.")
    negotiation_email_draft: str = Field(description="Crisp, professional, engineering-backed counter-offer email from Mahindra Strategic Sourcing to the lead supplier.")


# ---------------------------------------------------------------------------
# Specialist Agent Runners
# ---------------------------------------------------------------------------

def _file_to_inline_block(file_bytes: bytes, mime_type: str) -> Dict[str, Any]:
    b64 = base64.b64encode(file_bytes).decode("utf-8")
    if mime_type == "application/pdf":
        return {"type": "document", "data": b64, "mime_type": "application/pdf"}
    return {"type": "image", "data": b64, "mime_type": mime_type}


def run_drawing_extraction_agent(
    *,
    file_bytes: bytes,
    mime_type: str,
    part_context_hint: str = "",
    dna: Dict[str, Any],
) -> Dict[str, Any]:
    """Agent 1: Multimodal Vision Drawing & GD&T Extraction powered by Gemini 4 Hydrogen."""
    client = get_gemini_client()
    mat_list = ", ".join(
        f"{code} ({info['name']}, ₹{info['rate_inr_kg']}/kg)"
        for code, info in dna["materials"].items()
    )
    prompt = f"""You are Agent 1 (Drawing & GD&T Extraction Specialist) inside Mahindra PRAMAN-AI, an enterprise automotive Zero-Based Costing (ZBC) platform.
Inspect the attached engineering drawing / technical specification image carefully.
Extract EVERY visible dimension, tolerance, GD&T frame, surface finish (Ra), material specification, weight, and process note directly from the drawing.
Map the material to the closest Mahindra Company DNA material code from: {mat_list}.
Also act like a senior Mahindra R&D/Sourcing engineer: spot 2-4 concrete RFQ ambiguities, over-specified tolerances, or DFM cost risks that buyers must verify before supplier quoting.
{f'Additional RFQ Metadata Hint: {part_context_hint}' if part_context_hint else ''}
Return strictly valid JSON matching the requested schema."""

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
            "schema": DrawingExtractionOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = DrawingExtractionOutput.model_validate_json(interaction.output_text)
    usage = getattr(interaction, "usage", None)
    return {
        "data": parsed.model_dump(),
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_process_routing_agent(
    *,
    extraction: Dict[str, Any],
    dna: Dict[str, Any],
    cluster_id: str,
    annual_volume: int,
    seed_hint: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Agent 2: Manufacturing Process Routing & Cycle-Time Architect powered by Gemini 4 Hydrogen."""
    client = get_gemini_client()
    cluster = dna["clusters"].get(cluster_id) or dna["clusters"]["chakan_pune"]
    machines_str = "\n".join(
        f"- {code}: {info['name']} (₹{info['mhr_inr']}/hr, process={info['process']})"
        for code, info in cluster["machine_hour_rates"].items()
    )
    prompt = f"""You are Agent 2 (Process Routing & Should-Cost Architect) inside Mahindra PRAMAN-AI.
Design an optimal, realistic, bottom-up Indian Tier-1 manufacturing process route for the extracted automotive part below so our deterministic Python ZBC engine can compute the exact ₹/pc should-cost.

EXTRACTED DRAWING PROFILE:
{json.dumps(extraction, indent=2)}

TARGET PLANT CLUSTER: {cluster['name']} (Annual Volume: {annual_volume:,} units/yr)

AVAILABLE MAHINDRA COMPANY DNA MACHINE CODES (YOU MUST ONLY USE THESE EXACT machine_code KEYS):
{machines_str}

RULES:
1. Right-size machines (do NOT oversize press tonnage or machine axis unless geometry/GD&T genuinely demands it).
2. Include realistic cycle_time_sec, cavities, operators, and setup_time_min for Indian automotive Tier-1 production at {annual_volume:,} pcs/yr.
3. Include bought_out_components ONLY if the part uses inserts, connectors, external job-work coating, brackets, or secondary overmold resin.
4. Keep tooling_cost_inr realistic for Indian Tier-1 tooling (typically ₹15L - ₹95L depending on complexity).
{f'HISTORICAL BENCHMARK REFERENCE (calibrate realistically while verifying against drawing features): {json.dumps(seed_hint)}' if seed_hint else ''}

Return strictly valid JSON matching the requested schema."""

    interaction = client.interactions.create(
        model=MODEL_ID,
        input=prompt,
        generation_config={"thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": ProcessRoutingOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = ProcessRoutingOutput.model_validate_json(interaction.output_text)
    # Validate all machine codes against cluster DNA
    valid_codes = set(cluster["machine_hour_rates"].keys())
    data = parsed.model_dump()
    for op in data["operations"]:
        if op["machine_code"] not in valid_codes:
            op["machine_code"] = "CNC_VMC_3AXIS"
    usage = getattr(interaction, "usage", None)
    return {
        "data": data,
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_negotiation_fact_pack_agent(
    *,
    part_meta: Dict[str, Any],
    extraction: Dict[str, Any],
    should_cost: Dict[str, Any],
    quote_analysis: Dict[str, Any],
) -> Dict[str, Any]:
    """Agent 3 & 4: Quote Forensics, VAVE Tear-Down & Negotiation Fact Pack Generator."""
    client = get_gemini_client()
    prompt = f"""You are Agent 3 & 4 (Strategic Sourcing Forensics & VAVE Negotiation Advisor) for Mahindra & Mahindra Auto & Farm Sector.
Analyze the deterministic Mahindra ZBC Should-Cost breakdown and the normalized Tier-1 supplier quotes below.
Deliver a razor-sharp, boardroom-ready Negotiation Fact Pack.

PART CONTEXT:
{json.dumps(part_meta, indent=2)}

DRAWING & GD&T EXTRACTION:
{json.dumps(extraction, indent=2)}

DETERMINISTIC MAHINDRA ZBC SHOULD-COST (INR):
{json.dumps(should_cost, indent=2)}

SUPPLIER QUOTE VARIANCE FORENSICS (INR):
{json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact engineering & commercial padding for every quoted supplier using exact ₹/pc figures from the variance forensics above.
2. Propose a realistic target_negotiated_price_inr (within ±2-4% of Mahindra ZBC Should-Cost).
3. Generate 3-4 concrete, technically grounded VAVE (Value Analysis / Value Engineering) design-to-cost ideas specific to this part's tolerances, alloy, surface finish, or tooling cavities with realistic ₹/pc savings.
4. Draft a crisp, firm, collaborative counter-offer email from Mahindra Strategic Sourcing to the best-positioned supplier citing specific ZBC buckets (material scrap %, machine tonnage/cycle time, tooling amortization).

Return strictly valid JSON matching the requested schema."""

    interaction = client.interactions.create(
        model=MODEL_ID,
        input=prompt,
        generation_config={"thinking_level": "low"},
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": NegotiationFactPackOutput.model_json_schema(),
        },
        store=False,
    )
    parsed = NegotiationFactPackOutput.model_validate_json(interaction.output_text)
    usage = getattr(interaction, "usage", None)
    return {
        "data": parsed.model_dump(),
        "tokens": getattr(usage, "total_tokens", None) if usage else None,
        "model": MODEL_ID,
    }


def run_aven_copilot_chat(
    *,
    message: str,
    context_snapshot: Dict[str, Any],
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Interactive Aven-M Sourcing & Negotiation Copilot powered by Gemini 4 Hydrogen."""
    client = get_gemini_client()
    hist_text = ""
    if history:
        turns = [f"{m.get('role', 'user').upper()}: {m.get('content', '')}" for m in history[-8:]]
        hist_text = "\n\nCONVERSATION HISTORY:\n" + "\n".join(turns)

    system_prompt = f"""You are Aven-M, Mahindra & Mahindra's sovereign AI Strategic Sourcing, Zero-Based Costing (ZBC), and Supplier Negotiation Copilot powered by Gemini 4 Hydrogen.
You operate 100% locally inside Mahindra's network boundary. Be razor-sharp, quantitative (use INR ₹/pc and ₹ Crores), and grounded strictly in the live engineering & ZBC data below. Never invent fake numbers when exact data is provided; show your quick math clearly.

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
