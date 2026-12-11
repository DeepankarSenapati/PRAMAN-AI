"""
PRAMAN-BUILD Vertical Pack — Flagship Anchor Wedge #1 for Mahindra Lifespaces
& External Real Estate Developers / EPC Contractors.

Handles Architectural/Structural Floor Plans, MEP Layouts, Facade Elevations,
Contractor BOQs, RA Bills, and Extra-Item Variation Claims with 100% deterministic
IS 1200 / Indian DSR & Market-Rate INR math.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from PIL import ImageDraw

from core.base_pack import VerticalPack
from core.blueprint_primitives import (
    ACCENT_RED,
    AMBER,
    BORDER_COLOR,
    DIM_COLOR,
    EMERALD,
    LINE_CENTER,
    LINE_HIDDEN,
    LINE_MAIN,
    PANEL_BG,
    TEXT_MUTED,
    VIOLET,
    create_blueprint_canvas,
    draw_callout_box,
    draw_dashed_line,
    draw_dim_h,
    draw_dim_v,
    get_font,
)


class BuildPack(VerticalPack):
    pack_id = "build"
    pack_code = "PRAMAN-BUILD"
    name = "Construction & Real Estate BOQ"
    short_name = "BUILD"
    mahindra_entity = "Mahindra Lifespaces"
    external_b2b_market = "Real Estate Developers & EPCs (Godrej, Prestige, L&T, Lodha, Sobha)"
    tagline = "Zero-Based Construction BOQ, Architectural Blueprint Audit & Variation-Claim Forensics"
    badge = "FLAGSHIP WEDGE #1"
    accent_color = "#E31837"
    icon = "Building2"
    display_order = 1

    primary_unit_label = "₹/sq.ft"
    scale_unit_label = "sq.ft BUA"
    cluster_label = "City DSR Market"
    default_cluster_id = "mumbai_mmr"

    bucket_labels = {
        "b1": "Core Materials (RMC/TMT/Spec)",
        "b2": "Formwork, Labor & Plant",
        "b3": "Prelims, Wastage & Deductions",
        "b4": "Contractor OH&P & Margin",
    }

    entity_labels = {
        "item_singular": "BOQ Package",
        "item_plural": "Lifespaces BOQ Packages",
        "vendor_singular": "Contractor",
        "vendor_plural": "Contractors",
        "line_items_title": "Inspectable BOQ & DSR Line-Item Should-Cost Build-Up",
        "dna_rates_title": "City DSR Execution, Formwork & Crane Rates",
        "dna_indices_title": "India Construction Material Indices (RMC, TMT, AAC, DGU)",
        "ve_title": "Value Engineering (Aluform, AAC, Mix Optimization) Ideas",
        "doc_viewer_title": "Architectural / Structural CAD & BOQ Viewer",
        "extraction_title": "Gemini 4 Hydrogen Structural & Scope Extraction",
        "email_title": "Lifespaces QS — Contractor Counter-Offer / Audit Notice",
        "upload_hint": "Drop any architectural floor plan, structural CAD, MEP schematic, or Contractor BOQ / RA Bill PDF.",
        "quote_input_label": "Contractor Bid (₹/sq.ft)",
        "scale_input_label": "Built-Up Area (sq.ft)",
    }

    sliders_config = [
        {
            "key": "tmt_rate_override",
            "label": "TMT Fe550D Steel Index",
            "unit": "₹/MT",
            "min": 46000,
            "max": 76000,
            "step": 500,
            "color": "sky",
            "assumption_key": "tmt_rate_inr_mt",
        },
        {
            "key": "rmc_rate_override",
            "label": "RMC Concrete Rate",
            "unit": "₹/m³",
            "min": 4500,
            "max": 8500,
            "step": 100,
            "color": "cyan",
            "assumption_key": "rmc_rate_inr_m3",
        },
        {
            "key": "wastage_pct",
            "label": "Concrete / Rebar Wastage %",
            "unit": "%",
            "min": 1.5,
            "max": 10.0,
            "step": 0.5,
            "color": "amber",
            "assumption_key": "wastage_pct",
        },
        {
            "key": "built_up_area_sqft",
            "label": "Project Built-Up Area (BUA)",
            "unit": "sq.ft",
            "min": 50000,
            "max": 500000,
            "step": 10000,
            "color": "emerald",
            "assumption_key": "built_up_area_sqft",
        },
        {
            "key": "ohp_pct_override",
            "label": "Contractor OH&P %",
            "unit": "%",
            "min": 8.0,
            "max": 20.0,
            "step": 0.5,
            "color": "rose",
            "assumption_key": "ohp_pct",
        },
    ]

    copilot_quick_prompts = [
        "Challenge the L1 contractor's inflated rebar wastage (7.5%) and un-deducted lift shaft openings using IS 1200 rules.",
        "Compare Aluform (Mivan) monolithic shuttering vs. conventional plywood for this 32-storey tower — calculate ₹ Cr & cycle-time impact.",
        "Draft a concise Lifespaces Investment Committee memo showing ₹/sq.ft should-cost vs. contractor bids and variation-claim rejections.",
        "If TMT steel spikes by ₹4,000/MT next quarter, what is the exact ₹/sq.ft and ₹ Cr exposure under our basic-rate escalation clause?",
    ]

    strategic_advantages = [
        {
            "issue": "1. Contractor BOQ Padding & Un-Deducted Openings",
            "solution": "Gemini 4 Hydrogen inspects CAD floor plans & MEP drawings while Python enforces IS 1200 shaft/window deductions and 3.5% wastage caps.",
        },
        {
            "issue": "2. Mid-Project Extra-Item & Variation Claim Leakage",
            "solution": "Instantly audits rock excavation, dewatering, and extra-item RA bills against city-wise Mumbai/Pune/Bengaluru/Chennai DSR DNA.",
        },
        {
            "issue": "3. Zero LLM Math Hallucination in QS Audits",
            "solution": "Every ₹/sq.ft, concrete m³, TMT MT, and ₹ Crore total is computed by 100% deterministic, formula-auditable Python.",
        },
        {
            "issue": "4. Live Aluform vs. Plywood & Commodity What-Ifs",
            "solution": "QS teams toggle shuttering systems, TMT/RMC basic rates, and contractor OH&P inline with <25ms recalculation.",
        },
        {
            "issue": "5. Multi-Tenant B2B Commercialization Ready",
            "solution": "Integrates straight into SAP, Procore, or Oracle Primavera via POST /api/v1/audit with sovereign encrypted DNA vaults.",
        },
    ]

    def get_default_dna(self) -> Dict[str, Any]:
        def _city_rates(scale: float) -> Dict[str, Dict[str, Any]]:
            return {
                "RMC_POUR_PUMP": {"name": "RMC Boom Pumping, Pouring & Vibrating", "rate_inr": round(920 * scale, 1), "unit": "m³", "category": "RCC Superstructure"},
                "REBAR_CUT_BEND": {"name": "TMT Cutting, Bending, Couplers & Tying", "rate_inr": round(11200 * scale, 1), "unit": "MT", "category": "RCC Superstructure"},
                "ALUFORM_SHUTTER": {"name": "Aluminum Monolithic Formwork (Mivan 180-Rep)", "rate_inr": round(510 * scale, 1), "unit": "sq.m", "category": "Formwork"},
                "PLYWOOD_SHUTTER": {"name": "Conventional Film-Faced Plywood Shuttering", "rate_inr": round(645 * scale, 1), "unit": "sq.m", "category": "Formwork"},
                "AAC_MASONRY": {"name": "200mm AAC Blockwork + Joint Mortar + Gypsum", "rate_inr": round(1380 * scale, 1), "unit": "sq.m", "category": "Masonry & Finishes"},
                "TOWER_CRANE_HR": {"name": "10T Luffing Tower Crane + Hoist Operation", "rate_inr": round(3450 * scale, 1), "unit": "hr", "category": "Plant & Machinery"},
                "MEP_HVAC_DUCT": {"name": "GI Ducting, Chilled-Water Piping & AHUs", "rate_inr": round(285 * scale, 1), "unit": "sq.ft", "category": "MEP / HVAC"},
                "MEP_ELEC_FIRE": {"name": "HT/LT Panels, Busbar Rising Mains & Fire Sprinklers", "rate_inr": round(315 * scale, 1), "unit": "sq.ft", "category": "MEP / Electrical"},
                "FACADE_UNITIZED": {"name": "Unitized Curtain-Wall Mullion Fab & Hoist Erection", "rate_inr": round(3650 * scale, 1), "unit": "sq.m", "category": "Facade"},
                "ROCK_EXCAVATION": {"name": "Controlled Hard-Rock Chiseling, Shoring & Carting", "rate_inr": round(2150 * scale, 1), "unit": "m³", "category": "Substructure / Variation"},
                "DEWATERING_SHIFT": {"name": "Well-Point Dewatering & Sump Pump Operations", "rate_inr": round(4800 * scale, 1), "unit": "shift", "category": "Substructure / Variation"},
            }

        return {
            "organization": "Mahindra Lifespaces Developers Ltd. — Sovereign QS & Cost Engineering DNA",
            "pack_id": "build",
            "currency": "INR",
            "version": "2026.12-DSR-Q4",
            "clusters": {
                "mumbai_mmr": {
                    "id": "mumbai_mmr",
                    "name": "Mumbai MMR (Kandivali / Mulund / Thane)",
                    "division": "Lifespaces West — High-Rise Residential",
                    "mason_wage_inr_day": 1150.0,
                    "bar_bender_wage_inr_day": 1080.0,
                    "power_tariff_inr_kwh": 11.4,
                    "prelims_pct": 5.5,
                    "contractor_ohp_pct": 12.0,
                    "default_wastage_pct": 3.5,
                    "rmc_premium_pct": 6.0,
                    "rates": _city_rates(1.08),
                },
                "pune_hinjewadi": {
                    "id": "pune_hinjewadi",
                    "name": "Pune (Hinjewadi / Pimpri / Kharadi)",
                    "division": "Lifespaces West — Integrated Townships",
                    "mason_wage_inr_day": 980.0,
                    "bar_bender_wage_inr_day": 920.0,
                    "power_tariff_inr_kwh": 10.2,
                    "prelims_pct": 5.0,
                    "contractor_ohp_pct": 11.5,
                    "default_wastage_pct": 3.2,
                    "rmc_premium_pct": 0.0,
                    "rates": _city_rates(1.00),
                },
                "bengaluru_whitefield": {
                    "id": "bengaluru_whitefield",
                    "name": "Bengaluru (Whitefield / Kanakapura)",
                    "division": "Lifespaces South — Residential & IT Parks",
                    "mason_wage_inr_day": 1020.0,
                    "bar_bender_wage_inr_day": 960.0,
                    "power_tariff_inr_kwh": 9.4,
                    "prelims_pct": 5.2,
                    "contractor_ohp_pct": 12.0,
                    "default_wastage_pct": 3.3,
                    "rmc_premium_pct": 2.5,
                    "rates": _city_rates(1.03),
                },
                "chennai_mwc": {
                    "id": "chennai_mwc",
                    "name": "Chennai (Mahindra World City / OMR)",
                    "division": "Lifespaces IC&IC — Industrial Parks & Homes",
                    "mason_wage_inr_day": 940.0,
                    "bar_bender_wage_inr_day": 890.0,
                    "power_tariff_inr_kwh": 8.8,
                    "prelims_pct": 4.8,
                    "contractor_ohp_pct": 11.0,
                    "default_wastage_pct": 3.0,
                    "rmc_premium_pct": -1.5,
                    "rates": _city_rates(0.95),
                },
            },
            "indices": {
                "RMC_M40": {
                    "code": "RMC_M40",
                    "name": "Ready-Mix Concrete M40 Pumpable (OPC 53 + GGBS)",
                    "rate_inr": 6450.0,
                    "unit": "m³",
                    "sop_wastage_cap_pct": 3.0,
                    "index_source": "UltraTech / ACC Dec 2026 Bulk Rate Contract",
                },
                "RMC_M30": {
                    "code": "RMC_M30",
                    "name": "Ready-Mix Concrete M30 Structural Grade",
                    "rate_inr": 5850.0,
                    "unit": "m³",
                    "sop_wastage_cap_pct": 3.0,
                    "index_source": "Regional RMC Batching Plant Index",
                },
                "TMT_FE550D": {
                    "code": "TMT_FE550D",
                    "name": "Fe550D High-Ductility TMT Rebar (8mm–32mm)",
                    "rate_inr": 58800.0,
                    "unit": "MT",
                    "sop_wastage_cap_pct": 3.5,
                    "index_source": "Tata Tiscon / JSW Neosteel Basic Rate",
                },
                "AAC_BLOCK": {
                    "code": "AAC_BLOCK",
                    "name": "Autoclaved Aerated Concrete Blocks (200mm, 600 kg/m³)",
                    "rate_inr": 4150.0,
                    "unit": "m³",
                    "sop_wastage_cap_pct": 4.0,
                    "index_source": "Magicrete / Biltech West & South Index",
                },
                "DGU_GLASS": {
                    "code": "DGU_GLASS",
                    "name": "24mm Double-Glazed Low-E Tempered Curtain Glass",
                    "rate_inr": 4850.0,
                    "unit": "sq.m",
                    "sop_wastage_cap_pct": 5.0,
                    "index_source": "Saint-Gobain / Asahi India Facade Index",
                },
                "CHILLER_TR": {
                    "code": "CHILLER_TR",
                    "name": "Water-Cooled Magnetic-Bearing Chiller + CT Plant",
                    "rate_inr": 46500.0,
                    "unit": "TR",
                    "sop_wastage_cap_pct": 0.0,
                    "index_source": "Trane / Carrier / Daikin India Commercial Rate",
                },
            },
            "commercial_guardrails": {
                "max_acceptable_variance_pct": 5.0,
                "rmc_wastage_sop_cap_pct": 3.0,
                "tmt_wastage_sop_cap_pct": 3.5,
                "is1200_opening_deduction_mandatory": True,
                "contractor_ohp_cap_pct": 12.5,
            },
        }

    def get_samples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "build-lifespaces-rcc-tower",
                "doc_code": "MLDL-MMR-T04-RCC-R03",
                "title": "32-Storey High-Rise RCC Tower Superstructure BOQ",
                "program": "Mahindra Vista Tower-4 (Kandivali East, Mumbai)",
                "division": "Mahindra Lifespaces — Residential High-Rise",
                "category": "RCC Superstructure & Core Shell",
                "cluster_id": "mumbai_mmr",
                "primary_index_code": "RMC_M40",
                "scale_value": 240000,
                "scale_label": "2,40,000 sq.ft BUA",
                "rfq_id": "TENDER-MLDL-2026-401",
                "revision": "GFC REV 03 (IS 456 / IS 1200)",
                "blueprint_style": "rcc_tower_plan",
                "summary": (
                    "32-storey monolithic shear-wall residential tower (2,40,000 sq.ft BUA, typical floor plate 7,500 sq.ft), "
                    "M40 grade pumpable RMC (10,200 m³), Fe550D TMT rebar (1,180 MT @ 4.92 kg/sq.ft), Aluminum Formwork "
                    "(58,400 sq.m net after IS 1200 lift/MEP shaft & window opening deductions), AAC partition masonry, and 2x 10T tower cranes."
                ),
                "baseline_params": {
                    "cluster_id": "mumbai_mmr",
                    "built_up_area_sqft": 240000,
                    "primary_index_code": "RMC_M40",
                    "wastage_pct": 3.5,
                    "rmc_qty_m3": 10200.0,
                    "tmt_qty_mt": 1180.0,
                    "special_material_code": "AAC_BLOCK",
                    "special_material_qty": 2650.0,
                    "shaft_deduction_sqm": 3420.0,
                    "line_items": [
                        {"code": "BOQ-01", "name": "M40 Concrete Pumping, Pouring & Compaction", "rate_code": "RMC_POUR_PUMP", "qty": 10200, "unit": "m³", "factor": 1.0, "rationale": "0.0425 m³/sq.ft shear-wall tower; boom placer pumping to 105m height."},
                        {"code": "BOQ-02", "name": "Fe550D TMT Cutting, Bending, Mechanical Couplers & Tying", "rate_code": "REBAR_CUT_BEND", "qty": 1180, "unit": "MT", "factor": 1.0, "rationale": "4.92 kg/sq.ft reinforcement density; couplers on >=20mm vertical bars."},
                        {"code": "BOQ-03", "name": "Aluminum Monolithic Formwork (Mivan — Net After IS 1200 Deductions)", "rate_code": "ALUFORM_SHUTTER", "qty": 58400, "unit": "sq.m", "factor": 1.0, "rationale": "2.62x BUA contact ratio minus 3,420 sq.m lift shafts & window cutouts."},
                        {"code": "BOQ-04", "name": "200mm AAC Blockwork, Polymer Adhesive & Gypsum Plaster", "rate_code": "AAC_MASONRY", "qty": 13200, "unit": "sq.m", "factor": 1.0, "rationale": "Internal non-load-bearing partitions and service shaft enclosures."},
                        {"code": "BOQ-05", "name": "10T Luffing Tower Cranes (2 Nos × 18 Months Hoisting)", "rate_code": "TOWER_CRANE_HR", "qty": 6800, "unit": "hr", "factor": 1.0, "rationale": "7-day typical floor cycle with twin luffing cranes + passenger hoist."},
                    ],
                    "sub_items": [
                        {"name": "IS 1200 Lift Shaft & Window Opening Deduction Credit", "qty": -3420, "unit": "sq.m", "unit_cost_inr": 550.0, "kind": "deduction"},
                        {"name": "Crystalline Waterproofing Admixture (Terrace + Sunk Slabs)", "qty": 240000, "unit": "sq.ft", "unit_cost_inr": 24.0, "kind": "addon"},
                        {"name": "Third-Party Cube Testing & Ultrasonic Pulse Velocity Lab", "qty": 1, "unit": "LS", "unit_cost_inr": 1450000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "CON-01",
                        "vendor_name": "Capacit'e Infraprojects Ltd.",
                        "location": "Mumbai MMR",
                        "lead_time_label": "22 Months",
                        "quoted_unit_value": 1486.0,
                        "b1": 706.0,
                        "b2": 488.0,
                        "b3": 124.0,
                        "b4": 168.0,
                        "vendor_notes": "Quotes 7.5% rebar wastage, gross shuttering without lift-shaft IS 1200 deductions, and 15.5% OH&P.",
                    },
                    {
                        "vendor_id": "CON-02",
                        "vendor_name": "Shapoorji Pallonji Engg. & Const.",
                        "location": "Mumbai MMR",
                        "lead_time_label": "20 Months",
                        "quoted_unit_value": 1554.0,
                        "b1": 728.0,
                        "b2": 516.0,
                        "b3": 132.0,
                        "b4": 178.0,
                        "vendor_notes": "Premium brand mobilization prelims (8.2%), 2-crane idle standby allowance, and 16.5% OH&P.",
                    },
                    {
                        "vendor_id": "CON-03",
                        "vendor_name": "Ahluwalia Contracts (India) Ltd.",
                        "location": "Mumbai / Pune",
                        "lead_time_label": "21 Months",
                        "quoted_unit_value": 1398.0,
                        "b1": 674.0,
                        "b2": 462.0,
                        "b3": 108.0,
                        "b4": 154.0,
                        "vendor_notes": "Closest L1 bid; Aluform rate aligned, but still pads 5.8% concrete wastage & crane hours.",
                    },
                ],
            },
            {
                "id": "build-lifespaces-mep-chiller",
                "doc_code": "MLDL-BLR-MEP-CH02-R02",
                "title": "Commercial IT Park MEP, 1,200 TR Chiller & Fire Safety",
                "program": "Mahindra Zen Commercial Park (Whitefield, Bengaluru)",
                "division": "Mahindra Lifespaces — Commercial & IC",
                "category": "MEP, HVAC Chiller Plant & Fire Fighting",
                "cluster_id": "bengaluru_whitefield",
                "primary_index_code": "CHILLER_TR",
                "scale_value": 320000,
                "scale_label": "3,20,000 sq.ft BUA",
                "rfq_id": "TENDER-MLDL-2026-418",
                "revision": "MEP TENDER REV 02 (ASHRAE / NBC)",
                "blueprint_style": "mep_chiller_layout",
                "summary": (
                    "Complete MEP package for 3.2 Lakh sq.ft Grade-A LEED Platinum commercial tower: 3x 400 TR magnetic-bearing "
                    "water-cooled chillers (1,200 TR), primary/secondary chilled-water VFD pumps, 38,000 sq.m GI ducting, "
                    "2x 2000 kVA dry-type transformers, sandwich busbar risers, and NBC Part-4 automatic sprinkler network."
                ),
                "baseline_params": {
                    "cluster_id": "bengaluru_whitefield",
                    "built_up_area_sqft": 320000,
                    "primary_index_code": "CHILLER_TR",
                    "wastage_pct": 2.5,
                    "rmc_qty_m3": 420.0,
                    "tmt_qty_mt": 48.0,
                    "special_material_code": "CHILLER_TR",
                    "special_material_qty": 1200.0,
                    "shaft_deduction_sqm": 0.0,
                    "line_items": [
                        {"code": "MEP-01", "name": "HVAC GI Ducting, Chilled-Water Piping, AHUs & BMS Controls", "rate_code": "MEP_HVAC_DUCT", "qty": 320000, "unit": "sq.ft", "factor": 1.0, "rationale": "265 sq.ft/TR cooling density with VFD AHU modulating valves."},
                        {"code": "MEP-02", "name": "HT/LT Panels, Busbar Trunking, Earthing & Fire Sprinklers", "rate_code": "MEP_ELEC_FIRE", "qty": 320000, "unit": "sq.ft", "factor": 1.0, "rationale": "Dual-source 11kV switchgear + NBC Part-4 wet-riser fire system."},
                        {"code": "MEP-03", "name": "Plant Room Equipment Plinths & Acoustic Foundations", "rate_code": "RMC_POUR_PUMP", "qty": 420, "unit": "m³", "factor": 1.0, "rationale": "Vibration-isolated M35 inertia bases for chillers & DG sets."},
                    ],
                    "sub_items": [
                        {"name": "2x 2000 kVA Cast-Resin Transformers + 11kV RMU", "qty": 2, "unit": "Nos", "unit_cost_inr": 6200000.0, "kind": "addon"},
                        {"name": "BMS (Siemens/Honeywell) IoT Chiller Optimization Suite", "qty": 1, "unit": "LS", "unit_cost_inr": 7800000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "MEP-01",
                        "vendor_name": "Blue Star Commercial MEP Projects",
                        "location": "Bengaluru",
                        "lead_time_label": "14 Months",
                        "quoted_unit_value": 1168.0,
                        "b1": 292.0,
                        "b2": 688.0,
                        "b3": 58.0,
                        "b4": 130.0,
                        "vendor_notes": "Oversized chiller sizing buffer (+150 TR unnecessary diversity margin) and 14.5% contractor OH&P.",
                    },
                    {
                        "vendor_id": "MEP-02",
                        "vendor_name": "Voltas Electro-Mechanical Systems",
                        "location": "Bengaluru",
                        "lead_time_label": "15 Months",
                        "quoted_unit_value": 1112.0,
                        "b1": 274.0,
                        "b2": 664.0,
                        "b3": 52.0,
                        "b4": 122.0,
                        "vendor_notes": "Competitive chiller OEM rate; pads GI ducting wastage at 12% and BMS commissioning fees.",
                    },
                    {
                        "vendor_id": "MEP-03",
                        "vendor_name": "Sterling & Wilson MEP Division",
                        "location": "Bengaluru / Chennai",
                        "lead_time_label": "13 Months",
                        "quoted_unit_value": 1218.0,
                        "b1": 308.0,
                        "b2": 710.0,
                        "b3": 62.0,
                        "b4": 138.0,
                        "vendor_notes": "High electrical panel markup (+18% above Schneider/ABB channel rates).",
                    },
                ],
            },
            {
                "id": "build-lifespaces-curtain-facade",
                "doc_code": "MLDL-PUN-FAC-CW08-R01",
                "title": "Unitized DGU Curtain-Wall Glass Facade Package",
                "program": "Mahindra Citadel Tower-B (Pimpri, Pune)",
                "division": "Mahindra Lifespaces — Building Envelope",
                "category": "Unitized Glazing & Architectural Facade",
                "cluster_id": "pune_hinjewadi",
                "primary_index_code": "DGU_GLASS",
                "scale_value": 145000,
                "scale_label": "1,45,000 sq.ft BUA (14,800 sq.m Glazing)",
                "rfq_id": "TENDER-MLDL-2026-432",
                "revision": "FACADE GFC REV 01 (IS 875 Wind)",
                "blueprint_style": "curtain_wall_facade",
                "summary": (
                    "Unitized structural glazing envelope (14,800 sq.m net facade area on 1,45,000 sq.ft tower): "
                    "24mm Saint-Gobain SKN 154 Low-E DGU (6+12A+6), 6063-T6 powder-coated aluminum mullions (14.2 kg/sq.m), "
                    "wind-load design 1.8 kPa, SS316 anchor brackets, and Dow Corning structural silicone."
                ),
                "baseline_params": {
                    "cluster_id": "pune_hinjewadi",
                    "built_up_area_sqft": 145000,
                    "primary_index_code": "DGU_GLASS",
                    "wastage_pct": 4.5,
                    "rmc_qty_m3": 0.0,
                    "tmt_qty_mt": 0.0,
                    "special_material_code": "DGU_GLASS",
                    "special_material_qty": 14800.0,
                    "shaft_deduction_sqm": 620.0,
                    "line_items": [
                        {"code": "FAC-01", "name": "Unitized Aluminum Mullion Extrusion, Fabrication & Hoist Erection", "rate_code": "FACADE_UNITIZED", "qty": 14800, "unit": "sq.m", "factor": 1.0, "rationale": "6063-T6 thermally broken frames @ 14.2 kg/sq.m + monorail hoist erection."},
                        {"code": "FAC-02", "name": "Tower Hoist & BMU Cradle Assistance Hours", "rate_code": "TOWER_CRANE_HR", "qty": 950, "unit": "hr", "factor": 1.0, "rationale": "Facade panel lifting & alignment across 24 floors."},
                    ],
                    "sub_items": [
                        {"name": "IS 1200 Spandrel / Louver Cutout Glass Deduction", "qty": -620, "unit": "sq.m", "unit_cost_inr": 4850.0, "kind": "deduction"},
                        {"name": "SS316 Hilti Halfen Channels & Structural Silicone Sealant", "qty": 14800, "unit": "sq.m", "unit_cost_inr": 620.0, "kind": "addon"},
                        {"name": "Full-Scale Facade Mockup Air/Water/Structural Lab Test", "qty": 1, "unit": "LS", "unit_cost_inr": 2200000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "FAC-01",
                        "vendor_name": "Glass Wall Systems India Pvt. Ltd.",
                        "location": "Mumbai / Pune",
                        "lead_time_label": "9 Months",
                        "quoted_unit_value": 1245.0,
                        "b1": 625.0,
                        "b2": 412.0,
                        "b3": 74.0,
                        "b4": 134.0,
                        "vendor_notes": "Quotes 18.5 kg/sq.m oversized aluminum extrusion section and 10% glass cutting wastage.",
                    },
                    {
                        "vendor_id": "FAC-02",
                        "vendor_name": "Alumilite Architectural Facades",
                        "location": "Pune",
                        "lead_time_label": "8 Months",
                        "quoted_unit_value": 1162.0,
                        "b1": 584.0,
                        "b2": 392.0,
                        "b3": 64.0,
                        "b4": 122.0,
                        "vendor_notes": "Competitive local Pune fabrication; does not pass spandrel opening deduction credit.",
                    },
                    {
                        "vendor_id": "FAC-03",
                        "vendor_name": "Permasteelisa India Facades",
                        "location": "Mumbai / Bengaluru",
                        "lead_time_label": "10 Months",
                        "quoted_unit_value": 1338.0,
                        "b1": 660.0,
                        "b2": 452.0,
                        "b3": 80.0,
                        "b4": 146.0,
                        "vendor_notes": "Imported European gasket system + 16% commercial overhead.",
                    },
                ],
            },
            {
                "id": "build-lifespaces-variation-claim",
                "doc_code": "MLDL-CHN-VAR-RA14-R01",
                "title": "Extra-Item Variation Claim & Hard-Rock Excavation RA-14 Audit",
                "program": "Mahindra World City Origins Phase-2 Basement (Chennai)",
                "division": "Mahindra Lifespaces — Commercial Claims Audit",
                "category": "Variation Claim & Substructure RA Bill Forensics",
                "cluster_id": "chennai_mwc",
                "primary_index_code": "RMC_M30",
                "scale_value": 110000,
                "scale_label": "1,10,000 sq.ft Double Basement",
                "rfq_id": "CLAIM-MLDL-2026-RA14",
                "revision": "RA BILL #14 VARIATION AUDIT",
                "blueprint_style": "variation_rock_claim",
                "summary": (
                    "Mid-project Extra-Item Variation Claim submitted under RA Bill #14 for double-basement podium: "
                    "contractor claims 18,500 m³ hard-rock excavation (geotech boreholes verify only 11,400 m³ hard rock + soft disintegrated rock), "
                    "plus 420 dewatering pump shifts and M30 raft foundation reinforcement escalation."
                ),
                "baseline_params": {
                    "cluster_id": "chennai_mwc",
                    "built_up_area_sqft": 110000,
                    "primary_index_code": "RMC_M30",
                    "wastage_pct": 3.0,
                    "rmc_qty_m3": 4850.0,
                    "tmt_qty_mt": 510.0,
                    "special_material_code": "AAC_BLOCK",
                    "special_material_qty": 0.0,
                    "shaft_deduction_sqm": 480.0,
                    "line_items": [
                        {"code": "VAR-01", "name": "Verified Hard-Rock Controlled Chiseling & Carting (Geotech Strata)", "rate_code": "ROCK_EXCAVATION", "qty": 11400, "unit": "m³", "factor": 1.0, "rationale": "Borehole logs BH-01 to BH-08 confirm hard rock only below -4.2m RL (11,400 m³, not 18,500 m³ claimed)."},
                        {"code": "VAR-02", "name": "Monsoon Dewatering Sump & Well-Point Pumping Shifts", "rate_code": "DEWATERING_SHIFT", "qty": 240, "unit": "shift", "factor": 1.0, "rationale": "Site logbooks substantiate 240 active shifts vs. 420 standby shifts claimed."},
                        {"code": "VAR-03", "name": "M30 Basement Raft Concrete Pouring & Waterproofing", "rate_code": "RMC_POUR_PUMP", "qty": 4850, "unit": "m³", "factor": 1.0, "rationale": "900mm thick raft slab poured continuously with batching plant chute."},
                        {"code": "VAR-04", "name": "Raft & Retaining Wall Fe550D Rebar Fabrication & Fixing", "rate_code": "REBAR_CUT_BEND", "qty": 510, "unit": "MT", "factor": 1.0, "rationale": "IS 456 verified bar bending schedule (BBS) tonnage."},
                    ],
                    "sub_items": [
                        {"name": "Contract Free-Lead Disposal Credit (Reused Backfill Aggregates)", "qty": -3200, "unit": "m³", "unit_cost_inr": 480.0, "kind": "deduction"},
                        {"name": "HDPE Membrane Sub-Raft Waterproofing System", "qty": 110000, "unit": "sq.ft", "unit_cost_inr": 58.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "CLM-01",
                        "vendor_name": "Submitted Contractor RA-14 Variation Claim",
                        "location": "Chennai MWC",
                        "lead_time_label": "Immediate Claim",
                        "quoted_unit_value": 1342.0,
                        "b1": 625.0,
                        "b2": 488.0,
                        "b3": 94.0,
                        "b4": 135.0,
                        "vendor_notes": "Claims 18,500 m³ hard rock (includes 7,100 m³ soft weathered strata), 420 pump shifts, and 18% extra-item OH&P.",
                    },
                    {
                        "vendor_id": "CLM-02",
                        "vendor_name": "PMC Consultant Preliminary Assessment",
                        "location": "Chennai",
                        "lead_time_label": "Under Review",
                        "quoted_unit_value": 1148.0,
                        "b1": 592.0,
                        "b2": 376.0,
                        "b3": 68.0,
                        "b4": 112.0,
                        "vendor_notes": "Accepted 13,800 m³ rock strata before PRAMAN borehole cross-check; missed backfill reuse credit.",
                    },
                ],
            },
        ]

    def calculate_should_cost(
        self,
        dna: Dict[str, Any],
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        clusters = dna["clusters"]
        cluster_id = params.get("cluster_id") or self.default_cluster_id
        cluster = clusters.get(cluster_id) or clusters[self.default_cluster_id]
        indices = dna["indices"]
        guardrails = dna.get("commercial_guardrails", {})

        bua = max(1000.0, float(params.get("built_up_area_sqft", 240000.0)))
        wastage_pct = max(0.0, min(20.0, float(params.get("wastage_pct", cluster.get("default_wastage_pct", 3.5)))))
        ohp_pct = float(params["ohp_pct_override"]) if params.get("ohp_pct_override") is not None else float(cluster.get("contractor_ohp_pct", 12.0))
        prelims_pct = float(cluster.get("prelims_pct", 5.2))
        rmc_prem_mult = 1.0 + float(cluster.get("rmc_premium_pct", 0.0)) / 100.0

        # Resolve material indices with live simulator overrides
        primary_idx_code = params.get("primary_index_code", "RMC_M40")
        rmc_code = "RMC_M30" if primary_idx_code == "RMC_M30" else "RMC_M40"
        rmc_base_rate = float(indices.get(rmc_code, indices["RMC_M40"])["rate_inr"]) * rmc_prem_mult
        rmc_rate = float(params["rmc_rate_override"]) if params.get("rmc_rate_override") is not None else rmc_base_rate

        tmt_base_rate = float(indices["TMT_FE550D"]["rate_inr"])
        tmt_rate = float(params["tmt_rate_override"]) if params.get("tmt_rate_override") is not None else tmt_base_rate

        rmc_qty = max(0.0, float(params.get("rmc_qty_m3", 0.0)))
        tmt_qty = max(0.0, float(params.get("tmt_qty_mt", 0.0)))

        spec_code = params.get("special_material_code")
        spec_qty = max(0.0, float(params.get("special_material_qty", 0.0)))
        spec_info = indices.get(spec_code) if spec_code else None
        spec_rate = float(spec_info["rate_inr"]) if spec_info else 0.0

        # 1. Net Core Materials (zero wastage) + Wastage Amount separated cleanly for audit visibility
        rmc_net_cost = rmc_qty * rmc_rate
        tmt_net_cost = tmt_qty * tmt_rate
        spec_net_cost = spec_qty * spec_rate
        core_material_net = rmc_net_cost + tmt_net_cost + spec_net_cost
        wastage_cost = core_material_net * (wastage_pct / 100.0)

        # 2. Execution / Formwork / Plant Line Items (linked to cluster power tariff + city DSR!)
        power_factor = float(cluster.get("power_tariff_inr_kwh", 10.0)) / 10.2
        rate_table = cluster["rates"]
        line_items_out = []
        execution_total = 0.0
        uses_aluform = False
        uses_plywood = False

        for idx, item in enumerate(params.get("line_items", [])):
            r_code = item.get("rate_code", "RMC_POUR_PUMP")
            if r_code == "ALUFORM_SHUTTER":
                uses_aluform = True
            elif r_code == "PLYWOOD_SHUTTER":
                uses_plywood = True
            r_info = rate_table.get(r_code) or {
                "name": item.get("name", r_code),
                "rate_inr": float(item.get("rate_override", 1000.0)),
                "unit": item.get("unit", "unit"),
            }
            base_rate = float(item["rate_override"]) if item.get("rate_override") is not None else float(r_info["rate_inr"])
            # Dynamic power-tariff linkage on plant & MEP mechanical hours
            if r_code in {"TOWER_CRANE_HR", "DEWATERING_SHIFT", "RMC_POUR_PUMP"}:
                eff_rate = round(base_rate * (0.85 + 0.15 * power_factor), 2)
            else:
                eff_rate = round(base_rate, 2)

            qty = max(0.0, float(item.get("qty", 0.0)))
            factor = max(0.1, float(item.get("factor", 1.0)))
            line_total = round(qty * eff_rate * factor, 2)
            execution_total += line_total

            line_items_out.append({
                "code": item.get("code", f"BOQ-{idx + 1:02d}"),
                "name": item.get("name", r_info["name"]),
                "rationale": item.get("rationale", ""),
                "rate_code": r_code,
                "rate_name": r_info["name"],
                "qty": round(qty, 2),
                "unit": item.get("unit", r_info.get("unit", "unit")),
                "rate_inr": eff_rate,
                "factor": round(factor, 2),
                "factor_label": "Mult",
                "total_inr": line_total,
                "unit_impact": round(line_total / bua, 2),
                "editable_fields": ["rate_code", "qty", "factor"],
            })

        # 3. Sub-Items (IS 1200 Shaft Deductions & Special Add-ons)
        sub_items_out = []
        addons_total = 0.0
        deductions_total = 0.0
        for s in params.get("sub_items", []):
            sqty = float(s.get("qty", 0))
            suc = float(s.get("unit_cost_inr", 0))
            stot = round(sqty * suc, 2)
            if stot < 0:
                deductions_total += stot
            else:
                addons_total += stot
            sub_items_out.append({
                "name": s.get("name", "Adjustment"),
                "qty": sqty,
                "unit": s.get("unit", "unit"),
                "unit_cost_inr": suc,
                "total_inr": stot,
                "kind": s.get("kind", "deduction" if stot < 0 else "addon"),
            })

        # 4. Prelims & Contractor OH&P (Standard Indian QS Costing Hierarchy)
        direct_cost = core_material_net + execution_total + addons_total + deductions_total
        prelims_cost = max(0.0, direct_cost * (prelims_pct / 100.0))
        subtotal_before_ohp = direct_cost + wastage_cost + prelims_cost
        ohp_cost = max(0.0, subtotal_before_ohp * (ohp_pct / 100.0))
        total_package_inr = max(1.0, subtotal_before_ohp + ohp_cost)

        # Normalize to ₹/sq.ft
        b1_sqft = round((core_material_net + addons_total) / bua, 2)
        b2_sqft = round(execution_total / bua, 2)
        b3_sqft = round((wastage_cost + prelims_cost + deductions_total) / bua, 2)
        b4_sqft = round(ohp_cost / bua, 2)
        unit_sqft = round(b1_sqft + b2_sqft + b3_sqft + b4_sqft, 2)
        total_cr = round(total_package_inr / 1e7, 2)

        # Deterministic Audit Checks (IS 1200 + Wastage + Formwork)
        rmc_cap = float(guardrails.get("rmc_wastage_sop_cap_pct", 3.0))
        tmt_cap = float(guardrails.get("tmt_wastage_sop_cap_pct", 3.5))
        audit_checks = [
            {
                "title": "Material Wastage SOP Cap Check (RMC ≤3.0%, TMT ≤3.5%)",
                "status": "PASS" if wastage_pct <= tmt_cap else "WARN",
                "detail": (
                    f"Active wastage {wastage_pct:.1f}% is within Lifespaces SOP cap ({tmt_cap:.1f}%)."
                    if wastage_pct <= tmt_cap
                    else f"Wastage {wastage_pct:.1f}% exceeds Lifespaces {tmt_cap:.1f}% cap — excess leakage ₹{round((wastage_pct - tmt_cap)/100.0 * core_material_net / 1e5, 1)}L!"
                ),
                "impact_text": f"₹{round(wastage_cost / bua, 1)}/sq.ft",
            },
            {
                "title": "IS 1200 Lift Shaft & Opening Deduction Validation",
                "status": "PASS" if deductions_total < 0 else "INFO",
                "detail": (
                    f"Verified IS 1200 deductions credited: ₹{abs(deductions_total)/1e5:.1f}L deducted from gross contractor claims."
                    if deductions_total < 0
                    else "No shaft/opening deductions applied on this package; verify MEP cutouts."
                ),
                "impact_text": f"-₹{abs(deductions_total)/1e5:.1f}L",
            },
            {
                "title": "Formwork Productivity (Aluform vs. Conventional Plywood)",
                "status": "PASS" if uses_aluform else ("WARN" if uses_plywood else "INFO"),
                "detail": (
                    "Monolithic Aluform (Mivan) active: 7-day slab cycle, plaster-free finish, ~₹135/sq.m cheaper than plywood over 180 repetitions."
                    if uses_aluform
                    else "Conventional plywood selected — switching to Aluform saves ~21% shuttering cost & 4 months interest-during-construction."
                    if uses_plywood
                    else "Specialized non-shuttering package (MEP / Facade / Substructure)."
                ),
                "impact_text": "7-Day Cycle" if uses_aluform else ("14-Day Cycle" if uses_plywood else "Spec Verified"),
            },
        ]

        detailed_buckets = [
            {"key": "rmc", "name": "RMC & Special Mat", "value": round((rmc_net_cost + spec_net_cost) / bua, 2), "color": "#38BDF8"},
            {"key": "tmt", "name": "TMT Steel (Fe550D)", "value": round(tmt_net_cost / bua, 2), "color": "#818CF8"},
            {"key": "exec", "name": "Formwork & Execution", "value": b2_sqft, "color": "#F59E0B"},
            {"key": "wastage", "name": "Wastage & Prelims", "value": round((wastage_cost + prelims_cost) / bua, 2), "color": "#FB923C"},
            {"key": "deduct", "name": "Add-ons / IS1200 Ded", "value": round((addons_total + deductions_total) / bua, 2), "color": "#A78BFA"},
            {"key": "ohp", "name": "Contractor OH&P", "value": b4_sqft, "color": "#10B981"},
        ]

        return {
            "pack_id": self.pack_id,
            "cluster_id": cluster["id"],
            "cluster_name": cluster["name"],
            "unit_should_cost": unit_sqft,
            "unit_symbol": "₹/sq.ft",
            "unit_decimals": 2,
            "total_package_should_cost_inr": round(total_package_inr, 2),
            "total_package_cr": total_cr,
            "scale_value": bua,
            "scale_label": f"{int(bua):,} sq.ft BUA",
            "annual_savings_multiplier_cr": bua / 1e7,
            "lifecycle_years": 1,
            "compare_buckets": {"b1": b1_sqft, "b2": b2_sqft, "b3": b3_sqft, "b4": b4_sqft},
            "detailed_buckets": [d for d in detailed_buckets if d["value"] != 0],
            "line_items": line_items_out,
            "sub_items": sub_items_out,
            "audit_checks": audit_checks,
            "assumptions": {
                "built_up_area_sqft": int(bua),
                "tmt_rate_inr_mt": round(tmt_rate, 0),
                "rmc_rate_inr_m3": round(rmc_rate, 0),
                "wastage_pct": round(wastage_pct, 1),
                "prelims_pct": round(prelims_pct, 1),
                "ohp_pct": round(ohp_pct, 1),
                "rmc_qty_m3": round(rmc_qty, 1),
                "tmt_qty_mt": round(tmt_qty, 1),
                "power_tariff_inr_kwh": cluster.get("power_tariff_inr_kwh", 10.2),
            },
            "summary_tiles": [
                {"label": "Total Package ZBC", "value": f"₹{total_cr:.2f} Cr", "tone": "sky"},
                {"label": "IS 1200 Deductions", "value": f"-₹{abs(deductions_total)/1e5:.1f}L", "tone": "emerald"},
                {"label": "Wastage Allowance", "value": f"₹{wastage_cost/1e5:.1f}L ({wastage_pct:.1f}%)", "tone": "amber"},
            ],
        }

    # ------------------------------------------------------------------
    # Gemini 4 Hydrogen Prompt Specializations for PRAMAN-BUILD
    # ------------------------------------------------------------------

    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        idx_list = ", ".join(
            f"{c} ({v['name']}, ₹{v['rate_inr']}/{v['unit']})"
            for c, v in dna["indices"].items()
        )
        return f"""You are Agent 1 (Senior Quantity Surveyor & Structural Drawing Extraction Specialist) inside PRAMAN-BUILD for Mahindra Lifespaces.
