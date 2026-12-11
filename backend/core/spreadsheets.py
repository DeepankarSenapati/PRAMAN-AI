"""
PRAMAN-CORE Spreadsheet Engine — Real CSV & Excel (.xlsx) BOQ and DNA Rate-Card
Import + Export powered by openpyxl and Python stdlib csv.
Works uniformly across all PRAMAN-* vertical packs.
"""
from __future__ import annotations

import csv
import io
from typing import Any, Dict, List, Tuple

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

from core.base_pack import VerticalPack

HEADER_FILL = PatternFill(start_color="0E1525", end_color="0E1525", fill_type="solid")
ACCENT_FILL = PatternFill(start_color="E31837", end_color="E31837", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="0F172A")


def _style_header_row(ws, row_idx: int, col_count: int):
    for c in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center")


def _autofit(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val = str(cell.value or "")
            if len(val) > max_len:
                max_len = len(val)
        ws.column_dimensions[col_letter].width = min(52, max(12, max_len + 3))


# ---------------------------------------------------------------------------
# 1. DNA Rate-Card Export (XLSX & CSV)
# ---------------------------------------------------------------------------

def export_dna_to_xlsx(pack: VerticalPack, dna: Dict[str, Any]) -> bytes:
    wb = openpyxl.Workbook()

    # Sheet 1: Commodity / Material Indices
    ws_idx = wb.active
    ws_idx.title = "Indices"
    ws_idx.append(["index_code", "name", "rate_inr", "unit", "extra_pct", "index_source"])
    _style_header_row(ws_idx, 1, 6)
    for code, info in dna.get("indices", {}).items():
        extra = info.get("sop_wastage_cap_pct", info.get("scrap_recovery_pct", 0.0))
        ws_idx.append([
            code,
            info.get("name", code),
            float(info.get("rate_inr", 0.0)),
            info.get("unit", "unit"),
            float(extra or 0.0),
            info.get("index_source", ""),
        ])
    _autofit(ws_idx)

    # Sheet 2: Cluster Execution Rates
    ws_rates = wb.create_sheet("Cluster_Rates")
    ws_rates.append(["cluster_id", "cluster_name", "rate_code", "rate_name", "rate_inr", "unit", "category"])
    _style_header_row(ws_rates, 1, 7)
    for cid, cluster in dna.get("clusters", {}).items():
        for rcode, rinfo in cluster.get("rates", {}).items():
            ws_rates.append([
                cid,
                cluster.get("name", cid),
                rcode,
                rinfo.get("name", rcode),
                float(rinfo.get("rate_inr", 0.0)),
                rinfo.get("unit", "unit"),
                rinfo.get("category", "General"),
            ])
    _autofit(ws_rates)

    # Sheet 3: Cluster Overheads & Parameters
    ws_cl = wb.create_sheet("Cluster_Parameters")
    ws_cl.append(["cluster_id", "cluster_name", "parameter_key", "value"])
    _style_header_row(ws_cl, 1, 4)
    for cid, cluster in dna.get("clusters", {}).items():
        for k, v in cluster.items():
            if isinstance(v, (int, float)):
                ws_cl.append([cid, cluster.get("name", cid), k, float(v)])
    _autofit(ws_cl)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_dna_to_csv(pack: VerticalPack, dna: Dict[str, Any]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["section", "cluster_id", "code", "name", "rate_inr", "unit", "extra_pct"])
    for code, info in dna.get("indices", {}).items():
        extra = info.get("sop_wastage_cap_pct", info.get("scrap_recovery_pct", 0.0))
        writer.writerow(["INDEX", "", code, info.get("name", code), info.get("rate_inr", 0.0), info.get("unit", ""), extra])
    for cid, cluster in dna.get("clusters", {}).items():
        for rcode, rinfo in cluster.get("rates", {}).items():
            writer.writerow(["RATE", cid, rcode, rinfo.get("name", rcode), rinfo.get("rate_inr", 0.0), rinfo.get("unit", ""), ""])
    return buf.getvalue().encode("utf-8")


# ---------------------------------------------------------------------------
# 2. DNA Rate-Card Import (XLSX or CSV)
# ---------------------------------------------------------------------------

def import_dna_from_bytes(
    dna: Dict[str, Any],
    file_bytes: bytes,
    filename: str,
) -> Tuple[Dict[str, Any], Dict[str, int]]:
    updated = {
        **dna,
        "indices": {k: dict(v) for k, v in dna.get("indices", {}).items()},
        "clusters": {
            cid: {
                **c,
                "rates": {rk: dict(rv) for rk, rv in c.get("rates", {}).items()},
            }
            for cid, c in dna.get("clusters", {}).items()
        },
    }
    stats = {"indices_updated": 0, "rates_updated": 0, "params_updated": 0}
    lower = filename.lower()

    if lower.endswith(".xlsx") or lower.endswith(".xlsm"):
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        if "Indices" in wb.sheetnames:
            ws = wb["Indices"]
            rows = list(ws.iter_rows(values_only=True))
            for row in rows[1:]:
                if not row or not row[0]:
                    continue
                code = str(row[0]).strip()
                if code in updated["indices"] and row[2] is not None:
                    updated["indices"][code]["rate_inr"] = float(row[2])
                    if len(row) > 4 and row[4] is not None:
                        if "sop_wastage_cap_pct" in updated["indices"][code]:
                            updated["indices"][code]["sop_wastage_cap_pct"] = float(row[4])
                        elif "scrap_recovery_pct" in updated["indices"][code]:
                            updated["indices"][code]["scrap_recovery_pct"] = float(row[4])
                    stats["indices_updated"] += 1

        if "Cluster_Rates" in wb.sheetnames:
            ws = wb["Cluster_Rates"]
            rows = list(ws.iter_rows(values_only=True))
            for row in rows[1:]:
                if not row or len(row) < 5 or not row[0] or not row[2]:
                    continue
                cid = str(row[0]).strip()
                rcode = str(row[2]).strip()
                if cid in updated["clusters"] and rcode in updated["clusters"][cid]["rates"] and row[4] is not None:
                    updated["clusters"][cid]["rates"][rcode]["rate_inr"] = float(row[4])
                    stats["rates_updated"] += 1

        if "Cluster_Parameters" in wb.sheetnames:
            ws = wb["Cluster_Parameters"]
            rows = list(ws.iter_rows(values_only=True))
            for row in rows[1:]:
                if not row or len(row) < 4 or not row[0] or not row[2]:
                    continue
                cid = str(row[0]).strip()
                pkey = str(row[2]).strip()
                if cid in updated["clusters"] and pkey in updated["clusters"][cid] and row[3] is not None:
                    if isinstance(updated["clusters"][cid][pkey], (int, float)):
                        updated["clusters"][cid][pkey] = float(row[3])
                        stats["params_updated"] += 1
    else:
        text = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        for row in reader:
            sec = (row.get("section") or "").strip().upper()
            code = (row.get("code") or "").strip()
            rate_str = row.get("rate_inr")
            if not code or rate_str in (None, ""):
                continue
            rate_val = float(rate_str)
            if sec == "INDEX" and code in updated["indices"]:
                updated["indices"][code]["rate_inr"] = rate_val
                stats["indices_updated"] += 1
            elif sec == "RATE":
                cid = (row.get("cluster_id") or "").strip()
                if cid in updated["clusters"] and code in updated["clusters"][cid]["rates"]:
                    updated["clusters"][cid]["rates"][code]["rate_inr"] = rate_val
                    stats["rates_updated"] += 1

    return updated, stats


# ---------------------------------------------------------------------------
# 3. Deterministic BOQ / Should-Cost Audit Export (XLSX & CSV)
# ---------------------------------------------------------------------------

def export_audit_to_xlsx(
    pack: VerticalPack,
    title: str,
    should_cost: Dict[str, Any],
    quote_analysis: Dict[str, Any] | None = None,
) -> bytes:
    wb = openpyxl.Workbook()

    # Sheet 1: Executive Summary
    ws_sum = wb.active
    ws_sum.title = "Executive_Summary"
    ws_sum.append(["PRAMAN-AI SOVEREIGN COST AUDIT DOSSIER", pack.pack_code])
    ws_sum["A1"].font = Font(size=13, bold=True, color="FFFFFF")
    ws_sum["A1"].fill = ACCENT_FILL
    ws_sum["B1"].font = Font(size=13, bold=True, color="FFFFFF")
    ws_sum["B1"].fill = ACCENT_FILL
    ws_sum.append(["Vertical Plugin", f"{pack.pack_code} — {pack.name} ({pack.mahindra_entity})"])
    ws_sum.append(["Package / Asset", title])
    ws_sum.append(["Active Cluster / Region", should_cost.get("cluster_name", "")])
    ws_sum.append(["Deterministic Should-Cost", f"{should_cost['unit_should_cost']} {should_cost['unit_symbol']}"])
    ws_sum.append(["Total Package Should-Cost (₹ Cr)", should_cost.get("total_package_cr", 0.0)])
    ws_sum.append(["Project / Annual Scale", should_cost.get("scale_label", "")])
    if quote_analysis:
        ws_sum.append(["L1 Vendor / Claim", quote_analysis.get("l1_vendor", "")])
        ws_sum.append(["L1 Quoted Value", f"{quote_analysis.get('l1_quoted_value')} {should_cost['unit_symbol']} ({quote_analysis.get('l1_variance_pct')}%)"])
        ws_sum.append(["Avg Identified Savings (₹ Cr)", quote_analysis.get("avg_savings_cr", 0.0)])
    ws_sum.append([])
    ws_sum.append(["Deterministic Audit & SOP Checks", "Status", "Detail", "Impact"])
    _style_header_row(ws_sum, ws_sum.max_row, 4)
    for chk in should_cost.get("audit_checks", []):
        ws_sum.append([chk["title"], chk["status"], chk["detail"], chk.get("impact_text", "")])
    _autofit(ws_sum)

    # Sheet 2: Line-Item Cost Build-Up (BOQ / Routing)
    ws_boq = wb.create_sheet("Line_Item_BOQ")
    ws_boq.append(["code", "name", "rate_code", "rate_name", "qty", "unit", "rate_inr", "factor", "total_inr", "unit_impact", "rationale"])
    _style_header_row(ws_boq, 1, 11)
    for li in should_cost.get("line_items", []):
        ws_boq.append([
            li["code"],
            li["name"],
            li["rate_code"],
            li["rate_name"],
            li["qty"],
            li["unit"],
            li["rate_inr"],
            li["factor"],
            li["total_inr"],
            li["unit_impact"],
            li.get("rationale", ""),
        ])
    _autofit(ws_boq)

    # Sheet 3: Vendor Variance Forensics
    if quote_analysis and quote_analysis.get("quotes"):
        ws_q = wb.create_sheet("Vendor_Forensics")
        bl = pack.bucket_labels
        ws_q.append([
            "Vendor / Claim", "Location", "Quoted", "Should-Cost", "Variance", "Variance %", "Status",
            f"Var: {bl['b1']}", f"Var: {bl['b2']}", f"Var: {bl['b3']}", f"Var: {bl['b4']}",
            "Top Padding Driver", "Savings (₹ Cr)",
        ])
        _style_header_row(ws_q, 1, 13)
        for q in quote_analysis["quotes"]:
            bc = q["bucket_comparison"]
            ws_q.append([
                q["vendor_name"],
                q["location"],
                q["quoted_unit_value"],
                q["should_cost_unit_value"],
                q["variance_unit"],
                q["variance_pct"],
                q["status"],
                bc["b1"]["variance"],
                bc["b2"]["variance"],
                bc["b3"]["variance"],
                bc["b4"]["variance"],
                q["top_variance_driver"],
                q["annual_savings_cr"],
            ])
        _autofit(ws_q)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def export_audit_to_csv(should_cost: Dict[str, Any]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["code", "name", "rate_code", "qty", "unit", "rate_inr", "factor", "total_inr", "rationale"])
    for li in should_cost.get("line_items", []):
        writer.writerow([
            li["code"],
            li["name"],
            li["rate_code"],
            li["qty"],
            li["unit"],
            li["rate_inr"],
            li["factor"],
            li["total_inr"],
            li.get("rationale", ""),
        ])
    return buf.getvalue().encode("utf-8")


# ---------------------------------------------------------------------------
# 4. BOQ Line-Items Import (CSV or XLSX) into Workbench Simulator
# ---------------------------------------------------------------------------

def import_boq_line_items_from_bytes(
    pack: VerticalPack,
    dna: Dict[str, Any],
    cluster_id: str,
    file_bytes: bytes,
    filename: str,
) -> List[Dict[str, Any]]:
    cluster = dna["clusters"].get(cluster_id) or next(iter(dna["clusters"].values()))
    valid_rates = cluster.get("rates", {})
    fallback_code = next(iter(valid_rates.keys()))
    parsed_items: List[Dict[str, Any]] = []

    def _normalize_row(row_dict: Dict[str, Any], idx: int):
        lower_map = {str(k).strip().lower(): v for k, v in row_dict.items() if k is not None}
        name = str(lower_map.get("name") or lower_map.get("description") or lower_map.get("item") or "").strip()
        if not name:
            return
        r_code = str(lower_map.get("rate_code") or lower_map.get("machine_code") or fallback_code).strip()
        if r_code not in valid_rates:
            r_code = fallback_code
        qty_raw = lower_map.get("qty") or lower_map.get("quantity") or lower_map.get("cycle_time_sec") or 1
        factor_raw = lower_map.get("factor") or lower_map.get("cavities") or 1.0
        rate_override_raw = lower_map.get("rate_inr")
        item: Dict[str, Any] = {
            "code": str(lower_map.get("code") or f"IMP-{idx + 1:02d}").strip(),
            "name": name,
            "rate_code": r_code,
            "qty": max(0.1, float(qty_raw)),
            "unit": str(lower_map.get("unit") or valid_rates[r_code].get("unit", "unit")),
            "factor": max(0.1, float(factor_raw)),
            "rationale": str(lower_map.get("rationale") or "Imported from BOQ spreadsheet."),
        }
        if rate_override_raw not in (None, ""):
            try:
                rv = float(rate_override_raw)
                if rv > 0 and abs(rv - float(valid_rates[r_code]["rate_inr"])) > 0.01:
                    item["rate_override"] = rv
            except ValueError:
                pass
        parsed_items.append(item)

    if filename.lower().endswith(".xlsx") or filename.lower().endswith(".xlsm"):
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        ws = wb["Line_Item_BOQ"] if "Line_Item_BOQ" in wb.sheetnames else wb.active
        rows = list(ws.iter_rows(values_only=True))
        if rows:
            headers = [str(h or "").strip() for h in rows[0]]
            for idx, r in enumerate(rows[1:]):
                if not any(r):
                    continue
                _normalize_row(dict(zip(headers, r)), idx)
    else:
        text = file_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        for idx, r in enumerate(reader):
            _normalize_row(r, idx)

    return parsed_items
