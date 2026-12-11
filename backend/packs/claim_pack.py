"""
PRAMAN-CLAIM Vertical Pack — Auto/Farm After-Sales Warranty & Motor Insurance
Claim Forensics for Mahindra Auto/Farm Warranty & Mahindra Insurance Brokers (MIBL).

Handles Vehicle/Tractor Damage Photos, Dealer Workshop Estimates, Warranty Job Cards,
and Surveyor Assessments with 100% deterministic Mahindra FRT Manual & Repair-vs-Replace
SOP math (Zero LLM Arithmetic).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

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


class ClaimPack(VerticalPack):
    pack_id = "claim"
    pack_code = "PRAMAN-CLAIM"
    name = "Auto/Farm Warranty & Insurance Claims"
    short_name = "CLAIM"
    mahindra_entity = "Auto/Farm Warranty & MIBL"
    external_b2b_market = "Motor Insurers, Auto OEMs & TPAs (ICICI Lombard, HDFC ERGO, Bajaj Allianz, Tata Motors)"
    tagline = "Photo-to-SOP Damage Forensics, Non-Overlapping FRT Labor Audit & Dealer Settlement Engine"
    badge = "WARRANTY & INSURANCE"
    accent_color = "#10B981"
    icon = "ShieldCheck"
    display_order = 3

    primary_unit_label = "₹/claim"
    scale_unit_label = "claims/yr"
    cluster_label = "City Tier / Hub"
    default_cluster_id = "tier1_metro"

    bucket_labels = {
        "b1": "Approved OEM Parts",
        "b2": "Non-Overlapping FRT Labor",
        "b3": "Paint & Consumables",
        "b4": "Dealer Handling & Margin",
    }

    entity_labels = {
        "item_singular": "Claim File",
        "item_plural": "Warranty & Motor Claims",
        "vendor_singular": "Dealer / Assessor",
        "vendor_plural": "Dealer Claim & Surveyor",
        "line_items_title": "Inspectable Non-Overlapping FRT Labor & Booth Schedule",
        "dna_rates_title": "City-Tier FRT Labor, Diagnostic & Paint Booth Rates",
        "dna_indices_title": "OEM Genuine Parts & 3-Coat Metallic Paint Rate Master",
        "ve_title": "SOP Leakage Prevention & Repair-vs-Replace Interventions",
        "doc_viewer_title": "Annotated Damage-Zone & Warranty Job-Card Viewer",
        "extraction_title": "Gemini 4 Hydrogen Damage Photo & Job-Card Forensics",
        "email_title": "Mahindra Warranty / MIBL — Dealer Settlement Audit Notice",
        "upload_hint": "Drop any vehicle/tractor damage photo, workshop estimate, warranty job card, or surveyor PDF.",
        "quote_input_label": "Submitted Claim (₹/claim)",
        "scale_input_label": "Annual Claim Volume (claims/yr)",
    }

    sliders_config = [
        {
            "key": "oem_discount_pct",
            "label": "OEM Part Rate / Repair Recovery",
            "unit": "%",
            "min": 0,
            "max": 35,
            "step": 1,
            "color": "sky",
            "assumption_key": "oem_discount_pct",
        },
        {
            "key": "labor_rate_override",
            "label": "City FRT Labor Rate",
            "unit": "₹/hr",
            "min": 500,
            "max": 1800,
            "step": 50,
            "color": "emerald",
            "assumption_key": "labor_rate_inr_hr",
        },
        {
            "key": "paint_factor_pct",
            "label": "Paint Blend & Material Factor",
            "unit": "%",
            "min": 70,
            "max": 130,
            "step": 5,
            "color": "amber",
            "assumption_key": "paint_factor_pct",
        },
        {
            "key": "sop_strictness_pct",
            "label": "Repair-vs-Replace SOP Enforcement",
            "unit": "%",
            "min": 50,
            "max": 100,
            "step": 5,
            "color": "cyan",
            "assumption_key": "sop_strictness_pct",
        },
        {
            "key": "annual_claim_volume",
            "label": "Similar Annual Claims Volume",
            "unit": "claims/yr",
            "min": 500,
            "max": 25000,
            "step": 500,
            "color": "rose",
            "assumption_key": "annual_claim_volume",
        },
    ]

    copilot_quick_prompts = [
        "List every Repair-vs-Replace SOP violation and overlapping FRT R&I hour stripped from the dealer's submitted claim.",
        "Calculate the annual ₹ Cr warranty & MIBL motor loss-ratio impact across similar claims if SOP enforcement slips from 100% to 75%.",
        "Draft a firm, policy-cited Settlement Audit Notice to the dealer rejecting undamaged assembly replacements and unverified ADAS / HV add-ons.",
        "Compare Tier-1 Metro vs. Tier-2 Regional FRT labor & 3-coat paint booth settlement benchmarks for this repair job card.",
    ]

    strategic_advantages = [
        {
            "issue": "1. Unnecessary Full-Assembly Replacement vs. Repair SOP",
            "solution": "Gemini 4 Hydrogen inspects damage zones while Python enforces child-part & dent-repair SOPs (stopping ₹18k–₹45k/claim parts padding).",
        },
        {
            "issue": "2. Overlapping FRT R&I Labor Double-Billing",
            "solution": "Deterministically strips overlapping Remove & Install (R&I) hours already included in parent panel or gearbox overhaul FRT codes.",
        },
        {
            "issue": "3. Photo-to-Claim Mismatch & Phantom Paint Panel Billing",
            "solution": "Cross-checks damage photos against claimed parts, ADAS brackets, HV battery housings, and adjacent blend panels before approval.",
        },
        {
            "issue": "4. Multi-Tier Auto SUV, EV & Rural Tractor Coverage",
            "solution": "City-tier DNA covers Tier-1 Metro SUVs/EVs (XUV700, BE 6e), Tier-2 Thar Roxx bodyshops, and Tier-3 rural Arjun Novo tractor hubs.",
        },
        {
            "issue": "5. Instant Portfolio Loss-Ratio Simulation (₹ Cr/yr)",
            "solution": "Warranty & MIBL heads simulate OEM recovery %, FRT labor rates, and SOP enforcement across 500–25,000 annual claims in <25ms.",
        },
    ]

    def get_default_dna(self) -> Dict[str, Any]:
        return {
            "organization": "Mahindra Auto/Farm Warranty & MIBL — Sovereign Claim & FRT DNA",
            "pack_id": "claim",
            "currency": "INR",
            "version": "2026.12-FRT-SOP-V4",
            "clusters": {
                "tier1_metro": {
                    "id": "tier1_metro",
                    "name": "Tier-1 Metro — Mumbai / Delhi NCR / Bengaluru",
                    "division": "Metro Authorized Bodyshop & EV Service Network",
                    "labor_rate_inr_hr": 1250.0,
                    "paint_panel_inr": 5800.0,
                    "dealer_handling_pct": 6.0,
                    "default_oem_discount_pct": 10.0,
                    "rates": {
                        "FRT_BODY_REPAIR": {"name": "Sheet-Metal Denting, Pulling & Structural Alignment (FRT)", "rate_inr": 1250.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_R_AND_I": {"name": "Non-Overlapping Component Remove & Install (R&I FRT)", "rate_inr": 1180.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_PAINT_BOOTH": {"name": "3-Coat Metallic Paint Booth, Primer & Oven Bake", "rate_inr": 5800.0, "unit": "panel", "category": "Paint & Consumables"},
                        "FRT_ADAS_CALIB": {"name": "Static/Dynamic ADAS Radar & Front Camera Calibration", "rate_inr": 4200.0, "unit": "job", "category": "FRT Labor"},
                        "FRT_GEARBOX_OVERHAUL": {"name": "Transmission / PTO Gearbox Strip, Bearing & Re-Shim", "rate_inr": 1350.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_HV_DIAGNOSTIC": {"name": "EV High-Voltage Isolation, SOH Scan & Thermal Pressure Test", "rate_inr": 1650.0, "unit": "hr", "category": "FRT Labor"},
                    },
                },
                "tier2_city": {
                    "id": "tier2_city",
                    "name": "Tier-2 Regional — Pune / Indore / Jaipur",
                    "division": "Regional Authorized SUV & LCV Bodyshop Network",
                    "labor_rate_inr_hr": 960.0,
                    "paint_panel_inr": 4650.0,
                    "dealer_handling_pct": 5.5,
                    "default_oem_discount_pct": 10.0,
                    "rates": {
                        "FRT_BODY_REPAIR": {"name": "Sheet-Metal Denting, Pulling & Structural Alignment (FRT)", "rate_inr": 960.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_R_AND_I": {"name": "Non-Overlapping Component Remove & Install (R&I FRT)", "rate_inr": 910.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_PAINT_BOOTH": {"name": "3-Coat Metallic Paint Booth, Primer & Oven Bake", "rate_inr": 4650.0, "unit": "panel", "category": "Paint & Consumables"},
                        "FRT_ADAS_CALIB": {"name": "Static/Dynamic ADAS Radar & Front Camera Calibration", "rate_inr": 3600.0, "unit": "job", "category": "FRT Labor"},
                        "FRT_GEARBOX_OVERHAUL": {"name": "Transmission / PTO Gearbox Strip, Bearing & Re-Shim", "rate_inr": 1050.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_HV_DIAGNOSTIC": {"name": "EV High-Voltage Isolation, SOH Scan & Thermal Pressure Test", "rate_inr": 1350.0, "unit": "hr", "category": "FRT Labor"},
                    },
                },
                "tier3_agri_hub": {
                    "id": "tier3_agri_hub",
                    "name": "Tier-3 / Rural Tractor & Farm Hub — Nashik / Ludhiana / Guntur",
                    "division": "Mahindra Farm Equipment Sector (FES) Warranty Hub",
                    "labor_rate_inr_hr": 680.0,
                    "paint_panel_inr": 3400.0,
                    "dealer_handling_pct": 5.0,
                    "default_oem_discount_pct": 12.0,
                    "rates": {
                        "FRT_BODY_REPAIR": {"name": "Sheet-Metal Hood / Fender Straightening & Welding (FRT)", "rate_inr": 680.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_R_AND_I": {"name": "Non-Overlapping Tractor Sub-Assembly R&I (FRT)", "rate_inr": 640.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_PAINT_BOOTH": {"name": "OEM Tractor Enamel Primer & Touch-Up Booth", "rate_inr": 3400.0, "unit": "panel", "category": "Paint & Consumables"},
                        "FRT_ADAS_CALIB": {"name": "Electronic ECU / Sensor Diagnostic Calibration", "rate_inr": 2800.0, "unit": "job", "category": "FRT Labor"},
                        "FRT_GEARBOX_OVERHAUL": {"name": "Tractor PTO / Transmission Split, Bearing & Seal Overhaul", "rate_inr": 740.0, "unit": "hr", "category": "FRT Labor"},
                        "FRT_HV_DIAGNOSTIC": {"name": "Tractor Electrical Harness & Alternator Load Audit", "rate_inr": 1050.0, "unit": "hr", "category": "FRT Labor"},
                    },
                },
            },
            "indices": {
                "OEM_FENDER_PANEL": {
                    "code": "OEM_FENDER_PANEL",
                    "name": "XUV700 / SUV Front-Left Fender Stamped OEM Panel",
                    "rate_inr": 14800.0,
                    "unit": "unit",
                    "sop_rule": "Replace if crease >35% or flange torn",
                    "index_source": "M&M Genuine Spare Parts MRP Master Q4-2026",
                },
                "OEM_BUMPER_ADAS": {
                    "code": "OEM_BUMPER_ADAS",
                    "name": "Front Bumper Fascia + Lower Grille + Radar Bracket",
                    "rate_inr": 26500.0,
                    "unit": "unit",
                    "sop_rule": "Repair fascia if crack <80mm; never replace intact radar sensor",
                    "index_source": "M&M Genuine Parts & MIBL Cashless Tariff",
                },
                "OEM_REAR_QUARTER": {
                    "code": "OEM_REAR_QUARTER",
                    "name": "Thar Roxx / SUV Rear Quarter Structural Side Panel",
                    "rate_inr": 32400.0,
                    "unit": "unit",
                    "sop_rule": "Pull & spot-weld repair if structural C-pillar unbent",
                    "index_source": "M&M Auto Bodyshop OEM Rate Card",
                },
                "OEM_TAILGATE_ASSY": {
                    "code": "OEM_TAILGATE_ASSY",
                    "name": "Thar Roxx Rear Swing Tailgate Shell + Hinge Carrier",
                    "rate_inr": 28900.0,
                    "unit": "unit",
                    "sop_rule": "Repair outer skin & replace hinge bush only; reject full shell swap",
                    "index_source": "M&M Auto Genuine Parts Master",
                },
                "TRACTOR_PTO_BEARING_KIT": {
                    "code": "TRACTOR_PTO_BEARING_KIT",
                    "name": "Arjun Novo 605 DI PTO Shaft, Tapered Bearings & Oil-Seal Child Kit",
                    "rate_inr": 11400.0,
                    "unit": "kit",
                    "sop_rule": "Mandatory child-part kit overhaul; reject full PTO gearbox casing swap",
                    "index_source": "Mahindra FES Warranty Parts Catalogue",
                },
                "EV_SKID_SHIELD": {
                    "code": "EV_SKID_SHIELD",
                    "name": "BE 6e High-Strength Aluminum HV Battery Underbody Skid Shield",
                    "rate_inr": 34200.0,
                    "unit": "unit",
                    "sop_rule": "Replace sacrificial skid shield + manifold elbow; reject HV pack shell swap",
                    "index_source": "Mahindra Born-EV INGLO Parts Master",
                },
                "PAINT_METALLIC_3COAT": {
                    "code": "PAINT_METALLIC_3COAT",
                    "name": "OEM 3-Coat Metallic Basecoat + Clearcoat + Oven Bake Booth",
                    "rate_inr": 5800.0,
                    "unit": "panel",
                    "sop_rule": "Max 0.5x blend rate on adjacent panels; zero double-priming",
                    "index_source": "MIBL / PPG-AkzoNobel Cashless Paint Matrix",
                },
            },
            "commercial_guardrails": {
                "max_acceptable_variance_pct": 8.0,
                "max_dealer_handling_pct": 6.5,
                "overlapping_frt_zero_tolerance": True,
                "child_part_sop_mandatory": True,
                "paint_blend_cap_factor": 0.5,
            },
        }

    def get_samples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "claim-xuv700-front-collision",
                "doc_code": "MIBL-T1-XUV700-CLM8841",
                "title": "XUV700 AX7 Front-Left Fender, Bumper & ADAS Radar Claim",
                "program": "MIBL Cashless Motor Claim — XUV700 AX7L (Mumbai Metro Tier-1)",
                "division": "MIBL Motor Claims & Auto Bodyshop Audit",
                "category": "SUV Front-Left Collision & ADAS Calibration",
                "cluster_id": "tier1_metro",
                "primary_index_code": "OEM_BUMPER_ADAS",
                "scale_value": 8500,
                "scale_label": "8,500 similar claims/yr",
                "rfq_id": "CLM-MIBL-2026-8841",
                "revision": "SOP AUDIT V4 (FRT / IIB)",
                "blueprint_style": "claim_xuv700_front",
                "summary": (
                    "XUV700 AX7L low-speed urban corner impact (18 km/h): LH front fender creased beyond 40% (approve OEM replacement), "
                    "bumper fascia cracked near LH fog bezel (approve fascia + bracket), but dealer also claimed undamaged ₹38,500 ADAS "
                    "millimeter-wave radar module, RH headlamp assembly, 4.5 overlapping R&I labor hours, and 4 full paint panels."
                ),
                "baseline_params": {
                    "cluster_id": "tier1_metro",
                    "annual_claim_volume": 8500,
                    "oem_discount_pct": 10.0,
                    "paint_factor_pct": 100.0,
                    "sop_strictness_pct": 100.0,
                    "disputed_replace_vs_repair_inr": 24800.0,
                    "overlapping_frt_hrs": 4.5,
                    "photo_mismatch_flags": [
                        "ADAS radar sensor face & connector intact in pre-teardown photos — only bracket alignment + static calibration required (reject ₹38,500 module swap).",
                        "RH headlamp lens & mounting tabs show zero impact stress — photo mismatch flagged on dealer estimate.",
                    ],
                    "sop_violation_summary": "Dealer billed full ADAS radar unit + RH headlamp + unblended hood repaint instead of LH fender/bumper repair SOP.",
                    "line_items": [
                        {"code": "FRT-01", "name": "LH Front Fender Replace, Apron Edge Straighten & Gap Alignment", "rate_code": "FRT_BODY_REPAIR", "qty": 3.5, "unit": "hr", "factor": 1.0, "rationale": "Mahindra FRT code B-114: 3.5 hrs verified (stripped 1.5 hrs duplicate apron pull)."},
                        {"code": "FRT-02", "name": "Front Bumper Fascia, Grille & Fog Lamp Non-Overlapping R&I", "rate_code": "FRT_R_AND_I", "qty": 2.4, "unit": "hr", "factor": 1.0, "rationale": "FRT B-102 net of fender overlap (stripped 3.0 hrs overlapping R&I)."},
                        {"code": "FRT-03", "name": "Static ADAS Radar Aiming & Front Camera Target Calibration", "rate_code": "FRT_ADAS_CALIB", "qty": 1.0, "unit": "job", "factor": 1.0, "rationale": "Mandatory post-bumper bracket alignment check; sensor itself undamaged."},
                        {"code": "FRT-04", "name": "3-Coat Metallic Paint Booth (LH Fender + Bumper + 0.5x Hood Blend)", "rate_code": "FRT_PAINT_BOOTH", "qty": 2.5, "unit": "panel", "factor": 1.0, "rationale": "2.0 full panels + 0.5 blend factor (rejected 4.0 full panels claimed)."},
                    ],
                    "sub_items": [
                        {"name": "LH Front Fender Stamped OEM Panel (M&M Genuine)", "qty": 1, "unit": "unit", "unit_cost_inr": 14800.0, "kind": "part"},
                        {"name": "Front Bumper Fascia + LH Fog Bezel + Radar Bracket (Excl. Sensor)", "qty": 1, "unit": "unit", "unit_cost_inr": 26500.0, "kind": "part"},
                        {"name": "LH Wheel-Arch Liner, Clips & Fastener Child Kit", "qty": 1, "unit": "kit", "unit_cost_inr": 3800.0, "kind": "part"},
                        {"name": "3M Structural Adhesive, Sealer & Masking Consumables", "qty": 1, "unit": "lot", "unit_cost_inr": 2400.0, "kind": "consumable"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "SUR-01",
                        "vendor_name": "External Surveyor Preliminary Assessment",
                        "location": "Mumbai Metro (Tier-1)",
                        "lead_time_label": "4 Days",
                        "quoted_unit_value": 81800.0,
                        "b1": 46200.0,
                        "b2": 13400.0,
                        "b3": 17200.0,
                        "b4": 5000.0,
                        "vendor_notes": "Allowed partial bumper harness + 3.5 full paint panels + 2.0 overlapping FRT hours before PRAMAN SOP audit.",
                    },
                    {
                        "vendor_id": "DLR-01",
                        "vendor_name": "Dealer Bodyshop Submitted Claim Estimate",
                        "location": "Mumbai Metro (Tier-1)",
                        "lead_time_label": "6 Days",
                        "quoted_unit_value": 97400.0,
                        "b1": 55600.0,
                        "b2": 16800.0,
                        "b3": 19200.0,
                        "b4": 5800.0,
                        "vendor_notes": "Claims full ADAS radar replacement, undamaged RH headlamp, 4.5 overlapping FRT hours & 4 full paint panels.",
                    },
                ],
            },
            {
                "id": "claim-thar-roxx-rear-quarter",
                "doc_code": "MIBL-T2-THARRX-CLM5102",
                "title": "Thar Roxx 4x4 Rear Quarter Panel, Tailgate & 3-Coat Paint Claim",
                "program": "MIBL Motor Claim — Thar Roxx MX5 4x4 (Pune Regional Tier-2)",
                "division": "MIBL Motor Claims — Regional Bodyshop Audit",
                "category": "Rear-Right Quarter Impact & Tailgate Repair-vs-Replace",
                "cluster_id": "tier2_city",
                "primary_index_code": "OEM_REAR_QUARTER",
                "scale_value": 6200,
                "scale_label": "6,200 similar claims/yr",
                "rfq_id": "CLM-MIBL-2026-5102",
                "revision": "SOP AUDIT V4 (BODY / PAINT)",
                "blueprint_style": "claim_thar_roxx_rear",
                "summary": (
                    "Thar Roxx 4x4 rear-right backing impact into concrete bollard: RH rear quarter panel heavily creased near "
                    "wheel arch (approve OEM quarter panel), rear bumper corner & tail lamp broken, but rear swing tailgate has only "
                    "a 65mm shallow outer-skin dent (SOP mandates dent-pull repair + hinge bush, rejecting ₹28,900 tailgate shell swap)."
                ),
                "baseline_params": {
                    "cluster_id": "tier2_city",
                    "annual_claim_volume": 6200,
                    "oem_discount_pct": 10.0,
                    "paint_factor_pct": 100.0,
                    "sop_strictness_pct": 100.0,
                    "disputed_replace_vs_repair_inr": 26400.0,
                    "overlapping_frt_hrs": 3.8,
                    "photo_mismatch_flags": [
                        "Rear tailgate inner reinforcement & spare-wheel carrier frame unbent in laser-gauge photo — 65mm skin dent is Repairable under M&M Body SOP (reject ₹28,900 shell replacement).",
                        "Dealer billed full roof-rail repaint despite impact confined below beltline.",
                    ],
                    "sop_violation_summary": "Dealer proposed full tailgate shell replacement + 5 paint panels instead of skin dent-pull repair & 2.5-panel booth schedule.",
                    "line_items": [
                        {"code": "FRT-01", "name": "RH Rear Quarter Cut-Weld, Spot-Weld Seal & Tailgate Skin Pull", "rate_code": "FRT_BODY_REPAIR", "qty": 6.5, "unit": "hr", "factor": 1.0, "rationale": "FRT B-308 (4.5h quarter weld) + B-321 (2.0h tailgate skin repair)."},
                        {"code": "FRT-02", "name": "Rear Bumper, Tail Lamp, Spare Carrier & Trim Non-Overlap R&I", "rate_code": "FRT_R_AND_I", "qty": 2.8, "unit": "hr", "factor": 1.0, "rationale": "Stripped 3.8 hrs overlapping glass, trim & carrier R&I double-billed."},
                        {"code": "FRT-03", "name": "3-Coat Metallic Paint Booth (RH Quarter + Tailgate + 0.5x Bumper)", "rate_code": "FRT_PAINT_BOOTH", "qty": 2.5, "unit": "panel", "factor": 1.0, "rationale": "Tier-2 Pune booth tariff ₹4,650/panel; rejected phantom roof-rail paint."},
                    ],
                    "sub_items": [
                        {"name": "Thar Roxx RH Rear Quarter Structural Body Panel (OEM)", "qty": 1, "unit": "unit", "unit_cost_inr": 32400.0, "kind": "part"},
                        {"name": "Rear Bumper RH Corner End-Cap + LED Tail Lamp Assembly", "qty": 1, "unit": "set", "unit_cost_inr": 11800.0, "kind": "part"},
                        {"name": "Tailgate Hinge Bush Kit & Weatherstrip Seal (Child Parts)", "qty": 1, "unit": "kit", "unit_cost_inr": 2600.0, "kind": "part"},
                        {"name": "Spot-Weld Primer, Cavity Wax & Seam Sealer Consumables", "qty": 1, "unit": "lot", "unit_cost_inr": 2900.0, "kind": "consumable"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "SUR-02",
                        "vendor_name": "Regional Surveyor Assessment (Pune)",
                        "location": "Pune Regional (Tier-2)",
                        "lead_time_label": "5 Days",
                        "quoted_unit_value": 78200.0,
                        "b1": 49500.0,
                        "b2": 10800.0,
                        "b3": 13500.0,
                        "b4": 4400.0,
                        "vendor_notes": "Allowed partial tailgate reinforcement replacement and 3.0 full paint panels without blend discount.",
                    },
                    {
                        "vendor_id": "DLR-02",
                        "vendor_name": "Authorized Dealer Bodyshop Claim",
                        "location": "Pune Regional (Tier-2)",
                        "lead_time_label": "7 Days",
                        "quoted_unit_value": 93500.0,
                        "b1": 58400.0,
                        "b2": 13200.0,
                        "b3": 16600.0,
                        "b4": 5300.0,
                        "vendor_notes": "Claimed full ₹28,900 tailgate shell swap, roof-rail repaint & 3.8 overlapping FRT hours.",
                    },
                ],
            },
            {
                "id": "claim-arjun-tractor-pto-warranty",
                "doc_code": "FES-T3-ARJUN605-WRN3319",
                "title": "Arjun Novo 605 DI Tractor PTO Gearbox Warranty Job Card",
                "program": "Mahindra FES Warranty — Arjun Novo 605 DI-i (Nashik / Ludhiana Tier-3)",
                "division": "Mahindra Farm Equipment Sector — Warranty Audit",
                "category": "Tractor PTO Shaft, Bearing & Seal Child-Part Warranty",
                "cluster_id": "tier3_agri_hub",
                "primary_index_code": "TRACTOR_PTO_BEARING_KIT",
                "scale_value": 14500,
                "scale_label": "14,500 similar claims/yr",
                "rfq_id": "WRN-FES-2026-3319",
                "revision": "FES WARRANTY SOP REV 05",
                "blueprint_style": "claim_arjun_tractor_pto",
                "summary": (
                    "Arjun Novo 605 DI-i (1,140 engine hrs, under 6-year warranty) reported PTO whine & rear oil weep during rotavator "
                    "operation: borescope confirms worn tapered roller bearings & lip seal only (approve ₹11,400 PTO child-part kit + "
                    "hydraulic oil), rejecting dealer's ₹32,800 complete PTO gearbox housing assembly claim and 5.2 overlapping split hours."
                ),
                "baseline_params": {
                    "cluster_id": "tier3_agri_hub",
                    "annual_claim_volume": 14500,
                    "oem_discount_pct": 12.0,
                    "paint_factor_pct": 100.0,
                    "sop_strictness_pct": 100.0,
                    "disputed_replace_vs_repair_inr": 18500.0,
                    "overlapping_frt_hrs": 5.2,
                    "photo_mismatch_flags": [
                        "Borescope & dye-penetrant inspection photos show zero hairline cracks on cast-iron PTO housing — full gearbox housing swap rejected per FES Child-Part SOP.",
                        "Dealer billed separate 3.2 hrs 'Hydraulic Lift Cover R&I' already included inside parent FRT T-408 PTO Overhaul.",
                    ],
                    "sop_violation_summary": "Dealer violated FES Child-Part First Warranty SOP by claiming full PTO gearbox housing + duplicate transmission split hours.",
                    "line_items": [
                        {"code": "FRT-01", "name": "PTO Rear Housing Strip, Tapered Bearing Press & Backlash Re-Shim", "rate_code": "FRT_GEARBOX_OVERHAUL", "qty": 6.5, "unit": "hr", "factor": 1.0, "rationale": "FES FRT T-408 standard 6.5 hrs (stripped 3.2 hrs duplicate lift-cover R&I)."},
                        {"code": "FRT-02", "name": "Rotavator Hitch Bracket & Rear Drawbar Non-Overlapping R&I", "rate_code": "FRT_R_AND_I", "qty": 2.0, "unit": "hr", "factor": 1.0, "rationale": "Net non-overlapping exterior linkage R&I (stripped 2.0 hrs padded bench wash)."},
                        {"code": "FRT-03", "name": "PTO Housing Flange Anti-Rust Enamel Touch-Up (0.5 Panel)", "rate_code": "FRT_PAINT_BOOTH", "qty": 0.5, "unit": "panel", "factor": 1.0, "rationale": "Minor flange primer/enamel seal only; no full chassis repaint warranted."},
                    ],
                    "sub_items": [
                        {"name": "Arjun Novo PTO Output Shaft, Tapered Bearings & Viton Seal Kit", "qty": 1, "unit": "kit", "unit_cost_inr": 11400.0, "kind": "part"},
                        {"name": "PTO Clutch Pack Friction Discs & Shim Pack (Child Kit)", "qty": 1, "unit": "kit", "unit_cost_inr": 4800.0, "kind": "part"},
                        {"name": "Mahindra OJA/UTTO Transmission-Hydraulic Oil (28L) & Filter", "qty": 1, "unit": "lot", "unit_cost_inr": 4200.0, "kind": "consumable"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "SUR-03",
                        "vendor_name": "Area Service Manager Pre-Audit Review",
                        "location": "Nashik Agri Hub (Tier-3)",
                        "lead_time_label": "2 Days",
                        "quoted_unit_value": 31800.0,
                        "b1": 18200.0,
                        "b2": 7800.0,
                        "b3": 4200.0,
                        "b4": 1600.0,
                        "vendor_notes": "Approved child-part shaft but missed 2.8 overlapping FRT hours and excess oil-flush consumables.",
                    },
                    {
                        "vendor_id": "DLR-03",
                        "vendor_name": "Tractor Dealership Warranty Job Card",
                        "location": "Nashik / Ludhiana (Tier-3)",
                        "lead_time_label": "4 Days",
                        "quoted_unit_value": 38900.0,
                        "b1": 22400.0,
                        "b2": 9900.0,
                        "b3": 4600.0,
                        "b4": 2000.0,
                        "vendor_notes": "Claimed complete PTO housing swap instead of bearing kit + 5.2 overlapping split/lift-cover FRT hours.",
                    },
                ],
            },
            {
                "id": "claim-be6e-underbody-battery-shield",
                "doc_code": "MIBL-EV-BE6E-CLM9024",
                "title": "BE 6e EV Underbody Skid Plate & Coolant Manifold Claim",
                "program": "Born-EV Warranty & MIBL — BE 6e Pack-3 (Bengaluru Metro Tier-1)",
                "division": "Mahindra Born-EV INGLO & MIBL EV Claims",
                "category": "EV Underbody Impact, Skid Shield & HV Isolation Audit",
                "cluster_id": "tier1_metro",
                "primary_index_code": "EV_SKID_SHIELD",
                "scale_value": 4200,
                "scale_label": "4,200 similar claims/yr",
                "rfq_id": "CLM-EV-2026-9024",
                "revision": "INGLO HV SAFETY SOP V2",
                "blueprint_style": "claim_be6e_underbody",
                "summary": (
                    "BE 6e EV bottomed out on unmarked concrete speed-breaker in Bengaluru: sacrificial aluminum underbody skid shield "
                    "deeply gouged and front thermal coolant quick-connect manifold cracked (approve OEM skid shield + manifold child kit "
                    "+ HV insulation & pressure test), rejecting dealer's ₹1.42L lower battery-pack tray replacement claim as HV casing is intact."
                ),
                "baseline_params": {
                    "cluster_id": "tier1_metro",
                    "annual_claim_volume": 4200,
                    "oem_discount_pct": 8.0,
                    "paint_factor_pct": 100.0,
                    "sop_strictness_pct": 100.0,
                    "disputed_replace_vs_repair_inr": 38000.0,
                    "overlapping_frt_hrs": 4.0,
                    "photo_mismatch_flags": [
                        "High-res hoist photo & 500V megger scan (>550 MΩ, zero cell delta-V) prove INGLO HV battery enclosure tray has <1.2mm scratch within 3.0mm OEM pass tolerance — reject pack-tray replacement.",
                        "Dealer billed 4.0 hrs overlapping 'HV Battery Drop & Refit' unnecessary for external skid shield + manifold elbow swap.",
                    ],
                    "sop_violation_summary": "Dealer billed unnecessary HV battery drop labor & full coolant chiller assembly instead of external skid shield + manifold elbow kit.",
                    "line_items": [
                        {"code": "FRT-01", "name": "HV De-Energize, 500V Megger Isolation & Battery SOH/Leak Scan", "rate_code": "FRT_HV_DIAGNOSTIC", "qty": 3.0, "unit": "hr", "factor": 1.0, "rationale": "INGLO HV Safety SOP EV-101 mandatory pre/post isolation & pressure test."},
                        {"code": "FRT-02", "name": "Underbody Skid Shield & Coolant Manifold Non-Overlapping R&I", "rate_code": "FRT_R_AND_I", "qty": 3.5, "unit": "hr", "factor": 1.0, "rationale": "External hoist access; stripped 4.0 hrs unnecessary HV battery pack drop."},
                        {"code": "FRT-03", "name": "Sub-Frame Mounting Ear Alignment & Torque Check", "rate_code": "FRT_BODY_REPAIR", "qty": 1.5, "unit": "hr", "factor": 1.0, "rationale": "Verified skid bolt boss re-tapping & torque validation."},
                        {"code": "FRT-04", "name": "Underbody Anti-Chip Dielectric Undercoat Seal (1.0 Panel Eq.)", "rate_code": "FRT_PAINT_BOOTH", "qty": 1.0, "unit": "panel", "factor": 1.0, "rationale": "OEM dielectric stone-chip protective coat on subframe rails."},
                    ],
                    "sub_items": [
                        {"name": "BE 6e Aluminum HV Battery Underbody Skid Shield (OEM)", "qty": 1, "unit": "unit", "unit_cost_inr": 34200.0, "kind": "part"},
                        {"name": "Thermal Coolant Quick-Connect Manifold & O-Ring Child Kit", "qty": 1, "unit": "kit", "unit_cost_inr": 14600.0, "kind": "part"},
                        {"name": "Skid Shield Shear Bolts & Acoustic Foam Isolator Pads", "qty": 1, "unit": "kit", "unit_cost_inr": 3400.0, "kind": "part"},
                        {"name": "Low-Conductivity EV Dielectric Coolant (10L) & Vacuum Bleed", "qty": 1, "unit": "lot", "unit_cost_inr": 4800.0, "kind": "consumable"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "SUR-04",
                        "vendor_name": "EV Specialist Surveyor Assessment",
                        "location": "Bengaluru Metro (Tier-1)",
                        "lead_time_label": "3 Days",
                        "quoted_unit_value": 86400.0,
                        "b1": 55200.0,
                        "b2": 14600.0,
                        "b3": 11600.0,
                        "b4": 5000.0,
                        "vendor_notes": "Allowed full coolant pump-chiller sub-assembly + 2.0 hrs extra HV diagnostic bench time.",
                    },
                    {
                        "vendor_id": "DLR-04",
                        "vendor_name": "EV Authorized Workshop Submitted Claim",
                        "location": "Bengaluru Metro (Tier-1)",
                        "lead_time_label": "6 Days",
                        "quoted_unit_value": 103800.0,
                        "b1": 66800.0,
                        "b2": 18400.0,
                        "b3": 12800.0,
                        "b4": 5800.0,
                        "vendor_notes": "Claimed unnecessary HV battery drop labor (4.0 hrs), full thermal valve module & double dielectric coating.",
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

        annual_volume = max(100.0, float(params.get("annual_claim_volume", 6000.0)))
        oem_discount_pct = max(
            0.0,
            min(40.0, float(params.get("oem_discount_pct", cluster.get("default_oem_discount_pct", 10.0)))),
        )
        base_cluster_labor = float(cluster.get("labor_rate_inr_hr", 1000.0))
        active_labor_rate = (
            float(params["labor_rate_override"])
            if params.get("labor_rate_override") is not None
            else base_cluster_labor
        )
        labor_ratio = active_labor_rate / max(100.0, base_cluster_labor)

        paint_factor_pct = max(50.0, min(150.0, float(params.get("paint_factor_pct", 100.0))))
        paint_mult = paint_factor_pct / 100.0

        sop_strictness_pct = max(40.0, min(100.0, float(params.get("sop_strictness_pct", 100.0))))
        sop_leakage_fraction = (100.0 - sop_strictness_pct) / 100.0

        dealer_handling_pct = float(cluster.get("dealer_handling_pct", 5.5))
        disputed_replace_inr = max(0.0, float(params.get("disputed_replace_vs_repair_inr", 20000.0)))
        overlapping_frt_hrs = max(0.0, float(params.get("overlapping_frt_hrs", 3.5)))

        # 1. Process FRT Line Items (Separate Non-Overlapping FRT Labor [b2] vs Paint Booth [b3])
        rate_table = cluster["rates"]
        hourly_frt_codes = {"FRT_BODY_REPAIR", "FRT_R_AND_I", "FRT_GEARBOX_OVERHAUL", "FRT_HV_DIAGNOSTIC"}
        line_items_out = []
        frt_labor_total = 0.0
        paint_booth_total = 0.0
        total_approved_frt_hrs = 0.0

        for idx, item in enumerate(params.get("line_items", [])):
            r_code = item.get("rate_code", "FRT_BODY_REPAIR")
            r_info = rate_table.get(r_code) or {
                "name": item.get("name", r_code),
                "rate_inr": float(item.get("rate_override", active_labor_rate)),
                "unit": item.get("unit", "hr"),
                "category": "FRT Labor",
            }
            base_rate = (
                float(item["rate_override"])
                if item.get("rate_override") is not None
                else float(r_info["rate_inr"])
            )
            qty = max(0.0, float(item.get("qty", 0.0)))
            factor = max(0.1, float(item.get("factor", 1.0)))

            if r_code == "FRT_PAINT_BOOTH":
                eff_rate = round(base_rate * paint_mult, 2)
                line_total = round(qty * eff_rate * factor, 2)
                paint_booth_total += line_total
            elif r_code in hourly_frt_codes:
                eff_rate = round(base_rate * labor_ratio, 2)
                line_total = round(qty * eff_rate * factor, 2)
                frt_labor_total += line_total
                total_approved_frt_hrs += qty * factor
            else:
                # Fixed job diagnostics like FRT_ADAS_CALIB scale lightly with city labor tier
                eff_rate = round(base_rate * (0.65 + 0.35 * labor_ratio), 2)
                line_total = round(qty * eff_rate * factor, 2)
                frt_labor_total += line_total

            line_items_out.append({
                "code": item.get("code", f"FRT-{idx + 1:02d}"),
                "name": item.get("name", r_info["name"]),
                "rationale": item.get("rationale", ""),
                "rate_code": r_code,
                "rate_name": r_info["name"],
                "qty": round(qty, 2),
                "unit": item.get("unit", r_info.get("unit", "hr")),
                "rate_inr": round(eff_rate, 0),
                "factor": round(factor, 2),
                "factor_label": "Mult",
                "total_inr": round(line_total, 0),
                "unit_impact": round(line_total, 0),
                "editable_fields": ["rate_code", "qty", "factor"],
            })

        # 2. Process Sub-Items (Approved OEM Parts [b1] vs Paint/Shop Consumables [b3])
        sub_items_out = []
        gross_parts_inr = 0.0
        consumables_inr = 0.0
        for s in params.get("sub_items", []):
            sqty = float(s.get("qty", 1))
            suc = float(s.get("unit_cost_inr", 0))
            kind = s.get("kind", "part")
            if kind == "consumable":
                stot = round(sqty * suc * (0.5 + 0.5 * paint_mult), 0)
                consumables_inr += stot
            else:
                stot = round(sqty * suc, 0)
                gross_parts_inr += stot
            sub_items_out.append({
                "name": s.get("name", "OEM Part"),
                "qty": sqty,
                "unit": s.get("unit", "unit"),
                "unit_cost_inr": suc,
                "total_inr": stot,
                "kind": kind,
            })

        # Apply OEM Part Rate / Repair Recovery Discount + SOP Strictness Leakage
        parts_recovery_saving = gross_parts_inr * (oem_discount_pct / 100.0)
        sop_parts_leakage = disputed_replace_inr * sop_leakage_fraction
        sop_parts_saved = disputed_replace_inr * (1.0 - sop_leakage_fraction)

        frt_overlap_value = overlapping_frt_hrs * active_labor_rate
        frt_overlap_leakage = frt_overlap_value * sop_leakage_fraction
        frt_overlap_saved = frt_overlap_value * (1.0 - sop_leakage_fraction)

        b1_parts = round(max(0.0, gross_parts_inr - parts_recovery_saving + sop_parts_leakage), 0)
        b2_labor = round(max(0.0, frt_labor_total + frt_overlap_leakage), 0)
        b3_paint = round(max(0.0, paint_booth_total + consumables_inr), 0)
        direct_claim = b1_parts + b2_labor + b3_paint
        b4_handling = round(max(0.0, direct_claim * (dealer_handling_pct / 100.0)), 0)

        unit_should_pay = round(b1_parts + b2_labor + b3_paint + b4_handling, 0)
        total_annual_pool_inr = round(unit_should_pay * annual_volume, 2)
        total_annual_pool_cr = round(total_annual_pool_inr / 1e7, 2)
        stripped_total_inr = round(sop_parts_saved + frt_overlap_saved, 0)

        # Deterministic Forensic Audit Checks (Explicitly Flagging SOP, FRT Overlap & Photo Mismatch!)
        photo_flags = params.get("photo_mismatch_flags") or [
            "Pre-teardown photos verified against approved OEM line items; undamaged adjacent assemblies rejected."
        ]
        sop_summary = params.get(
            "sop_violation_summary",
            "Dealer proposed full-assembly swap instead of Mahindra Repair-vs-Replace child-part SOP.",
        )
        audit_checks = [
            {
                "title": "Repair-vs-Replace SOP Violation Audit",
                "status": "PASS" if sop_strictness_pct >= 90.0 else "WARN",
                "detail": (
                    f"SOP enforced at {sop_strictness_pct:.0f}%: {sop_summary} "
                    f"Stripped ₹{int(sop_parts_saved):,}/claim in unnecessary assembly replacements"
                    + (f" (₹{int(sop_parts_leakage):,}/claim leaking at relaxed SOP)." if sop_parts_leakage > 0 else ".")
                ),
                "impact_text": f"-₹{int(sop_parts_saved):,}/claim",
            },
            {
                "title": "Overlapping FRT Labor Hours Stripped",
                "status": "PASS" if sop_strictness_pct >= 90.0 else "WARN",
                "detail": (
                    f"Approved {total_approved_frt_hrs:.1f} non-overlapping FRT hrs @ ₹{int(active_labor_rate):,}/hr; "
                    f"stripped {overlapping_frt_hrs * (1.0 - sop_leakage_fraction):.1f} of {overlapping_frt_hrs:.1f} overlapping R&I hrs "
                    f"per Mahindra FRT Manual."
                ),
                "impact_text": f"-{overlapping_frt_hrs * (1.0 - sop_leakage_fraction):.1f} hrs (-₹{int(frt_overlap_saved):,})",
            },
            {
                "title": f"Photo-to-Claim Mismatch Flags ({len(photo_flags)} Caught)",
                "status": "WARN",
                "detail": " | ".join(photo_flags[:2]),
                "impact_text": f"{len(photo_flags)} Mismatches",
            },
        ]

        detailed_buckets = [
            {"key": "parts", "name": "Approved OEM Parts", "value": b1_parts, "color": "#38BDF8"},
            {"key": "frt", "name": "Non-Overlapping FRT", "value": b2_labor, "color": "#10B981"},
            {"key": "paint", "name": "Paint Booth & Blend", "value": round(paint_booth_total, 0), "color": "#F59E0B"},
            {"key": "cons", "name": "Fluids & Consumables", "value": round(consumables_inr, 0), "color": "#A78BFA"},
            {"key": "hand", "name": "Dealer Handling", "value": b4_handling, "color": "#FB923C"},
        ]

        return {
            "pack_id": self.pack_id,
            "cluster_id": cluster["id"],
            "cluster_name": cluster["name"],
            "unit_should_cost": unit_should_pay,
            "unit_symbol": "₹/claim",
            "unit_decimals": 0,
            "total_package_should_cost_inr": total_annual_pool_inr,
            "total_package_cr": total_annual_pool_cr,
            "scale_value": annual_volume,
            "scale_label": f"{int(annual_volume):,} claims/yr",
            "annual_savings_multiplier_cr": annual_volume / 1e7,
            "lifecycle_years": 1,
            "compare_buckets": {"b1": b1_parts, "b2": b2_labor, "b3": b3_paint, "b4": b4_handling},
            "detailed_buckets": [d for d in detailed_buckets if d["value"] > 0],
            "line_items": line_items_out,
            "sub_items": sub_items_out,
            "audit_checks": audit_checks,
            "assumptions": {
                "annual_claim_volume": int(annual_volume),
                "oem_discount_pct": round(oem_discount_pct, 1),
                "labor_rate_inr_hr": round(active_labor_rate, 0),
                "paint_factor_pct": round(paint_factor_pct, 0),
                "sop_strictness_pct": round(sop_strictness_pct, 0),
                "approved_frt_hrs": round(total_approved_frt_hrs, 1),
                "overlapping_frt_hrs_stripped": round(overlapping_frt_hrs * (1.0 - sop_leakage_fraction), 1),
                "dealer_handling_pct": round(dealer_handling_pct, 1),
            },
            "summary_tiles": [
                {"label": "Should-Pay Settlement", "value": f"₹{int(unit_should_pay):,}/claim", "tone": "emerald"},
                {"label": "SOP & FRT Stripped", "value": f"-₹{int(stripped_total_inr):,}/claim", "tone": "amber"},
                {"label": "Annualized Claim Pool", "value": f"₹{total_annual_pool_cr:.2f} Cr/yr", "tone": "sky"},
            ],
        }

    # ------------------------------------------------------------------
    # Gemini 4 Hydrogen Prompt Specializations for PRAMAN-CLAIM
    # ------------------------------------------------------------------

    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        idx_list = ", ".join(
            f"{c} ({v['name']}, ₹{v['rate_inr']}/{v['unit']})"
            for c, v in dna["indices"].items()
        )
        return f"""You are Agent 1 (Chief Automotive/Farm Warranty & Motor Insurance Claims Forensics Inspector) inside PRAMAN-CLAIM for Mahindra Auto/Farm Warranty & MIBL.
