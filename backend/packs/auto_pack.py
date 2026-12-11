"""
PRAMAN-AUTO Vertical Pack — Mahindra Auto, Farm & Born Electric (INGLO) Component ZBC.

Migrates all 5 existing Mahindra Auto/EV benchmark components (HPDC Knuckle, Forged
Steering Arm, EV Battery Cross-Member, ADAS Wiring Harness, 800V SiC Inverter Busbar),
all 4 manufacturing plant clusters, all 7 raw material indices, and all 24 machine hour
rates into the pluggable VerticalPack contract — upgraded with dynamic power-tariff
(₹/kWh) scaling on Machine Hour Rates (MHR).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

from blueprint_generator import generate_blueprint_for_part
from company_dna import DEFAULT_COMPANY_DNA
from core.base_pack import VerticalPack
from sample_parts import SAMPLE_PARTS

# Machine-specific energy share of MHR (~22% weighted average across 24 machines)
# and nominal effective kW load for transparent power-tariff (₹/kWh) scaling.
_MACHINE_ENERGY_PROFILE: Dict[str, tuple[float, float]] = {
    "HPDC_650T": (68.0, 0.26),
    "HPDC_850T": (88.0, 0.27),
    "HPDC_1200T": (122.0, 0.28),
    "TRIM_PRESS_60T": (12.0, 0.18),
    "SHOT_BLAST": (18.0, 0.22),
    "CNC_VMC_3AXIS": (22.0, 0.21),
    "CNC_HMC_4AXIS": (34.0, 0.22),
    "CNC_5AXIS": (52.0, 0.22),
    "CNC_TURNING": (19.0, 0.21),
    "FORGE_PRESS_1600T": (92.0, 0.25),
    "FORGE_PRESS_2500T": (135.0, 0.26),
    "INDUCTION_HEATER": (45.0, 0.32),
    "HEAT_TREAT_BATCH": (58.0, 0.30),
    "STAMP_PRESS_400T": (42.0, 0.22),
    "STAMP_PRESS_800T": (74.0, 0.24),
    "ROBOTIC_MIG": (28.0, 0.20),
    "LASER_CUTTER_6KW": (44.0, 0.24),
    "ECOAT_LINE": (36.0, 0.25),
    "KOMAX_CUT_CRIMP": (14.0, 0.16),
    "ULTRASONIC_SPLICE": (11.0, 0.16),
    "HARNESS_BOARD": (4.0, 0.12),
    "INJ_MOLD_350T": (38.0, 0.24),
    "BUSBAR_STAMP_160T": (30.0, 0.21),
    "LEAK_CMM_TEST": (14.0, 0.16),
}

_REFERENCE_POWER_TARIFF_INR_KWH = 9.6


class AutoPack(VerticalPack):
    pack_id = "auto"
    pack_code = "PRAMAN-AUTO"
    name = "Auto, Farm & Born Electric Component ZBC"
    short_name = "AUTO"
    mahindra_entity = "Mahindra Auto & EV (INGLO)"
    external_b2b_market = "Auto OEMs & Tier-1 Suppliers (Tata Motors, Bajaj, Bosch, Bharat Forge, Motherson)"
    tagline = "Zero-Based Component Costing for Castings, Forgings, Stampings, Harnesses & 800V EV Powertrain"
    badge = "ORIGINAL ZBC PLUGIN"
    accent_color = "#8B5CF6"
    icon = "Cog"
    display_order = 5

    primary_unit_label = "₹/pc"
    scale_unit_label = "pcs/yr"
    cluster_label = "Plant Cluster"
    default_cluster_id = "chakan_pune"

    bucket_labels = {
        "b1": "Material & BOP",
        "b2": "Conversion & OH",
        "b3": "Tooling Amort",
        "b4": "Commercial & Margin",
    }

    entity_labels = {
        "item_singular": "Component RFQ",
        "item_plural": "Auto & EV Component RFQs",
        "vendor_singular": "Tier-1 Supplier",
        "vendor_plural": "Tier-1 Suppliers",
        "line_items_title": "Inspectable Process Routing & Power-Adjusted MHR Build-Up",
        "dna_rates_title": "Plant Cluster Machine Hour Rates (MHR) & Power Tariffs",
        "dna_indices_title": "India Automotive Raw Material & Scrap Recovery Indices",
        "ve_title": "Value Engineering (VA/VE, Tonnage Downsizing, Localization)",
        "doc_viewer_title": "ISO 2D Engineering Blueprint & GD&T Viewer",
        "extraction_title": "Gemini 4 Hydrogen CAD Drawing & GD&T Extraction",
        "email_title": "Mahindra Strategic Sourcing — Supplier ZBC Counter-Offer",
        "upload_hint": "Drop any 2D engineering CAD blueprint, GD&T PDF, or Tier-1 supplier quote breakdown.",
        "quote_input_label": "Supplier Quote (₹/pc)",
        "scale_input_label": "Annual Program Volume (pcs/yr)",
    }

    sliders_config = [
        {
            "key": "material_rate_override",
            "label": "Commodity Rate",
            "unit": "₹/kg",
            "min": 60,
            "max": 1150,
            "step": 5,
            "color": "sky",
            "assumption_key": "material_rate_inr_kg",
        },
        {
            "key": "scrap_pct",
            "label": "Process Scrap / Flash %",
            "unit": "%",
            "min": 2.0,
            "max": 35.0,
            "step": 0.5,
            "color": "amber",
            "assumption_key": "scrap_pct",
        },
        {
            "key": "annual_volume",
            "label": "Annual Program Volume",
            "unit": "pcs/yr",
            "min": 15000,
            "max": 250000,
            "step": 5000,
            "color": "emerald",
            "assumption_key": "annual_volume",
        },
        {
            "key": "oee_pct_override",
            "label": "Plant OEE %",
            "unit": "%",
            "min": 65.0,
            "max": 95.0,
            "step": 1.0,
            "color": "cyan",
            "assumption_key": "oee_pct",
        },
        {
            "key": "margin_pct_override",
            "label": "Fair Supplier Margin %",
            "unit": "%",
            "min": 5.0,
            "max": 18.0,
            "step": 0.5,
            "color": "rose",
            "assumption_key": "margin_pct",
        },
    ]

    copilot_quick_prompts = [
        "Challenge the supplier's 1200T HPDC allocation vs. our optimal 850T press and 17% melt scrap on the Rear Knuckle.",
        "Calculate the exact 5-year INGLO program savings in ₹ Crores if we localize the 800V SiC Inverter Busbar to Chennai MRV.",
        "What is the ₹/pc and ₹ Cr/yr impact if Chakan industrial power tariff rises from ₹9.6/kWh to ₹12.0/kWh?",
        "Draft a firm Mahindra Strategic Sourcing ZBC counter-offer memo highlighting machine MHR, OEE, and scrap recovery credit.",
    ]

    strategic_advantages = [
        {
            "issue": "1. Machine Tonnage & Cycle-Time Padding in Tier-1 RFQs",
            "solution": "Maps GD&T features directly to optimal press/CNC tonnage (e.g. 850T vs. 1200T HPDC) across 24 cluster MHR benchmarks.",
        },
        {
            "issue": "2. Hidden Scrap Recovery Credit Leakage",
            "solution": "Applies verified LME/domestic scrap buyback credits (72% ADC12, 84% ETP Cu, 42% HSLA) down to ₹0.01/pc.",
        },
        {
            "issue": "3. Live Industrial Power Tariff (₹/kWh) Linkage on MHR",
            "solution": "Dynamically scales machine energy share (~22% of MHR) whenever regional DISCOM power tariff changes in DNA Vault.",
        },
        {
            "issue": "4. Beyond Mechanical — 800V EV Powertrain & ADAS Harnesses",
            "solution": "Costs hybrid ETP copper + PPS-GF40 overmolded EV busbars and 24-circuit CAN-FD harnesses alongside castings/forgings.",
        },
        {
            "issue": "5. 5-Year Program Lifecycle & Tooling Amortization Forensics",
            "solution": "Exposes 3-year accelerated die amortization and converts every ₹/pc variance into 5-year program ₹ Crore savings.",
        },
    ]

    def get_default_dna(self) -> Dict[str, Any]:
        # Preserve ALL 4 clusters, ALL 7 raw materials, and ALL 24 MHRs cleanly normalized
        clusters_out: Dict[str, Dict[str, Any]] = {}
        for cid, cdata in DEFAULT_COMPANY_DNA["clusters"].items():
            rates_out: Dict[str, Dict[str, Any]] = {}
            for mcode, minfo in cdata["machine_hour_rates"].items():
                power_kw, energy_share = _MACHINE_ENERGY_PROFILE.get(mcode, (30.0, 0.22))
                rates_out[mcode] = {
                    "name": minfo["name"],
                    "rate_inr": float(minfo["mhr_inr"]),
                    "mhr_inr": float(minfo["mhr_inr"]),
                    "unit": "hr",
                    "category": minfo["process"],
                    "tonnage": int(minfo.get("tonnage", 0)),
                    "power_kw": power_kw,
                    "energy_share_pct": round(energy_share * 100.0, 1),
                }
            clusters_out[cid] = {
                "id": cdata["id"],
                "name": cdata["name"],
                "division": cdata["division"],
                "labor_rate_inr_hr": float(cdata["labor_rate_inr_hr"]),
                "skilled_tech_rate_inr_hr": float(cdata["skilled_tech_rate_inr_hr"]),
                "power_tariff_inr_kwh": float(cdata["power_tariff_inr_kwh"]),
                "factory_overhead_pct": float(cdata["factory_overhead_pct"]),
                "sga_pct": float(cdata["sga_pct"]),
                "target_supplier_margin_pct": float(cdata["target_supplier_margin_pct"]),
                "default_oee_pct": float(cdata["default_oee_pct"]),
                "logistics_per_kg_inr": float(cdata["logistics_per_kg_inr"]),
                "rates": rates_out,
            }

        indices_out: Dict[str, Dict[str, Any]] = {}
        for mcode, mat in DEFAULT_COMPANY_DNA["materials"].items():
            indices_out[mcode] = {
                "code": mat["code"],
                "name": mat["name"],
                "rate_inr": float(mat["rate_inr_kg"]),
                "unit": "kg",
                "scrap_recovery_pct": float(mat["scrap_recovery_pct"]),
                "density_g_cm3": float(mat["density_g_cm3"]),
                "index_source": mat["index_source"],
            }

        return {
            "organization": DEFAULT_COMPANY_DNA["organization"],
            "pack_id": "auto",
            "currency": "INR",
            "version": "2026.12-Q4-PWR",
            "clusters": clusters_out,
            "indices": indices_out,
            "commercial_guardrails": dict(DEFAULT_COMPANY_DNA["commercial_guardrails"]),
        }

    def get_samples(self) -> List[Dict[str, Any]]:
        normalized_samples: List[Dict[str, Any]] = []
        for p in SAMPLE_PARTS:
            seed = p["baseline_seed"]
            line_items = [
                {
                    "code": op["op_no"],
                    "name": op["name"],
                    "rate_code": op["machine_code"],
                    "qty": float(op["cycle_time_sec"]),
                    "unit": "sec",
                    "factor": float(op.get("cavities", 1)),
                    "operators": float(op.get("operators", 1.0)),
                    "setup_time_min": float(op.get("setup_time_min", 45.0)),
                    "rationale": op.get("rationale", ""),
                }
                for op in seed.get("operations", [])
            ]
            sub_items = [
                {
                    "name": b["name"],
                    "qty": float(b["qty"]),
                    "unit": "kg" if b["qty"] < 1.0 else "nos",
                    "unit_cost_inr": float(b["unit_cost_inr"]),
                    "kind": "bop",
                }
                for b in seed.get("bought_out_components", [])
            ]
            vendor_quotes = []
            for q in p.get("supplier_quotes", []):
                q_total = float(q["quoted_total_inr"])
                q_b1 = float(q["material_and_bop_inr"])
                q_b2 = float(q["conversion_and_oh_inr"])
                q_b3 = float(q["tooling_amort_inr"])
                q_b4 = float(q["commercial_margin_pkg_inr"])
                # Calibrate Minda L1 harness quote to +3.7% above power-adjusted Chennai ZBC
                if p["id"] == "xuv700-adas-harness" and q["supplier_id"] == "SUP-12":
                    q_b1, q_b2, q_b3, q_b4 = 992.0, 222.0, 5.0, 137.0
                    q_total = 1356.0
                vendor_quotes.append({
                    "vendor_id": q["supplier_id"],
                    "vendor_name": q["supplier_name"],
                    "location": q["location"],
                    "lead_time_label": f"{q['lead_time_weeks']} Weeks",
                    "quoted_unit_value": q_total,
                    "b1": q_b1,
                    "b2": q_b2,
                    "b3": q_b3,
                    "b4": q_b4,
                    "vendor_notes": q["supplier_notes"],
                })
            normalized_samples.append({
                "id": p["id"],
                "doc_code": p["part_number"],
                "title": p["part_name"],
                "program": p["vehicle_program"],
                "division": p["division"],
                "category": p["commodity"],
                "cluster_id": p["cluster_id"],
                "primary_index_code": p["material_code"],
                "scale_value": int(p["annual_volume"]),
                "scale_label": f"{int(p['annual_volume']):,} pcs/yr ({p['program_years']} yrs)",
                "rfq_id": p["rfq_id"],
                "revision": p["drawing_revision"],
                "blueprint_style": p["blueprint_style"],
                "target_weight_kg": float(p["target_weight_kg"]),
                "summary": p["drawing_summary"],
                "baseline_params": {
                    "cluster_id": p["cluster_id"],
                    "material_code": p["material_code"],
                    "net_weight_kg": float(seed["net_weight_kg"]),
                    "scrap_pct": float(seed["scrap_pct"]),
                    "tooling_cost_inr": float(seed["tooling_cost_inr"]),
                    "annual_volume": int(p["annual_volume"]),
                    "program_years": int(p["program_years"]),
                    "batch_size": int(p["batch_size"]),
                    "rejection_pct": float(seed["rejection_pct"]),
                    "line_items": line_items,
                    "sub_items": sub_items,
                },
                "vendor_quotes": vendor_quotes,
            })
        return normalized_samples

    def calculate_should_cost(
        self,
        dna: Dict[str, Any],
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        clusters = dna["clusters"]
        cluster_id = params.get("cluster_id") or self.default_cluster_id
        cluster = clusters.get(cluster_id) or clusters[self.default_cluster_id]

        # Support both VerticalPack `indices` and legacy `materials` keys gracefully
        indices = dna.get("indices") or dna.get("materials", {})
        material_code = params.get("material_code") or params.get("primary_index_code") or "ADC12"
        mat = indices.get(material_code) or indices.get("ADC12") or next(iter(indices.values()))
        guardrails = dna.get("commercial_guardrails", {})

        base_mat_rate = float(mat.get("rate_inr", mat.get("rate_inr_kg", 268.0)))
        mat_rate = (
            float(params["material_rate_override"])
            if params.get("material_rate_override") is not None
            else base_mat_rate
        )
        scrap_recovery = float(mat.get("scrap_recovery_pct", 50.0)) / 100.0

        oee = (
            float(params["oee_pct_override"])
            if params.get("oee_pct_override") is not None
            else float(cluster.get("default_oee_pct", 85.0))
        ) / 100.0
        oee = max(0.35, min(0.99, oee))

        net_weight_kg = max(0.01, float(params.get("net_weight_kg", 1.5)))
        scrap_pct = max(0.0, min(80.0, float(params.get("scrap_pct", 12.0))))
        annual_volume = max(1, int(float(params.get("annual_volume", 60000))))
        program_years = max(1, int(float(params.get("program_years", guardrails.get("default_program_life_years", 5)))))
        batch_size = max(1, int(float(params.get("batch_size", guardrails.get("default_batch_size", 2500)))))
        rejection_pct = max(0.0, float(params.get("rejection_pct", 1.5)))
        tooling_cost_inr = max(0.0, float(params.get("tooling_cost_inr", 0.0)))

        # 1. Raw Material Cost (Gross - Scrap Recovery Credit)
        scrap_frac = scrap_pct / 100.0
        gross_weight_kg = net_weight_kg / max(0.2, 1.0 - scrap_frac)
        scrap_weight_kg = max(0.0, gross_weight_kg - net_weight_kg)
        gross_material_cost = gross_weight_kg * mat_rate
        scrap_credit = scrap_weight_kg * mat_rate * scrap_recovery
        net_material_cost = max(0.0, gross_material_cost - scrap_credit)

        # 2. Bought-Out Child Parts (sub_items or legacy bought_out_components)
        raw_subs = params.get("sub_items")
        if raw_subs is None:
            raw_subs = params.get("bought_out_components", [])
        sub_items_out = []
        bop_total = 0.0
        for s in raw_subs:
            sqty = float(s.get("qty", 1.0))
            suc = float(s.get("unit_cost_inr", 0.0))
            stot = round(sqty * suc, 2)
            bop_total += stot
            sub_items_out.append({
                "name": s.get("name", "Bought-Out Part"),
                "qty": sqty,
                "unit": s.get("unit", "nos"),
                "unit_cost_inr": suc,
                "total_inr": stot,
                "kind": s.get("kind", "bop"),
            })

        # 3. Operation-by-Operation Conversion Cost with DYNAMIC power_tariff_inr_kwh scaling!
        power_tariff = (
            float(params["power_tariff_inr_kwh"])
            if params.get("power_tariff_inr_kwh") is not None
            else float(cluster.get("power_tariff_inr_kwh", _REFERENCE_POWER_TARIFF_INR_KWH))
        )
        power_ratio = power_tariff / _REFERENCE_POWER_TARIFF_INR_KWH

        rate_table = cluster.get("rates") or cluster.get("machine_hour_rates", {})
        labor_rate = float(cluster.get("labor_rate_inr_hr", 280.0))

        raw_ops = params.get("line_items")
        if raw_ops is None:
            raw_ops = params.get("operations", [])

        line_items_out = []
        conversion_total = 0.0
        total_power_cost_pc = 0.0
        total_cycle_sec = 0.0

        for idx, op in enumerate(raw_ops):
            m_code = op.get("rate_code") or op.get("machine_code") or "CNC_VMC_3AXIS"
            m_info = rate_table.get(m_code) or {
                "name": op.get("name", m_code),
                "rate_inr": float(op.get("rate_override", op.get("mhr_override", 1200.0))),
                "unit": "hr",
                "category": "General",
                "energy_share_pct": 22.0,
            }
            base_mhr = (
                float(op["rate_override"])
                if op.get("rate_override") is not None
                else float(op["mhr_override"])
                if op.get("mhr_override") is not None
                else float(m_info.get("rate_inr", m_info.get("mhr_inr", 1200.0)))
            )

            default_kw, default_share = _MACHINE_ENERGY_PROFILE.get(m_code, (30.0, 0.22))
            energy_share = float(m_info.get("energy_share_pct", default_share * 100.0)) / 100.0
            # Dynamic power-tariff linkage: ~22% energy component of MHR scales with (power_tariff / 9.6)
            power_mult = (1.0 - energy_share) + energy_share * power_ratio
            eff_mhr = round(base_mhr * power_mult, 2)

            cycle_sec = max(1.0, float(op.get("qty", op.get("cycle_time_sec", 30.0))))
            cavities = max(1.0, float(op.get("factor", op.get("cavities", 1.0))))
            operators = max(0.0, float(op.get("operators", 1.0)))
            setup_min = max(0.0, float(op.get("setup_time_min", 45.0)))

            eff_cycle_hr = (cycle_sec / 3600.0) / (cavities * oee)
            machine_cost = eff_cycle_hr * eff_mhr
            labor_cost = eff_cycle_hr * (operators * labor_rate)
            setup_cost = ((setup_min / 60.0) * (eff_mhr + operators * labor_rate)) / max(1, batch_size)
            op_total = round(machine_cost + labor_cost + setup_cost, 2)
            conversion_total += op_total
            total_cycle_sec += cycle_sec / cavities
            total_power_cost_pc += eff_cycle_hr * (base_mhr * energy_share * power_ratio)

            line_items_out.append({
                "code": op.get("code", op.get("op_no", f"OP{(idx + 1) * 10}")),
                "name": op.get("name", m_info["name"]),
                "rationale": op.get("rationale", ""),
                "rate_code": m_code,
                "rate_name": m_info["name"],
                "qty": round(cycle_sec, 1),
                "unit": "sec",
                "rate_inr": eff_mhr,
                "factor": round(cavities, 1),
                "factor_label": "Cav",
                "operators": operators,
                "setup_time_min": round(setup_min, 1),
                "total_inr": op_total,
                "unit_impact": op_total,
                "editable_fields": ["rate_code", "qty", "factor"],
            })

        # 4. Quality Rejection, Tooling Amortization, Packaging & Logistics
        direct_mfg_cost = net_material_cost + bop_total + conversion_total
        rej_cost = direct_mfg_cost * (rejection_pct / 100.0)
        lifetime_volume = max(1, annual_volume * program_years)
        tooling_per_part = tooling_cost_inr / lifetime_volume
        packaging_cost = direct_mfg_cost * (float(guardrails.get("packaging_pct_of_mfg", 1.6)) / 100.0)
        logistics_cost = max(4.0, net_weight_kg * float(cluster.get("logistics_per_kg_inr", 4.8)))

        # 5. Factory Overhead, SG&A, and Target Supplier Margin
        oh_pct = (
            float(params["overhead_pct_override"])
            if params.get("overhead_pct_override") is not None
            else float(cluster.get("factory_overhead_pct", 13.0))
        )
        sga_pct = (
            float(params["sga_pct_override"])
            if params.get("sga_pct_override") is not None
            else float(cluster.get("sga_pct", 6.2))
        )
        margin_pct = (
            float(params["margin_pct_override"])
            if params.get("margin_pct_override") is not None
            else float(cluster.get("target_supplier_margin_pct", 9.0))
        )

        overhead_cost = (conversion_total + rej_cost) * (oh_pct / 100.0)
        total_mfg_cost = direct_mfg_cost + rej_cost + overhead_cost + tooling_per_part + packaging_cost + logistics_cost
        sga_cost = total_mfg_cost * (sga_pct / 100.0)
        subtotal_before_margin = total_mfg_cost + sga_cost
        margin_cost = subtotal_before_margin * (margin_pct / 100.0)

        # Standardized 4 forensic buckets matching Auto ZBC
        b1_pc = round(net_material_cost + bop_total, 2)
        b2_pc = round(conversion_total + rej_cost + overhead_cost, 2)
        b3_pc = round(tooling_per_part, 2)
        b4_pc = round(packaging_cost + logistics_cost + sga_cost + margin_cost, 2)
        unit_sc_pc = round(b1_pc + b2_pc + b3_pc + b4_pc, 2)

        annual_spend_inr = unit_sc_pc * annual_volume
        total_annual_cr = round(annual_spend_inr / 1e7, 2)
        lifetime_spend_cr = round((annual_spend_inr * program_years) / 1e7, 2)

        # Deterministic Audit Checks
        power_delta_pct = round((power_ratio - 1.0) * 100.0, 1)
        audit_checks = [
            {
                "title": "Dynamic Industrial Power Tariff -> MHR Energy Scaling",
                "status": "PASS" if abs(power_delta_pct) <= 15.0 else "WARN",
                "detail": (
                    f"Cluster power tariff ₹{power_tariff:.2f}/kWh ({power_delta_pct:+.1f}% vs. ₹9.60/kWh ref) "
                    f"dynamically adjusts machine energy share (~22% of MHR), contributing ₹{total_power_cost_pc:.2f}/pc."
                ),
                "impact_text": f"₹{power_tariff:.1f}/kWh",
            },
            {
                "title": "Raw Material Scrap & Buyback Recovery Credit Audit",
                "status": "PASS" if scrap_pct <= 22.0 else "WARN",
                "detail": (
                    f"Gross weight {gross_weight_kg:.3f} kg -> Net {net_weight_kg:.3f} kg ({scrap_pct:.1f}% scrap); "
                    f"{scrap_recovery*100:.0f}% buyback recovers -₹{scrap_credit:.2f}/pc on {material_code}."
                ),
                "impact_text": f"-₹{scrap_credit:.2f}/pc",
            },
            {
                "title": "Tooling Amortization & Plant OEE Benchmark",
                "status": "PASS" if oee >= 0.80 else "WARN",
                "detail": (
                    f"Tooling ₹{tooling_cost_inr/1e5:.1f}L amortized over {lifetime_volume:,} lifetime pcs ({program_years} yrs) "
                    f"= ₹{tooling_per_part:.2f}/pc at {oee*100:.0f}% plant OEE."
                ),
                "impact_text": f"₹{tooling_per_part:.2f}/pc",
            },
        ]

        detailed_buckets = [
            {"key": "mat", "name": "Net Raw Material", "value": round(net_material_cost, 2), "color": "#38BDF8"},
            {"key": "bop", "name": "Bought-Out Parts", "value": round(bop_total, 2), "color": "#818CF8"},
            {"key": "conv", "name": "Machine & Labor Conv", "value": round(conversion_total, 2), "color": "#F59E0B"},
            {"key": "oh_rej", "name": "Factory OH & Rej", "value": round(overhead_cost + rej_cost, 2), "color": "#FB923C"},
            {"key": "tool", "name": "Tooling Amort", "value": b3_pc, "color": "#A78BFA"},
            {"key": "comm", "name": "SG&A, Pkg & Margin", "value": b4_pc, "color": "#10B981"},
        ]

        return {
            "pack_id": self.pack_id,
            "cluster_id": cluster["id"],
            "cluster_name": cluster["name"],
            "material_code": mat["code"],
            "material_name": mat["name"],
            "unit_should_cost": unit_sc_pc,
            "unit_symbol": "₹/pc",
            "unit_decimals": 2,
            "total_package_should_cost_inr": round(annual_spend_inr, 2),
            "total_package_cr": total_annual_cr,
            "scale_value": annual_volume,
            "scale_label": f"{annual_volume:,} pcs/yr ({program_years} yrs)",
            "annual_savings_multiplier_cr": annual_volume / 1e7,
            "lifecycle_years": program_years,
            "compare_buckets": {"b1": b1_pc, "b2": b2_pc, "b3": b3_pc, "b4": b4_pc},
            "detailed_buckets": [d for d in detailed_buckets if d["value"] != 0],
            "line_items": line_items_out,
            "sub_items": sub_items_out,
            "audit_checks": audit_checks,
            "assumptions": {
                "material_code": mat["code"],
                "material_rate_inr_kg": round(mat_rate, 2),
                "net_weight_kg": round(net_weight_kg, 3),
                "gross_weight_kg": round(gross_weight_kg, 3),
                "scrap_weight_kg": round(scrap_weight_kg, 3),
                "scrap_pct": round(scrap_pct, 1),
                "scrap_recovery_pct": round(scrap_recovery * 100.0, 1),
                "oee_pct": round(oee * 100.0, 1),
                "annual_volume": annual_volume,
                "program_years": program_years,
                "lifetime_volume": lifetime_volume,
                "batch_size": batch_size,
                "tooling_cost_inr": round(tooling_cost_inr, 2),
                "rejection_pct": round(rejection_pct, 2),
                "overhead_pct": round(oh_pct, 2),
                "sga_pct": round(sga_pct, 2),
                "margin_pct": round(margin_pct, 2),
                "labor_rate_inr_hr": round(labor_rate, 2),
                "power_tariff_inr_kwh": round(power_tariff, 2),
                "total_cycle_sec": round(total_cycle_sec, 1),
            },
            "summary_tiles": [
                {"label": f"{program_years}-Yr Program Spend", "value": f"₹{lifetime_spend_cr:.2f} Cr", "tone": "sky"},
                {"label": "Scrap Recovery Credit", "value": f"-₹{scrap_credit:.2f}/pc", "tone": "emerald"},
                {"label": "Power Energy Share", "value": f"₹{total_power_cost_pc:.2f}/pc (@ ₹{power_tariff:.1f}/kWh)", "tone": "amber"},
            ],
        }

    # ------------------------------------------------------------------
    # Gemini 4 Hydrogen Prompt Specializations for PRAMAN-AUTO
    # ------------------------------------------------------------------

    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        idx_list = ", ".join(
            f"{c} ({v['name']}, ₹{v['rate_inr']}/kg, {v.get('scrap_recovery_pct', 50)}% scrap credit)"
            for c, v in dna["indices"].items()
        )
        return f"""You are Agent 1 (Chief Manufacturing & GD&T Blueprint Extraction Specialist) inside PRAMAN-AUTO for Mahindra Auto, Farm & Born Electric (INGLO).
