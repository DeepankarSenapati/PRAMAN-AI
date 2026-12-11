# PRAMAN-AI v2.0 — Sovereign Multi-Vertical Cost Intelligence Platform & B2B API

A **100% locally-hosted, sovereign** multi-vertical Cost Intelligence, Should-Costing, and Commercial Forensics platform powered by **Gemini 4 Hydrogen (`gemini-4-hydrogen`)** via the Google GenAI Interactions API (`store=False`) + a **100% deterministic Python math kernel** (zero LLM arithmetic hallucination).

## Architecture: `PRAMAN-CORE` (~85% Shared) + Pluggable Vertical Packs (~15%)

| Plugin | Target Entity & External B2B Market | Primary Unit | Deterministic Scope & Checks |
| :--- | :--- | :--- | :--- |
| **`PRAMAN-BUILD`** *(Flagship)* | **Mahindra Lifespaces** + Real Estate Developers/EPCs | `₹/sq.ft` & `₹ Cr` | Mumbai/Pune/Bengaluru/Chennai DSR, IS 1200 shaft/opening deductions, RMC/TMT wastage caps, Aluform vs. Plywood |
| **`PRAMAN-SOLAR`** | **Mahindra Susten** + Solar/Wind/BESS IPPs | `₹ Cr/MW` + `LCOE (₹/kWh)` | Rajasthan/Gujarat/MH/Karnataka BoS indices, MMS steel `MT/MWp`, module wattage & rock-piling What-Ifs |
| **`PRAMAN-CLAIM`** | **Auto/Farm Warranty & MIBL** + Insurers | `₹/claim` | Tier-1/2/3 FRT labor & paint manuals, Repair-vs-Replace SOP enforcement, overlapping FRT hours stripped |
| **`PRAMAN-FREIGHT`** | **Mahindra Logistics (MLL)** + 3PLs & Shippers | `₹/km` / `₹/sq.ft/mo` | Corridor diesel/EV rates, NHAI FASTag tolls, empty backhaul penalty, EV conversion TCO, Grade-A warehouse racking |
| **`PRAMAN-AUTO`** | **Mahindra Auto & EV (INGLO)** + OEMs | `₹/pc` | Chakan/Chennai MRV/Nashik/Zaheerabad MHRs with dynamic `power_tariff_inr_kwh` linkage + 800V SiC EV Busbar |
| **`PRAMAN-XYZ`** *(Future)* | Any new vertical (Hospitality, Pharma, Infra, Defence) | Custom | Drop ONE `*_pack.py` subclassing `VerticalPack` into `backend/packs/` — auto-discovered automatically |

## Key Capabilities

1. **Live 5-Plugin Switcher & Dark Industrial Workbench**: Switch seamlessly across all 5 vertical plugins in the top command bar with domain-native KPIs, stacked cost charts, live What-If sliders, inline editable line-item tables, and 21 high-resolution CAD/SLD/claim/route blueprints.
2. **Aven-M 3-Agent SSE Pipeline (`gemini-4-hydrogen`)**:
   - **Agent 1**: Multimodal Vision & Document Extraction (works on built-in blueprints AND custom uploaded PNG/JPG/WEBP/PDF files).
   - **Agent 2**: Scope / Line-Item / Routing Architect feeding the **100% deterministic Python math kernel**.
   - **Agent 3 & 4**: Variance Forensics, Value Engineering ideas, and ready-to-send QS/EPC/Dealer/Transporter counter-offer notices.
3. **Sovereign Local DNA Vault + CSV / Excel (`.xlsx`) Import & Export**: Edit local rate cards in the UI or export/import formatted Excel & CSV workbooks for both DNA rate books and BOQ audit sheets.
4. **External B2B Headless REST API (`v1`) & Interactive Console**:
   - `GET /api/v1/packs` & `GET /api/v1/packs/{pack_id}/schema`
   - `POST /api/v1/audit` & `POST /api/v1/recalculate` (`X-PRAMAN-API-Key` multi-tenant DNA isolation)
   - `GET / POST /api/v1/keys` & `GET /api/v1/audit-logs`
   - Interactive API Playground with SAP/Procore/Guidewire webhook previews and copyable `curl` / Python SDK snippets.

## Quick Start (100% Local)

```bash
cd /Users/deepankar/Desktop/PRAMAN-AI
./start.sh
```

- **Frontend UI:** `http://127.0.0.1:5173`
- **Backend API:** `http://127.0.0.1:8000`
- **B2B Headless Audit Endpoint:** `POST http://127.0.0.1:8000/api/v1/audit`
- **Run Automated Tests:** `cd backend && .venv/bin/pytest -v tests/test_praman_core.py`