Inspect the attached vehicle/tractor damage photo, annotated damage-zone blueprint, dealer workshop estimate, or warranty job card carefully.
Extract EVERY visible damage detail & audit clue: vehicle/tractor model, exact damaged zones/panels, crease/dent severity (repairable vs. replace per SOP), intact assemblies wrongly claimed (e.g., ADAS radar sensor, tailgate shell, PTO cast housing, HV battery pack tray), claimed paint panel counts, and overlapping R&I labor hours.
Map the primary affected OEM part/assembly index to the closest DNA Vault code from: {idx_list}.
Spot 2-4 concrete Repair-vs-Replace SOP violations, overlapping FRT labor traps, or photo-to-claim mismatches.
{f'Claim Context Hint: {context_hint}' if context_hint else ''}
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
        return f"""You are Agent 2 (Zero-Based FRT Labor & Repair-vs-Replace SOP Auditor) inside PRAMAN-CLAIM for Mahindra Warranty & MIBL.
Construct a clean, non-overlapping FRT labor, paint booth, and approved OEM parts schedule for our deterministic Python engine to compute exact Should-Pay Settlement (₹/claim).

EXTRACTED DAMAGE & JOB-CARD PROFILE:
{json.dumps(extraction, indent=2)}

TARGET CITY TIER / HUB: {cluster['name']} (FRT Labor=₹{cluster['labor_rate_inr_hr']}/hr, Paint=₹{cluster['paint_panel_inr']}/panel, Handling={cluster['dealer_handling_pct']}%)

AVAILABLE MAHINDRA FRT RATE CODES (USE ONLY THESE EXACT rate_code KEYS):
{rates_str}

RULES:
1. Map every repair, non-overlapping R&I, paint booth, ADAS calibration, gearbox overhaul, or EV HV diagnostic task to an exact rate_code above.
2. NEVER include overlapping R&I labor hours already covered by parent FRT codes.
3. Set primary_override_pct to the recommended OEM part trade discount / repair recovery percentage (8% to 15%).
4. List only SOP-approved OEM replacement parts & consumables in sub_items, grounded in: {json.dumps(params_hint)}
Return strictly valid JSON matching the requested schema."""

    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        return f"""You are Agent 3 & 4 (Head of Warranty Forensics & MIBL Motor Claims Settlement) inside PRAMAN-CLAIM.
Analyze the deterministic Should-Pay Settlement (₹/claim), SOP audit checks, and Dealer Claim vs. Surveyor Assessment below.

CLAIM CONTEXT: {json.dumps(item_meta, indent=2)}
PHOTO / JOB-CARD EXTRACTION: {json.dumps(extraction, indent=2)}
DETERMINISTIC SHOULD-PAY SETTLEMENT: {json.dumps(should_cost, indent=2)}
CLAIM VARIANCE FORENSICS: {json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact ₹/claim and annualized ₹ Cr/yr leakage across Repair-vs-Replace SOP violations, overlapping FRT labor hours, photo-to-claim mismatches, and phantom paint panels.
2. Propose a firm target_negotiated_unit_value (within ±3% of deterministic Should-Pay Settlement ₹/claim).
3. Recommend 3-4 repeatable SOP / Child-Part / Digital Pre-Approval controls with ₹/claim & annualized ₹ Cr/yr loss-ratio impact.
4. Draft a crisp, formal Mahindra Warranty / MIBL Settlement Audit Notice to the dealer workshop citing FRT codes and photo evidence.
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
                "code": li.get("code", f"FRT-{idx + 1:02d}"),
                "name": li.get("name", "FRT Repair Operation"),
                "rate_code": r_code,
                "qty": max(0.5, float(li.get("qty", 2.0))),
                "unit": cluster["rates"][r_code]["unit"],
                "factor": max(0.2, float(li.get("factor", 1.0))),
                "rationale": li.get("rationale", ""),
            })

        merged = dict(base_params)
        merged["cluster_id"] = cluster_id
        merged["oem_discount_pct"] = max(
            0.0,
            min(35.0, float(routing.get("primary_override_pct", merged.get("oem_discount_pct", 10.0)))),
        )
        if not merged.get("annual_claim_volume"):
            merged["annual_claim_volume"] = 6000
        if line_items:
            merged["line_items"] = line_items
        if routing.get("sub_items"):
            merged["sub_items"] = [
                {
                    "name": s["name"],
                    "qty": s["qty"],
                    "unit": "unit",
                    "unit_cost_inr": s["unit_cost_inr"],
                    "kind": "consumable" if "oil" in s["name"].lower() or "coolant" in s["name"].lower() or "consumable" in s["name"].lower() else "part",
                }
                for s in routing["sub_items"]
            ]
        return merged

    # ------------------------------------------------------------------
    # High-Resolution Annotated Damage-Zone & Warranty Job-Card Blueprints
    # ------------------------------------------------------------------

    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        style = sample.get("blueprint_style", "claim_xuv700_front")
        emerald_accent = (16, 185, 129)
        notes_map = {
            "claim_xuv700_front": [
                "ZONE A (LH FENDER & BUMPER): CREASE >40% - APPROVE GENUINE OEM SWAP.",
                "ZONE B (ADAS RADAR): INTACT IN PHOTO - CALIBRATION ONLY (-Rs.38.5k).",
                "ZONE C (RH HEADLAMP): PHOTO MISMATCH - UNDAMAGED, REJECT SWAP.",
                "FRT OVERLAP AUDIT: STRIPPED 4.5 OVERLAPPING R&I HRS @ Rs.1,250/hr.",
                "PAINT MATRIX: APPROVE 2.5 PANELS (REJECT 4.0 FULL PANELS CLAIMED).",
            ],
            "claim_thar_roxx_rear": [
                "ZONE A (RH REAR QUARTER): DEEP WHEEL-ARCH BUCKLE - APPROVE OEM PANEL.",
                "ZONE B (TAILGATE): 65mm SKIN DENT - REPAIR SOP (REJECT Rs.28.9k SWAP).",
                "ZONE C (ROOF RAIL): LASER GAUGE TRUE - REJECT PHANTOM REPAINT.",
                "FRT OVERLAP AUDIT: STRIPPED 3.8 OVERLAPPING R&I HRS @ Rs.960/hr.",
                "TIER-2 PUNE BOOTH: Rs.4,650/PANEL x 2.5 PANELS VERIFIED (MIBL RATE).",
            ],
            "claim_arjun_tractor_pto": [
                "BORESCOPE AUDIT: ZERO CRACKS IN PTO HOUSING - REJECT HOUSING SWAP.",
                "FES CHILD-PART SOP: APPROVE Rs.11.4k SHAFT, BEARING & SEAL KIT ONLY.",
                "FRT T-408 AUDIT: 6.5h OVERHAUL - STRIPPED 5.2 OVERLAPPING SPLIT HRS.",
                "TIER-3 AGRI HUB LABOR: Rs.680-740/hr BENCHMARK (NASHIK / LUDHIANA).",
                "ANNUALIZED IMPACT: 14,500 SIMILAR TRACTOR PTO CLAIMS/YR ACROSS FES.",
            ],
            "claim_be6e_underbody": [
                "ZONE A (SKID SHIELD): DEEP GOUGE - APPROVE SACRIFICIAL SHIELD SWAP.",
                "ZONE B (HV BATTERY TRAY): 1.2mm <= 3mm SOP, >550 MOhm - REJECT SWAP.",
                "ZONE C (COOLANT MANIFOLD): REPLACE QUICK-CONNECT ELBOW CHILD KIT.",
                "HV FRT AUDIT: STRIPPED 4.0h UNNECESSARY BATTERY DROP - HOIST ACCESS.",
                "SAFETY TEST: APPROVE 3.0h EV-101 500V ISOLATION & PRESSURE SCAN.",
            ],
        }
        img, draw = create_blueprint_canvas(
            org_header="MAHINDRA WARRANTY & MIBL | CLAIMS AUDIT",
            pack_code=self.pack_code,
            title=sample["title"],
            subtitle=f"CASE: {sample['program']}",
            doc_code=sample["doc_code"],
            revision=sample["revision"],
            spec_label=f"INDEX: {sample['primary_index_code']}",
            metric_label=f"POOL: {sample['scale_label']}",
            notes_title="PRAMAN-CLAIM PHOTO FORENSICS, FRT & REPAIR-VS-REPLACE SOP NOTES:",
            notes=notes_map.get(style, notes_map["claim_xuv700_front"]),
            accent=emerald_accent,
        )

        f_xs = get_font(12)
        f_sm = get_font(13)
        f_md = get_font(16)
        f_lg = get_font(19)

        if style == "claim_xuv700_front":
            draw.text((70, 102), "XUV700 AX7L — TOP-DOWN DAMAGE ZONE MAP & PHOTO-TO-CLAIM FORENSICS (TIER-1)", fill=EMERALD, font=f_lg)

            # Stylized SUV Plan View (Top-Down CAD Silhouette)
            vx, vy, vw, vh = 155, 200, 720, 390
            # Vehicle outer body chassis
            draw.rounded_rectangle([vx, vy, vx + vw, vy + vh], radius=48, fill=(18, 32, 54), outline=LINE_MAIN, width=3)
            # Windshield & cabin roof
            draw.rounded_rectangle([vx + 220, vy + 45, vx + 590, vy + vh - 45], radius=24, fill=(24, 42, 70), outline=DIM_COLOR, width=2)
            draw.line([(vx + 280, vy + 45), (vx + 280, vy + vh - 45)], fill=DIM_COLOR, width=2)
            draw.text((vx + 355, vy + 175), "XUV700 AX7L CABIN", fill=TEXT_MUTED, font=f_md)
            # 4 Wheels
            for wx, wy in [(vx + 95, vy - 18), (vx + 95, vy + vh - 8), (vx + 530, vy - 18), (vx + 530, vy + vh - 8)]:
                draw.rectangle([wx, wy, wx + 115, wy + 26], fill=(35, 48, 70), outline=LINE_HIDDEN, width=2)

            # ZONE A: Front-Left Fender & Bumper Corner (APPROVED REPLACE — AMBER/EMERALD)
            draw.rectangle([vx - 8, vy - 8, vx + 205, vy + 135], fill=(64, 42, 18), outline=AMBER, width=3)
            draw.text((vx + 12, vy + 16), "ZONE A: APPROVE", fill=AMBER, font=f_sm)
            draw.text((vx + 12, vy + 40), "LH Fender + Bumper", fill=LINE_MAIN, font=f_xs)
            draw.text((vx + 12, vy + 62), "Crease >40% (OEM)", fill=EMERALD, font=f_xs)

            # ZONE B: Center Grille ADAS Radar (INTACT — REJECT SWAP, APPROVE CALIB ONLY)
            draw.rectangle([vx - 12, vy + 145, vx + 95, vy + 245], fill=(48, 22, 34), outline=ACCENT_RED, width=3)
            draw.text((vx + 4, vy + 160), "ADAS", fill=ACCENT_RED, font=f_sm)
            draw.text((vx + 4, vy + 182), "INTACT!", fill=AMBER, font=f_xs)
            draw.text((vx + 4, vy + 204), "Calib Only", fill=EMERALD, font=f_xs)

            # ZONE C: Front-Right Headlamp (PHOTO MISMATCH — REJECT!)
            draw.rectangle([vx - 8, vy + 265, vx + 160, vy + vh + 8], fill=(56, 20, 32), outline=ACCENT_RED, width=3)
            draw.line([(vx, vy + 275), (vx + 150, vy + vh)], fill=ACCENT_RED, width=2)
            draw.line([(vx + 150, vy + 275), (vx, vy + vh)], fill=ACCENT_RED, width=2)
            draw.text((vx + 14, vy + 315), "RH LAMP: REJECT", fill=ACCENT_RED, font=f_sm)

            draw_dim_h(draw, vx, vx + vw, vy + vh + 58, "OVERALL LENGTH 4,695 mm  |  IMPACT ZONE: FRONT-LEFT CORNER (18 km/h)", f_sm, vy + vh)

            # Right Panel: Claim vs Should-Pay Audit Card
            ax, ay = 975, 165
            draw.rectangle([ax, ay, 1530, 720], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((ax + 20, ay + 18), "DEALER CLAIM vs. SOP FORENSIC AUDIT", fill=EMERALD, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 60, ["SOP VIOLATION", "ADAS + RH LAMP", "-Rs.24.8k PARTS"], f_sm, ACCENT_RED)
            draw_callout_box(draw, ax + 20, ay + 110, ["FRT STRIPPED", "-4.5 OVERLAP HRS", "-Rs.5,625 LABOR"], f_sm, AMBER)
            rows = [
                ("LH Fender + Fascia", "Approved OEM Parts (10% Rec)", EMERALD),
                ("ADAS Radar Module", "REJECTED — Sensor Intact (Calib Only)", ACCENT_RED),
                ("RH Headlamp Assy", "FLAGGED — Photo Mismatch (Undamaged)", ACCENT_RED),
                ("Paint Booth Panels", "2.5 Panels Approved vs. 4.0 Claimed", AMBER),
                ("Tier-1 FRT Labor", "Rs.1,250/hr x 5.9 Net Hrs + Calib", DIM_COLOR),
            ]
            for idx, (k, v, c) in enumerate(rows):
                ry = ay + 170 + idx * 72
                draw.rectangle([ax + 20, ry, 1510, ry + 60], fill=(13, 22, 39), outline=(40, 58, 90), width=1)
                draw.text((ax + 34, ry + 8), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry + 30), v, fill=c, font=f_sm)

        elif style == "claim_thar_roxx_rear":
            draw.text((70, 102), "THAR ROXX 4x4 — REAR QUARTER & SWING TAILGATE REPAIR-VS-REPLACE MAP (TIER-2)", fill=EMERALD, font=f_lg)

            # Side + Rear Elevation Box
            rx, ry, rw, rh = 110, 180, 820, 465
            draw.rectangle([rx, ry, rx + rw, ry + rh], fill=(16, 28, 48), outline=BORDER_COLOR, width=2)

            # Rear-Side Profile of Thar Roxx Boxy SUV
            draw.rectangle([rx + 45, ry + 115, rx + 515, ry + 345], fill=(22, 38, 64), outline=LINE_MAIN, width=3)
            # Roof line & windows
            draw.rectangle([rx + 85, ry + 135, rx + 265, ry + 225], fill=(14, 24, 42), outline=DIM_COLOR, width=2)
            draw.rectangle([rx + 285, ry + 135, rx + 475, ry + 225], fill=(14, 24, 42), outline=DIM_COLOR, width=2)
            # Rear wheel arch
            draw.ellipse([rx + 335, ry + 285, rx + 455, ry + 405], fill=(28, 36, 52), outline=LINE_MAIN, width=3)
            draw.ellipse([rx + 365, ry + 315, rx + 425, ry + 375], outline=LINE_HIDDEN, width=2)

            # ZONE A: RH Rear Quarter Panel (APPROVE REPLACE)
            draw.rectangle([rx + 315, ry + 215, rx + 515, ry + 335], fill=(64, 44, 18), outline=AMBER, width=3)
            draw.text((rx + 325, ry + 232), "ZONE A: RH QUARTER", fill=AMBER, font=f_sm)
            draw.text((rx + 325, ry + 256), "Buckled -> OEM Swap", fill=EMERALD, font=f_xs)

            # ZONE C: Roof Rail (UNDAMAGED — REJECT PAINT)
            draw.rectangle([rx + 45, ry + 95, rx + 515, ry + 118], fill=(56, 20, 32), outline=ACCENT_RED, width=2)
            draw.text((rx + 145, ry + 68), "ROOF RAIL INTACT — REJECT PHANTOM REPAINT", fill=ACCENT_RED, font=f_sm)

            # Rear Swing Tailgate + Mounted Spare Wheel Detail (ZONE B: REPAIR SOP!)
            tx1, ty1 = rx + 560, ry + 115
            draw.rectangle([tx1, ty1, tx1 + 220, ty1 + 230], fill=(24, 44, 68), outline=EMERALD, width=3)
            # Mounted Spare Wheel
            draw.ellipse([tx1 + 52, ty1 + 48, tx1 + 168, ty1 + 164], fill=(32, 42, 60), outline=DIM_COLOR, width=3)
            draw.text((tx1 + 82, ty1 + 96), "SPARE", fill=TEXT_MUTED, font=f_xs)
            # Small 65mm dent marker on lower skin
            draw.ellipse([tx1 + 145, ty1 + 172, tx1 + 205, ty1 + 218], fill=(62, 24, 34), outline=ACCENT_RED, width=2)
            draw.text((tx1 + 12, ty1 + 245), "ZONE B: 65mm SKIN DENT", fill=AMBER, font=f_sm)
            draw.text((tx1 + 12, ty1 + 270), "SOP: PULL REPAIR + BUSH", fill=EMERALD, font=f_sm)
            draw.text((tx1 + 12, ty1 + 294), "REJECT Rs.28.9k SHELL SWAP", fill=ACCENT_RED, font=f_xs)

            # Right Audit Panel
            ax, ay = 975, 165
            draw.rectangle([ax, ay, 1530, 720], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((ax + 20, ay + 18), "THAR ROXX SOP & PAINT BOOTH AUDIT", fill=EMERALD, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 60, ["TAILGATE", "65mm DENT", "REPAIR NOT SWAP"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 110, ["FRT STRIP", "-3.8 OVERLAP", "-Rs.3,648 LABOR"], f_sm, AMBER)
            rows = [
                ("RH Rear Quarter", "Approve OEM Panel (Rs.32,400)", EMERALD),
                ("Swing Tailgate", "REJECT Rs.28,900 Shell; Approve 2h Pull", ACCENT_RED),
                ("Paint Panels", "2.5 Panels @ Rs.4,650 (Reject 5.0)", AMBER),
                ("FRT Labor Rate", "Tier-2 Pune: Rs.960/hr Verified", DIM_COLOR),
                ("Annualized Pool", "6,200 Claims/Yr — High Leakage Zone", LINE_MAIN),
            ]
            for idx, (k, v, c) in enumerate(rows):
                ry_i = ay + 170 + idx * 72
                draw.rectangle([ax + 20, ry_i, 1510, ry_i + 60], fill=(13, 22, 39), outline=(40, 58, 90), width=1)
                draw.text((ax + 34, ry_i + 8), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry_i + 30), v, fill=c, font=f_sm)

        elif style == "claim_arjun_tractor_pto":
            draw.text((70, 102), "ARJUN NOVO 605 DI — PTO GEARBOX CUTAWAY & FES CHILD-PART WARRANTY AUDIT", fill=EMERALD, font=f_lg)

            # Cutaway PTO Gearbox Schematic
            gx, gy, gw, gh = 110, 185, 815, 455
            # Outer Cast-Iron PTO Housing (INTACT — GREEN/CYAN BORDER!)
            draw.rounded_rectangle([gx + 30, gy + 45, gx + gw - 30, gy + gh - 35], radius=28, fill=(18, 34, 56), outline=EMERALD, width=4)
            draw.text((gx + 55, gy + 14), "CAST-IRON PTO HOUSING: BORESCOPE & DYE-PENETRANT PASS (ZERO CRACKS — REJECT HOUSING SWAP!)", fill=EMERALD, font=f_sm)

            # Input Shaft -> Reduction Gears -> Output PTO Splined Shaft
            draw.rectangle([gx + 70, gy + 205, gx + 755, gy + 255], fill=(64, 86, 118), outline=LINE_MAIN, width=2)
            # Gear 1 & Gear 2
            draw.rectangle([gx + 220, gy + 125, gx + 285, gy + 335], fill=(42, 62, 92), outline=DIM_COLOR, width=2)
            draw.rectangle([gx + 340, gy + 150, gx + 405, gy + 310], fill=(42, 62, 92), outline=DIM_COLOR, width=2)
            draw.text((gx + 215, gy + 95), "PTO REDUCTION GEARS (OK)", fill=DIM_COLOR, font=f_xs)

            # Highlighted Worn Tapered Bearing + Oil Seal (APPROVED CHILD-PART KIT!)
            draw.rectangle([gx + 530, gy + 165, gx + 605, gy + 295], fill=(74, 46, 18), outline=AMBER, width=3)
            draw.rectangle([gx + 630, gy + 180, gx + 675, gy + 280], fill=(74, 46, 18), outline=AMBER, width=3)
            draw.text((gx + 495, gy + 315), "APPROVE CHILD KIT ONLY:", fill=AMBER, font=f_sm)
            draw.text((gx + 495, gy + 338), "Tapered Bearings + Viton Seal", fill=LINE_MAIN, font=f_xs)
            draw.text((gx + 495, gy + 360), "Rs.11,400 Kit (Not Rs.32,800 Box!)", fill=EMERALD, font=f_xs)

            # PTO Splined Output Stub
            draw.rectangle([gx + 755, gy + 212, gx + 805, gy + 248], fill=(92, 112, 140), outline=AMBER, width=2)
            draw.text((gx + 700, gy + 178), "540 RPM PTO", fill=AMBER, font=f_xs)

            draw_dim_h(draw, gx + 30, gx + gw - 30, gy + gh + 28, "ARJUN NOVO 605 DI-i (1,140 HRS)  |  FRT T-408 STANDARD = 6.5 HRS OVERHAUL", f_sm, gy + gh - 35)

            # Right Panel: FES Warranty Audit
            ax, ay = 975, 165
            draw.rectangle([ax, ay, 1530, 720], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((ax + 20, ay + 18), "FES TRACTOR WARRANTY JOB-CARD AUDIT", fill=EMERALD, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 60, ["CHILD-PART SOP", "BEARING KIT", "-Rs.18.5k SAVED"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 110, ["FRT OVERLAP", "-5.2 HRS STRIP", "LIFT COVER DUP"], f_sm, ACCENT_RED)
            rows = [
                ("PTO Cast Housing", "REJECTED — Borescope Confirms Intact", ACCENT_RED),
                ("Bearing & Seal Kit", "Approved Genuine FES Child Kit (Rs.11.4k)", EMERALD),
                ("FRT T-408 Labor", "6.5h Overhaul + 2.0h Hitch (Tier-3 Rs.740/h)", DIM_COLOR),
                ("Hydraulic Oil", "28L UTTO Oil + Filter Approved (Rs.4,200)", AMBER),
                ("FES Network Scale", "14,500 Claims/Yr Across Agri Hubs", LINE_MAIN),
            ]
            for idx, (k, v, c) in enumerate(rows):
                ry_i = ay + 170 + idx * 72
                draw.rectangle([ax + 20, ry_i, 1510, ry_i + 60], fill=(13, 22, 39), outline=(40, 58, 90), width=1)
                draw.text((ax + 34, ry_i + 8), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry_i + 30), v, fill=c, font=f_sm)

        else:
            # BE 6e EV Underbody Battery Skid Shield & Thermal Manifold Audit
            draw.text((70, 102), "BE 6e INGLO EV — UNDERBODY HOIST VIEW, HV PACK INTEGRITY & SKID SHIELD AUDIT", fill=EMERALD, font=f_lg)

            # Underbody Chassis Hoist View
            ex, ey, ew, eh = 125, 190, 790, 435
            draw.rounded_rectangle([ex, ey, ex + ew, ey + eh], radius=40, fill=(16, 28, 50), outline=LINE_MAIN, width=3)

            # Central INGLO HV LFP Battery Pack Enclosure (INTACT — GREEN / VIOLET)
            bx1, by1, bx2, by2 = ex + 195, ey + 55, ex + 615, ey + eh - 55
            draw.rectangle([bx1, by1, bx2, by2], fill=(24, 30, 62), outline=VIOLET, width=3)
            # Battery module cells grid inside
            for r in range(3):
                for c in range(4):
                    cx1 = bx1 + 22 + c * 96
                    cy1 = by1 + 25 + r * 92
                    draw.rectangle([cx1, cy1, cx1 + 82, cy1 + 76], fill=(32, 42, 78), outline=EMERALD, width=1)
            draw.text((bx1 + 35, by1 + 140), "INGLO 79 kWh HV PACK: INTACT (550 MOhm)", fill=EMERALD, font=f_md)
            draw.text((bx1 + 35, by1 + 168), "SCRATCH 1.2mm <= 3.0mm SOP PASS (REJECT TRAY SWAP!)", fill=AMBER, font=f_xs)

            # Front Sacrificial Aluminum Skid Shield (GOUGED — APPROVE REPLACE)
            draw.rectangle([ex + 25, ey + 75, ex + 185, ey + eh - 75], fill=(70, 44, 18), outline=AMBER, width=3)
            draw.line([(ex + 45, ey + 150), (ex + 165, ey + 260)], fill=ACCENT_RED, width=4)
            draw.text((ex + 35, ey + 92), "SKID SHIELD", fill=AMBER, font=f_sm)
            draw.text((ex + 35, ey + 116), "Deep Gouge", fill=LINE_MAIN, font=f_xs)
            draw.text((ex + 35, ey + 295), "APPROVE OEM", fill=EMERALD, font=f_sm)

            # Coolant Quick-Connect Manifold Elbow (APPROVE CHILD KIT)
            draw.rectangle([ex + 160, ey + 185, ex + 235, ey + 255], fill=(56, 24, 38), outline=ACCENT_RED, width=3)
            draw.text((ex + 122, ey + 262), "MANIFOLD ELBOW (CHILD KIT)", fill=ACCENT_RED, font=f_xs)

            # Rear e-Axle Drive Unit
            draw.rectangle([ex + 635, ey + 110, ex + 755, ey + eh - 110], fill=(22, 42, 66), outline=DIM_COLOR, width=2)
            draw.text((ex + 648, ey + 205), "REAR e-AXLE", fill=DIM_COLOR, font=f_xs)

            draw_dim_h(draw, bx1, bx2, ey + eh + 42, "HV ENCLOSURE INTEGRITY VERIFIED — EXTERNAL HOIST ACCESS (NO PACK DROP!)", f_sm, ey + eh)

            # Right Panel: EV Claim Audit
            ax, ay = 975, 165
            draw.rectangle([ax, ay, 1530, 720], fill=PANEL_BG, outline=VIOLET, width=2)
            draw.text((ax + 20, ay + 18), "BE 6e EV UNDERBODY CLAIM FORENSICS", fill=VIOLET, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 60, ["HV PACK TRAY", "1.2mm <= 3mm", "REJECT SWAP"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 110, ["FRT STRIP", "-4.0h DROP", "-Rs.6,600 LABOR"], f_sm, ACCENT_RED)
            rows = [
                ("Alum. Skid Shield", "Approve Genuine Shield (Rs.34,200)", EMERALD),
                ("Coolant Manifold", "Approve Child Elbow Kit (Not Chiller)", AMBER),
                ("HV Pack Drop FRT", "REJECTED — External Hoist Access Only", ACCENT_RED),
                ("EV-101 Safety Test", "3.0h 500V Isolation + Pressure Scan", VIOLET),
                ("Tier-1 EV Labor", "Rs.1,650/hr HV Tech | Rs.1,180/hr R&I", DIM_COLOR),
            ]
            for idx, (k, v, c) in enumerate(rows):
                ry_i = ay + 170 + idx * 72
                draw.rectangle([ax + 20, ry_i, 1510, ry_i + 60], fill=(13, 22, 39), outline=(40, 58, 90), width=1)
                draw.text((ax + 34, ry_i + 8), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry_i + 30), v, fill=c, font=f_sm)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