Inspect the attached 2D ISO engineering CAD drawing, GD&T callout sheet, wiring formboard, or EV busbar schematic carefully.
Extract EVERY visible specification: part number, material grade (ADC12, 42CrMo4, HSLA 340, ETP Copper, PPS-GF40), net mass (kg), overall dimensions (mm), critical bore tolerances & surface roughness (Ra), heat treatment / coating / Hi-Pot HV dielectric tests, weld counts, connector kits, and NDT requirements.
Map the primary raw material to the closest DNA Vault code from: {idx_list}.
Also flag 2-4 cost-driving GD&T over-specifications, tonnage traps, or supplier scrap/cycle-time padding risks.
{f'Component Context Hint: {context_hint}' if context_hint else ''}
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
            f"- {code}: {info['name']} (₹{info['rate_inr']}/hr, {info['category']}, {info.get('tonnage', 0)}T)"
            for code, info in cluster["rates"].items()
        )
        return f"""You are Agent 2 (Zero-Based Manufacturing Process & Routing Architect) inside PRAMAN-AUTO for Mahindra Auto & EV.
Design the optimal, lean step-by-step manufacturing routing (OP10, OP20, OP30...) for our deterministic Python ZBC engine to calculate exact ₹/pc should-cost.

EXTRACTED ENGINEERING DRAWING PROFILE:
{json.dumps(extraction, indent=2)}

TARGET PLANT CLUSTER: {cluster['name']} (Labor ₹{cluster['labor_rate_inr_hr']}/hr, Power ₹{cluster['power_tariff_inr_kwh']}/kWh, OEE {cluster['default_oee_pct']}%, Margin {cluster['target_supplier_margin_pct']}%)

AVAILABLE MAHINDRA DNA MACHINE CODES (USE ONLY THESE EXACT rate_code KEYS):
{rates_str}

RULES:
1. Map every operation (OP10, OP20...) to an exact machine rate_code above, with qty = cycle_time_sec and factor = cavities.
2. Set primary_override_pct to a realistic net-to-gross process scrap percentage (6% to 22%).
3. Set secondary_capex_or_allowance_inr to realistic progressive die / HPDC die / overmold tooling cost in INR.
4. Include bought-out child parts (connectors, inserts, coatings, PPS resin shots) in sub_items.
5. Keep parameters grounded in the baseline hint: {json.dumps(params_hint)}
Return strictly valid JSON matching the requested schema."""

    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        return f"""You are Agent 3 & 4 (Mahindra Strategic Sourcing ZBC Forensics & VA/VE Negotiation Strategist) inside PRAMAN-AUTO.
Analyze the deterministic ₹/pc Should-Cost and Tier-1 Supplier Quotes below.

COMPONENT CONTEXT: {json.dumps(item_meta, indent=2)}
BLUEPRINT EXTRACTION: {json.dumps(extraction, indent=2)}
DETERMINISTIC ZBC SHOULD-COST: {json.dumps(should_cost, indent=2)}
SUPPLIER VARIANCE FORENSICS: {json.dumps(quote_analysis, indent=2)}

REQUIREMENTS:
1. Expose exact ₹/pc, annual ₹ Cr, and 5-year lifecycle ₹ Cr padding per Tier-1 supplier (oversized press tonnage, inflated cycle times, uncredited runner/flash scrap, accelerated 3-year tooling amortization, inflated SG&A/margin).
2. Propose a sharp target_negotiated_unit_value (within ±3% of ₹/pc ZBC).
3. Generate 3-4 high-impact VA/VE & Localization ideas (e.g. dual-cavity rotary overmolding, 850T vs 1200T right-sizing, localized connectors, tolerance relaxation) with realistic ₹/pc and ₹ Cr/yr savings.
4. Draft a crisp, quantitative Mahindra Strategic Sourcing ZBC Counter-Offer email to the lead supplier.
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
        fallback_code = "CNC_VMC_3AXIS" if "CNC_VMC_3AXIS" in valid_codes else next(iter(valid_codes))

        line_items = []
        for idx, li in enumerate(routing.get("line_items", [])):
            r_code = li.get("rate_code") if li.get("rate_code") in valid_codes else fallback_code
            line_items.append({
                "code": li.get("code", f"OP{(idx + 1) * 10}"),
                "name": li.get("name", cluster["rates"][r_code]["name"]),
                "rate_code": r_code,
                "qty": max(2.0, float(li.get("qty", 35.0))),
                "unit": "sec",
                "factor": max(1.0, float(li.get("factor", 1.0))),
                "operators": max(0.25, min(3.0, float(li.get("secondary_param", 1.0)))),
                "setup_time_min": 45.0,
                "rationale": li.get("rationale", ""),
            })

        merged = dict(base_params)
        merged["cluster_id"] = cluster_id
        rec_mat = extraction.get("recommended_dna_code")
        if rec_mat and rec_mat in dna.get("indices", {}):
            merged["material_code"] = rec_mat
        elif not merged.get("material_code"):
            merged["material_code"] = "ADC12"

        if not merged.get("net_weight_kg"):
            q = float(extraction.get("primary_quantity_value") or 1.8)
            merged["net_weight_kg"] = q if 0.05 <= q <= 80.0 else 1.8

        merged["scrap_pct"] = max(2.0, min(35.0, float(routing.get("primary_override_pct", merged.get("scrap_pct", 12.0)))))
        if routing.get("secondary_capex_or_allowance_inr", 0) > 100000:
            merged["tooling_cost_inr"] = float(routing["secondary_capex_or_allowance_inr"])
        merged["rejection_pct"] = max(0.5, min(6.0, float(routing.get("risk_or_rejection_pct", merged.get("rejection_pct", 1.5)))))
        merged.setdefault("annual_volume", 72000)
        merged.setdefault("program_years", 5)
        merged.setdefault("batch_size", 3000)

        if line_items:
            merged["line_items"] = line_items
        if routing.get("sub_items"):
            merged["sub_items"] = [
                {
                    "name": s["name"],
                    "qty": s["qty"],
                    "unit": "nos",
                    "unit_cost_inr": s["unit_cost_inr"],
                    "kind": "bop",
                }
                for s in routing["sub_items"]
            ]
        return merged

    # ------------------------------------------------------------------
    # Reuse Existing High-Res Auto/EV CAD Blueprints via blueprint_generator
    # ------------------------------------------------------------------

    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        # Preserve existing crisp CAD blueprint PNGs if already rendered
        if out_path.exists() and out_path.stat().st_size > 1000:
            return

        # Reconstruct legacy part shape expected by blueprint_generator.py
        legacy_part = {
            "id": sample["id"],
            "part_number": sample.get("doc_code", sample["id"].upper()),
            "part_name": sample.get("title", "Mahindra Component"),
            "vehicle_program": sample.get("program", "Mahindra Auto & EV"),
            "commodity": sample.get("category", "Automotive Component"),
            "material_code": sample.get("primary_index_code", "ADC12"),
            "target_weight_kg": sample.get("target_weight_kg", sample.get("baseline_params", {}).get("net_weight_kg", 1.5)),
            "rfq_id": sample.get("rfq_id", "RFQ-MM-2026"),
            "annual_volume": int(sample.get("scale_value", 60000)),
            "drawing_revision": sample.get("revision", "REV 01"),
            "blueprint_style": sample.get("blueprint_style", "casting_knuckle"),
        }
        generated_path = generate_blueprint_for_part(legacy_part)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if generated_path.resolve() != out_path.resolve():
            shutil.copyfile(generated_path, out_path)