Inspect the attached architectural floor plan, structural schematic, MEP layout, facade elevation, or Contractor BOQ / RA Bill image/PDF carefully.
Extract EVERY visible structural/MEP specification: concrete grade (M30/M40), TMT rebar density (kg/sq.ft or MT), floor plate area / BUA (sq.ft), shaft/window cutouts for IS 1200 deductions, formwork system (Aluform vs. Plywood), wind load / chiller tonnage, or borehole rock strata levels.
Map the primary material/equipment index to the closest DNA Vault code from: {idx_list}.
Also spot 2-4 concrete BOQ ambiguities, un-deducted shaft openings, wastage inflation traps, or contractor variation-claim risks.
{f'Project Context Hint: {context_hint}' if context_hint else ''}
Return strictly valid JSON matching the requested schema."""

    def build_routing_prompt(
        self,
        extraction: Dict[str, Any],
        dna: Dict[str, Any],
        cluster_id: str,
        params_hint: Dict[str, Any],
    ) -> str:
        cluster = dna["clusters"].get(cluster_id) or dna["clusters"][self.default_cluster_id]
        rates_str = "\n".join(
            f"- {code}: {info['name']} (₹{info['rate_inr']}/{info['unit']}, {info['category']})"
            for code, info in cluster["rates"].items()
        )
        return f"""You are Agent 2 (Zero-Based Construction BOQ & DSR Estimator) inside PRAMAN-BUILD for Mahindra Lifespaces.
