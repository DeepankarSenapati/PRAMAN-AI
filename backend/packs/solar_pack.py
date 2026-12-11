"""
PRAMAN-SOLAR Vertical Pack — Utility Solar, Wind & BESS EPC Cost Intelligence
for Mahindra Susten & External Renewable IPPs / EPCs.

Handles Utility Solar Park Electrical SLDs, Geotech Piling & MMS Steel Audits,
Hybrid PV + BESS Substations, and Single-Axis Tracker Open-Access Plants with
100% deterministic ₹ Cr/MW Should-Cost and Live LCOE (₹/kWh) project finance math.
"""
from __future__ import annotations

import json
import math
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


class SolarPack(VerticalPack):
    pack_id = "solar"
    pack_code = "PRAMAN-SOLAR"
    name = "Utility Solar, Wind & BESS EPC"
    short_name = "SOLAR"
    mahindra_entity = "Mahindra Susten"
    external_b2b_market = "Solar/Wind/BESS IPPs & EPCs (Tata Power, Adani Green, ReNew, Acme, Sterling & Wilson)"
    tagline = "Zero-Based Utility Solar BoS, MMS Steel Tonnage, Geotech Piling & Live LCOE Forensics"
    badge = "RENEWABLES & BESS"
    accent_color = "#F59E0B"
    icon = "Sun"
    display_order = 2

    primary_unit_label = "₹ Cr/MW"
    scale_unit_label = "MWp"
    cluster_label = "Solar Park Zone"
    default_cluster_id = "rajasthan_thar"

    bucket_labels = {
        "b1": "Modules & MMS Steel",
        "b2": "Civil Piling & Trenching",
        "b3": "XLPE Cables, Inverters & Substation",
        "b4": "EPC OH&P & Margin",
    }

    entity_labels = {
        "item_singular": "EPC Package",
        "item_plural": "Susten Solar & BESS Packages",
        "vendor_singular": "EPC Bidder",
        "vendor_plural": "EPC Bidders",
        "line_items_title": "Inspectable BoS, Civil Piling & Electrical Line-Item Build-Up",
        "dna_rates_title": "Solar Park Zone Execution, Piling & Substation Rates",
        "dna_indices_title": "India Solar Commodity & Equipment Indices (Modules, MMS, XLPE, BESS)",
        "ve_title": "Value Engineering (High-Wp Bifacial, MMS Gauge, Tracker & LCOE) Ideas",
        "doc_viewer_title": "Electrical SLD, Geotech & Plant Layout Viewer",
        "extraction_title": "Gemini 4 Hydrogen SLD & Geotech Scope Extraction",
        "email_title": "Mahindra Susten SCM — EPC Bid Counter-Offer / Technical Audit Brief",
        "upload_hint": "Drop any solar electrical SLD, MMS structural drawing, geotech borehole log, or EPC BoS bid PDF.",
        "quote_input_label": "EPC Bid (₹ Cr/MW)",
        "scale_input_label": "Plant Capacity (MWp)",
    }

    sliders_config = [
        {
            "key": "mms_steel_rate_override",
            "label": "MMS Galv. Steel Rate",
            "unit": "₹/MT",
            "min": 60000,
            "max": 98000,
            "step": 500,
            "color": "amber",
            "assumption_key": "mms_steel_rate_inr_mt",
        },
        {
            "key": "capacity_mwp",
            "label": "Plant DC Capacity",
            "unit": "MWp",
            "min": 20,
            "max": 300,
            "step": 5,
            "color": "sky",
            "assumption_key": "capacity_mwp",
        },
        {
            "key": "module_wattage_wp",
            "label": "Bifacial Module Wattage",
            "unit": "Wp",
            "min": 540,
            "max": 720,
            "step": 10,
            "color": "cyan",
            "assumption_key": "module_wattage_wp",
        },
        {
            "key": "rock_piling_pct",
            "label": "Soil / Rock Complexity",
            "unit": "%",
            "min": 0,
            "max": 60,
            "step": 5,
            "color": "rose",
            "assumption_key": "rock_piling_pct",
        },
        {
            "key": "epc_margin_pct_override",
            "label": "EPC Margin & OH&P",
            "unit": "%",
            "min": 5.0,
            "max": 16.0,
            "step": 0.5,
            "color": "emerald",
            "assumption_key": "epc_margin_pct",
        },
    ]

    copilot_quick_prompts = [
        "Challenge the L1 EPC bidder's padded MMS galvanized steel tonnage (>35 MT/MW) and inflated 33kV XLPE cable routing length.",
        "Quantify exact ₹ Cr/MW and LCOE (₹/kWh) savings if Mahindra Susten upgrades from 580 Wp to 700 Wp TOPCon bifacial modules.",
        "Draft a crisp Susten Investment Committee memo comparing EPC bids vs. deterministic ZBC and tariff impact at 10.5% WACC.",
        "If hard-rock strata in Solapur increases from 35% to 55%, what is the exact pre-drilling capex and LCOE sensitivity?",
    ]

    strategic_advantages = [
        {
            "issue": "1. Hidden MMS Steel Tonnage & XLPE Cable Padding in EPC Bids",
            "solution": "Deterministic Python enforces Susten's ≤34 MT/MWp HDG steel norm and SLD-verified 33kV XLPE / 6 sq.mm DC trench lengths.",
        },
        {
            "issue": "2. Geotech Hard-Rock Piling & Civil Cost Escalation",
            "solution": "Zone-calibrated DNA across Rajasthan Thar, Khavda Kutch, Solapur Deccan Basalt, and Pavagada models exact rock pre-drilling.",
        },
        {
            "issue": "3. Live Module Wattage → BoS & LCOE Feedback Loop",
            "solution": "Dragging module rating from 550 Wp to 700 Wp deterministically recalculates pile count, MMS steel MT/MWp, Capex, and 25-yr LCOE (₹/kWh).",
        },
        {
            "issue": "4. Hybrid Solar + LFP BESS & Single-Axis Tracker Forensics",
            "solution": "Native support for utility LFP battery containers, PCS integration, 220/33kV pooling substations, and 1P tracker torque-tube BoS.",
        },
        {
            "issue": "5. Zero LLM Math Hallucination in Tariff & PPA Bids",
            "solution": "Every ₹ Cr/MW, ₹ Cr total capex, annuity factor (10.5% WACC), and ₹/kWh LCOE is 100% deterministic Python.",
        },
    ]

    def get_default_dna(self) -> Dict[str, Any]:
        def _zone_rates(rock_factor: float, coastal_factor: float = 1.0) -> Dict[str, Dict[str, Any]]:
            return {
                "CIVIL_PILING": {
                    "name": "MMS Pile Drilling, RCC Stub Casting & Pull-Out Testing",
                    "rate_inr": round(1850000.0 * rock_factor, 0),
                    "unit": "MWp",
                    "category": "Civil & Piling",
                },
                "MMS_ERECTION": {
                    "name": "Cold-Formed HDG MMS Assembly, Torque-Check & Module Mounting",
                    "rate_inr": round(11800.0 * coastal_factor, 0),
                    "unit": "MT",
                    "category": "Civil & Piling",
                },
                "CABLE_TRENCHING": {
                    "name": "HT/DC Cable Trench Excavation, Sand Cushion & Warning Tile",
                    "rate_inr": round(485.0 * rock_factor, 0),
                    "unit": "m",
                    "category": "Civil & Piling",
                },
                "INVERTER_STATION": {
                    "name": "Inverter Duty Transformer (IDT), Skid Civil & AC Combiner Erection",
                    "rate_inr": round(960000.0 * coastal_factor, 0),
                    "unit": "MWp",
                    "category": "Electrical & Substation",
                },
                "POOLING_SUBSTATION": {
                    "name": "220/33kV Pooling Substation Bay, GIS/AIS Switchgear & SCADA",
                    "rate_inr": round(1420000.0 * coastal_factor, 0),
                    "unit": "MWp",
                    "category": "Electrical & Substation",
                },
                "TRACKER_DRIVE_INST": {
                    "name": "1P Single-Axis Tracker Slew Drive, Motor Controller & Wind Stow",
                    "rate_inr": round(2180000.0 * coastal_factor, 0),
                    "unit": "MWp",
                    "category": "Civil & Piling",
                },
                "BESS_INTEGRATION": {
                    "name": "Containerized LFP BESS Pad, PCS Commissioning, HVAC & Fire Suppression",
                    "rate_inr": round(1850000.0 * coastal_factor, 0),
                    "unit": "MWh",
                    "category": "Electrical & Substation",
                },
            }

        return {
            "organization": "Mahindra Susten Pvt. Ltd. — Sovereign Renewables & BESS Cost DNA",
            "pack_id": "solar",
            "currency": "INR",
            "version": "2026.12-SUSTEN-Q4",
            "clusters": {
                "rajasthan_thar": {
                    "id": "rajasthan_thar",
                    "name": "Rajasthan — Bhadla / Bikaner Sandy Flat",
                    "division": "Susten Utility IPP — Thar Solar Corridor",
                    "cuf_pct": 26.5,
                    "rock_factor": 1.0,
                    "wind_speed_ms": 47,
                    "default_rock_piling_pct": 5.0,
                    "epc_margin_pct": 8.5,
                    "om_inr_mw_yr": 420000.0,
                    "rates": _zone_rates(1.00, 1.00),
                },
                "gujarat_kutch": {
                    "id": "gujarat_kutch",
                    "name": "Gujarat — Khavda / Kutch High-Wind Coastal",
                    "division": "Susten Hybrid — Khavda RE Park (Solar + BESS)",
                    "cuf_pct": 25.8,
                    "rock_factor": 1.12,
                    "wind_speed_ms": 50,
                    "default_rock_piling_pct": 15.0,
                    "epc_margin_pct": 9.0,
                    "om_inr_mw_yr": 465000.0,
                    "rates": _zone_rates(1.12, 1.08),
                },
                "maharashtra_solapur": {
                    "id": "maharashtra_solapur",
                    "name": "Maharashtra — Solapur Hard-Rock Deccan",
                    "division": "Susten Utility & C&I — Deccan Basalt Zone",
                    "cuf_pct": 23.4,
                    "rock_factor": 1.38,
                    "wind_speed_ms": 39,
                    "default_rock_piling_pct": 45.0,
                    "epc_margin_pct": 9.5,
                    "om_inr_mw_yr": 440000.0,
                    "rates": _zone_rates(1.38, 1.02),
                },
                "karnataka_pavagada": {
                    "id": "karnataka_pavagada",
                    "name": "Karnataka — Pavagada Industrial Open-Access",
                    "division": "Susten C&I Captive & Open-Access IPP",
                    "cuf_pct": 24.1,
                    "rock_factor": 1.18,
                    "wind_speed_ms": 39,
                    "default_rock_piling_pct": 20.0,
                    "epc_margin_pct": 8.8,
                    "om_inr_mw_yr": 435000.0,
                    "rates": _zone_rates(1.18, 1.01),
                },
            },
            "indices": {
                "MMS_GALV_STEEL": {
                    "code": "MMS_GALV_STEEL",
                    "name": "Hot-Dip Galvanized Cold-Formed MMS Steel (E350, 80μm HDG)",
                    "rate_inr": 76500.0,
                    "unit": "MT",
                    "sop_limit": "≤34.0 MT/MWp",
                    "index_source": "Tata Steel / JSW / Pennar Dec 2026 Bulk MMS Rate",
                },
                "BIFACIAL_MOD_WP": {
                    "code": "BIFACIAL_MOD_WP",
                    "name": "N-Type TOPCon Bifacial PV Modules (ALMM Domestic Tier-1)",
                    "rate_inr": 14.8,
                    "unit": "Wp",
                    "sop_limit": "Efficiency ≥22.4%",
                    "index_source": "Waaree / Premier / Emmvee ALMM Utility Contract Index",
                },
                "XLPE_CABLE_33KV": {
                    "code": "XLPE_CABLE_33KV",
                    "name": "33kV 3C×300 sq.mm Aluminum Armored XLPE HT Cable (IS 7098)",
                    "rate_inr": 1840.0,
                    "unit": "m",
                    "sop_limit": "≤210 m/MWp",
                    "index_source": "Polycab / KEI / Havells Utility Solar Index",
                },
                "DC_CABLE_6SQMM": {
                    "code": "DC_CABLE_6SQMM",
                    "name": "6 sq.mm 1500V DC TUV-Certified Electron-Beam XLPO Solar Cable",
                    "rate_inr": 94.0,
                    "unit": "m",
                    "sop_limit": "≤4,800 m/MWp",
                    "index_source": "Apar / Siechem / Polycab 1500V DC Rate",
                },
                "BESS_LFP_KWH": {
                    "code": "BESS_LFP_KWH",
                    "name": "Utility-Scale Liquid-Cooled LFP BESS 5 MWh Containerized Rack",
                    "rate_inr": 12400.0,
                    "unit": "kWh",
                    "sop_limit": "6,000 Cycles @ 80% DoD",
                    "index_source": "CATL / BYD / Sungrow CIF India + Duty Index",
                },
                "STRING_INV_KW": {
                    "code": "STRING_INV_KW",
                    "name": "1500V Utility String / Central Solar Inverter (350kW / 3.125MW)",
                    "rate_inr": 2450.0,
                    "unit": "kW",
                    "sop_limit": "DC:AC Ratio 1.25–1.35",
                    "index_source": "Sungrow / SMA / Sineng India Utility Rate",
                },
            },
            "commercial_guardrails": {
                "max_acceptable_variance_pct": 5.0,
                "max_mms_steel_mt_per_mw": 34.0,
                "max_xlpe_33kv_m_per_mw": 210.0,
                "max_dc_cable_m_per_mw": 4800.0,
                "wacc_pct": 10.5,
                "plant_life_years": 25,
                "dc_ac_ratio": 1.25,
                "epc_margin_cap_pct": 9.5,
            },
        }

    def get_samples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "solar-susten-150mw-sld",
                "doc_code": "SUSTEN-RJ-150MW-SLD-R04",
                "title": "150 MWp Thar Utility Solar Park Electrical SLD & BoS",
                "program": "Mahindra Susten Bikaner SECI Tranche-XI (150 MWp DC / 120 MWac)",
                "division": "Mahindra Susten — Utility IPP Solar",
                "category": "Utility Solar Electrical SLD & Turnkey BoS",
                "cluster_id": "rajasthan_thar",
                "primary_index_code": "BIFACIAL_MOD_WP",
                "scale_value": 150,
                "scale_label": "150 MWp DC (120 MWac)",
                "rfq_id": "RFP-SUSTEN-2026-150RJ",
                "revision": "SLD REV 04 (CEA / IEC 62548)",
                "blueprint_style": "solar_sld_150mw",
                "summary": (
                    "150 MWp fixed-tilt bifacial utility solar park in Bikaner/Bhadla sandy flat terrain: "
                    "580 Wp N-Type TOPCon modules, 28.5 MT/MWp cold-formed HDG MMS steel (4,275 MT), "
                    "48x 3.125 MW central inverter blocks, 24.8 km 33kV XLPE HT cabling, 630 km 6 sq.mm DC cabling, "
                    "and 220/33kV pooling substation with 2x 80 MVA power transformers."
                ),
                "baseline_params": {
                    "cluster_id": "rajasthan_thar",
                    "capacity_mwp": 150.0,
                    "base_capacity_mwp": 150.0,
                    "module_wattage_wp": 580.0,
                    "rock_piling_pct": 5.0,
                    "base_mms_mt_per_mw": 28.5,
                    "xlpe_33kv_m_per_mw": 165.0,
                    "dc_cable_m_per_mw": 4200.0,
                    "ac_dc_inv_factor": 0.80,
                    "bess_mwh": 0.0,
                    "is_tracker": False,
                    "line_items": [
                        {"code": "BOS-01", "name": "MMS Pile Drilling, M25 RCC Stubs & Wind-Uplift Pull Tests", "rate_code": "CIVIL_PILING", "qty": 150, "unit": "MWp", "factor": 1.0, "rationale": "Driven/augered sandy soil piling @ 312 piles/MWp for 580 Wp 2P fixed-tilt tables."},
                        {"code": "BOS-02", "name": "Cold-Formed HDG MMS Erection & Bifacial Module Clamping", "rate_code": "MMS_ERECTION", "qty": 4275, "unit": "MT", "factor": 1.0, "rationale": "28.5 MT/MWp × 150 MWp = 4,275 MT HDG E350 steel at 15° seasonal tilt."},
                        {"code": "BOS-03", "name": "33kV HT & 1500V DC Cable Trench Excavation & Sand Bedding", "rate_code": "CABLE_TRENCHING", "qty": 48500, "unit": "m", "factor": 1.0, "rationale": "SLD-optimized radial inverter-to-PSS trenches in flat Thar sandy soil."},
                        {"code": "BOS-04", "name": "Inverter Duty Transformers (IDT 3.125 MVA) & Skid Foundations", "rate_code": "INVERTER_STATION", "qty": 150, "unit": "MWp", "factor": 1.0, "rationale": "48 inverter blocks with RMU, auxiliary transformer & dry-cleaning road access."},
                        {"code": "BOS-05", "name": "220/33kV Pooling Substation (2x 80 MVA) & PPC SCADA Bay", "rate_code": "POOLING_SUBSTATION", "qty": 150, "unit": "MWp", "factor": 1.0, "rationale": "CEA-compliant reactive power controller, ABT metering & bay extension."},
                    ],
                    "sub_items": [
                        {"name": "Robotic Waterless Module Cleaning System (Dry Brushes)", "qty": 150, "unit": "MWp", "unit_cost_inr": 620000.0, "kind": "addon"},
                        {"name": "Weather Monitoring Stations (4x Class-A Pyranometers + SCADA)", "qty": 1, "unit": "LS", "unit_cost_inr": 14500000.0, "kind": "addon"},
                        {"name": "Perimeter Chain-Link Fencing, Peripheral Roads & Drainage", "qty": 150, "unit": "MWp", "unit_cost_inr": 480000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "EPC-01",
                        "vendor_name": "Sterling & Wilson Renewable Energy",
                        "location": "Mumbai / Rajasthan",
                        "lead_time_label": "11 Months",
                        "quoted_unit_value": 3.00,
                        "b1": 1.79,
                        "b2": 0.28,
                        "b3": 0.67,
                        "b4": 0.26,
                        "vendor_notes": "Closest L1 EPC bid; quotes 32.8 MT/MWp MMS steel (+4.3 MT/MWp buffer) and 10.2% EPC OH&P.",
                    },
                    {
                        "vendor_id": "EPC-02",
                        "vendor_name": "Tata Power Solar EPC Division",
                        "location": "Bengaluru / Bikaner",
                        "lead_time_label": "10.5 Months",
                        "quoted_unit_value": 3.18,
                        "b1": 1.86,
                        "b2": 0.31,
                        "b3": 0.72,
                        "b4": 0.29,
                        "vendor_notes": "Includes 14% XLPE HT cable route contingency and premium inverter skid civil allowance.",
                    },
                    {
                        "vendor_id": "EPC-03",
                        "vendor_name": "Vikram Solar Turnkey EPC",
                        "location": "Kolkata / Jaipur",
                        "lead_time_label": "12 Months",
                        "quoted_unit_value": 3.33,
                        "b1": 1.93,
                        "b2": 0.34,
                        "b3": 0.75,
                        "b4": 0.31,
                        "vendor_notes": "Highest module landed markup (+₹1.1/Wp) and 11.8% EPC commercial margin.",
                    },
                ],
            },
            {
                "id": "solar-susten-75mw-rocky-piling",
                "doc_code": "SUSTEN-MH-75MW-GEO-R02",
                "title": "75 MWp Solapur Hard-Rock Geotech Piling & MMS Steel",
                "program": "Mahindra Susten Solapur MSEDCL Utility Plant (75 MWp)",
                "division": "Mahindra Susten — Civil & Structural BoS",
                "category": "Hard-Rock Geotech Piling & MMS Steel Package",
                "cluster_id": "maharashtra_solapur",
                "primary_index_code": "MMS_GALV_STEEL",
                "scale_value": 75,
                "scale_label": "75 MWp (Deccan Basalt Strata)",
                "rfq_id": "RFP-SUSTEN-2026-075MH",
                "revision": "GEOTECH REV 02 (IS 2911 / IS 875)",
                "blueprint_style": "solar_rocky_piling",
                "summary": (
                    "75 MWp utility solar installation in Solapur Deccan basalt terrain with 45% hard-rock strata requiring "
                    "DTH pre-drilling and M30 concrete micropiles: 550 Wp bifacial modules, 31.2 MT/MWp hot-dip galvanized "
                    "MMS steel (2,340 MT), rock-blasted cable trenches, and 132/33kV evacuation bay."
                ),
                "baseline_params": {
                    "cluster_id": "maharashtra_solapur",
                    "capacity_mwp": 75.0,
                    "base_capacity_mwp": 75.0,
                    "module_wattage_wp": 550.0,
                    "rock_piling_pct": 45.0,
                    "base_mms_mt_per_mw": 31.2,
                    "xlpe_33kv_m_per_mw": 185.0,
                    "dc_cable_m_per_mw": 4500.0,
                    "ac_dc_inv_factor": 0.80,
                    "bess_mwh": 0.0,
                    "is_tracker": False,
                    "line_items": [
                        {"code": "GEO-01", "name": "DTH Hard-Rock Pre-Drilling & M30 Micropile Foundation", "rate_code": "CIVIL_PILING", "qty": 75, "unit": "MWp", "factor": 1.0, "rationale": "45% basalt outcrop verified by 36 boreholes; rock-socketed 1.2m piles."},
                        {"code": "GEO-02", "name": "HDG MMS Column/Purlin Erection (Undulating Rock Terrain)", "rate_code": "MMS_ERECTION", "qty": 2430, "unit": "MT", "factor": 1.0, "rationale": "31.2 MT/MWp base adjusted for 550 Wp module footprint & terrain slope."},
                        {"code": "GEO-03", "name": "Rock-Breaker Cable Trenching & Hume Pipe Road Crossings", "rate_code": "CABLE_TRENCHING", "qty": 29500, "unit": "m", "factor": 1.0, "rationale": "Hydraulic rock-breaker trenching along basalt ridges; 0.9m depth."},
                        {"code": "GEO-04", "name": "String Inverter Skid Platforms & LT/HT Switchgear", "rate_code": "INVERTER_STATION", "qty": 75, "unit": "MWp", "factor": 1.0, "rationale": "350 kW string inverters suited to undulating Solapur topography."},
                        {"code": "GEO-05", "name": "132/33kV Pooling Substation & MSETCL Evacuation Bay", "rate_code": "POOLING_SUBSTATION", "qty": 75, "unit": "MWp", "factor": 1.0, "rationale": "Single 100 MVA transformer bay with protection & ABT telemetry."},
                    ],
                    "sub_items": [
                        {"name": "Rock Anchor Pull-Out Testing & 3D Topo Drone Survey", "qty": 1, "unit": "LS", "unit_cost_inr": 6800000.0, "kind": "addon"},
                        {"name": "Stormwater Culverts, Gabion Retaining Walls & Site Roads", "qty": 75, "unit": "MWp", "unit_cost_inr": 720000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "EPC-04",
                        "vendor_name": "Larsen & Toubro Renewables EPC",
                        "location": "Pune / Solapur",
                        "lead_time_label": "9.5 Months",
                        "quoted_unit_value": 3.35,
                        "b1": 1.88,
                        "b2": 0.47,
                        "b3": 0.69,
                        "b4": 0.31,
                        "vendor_notes": "Assumes 70% blanket hard-rock piling despite boreholes showing only 45% basalt strata.",
                    },
                    {
                        "vendor_id": "EPC-05",
                        "vendor_name": "Waaree Renewable Technologies EPC",
                        "location": "Mumbai / Maharashtra",
                        "lead_time_label": "10 Months",
                        "quoted_unit_value": 3.19,
                        "b1": 1.83,
                        "b2": 0.42,
                        "b3": 0.65,
                        "b4": 0.29,
                        "vendor_notes": "Closest L1 bid; competitive module pricing but pads MMS steel at 36.5 MT/MWp (+4.1 MT/MWp over SOP).",
                    },
                    {
                        "vendor_id": "EPC-06",
                        "vendor_name": "Jakson Green Infra Projects",
                        "location": "Noida / Pune",
                        "lead_time_label": "10.5 Months",
                        "quoted_unit_value": 3.51,
                        "b1": 1.94,
                        "b2": 0.52,
                        "b3": 0.72,
                        "b4": 0.33,
                        "vendor_notes": "High rock-trenching rate (₹940/m vs. ₹669/m DNA) and 12.2% EPC margin.",
                    },
                ],
            },
            {
                "id": "solar-susten-100mw-bess-hybrid",
                "doc_code": "SUSTEN-GJ-100MW-BESS-R03",
                "title": "100 MWp + 40 MWh BESS Khavda Hybrid Substation & XLPE",
                "program": "Mahindra Susten Khavda FDRE Peak-Power Hybrid (100 MWp + 40 MWh)",
                "division": "Mahindra Susten — Firm & Dispatchable RE (FDRE)",
                "category": "Utility Solar + LFP BESS Hybrid & 220kV Substation",
                "cluster_id": "gujarat_kutch",
                "primary_index_code": "BESS_LFP_KWH",
                "scale_value": 100,
                "scale_label": "100 MWp + 40 MWh LFP BESS",
                "rfq_id": "RFP-SUSTEN-2026-100KHV",
                "revision": "HYBRID SLD REV 03 (UL 9540A / IEC)",
                "blueprint_style": "solar_bess_hybrid",
                "summary": (
                    "100 MWp high-wind coastal solar plant paired with 40 MWh containerized liquid-cooled LFP BESS "
                    "(8x 5 MWh blocks, 2-hour peak evening discharge) in Khavda RE Park: 610 Wp bifacial modules, "
                    "50 m/s cyclonic wind-rated 30.5 MT/MWp HDG/Zn-Al-Mg MMS, heavy-duty 33kV XLPE ring main, "
                    "bi-directional PCS, and 220/33kV GIS hybrid substation."
                ),
                "baseline_params": {
                    "cluster_id": "gujarat_kutch",
                    "capacity_mwp": 100.0,
                    "base_capacity_mwp": 100.0,
                    "module_wattage_wp": 610.0,
                    "rock_piling_pct": 15.0,
                    "base_mms_mt_per_mw": 30.5,
                    "xlpe_33kv_m_per_mw": 195.0,
                    "dc_cable_m_per_mw": 4100.0,
                    "ac_dc_inv_factor": 0.80,
                    "bess_mwh": 40.0,
                    "is_tracker": False,
                    "line_items": [
                        {"code": "HYB-01", "name": "Coastal Sulfate-Resistant Pile Foundation (50 m/s Wind)", "rate_code": "CIVIL_PILING", "qty": 100, "unit": "MWp", "factor": 1.0, "rationale": "SRC cement + 1.8m pile embedment for Khavda saline mudflat & high wind."},
                        {"code": "HYB-02", "name": "High-Wind PosMAC / HDG MMS Assembly & Module Mounting", "rate_code": "MMS_ERECTION", "qty": 2940, "unit": "MT", "factor": 1.0, "rationale": "610 Wp modules reduce steel to ~29.4 MT/MWp despite 50 m/s wind load."},
                        {"code": "HYB-03", "name": "33kV XLPE Ring-Main & BESS Interconnect Trenching", "rate_code": "CABLE_TRENCHING", "qty": 36000, "unit": "m", "factor": 1.0, "rationale": "Dual-circuit 33kV trenching linking PV blocks and BESS yard to PSS."},
                        {"code": "HYB-04", "name": "PV Inverter Stations & Auxiliary Transformers", "rate_code": "INVERTER_STATION", "qty": 100, "unit": "MWp", "factor": 1.0, "rationale": "IP66 coastal-corrosion-rated inverter skids with anti-salt filters."},
                        {"code": "HYB-05", "name": "220/33kV Hybrid Pooling Substation & EMS Grid Controller", "rate_code": "POOLING_SUBSTATION", "qty": 100, "unit": "MWp", "factor": 1.0, "rationale": "FDRE dispatch controller synchronizing solar + BESS ramp rate."},
                        {"code": "HYB-06", "name": "40 MWh LFP BESS Pad Civil, Bi-Directional PCS & UL9540A Fire", "rate_code": "BESS_INTEGRATION", "qty": 40, "unit": "MWh", "factor": 1.0, "rationale": "8x 5 MWh containers, 20 MW PCS, aerosol fire suppression & chiller loop."},
                    ],
                    "sub_items": [
                        {"name": "Energy Management System (EMS) + AGC Telemetry & Cyber Vault", "qty": 1, "unit": "LS", "unit_cost_inr": 26500000.0, "kind": "addon"},
                        {"name": "Coastal Anti-Corrosion Epoxy & Raised RCC Cable Trestles", "qty": 100, "unit": "MWp", "unit_cost_inr": 650000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "HYB-01",
                        "vendor_name": "Fluence-Sterling Hybrid Consortium",
                        "location": "Ahmedabad / Mumbai",
                        "lead_time_label": "13 Months",
                        "quoted_unit_value": 3.73,
                        "b1": 1.77,
                        "b2": 0.31,
                        "b3": 1.33,
                        "b4": 0.32,
                        "vendor_notes": "Closest L1 bid; competitive BESS rack pricing but pads PCS integration & 33kV XLPE cable length by +28%.",
                    },
                    {
                        "vendor_id": "HYB-02",
                        "vendor_name": "Sungrow-Hartek FDRE Turnkey JV",
                        "location": "Gurgaon / Khavda",
                        "lead_time_label": "12.5 Months",
                        "quoted_unit_value": 3.94,
                        "b1": 1.83,
                        "b2": 0.34,
                        "b3": 1.42,
                        "b4": 0.35,
                        "vendor_notes": "Marks up LFP battery racks to ₹14,200/kWh vs. ₹12,400/kWh CIF benchmark and charges 11.5% OH&P.",
                    },
                    {
                        "vendor_id": "HYB-03",
                        "vendor_name": "L&T Energy Renewables & BESS",
                        "location": "Chennai / Gujarat",
                        "lead_time_label": "12 Months",
                        "quoted_unit_value": 4.11,
                        "b1": 1.88,
                        "b2": 0.37,
                        "b3": 1.49,
                        "b4": 0.37,
                        "vendor_notes": "High coastal substation risk contingency (+₹18 Cr) and 12% EPC commercial margin.",
                    },
                ],
            },
            {
                "id": "solar-susten-30mw-agro-tracker",
                "doc_code": "SUSTEN-KA-30MW-TRK-R01",
                "title": "30 MWp Pavagada Single-Axis Tracker Open-Access Plant",
                "program": "Mahindra Susten Pavagada C&I Captive Tracker Plant (30 MWp)",
                "division": "Mahindra Susten — C&I Open-Access IPP",
                "category": "Single-Axis Tracker Solar & High-Wp Bifacial BoS",
                "cluster_id": "karnataka_pavagada",
                "primary_index_code": "STRING_INV_KW",
                "scale_value": 30,
                "scale_label": "30 MWp 1P Tracker (Open-Access)",
                "rfq_id": "RFP-SUSTEN-2026-030KA",
                "revision": "TRACKER GFC REV 01 (IEC 62817)",
                "blueprint_style": "solar_agro_tracker",
                "summary": (
                    "30 MWp high-yield 1P Single-Axis Tracker (±55° E-W) open-access plant in Pavagada for Mahindra "
                    "Auto/Farm captive green power: 660 Wp TOPCon bifacial modules, self-powered slew drives with "
                    "backtracking algorithms (+2.8% CUF boost), 32.0 MT/MWp torque-tube MMS steel, and 66/33kV bay."
                ),
                "baseline_params": {
                    "cluster_id": "karnataka_pavagada",
                    "capacity_mwp": 30.0,
                    "base_capacity_mwp": 30.0,
                    "module_wattage_wp": 660.0,
                    "rock_piling_pct": 20.0,
                    "base_mms_mt_per_mw": 32.0,
                    "xlpe_33kv_m_per_mw": 175.0,
                    "dc_cable_m_per_mw": 4350.0,
                    "ac_dc_inv_factor": 0.80,
                    "bess_mwh": 0.0,
                    "is_tracker": True,
                    "line_items": [
                        {"code": "TRK-01", "name": "Tracker Pier Piling (W6×9 Galvanized I-Beams, 20% Rock)", "rate_code": "CIVIL_PILING", "qty": 30, "unit": "MWp", "factor": 1.0, "rationale": "660 Wp modules reduce pier count by 11% vs. 550 Wp reference layout."},
                        {"code": "TRK-02", "name": "Octagonal Torque Tube, Damper & Bifacial Module Mounting", "rate_code": "MMS_ERECTION", "qty": 875, "unit": "MT", "factor": 1.0, "rationale": "High-strength torque tubes with 29.1 MT/MWp net intensity at 660 Wp."},
                        {"code": "TRK-03", "name": "1P Single-Axis Tracker Slew Drives, Controllers & Anemometers", "rate_code": "TRACKER_DRIVE_INST", "qty": 30, "unit": "MWp", "factor": 1.0, "rationale": "Self-powered DC slew actuators + terrain-following backtracking SCADA."},
                        {"code": "TRK-04", "name": "33kV HT & DC Home-Run Cable Trenching", "rate_code": "CABLE_TRENCHING", "qty": 12400, "unit": "m", "factor": 1.0, "rationale": "5.8m tracker row pitch minimizes trench crossings and shading losses."},
                        {"code": "TRK-05", "name": "350 kW String Inverters & 33kV Ring Switchgear", "rate_code": "INVERTER_STATION", "qty": 30, "unit": "MWp", "factor": 1.0, "rationale": "Distributed MPPT per tracker row maximizes bifacial rear-side gain."},
                        {"code": "TRK-06", "name": "66/33kV Open-Access Evacuation Bay & ABT Metering", "rate_code": "POOLING_SUBSTATION", "qty": 30, "unit": "MWp", "factor": 1.0, "rationale": "KPTCL open-access pooling tie-in with dual ABT meters."},
                    ],
                    "sub_items": [
                        {"name": "Bifacial Albedo Ground Grading & Agri-Shade Clearance Prep", "qty": 30, "unit": "MWp", "unit_cost_inr": 390000.0, "kind": "addon"},
                        {"name": "Tracker SCADA Backtracking & Wind-Stow Telemetry License", "qty": 1, "unit": "LS", "unit_cost_inr": 4200000.0, "kind": "addon"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "TRK-01",
                        "vendor_name": "Nextracker-Gensol Turnkey EPC",
                        "location": "Bengaluru / Pavagada",
                        "lead_time_label": "8 Months",
                        "quoted_unit_value": 3.25,
                        "b1": 1.79,
                        "b2": 0.56,
                        "b3": 0.61,
                        "b4": 0.29,
                        "vendor_notes": "Closest L1 bid; over-quotes tracker slew drive package by ₹4.2L/MW and 11.4% EPC OH&P.",
                    },
                    {
                        "vendor_id": "TRK-02",
                        "vendor_name": "Arctech-AmpIn C&I Solar EPC",
                        "location": "Hyderabad / Karnataka",
                        "lead_time_label": "8.5 Months",
                        "quoted_unit_value": 3.50,
                        "b1": 1.88,
                        "b2": 0.63,
                        "b3": 0.67,
                        "b4": 0.32,
                        "vendor_notes": "Uses 35.4 MT/MWp heavy torque tube spec without credit for 660 Wp high-wattage module savings.",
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

        capacity_mwp = max(5.0, float(params.get("capacity_mwp", 100.0)))
        base_cap = max(5.0, float(params.get("base_capacity_mwp", capacity_mwp)))
        cap_scale = capacity_mwp / base_cap
        # Slight economy-of-scale on shared substation & civil mobilization when plant size grows
        econ_scale = (base_cap / capacity_mwp) ** 0.06

        module_wattage_wp = max(450.0, min(750.0, float(params.get("module_wattage_wp", 580.0))))
        # Higher module wattage reduces module count per MWp → reduces MMS steel MT/MW & piling count!
        wattage_factor = (580.0 / module_wattage_wp) ** 0.72

        rock_piling_pct = max(
            0.0,
            min(80.0, float(params.get("rock_piling_pct", cluster.get("default_rock_piling_pct", 10.0)))),
        )
        default_rock_pct = float(cluster.get("default_rock_piling_pct", 10.0))
        # Relative rock adjustment so cluster baseline is exact and slider reacts cleanly
        rock_delta_mult = max(0.75, 1.0 + ((rock_piling_pct - default_rock_pct) / 100.0) * 0.72)

        epc_margin_pct = (
            float(params["epc_margin_pct_override"])
            if params.get("epc_margin_pct_override") is not None
            else float(cluster.get("epc_margin_pct", 8.8))
        )

        # Resolve India solar commodity indices
        mms_steel_rate = (
            float(params["mms_steel_rate_override"])
            if params.get("mms_steel_rate_override") is not None
            else float(indices["MMS_GALV_STEEL"]["rate_inr"])
        )
        mod_rate_wp = float(indices["BIFACIAL_MOD_WP"]["rate_inr"])
        xlpe_rate_m = float(indices["XLPE_CABLE_33KV"]["rate_inr"])
        dc_cable_rate_m = float(indices["DC_CABLE_6SQMM"]["rate_inr"])
        bess_lfp_rate_kwh = float(indices["BESS_LFP_KWH"]["rate_inr"])
        inv_rate_kw = float(indices["STRING_INV_KW"]["rate_inr"])

        # 1. Bucket 1 — Modules & MMS Galvanized Steel
        base_mms_mt_per_mw = float(params.get("base_mms_mt_per_mw", 28.5))
        eff_mms_mt_per_mw = round(base_mms_mt_per_mw * wattage_factor, 2)
        total_mms_mt = eff_mms_mt_per_mw * capacity_mwp

        modules_cost_inr = capacity_mwp * 1_000_000.0 * mod_rate_wp
        mms_steel_cost_inr = total_mms_mt * mms_steel_rate
        b1_total_inr = modules_cost_inr + mms_steel_cost_inr

        # 2. Bucket 2 & 3 Execution Line Items (Mapped to Cluster Rates)
        rate_table = cluster["rates"]
        b2_exec_codes = {"CIVIL_PILING", "MMS_ERECTION", "CABLE_TRENCHING", "TRACKER_DRIVE_INST"}
        line_items_out = []
        b2_total_inr = 0.0
        b3_exec_inr = 0.0

        for idx, item in enumerate(params.get("line_items", [])):
            r_code = item.get("rate_code", "CIVIL_PILING")
            r_info = rate_table.get(r_code) or {
                "name": item.get("name", r_code),
                "rate_inr": float(item.get("rate_override", 500000.0)),
                "unit": item.get("unit", "MWp"),
                "category": "Civil & Piling",
            }
            base_rate = (
                float(item["rate_override"])
                if item.get("rate_override") is not None
                else float(r_info["rate_inr"])
            )
            raw_qty = max(0.0, float(item.get("qty", 0.0)))
            factor = max(0.1, float(item.get("factor", 1.0)))

            # Physics-grounded scaling when What-If sliders move
            if r_code == "CIVIL_PILING":
                eff_qty = round(raw_qty * cap_scale, 2)
                eff_rate = round(base_rate * wattage_factor * rock_delta_mult, 2)
            elif r_code == "MMS_ERECTION":
                eff_qty = round(total_mms_mt, 1)
                eff_rate = round(base_rate, 2)
            elif r_code == "CABLE_TRENCHING":
                eff_qty = round(raw_qty * cap_scale, 1)
                eff_rate = round(base_rate * rock_delta_mult, 2)
            elif r_code == "TRACKER_DRIVE_INST":
                eff_qty = round(raw_qty * cap_scale, 2)
                eff_rate = round(base_rate * (0.4 + 0.6 * wattage_factor), 2)
            elif r_code == "POOLING_SUBSTATION":
                eff_qty = round(raw_qty * cap_scale, 2)
                eff_rate = round(base_rate * econ_scale, 2)
            elif r_code == "BESS_INTEGRATION":
                eff_qty = round(raw_qty, 2)
                eff_rate = round(base_rate, 2)
            else:
                eff_qty = round(raw_qty * cap_scale, 2)
                eff_rate = round(base_rate, 2)

            line_total = round(eff_qty * eff_rate * factor, 2)
            if r_code in b2_exec_codes:
                b2_total_inr += line_total
            else:
                b3_exec_inr += line_total

            line_items_out.append({
                "code": item.get("code", f"BOS-{idx + 1:02d}"),
                "name": item.get("name", r_info["name"]),
                "rationale": item.get("rationale", ""),
                "rate_code": r_code,
                "rate_name": r_info["name"],
                "qty": eff_qty,
                "unit": item.get("unit", r_info.get("unit", "MWp")),
                "rate_inr": eff_rate,
                "factor": round(factor, 2),
                "factor_label": "Mult",
                "total_inr": line_total,
                "unit_impact": round((line_total / 1e7) / capacity_mwp, 3),
                "editable_fields": ["rate_code", "qty", "factor"],
            })

        # 3. Bucket 3 — XLPE 33kV, DC 6 sq.mm Cables, Inverters, BESS LFP Racks & BoS Sub-Items
        xlpe_m_per_mw = float(params.get("xlpe_33kv_m_per_mw", 170.0))
        dc_m_per_mw = float(params.get("dc_cable_m_per_mw", 4200.0))
        ac_dc_inv_factor = float(params.get("ac_dc_inv_factor", 0.80))
        bess_mwh = max(0.0, float(params.get("bess_mwh", 0.0)))

        xlpe_cost_inr = xlpe_m_per_mw * capacity_mwp * xlpe_rate_m
        dc_cable_cost_inr = dc_m_per_mw * capacity_mwp * dc_cable_rate_m
        inverter_cost_inr = ac_dc_inv_factor * capacity_mwp * 1000.0 * inv_rate_kw
        bess_rack_cost_inr = bess_mwh * 1000.0 * bess_lfp_rate_kwh

        sub_items_out = []
        sub_addons_inr = 0.0
        for s in params.get("sub_items", []):
            sqty = float(s.get("qty", 0))
            if s.get("unit") == "MWp":
                sqty = round(sqty * cap_scale, 2)
            suc = float(s.get("unit_cost_inr", 0))
            stot = round(sqty * suc, 2)
            sub_addons_inr += stot
            sub_items_out.append({
                "name": s.get("name", "BoS Scope Item"),
                "qty": sqty,
                "unit": s.get("unit", "LS"),
                "unit_cost_inr": suc,
                "total_inr": stot,
                "kind": s.get("kind", "deduction" if stot < 0 else "addon"),
            })

        b3_total_inr = b3_exec_inr + xlpe_cost_inr + dc_cable_cost_inr + inverter_cost_inr + bess_rack_cost_inr + sub_addons_inr

        # 4. Bucket 4 — EPC OH&P, Engineering, Insurance & Commissioning Margin
        direct_capex_inr = b1_total_inr + b2_total_inr + b3_total_inr
        b4_total_inr = max(0.0, direct_capex_inr * (epc_margin_pct / 100.0))
        total_capex_inr = max(1.0, direct_capex_inr + b4_total_inr)
        total_capex_cr = round(total_capex_inr / 1e7, 2)

        # Normalize to ₹ Cr/MW
        b1_cr_mw = round((b1_total_inr / 1e7) / capacity_mwp, 2)
        b2_cr_mw = round((b2_total_inr / 1e7) / capacity_mwp, 2)
        b3_cr_mw = round((b3_total_inr / 1e7) / capacity_mwp, 2)
        b4_cr_mw = round((b4_total_inr / 1e7) / capacity_mwp, 2)
        unit_cr_mw = round(b1_cr_mw + b2_cr_mw + b3_cr_mw + b4_cr_mw, 2)

        # 5. Deterministic 25-Year LCOE (₹/kWh) at 10.5% WACC
        wacc = float(guardrails.get("wacc_pct", 10.5)) / 100.0
        life_yrs = int(guardrails.get("plant_life_years", 25))
        dc_ac_ratio = float(guardrails.get("dc_ac_ratio", 1.25))
        crf = (wacc * ((1.0 + wacc) ** life_yrs)) / (((1.0 + wacc) ** life_yrs) - 1.0)

        is_tracker = bool(params.get("is_tracker", False))
        base_cuf_pct = float(cluster.get("cuf_pct", 25.0))
        eff_cuf_pct = round(base_cuf_pct + (2.8 if is_tracker else 0.0) + (1.2 if bess_mwh > 0 else 0.0), 1)
        # Convert AC CUF to DC-side yield per MWp with 25-yr average 0.92 degradation factor
        annual_kwh_per_mwp = 1000.0 * 8760.0 * ((eff_cuf_pct / 100.0) / dc_ac_ratio) * 0.92
        capex_per_mwp_inr = unit_cr_mw * 1e7
        annualized_capex_per_mwp = capex_per_mwp_inr * crf
        om_per_mwp_yr = float(cluster.get("om_inr_mw_yr", 430000.0)) + (
            (bess_mwh * 280000.0) / capacity_mwp if bess_mwh > 0 else 0.0
        )
        lcoe_inr_kwh = round((annualized_capex_per_mwp + om_per_mwp_yr) / max(1.0, annual_kwh_per_mwp), 2)
        # Sensitivity: exact ₹/kWh LCOE impact per ₹0.10 Cr/MW capex overrun
        lcoe_delta_per_10l_mw = round((1_000_000.0 * crf) / max(1.0, annual_kwh_per_mwp), 3)

        # Deterministic Audit Checks
        mms_cap = float(guardrails.get("max_mms_steel_mt_per_mw", 34.0))
        xlpe_cap = float(guardrails.get("max_xlpe_33kv_m_per_mw", 210.0))
        audit_checks = [
            {
                "title": f"MMS Galvanized Steel Intensity Check (≤{mms_cap:.0f} MT/MWp SOP)",
                "status": "PASS" if eff_mms_mt_per_mw <= mms_cap else "WARN",
                "detail": (
                    f"Active MMS steel intensity is {eff_mms_mt_per_mw:.2f} MT/MWp with {int(module_wattage_wp)} Wp bifacial modules "
                    f"(total {total_mms_mt:,.0f} MT) — within Susten ≤{mms_cap:.0f} MT/MWp benchmark."
                    if eff_mms_mt_per_mw <= mms_cap
                    else f"MMS steel intensity {eff_mms_mt_per_mw:.2f} MT/MWp breaches {mms_cap:.0f} MT/MWp SOP cap — upgrade module Wp or optimize purlin gauge!"
                ),
                "impact_text": f"{eff_mms_mt_per_mw:.1f} MT/MWp",
            },
            {
                "title": f"33kV XLPE & 1500V DC Cable Padding Check (≤{int(xlpe_cap)} m/MWp)",
                "status": "PASS" if xlpe_m_per_mw <= xlpe_cap else "WARN",
                "detail": (
                    f"SLD-verified 33kV XLPE ({xlpe_m_per_mw:.0f} m/MWp) & DC 6 sq.mm ({dc_m_per_mw:,.0f} m/MWp) "
                    f"cabling totals ₹{(xlpe_cost_inr + dc_cable_cost_inr)/1e7:.2f} Cr; reject EPC bids padding >15% route slack."
                ),
                "impact_text": f"{int(xlpe_m_per_mw)} m/MWp",
            },
            {
                "title": f"25-Year LCOE Viability & WACC Sensitivity ({wacc*100:.1f}% WACC)",
                "status": "PASS" if lcoe_inr_kwh <= (3.65 if bess_mwh > 0 else 2.95) else "WARN",
                "detail": (
                    f"Deterministic LCOE is ₹{lcoe_inr_kwh:.2f}/kWh at {eff_cuf_pct:.1f}% CUF (CRF={crf:.4f}, 25-yr life). "
                    f"Every ₹0.10 Cr/MW EPC overquote adds +₹{lcoe_delta_per_10l_mw:.3f}/kWh to PPA tariff."
                ),
                "impact_text": f"₹{lcoe_inr_kwh:.2f}/kWh",
            },
        ]

        detailed_buckets = [
            {"key": "modules", "name": "Bifacial PV Modules", "value": round((modules_cost_inr / 1e7) / capacity_mwp, 2), "color": "#38BDF8"},
            {"key": "mms", "name": "HDG MMS Steel", "value": round((mms_steel_cost_inr / 1e7) / capacity_mwp, 2), "color": "#818CF8"},
            {"key": "civil", "name": "Civil Piling & Trench", "value": b2_cr_mw, "color": "#F59E0B"},
            {"key": "elec", "name": "XLPE, Inv & Substation", "value": round(((b3_total_inr - bess_rack_cost_inr) / 1e7) / capacity_mwp, 2), "color": "#FB923C"},
            {"key": "bess", "name": "LFP BESS Racks", "value": round((bess_rack_cost_inr / 1e7) / capacity_mwp, 2), "color": "#A78BFA"},
            {"key": "epc", "name": "EPC OH&P & Margin", "value": b4_cr_mw, "color": "#10B981"},
        ]

        return {
            "pack_id": self.pack_id,
            "cluster_id": cluster["id"],
            "cluster_name": cluster["name"],
            "unit_should_cost": unit_cr_mw,
            "unit_symbol": "₹ Cr/MW",
            "unit_decimals": 2,
            "total_package_should_cost_inr": round(total_capex_inr, 2),
            "total_package_cr": total_capex_cr,
            "scale_value": capacity_mwp,
            "scale_label": f"{int(capacity_mwp)} MWp" + (f" + {int(bess_mwh)} MWh BESS" if bess_mwh > 0 else ""),
            "annual_savings_multiplier_cr": capacity_mwp,
            "lifecycle_years": 1,
            "compare_buckets": {"b1": b1_cr_mw, "b2": b2_cr_mw, "b3": b3_cr_mw, "b4": b4_cr_mw},
            "detailed_buckets": [d for d in detailed_buckets if d["value"] > 0],
            "line_items": line_items_out,
            "sub_items": sub_items_out,
            "audit_checks": audit_checks,
            "assumptions": {
                "capacity_mwp": int(capacity_mwp),
                "mms_steel_rate_inr_mt": round(mms_steel_rate, 0),
                "module_wattage_wp": int(module_wattage_wp),
                "rock_piling_pct": round(rock_piling_pct, 1),
                "epc_margin_pct": round(epc_margin_pct, 1),
                "mms_steel_mt_per_mw": eff_mms_mt_per_mw,
                "total_mms_mt": round(total_mms_mt, 0),
                "cuf_pct": eff_cuf_pct,
                "lcoe_inr_kwh": lcoe_inr_kwh,
                "wacc_pct": round(wacc * 100.0, 1),
                "bess_mwh": round(bess_mwh, 1),
            },
            "summary_tiles": [
                {"label": "Total Plant Capex ZBC", "value": f"₹{total_capex_cr:.1f} Cr", "tone": "sky"},
                {"label": "Live LCOE (10.5% WACC)", "value": f"₹{lcoe_inr_kwh:.2f}/kWh", "tone": "emerald"},
                {"label": "MMS Steel Intensity", "value": f"{eff_mms_mt_per_mw:.1f} MT/MWp", "tone": "amber"},
            ],
        }

    # ------------------------------------------------------------------
    # Gemini 4 Hydrogen Prompt Specializations for PRAMAN-SOLAR
    # ------------------------------------------------------------------

    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        idx_list = ", ".join(
            f"{c} ({v['name']}, ₹{v['rate_inr']}/{v['unit']})"
            for c, v in dna["indices"].items()
        )
        return f"""You are Agent 1 (Principal Solar/BESS EPC Engineer & SLD Extraction Specialist) inside PRAMAN-SOLAR for Mahindra Susten.
Inspect the attached electrical Single-Line Diagram (SLD), MMS structural drawing, geotech borehole strata log, BESS yard schematic, or EPC BoS bid PDF carefully.
Extract EVERY visible technical parameter: DC capacity (MWp), AC capacity (MWac), bifacial module rating (Wp), MMS galvanized steel intensity (MT/MWp), hard-rock piling %, 33kV XLPE & 6 sq.mm DC cable routing lengths, inverter topology, pooling substation voltage (132/220kV), single-axis tracker configuration, or LFP BESS MWh storage block.
Map the primary material/equipment index to the closest Susten DNA Vault code from: {idx_list}.
Spot 2-4 concrete EPC bid padding traps (inflated MMS steel >34 MT/MWp, blanket hard-rock piling assumptions, padded XLPE cable lengths, or oversized EPC margins).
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
        return f"""You are Agent 2 (Zero-Based Solar & BESS EPC Cost Architect) inside PRAMAN-SOLAR for Mahindra Susten.
Build an auditable bottom-up BoS execution schedule for our deterministic Python engine to calculate exact ₹ Cr/MW Capex and 25-year LCOE (₹/kWh).

EXTRACTED SLD / GEOTECH PROFILE:
{json.dumps(extraction, indent=2)}

TARGET SOLAR PARK ZONE: {cluster['name']} (CUF={cluster['cuf_pct']}%, Rock Factor={cluster['rock_factor']}, Fair EPC Margin={cluster['epc_margin_pct']}%)

AVAILABLE SUSTEN DNA EXECUTION RATE CODES (USE ONLY THESE EXACT rate_code KEYS):
{rates_str}

RULES:
1. Map every civil, piling, MMS erection, trenching, inverter station, substation, tracker, or BESS integration line item to an exact rate_code above.
2. Set primary_override_pct to the verified site hard-rock piling complexity percentage (0% to 60%).
3. Keep physical quantities tightly grounded in the SLD / baseline hint: {json.dumps(params_hint)}
Return strictly valid JSON matching the requested schema."""

    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        return f"""You are Agent 3 & 4 (Chief Renewables Procurement & Project Finance Forensics Advisor) for Mahindra Susten (PRAMAN-SOLAR).
Analyze the deterministic ₹ Cr/MW Should-Cost, live LCOE (₹/kWh), and EPC Contractor Bids below.

PLANT CONTEXT: {json.dumps(item_meta, indent=2)}
SLD / GEOTECH EXTRACTION: {json.dumps(extraction, indent=2)}
DETERMINISTIC SHOULD-COST & LCOE: {json.dumps(should_cost, indent=2)}
EPC BID VARIANCE FORENSICS: {json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact ₹ Cr/MW and total ₹ Cr padding per EPC bidder (MMS steel MT/MWp inflation, blanket rock-piling claims, XLPE cable slack, BESS rack markups, or inflated EPC OH&P).
2. State the exact LCOE (₹/kWh) tariff impact of eliminating EPC bid overquotes.
3. Propose a realistic target_negotiated_unit_value (within ±3% of ₹ Cr/MW Should-Cost) and 3-4 actionable Value Engineering ideas (e.g., 660–700 Wp TOPCon upgrade, PosMAC cold-formed purlins, SLD cable optimization, string vs. central inverter topology).
4. Draft a crisp, quantitative counter-offer brief from Mahindra Susten Procurement & Engineering to the L1 EPC contractor.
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
                "code": li.get("code", f"BOS-{idx + 1:02d}"),
                "name": li.get("name", "Solar BoS Work Item"),
                "rate_code": r_code,
                "qty": max(1.0, float(li.get("qty", 50.0))),
                "unit": cluster["rates"][r_code]["unit"],
                "factor": max(0.2, float(li.get("factor", 1.0))),
                "rationale": li.get("rationale", ""),
            })

        merged = dict(base_params)
        merged["cluster_id"] = cluster_id
        merged["rock_piling_pct"] = max(
            0.0,
            min(60.0, float(routing.get("primary_override_pct", merged.get("rock_piling_pct", cluster.get("default_rock_piling_pct", 10.0))))),
        )
        if not merged.get("capacity_mwp"):
            q = float(extraction.get("primary_quantity_value") or 100.0)
            merged["capacity_mwp"] = q if 5.0 <= q <= 1000.0 else 100.0
            merged["base_capacity_mwp"] = merged["capacity_mwp"]
        if line_items:
            merged["line_items"] = line_items
        if routing.get("sub_items"):
            merged["sub_items"] = [
                {
                    "name": s["name"],
                    "qty": s["qty"],
                    "unit": "LS",
                    "unit_cost_inr": s["unit_cost_inr"],
                    "kind": "deduction" if s["qty"] * s["unit_cost_inr"] < 0 else "addon",
                }
                for s in routing["sub_items"]
            ]
        return merged

    # ------------------------------------------------------------------
    # High-Resolution Solar SLD, Geotech, Hybrid BESS & Tracker Blueprints
    # ------------------------------------------------------------------

    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        style = sample.get("blueprint_style", "solar_sld_150mw")
        amber_accent = (245, 158, 11)
        notes_map = {
            "solar_sld_150mw": [
                "DC ARRAY: 150 MWp (580 Wp TOPCON BIFACIAL) - 1500V STRING TOPOLOGY.",
                "MMS STEEL SOP: 28.5 MT/MWp HDG E350 - REJECT EPC BIDS > 34 MT/MWp.",
                "INVERTERS: 48x 3.125 MW CENTRAL SKIDS (120 MWac, DC:AC = 1.25).",
                "XLPE HT CABLING: 24.8 km 33kV 3C x 300mm2 AL (165 m/MWp <= 210 CAP).",
                "EVACUATION: 220/33kV PSS (2x 80 MVA) - CUF 26.5% | LCOE Rs.2.10/kWh.",
            ],
            "solar_rocky_piling": [
                "GEOTECH BOREHOLES (36 NOS): 45% BASALT ROCK (REJECT 70% BLANKET BID).",
                "FOUNDATION: DTH PRE-DRILLED 1.2m M30 MICROPILES (PULL-OUT >= 22 kN).",
                "MMS STEEL: 31.2 MT/MWp BASE (550 Wp); 660 Wp VE CUTS STEEL BY ~13%.",
                "TRENCHING: HYDRAULIC ROCK-BREAKER 0.9m DEPTH + SAND CUSHION & TILES.",
                "EVACUATION: 132/33kV MSETCL BAY - 75 MWp SOLAPUR PARK (CUF 23.4%).",
            ],
            "solar_bess_hybrid": [
                "HYBRID FDRE: 100 MWp BIFACIAL SOLAR + 40 MWh LIQUID-COOLED LFP BESS.",
                "WIND DESIGN: KHAVDA 50 m/s CYCLONIC WIND - POSMAC 30.5 MT/MWp MMS.",
                "BESS BLOCKS: 8x 5 MWh LFP (UL 9540A) + 20 MW BI-DIR PCS + EMS AGC.",
                "XLPE RING MAIN: 19.5 km 33kV DUAL-CIRCUIT (REJECT +28% ROUTE PAD).",
                "GRID TIE-IN: 220/33kV GIS SUBSTATION - CUF 27.0% @ 10.5% WACC.",
            ],
            "solar_agro_tracker": [
                "TRACKER: 1P SINGLE-AXIS (+/-55 DEG E-W) SELF-POWERED SLEW DRIVES.",
                "MODULES: 660 Wp TOPCON BIFACIAL - REDUCES MMS TO 29.1 MT/MWp.",
                "GEOMETRY: 5.8m ROW PITCH, GCR 0.38, BACKTRACKING (+2.8% CUF GAIN).",
                "WIND STOW: ANEMOMETER STOW AT 18 m/s GUSTS; END-PIER DAMPERS.",
                "OPEN ACCESS: 30 MWp PAVAGADA KPTCL 66/33kV CAPTIVE EVACUATION BAY.",
            ],
        }
        img, draw = create_blueprint_canvas(
            org_header="MAHINDRA SUSTEN | RENEWABLES EPC ENG.",
            pack_code=self.pack_code,
            title=sample["title"],
            subtitle=f"PLANT: {sample['program']}",
            doc_code=sample["doc_code"],
            revision=sample["revision"],
            spec_label=f"INDEX: {sample['primary_index_code']}",
            metric_label=f"CAPACITY: {sample['scale_label']}",
            notes_title="SUSTEN TECHNICAL SLD, MMS STEEL & LCOE AUDIT NOTES:",
            notes=notes_map.get(style, notes_map["solar_sld_150mw"]),
            accent=amber_accent,
        )

        f_xs = get_font(12)
        f_sm = get_font(13)
        f_md = get_font(16)
        f_lg = get_font(19)

        if style == "solar_sld_150mw":
            draw.text((70, 102), "150 MWp / 120 MWac ELECTRICAL SINGLE-LINE DIAGRAM (SLD) — 1500V DC TO 220kV GRID", fill=AMBER, font=f_lg)

            # 4 PV Block Columns -> Inverters -> 33kV Bus -> 220/33kV Transformers
            for i in range(4):
                bx = 95 + i * 225
                # PV Array Block
                draw.rectangle([bx, 175, bx + 185, 275], fill=(18, 38, 66), outline=DIM_COLOR, width=2)
                for r in range(3):
                    for c in range(4):
                        draw.rectangle([bx + 12 + c * 42, 188 + r * 24, bx + 48 + c * 42, 208 + r * 24], fill=(22, 54, 92), outline=(56, 189, 248), width=1)
                draw.text((bx + 10, 260), f"BLOCK {i+1}: 37.5 MWp", fill=LINE_MAIN, font=f_xs)

                # DC Line down to Inverter Skid
                cx = bx + 92
                draw.line([(cx, 275), (cx, 330)], fill=AMBER, width=3)
                draw.text((cx + 8, 292), "1500V DC", fill=AMBER, font=f_xs)

                # Central Inverter + IDT Box
                draw.rectangle([bx + 15, 330, bx + 170, 425], fill=(26, 36, 58), outline=AMBER, width=2)
                draw.text((bx + 26, 344), f"INV-IDT B{i+1}", fill=AMBER, font=f_sm)
                draw.text((bx + 26, 368), "12x 3.125 MW", fill=LINE_MAIN, font=f_xs)
                draw.text((bx + 26, 390), "0.66 / 33 kV", fill=TEXT_MUTED, font=f_xs)

                # 33kV XLPE feeder down to 33kV Busbar
                draw.line([(cx, 425), (cx, 495)], fill=EMERALD, width=3)

            # 33kV Main Collector Busbar
            draw.line([(120, 495), (945, 495)], fill=EMERALD, width=6)
            draw.text((130, 470), "33kV COLLECTOR BUSBAR — 24.8 km 3C×300 sq.mm XLPE HT CABLE (165 m/MWp VERIFIED)", fill=EMERALD, font=f_sm)

            # Dual 220/33kV 80 MVA Power Transformers
            for idx, tx in enumerate([275, 635]):
                draw.line([(tx, 495), (tx, 540)], fill=EMERALD, width=3)
                draw.ellipse([tx - 24, 540, tx + 24, 588], outline=VIOLET, width=3)
                draw.ellipse([tx - 24, 576, tx + 24, 624], outline=DIM_COLOR, width=3)
                draw.text((tx + 34, 554), f"PTR-0{idx+1}", fill=LINE_MAIN, font=f_md)
                draw.text((tx + 34, 578), "80 MVA 33/220kV", fill=VIOLET, font=f_sm)
                draw.line([(tx, 624), (tx, 668)], fill=VIOLET, width=4)

            # 220kV Grid Evacuation Bus
            draw.line([(150, 668), (920, 668)], fill=VIOLET, width=6)
            draw.text((225, 678), "220kV SECI / PGCIL BIKANER POOLING SUBSTATION INTERCONNECT", fill=VIOLET, font=f_md)

            # Right Audit Box
            ax, ay = 1020, 165
            draw.rectangle([ax, ay, 1530, 725], fill=PANEL_BG, outline=AMBER, width=2)
            draw.text((ax + 20, ay + 18), "SUSTEN 150 MWp BOS & LCOE AUDIT", fill=AMBER, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 60, ["MMS ZBC", "28.5 MT/MWp", "PASS <=34"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 108, ["EPC BID", "32.8 MT/MWp", "+4.3 MT PAD"], f_sm, ACCENT_RED)
            rows = [
                ("Module Spec", "580 Wp TOPCon Bifacial", DIM_COLOR),
                ("Total MMS Steel", "4,275 MT (HDG 80μm)", LINE_MAIN),
                ("33kV XLPE Len", "24.8 km (165 m/MWp)", EMERALD),
                ("DC 6 sq.mm", "630 km (4,200 m/MWp)", LINE_MAIN),
                ("Thar Park CUF", "26.5% AC | 25-Yr Life", AMBER),
                ("LCOE Benchmark", "10.5% WACC Deterministic", EMERALD),
            ]
            for idx, (k, v, c) in enumerate(rows):
                ry = ay + 168 + idx * 62
                draw.rectangle([ax + 20, ry, 1510, ry + 52], fill=(13, 22, 39), outline=(36, 54, 84), width=1)
                draw.text((ax + 34, ry + 6), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry + 26), v, fill=c, font=f_sm)

        elif style == "solar_rocky_piling":
            draw.text((70, 102), "SOLAPUR 75 MWp HARD-ROCK GEOTECH PILING & 2P MMS TABLE ELEVATION", fill=AMBER, font=f_lg)

            # Side Elevation of 2P Fixed-Tilt Bifacial Table + Micropiles in Rock
            gx, gy, gw = 110, 435, 860
            # Ground surface
            draw.line([(gx, gy), (gx + gw, gy)], fill=EMERALD, width=3)
            draw.text((gx + 10, gy - 26), "NGL 0.00m (SOLAPUR DECCAN TERRAIN)", fill=EMERALD, font=f_sm)

            # Sub-surface soil & basalt rock strata
            draw.rectangle([gx, gy + 2, gx + gw, gy + 115], fill=(32, 42, 56))
            draw.text((gx + 20, gy + 45), "STRATA 1: BLACK COTTON / MURRUM SOIL (0.0m to -0.9m) — 55% PLANT AREA (DRIVEN PILE)", fill=TEXT_MUTED, font=f_sm)
            draw.rectangle([gx, gy + 115, gx + gw, gy + 260], fill=(54, 34, 38), outline=ACCENT_RED, width=2)
            draw.text((gx + 20, gy + 148), "STRATA 2: HARD DECCAN BASALT ROCK (-0.9m to -2.4m) — 45% AREA VERIFIED BY 36 BOREHOLES", fill=AMBER, font=f_sm)
            draw.text((gx + 20, gy + 185), "DTH PRE-DRILLED 200mm DIA M30 CONCRETE MICROPILES (REJECT 70% BLANKET ROCK BID!)", fill=ACCENT_RED, font=f_sm)

            # 2 Tilted MMS Tables above ground
            for tx in [210, 560]:
                # Front & rear columns extending into basalt rock
                draw.rectangle([tx + 55, 290, tx + 72, gy + 185], fill=(90, 115, 145), outline=LINE_MAIN, width=2)
                draw.rectangle([tx + 215, 235, tx + 232, gy + 185], fill=(90, 115, 145), outline=LINE_MAIN, width=2)
                # Concrete micropile collars
                draw.rectangle([tx + 46, gy + 2, tx + 81, gy + 195], outline=DIM_COLOR, width=2)
                draw.rectangle([tx + 206, gy + 2, tx + 241, gy + 195], outline=DIM_COLOR, width=2)
                # Diagonal bracing
                draw.line([(tx + 72, 345), (tx + 215, 255)], fill=LINE_HIDDEN, width=2)
                # Tilted PV Bifacial Modules (15 deg)
                draw.line([(tx, 315), (tx + 285, 210)], fill=DIM_COLOR, width=10)
                draw.line([(tx, 323), (tx + 285, 218)], fill=AMBER, width=3)
                draw.text((tx + 45, 195), "2P BIFACIAL 550 Wp (15° TILT)", fill=DIM_COLOR, font=f_sm)

            draw_dim_h(draw, 210, 560, 165, "TABLE PITCH: 8,600 mm", f_sm, 210)
            draw_dim_v(draw, gx + gw + 36, gy, gy + 195, "1,650 mm EMBED", f_sm, gx + gw, AMBER)

            # Right panel: Geotech & MMS Audit
            ax, ay = 1045, 165
            draw.rectangle([ax, ay, 1530, 715], fill=PANEL_BG, outline=ACCENT_RED, width=2)
            draw.text((ax + 20, ay + 18), "GEOTECH & MMS STEEL FORENSICS", fill=ACCENT_RED, font=f_md)
            cards = [
                ("Hard Rock %", "EPC Claim: 70% Blanket", "Boreholes: 45% Verified"),
                ("MMS Intensity", "EPC Bid: 36.5 MT/MWp", "ZBC Cap: 31.2 MT/MWp"),
                ("Rock Trench", "EPC Rate: Rs.940/m", "DNA Rate: Rs.669/m"),
                ("Module VE", "550 Wp Base -> 660 Wp", "Saves -3.9 MT/MWp Steel"),
            ]
            for idx, (lbl, bad, good) in enumerate(cards):
                ry = ay + 70 + idx * 112
                draw.rectangle([ax + 20, ry, 1510, ry + 94], fill=(13, 22, 39), outline=(42, 60, 92), width=1)
                draw.text((ax + 34, ry + 10), lbl, fill=AMBER, font=f_md)
                draw.text((ax + 34, ry + 40), bad, fill=ACCENT_RED, font=f_sm)
                draw.text((ax + 34, ry + 64), good, fill=EMERALD, font=f_sm)

        elif style == "solar_bess_hybrid":
            draw.text((70, 102), "KHAVDA 100 MWp SOLAR + 40 MWh LFP BESS HYBRID ARCHITECTURE (50 m/s WIND)", fill=AMBER, font=f_lg)

            # Top Row: Solar Array Block
            draw.rectangle([95, 168, 955, 315], fill=(17, 34, 60), outline=DIM_COLOR, width=2)
            draw.text((115, 182), "100 MWp SOLAR PV FIELD — 610 Wp BIFACIAL | POSMAC HDG 30.5 MT/MWp | 50 m/s CYCLONIC WIND", fill=DIM_COLOR, font=f_md)
            for i in range(4):
                sx = 120 + i * 205
                draw.rectangle([sx, 222, sx + 185, 295], fill=(22, 48, 82), outline=AMBER, width=2)
                draw.text((sx + 16, 236), f"PV ZONE {i+1}: 25 MWp", fill=LINE_MAIN, font=f_sm)
                draw.text((sx + 16, 262), "IP66 Coastal Inv", fill=TEXT_MUTED, font=f_xs)

            # Middle Row: 40 MWh Containerized LFP BESS Yard (8x 5 MWh)
            draw.rectangle([95, 355, 955, 535], fill=(24, 24, 54), outline=VIOLET, width=3)
            draw.text((115, 370), "40 MWh LIQUID-COOLED LFP BESS YARD (8x 5 MWh CONTAINERS | UL 9540A | 2-HR PEAK DISPATCH)", fill=VIOLET, font=f_md)
            for r in range(2):
                for c in range(4):
                    bx = 120 + c * 155
                    by = 408 + r * 58
                    draw.rectangle([bx, by, bx + 138, by + 46], fill=(34, 30, 74), outline=EMERALD, width=2)
                    draw.text((bx + 12, by + 13), f"LFP-0{r*4+c+1} (5MWh)", fill=LINE_MAIN, font=f_xs)
            # PCS + EMS Block inside BESS yard
            draw.rectangle([755, 408, 935, 512], fill=(22, 42, 66), outline=AMBER, width=2)
            draw.text((772, 424), "20 MW BI-DIR", fill=AMBER, font=f_sm)
            draw.text((772, 448), "PCS + EMS", fill=LINE_MAIN, font=f_md)
            draw.text((772, 476), "AGC Telemetry", fill=EMERALD, font=f_xs)

            # Bottom Row: 33kV XLPE Ring + 220kV GIS Pooling Substation
            draw.line([(525, 315), (525, 355)], fill=EMERALD, width=4)
            draw.line([(525, 535), (525, 585)], fill=EMERALD, width=4)
            draw.rectangle([95, 585, 955, 705], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((118, 604), "33kV DUAL-CIRCUIT XLPE RING (19.5 km)  --->  220/33kV KHAVDA GIS POOLING SUBSTATION", fill=EMERALD, font=f_md)
            draw.text((118, 642), "FDRE PEAK DISPATCH: 27.0% COMPOSITE CUF | REJECT +28% XLPE PAD & Rs.14.2k/kWh BESS MARKUP", fill=AMBER, font=f_sm)

            # Right Audit Panel
            ax, ay = 1015, 168
            draw.rectangle([ax, ay, 1530, 705], fill=PANEL_BG, outline=VIOLET, width=2)
            draw.text((ax + 20, ay + 18), "KHAVDA HYBRID ZBC & BESS AUDIT", fill=VIOLET, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 62, ["LFP ZBC", "Rs.12,400/kWh", "40 MWh"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 112, ["EPC BID", "Rs.14,200/kWh", "+Rs.7.2 Cr PAD"], f_sm, ACCENT_RED)
            rows = [
                ("Solar Cap", "100 MWp (610 Wp TOPCon)"),
                ("BESS Storage", "40 MWh LFP (6,000 Cyc)"),
                ("Wind Rating", "50 m/s Coastal PosMAC"),
                ("XLPE 33kV", "195 m/MWp (SLD Verified)"),
                ("Target LCOE", "FDRE Dispatch @ 10.5% WACC"),
            ]
            for idx, (k, v) in enumerate(rows):
                ry = ay + 172 + idx * 66
                draw.rectangle([ax + 20, ry, 1510, ry + 54], fill=(13, 22, 39), outline=(42, 60, 92), width=1)
                draw.text((ax + 34, ry + 7), k, fill=TEXT_MUTED, font=f_xs)
                draw.text((ax + 34, ry + 26), v, fill=LINE_MAIN, font=f_sm)

        else:
            # 30 MWp Pavagada Single-Axis Tracker Open-Access Plant
            draw.text((70, 102), "PAVAGADA 30 MWp 1P SINGLE-AXIS TRACKER (+/-55° E-W) & ROW PITCH GEOMETRY", fill=AMBER, font=f_lg)

            # Ground line
            gy = 535
            draw.line([(100, gy), (960, gy)], fill=EMERALD, width=3)
            draw.text((110, gy + 12), "GROUND LEVEL — ALBEDO-GRADED PAVAGADA OPEN-ACCESS SITE (20% ROCK PIERS)", fill=EMERALD, font=f_sm)

            # 3 Tracker Rows showing Morning (+55°), Noon (0°), Evening (-55°)
            configs = [
                (235, 38, "AM +55° EAST", DIM_COLOR),
                (525, 0, "NOON 0° / STOW", EMERALD),
                (815, -38, "PM -55° WEST", AMBER),
            ]
            for cx, angle_deg, lbl, col in configs:
                # Driven I-beam pier
                draw.rectangle([cx - 8, 345, cx + 8, gy + 75], fill=(85, 110, 140), outline=LINE_MAIN, width=2)
                # Slew drive actuator box
                draw.rectangle([cx - 22, 325, cx + 22, 355], fill=(34, 46, 72), outline=AMBER, width=2)
                # Tilted 660 Wp module wing
                rad = math.radians(angle_deg)
                half_len = 110
                dx = int(half_len * math.cos(rad))
                dy = int(half_len * math.sin(rad))
                draw.line([(cx - dx, 325 - dy), (cx + dx, 325 + dy)], fill=col, width=10)
                draw.line([(cx - dx, 333 - dy), (cx + dx, 333 + dy)], fill=LINE_MAIN, width=2)
                # Sweep arc dashed guide
                draw_dashed_line(draw, (cx - 105, 325), (cx + 105, 325), LINE_HIDDEN, 1, 8, 6)
                draw.text((cx - 62, 185), lbl, fill=col, font=f_md)
                draw.text((cx - 55, 212), "660 Wp Bifacial", fill=TEXT_MUTED, font=f_xs)

            draw_dim_h(draw, 235, 525, 650, "ROW PITCH = 5,800 mm (GCR = 0.38 | BACKTRACKING)", f_md, gy + 75)
            draw_dim_v(draw, 115, 325, gy, "2,100 mm", f_sm, 235, AMBER)

            # Right Panel: Tracker Yield vs Fixed-Tilt Audit
            ax, ay = 1020, 168
            draw.rectangle([ax, ay, 1530, 705], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((ax + 20, ay + 18), "1P TRACKER VALUE & BOS FORENSICS", fill=EMERALD, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 62, ["CUF GAIN", "+2.8% AC", "26.9% CUF"], f_sm, EMERALD)
            draw_callout_box(draw, ax + 20, ay + 112, ["660 Wp VE", "29.1 MT/MW", "-11% PIERS"], f_sm, DIM_COLOR)
            bullets = [
                ("Torque Tube", "Octagonal HDG (Reject 35.4 MT/MW)"),
                ("Slew Drives", "Self-Powered DC + Wind Stow 18 m/s"),
                ("Inverters", "350 kW String (Row-Level MPPT)"),
                ("Evacuation", "66/33kV KPTCL Captive Open-Access"),
                ("EPC Audit", "Strip Rs.4.2L/MW Drive & OH&P Pad"),
            ]
            for idx, (k, v) in enumerate(bullets):
                ry = ay + 172 + idx * 66
                draw.rectangle([ax + 20, ry, 1510, ry + 54], fill=(13, 22, 39), outline=(42, 60, 92), width=1)
                draw.text((ax + 34, ry + 7), k, fill=AMBER, font=f_xs)
                draw.text((ax + 34, ry + 26), v, fill=LINE_MAIN, font=f_sm)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
