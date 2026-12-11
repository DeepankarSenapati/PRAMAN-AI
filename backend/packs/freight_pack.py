"""
PRAMAN-FREIGHT Vertical Pack — Mahindra Logistics (MLL) & External 3PLs / Shippers.

Zero-Based Costing for 32ft MXL Linehaul Corridors, Multi-State Express Freight RFPs,
Grade-A Auto Warehousing & Racking OpEx, and 16T EV Mid-Mile Shuttle Fleet Conversions.
100% deterministic Indian logistics math: zero LLM arithmetic.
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

SKY_ACCENT = (56, 189, 248)  # #38BDF8


class FreightPack(VerticalPack):
    pack_id = "freight"
    pack_code = "PRAMAN-FREIGHT"
    name = "3PL Linehaul Freight & Grade-A Warehousing"
    short_name = "FREIGHT"
    mahindra_entity = "Mahindra Logistics (MLL)"
    external_b2b_market = "3PLs, Auto OEMs & FMCG Shippers (TCI, Delhivery, VRL, Blue Dart, DHL)"
    tagline = "Zero-Based ₹/km Corridor Costing, Empty Backhaul Forensics, EV Fleet TCO & Warehouse OpEx"
    badge = "3PL & WAREHOUSING"
    accent_color = "#38BDF8"
    icon = "Truck"
    display_order = 4

    primary_unit_label = "₹/km"
    scale_unit_label = "trips/yr"
    cluster_label = "Logistics Corridor"
    default_cluster_id = "bhiwandi_chakan"

    bucket_labels = {
        "b1": "Fuel / EV Energy & Tolls",
        "b2": "Fleet EMI, Tyres & Maint",
        "b3": "Driver Wages & Warehouse Ops",
        "b4": "3PL Margin & Overhead",
    }

    entity_labels = {
        "item_singular": "Freight / WH RFP",
        "item_plural": "MLL Freight & Warehouse RFPs",
        "vendor_singular": "Transporter / 3PL",
        "vendor_plural": "Transporters & 3PLs",
        "line_items_title": "Inspectable Corridor / Warehouse Cost Build-Up",
        "dna_rates_title": "Corridor Fleet EMI, FASTag Toll & Warehouse Rate Cards",
        "dna_indices_title": "India Fuel, EV Charging, Tyre & Grade-A Warehouse Indices",
        "ve_title": "Logistics Optimization (Backhaul Matching, EV TCO, Relay Hubs)",
        "doc_viewer_title": "Route Corridor / Warehouse CAD / EV Depot Schematic",
        "extraction_title": "Gemini 4 Hydrogen Lane, Rate-Card & Warehouse Extraction",
        "email_title": "MLL Sourcing — Transporter / 3PL Counter-Offer Notice",
        "upload_hint": "Drop any transporter rate card, lane RFP sheet, warehouse CAD layout, or freight invoice PDF/image.",
        "quote_input_label": "Transporter Bid (₹/km or ₹/sq.ft/mo)",
        "scale_input_label": "Annual Trips / Warehouse Area",
    }

    sliders_config = [
        {
            "key": "diesel_rate_override",
            "label": "Diesel Pump Index",
            "unit": "₹/L",
            "min": 75.0,
            "max": 115.0,
            "step": 0.5,
            "color": "sky",
            "assumption_key": "diesel_rate_inr_l",
        },
        {
            "key": "corridor_distance_km",
            "label": "Corridor Distance",
            "unit": "km",
            "min": 80,
            "max": 1600,
            "step": 10,
            "color": "cyan",
            "assumption_key": "corridor_distance_km",
        },
        {
            "key": "empty_backhaul_pct",
            "label": "Empty Backhaul Penalty",
            "unit": "%",
            "min": 0.0,
            "max": 45.0,
            "step": 1.0,
            "color": "amber",
            "assumption_key": "empty_backhaul_pct",
        },
        {
            "key": "ev_conversion_pct",
            "label": "EV Fleet Mix",
            "unit": "%",
            "min": 0.0,
            "max": 100.0,
            "step": 5.0,
            "color": "emerald",
            "assumption_key": "ev_conversion_pct",
        },
        {
            "key": "transporter_margin_pct",
            "label": "Transporter / 3PL Margin",
            "unit": "%",
            "min": 4.0,
            "max": 16.0,
            "step": 0.5,
            "color": "rose",
            "assumption_key": "transporter_margin_pct",
        },
    ]

    copilot_quick_prompts = [
        "Audit the L1 transporter's 35% empty backhaul surcharge on Bhiwandi ↔ Chakan and compute exact ₹/km & ₹ Cr savings.",
        "Compare 100% 16T EV mid-mile fleet conversion vs. BS-VI diesel on Bengaluru–Hosur — show ₹/km TCO delta and payback.",
        "Challenge the Sriperumbudur warehouse 3PL's racking amortization and reach-truck lease markup per sq.ft/mo.",
        "If diesel rises by ₹6/L next quarter, what is the exact ₹/km and ₹/trip escalation under MLL's fuel-index clause?",
    ]

    strategic_advantages = [
        {
            "issue": "1. Hidden Empty-Backhaul Padding in Transporter RFPs",
            "solution": "Exposes phantom 30–40% deadhead surcharges on dense auto corridors using deterministic round-trip matching benchmarks.",
        },
        {
            "issue": "2. Diesel Escalation & NHAI FASTag Toll Leakage",
            "solution": "Separates exact kmpl diesel burn, verified NHAI plaza tolls, and tyre wear per km with zero black-box lumpsums.",
        },
        {
            "issue": "3. Live Diesel-to-EV Fleet TCO Switching Simulator",
            "solution": "Toggles EV Fleet Mix (0–100%) inline to balance higher EV EMI against 55% lower ₹/km energy & maintenance costs.",
        },
        {
            "issue": "4. Dual-Mode Linehaul (₹/km) & Warehouse (₹/sq.ft/mo) Engine",
            "solution": "Audits both trucking lanes and Grade-A BTS warehouse lease, selective racking, and MHE fleet OpEx in one pack.",
        },
        {
            "issue": "5. Multi-Tenant 3PL & Shipper B2B API Ready",
            "solution": "Plugs into SAP TM, Oracle OTM, and FarEye via POST /api/v1/audit for automated RFP bid normalization.",
        },
    ]

    def get_default_dna(self) -> Dict[str, Any]:
        return {
            "organization": "Mahindra Logistics Ltd. (MLL) — Sovereign Freight & Warehousing Cost DNA",
            "pack_id": "freight",
            "currency": "INR",
            "version": "2026.12-MLL-Q4",
            "clusters": {
                "bhiwandi_chakan": {
                    "id": "bhiwandi_chakan",
                    "name": "Mumbai Bhiwandi ↔ Chakan/Pune Auto Corridor",
                    "division": "MLL West — Auto Inbound & Express",
                    "diesel_rate_inr_l": 90.5,
                    "ev_charging_inr_kwh": 8.4,
                    "power_tariff_inr_kwh": 8.4,
                    "wh_rent_inr_sqft_mo": 28.5,
                    "default_empty_backhaul_pct": 16.0,
                    "overhead_pct": 4.5,
                    "transporter_margin_pct": 8.5,
                    "rates": {
                        "TRUCK_32FT_MXL_EMI": {"name": "32ft MXL Closed-Container Fleet EMI & Permits", "rate_inr": 12.40, "unit": "km", "category": "Fleet Capex"},
                        "TRUCK_16T_EV_EMI": {"name": "16T Electric Heavy Truck EMI & Battery Lease", "rate_inr": 16.20, "unit": "km", "category": "EV Fleet Capex"},
                        "DRIVER_CLEANER_KM": {"name": "Driver + Cleaner Wages, Batta & Welfare", "rate_inr": 8.20, "unit": "km", "category": "Crew & Ops"},
                        "FASTAG_TOLL_KM": {"name": "NHAI FASTag Expressway & State Tolls", "rate_inr": 5.40, "unit": "km", "category": "Fuel & Tolls"},
                        "MAINT_INS_KM": {"name": "Tyres, Preventive AMC & Comprehensive Insurance", "rate_inr": 6.40, "unit": "km", "category": "Fleet Maint"},
                        "WH_RENT_SQFT": {"name": "Grade-A BTS Warehouse Base Lease Rent", "rate_inr": 28.50, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_RACKING_AMORT": {"name": "Selective Heavy-Duty Racking & Dock Leveler Amort", "rate_inr": 7.10, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_MHE_LABOR": {"name": "Warehouse Picking, Putaway Labor & Shift Ops", "rate_inr": 15.80, "unit": "sq.ft/mo", "category": "Warehouse Ops"},
                    },
                },
                "ncr_tauru_west": {
                    "id": "ncr_tauru_west",
                    "name": "Delhi NCR / Tauru ↔ Western Linehaul",
                    "division": "MLL North-West — Express Trunk Linehaul",
                    "diesel_rate_inr_l": 87.8,
                    "ev_charging_inr_kwh": 7.9,
                    "power_tariff_inr_kwh": 7.9,
                    "wh_rent_inr_sqft_mo": 24.0,
                    "default_empty_backhaul_pct": 12.0,
                    "overhead_pct": 4.0,
                    "transporter_margin_pct": 8.0,
                    "rates": {
                        "TRUCK_32FT_MXL_EMI": {"name": "32ft MXL Closed-Container Fleet EMI & Permits", "rate_inr": 11.60, "unit": "km", "category": "Fleet Capex"},
                        "TRUCK_16T_EV_EMI": {"name": "16T Electric Heavy Truck EMI & Battery Lease", "rate_inr": 15.40, "unit": "km", "category": "EV Fleet Capex"},
                        "DRIVER_CLEANER_KM": {"name": "Relay Driver Pair Wages & Highway Batta", "rate_inr": 7.40, "unit": "km", "category": "Crew & Ops"},
                        "FASTAG_TOLL_KM": {"name": "NHAI FASTag Multi-State Corridor Tolls", "rate_inr": 4.80, "unit": "km", "category": "Fuel & Tolls"},
                        "MAINT_INS_KM": {"name": "Tyres, Preventive AMC & Comprehensive Insurance", "rate_inr": 5.90, "unit": "km", "category": "Fleet Maint"},
                        "WH_RENT_SQFT": {"name": "Grade-A BTS Warehouse Base Lease Rent", "rate_inr": 24.00, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_RACKING_AMORT": {"name": "Selective Heavy-Duty Racking & Dock Leveler Amort", "rate_inr": 6.40, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_MHE_LABOR": {"name": "Warehouse Picking, Putaway Labor & Shift Ops", "rate_inr": 13.90, "unit": "sq.ft/mo", "category": "Warehouse Ops"},
                    },
                },
                "chennai_sriperumbudur": {
                    "id": "chennai_sriperumbudur",
                    "name": "Chennai / Sriperumbudur Auto & EV Park",
                    "division": "MLL South — Auto Warehousing & JIT",
                    "diesel_rate_inr_l": 92.4,
                    "ev_charging_inr_kwh": 8.1,
                    "power_tariff_inr_kwh": 8.1,
                    "wh_rent_inr_sqft_mo": 26.0,
                    "default_empty_backhaul_pct": 15.0,
                    "overhead_pct": 4.2,
                    "transporter_margin_pct": 8.5,
                    "rates": {
                        "TRUCK_32FT_MXL_EMI": {"name": "32ft MXL Closed-Container Fleet EMI & Permits", "rate_inr": 12.10, "unit": "km", "category": "Fleet Capex"},
                        "TRUCK_16T_EV_EMI": {"name": "16T Electric Heavy Truck EMI & Battery Lease", "rate_inr": 15.80, "unit": "km", "category": "EV Fleet Capex"},
                        "DRIVER_CLEANER_KM": {"name": "Driver + Cleaner Wages, Batta & Welfare", "rate_inr": 7.80, "unit": "km", "category": "Crew & Ops"},
                        "FASTAG_TOLL_KM": {"name": "NHAI FASTag Corridor & ORR Tolls", "rate_inr": 4.60, "unit": "km", "category": "Fuel & Tolls"},
                        "MAINT_INS_KM": {"name": "Tyres, Preventive AMC & Comprehensive Insurance", "rate_inr": 6.10, "unit": "km", "category": "Fleet Maint"},
                        "WH_RENT_SQFT": {"name": "Grade-A BTS Warehouse Base Lease Rent", "rate_inr": 26.00, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_RACKING_AMORT": {"name": "Selective Heavy-Duty Racking & Dock Leveler Amort", "rate_inr": 6.60, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_MHE_LABOR": {"name": "Warehouse Picking, Putaway Labor & Shift Ops", "rate_inr": 14.40, "unit": "sq.ft/mo", "category": "Warehouse Ops"},
                    },
                },
                "bengaluru_hosur": {
                    "id": "bengaluru_hosur",
                    "name": "Bengaluru / Hosur EV Shuttle & Tech Hub",
                    "division": "MLL South — EDeL EV Mid-Mile & Hub",
                    "diesel_rate_inr_l": 89.2,
                    "ev_charging_inr_kwh": 7.6,
                    "power_tariff_inr_kwh": 7.6,
                    "wh_rent_inr_sqft_mo": 29.5,
                    "default_empty_backhaul_pct": 10.0,
                    "overhead_pct": 4.5,
                    "transporter_margin_pct": 8.2,
                    "rates": {
                        "TRUCK_32FT_MXL_EMI": {"name": "32ft MXL Closed-Container Fleet EMI & Permits", "rate_inr": 12.20, "unit": "km", "category": "Fleet Capex"},
                        "TRUCK_16T_EV_EMI": {"name": "16T Electric Heavy Truck EMI & Battery Lease", "rate_inr": 15.60, "unit": "km", "category": "EV Fleet Capex"},
                        "DRIVER_CLEANER_KM": {"name": "EV-Certified Driver & Shuttle Crew Wages", "rate_inr": 8.40, "unit": "km", "category": "Crew & Ops"},
                        "FASTAG_TOLL_KM": {"name": "NHAI FASTag Electronic City / Attibele Tolls", "rate_inr": 3.90, "unit": "km", "category": "Fuel & Tolls"},
                        "MAINT_INS_KM": {"name": "Tyres, Preventive AMC & Comprehensive Insurance", "rate_inr": 5.60, "unit": "km", "category": "Fleet Maint"},
                        "WH_RENT_SQFT": {"name": "Grade-A BTS Warehouse Base Lease Rent", "rate_inr": 29.50, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_RACKING_AMORT": {"name": "Selective Heavy-Duty Racking & Dock Leveler Amort", "rate_inr": 7.20, "unit": "sq.ft/mo", "category": "Warehousing"},
                        "WH_MHE_LABOR": {"name": "Warehouse Picking, Putaway Labor & Shift Ops", "rate_inr": 16.20, "unit": "sq.ft/mo", "category": "Warehouse Ops"},
                    },
                },
            },
            "indices": {
                "DIESEL_INR_L": {
                    "code": "DIESEL_INR_L",
                    "name": "BS-VI High-Speed Diesel (National Bulk Weighted)",
                    "rate_inr": 90.5,
                    "unit": "L",
                    "sop_wastage_cap_pct": 2.0,
                    "index_source": "IOCL / BPCL Fleet Card Dec 2026 Average",
                },
                "EV_CHARGING_KWH": {
                    "code": "EV_CHARGING_KWH",
                    "name": "Commercial Depot DC Fast Charging Tariff",
                    "rate_inr": 8.1,
                    "unit": "kWh",
                    "sop_wastage_cap_pct": 5.0,
                    "index_source": "DISCOM HT-EV + Captive Solar PPA Blend",
                },
                "TYRE_COST_KM": {
                    "code": "TYRE_COST_KM",
                    "name": "295/80R22.5 Radial Truck Tyre Lifecycle Index",
                    "rate_inr": 3.45,
                    "unit": "km",
                    "sop_wastage_cap_pct": 0.0,
                    "index_source": "MRF / Apollo / Michelin Fleet Retread Contract",
                },
                "WH_GRADE_A_RENT": {
                    "code": "WH_GRADE_A_RENT",
                    "name": "Grade-A BTS Industrial Warehouse Rent (12m Clear)",
                    "rate_inr": 27.5,
                    "unit": "sq.ft/mo",
                    "sop_wastage_cap_pct": 0.0,
                    "index_source": "JLL / CBRE India Industrial & Logistics Q4 2026",
                },
                "REACH_TRUCK_MHE": {
                    "code": "REACH_TRUCK_MHE",
                    "name": "2T Electric Reach Truck (10.5m Lift) Wet Lease",
                    "rate_inr": 68000.0,
                    "unit": "mo",
                    "sop_wastage_cap_pct": 0.0,
                    "index_source": "Godrej / Jungheinrich / Toyota MHE India Rate",
                },
            },
            "commercial_guardrails": {
                "max_acceptable_variance_pct": 5.0,
                "max_empty_backhaul_sop_pct": 18.0,
                "min_fleet_utilization_km_mo": 8500,
                "transporter_margin_cap_pct": 9.5,
            },
        }

    def get_samples(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": "freight-mll-bhiwandi-chakan-32ft",
                "doc_code": "MLL-WEST-BCK-32MXL-R02",
                "title": "32ft MXL Closed-Container Auto Parts Corridor: Bhiwandi ↔ Chakan",
                "program": "Mahindra Auto Chakan Plant JIT Inbound Milk-Run (4,200 trips/yr)",
                "division": "Mahindra Logistics (MLL) — West Auto Inbound",
                "category": "32ft MXL Dedicated Linehaul Corridor",
                "cluster_id": "bhiwandi_chakan",
                "primary_index_code": "DIESEL_INR_L",
                "scale_value": 4200,
                "scale_label": "4,200 trips/yr (165 km)",
                "rfq_id": "RFP-MLL-2026-W108",
                "revision": "CORRIDOR RFP REV 02 (NH-48)",
                "blueprint_style": "corridor_bhiwandi_chakan",
                "summary": (
                    "Dedicated 32ft MXL closed-container auto component shuttle between Bhiwandi consolidation hub and "
                    "Chakan/Pune assembly plants (165 km one-way via Mumbai–Pune Expressway NH-48, 4,200 trips/yr, 15 MT payload). "
                    "Transporters claim 32–38% empty backhaul despite high return load density from Pune auto ancillaries."
                ),
                "baseline_params": {
                    "mode": "corridor",
                    "cluster_id": "bhiwandi_chakan",
                    "corridor_distance_km": 165,
                    "base_distance_km": 165,
                    "annual_trips": 4200,
                    "diesel_kmpl": 4.2,
                    "ev_kwh_per_km": 1.25,
                    "ev_conversion_pct": 0.0,
                    "empty_backhaul_pct": 16.0,
                    "primary_fleet_code": "TRUCK_32FT_MXL_EMI",
                    "line_items": [
                        {"code": "FRT-01", "name": "32ft MXL Closed-Container Fleet EMI, Road Tax & Permit", "rate_code": "TRUCK_32FT_MXL_EMI", "qty": 165, "unit": "km", "factor": 1.0, "rationale": "9,200 km/mo dedicated utilization on 32ft MXL (₹42L BS-VI vehicle over 60 months)."},
                        {"code": "FRT-02", "name": "NHAI FASTag Mumbai–Pune Expressway & Talegaon Tolls", "rate_code": "FASTAG_TOLL_KM", "qty": 165, "unit": "km", "factor": 1.0, "rationale": "Verified NHAI multi-axle FASTag receipts (Khalapur + Talegaon plazas = ₹891/trip)."},
                        {"code": "FRT-03", "name": "Radial Tyres, Preventive Maintenance & Fleet Insurance", "rate_code": "MAINT_INS_KM", "qty": 165, "unit": "km", "factor": 1.0, "rationale": "Includes ₹3.45/km radial tyre lifecycle + OEM AMC + comprehensive transit cover."},
                        {"code": "FRT-04", "name": "Driver + Helper Monthly Wages, Trip Batta & PF/ESIC", "rate_code": "DRIVER_CLEANER_KM", "qty": 165, "unit": "km", "factor": 1.0, "rationale": "2-person crew running 24 round-trips/month on fixed JIT shift roster."},
                    ],
                    "sub_items": [
                        {"name": "Dock Loading / Unloading Detention & Security Seal", "qty": 1, "unit": "trip", "unit_cost_inr": 550.0, "kind": "ops"},
                        {"name": "GPS Telematics, E-Way Bill Compliance & Control Tower", "qty": 1, "unit": "trip", "unit_cost_inr": 220.0, "kind": "ops"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "TRP-01",
                        "vendor_name": "TCI Freight — Auto Express Division",
                        "location": "Bhiwandi / Pune",
                        "lead_time_label": "6 Hrs Transit",
                        "quoted_unit_value": 78.40,
                        "b1": 34.10,
                        "b2": 20.60,
                        "b3": 13.90,
                        "b4": 9.80,
                        "vendor_notes": "Closest L1 bid; assumes 26% empty return backhaul and 3.8 kmpl diesel mileage on Ghat section.",
                    },
                    {
                        "vendor_id": "TRP-02",
                        "vendor_name": "VRL Logistics Dedicated Fleet",
                        "location": "Navi Mumbai / Chakan",
                        "lead_time_label": "7 Hrs Transit",
                        "quoted_unit_value": 83.20,
                        "b1": 36.40,
                        "b2": 21.80,
                        "b3": 14.40,
                        "b4": 10.60,
                        "vendor_notes": "Adds 34% deadhead backhaul surcharge and ₹1,450/trip flat detention buffer.",
                    },
                    {
                        "vendor_id": "TRP-03",
                        "vendor_name": "Allcargo Gati Contract Logistics",
                        "location": "Mumbai MMR",
                        "lead_time_label": "6.5 Hrs Transit",
                        "quoted_unit_value": 87.90,
                        "b1": 38.20,
                        "b2": 22.90,
                        "b3": 15.10,
                        "b4": 11.70,
                        "vendor_notes": "Bundles 14.5% 3PL margin + unverified toll/ghat surcharge above NHAI FASTag receipts.",
                    },
                ],
            },
            {
                "id": "freight-mll-ncr-mumbai-linehaul",
                "doc_code": "MLL-NORTH-DELBOM-LH-R01",
                "title": "Delhi NCR Tauru → Mumbai Express Linehaul 1,420 km Corridor RFP",
                "program": "MLL National Trunk Linehaul — Western Dedicated Auto/E-Com Corridor (1,100 trips/yr)",
                "division": "Mahindra Logistics (MLL) — Express Linehaul",
                "category": "Multi-State Express Trunk Linehaul",
                "cluster_id": "ncr_tauru_west",
                "primary_index_code": "DIESEL_INR_L",
                "scale_value": 1100,
                "scale_label": "1,100 trips/yr (1,420 km)",
                "rfq_id": "RFP-MLL-2026-N214",
                "revision": "TRUNK RFP REV 01 (NH-48 / NE-4)",
                "blueprint_style": "linehaul_ncr_mumbai",
                "summary": (
                    "Long-haul 1,420 km express trunk linehaul from Delhi NCR (Tauru Hub) via Jaipur, Vadodara & Surat to "
                    "Mumbai Bhiwandi (1,100 trips/yr, 32ft MXL relay driver operation, 38-hour SLA). Audits multi-state NHAI FASTag "
                    "tolls (18 plazas), highway diesel efficiency (4.6 kmpl), and inflated border/relay surcharges."
                ),
                "baseline_params": {
                    "mode": "corridor",
                    "cluster_id": "ncr_tauru_west",
                    "corridor_distance_km": 1420,
                    "base_distance_km": 1420,
                    "annual_trips": 1100,
                    "diesel_kmpl": 4.6,
                    "ev_kwh_per_km": 1.25,
                    "ev_conversion_pct": 0.0,
                    "empty_backhaul_pct": 12.0,
                    "primary_fleet_code": "TRUCK_32FT_MXL_EMI",
                    "line_items": [
                        {"code": "LH-01", "name": "32ft MXL Express Relay Fleet EMI (11,500 km/mo)", "rate_code": "TRUCK_32FT_MXL_EMI", "qty": 1420, "unit": "km", "factor": 1.0, "rationale": "High highway utilization via 2-driver relay cuts fixed EMI/km by 6.5%."},
                        {"code": "LH-02", "name": "18-Plaza Multi-State NHAI FASTag Highway Tolls", "rate_code": "FASTAG_TOLL_KM", "qty": 1420, "unit": "km", "factor": 1.0, "rationale": "Actual NH-48 / NE-4 FASTag logs across HR, RJ, GJ, MH = ₹6,816/trip."},
                        {"code": "LH-03", "name": "Highway Radial Tyres, Fleet AMC & Cargo Cover", "rate_code": "MAINT_INS_KM", "qty": 1420, "unit": "km", "factor": 1.0, "rationale": "Expressway cruise lowers brake/clutch wear; radial tyre lifecycle 1.4L km."},
                        {"code": "LH-04", "name": "Relay Driver Pair Wages, Highway Allowance & Pit-Stops", "rate_code": "DRIVER_CLEANER_KM", "qty": 1420, "unit": "km", "factor": 1.0, "rationale": "Relay swap at Jaipur & Vadodara achieves 38-hr express SLA."},
                    ],
                    "sub_items": [
                        {"name": "Multi-State Border Green Tax, Weighbridge & E-Lock", "qty": 1, "unit": "trip", "unit_cost_inr": 1850.0, "kind": "ops"},
                        {"name": "Relay Pit-Stop Hub Handling & Telemetry Audit", "qty": 1, "unit": "trip", "unit_cost_inr": 950.0, "kind": "ops"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "LH-01",
                        "vendor_name": "Delhivery Freight Services (Full-Truckload)",
                        "location": "Gurugram / Tauru",
                        "lead_time_label": "38 Hrs SLA",
                        "quoted_unit_value": 65.40,
                        "b1": 28.90,
                        "b2": 18.90,
                        "b3": 9.80,
                        "b4": 7.80,
                        "vendor_notes": "L1 competitive relay bid; quotes 20% empty repositioning penalty and ₹7,950/trip toll allowance.",
                    },
                    {
                        "vendor_id": "LH-02",
                        "vendor_name": "Rivigo / Mahindra Relay Express Partner",
                        "location": "Delhi NCR / West",
                        "lead_time_label": "36 Hrs SLA",
                        "quoted_unit_value": 69.80,
                        "b1": 30.80,
                        "b2": 20.10,
                        "b3": 10.40,
                        "b4": 8.50,
                        "vendor_notes": "Assumes 4.1 kmpl conservative diesel burn and 11.5% linehaul commercial margin.",
                    },
                    {
                        "vendor_id": "LH-03",
                        "vendor_name": "Blue Dart Surface Linehaul",
                        "location": "NCR / Mumbai",
                        "lead_time_label": "36 Hrs SLA",
                        "quoted_unit_value": 74.10,
                        "b1": 32.40,
                        "b2": 21.30,
                        "b3": 11.10,
                        "b4": 9.30,
                        "vendor_notes": "Premium brand surcharge (+13.5% margin) plus ₹5,200/trip state-border contingency.",
                    },
                ],
            },
            {
                "id": "freight-mll-chennai-wh-racking",
                "doc_code": "MLL-SOUTH-SRI-WH180-R03",
                "title": "Sriperumbudur 1,80,000 sq.ft Grade-A Auto Warehouse Racking & OpEx",
                "program": "Mahindra MRV & South Auto Spares Fulfilment Center (1.80L sq.ft BTS)",
                "division": "Mahindra Logistics (MLL) — Contract Warehousing",
                "category": "Grade-A BTS Warehouse & Racking OpEx",
                "cluster_id": "chennai_sriperumbudur",
                "primary_index_code": "WH_GRADE_A_RENT",
                "scale_value": 180000,
                "scale_label": "1,80,000 sq.ft (₹/sq.ft/mo)",
                "rfq_id": "RFP-MLL-2026-WH309",
                "revision": "WAREHOUSE CAD REV 03 (FM2 FLOOR)",
                "blueprint_style": "warehouse_cad_racking",
                "summary": (
                    "1,80,000 sq.ft Grade-A Build-to-Suit (BTS) automotive fulfillment center at Sriperumbudur, Chennai "
                    "(12m clear height, FM2 super-flat flooring, 24 hydraulic dock levelers, 16,200 pallet positions across "
                    "6-level selective racking, 14x 2T Electric Reach Trucks). Evaluates all-in monthly ₹/sq.ft/mo OpEx & lease."
                ),
                "baseline_params": {
                    "mode": "warehouse",
                    "cluster_id": "chennai_sriperumbudur",
                    "warehouse_area_sqft": 180000,
                    "corridor_distance_km": 180,
                    "annual_trips": 12,
                    "ev_conversion_pct": 80.0,
                    "empty_backhaul_pct": 12.0,
                    "wh_kwh_per_sqft_mo": 0.28,
                    "wh_dg_diesel_l_mo": 1800.0,
                    "line_items": [
                        {"code": "WH-01", "name": "Grade-A BTS Warehouse Base Lease (12m Clear, FM2 Floor)", "rate_code": "WH_RENT_SQFT", "qty": 180000, "unit": "sq.ft/mo", "factor": 1.0, "rationale": "Sriperumbudur industrial park benchmark ₹26.0/sq.ft/mo incl. CAM."},
                        {"code": "WH-02", "name": "6-Level Heavy-Duty Selective Racking & 24 Dock Levelers Amort", "rate_code": "WH_RACKING_AMORT", "qty": 180000, "unit": "sq.ft/mo", "factor": 1.0, "rationale": "16,200 pallet positions (₹7.8 Cr capex amortized over 84-month contract)."},
                        {"code": "WH-03", "name": "3-Shift Picking, Putaway, Kitting & Inventory Control Crew", "rate_code": "WH_MHE_LABOR", "qty": 180000, "unit": "sq.ft/mo", "factor": 1.0, "rationale": "148 manpower headcount (associates, reach-truck operators, shift leads)."},
                    ],
                    "sub_items": [
                        {"name": "14x 2T Electric Reach Trucks + 10x BOPT MHE Wet Lease", "qty": 14, "unit": "units/mo", "unit_cost_inr": 68000.0, "kind": "fleet"},
                        {"name": "WMS Enterprise License, RF Scanners, CCTV & Fire Hydrant AMC", "qty": 1, "unit": "LS/mo", "unit_cost_inr": 360000.0, "kind": "ops"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "WH3-01",
                        "vendor_name": "DHL Supply Chain India — Auto Logistics",
                        "location": "Sriperumbudur, Chennai",
                        "lead_time_label": "60 Days Go-Live",
                        "quoted_unit_value": 76.80,
                        "b1": 4.20,
                        "b2": 43.90,
                        "b3": 18.60,
                        "b4": 10.10,
                        "vendor_notes": "Amortizes racking capex over 36 months instead of 84 months and charges 14% global management fee.",
                    },
                    {
                        "vendor_id": "WH3-02",
                        "vendor_name": "TVS Supply Chain Solutions (Chennai)",
                        "location": "Oragadam / Sriperumbudur",
                        "lead_time_label": "45 Days Go-Live",
                        "quoted_unit_value": 71.20,
                        "b1": 3.60,
                        "b2": 41.10,
                        "b3": 17.60,
                        "b4": 8.90,
                        "vendor_notes": "Closest L1 bid; competitive local labor, but pads BTS lease at ₹29.5/sq.ft and MHE lease by +15%.",
                    },
                    {
                        "vendor_id": "WH3-03",
                        "vendor_name": "IndoSpace / Leap 3PL Turnkey Park",
                        "location": "Sriperumbudur",
                        "lead_time_label": "50 Days Go-Live",
                        "quoted_unit_value": 79.40,
                        "b1": 4.40,
                        "b2": 45.20,
                        "b3": 19.20,
                        "b4": 10.60,
                        "vendor_notes": "Includes 18% idle pallet vacancy buffer and premium imported VNA crane markup.",
                    },
                ],
            },
            {
                "id": "freight-mll-bengaluru-ev-shuttle",
                "doc_code": "MLL-EDEL-BLRHSR-EV16-R01",
                "title": "Bengaluru–Hosur 16T EV Mid-Mile Shuttle Fleet Conversion",
                "program": "MLL EDeL Zero-Emission Industrial Corridor (6,400 trips/yr, 95 km)",
                "division": "Mahindra Logistics (MLL) — EDeL EV Fleet",
                "category": "16T EV Mid-Mile Shuttle Conversion",
                "cluster_id": "bengaluru_hosur",
                "primary_index_code": "EV_CHARGING_KWH",
                "scale_value": 6400,
                "scale_label": "6,400 trips/yr (95 km EV)",
                "rfq_id": "RFP-MLL-2026-EV412",
                "revision": "EV FLEET TCO REV 01 (256 kWh LFP)",
                "blueprint_style": "ev_shuttle_depot",
                "summary": (
                    "Dedicated 16T Battery-Electric (256 kWh LFP) mid-mile closed-body shuttle fleet running Bengaluru "
                    "(Peenya / Bommasandra) ↔ Hosur Industrial Estate (95 km one-way, 6,400 trips/yr, 2 round-trips/day/truck). "
                    "Benchmarks EV charging tariff (₹7.6/kWh), 120 kW depot DC charger amortization, and EV vs. BS-VI Diesel TCO."
                ),
                "baseline_params": {
                    "mode": "corridor",
                    "cluster_id": "bengaluru_hosur",
                    "corridor_distance_km": 95,
                    "base_distance_km": 95,
                    "annual_trips": 6400,
                    "diesel_kmpl": 5.0,
                    "ev_kwh_per_km": 1.05,
                    "ev_conversion_pct": 100.0,
                    "empty_backhaul_pct": 10.0,
                    "primary_fleet_code": "TRUCK_16T_EV_EMI",
                    "line_items": [
                        {"code": "EV-01", "name": "16T EV Truck (256 kWh LFP) Fleet EMI & Battery Warranty", "rate_code": "TRUCK_16T_EV_EMI", "qty": 95, "unit": "km", "factor": 1.0, "rationale": "8,800 km/mo high-frequency shuttle amortizes EV capex efficiently."},
                        {"code": "EV-02", "name": "NHAI FASTag Electronic City Elevated & Attibele Tolls", "rate_code": "FASTAG_TOLL_KM", "qty": 95, "unit": "km", "factor": 1.0, "rationale": "Monthly FASTag pass across Electronic City & Hosur border plazas."},
                        {"code": "EV-03", "name": "EV Powertrain Maintenance, Regenerative Brakes & Tyres", "rate_code": "MAINT_INS_KM", "qty": 95, "unit": "km", "factor": 1.0, "rationale": "25% lower maintenance vs. diesel ICE (zero oil/DEF/DPF servicing)."},
                        {"code": "EV-04", "name": "EV-Certified Shuttle Driver Wages & Shift Roster", "rate_code": "DRIVER_CLEANER_KM", "qty": 95, "unit": "km", "factor": 1.0, "rationale": "2-shift fixed shuttle roster with zero overnight driver batta."},
                    ],
                    "sub_items": [
                        {"name": "120 kW Depot DC Fast-Charger Bay Amort & BMS Telemetry", "qty": 1, "unit": "trip", "unit_cost_inr": 265.0, "kind": "energy"},
                        {"name": "Hosur / Peenya Milk-Run Cross-Dock Handling", "qty": 1, "unit": "trip", "unit_cost_inr": 235.0, "kind": "ops"},
                    ],
                },
                "vendor_quotes": [
                    {
                        "vendor_id": "EVF-01",
                        "vendor_name": "Magenta Mobility — Heavy EV Fleet Leasing",
                        "location": "Bengaluru / Hosur",
                        "lead_time_label": "45 Days Deployment",
                        "quoted_unit_value": 58.60,
                        "b1": 17.80,
                        "b2": 22.10,
                        "b3": 11.40,
                        "b4": 7.30,
                        "vendor_notes": "Closest L1 EV bid; prices depot charging at ₹11.5/kWh retail rate instead of ₹7.6/kWh HT-EV tariff.",
                    },
                    {
                        "vendor_id": "EVF-02",
                        "vendor_name": "Blue Energy / GreenLine EV Cargo",
                        "location": "Bengaluru",
                        "lead_time_label": "60 Days Deployment",
                        "quoted_unit_value": 63.40,
                        "b1": 19.20,
                        "b2": 24.40,
                        "b3": 11.80,
                        "b4": 8.00,
                        "vendor_notes": "Charges diesel-parity fleet margin (13.5%) + 4-year accelerated battery write-off.",
                    },
                    {
                        "vendor_id": "EVF-03",
                        "vendor_name": "Legacy Diesel 16T Fleet Benchmark (Status Quo)",
                        "location": "Hosur / Bengaluru",
                        "lead_time_label": "Immediate",
                        "quoted_unit_value": 64.60,
                        "b1": 26.20,
                        "b2": 18.60,
                        "b3": 11.90,
                        "b4": 7.90,
                        "vendor_notes": "Current BS-VI diesel baseline: high ₹21.4/km fuel burn + 22% empty return billing.",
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

        mode = str(params.get("mode", "corridor")).lower()

        # Resolve fuel & energy indices with live DNA vault & slider overrides
        idx_diesel = float(indices.get("DIESEL_INR_L", {}).get("rate_inr", 90.5))
        diesel_cluster = float(cluster.get("diesel_rate_inr_l", 90.5)) * (idx_diesel / 90.5)
        diesel_rate = (
            float(params["diesel_rate_override"])
            if params.get("diesel_rate_override") is not None
            else diesel_cluster
        )

        idx_ev = float(indices.get("EV_CHARGING_KWH", {}).get("rate_inr", 8.1))
        ev_rate = float(cluster.get("ev_charging_inr_kwh", 8.1)) * (idx_ev / 8.1)

        idx_tyre = float(indices.get("TYRE_COST_KM", {}).get("rate_inr", 3.45))
        tyre_scale = idx_tyre / 3.45

        empty_backhaul_pct = max(
            0.0,
            min(
                45.0,
                float(
                    params.get(
                        "empty_backhaul_pct",
                        cluster.get("default_empty_backhaul_pct", 15.0),
                    )
                ),
            ),
        )
        ev_conversion_pct = max(0.0, min(100.0, float(params.get("ev_conversion_pct", 0.0))))
        ev_frac = ev_conversion_pct / 100.0

        margin_pct = (
            float(params["transporter_margin_pct"])
            if params.get("transporter_margin_pct") is not None
            else float(cluster.get("transporter_margin_pct", 8.5))
        )
        overhead_pct = float(cluster.get("overhead_pct", 4.5))
        rate_table = cluster["rates"]

        # ------------------------------------------------------------------
        # MODE B: WAREHOUSE MODE (₹/sq.ft/mo)
        # ------------------------------------------------------------------
        if mode == "warehouse":
            area_sqft = max(10000.0, float(params.get("warehouse_area_sqft", 180000.0)))
            idx_wh_rent = float(indices.get("WH_GRADE_A_RENT", {}).get("rate_inr", 27.5))
            wh_rent_scale = idx_wh_rent / 27.5
            idx_reach = float(indices.get("REACH_TRUCK_MHE", {}).get("rate_inr", 68000.0))

            # Monthly power & MHE energy (linked to EV tariff, diesel DG backup, and EV MHE mix)
            wh_kwh_sqft = float(params.get("wh_kwh_per_sqft_mo", 0.28))
            dg_diesel_l_mo = float(params.get("wh_dg_diesel_l_mo", 1800.0))
            # If EV MHE conversion drops below 100%, diesel forklifts add fuel burn
            diesel_mhe_extra_l = (1.0 - ev_frac) * 4200.0
            monthly_power_inr = (area_sqft * wh_kwh_sqft * ev_rate) + ((dg_diesel_l_mo + diesel_mhe_extra_l) * diesel_rate)
            # Slight vacancy / pallet-utilization drag from empty_backhaul_pct slider
            vacancy_drag_frac = max(0.0, (empty_backhaul_pct - 10.0) / 100.0) * 0.25

            line_items_out = []
            b2_monthly = 0.0  # Lease + Racking + MHE Capex
            b3_monthly = 0.0  # Warehouse Labor & Ops

            for idx, item in enumerate(params.get("line_items", [])):
                r_code = item.get("rate_code", "WH_RENT_SQFT")
                r_info = rate_table.get(r_code) or {
                    "name": item.get("name", r_code),
                    "rate_inr": float(item.get("rate_override", 20.0)),
                    "unit": item.get("unit", "sq.ft/mo"),
                }
                base_rate = float(item["rate_override"]) if item.get("rate_override") is not None else float(r_info["rate_inr"])
                if r_code == "WH_RENT_SQFT":
                    eff_rate = round(base_rate * wh_rent_scale * (1.0 + vacancy_drag_frac), 2)
                else:
                    eff_rate = round(base_rate, 2)

                qty = max(0.0, float(item.get("qty", area_sqft)))
                factor = max(0.1, float(item.get("factor", 1.0)))
                line_total = round(qty * eff_rate * factor, 2)

                if r_code in {"WH_RENT_SQFT", "WH_RACKING_AMORT"}:
                    b2_monthly += line_total
                else:
                    b3_monthly += line_total

                line_items_out.append({
                    "code": item.get("code", f"WH-{idx + 1:02d}"),
                    "name": item.get("name", r_info["name"]),
                    "rationale": item.get("rationale", ""),
                    "rate_code": r_code,
                    "rate_name": r_info["name"],
                    "qty": round(qty, 1),
                    "unit": item.get("unit", r_info.get("unit", "sq.ft/mo")),
                    "rate_inr": eff_rate,
                    "factor": round(factor, 2),
                    "factor_label": "Mult",
                    "total_inr": line_total,
                    "unit_impact": round(line_total / area_sqft, 2),
                    "editable_fields": ["rate_code", "qty", "factor"],
                })

            sub_items_out = []
            for s in params.get("sub_items", []):
                sqty = float(s.get("qty", 1))
                kind = s.get("kind", "ops")
                suc = float(s.get("unit_cost_inr", 0.0))
                if kind == "fleet" and "Reach Truck" in s.get("name", ""):
                    suc = round(suc * (idx_reach / 68000.0), 2)
                stot = round(sqty * suc, 2)
                if kind == "fleet":
                    b2_monthly += stot
                elif kind == "energy":
                    monthly_power_inr += stot
                else:
                    b3_monthly += stot
                sub_items_out.append({
                    "name": s.get("name", "Facility Item"),
                    "qty": sqty,
                    "unit": s.get("unit", "mo"),
                    "unit_cost_inr": suc,
                    "total_inr": stot,
                    "kind": kind,
                })

            b1_monthly = monthly_power_inr
            direct_monthly = b1_monthly + b2_monthly + b3_monthly
            oh_monthly = direct_monthly * (overhead_pct / 100.0)
            margin_monthly = (direct_monthly + oh_monthly) * (margin_pct / 100.0)
            b4_monthly = oh_monthly + margin_monthly
            total_monthly_inr = direct_monthly + b4_monthly
            total_annual_inr = total_monthly_inr * 12.0

            b1_u = round(b1_monthly / area_sqft, 2)
            b2_u = round(b2_monthly / area_sqft, 2)
            b3_u = round(b3_monthly / area_sqft, 2)
            b4_u = round(b4_monthly / area_sqft, 2)
            unit_sc = round(b1_u + b2_u + b3_u + b4_u, 2)
            total_cr = round(total_annual_inr / 1e7, 2)

            # EV MHE vs Diesel Forklift TCO delta
            ev_mhe_saving_mo = round((4200.0 * diesel_rate - 4200.0 * 1.15 * ev_rate) / 1e5, 2)
            pallet_util_pct = round(max(65.0, 96.0 - empty_backhaul_pct * 0.6), 1)

            audit_checks = [
                {
                    "title": "Empty Pallet Bay / Vacancy Padding Audit",
                    "status": "PASS" if empty_backhaul_pct <= 18.0 else "WARN",
                    "detail": (
                        f"Active bay utilization {pallet_util_pct:.1f}% (vacancy drag {empty_backhaul_pct:.0f}%) aligns with MLL Grade-A SOP."
                        if empty_backhaul_pct <= 18.0
                        else f"High {empty_backhaul_pct:.0f}% vacancy buffer inflates rent by ₹{round(vacancy_drag_frac * float(rate_table['WH_RENT_SQFT']['rate_inr']), 2)}/sq.ft/mo."
                    ),
                    "impact_text": f"{pallet_util_pct:.0f}% Util",
                },
                {
                    "title": "Electric Reach-Truck MHE vs. Diesel Forklift TCO Savings",
                    "status": "PASS" if ev_conversion_pct >= 60.0 else "INFO",
                    "detail": (
                        f"At {ev_conversion_pct:.0f}% EV MHE mix (₹{ev_rate:.1f}/kWh vs. Diesel ₹{diesel_rate:.1f}/L), "
                        f"full electric MHE saves ~₹{ev_mhe_saving_mo:.2f}L/mo in indoor fuel & zero-emission compliance."
                    ),
                    "impact_text": f"₹{ev_mhe_saving_mo:.2f}L/mo",
                },
                {
                    "title": "Racking Amortization Horizon & BTS Lease Verification",
                    "status": "PASS",
                    "detail": (
                        f"Verified 84-month racking amortization (₹{rate_table['WH_RACKING_AMORT']['rate_inr']:.2f}/sq.ft/mo) "
                        f"and FM2 BTS lease (₹{rate_table['WH_RENT_SQFT']['rate_inr']:.2f}/sq.ft/mo) across {int(area_sqft):,} sq.ft."
                    ),
                    "impact_text": f"₹{total_cr:.2f} Cr/yr",
                },
            ]

            detailed_buckets = [
                {"key": "energy", "name": "Power & MHE Energy", "value": b1_u, "color": "#38BDF8"},
                {"key": "lease_mhe", "name": "BTS Lease, Rack & MHE", "value": b2_u, "color": "#818CF8"},
                {"key": "wh_ops", "name": "WH Labor & WMS Ops", "value": b3_u, "color": "#F59E0B"},
                {"key": "margin", "name": "3PL Fee & Overhead", "value": b4_u, "color": "#10B981"},
            ]

            return {
                "pack_id": self.pack_id,
                "cluster_id": cluster["id"],
                "cluster_name": cluster["name"],
                "unit_should_cost": unit_sc,
                "unit_symbol": "₹/sq.ft/mo",
                "unit_decimals": 2,
                "total_package_should_cost_inr": round(total_annual_inr, 2),
                "total_package_cr": total_cr,
                "scale_value": area_sqft,
                "scale_label": f"{int(area_sqft):,} sq.ft BTS",
                "annual_savings_multiplier_cr": (area_sqft * 12.0) / 1e7,
                "lifecycle_years": 1,
                "compare_buckets": {"b1": b1_u, "b2": b2_u, "b3": b3_u, "b4": b4_u},
                "detailed_buckets": [d for d in detailed_buckets if d["value"] != 0],
                "line_items": line_items_out,
                "sub_items": sub_items_out,
                "audit_checks": audit_checks,
                "assumptions": {
                    "mode": "warehouse",
                    "warehouse_area_sqft": int(area_sqft),
                    "corridor_distance_km": int(params.get("corridor_distance_km", 180)),
                    "diesel_rate_inr_l": round(diesel_rate, 2),
                    "ev_charging_inr_kwh": round(ev_rate, 2),
                    "empty_backhaul_pct": round(empty_backhaul_pct, 1),
                    "ev_conversion_pct": round(ev_conversion_pct, 1),
                    "transporter_margin_pct": round(margin_pct, 1),
                    "overhead_pct": round(overhead_pct, 1),
                },
                "summary_tiles": [
                    {"label": "Annual Lease + Ops", "value": f"₹{total_cr:.2f} Cr/yr", "tone": "sky"},
                    {"label": "Monthly Facility ZBC", "value": f"₹{total_monthly_inr/1e5:.1f}L/mo", "tone": "emerald"},
                    {"label": "EV MHE / Energy", "value": f"₹{b1_u:.2f}/sq.ft ({ev_conversion_pct:.0f}% EV)", "tone": "amber"},
                ],
            }

        # ------------------------------------------------------------------
        # MODE A: LINEHAUL CORRIDOR MODE (₹/km)
        # ------------------------------------------------------------------
        dist_km = max(20.0, float(params.get("corridor_distance_km", 165.0)))
        base_dist_km = max(20.0, float(params.get("base_distance_km", dist_km)))
        annual_trips = max(1, int(params.get("annual_trips", 4200)))
        diesel_kmpl = max(2.0, float(params.get("diesel_kmpl", 4.2)))
        ev_kwh_per_km = max(0.5, float(params.get("ev_kwh_per_km", 1.25)))

        backhaul_mult = 1.0 + (empty_backhaul_pct / 100.0)
        # Pure fuel/energy per loaded km (before backhaul) and with backhaul
        diesel_fuel_km = diesel_rate / diesel_kmpl
        ev_energy_km = ev_rate * ev_kwh_per_km
        base_energy_km = (1.0 - ev_frac) * diesel_fuel_km + ev_frac * ev_energy_km
        energy_with_backhaul_km = base_energy_km * backhaul_mult
        backhaul_energy_drag_km = energy_with_backhaul_km - base_energy_km

        # Distance utilization effect: longer lanes spread fixed fleet EMI slightly better
        dist_emi_factor = max(0.90, min(1.12, (base_dist_km / dist_km) ** 0.12))

        ice_emi_rate = float(rate_table.get("TRUCK_32FT_MXL_EMI", {}).get("rate_inr", 12.20))
        ev_emi_rate = float(rate_table.get("TRUCK_16T_EV_EMI", {}).get("rate_inr", 15.80))
        base_maint_rate = float(rate_table.get("MAINT_INS_KM", {}).get("rate_inr", 6.10))

        line_items_out = []
        toll_trip_inr = 0.0
        fleet_maint_trip_inr = 0.0
        driver_trip_inr = 0.0

        for idx, item in enumerate(params.get("line_items", [])):
            r_code = item.get("rate_code", "TRUCK_32FT_MXL_EMI")
            r_info = rate_table.get(r_code) or {
                "name": item.get("name", r_code),
                "rate_inr": float(item.get("rate_override", 10.0)),
                "unit": item.get("unit", "km"),
            }
            raw_rate = float(item["rate_override"]) if item.get("rate_override") is not None else float(r_info["rate_inr"])

            # Dynamic blending for Fleet EMI & Maintenance when EV Fleet Mix slider moves
            if r_code in {"TRUCK_32FT_MXL_EMI", "TRUCK_16T_EV_EMI"}:
                blended_emi = (1.0 - ev_frac) * ice_emi_rate + ev_frac * ev_emi_rate
                eff_rate = round(blended_emi * dist_emi_factor, 2)
            elif r_code == "MAINT_INS_KM":
                # Tyres scale with TYRE_COST_KM index; EV powertrain cuts engine/oil AMC by 25%
                ev_maint_mult = 1.0 - 0.25 * ev_frac
                tyre_adj = 0.55 * tyre_scale + 0.45
                eff_rate = round(raw_rate * tyre_adj * ev_maint_mult * (1.0 + (empty_backhaul_pct / 100.0) * 0.45), 2)
            else:
                eff_rate = round(raw_rate, 2)

            # Scale km-based line items proportionally when user moves Corridor Distance slider
            item_unit = item.get("unit", r_info.get("unit", "km"))
            raw_qty = max(0.0, float(item.get("qty", dist_km)))
            if item_unit == "km" and abs(raw_qty - base_dist_km) < 1.0:
                eff_qty = dist_km
            else:
                eff_qty = raw_qty

            factor = max(0.1, float(item.get("factor", 1.0)))
            line_total = round(eff_qty * eff_rate * factor, 2)

            if r_code == "FASTAG_TOLL_KM":
                toll_trip_inr += line_total
            elif r_code in {"TRUCK_32FT_MXL_EMI", "TRUCK_16T_EV_EMI", "MAINT_INS_KM"}:
                fleet_maint_trip_inr += line_total
            else:
                driver_trip_inr += line_total

            line_items_out.append({
                "code": item.get("code", f"FRT-{idx + 1:02d}"),
                "name": item.get("name", r_info["name"]),
                "rationale": item.get("rationale", ""),
                "rate_code": r_code,
                "rate_name": r_info["name"],
                "qty": round(eff_qty, 1),
                "unit": item_unit,
                "rate_inr": eff_rate,
                "factor": round(factor, 2),
                "factor_label": "Mult",
                "total_inr": line_total,
                "unit_impact": round(line_total / dist_km, 2),
                "editable_fields": ["rate_code", "qty", "factor"],
            })

        # Sub-items (per-trip fixed charges: loading/unloading, border fees, DC charger bay, GPS)
        sub_items_out = []
        sub_energy_trip = 0.0
        sub_fleet_trip = 0.0
        sub_ops_trip = 0.0
        for s in params.get("sub_items", []):
            sqty = float(s.get("qty", 1))
            suc = float(s.get("unit_cost_inr", 0.0))
            stot = round(sqty * suc, 2)
            kind = s.get("kind", "ops")
            if kind == "energy":
                sub_energy_trip += stot
            elif kind == "fleet":
                sub_fleet_trip += stot
            else:
                sub_ops_trip += stot
            sub_items_out.append({
                "name": s.get("name", "Trip Allowance"),
                "qty": sqty,
                "unit": s.get("unit", "trip"),
                "unit_cost_inr": suc,
                "total_inr": stot,
                "kind": kind,
            })

        # Bucket aggregation in ₹/km
        b1_km = round(energy_with_backhaul_km + (toll_trip_inr + sub_energy_trip) / dist_km, 2)
        b2_km = round((fleet_maint_trip_inr + sub_fleet_trip) / dist_km, 2)
        b3_km = round((driver_trip_inr + sub_ops_trip) / dist_km, 2)

        direct_km = b1_km + b2_km + b3_km
        oh_km = direct_km * (overhead_pct / 100.0)
        margin_km = (direct_km + oh_km) * (margin_pct / 100.0)
        b4_km = round(oh_km + margin_km, 2)

        unit_sc_km = round(b1_km + b2_km + b3_km + b4_km, 2)
        trip_should_cost_inr = round(unit_sc_km * dist_km, 2)
        annual_spend_inr = trip_should_cost_inr * annual_trips
        total_cr = round(annual_spend_inr / 1e7, 2)
        annual_mult_cr = (dist_km * annual_trips) / 1e7

        # Deterministic Diesel vs. 100% EV TCO comparison (₹/km)
        diesel_tco_km = (diesel_fuel_km * backhaul_mult) + ice_emi_rate + (base_maint_rate * (1.0 + (empty_backhaul_pct / 100.0) * 0.45))
        ev_tco_km = (ev_energy_km * backhaul_mult) + ev_emi_rate + (base_maint_rate * 0.75 * (1.0 + (empty_backhaul_pct / 100.0) * 0.45))
        ev_tco_saving_km = round(diesel_tco_km - ev_tco_km, 2)

        max_bh_sop = float(guardrails.get("max_empty_backhaul_sop_pct", 18.0))
        toll_km = round(toll_trip_inr / dist_km, 2)
        est_monthly_km = round(max(6500.0, min(12500.0, dist_km * 38.0 if dist_km <= 250 else dist_km * 8.2)), 0)

        audit_checks = [
            {
                "title": f"Empty Backhaul Padding Audit (MLL SOP Cap ≤ {max_bh_sop:.0f}%)",
                "status": "PASS" if empty_backhaul_pct <= max_bh_sop else "WARN",
                "detail": (
                    f"Active empty backhaul {empty_backhaul_pct:.0f}% adds ₹{backhaul_energy_drag_km:.2f}/km fuel drag — within MLL SOP cap ({max_bh_sop:.0f}%)."
                    if empty_backhaul_pct <= max_bh_sop
                    else f"Backhaul {empty_backhaul_pct:.0f}% breaches {max_bh_sop:.0f}% SOP cap — excess deadhead leakage ₹{round((empty_backhaul_pct - max_bh_sop)/100.0 * base_energy_km * annual_mult_cr, 2):.2f} Cr/yr!"
                ),
                "impact_text": f"₹{backhaul_energy_drag_km:.2f}/km",
            },
            {
                "title": "Diesel vs. EV Fleet TCO Savings Analysis (₹/km)",
                "status": "PASS" if ev_tco_saving_km > 0 else "INFO",
                "detail": (
                    f"100% EV TCO (₹{ev_tco_km:.2f}/km @ ₹{ev_rate:.1f}/kWh) vs. Diesel TCO (₹{diesel_tco_km:.2f}/km @ ₹{diesel_rate:.1f}/L): "
                    f"EV saves ₹{ev_tco_saving_km:.2f}/km ({'active' if ev_conversion_pct >= 50 else 'potential'} ₹{round(max(0.0, ev_tco_saving_km) * annual_mult_cr, 2):.2f} Cr/yr)."
                ),
                "impact_text": f"{'-' if ev_tco_saving_km > 0 else '+'}₹{abs(ev_tco_saving_km):.2f}/km",
            },
            {
                "title": "NHAI FASTag Toll & Fleet Utilization Verification",
                "status": "PASS" if est_monthly_km >= 8500 else "INFO",
                "detail": (
                    f"Verified NHAI FASTag toll benchmark ₹{toll_km:.2f}/km (₹{toll_trip_inr:,.0f}/trip) at ~{int(est_monthly_km):,} km/mo fleet utilization "
                    f"over {int(dist_km):,} km corridor ({annual_trips:,} trips/yr)."
                ),
                "impact_text": f"₹{toll_km:.2f}/km Toll",
            },
        ]

        detailed_buckets = [
            {"key": "fuel", "name": "Fuel / EV Energy", "value": round(energy_with_backhaul_km, 2), "color": "#38BDF8"},
            {"key": "toll", "name": "NHAI FASTag Tolls", "value": round((toll_trip_inr + sub_energy_trip) / dist_km, 2), "color": "#0EA5E9"},
            {"key": "fleet", "name": "Fleet EMI & Maint", "value": b2_km, "color": "#818CF8"},
            {"key": "driver", "name": "Driver & Trip Ops", "value": b3_km, "color": "#F59E0B"},
            {"key": "margin", "name": "3PL Margin & OH", "value": b4_km, "color": "#10B981"},
        ]

        return {
            "pack_id": self.pack_id,
            "cluster_id": cluster["id"],
            "cluster_name": cluster["name"],
            "unit_should_cost": unit_sc_km,
            "unit_symbol": "₹/km",
            "unit_decimals": 2,
            "total_package_should_cost_inr": round(annual_spend_inr, 2),
            "total_package_cr": total_cr,
            "scale_value": annual_trips,
            "scale_label": f"{annual_trips:,} trips/yr ({int(dist_km)} km)",
            "annual_savings_multiplier_cr": annual_mult_cr,
            "lifecycle_years": 1,
            "compare_buckets": {"b1": b1_km, "b2": b2_km, "b3": b3_km, "b4": b4_km},
            "detailed_buckets": [d for d in detailed_buckets if d["value"] != 0],
            "line_items": line_items_out,
            "sub_items": sub_items_out,
            "audit_checks": audit_checks,
            "assumptions": {
                "mode": "corridor",
                "corridor_distance_km": int(dist_km),
                "annual_trips": annual_trips,
                "diesel_rate_inr_l": round(diesel_rate, 2),
                "ev_charging_inr_kwh": round(ev_rate, 2),
                "diesel_kmpl": round(diesel_kmpl, 2),
                "ev_kwh_per_km": round(ev_kwh_per_km, 2),
                "empty_backhaul_pct": round(empty_backhaul_pct, 1),
                "ev_conversion_pct": round(ev_conversion_pct, 1),
                "transporter_margin_pct": round(margin_pct, 1),
                "overhead_pct": round(overhead_pct, 1),
                "trip_should_cost_inr": trip_should_cost_inr,
            },
            "summary_tiles": [
                {"label": "Trip Should-Cost", "value": f"₹{trip_should_cost_inr:,.0f}/trip", "tone": "sky"},
                {"label": "Annual Lane Spend", "value": f"₹{total_cr:.2f} Cr/yr", "tone": "emerald"},
                {"label": "Backhaul Fuel Drag", "value": f"₹{backhaul_energy_drag_km:.2f}/km ({empty_backhaul_pct:.0f}%)", "tone": "amber"},
            ],
        }

    # ------------------------------------------------------------------
    # Gemini 4 Hydrogen Prompt Specializations for PRAMAN-FREIGHT
    # ------------------------------------------------------------------

    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        idx_list = ", ".join(
            f"{c} ({v['name']}, ₹{v['rate_inr']}/{v['unit']})"
            for c, v in dna["indices"].items()
        )
        return f"""You are Agent 1 (Senior 3PL Network & Freight Rate-Card Extraction Specialist) inside PRAMAN-FREIGHT for Mahindra Logistics (MLL).
