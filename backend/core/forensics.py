"""
PRAMAN-CORE Deterministic Variance Forensics Engine.
Normalizes multi-vendor bids, contractor BOQ quotes, EPC proposals, warranty/insurance claims,
or transporter RFP bids against any VerticalPack's deterministic Should-Cost output.
Zero LLM arithmetic — 100% auditable INR math.
"""
from __future__ import annotations

from typing import Any, Dict, List


def analyze_quotes(
    should_cost: Dict[str, Any],
    quotes: List[Dict[str, Any]],
    bucket_labels: Dict[str, str],
) -> Dict[str, Any]:
    sc_unit = float(should_cost["unit_should_cost"])
    cb = should_cost["compare_buckets"]
    sc_b1 = float(cb.get("b1", 0.0))
    sc_b2 = float(cb.get("b2", 0.0))
    sc_b3 = float(cb.get("b3", 0.0))
    sc_b4 = float(cb.get("b4", 0.0))

    mult_cr = float(should_cost.get("annual_savings_multiplier_cr", 0.0))
    lifecycle_yrs = int(should_cost.get("lifecycle_years", 1))
    unit_symbol = should_cost.get("unit_symbol", "₹")
    unit_decimals = int(should_cost.get("unit_decimals", 2))

    normalized = []
    for q in quotes:
        # Support both unified (b1..b4 / quoted_unit_value / vendor_name) and legacy auto fields
        q_b1 = float(q.get("b1", q.get("material_and_bop_inr", 0.0)))
        q_b2 = float(q.get("b2", q.get("conversion_and_oh_inr", 0.0)))
        q_b3 = float(q.get("b3", q.get("tooling_amort_inr", 0.0)))
        q_b4 = float(q.get("b4", q.get("commercial_margin_pkg_inr", 0.0)))
        q_total = float(
            q.get(
                "quoted_unit_value",
                q.get("quoted_total_inr", round(q_b1 + q_b2 + q_b3 + q_b4, unit_decimals)),
            )
        )
        vendor_name = q.get("vendor_name", q.get("supplier_name", "Vendor"))
        vendor_id = q.get("vendor_id", q.get("supplier_id", "VND"))
        lead_label = q.get(
            "lead_time_label",
            f"{q['lead_time_weeks']} wks" if "lead_time_weeks" in q else "Standard",
        )
        vendor_notes = q.get("vendor_notes", q.get("supplier_notes", ""))

        var_total = round(q_total - sc_unit, unit_decimals)
        var_pct = round((var_total / max(0.0001, sc_unit)) * 100.0, 1)
        var_b1 = round(q_b1 - sc_b1, unit_decimals)
        var_b2 = round(q_b2 - sc_b2, unit_decimals)
        var_b3 = round(q_b3 - sc_b3, unit_decimals)
        var_b4 = round(q_b4 - sc_b4, unit_decimals)

        annual_saving_cr = round(max(0.0, var_total * mult_cr), 2)
        lifecycle_saving_cr = round(annual_saving_cr * lifecycle_yrs, 2)

        drivers = [
            (bucket_labels.get("b1", "Bucket 1"), var_b1),
            (bucket_labels.get("b2", "Bucket 2"), var_b2),
            (bucket_labels.get("b3", "Bucket 3"), var_b3),
            (bucket_labels.get("b4", "Bucket 4"), var_b4),
        ]
        top_driver = max(drivers, key=lambda x: x[1])

        status = "ON_TARGET"
        if var_pct > 15.0:
            status = "HIGH_OVERQUOTE"
        elif var_pct > 5.0:
            status = "NEGOTIATE"
        elif var_pct < -6.0:
            status = "SUSPICIOUSLY_LOW_RISK"

        normalized.append({
            "vendor_id": vendor_id,
            "vendor_name": vendor_name,
            "location": q.get("location", "India"),
            "lead_time_label": lead_label,
            "vendor_notes": vendor_notes,
            "quoted_unit_value": round(q_total, unit_decimals),
            "should_cost_unit_value": round(sc_unit, unit_decimals),
            "variance_unit": var_total,
            "variance_pct": var_pct,
            "status": status,
            "bucket_comparison": {
                "b1": {"label": bucket_labels.get("b1", "B1"), "quoted": round(q_b1, unit_decimals), "should_cost": round(sc_b1, unit_decimals), "variance": var_b1},
                "b2": {"label": bucket_labels.get("b2", "B2"), "quoted": round(q_b2, unit_decimals), "should_cost": round(sc_b2, unit_decimals), "variance": var_b2},
                "b3": {"label": bucket_labels.get("b3", "B3"), "quoted": round(q_b3, unit_decimals), "should_cost": round(sc_b3, unit_decimals), "variance": var_b3},
                "b4": {"label": bucket_labels.get("b4", "B4"), "quoted": round(q_b4, unit_decimals), "should_cost": round(sc_b4, unit_decimals), "variance": var_b4},
            },
            "top_variance_driver": top_driver[0],
            "top_variance_unit": top_driver[1],
            "annual_savings_cr": annual_saving_cr,
            "lifecycle_savings_cr": lifecycle_saving_cr,
            "flags": q.get("flags", []),
        })

    normalized.sort(key=lambda x: x["quoted_unit_value"])
    l1 = normalized[0] if normalized else None
    avg_quoted = (
        round(sum(x["quoted_unit_value"] for x in normalized) / len(normalized), unit_decimals)
        if normalized
        else sc_unit
    )
    avg_savings_cr = round(max(0.0, (avg_quoted - sc_unit) * mult_cr), 2)

    return {
        "unit_symbol": unit_symbol,
        "unit_decimals": unit_decimals,
        "should_cost_unit_value": round(sc_unit, unit_decimals),
        "target_band_low": round(sc_unit * 0.96, unit_decimals),
        "target_band_high": round(sc_unit * 1.04, unit_decimals),
        "l1_vendor": l1["vendor_name"] if l1 else None,
        "l1_quoted_value": l1["quoted_unit_value"] if l1 else None,
        "l1_variance_pct": l1["variance_pct"] if l1 else None,
        "l1_savings_cr": l1["annual_savings_cr"] if l1 else 0.0,
        "avg_quoted_value": avg_quoted,
        "avg_savings_cr": avg_savings_cr,
        "lifecycle_savings_cr": round(avg_savings_cr * lifecycle_yrs, 2),
        "lifecycle_years": lifecycle_yrs,
        "bucket_labels": bucket_labels,
        "quotes": normalized,
    }