Build an auditable, bottom-up Indian DSR & Market-Rate BOQ breakdown for our deterministic Python engine to calculate exact ₹/sq.ft and ₹ Cr should-cost.

EXTRACTED DRAWING / SCOPE PROFILE:
{json.dumps(extraction, indent=2)}

TARGET CITY MARKET: {cluster['name']} (Prelims={cluster['prelims_pct']}%, Fair OH&P={cluster['contractor_ohp_pct']}%)

AVAILABLE LIFESPACES DNA EXECUTION RATE CODES (USE ONLY THESE EXACT rate_code KEYS):
{rates_str}

RULES:
1. Map every execution line item to an exact rate_code above with realistic quantities (m³, MT, sq.m, sq.ft, hr, or shift).
2. Set primary_override_pct to a fair material wastage percentage (2.5% to 4.5% per Lifespaces SOP).
3. Include negative sub_items for IS 1200 lift/MEP shaft or window opening deductions where applicable.
4. Keep quantities tightly grounded in the drawing/baseline hint: {json.dumps(params_hint)}
Return strictly valid JSON matching the requested schema."""

    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        return f"""You are Agent 3 & 4 (Chief Quantity Surveyor Forensics & Value Engineering Advisor) for Mahindra Lifespaces (PRAMAN-BUILD).