Inspect the attached route corridor schematic, transporter RFP rate card, warehouse CAD racking plan, or EV fleet TCO proposal carefully.
Extract EVERY visible logistics specification: truck class (32ft MXL / 16T EV / 20ft), corridor distance (km), annual trips, NHAI FASTag toll plazas, diesel mileage (kmpl) or EV battery/charging tariff (kWh), warehouse built-up area (sq.ft), clear height, pallet positions, reach-truck MHE count, and stated empty backhaul assumptions.
Map the primary cost index to the closest DNA Vault code from: {idx_list}.
Also spot 2-4 concrete freight padding traps (phantom empty-backhaul surcharges, unverified toll markups, conservative kmpl claims, accelerated racking write-offs, or inflated 3PL management fees).
{f'Logistics Context Hint: {context_hint}' if context_hint else ''}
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
        return f"""You are Agent 2 (Zero-Based Freight & Warehousing Cost Architect) inside PRAMAN-FREIGHT for Mahindra Logistics (MLL).
Construct an auditable, bottom-up Indian 3PL corridor (₹/km) or Grade-A warehouse (₹/sq.ft/mo) cost model for our deterministic Python engine.

EXTRACTED LOGISTICS PROFILE:
{json.dumps(extraction, indent=2)}

TARGET CORRIDOR / HUB: {cluster['name']} (Diesel ₹{cluster['diesel_rate_inr_l']}/L, EV ₹{cluster['ev_charging_inr_kwh']}/kWh, WH Rent ₹{cluster['wh_rent_inr_sqft_mo']}/sq.ft/mo, Fair Margin {cluster['transporter_margin_pct']}%)

AVAILABLE MLL DNA RATE CODES (USE ONLY THESE EXACT rate_code KEYS):
{rates_str}

RULES:
1. Map every corridor or warehouse line item to an exact rate_code above with realistic quantities (km per trip for corridors, or sq.ft/mo for warehouses).
2. Set primary_override_pct to a fair empty backhaul percentage (10% to 18% for dense auto corridors).
3. Include realistic sub_items for fixed per-trip handling/tolls/DC charging OR monthly MHE fleet & WMS licenses.
4. Keep quantities grounded in the baseline hint: {json.dumps(params_hint)}
Return strictly valid JSON matching the requested schema."""

    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        return f"""You are Agent 3 & 4 (MLL Chief Freight Procurement Forensics & Network Optimization Advisor) inside PRAMAN-FREIGHT.
Analyze the deterministic Should-Cost ({should_cost.get('unit_symbol', '₹/km')}) and Transporter / 3PL Bids below.

RFP CONTEXT: {json.dumps(item_meta, indent=2)}
VISION EXTRACTION: {json.dumps(extraction, indent=2)}
DETERMINISTIC SHOULD-COST: {json.dumps(should_cost, indent=2)}
TRANSPORTER / 3PL VARIANCE FORENSICS: {json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact {should_cost.get('unit_symbol', '₹/km')} and ₹ Cr/yr padding per transporter/3PL (empty backhaul inflation, conservative kmpl, toll padding, accelerated racking amortization, inflated 3PL margin).
2. Propose a sharp target_negotiated_unit_value within ±3% of deterministic Should-Cost.
3. Generate 3-4 actionable Logistics Value Engineering ideas (e.g., return-load triangulation, relay driver hubs, 16T EV conversion, 84-month racking amortization, HT-EV depot solar charging) with realistic unit and ₹ Cr/yr savings.
4. Draft a firm, data-backed MLL Strategic Sourcing Counter-Offer / RFP Award Notice email to the lead transporter/3PL.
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
                "name": li.get("name", cluster["rates"][r_code]["name"]),
                "rate_code": r_code,
                "qty": max(1.0, float(li.get("qty", 165.0))),
                "unit": cluster["rates"][r_code]["unit"],
                "factor": max(0.2, float(li.get("factor", 1.0))),
                "rationale": li.get("rationale", ""),
            })

        merged = dict(base_params)
        merged["cluster_id"] = cluster_id
        merged["empty_backhaul_pct"] = max(0.0, min(40.0, float(routing.get("primary_override_pct", merged.get("empty_backhaul_pct", 15.0)))))
        if not merged.get("mode"):
            is_wh = any(li["rate_code"].startswith("WH_") for li in line_items)
            merged["mode"] = "warehouse" if is_wh else "corridor"
        if merged["mode"] == "corridor" and not merged.get("corridor_distance_km"):
            q = float(extraction.get("primary_quantity_value") or 165)
            merged["corridor_distance_km"] = q if 30 <= q <= 2500 else 165
            merged["base_distance_km"] = merged["corridor_distance_km"]
        if merged["mode"] == "warehouse" and not merged.get("warehouse_area_sqft"):
            q = float(extraction.get("primary_quantity_value") or 180000)
            merged["warehouse_area_sqft"] = q if q >= 10000 else 180000
        if line_items:
            merged["line_items"] = line_items
        if routing.get("sub_items"):
            merged["sub_items"] = [
                {
                    "name": s["name"],
                    "qty": s["qty"],
                    "unit": "mo" if merged["mode"] == "warehouse" else "trip",
                    "unit_cost_inr": s["unit_cost_inr"],
                    "kind": "ops",
                }
                for s in routing["sub_items"]
            ]
        return merged

    # ------------------------------------------------------------------
    # Crisp Logistics Corridor / Warehouse CAD / EV Depot Blueprints
    # ------------------------------------------------------------------

    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        style = sample.get("blueprint_style", "corridor_bhiwandi_chakan")
        notes_map = {
            "corridor_bhiwandi_chakan": [
                "CORRIDOR: BHIWANDI CONSOLIDATION HUB <-> CHAKAN AUTO CLUSTER (165 km VIA NH-48 EXPRESSWAY).",
                "FLEET SPEC: 32ft MXL CLOSED CONTAINER (15 MT PAYLOAD, 4.2 kmpl BS-VI DIESEL, 9,200 km/mo).",
                "NHAI FASTAG TOLLS: KHALAPUR + TALEGAON PLAZAS VERIFIED AT ₹891/TRIP (₹5.40/km).",
                "BACKHAUL AUDIT: AUTO ANCILLARY RETURN DENSITY CAPS EMPTY BACKHAUL AT <= 16% (REJECT 34% CLAIMS).",
                "ANNUAL VOLUME: 4,200 DEDICATED JIT TRIPS/YR — GPS SEALED + 6-HR TRANSIT SLA.",
            ],
            "linehaul_ncr_mumbai": [
                "TRUNK ROUTE: DELHI NCR (TAURU HUB) -> JAIPUR -> VADODARA -> SURAT -> MUMBAI BHIWANDI (1,420 km).",
                "RELAY NETWORK: 2-DRIVER RELAY SWAP AT JAIPUR & VADODARA PIT-STOPS (38-HR EXPRESS SLA).",
                "TOLL VERIFICATION: 18 NHAI FASTAG PLAZAS ACROSS HR / RJ / GJ / MH = ₹6,816/TRIP (₹4.80/km).",
                "FUEL EFFICIENCY: EXPRESSWAY CRUISE 4.6 kmpl (BS-VI) — DIESEL INDEX ₹87.8/L (NCR FILLING).",
                "ANNUAL CONTRACT: 1,100 TRIPS/YR — CHALLENGE PHANTOM BORDER FEES & 20%+ EMPTY REPOSITIONING.",
            ],
            "warehouse_cad_racking": [
                "FACILITY: 1,80,000 sq.ft GRADE-A BTS WAREHOUSE, 12m CLEAR HEIGHT, FM2 SUPER-FLAT FLOORING.",
                "STORAGE DENSITY: 16,200 PALLET POSITIONS ACROSS 6-LEVEL SELECTIVE RACKING + 24 HYDRAULIC DOCKS.",
                "MHE FLEET: 14x 2T ELECTRIC REACH TRUCKS (10.5m LIFT) + 10x BOPT — ZERO INDOOR DIESEL EMISSIONS.",
                "CAPEX AMORTIZATION: ₹7.8 Cr RACKING & DOCKS AMORTIZED OVER 84 MONTHS (₹6.60/sq.ft/mo).",
                "AUDIT TARGET: REJECT 36-MO ACCELERATED WRITE-OFF & 18% VACANCY PADDING ON SRIPERUMBUDUR LEASE.",
            ],
            "ev_shuttle_depot": [
                "EV CORRIDOR: BENGALURU (PEENYA / BOMMASANDRA) <-> HOSUR INDUSTRIAL ESTATE (95 km ONE-WAY).",
                "EV TRUCK SPEC: 16T CLOSED-BODY BEV, 256 kWh LFP BATTERY, 1.05 kWh/km CONSUMPTION, 230 km RANGE.",
                "DEPOT CHARGING: 6x 120 kW DC FAST CHARGERS ON HT-EV + SOLAR PPA BLEND (₹7.60/kWh).",
                "TCO ADVANTAGE: EV ENERGY ₹8.78/km VS. DIESEL ₹19.62/km + 25% LOWER MAINTENANCE COST.",
                "ANNUAL SHUTTLE: 6,400 TRIPS/YR — ZERO OVERNIGHT BATTA, 10% EMPTY BACKHAUL CAP.",
            ],
        }

        img, draw = create_blueprint_canvas(
            org_header="MAHINDRA LOGISTICS (MLL) | FREIGHT & 3PL",
            pack_code=self.pack_code,
            title=sample["title"],
            subtitle=f"PROGRAM: {sample['program']}",
            doc_code=sample["doc_code"],
            revision=sample["revision"],
            spec_label=f"INDEX: {sample['primary_index_code']}",
            metric_label=f"SCALE: {sample['scale_label']}",
            notes_title="MLL ZERO-BASED FREIGHT & WAREHOUSING AUDIT NOTES:",
            notes=notes_map.get(style, notes_map["corridor_bhiwandi_chakan"]),
            accent=SKY_ACCENT,
        )

        f_sm = get_font(13)
        f_md = get_font(16)
        f_lg = get_font(19)

        if style == "corridor_bhiwandi_chakan":
            draw.text((70, 102), "NH-48 AUTO CORRIDOR ROUTE & 32FT MXL VEHICLE SCHEMATIC (BHIWANDI <-> CHAKAN)", fill=DIM_COLOR, font=f_lg)

            # Top Corridor Route Trace
            ry = 225
            draw.line([(130, ry), (930, ry)], fill=DIM_COLOR, width=6)
            draw_dashed_line(draw, (130, ry + 28), (930, ry + 28), EMERALD, width=3, dash=14, gap=8)
            nodes = [
                (130, "BHIWANDI HUB", "0 km | Origin", EMERALD),
                (380, "KHALAPUR TOLL", "64 km | ₹485", AMBER),
                (650, "TALEGAON TOLL", "132 km | ₹406", AMBER),
                (930, "CHAKAN PLANT", "165 km | M&M JIT", SKY_ACCENT),
            ]
            for nx, lbl, sub, col in nodes:
                draw.ellipse([nx - 14, ry - 14, nx + 14, ry + 14], fill=PANEL_BG, outline=col, width=4)
                draw.text((nx - 58, ry - 52), lbl, fill=col, font=f_sm)
                draw.text((nx - 58, ry + 42), sub, fill=TEXT_MUTED, font=get_font(12))
            draw.text((400, ry + 6), "RETURN BACKHAUL MATCHING: 84% LOADED (16% CAP)", fill=EMERALD, font=get_font(12))

            # Bottom 32ft MXL Closed-Container Elevation
            tx, ty = 130, 395
            draw.rectangle([tx, ty, tx + 570, ty + 190], fill=(18, 34, 58), outline=LINE_MAIN, width=3)
            # Container ribs
            for rx in range(tx + 45, tx + 560, 48):
                draw.line([(rx, ty + 12), (rx, ty + 178)], fill=(36, 62, 98), width=2)
            draw.text((tx + 125, ty + 72), "32ft MXL CLOSED CONTAINER (15 MT)", fill=LINE_MAIN, font=f_lg)
            draw.text((tx + 145, ty + 108), "L=9.75m x W=2.44m x H=2.44m  |  58 m³", fill=DIM_COLOR, font=f_sm)
            # Truck cab
            draw.polygon([(tx + 575, ty + 190), (tx + 575, ty + 55), (tx + 665, ty + 55), (tx + 705, ty + 115), (tx + 705, ty + 190)], fill=(26, 46, 76), outline=LINE_MAIN, width=3)
            draw.polygon([(tx + 610, ty + 72), (tx + 658, ty + 72), (tx + 686, ty + 112), (tx + 610, ty + 112)], fill=(12, 24, 42), outline=DIM_COLOR, width=2)
            # Axles / Wheels
            for wx in [tx + 95, tx + 165, tx + 645]:
                draw.ellipse([wx - 28, ty + 170, wx + 28, ty + 226], fill=(14, 20, 34), outline=AMBER, width=4)
                draw.ellipse([wx - 11, ty + 187, wx + 11, ty + 209], fill=AMBER)

            draw_dim_h(draw, tx, tx + 570, ty - 38, "9,754 mm (32 ft MXL DECK)", f_md, ty)
            draw_dim_h(draw, tx, tx + 705, ty + 262, "165 km CORRIDOR x 4,200 TRIPS/YR = 6,93,000 LOADED km/YR", f_sm, ty + 226)

            # Right Audit Box
            ax, ay = 1005, 165
            draw.rectangle([ax, ay, 1525, 725], fill=PANEL_BG, outline=SKY_ACCENT, width=2)
            draw.text((ax + 20, ay + 18), "BHIWANDI <-> CHAKAN ZBC AUDIT", fill=SKY_ACCENT, font=f_md)
            rows = [
                ("Diesel Burn (4.2 kmpl)", "₹21.55/km Base", DIM_COLOR),
                ("Backhaul Cap (16%)", "+₹3.45/km Drag", AMBER),
                ("NHAI FASTag Tolls", "₹5.40/km (₹891)", LINE_MAIN),
                ("32ft MXL Fleet EMI", "₹12.40/km", LINE_MAIN),
                ("Tyres, AMC & Ins.", "₹6.86/km", LINE_MAIN),
                ("Driver + Dock Ops", "₹12.87/km", LINE_MAIN),
                ("Transporter Padding", "Reject 34% Deadhead!", ACCENT_RED),
            ]
            for idx, (k, v, c) in enumerate(rows):
                yy = ay + 68 + idx * 90
                draw.rectangle([ax + 20, yy, 1505, yy + 74], fill=(13, 22, 39), outline=(36, 54, 84), width=1)
                draw.text((ax + 34, yy + 10), k, fill=TEXT_MUTED, font=f_sm)
                draw.text((ax + 34, yy + 36), v, fill=c, font=f_md)

        elif style == "linehaul_ncr_mumbai":
            draw.text((70, 102), "MULTI-STATE EXPRESS LINEHAUL MAP — DELHI NCR (TAURU) -> MUMBAI (1,420 km)", fill=DIM_COLOR, font=f_lg)

            # Multi-state stepped highway corridor polyline
            pts = [(150, 215), (345, 295), (575, 425), (720, 520), (885, 640)]
            for i in range(len(pts) - 1):
                draw.line([pts[i], pts[i + 1]], fill=SKY_ACCENT, width=7)
                mx = (pts[i][0] + pts[i + 1][0]) // 2
                my = (pts[i][1] + pts[i + 1][1]) // 2
                draw.text((mx + 14, my - 22), ["HR->RJ 265 km", "RJ->GJ 540 km", "GJ 280 km", "GJ->MH 335 km"][i], fill=AMBER, font=f_sm)

            hubs = [
                (150, 215, "TAURU HUB (NCR)", "KM 0 | Diesel ₹87.8/L", EMERALD),
                (345, 295, "JAIPUR RELAY PIT", "KM 265 | Driver Swap #1", AMBER),
                (575, 425, "VADODARA RELAY PIT", "KM 805 | Driver Swap #2", AMBER),
                (720, 520, "SURAT CHECKPOINT", "KM 1,085 | Toll #14", DIM_COLOR),
                (885, 640, "BHIWANDI HUB (MUM)", "KM 1,420 | 38-Hr SLA", SKY_ACCENT),
            ]
            for hx, hy, name, sub, col in hubs:
                draw.ellipse([hx - 15, hy - 15, hx + 15, hy + 15], fill=PANEL_BG, outline=col, width=4)
                draw.rectangle([hx + 24, hy - 26, hx + 275, hy + 28], fill=(16, 28, 48), outline=col, width=1)
                draw.text((hx + 34, hy - 20), name, fill=col, font=f_sm)
                draw.text((hx + 34, hy + 2), sub, fill=LINE_MAIN, font=get_font(12))

            # State border divider dashed lines
            for bx, state_lbl in [(250, "HR | RJ"), (470, "RJ | GJ"), (810, "GJ | MH")]:
                draw_dashed_line(draw, (bx, 160), (bx, 690), LINE_HIDDEN, 1, 8, 6)
                draw.text((bx - 24, 145), state_lbl, fill=TEXT_MUTED, font=get_font(11))

            # Right panel: 18-Plaza FASTag & Relay Breakdown
            ax, ay = 1030, 165
            draw.rectangle([ax, ay, 1525, 725], fill=PANEL_BG, outline=BORDER_COLOR, width=2)
            draw.text((ax + 20, ay + 18), "1,420 km RELAY & TOLL FORENSICS", fill=AMBER, font=f_md)
            draw_callout_box(draw, ax + 20, ay + 62, ["PLAZAS", "18 FASTag", "₹6,816/trip"], f_sm, DIM_COLOR)
            draw_callout_box(draw, ax + 20, ay + 112, ["RELAY", "38-Hr SLA", "11.5k km/mo"], f_sm, EMERALD)
            items = [
                ("Fuel (4.6 kmpl)", "₹19.09/km base + 12% BH", DIM_COLOR),
                ("Multi-State Tolls", "₹4.80/km verified receipts", LINE_MAIN),
                ("Relay EMI Benefit", "₹11.60/km (-6.5% vs solo)", EMERALD),
                ("Border/Green Tax", "₹1,850/trip (₹1.30/km)", AMBER),
                ("Vendor Trap", "Reject ₹5,200 border pad!", ACCENT_RED),
            ]
            for i, (k, v, c) in enumerate(items):
                yy = ay + 175 + i * 102
                draw.rectangle([ax + 20, yy, 1505, yy + 84], fill=(13, 22, 39), outline=(38, 56, 86), width=1)
                draw.text((ax + 34, yy + 10), k, fill=TEXT_MUTED, font=f_sm)
                draw.text((ax + 34, yy + 38), v, fill=c, font=f_md)

        elif style == "warehouse_cad_racking":
            draw.text((70, 102), "GRADE-A BTS WAREHOUSE CAD RACKING LAYOUT — SRIPERUMBUDUR (1,80,000 sq.ft)", fill=DIM_COLOR, font=f_lg)

            # Warehouse building footprint
            wx, wy, ww, wh = 115, 170, 865, 485
            draw.rectangle([wx, wy, wx + ww, wy + wh], fill=(16, 28, 48), outline=LINE_MAIN, width=3)

            # Left Inbound / Outbound Dock Staging Zone + 12 Dock Bays shown
            draw.rectangle([wx + 8, wy + 8, wx + 150, wy + wh - 8], fill=(22, 40, 68), outline=EMERALD, width=2)
            draw.text((wx + 20, wy + 22), "STAGING ZONE", fill=EMERALD, font=f_sm)
            draw.text((wx + 20, wy + 46), "24 HYDRAULIC", fill=LINE_MAIN, font=f_sm)
            draw.text((wx + 20, wy + 68), "DOCK LEVELERS", fill=LINE_MAIN, font=f_sm)
            for d_i in range(8):
                dy = wy + 105 + d_i * 44
                draw.rectangle([wx - 18, dy, wx + 8, dy + 28], fill=AMBER, outline=LINE_MAIN, width=1)

            # 6 Heavy-Duty Selective Pallet Racking Aisles (Back-to-Back Racks)
            for r_i in range(6):
                rx = wx + 185 + r_i * 112
                draw.rectangle([rx, wy + 42, rx + 58, wy + wh - 75], fill=(26, 48, 82), outline=DIM_COLOR, width=2)
                for bay_y in range(wy + 68, wy + wh - 80, 34):
                    draw.line([(rx, bay_y), (rx + 58, bay_y)], fill=(50, 88, 132), width=1)
                draw.text((rx + 8, wy + 16), f"RACK {chr(65 + r_i)}", fill=DIM_COLOR, font=get_font(12))
                if r_i < 5:
                    draw.text((rx + 66, wy + 210), "VNA", fill=TEXT_MUTED, font=get_font(11))

            # Bottom EV Reach-Truck Charging & WMS Control Zone
            draw.rectangle([wx + 185, wy + wh - 62, wx + ww - 14, wy + wh - 10], fill=(20, 48, 52), outline=EMERALD, width=2)
            draw.text((wx + 210, wy + wh - 46), "14x 2T ELECTRIC REACH TRUCK CHARGING BAY + WMS CONTROL + FIRE PUMP", fill=EMERALD, font=f_sm)

            draw_dim_h(draw, wx, wx + ww, wy + wh + 38, "180.0 m LENGTH x 93.0 m WIDTH = 1,80,000 sq.ft (12m CLEAR HEIGHT)", f_md, wy + wh)
            draw_dim_v(draw, wx - 42, wy, wy + wh, "93.0 m", f_sm, wx)

            # Right panel: Racking & OpEx Breakdown
            sx, sy = 1025, 170
            draw.rectangle([sx, sy, 1525, 720], fill=PANEL_BG, outline=SKY_ACCENT, width=2)
            draw.text((sx + 20, sy + 18), "WAREHOUSE OPEX & CAPEX AUDIT", fill=SKY_ACCENT, font=f_md)
            wh_rows = [
                ("BTS Lease (FM2)", "₹26.00/sq.ft/mo", DIM_COLOR),
                ("6-Lvl Racking (84m)", "₹6.60/sq.ft/mo", EMERALD),
                ("14x EV Reach Trucks", "₹5.29/sq.ft/mo", LINE_MAIN),
                ("3-Shift Labor & WMS", "₹16.40/sq.ft/mo", LINE_MAIN),
                ("Power + DG Energy", "₹3.30/sq.ft/mo", AMBER),
                ("3PL Bid Trap", "36m Write-Off + 14% Fee", ACCENT_RED),
            ]
            for i, (k, v, c) in enumerate(wh_rows):
                yy = sy + 68 + i * 86
                draw.rectangle([sx + 20, yy, 1505, yy + 70], fill=(13, 22, 39), outline=(38, 56, 86), width=1)
                draw.text((sx + 34, yy + 10), k, fill=TEXT_MUTED, font=f_sm)
                draw.text((sx + 34, yy + 35), v, fill=c, font=f_md)

        else:
            # EV Shuttle Depot & Diesel-vs-EV TCO Comparison Blueprint
            draw.text((70, 102), "16T EV MID-MILE SHUTTLE & 120kW DC CHARGING DEPOT — BENGALURU <-> HOSUR (95 km)", fill=DIM_COLOR, font=f_lg)

            # Top Depot 120kW DC Charging Bays
            dx, dy = 110, 165
            draw.rectangle([dx, dy, 960, 415], fill=(16, 30, 52), outline=EMERALD, width=2)
            draw.text((dx + 20, dy + 14), "MLL EDeL DEPOT — 6x 120kW DC FAST CHARGING BAYS (SOLAR + HT-EV ₹7.60/kWh)", fill=EMERALD, font=f_md)
            for b_i in range(4):
                bx = dx + 30 + b_i * 205
                by = dy + 65
                draw.rectangle([bx, by, bx + 175, by + 150], fill=(20, 40, 68), outline=SKY_ACCENT, width=2)
                draw.text((bx + 18, by + 16), f"BAY EV-0{b_i+1}", fill=AMBER, font=f_sm)
                draw.text((bx + 18, by + 44), "16T BEV (256 kWh)", fill=LINE_MAIN, font=f_sm)
                draw.text((bx + 18, by + 72), "120kW CCS2 DC", fill=EMERALD, font=f_sm)
                draw.text((bx + 18, by + 102), "SOC 20->90%: 90m", fill=DIM_COLOR, font=get_font(12))

            # Bottom Shuttle Loop Diagram
            ly = 540
            draw.rounded_rectangle([135, 465, 935, 645], radius=40, outline=SKY_ACCENT, width=4)
            draw.ellipse([115, ly - 18, 155, ly + 18], fill=EMERALD, outline=LINE_MAIN, width=2)
            draw.ellipse([915, ly - 18, 955, ly + 18], fill=SKY_ACCENT, outline=LINE_MAIN, width=2)
            draw.text((175, 488), "PEENYA / BOMMASANDRA HUB  --->  ATTIBELE FASTAG  --->  HOSUR INDUSTRIAL PARK", fill=LINE_MAIN, font=f_sm)
            draw.text((240, 535), "95 km ONE-WAY  |  2 ROUND-TRIPS/DAY/TRUCK  |  6,400 TRIPS/YR", fill=AMBER, font=f_md)
            draw.text((255, 595), "<---  90% MATCHED AUTO RETURN LOAD (10% BACKHAUL CAP)  <---", fill=EMERALD, font=f_sm)

            # Right Panel: Diesel vs EV TCO Bar Comparison
            tx, ty = 1015, 165
            draw.rectangle([tx, ty, 1525, 725], fill=PANEL_BG, outline=EMERALD, width=2)
            draw.text((tx + 20, ty + 18), "DIESEL vs. 16T EV TCO AUDIT (₹/km)", fill=EMERALD, font=f_md)
            bars = [
                ("EV Energy (1.05 kWh/km)", 8.78, EMERALD),
                ("Diesel Fuel (5.0 kmpl)", 19.62, ACCENT_RED),
                ("EV EMI (256 kWh LFP)", 15.60, SKY_ACCENT),
                ("Diesel EMI (BS-VI)", 12.20, TEXT_MUTED),
                ("EV Maint (-25% AMC)", 4.41, EMERALD),
                ("Diesel Maint + DEF", 5.85, AMBER),
            ]
            for idx, (lbl, val, col) in enumerate(bars):
                yy = ty + 72 + idx * 84
                draw.text((tx + 24, yy), f"{lbl}: ₹{val:.2f}/km", fill=LINE_MAIN, font=f_sm)
                bar_w = int(val * 20)
                draw.rectangle([tx + 24, yy + 24, tx + 24 + min(450, bar_w), yy + 52], fill=col)

            draw_callout_box(draw, tx + 24, ty + 595, ["NET EV SAVINGS", "~₹8.88/km TCO", "₹0.54 Cr/yr"], f_sm, EMERALD)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
