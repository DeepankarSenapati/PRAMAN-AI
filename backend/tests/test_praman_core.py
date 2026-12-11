"""
Comprehensive automated verification suite for PRAMAN-AI v2.0 backend:
- 5 Vertical Plugin Auto-Discovery (BUILD, SOLAR, CLAIM, FREIGHT, AUTO)
- Deterministic Python Math & Dynamic Rate Dependencies
- Sovereign Local DNA Vault CRUD + CSV/Excel Import & Export
- BOQ Spreadsheet Import & Export
- External B2B Headless REST API v1 (/api/v1/*) & Tenant Key Isolation
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402

client = TestClient(app)
EXPECTED_PACKS = ["build", "solar", "claim", "freight", "auto"]


def test_health_and_five_plugins():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "online"
    assert body["mode"] == "LOCAL_SOVEREIGN"
    assert body["model"] == "gemini-4-hydrogen"
    assert body["cloud_storage_used"] is False
    assert body["pack_count"] == 5
    assert body["registered_packs"] == [
        "PRAMAN-BUILD",
        "PRAMAN-SOLAR",
        "PRAMAN-CLAIM",
        "PRAMAN-FREIGHT",
        "PRAMAN-AUTO",
    ]


def test_packs_catalog_and_plugin_sdk():
    r = client.get("/api/packs")
    assert r.status_code == 200
    body = r.json()
    ids = [p["id"] for p in body["packs"]]
    assert ids == EXPECTED_PACKS
    assert "skeleton_snippet" in body["plugin_sdk"]
    assert len(body["plugin_sdk"]["future_prospects_examples"]) >= 4


def test_cross_vertical_portfolio_summary():
    r = client.get("/api/portfolio/summary")
    assert r.status_code == 200
    body = r.json()
    assert body["total_packs"] == 5
    assert body["total_packages"] == 21
    assert body["grand_identified_savings_cr"] > 100.0
    assert len(body["by_pack"]) == 5
    for p in body["by_pack"]:
        assert p["savings_cr"] > 0


@pytest.mark.parametrize("pack_id", EXPECTED_PACKS)
def test_every_pack_samples_recalc_and_blueprints(pack_id: str):
    r = client.get(f"/api/packs/{pack_id}/samples")
    assert r.status_code == 200
    samples = r.json()["samples"]
    assert len(samples) >= 4

    for s in samples:
        assert s["preview_should_cost"] > 0
        assert s["preview_savings_cr"] > 0
        # Verify blueprint PNG is served
        bp = client.get(s["blueprint_url"])
        assert bp.status_code == 200
        assert bp.headers["content-type"] == "image/png"
        assert len(bp.content) > 20000

    # Verify instant deterministic recalculation on first sample
    first = samples[0]
    rec = client.post(
        f"/api/packs/{pack_id}/recalculate",
        json={"params": first["baseline_params"], "vendor_quotes": first["vendor_quotes"]},
    )
    assert rec.status_code == 200
    data = rec.json()
    assert data["should_cost"]["unit_should_cost"] > 0
    assert len(data["should_cost"]["line_items"]) >= 2
    assert len(data["should_cost"]["audit_checks"]) >= 2
    assert data["quote_analysis"]["avg_savings_cr"] > 0


def test_auto_power_tariff_dynamic_mhr_link():
    dna_res = client.get("/api/packs/auto/dna")
    assert dna_res.status_code == 200
    dna = dna_res.json()
    samples = client.get("/api/packs/auto/samples").json()["samples"]
    knuckle = samples[0]

    base = client.post(
        "/api/packs/auto/recalculate",
        json={"params": knuckle["baseline_params"], "vendor_quotes": knuckle["vendor_quotes"]},
    ).json()["should_cost"]["unit_should_cost"]

    # Raise power tariff in Chakan and save
    dna_mod = dna.copy()
    dna_mod["clusters"]["chakan_pune"]["power_tariff_inr_kwh"] = 14.4
    client.put("/api/packs/auto/dna", json=dna_mod)
    raised = client.post(
        "/api/packs/auto/recalculate",
        json={"params": knuckle["baseline_params"], "vendor_quotes": knuckle["vendor_quotes"]},
    ).json()["should_cost"]["unit_should_cost"]

    # Reset immediately so tests leave clean defaults
    client.post("/api/packs/auto/dna/reset")
    assert raised > base + 15.0


def test_dna_xlsx_and_csv_export_import_roundtrip():
    # Export BUILD DNA as XLSX
    exp = client.get("/api/packs/build/dna/export?format=xlsx")
    assert exp.status_code == 200
    assert len(exp.content) > 2000

    # Import back cleanly
    imp = client.post(
        "/api/packs/build/dna/import",
        files={"file": ("PRAMAN-BUILD-DNA.xlsx", io.BytesIO(exp.content), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    )
    assert imp.status_code == 200
    assert imp.json()["stats"]["indices_updated"] >= 5
    assert imp.json()["stats"]["rates_updated"] >= 20

    # Export CSV
    exp_csv = client.get("/api/packs/build/dna/export?format=csv")
    assert exp_csv.status_code == 200
    assert b"TMT_FE550D" in exp_csv.content

    client.post("/api/packs/build/dna/reset")


def test_boq_xlsx_and_csv_export_import_roundtrip():
    samples = client.get("/api/packs/build/samples").json()["samples"]
    first = samples[0]

    # Export XLSX Audit Dossier
    exp_x = client.post(
        "/api/packs/build/boq/export?format=xlsx",
        json={"title": first["title"], "params": first["baseline_params"], "vendor_quotes": first["vendor_quotes"]},
    )
    assert exp_x.status_code == 200
    assert len(exp_x.content) > 3000

    # Export CSV BOQ and re-import it
    exp_c = client.post(
        "/api/packs/build/boq/export?format=csv",
        json={"title": first["title"], "params": first["baseline_params"], "vendor_quotes": first["vendor_quotes"]},
    )
    assert exp_c.status_code == 200
    assert b"BOQ-01" in exp_c.content

    imp_boq = client.post(
        "/api/packs/build/boq/import",
        data={"cluster_id": first["cluster_id"]},
        files={"file": ("tower_boq.csv", io.BytesIO(exp_c.content), "text/csv")},
    )
    assert imp_boq.status_code == 200
    assert imp_boq.json()["count"] == len(first["baseline_params"]["line_items"])


def test_b2b_rest_api_v1_end_to_end():
    r_packs = client.get("/api/v1/packs")
    assert r_packs.status_code == 200
    assert r_packs.json()["total_plugins"] == 5

    # Invalid API key must be rejected
    bad = client.post(
        "/api/v1/audit",
        headers={"X-PRAMAN-API-Key": "pk_invalid_key"},
        json={"pack_id": "build", "run_ai_forensics": False},
    )
    assert bad.status_code == 401

    # Valid tenant audit across every vertical
    for pid in EXPECTED_PACKS:
        schema = client.get(f"/api/v1/packs/{pid}/schema")
        assert schema.status_code == 200
        req_body = schema.json()["sample_request"]
        req_body["run_ai_forensics"] = False

        audit = client.post(
            "/api/v1/audit",
            headers={"X-PRAMAN-API-Key": "pk_praman_mldl_lifespaces_local"},
            json=req_body,
        )
        assert audit.status_code == 200
        res = audit.json()
        assert res["pack_code"] == f"PRAMAN-{pid.upper()}"
        assert res["should_cost"]["unit_should_cost"] > 0
        assert res["webhook_preview"]["erp_sync_ready"] is True

    logs = client.get("/api/v1/audit-logs")
    assert logs.status_code == 200
    assert len(logs.json()["audit_logs"]) >= 5