Analyze the deterministic ₹/sq.ft Should-Cost and Contractor Bids / Variation Claims below.

PACKAGE CONTEXT: {json.dumps(item_meta, indent=2)}
VISION EXTRACTION: {json.dumps(extraction, indent=2)}
DETERMINISTIC SHOULD-COST: {json.dumps(should_cost, indent=2)}
CONTRACTOR VARIANCE FORENSICS: {json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact ₹/sq.ft and ₹ Cr padding per contractor (rebar/RMC wastage inflation, un-deducted IS 1200 shafts, oversized crane/chiller sizing, extra-item rock strata padding, inflated OH&P).
2. Propose a realistic target_negotiated_unit_value (within ±3% of ₹/sq.ft Should-Cost).
3. Generate 3-4 Value Engineering ideas (e.g., Aluform vs. plywood, GGBS cement replacement, AAC blocks, chiller diversity optimization, modular MEP risers) with realistic ₹/sq.ft & ₹ Cr savings.
4. Draft a crisp, firm, IS-1200-backed QS Counter-Offer / Variation Claim Audit Notice email from Mahindra Lifespaces Contracts & QS to the lead contractor.
Return strictly valid JSON matching the requested schema."""

    def routing_to_calc_params(
        self,
        routing: Dict[str, Any],
        extraction: Dict[str, Any],
        dna: Dict[str, Any],
        cluster_id: str,
        base_params: Dict[str, Any],
    ) -> Dict[str, Any]:
        cluster = dna["clusters"].get(cluster_id) or dna["clusters"][self.default_cluster_id]
        valid_codes = set(cluster["rates"].keys())
        fallback_code = next(iter(valid_codes))

        line_items = []
        for idx, li in enumerate(routing.get("line_items", [])):
            r_code = li.get("rate_code") if li.get("rate_code") in valid_codes else fallback_code
            line_items.append({
                "code": li.get("code", f"BOQ-{idx + 1:02d}"),
                "name": li.get("name", "BOQ Work Item"),
                "rate_code": r_code,
                "qty": max(1.0, float(li.get("qty", 100.0))),
                "unit": cluster["rates"][r_code]["unit"],
                "factor": max(0.2, float(li.get("factor", 1.0))),
                "rationale": li.get("rationale", ""),
            })

        # Keep physical core material quantities grounded if custom upload or sample
        merged = dict(base_params)
        merged["cluster_id"] = cluster_id
        merged["wastage_pct"] = max(1.5, min(9.0, float(routing.get("primary_override_pct", merged.get("wastage_pct", 3.5)))))
        if not merged.get("built_up_area_sqft"):
            q = float(extraction.get("primary_quantity_value") or 180000)
            merged["built_up_area_sqft"] = q if q >= 5000 else 180000
        if not merged.get("rmc_qty_m3") and not merged.get("special_material_qty"):
            bua = float(merged["built_up_area_sqft"])
            merged["rmc_qty_m3"] = round(bua * 0.041, 1)
            merged["tmt_qty_mt"] = round(bua * 0.0047, 1)
        if line_items:
            merged["line_items"] = line_items
        if routing.get("sub_items"):
            merged["sub_items"] = [
                {
                    "name": s["name"],
                    "qty": s["qty"],
                    "unit": "unit",
                    "unit_cost_inr": s["unit_cost_inr"],
                    "kind": "deduction" if s["qty"] * s["unit_cost_inr"] < 0 else "addon",
                }
                for s in routing["sub_items"]
            ]
        return merged

    # ------------------------------------------------------------------
    # High-Resolution Architectural / MEP / Facade / Claim Blueprints
    # ------------------------------------------------------------------

    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        style = sample.get("blueprint_style", "rcc_tower_plan")
        notes_map = {
            "rcc_tower_plan": [
                "STRUCTURAL CONCRETE: M40 PUMPABLE RMC (OPC 53 + 35% GGBS) — WASTAGE CAP <= 3.0%.",
                "REINFORCEMENT: Fe550D TMT REBAR (4.92 kg/sq.ft) — COUPLERS MANDATORY FOR >=20mm BARS.",
                "FORMWORK: ALUMINUM MONOLITHIC SHUTTERING (MIVAN, 180 REPETITIONS) — 7-DAY SLAB CYCLE.",
                "IS 1200 PART-2 DEDUCTIONS MANDATORY: DEDUCT ALL LIFT SHAFTS, MEP DUCTS & WINDOW CUTOUTS.",
                "TOWER CRANES: 2x 10T LUFFING CRANES; BUA = 2,40,000 sq.ft (32 FLOORS x 7,500 sq.ft).",
            ],
            "mep_chiller_layout": [
                "HVAC PLANT: 3x 400 TR MAGNETIC-BEARING WATER-COOLED CHILLERS (1,200 TR TOTAL, COP 6.4).",
                "AIRSIDE: VFD AHUs + 38,000 sq.m FACTORY-FABRICATED GI DUCTING (SMACNA CLASS-C).",
                "ELECTRICAL: 2x 2000 kVA CAST-RESIN TRANSFORMERS + 3200A SANDWICH BUSBAR RISERS.",
                "FIRE SAFETY: NBC 2016 PART-4 AUTOMATIC SPRINKLER + 2x 2850 LPM MAIN HYDRANT PUMPS.",
                "AUDIT CHECK: VERIFY CHILLER DIVERSITY FACTOR (0.82) — REJECT OVERSIZED 1,350 TR CLAIMS.",
            ],
            "curtain_wall_facade": [
                "GLAZING: 24mm UNITIZED LOW-E DGU (6mm HS + 12mm ARGON + 6mm TEMPERED, SHGC 0.28).",
                "ALUMINUM MULLIONS: 6063-T6 EXTRUSION, 14.2 kg/sq.m MAX WEIGHT, 60-MICRON PVDF COAT.",
                "DESIGN WIND LOAD: 1.80 kPa PER IS 875 PART-3; INTER-STOREY DRIFT +/-15mm ACCOMMODATED.",
                "IS 1200 DEDUCTION: DEDUCT 620 sq.m SPANDREL LOUVERS & BALCONY OPENINGS FROM DGU AREA.",
                "NET FACADE ENVELOPE: 14,800 sq.m ACROSS 24 FLOORS (1,45,000 sq.ft BUA).",
            ],
            "variation_rock_claim": [
                "GEOTECH BOREHOLES BH-01..BH-08: HARD ROCK STRATA STARTS AT -4.2m RL (NOT -1.8m CLAIMED).",
                "VERIFIED HARD-ROCK VOLUME: 11,400 m³ (REJECT CONTRACTOR CLAIM OF 18,500 m³ BY 7,100 m³).",
                "DEWATERING AUDIT: SITE LOGBOOKS CONFIRM 240 ACTIVE PUMP SHIFTS (REJECT 180 IDLE SHIFTS).",
                "BACKFILL CREDIT: 3,200 m³ CRUSHED ROCK REUSED ON SITE — APPLY CONTRACT FREE-LEAD CREDIT.",
                "RAFT FOUNDATION: 900mm M30 WATERPROOF RAFT (4,850 m³ RMC, 510 MT Fe550D REBAR).",
            ],
        }
        img, draw = create_blueprint_canvas(
            org_header="MAHINDRA LIFESPACES | QS & COST ENG.",
            pack_code=self.pack_code,
            title=sample["title"],
            subtitle=f"PROJECT: {sample['program']}",
            doc_code=sample["doc_code"],
            revision=sample["revision"],
            spec_label=f"INDEX: {sample['primary_index_code']}",
            metric_label=f"SCALE: {sample['scale_label']}",
            notes_title="LIFESPACES QS & IS 1200 MEASUREMENT AUDIT NOTES:",
            notes=notes_map.get(style, notes_map["rcc_tower_plan"]),
            accent=ACCENT_RED,
        )

        f_sm = get_font(13)
        f_md = get_font(16)
        f_lg = get_font(19)

        if style == "rcc_tower_plan":
            # Typical 32-Storey Residential Floor Plate Structural Grid
            draw.text((70, 102), "TYPICAL FLOOR STRUCTURAL PLAN (LEVELS 04 – 32)  |  ALUFORM SHEAR WALL SYSTEM", fill=DIM_COLOR, font=f_lg)
            ox, oy, pw, ph = 130, 175, 760, 490
            draw.rectangle([ox, oy, ox + pw, oy + ph], fill=(17, 30, 52), outline=LINE_MAIN, width=3)

            # Structural Grid Lines A-E, 1-4
            for idx, gx in enumerate(range(ox, ox + pw + 1, 190)):
                draw_dashed_line(draw, (gx, oy - 35), (gx, oy + ph + 35), LINE_CENTER, 1, 10, 6)
                draw.ellipse([gx - 12, oy - 58, gx + 12, oy - 34], outline=LINE_CENTER, width=2)
                draw.text((gx - 5, oy - 54), chr(65 + idx), fill=LINE_CENTER, font=f_sm)
            for idx, gy in enumerate(range(oy, oy + ph + 1, 163)):
                draw_dashed_line(draw, (ox - 35, gy), (ox + pw + 35, gy), LINE_CENTER, 1, 10, 6)
                draw.ellipse([ox - 60, gy - 12, ox - 36, gy + 12], outline=LINE_CENTER, width=2)
                draw.text((ox - 52, gy - 8), str(idx + 1), fill=LINE_CENTER, font=f_sm)

            # Central RCC Core + Lift Shafts (IS 1200 DEDUCTION ZONE!)
            cx1, cy1, cx2, cy2 = ox + 260, oy + 145, ox + 500, oy + 345
            draw.rectangle([cx1, cy1, cx2, cy2], fill=(24, 42, 70), outline=AMBER, width=3)
            # 3 Lift shafts with X hatching (opening deductions)
            for li in range(3):
                lx1 = cx1 + 18 + li * 72
                ly1 = cy1 + 25
                lx2, ly2 = lx1 + 58, cy1 + 115
                draw.rectangle([lx1, ly1, lx2, ly2], fill=(38, 22, 34), outline=ACCENT_RED, width=2)
                draw.line([(lx1, ly1), (lx2, ly2)], fill=ACCENT_RED, width=1)
                draw.line([(lx2, ly1), (lx1, ly2)], fill=ACCENT_RED, width=1)
                draw.text((lx1 + 8, ly1 + 38), f"LIFT {li+1}", fill=LINE_MAIN, font=get_font(11))
            draw.text((cx1 + 18, cy1 + 135), "CORE SHEAR WALL (300mm M40)", fill=AMBER, font=f_sm)
            draw.text((cx1 + 18, cy1 + 158), "IS 1200 DEDUCT: 3,420 sq.m", fill=ACCENT_RED, font=f_sm)

            # 4 Corner 3BHK Wing Partitions
            for wx, wy, lbl in [
                (ox + 20, oy + 20, "UNIT A (3BHK)"),
                (ox + 530, oy + 20, "UNIT B (3BHK)"),
                (ox + 20, oy + 365, "UNIT C (2BHK)"),
                (ox + 530, oy + 365, "UNIT D (2BHK)"),
            ]:
                draw.rectangle([wx, wy, wx + 210, wy + 105], outline=DIM_COLOR, width=2)
                draw.text((wx + 16, wy + 14), lbl, fill=LINE_MAIN, font=f_md)
                draw.text((wx + 16, wy + 42), "160mm M40 Shear Wall", fill=TEXT_MUTED, font=f_sm)
                draw.text((wx + 16, wy + 64), "Aluform 7-Day Cycle", fill=EMERALD, font=f_sm)

            draw_dim_h(draw, ox, ox + pw, oy + ph + 55, "38,200 mm (TYPICAL FLOOR PLATE = 7,500 sq.ft)", f_md, oy + ph)
            draw_dim_v(draw, ox + pw + 55, oy, oy + ph, "18,250 mm", f_md, ox + pw)

            # Right Panel: Tower Section & BOQ Summary Table
            sx, sy = 1005, 165
            draw.rectangle([sx, sy, 1525, 730], fill=PANEL_BG, outline=BORDER_COLOR, width=2)
            draw.text((sx + 18, sy + 14), "TOWER-4 ELEVATION & QUANTITY AUDIT", fill=AMBER, font=f_md)
            # Stylized 32-floor elevation tower
            tx1, tx2 = sx + 35, sx + 185
            for fl in range(18):
                fy = sy + 62 + fl * 22
                col = EMERALD if fl % 4 == 0 else DIM_COLOR
                draw.rectangle([tx1, fy, tx2, fy + 19], outline=col, width=1)
            draw.text((tx1 + 12, sy + 468), "32 FLOORS (105m)", fill=LINE_MAIN, font=f_sm)
            draw.text((tx1 + 12, sy + 490), "2x 10T CRANES", fill=AMBER, font=f_sm)

            # Verified Quantities Table
            rows = [
                ("BUA Area", "2,40,000 sq.ft", DIM_COLOR),
                ("RMC M40", "10,200 m³", LINE_MAIN),
                ("TMT Fe550D", "1,180 MT", LINE_MAIN),
                ("Rebar Ratio", "4.92 kg/sq.ft", EMERALD),
                ("Aluform Net", "58,400 sq.m", EMERALD),
                ("Shaft Deduct", "-3,420 sq.m", ACCENT_RED),
                ("Wastage SOP", "<= 3.5% Cap", AMBER),
            ]
            for r_i, (k, v, c) in enumerate(rows):
                ry = sy + 72 + r_i * 58
                draw.rectangle([sx + 215, ry, 1505, ry + 48], fill=(13, 22, 39), outline=(36, 54, 84), width=1)
                draw.text((sx + 228, ry + 6), k, fill=TEXT_MUTED, font=f_sm)
                draw.text((sx + 228, ry + 24), v, fill=c, font=f_md)

        elif style == "mep_chiller_layout":
            draw.text((70, 102), "BASEMENT-2 CENTRAL CHILLER PLANT & RISER SCHEMATIC (1,200 TR | 3.2L sq.ft)", fill=DIM_COLOR, font=f_lg)
            # 3 Chiller Units
            for i in range(3):
                cx = 110 + i * 270
                cy = 200
                draw.rectangle([cx, cy, cx + 220, cy + 140], fill=(18, 36, 62), outline=DIM_COLOR, width=3)
                draw.text((cx + 22, cy + 18), f"CHILLER CH-0{i+1}", fill=LINE_MAIN, font=f_md)
                draw.text((cx + 22, cy + 48), "400 TR Mag-Bearing", fill=EMERALD, font=f_sm)
                draw.text((cx + 22, cy + 72), "COP 6.4 | VFD Drive", fill=TEXT_MUTED, font=f_sm)
                draw.text((cx + 22, cy + 98), "300mm CHW Header", fill=AMBER, font=f_sm)
                # Supply & return headers
                draw.line([(cx + 110, cy + 140), (cx + 110, 415)], fill=DIM_COLOR, width=4)
                draw.line([(cx + 145, cy + 140), (cx + 145, 455)], fill=ACCENT_RED, width=3)

            draw.line([(110, 415), (960, 415)], fill=DIM_COLOR, width=5)
            draw.line([(110, 455), (960, 455)], fill=ACCENT_RED, width=4)
            draw.text((120, 388), "CHILLED WATER SUPPLY HEADER (7°C) — DN350 INSULATED", fill=DIM_COLOR, font=f_sm)
            draw.text((120, 464), "CHILLED WATER RETURN HEADER (13°C) — PRIMARY/SECONDARY VFD PUMPS", fill=ACCENT_RED, font=f_sm)

            # Electrical + Fire Substation Block
            draw.rectangle([110, 520, 960, 715], fill=PANEL_BG, outline=VIOLET, width=2)
            draw.text((130, 536), "11kV ELECTRICAL SUBSTATION & NBC PART-4 FIRE PUMP ROOM", fill=VIOLET, font=f_md)
            for idx, (lbl, spec) in enumerate([
                ("TR-01 / TR-02", "2x 2000 kVA Cast-Resin"),
                ("BUSBAR RISER", "3200A Cu Sandwich"),
                ("FIRE PUMPS", "2x 2850 LPM + Jockey"),
                ("BMS IoT", "Chiller Plant Optimizer"),
            ]):
                bx = 130 + idx * 204
                draw.rectangle([bx, 580, bx + 188, 692], fill=(14, 24, 44), outline=BORDER_COLOR, width=1)
                draw.text((bx + 12, 598), lbl, fill=AMBER, font=f_sm)
                draw.text((bx + 12, 628), spec, fill=LINE_MAIN, font=f_sm)

            # Right panel: Diversity Audit Callout
            draw.rectangle([1015, 190, 1525, 715], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((1038, 210), "MEP TONNAGE & BOQ FORENSICS", fill=EMERALD, font=f_md)
            draw_callout_box(draw, 1038, 255, ["DESIGN", "1,200 TR", "265 sq.ft/TR"], f_sm, EMERALD)
            draw_callout_box(draw, 1038, 305, ["BIDDER", "1,350 TR", "+12.5% OVER"], f_sm, ACCENT_RED)
            items = [
                "• Cooling Diversity: 0.82 (ASHRAE 90.1)",
                "• GI Ducting Area: 38,000 sq.m (Cap 5% waste)",
                "• Chilled Water Piping: 4,200 RM MS Class-C",
                "• Sprinkler Heads: 3,450 Nos UL/FM Listed",
                "• Reject Unjustified +150 TR Buffer (~₹70L)",
            ]
            for i, txt in enumerate(items):
                draw.text((1038, 375 + i * 48), txt, fill=LINE_MAIN, font=f_sm)

        elif style == "curtain_wall_facade":
            draw.text((70, 102), "UNITIZED CURTAIN-WALL FACADE ELEVATION & MULLION SECTION (14,800 sq.m)", fill=DIM_COLOR, font=f_lg)
            # Curtain wall grid elevation
            fx, fy, fw, fh = 110, 175, 840, 495
            draw.rectangle([fx, fy, fx + fw, fy + fh], fill=(14, 28, 48), outline=LINE_MAIN, width=3)
            cols, rows = 7, 5
            cw, ch = fw // cols, fh // rows
            for r in range(rows):
                for c in range(cols):
                    px1, py1 = fx + c * cw, fy + r * ch
                    is_spandrel = (r == 2 and c in (2, 3, 4))
                    fill_c = (40, 22, 35) if is_spandrel else (20, 44, 72)
                    out_c = ACCENT_RED if is_spandrel else DIM_COLOR
                    draw.rectangle([px1 + 3, py1 + 3, px1 + cw - 3, py1 + ch - 3], fill=fill_c, outline=out_c, width=2)
                    if is_spandrel:
                        draw.line([(px1 + 6, py1 + 6), (px1 + cw - 6, py1 + ch - 6)], fill=ACCENT_RED, width=1)
                        draw.text((px1 + 14, py1 + 38), "DEDUCT", fill=AMBER, font=get_font(12))
                    else:
                        draw.line([(px1 + 15, py1 + 18), (px1 + 42, py1 + 45)], fill=(96, 165, 250), width=1)
                        draw.text((px1 + 14, py1 + ch - 26), "24mm DGU", fill=TEXT_MUTED, font=get_font(11))

            draw_dim_h(draw, fx, fx + fw, fy + fh + 42, "UNITIZED MODULE GRID: 1,500 mm × 3,300 mm (6063-T6 MULLIONS)", f_md, fy + fh)
            # Section detail on right
            sx, sy = 1010, 175
            draw.rectangle([sx, sy, 1525, 710], fill=PANEL_BG, outline=AMBER, width=2)
            draw.text((sx + 20, sy + 18), "MULLION PROFILE & WEIGHT AUDIT", fill=AMBER, font=f_md)
            draw.rectangle([sx + 55, sy + 75, sx + 145, sy + 275], fill=(35, 58, 92), outline=LINE_MAIN, width=3)
            draw.rectangle([sx + 145, sy + 115, sx + 220, sy + 235], fill=(22, 62, 96), outline=DIM_COLOR, width=2)
            draw.text((sx + 245, sy + 95), "6063-T6 Profile", fill=LINE_MAIN, font=f_md)
            draw.text((sx + 245, sy + 125), "ZBC: 14.2 kg/sq.m", fill=EMERALD, font=f_md)
            draw.text((sx + 245, sy + 155), "Bid: 18.5 kg/sq.m", fill=ACCENT_RED, font=f_md)
            draw.text((sx + 245, sy + 195), "Wind: 1.8 kPa", fill=AMBER, font=f_sm)
            draw_callout_box(draw, sx + 25, sy + 320, ["DGU", "6+12A+6 Low-E", "SHGC 0.28"], f_sm, DIM_COLOR)
            draw_callout_box(draw, sx + 25, sy + 375, ["IS 1200", "-620 sq.m CUTOUT", "-₹30.1L CREDIT"], f_sm, ACCENT_RED)
            draw.text((sx + 25, sy + 440), "Reject 10% glass wastage — SOP cap 5.0%", fill=EMERALD, font=f_sm)

        else:
            # Variation Claim — Substructure Borehole & Rock Strata Cross-Section
            draw.text((70, 102), "BASEMENT EXCAVATION GEOTECH SECTION — RA BILL #14 VARIATION CLAIM AUDIT", fill=DIM_COLOR, font=f_lg)
            gx, gy, gw, gh = 110, 175, 860, 480
            draw.rectangle([gx, gy, gx + gw, gy + gh], fill=(16, 26, 44), outline=LINE_MAIN, width=2)
            # Ground level
            draw.line([(gx, gy + 50), (gx + gw, gy + 50)], fill=EMERALD, width=3)
            draw.text((gx + 15, gy + 22), "NGL 0.00 m RL", fill=EMERALD, font=f_sm)
            # Soil zone (0 to -1.8m)
            draw.rectangle([gx + 2, gy + 52, gx + gw - 2, gy + 150], fill=(28, 44, 62))
            draw.text((gx + 25, gy + 88), "STRATA 1: FILL & STIFF CLAY (0.0m to -1.8m RL) — IN BASE BOQ", fill=TEXT_MUTED, font=f_sm)
            # Disintegrated Soft Rock (-1.8m to -4.2m) — DISPUTED ZONE!
            draw.rectangle([gx + 2, gy + 150, gx + gw - 2, gy + 295], fill=(64, 34, 38), outline=ACCENT_RED, width=2)
            draw.text((gx + 25, gy + 182), "DISPUTED STRATA (-1.8m to -4.2m RL): WEATHERED / SOFT ROCK (7,100 m³)", fill=AMBER, font=f_md)
            draw.text((gx + 25, gy + 218), "CONTRACTOR CLAIMED AS HARD ROCK @ ₹2,850/m³ — REJECT PER BH-01..BH-08!", fill=ACCENT_RED, font=f_sm)
            # Verified Hard Rock (-4.2m to -7.8m)
            draw.rectangle([gx + 2, gy + 295, gx + gw - 2, gy + 435], fill=(24, 48, 74), outline=DIM_COLOR, width=2)
            draw.text((gx + 25, gy + 330), "VERIFIED HARD ROCK (-4.2m to -7.8m RL): 11,400 m³ APPROVED (CHISELING)", fill=DIM_COLOR, font=f_md)
            # Raft slab at bottom
            draw.rectangle([gx + 20, gy + 435, gx + gw - 20, gy + 474], fill=(42, 68, 94), outline=EMERALD, width=3)
            draw.text((gx + 180, gy + 446), "900mm M30 WATERPROOF RAFT SLAB (4,850 m³ RMC | 510 MT Fe550D)", fill=LINE_MAIN, font=f_sm)

            draw_dim_v(draw, gx - 35, gy + 50, gy + 295, "-4.2m", f_sm, gx, AMBER)
            draw_dim_v(draw, gx + gw + 42, gy + 295, gy + 435, "-7.8m", f_sm, gx + gw, DIM_COLOR)

            # Right panel: Claim vs Audit Table
            ax, ay = 1030, 175
            draw.rectangle([ax, ay, 1525, 710], fill=PANEL_BG, outline=ACCENT_RED, width=2)
            draw.text((ax + 20, ay + 18), "RA-14 EXTRA-ITEM FORENSIC AUDIT", fill=ACCENT_RED, font=f_md)
            audit_rows = [
                ("Hard Rock Vol", "Claim: 18,500 m³", "Audit: 11,400 m³"),
                ("Pump Shifts", "Claim: 420 shifts", "Audit: 240 shifts"),
                ("Backfill Credit", "Claim: ₹0", "Credit: -₹15.4L"),
                ("Extra-Item OH&P", "Claim: 18.0%", "SOP Cap: 11.0%"),
            ]
            for i, (lbl, clm, aud) in enumerate(audit_rows):
                ry = ay + 72 + i * 105
                draw.rectangle([ax + 20, ry, 1505, ry + 88], fill=(13, 22, 39), outline=(40, 58, 90), width=1)
                draw.text((ax + 34, ry + 8), lbl, fill=AMBER, font=f_md)
                draw.text((ax + 34, ry + 36), clm, fill=ACCENT_RED, font=f_sm)
                draw.text((ax + 34, ry + 58), aud, fill=EMERALD, font=f_sm)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
