# PRAMAN-AI: Sovereign Multi-Vertical Cost Intelligence Platform & B2B API

> **Purpose of This Document:** Complete strategic, architectural, and technical handoff context for moving **PRAMAN-AI** into its own dedicated Antigravity workspace. Any new agent reading this file should have 100% clarity on the project's origin, strategic pivot, target architecture, existing codebase, environment setup, and immediate build roadmap.

---

## 1. Origin Story & Strategic Pivot (Why We Are Building This)

### Where It Started
1. We originally analyzed **LevelPlane** (`levelplane.com`), an Accel + Google AI Futures Fund startup providing AI-assisted **Zero-Based Costing (ZBC / Should-Costing)** and **RFQ workflow automation** for automotive OEMs (reading 2D/3D CAD drawings, estimating bottom-up manufacturing costs across castings, forgings, sheet metal, and wiring harnesses, and challenging supplier quotes).
2. We built a working local prototype of **Mahindra PRAMAN-AI** (`backend/` + `frontend/` in this folder) replicating and surpassing LevelPlane's Auto Sector ZBC workflow using **Gemini 4 Hydrogen (`gemini-4-hydrogen`)** + a **100% deterministic Python ZBC engine** + a local editable **Company DNA Vault**.

### The Pivot Discovery (December 2026)
* When meeting the Mahindra Auto Sector team using LevelPlane, we learned that **Auto Sector already has a dedicated internal AI team building piece-part automotive ZBC**.
* Rather than competing internally in Auto Procurement, we recognized that **the real breakthrough is not a single car-part app — it is the underlying reusable AI pattern**:

> **Multimodal Vision & Document Extraction (`gemini-4-hydrogen`)**  
> **+** **Sovereign Local "Company DNA" Rate Book / SOP Rules**  
> **+** **100% Deterministic Auditable Python Math Kernel (Zero LLM Math Hallucination)**  
> **+** **Multi-Vendor / Claim Variance Forensics + Live What-If Simulator + Action/Negotiation Generator**

### The New Mission
Build **PRAMAN-AI** as a **Universal, Multi-Vertical Sovereign Cost-Intelligence & Commercial Forensics Platform**:
1. **Anchor Wedge #1 (Launch Customer):** **`PRAMAN-BUILD`** for **Mahindra Lifespaces** (a flagship Mahindra "Growth Gem" scaling aggressively in residential real estate & industrial parks with a lean internal AI team and massive contractor BOQ / variation-claim cost leakage).
2. **Multi-Sector Mahindra Expansion (Same Core Engine, Swappable Domain Packs):** Easily extend into **`PRAMAN-SOLAR`** (Mahindra Susten), **`PRAMAN-CLAIM`** (Auto/Farm Warranty & Mahindra Insurance Brokers), and **`PRAMAN-FREIGHT`** (Mahindra Logistics) by swapping only the lightweight **Domain Pack** (extraction schema + DNA rate card + deterministic formula adapter + prompt pack).
3. **External B2B SaaS & Headless API Business:** Design the platform from Day 1 as a **multi-tenant B2B product** with a **Headless REST API (`POST /api/v1/audit`)** so Mahindra can commercialize PRAMAN-AI externally to real estate developers, EPC contractors, solar IPPs, insurers, and 3PL logistics companies across India and the Global South (integrating straight into SAP, Procore, Oracle, or Guidewire).

---

## 2. Target Platform Architecture (`PRAMAN-CORE` + Pluggable Vertical Packs)

**Core Design Principle:** ~85% of the codebase is **one shared horizontal engine (`PRAMAN-CORE`)**; only ~15% is a pluggable **Vertical Domain Pack**.

```text
+-------------------------------------------------------------------------+
|                  PLUGGABLE VERTICAL DOMAIN PACKS (~15%)                 |
|  [PRAMAN-BUILD]      [PRAMAN-SOLAR]     [PRAMAN-CLAIM]  [PRAMAN-FREIGHT]|
|  Lifespaces BOQ/CAD  Susten SLD/BoS     Warranty/MIBL   MLL Lanes/WH    |
|  (Anchor Wedge #1)   (Rs Cr/MW + LCOE)  (Photo + FRT)   (Rs/km + sq.ft) |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|               PRAMAN-CORE HORIZONTAL ENGINE (~85% SHARED)               |
|  1. Universal Multimodal Vision & Doc Parser (gemini-4-hydrogen)        |
|  2. Multi-Tenant Sovereign "DNA Vault" (Cluster/City Rates & SOP Rules) |
|  3. Deterministic Python Formula Kernel (Exact INR Math, Zero LLM Math) |
|  4. Variance Forensics, Live What-If Simulator & Negotiation Generator  |
|  5. Live Aven-M Conversational Copilot (Context-Aware gemini-4-hydrogen)|
+------------------------------------+------------------------------------+
                                     |
                   +-----------------+-----------------+
                   v                                   v
   +-------------------------------+   +-------------------------------+
   | Mahindra Multi-Sector Web UI  |   | External B2B SaaS & REST API  |
   | (Live Domain Pack Switcher)   |   | (POST /api/v1/audit + Keys +  |
   |                               |   |  Interactive API Playground)  |
   +-------------------------------+   +-------------------------------+
```

### Vertical Domain Pack Specifications

| Vertical Pack | Target Mahindra Business & External B2B Market | Visual / Document Inputs | DNA Vault Rate Cards & Rules | Deterministic Math Outputs | Forensics & Action Outputs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`PRAMAN-BUILD`** *(Primary Focus / Flagship Wedge)* | **Mahindra Lifespaces** + External Developers/EPCs (Godrej, Prestige, L&T, Lodha, Sobha) | Architectural/Structural floor plans, MEP layouts, Contractor BOQs, RA Bills, Extra-Item Variation Claims | City-wise Construction DSR/Market Rates (**Mumbai, Pune, Bengaluru, Chennai**): RMC (`₹/m³`), TMT Steel (`₹/MT`), shuttering (Aluform vs. plywood), mason/bar-bender wages, crane hours, contractor OH&P (`12%`) | Exact **`₹/sq.ft`** & **Line-Item BOQ Should-Cost**, concrete/rebar wastage checks, shaft/opening deduction validation | Contractor bid padding (L1/L2/L3), Variation Claim rejection grounds, **Value Engineering** ideas (e.g., Aluform, AAC blocks), QS counter-offer email |
| **`PRAMAN-SOLAR`** | **Mahindra Susten** + External Solar/Wind/BESS IPPs | Electrical Single-Line Diagrams (SLDs), plant layouts, geotech reports, BoS EPC quotes | India Solar BoS indices: Galvanized MMS steel (`₹/MT`), XLPE cables (`₹/m`), rocky vs. sandy soil piling (Rajasthan/Gujarat/MH), transformer/substation rates | Exact **`₹ Cr/MW`** Should-Cost + live **`LCOE (₹/kWh)`** impact | Steel weight (`MT/MW`) & cable padding audit, live tracker/wattage What-If simulator, EPC bid counter-offer |
| **`PRAMAN-CLAIM`** | **Auto/Farm After-Sales Warranty** + **Mahindra Insurance Brokers (MIBL)** + External Insurers | Vehicle/tractor damage photos + Dealer Repair Estimate / Warranty Job Card PDF | Official **FRT (Flat Rate Time)** Labor Manual, OEM Part MRP Master, Tier-1/2/3 city paint rates, **Repair-vs-Replace SOP rules** | Exact **Should-Pay Settlement (`₹`)** (`Approved Parts + Non-Overlapping FRT × City Labor + Paint`) | Repair-vs-replace violations, overlapping labor catches, photo-to-claim mismatch flags, instant Dealer Query / Settlement Notice |
| **`PRAMAN-FREIGHT`** | **Mahindra Logistics (MLL)** + External 3PLs & Shippers | Warehouse CAD racking layouts + Corridor RFP Lane Sheets + Transporter quotes | India corridor **Diesel & EV charging rates**, NHAI FASTag tolls, state driver wages, truck EMI/tyre/maint `₹/km`, warehouse rents (`₹/sq.ft` across Bhiwandi/Chakan/Sriperumbudur/Tauru) | Exact **`₹/km`**, **`₹/trip`**, & **`₹/sq.ft/month`** Zero-Based Cost | Backhaul/fleet padding audit, EV conversion & diesel What-If simulator, Transporter counter-offer & RFP margin guardrails |

### External B2B Commercialization Strategy (Built Into the Architecture)
1. **Headless B2B API (`POST /api/v1/audit`)**: Usage-based pricing per blueprint/BOQ/claim audited; integrates directly into customer SAP, Procore, Oracle, or Guidewire systems.
2. **Sovereign Multi-Tenant SaaS**: Annual enterprise license per vertical pack with isolated, customer-owned encrypted DNA Vaults (zero cross-tenant data leakage).
3. **Interactive B2B API Playground**: Include a dedicated **API & Developer Console** tab inside the app so executives and external B2B prospects can test live API requests, view JSON schemas, and copy `curl` / Python SDK snippets on the spot.

---

## 3. Current Codebase Inventory (What Already Works in This Folder)

This folder already contains a **fully functional, verified local v1 prototype** (currently configured for the Auto ZBC use case — ready to be refactored into the modular `PRAMAN-CORE` + `PRAMAN-BUILD` multi-vertical platform!).

### Backend (`/backend` — Python 3.14, FastAPI, `google-genai >= 3.5.0`)
* `backend/gemini_agents.py` — Live **Gemini 4 Hydrogen (`gemini-4-hydrogen`)** multi-agent orchestrator using the Google GenAI **Interactions API** (`enterprise=True, location="global"`, `store=False`, `generation_config={"thinking_level": "low"}`, strict Pydantic `response_format` JSON schemas, multimodal base64 image/PDF input).
* `backend/company_dna.py` — Local JSON persistence (`backend/data/company_dna.json`), deterministic Python Should-Cost calculator (`calculate_should_cost`), and multi-vendor variance forensics (`analyze_supplier_quotes`).
* `backend/main.py` — FastAPI server (`127.0.0.1:8000`) with SSE live agent progress streaming (`/api/aven/analyze-sample/{id}`, `/api/aven/analyze-upload`), instant deterministic recalculation (`/api/recalculate`), Company DNA CRUD (`/api/dna`), and live Copilot chat (`/api/aven/chat`).
* `backend/blueprint_generator.py` — Pillow-based generator for high-res ISO technical CAD drawing PNGs (`backend/assets/blueprints/`).
* `backend/sample_parts.py` — Currently holds the 5 Auto/EV sample benchmarks (to be migrated/expanded into pluggable vertical packs starting with **`PRAMAN-BUILD`**).

### Frontend (`/frontend` — React 19, Vite 6, Tailwind CSS v4, Recharts, Lucide)
* `frontend/src/App.jsx` — Main dark industrial command-center workbench shell with SSE streaming, cluster switcher, custom file upload, and JSON dossier export.
* `frontend/src/api.js` — Clean fetch + SSE stream consumer client.
* `frontend/src/components/BlueprintInspector.jsx` — Zoomable blueprint viewer with animated scanline + Gemini 4 Hydrogen extraction intelligence panel.
* `frontend/src/components/CostWaterfallAndSimulator.jsx` — Stacked cost comparison chart + live What-If sliders + inline editable step/routing table.
* `frontend/src/components/QuoteForensicsPanel.jsx` — Side-by-side vendor padding cards + Value Engineering cards + copyable negotiation email.
* `frontend/src/components/CompanyDnaVault.jsx` — Editable local rate-card manager with JSON export and reset.
* `frontend/src/components/CopilotView.jsx` — Live context-aware **Aven-M** negotiation chat powered by `gemini-4-hydrogen`.
* `frontend/src/components/PortfolioView.jsx` — Portfolio-wide ₹ Crore savings dashboard.

### Launcher
* `start.sh` — Starts both local servers (`uvicorn` on `127.0.0.1:8000` and Vite on `127.0.0.1:5173`).

---

## 4. Technical & Design Constraints (Read Before Writing Code)

1. **AI Model & SDK (Verified Working):**
   * Always use **`gemini-4-hydrogen`** via the current **`google-genai`** Python SDK (`>= 3.5.0`) and the **Interactions API**:
     ```python
     client = genai.Client(enterprise=True, project=project_id, location="global")
     interaction = client.interactions.create(
         model="gemini-4-hydrogen",
         input=[...],
         generation_config={"thinking_level": "low"},
         response_format={"type": "text", "mime_type": "application/json", "schema": MyModel.model_json_schema()},
         store=False,
     )
     ```
   * **Never** use deprecated SDKs (`google-generativeai`) or legacy models (`gemini-2.5-*`, `gemini-2.0-*`, `gemini-1.5-*`).
2. **Authentication:**
   * Local Google Cloud service account path: `/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json` (passed via `GOOGLE_APPLICATION_CREDENTIALS`; project ID read dynamically from the JSON — **never hardcode secrets or keys into source files**).
3. **100% Local Sovereign Runtime:**
   * **Nothing deployed to cloud right now.** All app servers, blueprints, DNA rate cards, and audit logs run locally (`127.0.0.1:8000` & `127.0.0.1:5173`). The service account is used strictly for `gemini-4-hydrogen` inference (`store=False`).
4. **Strict Separation of AI vs. Math:**
   * Gemini 4 Hydrogen handles **multimodal visual reading, quantity/feature extraction, scope mapping, risk detection, value engineering, and negotiation drafting**.
   * **Deterministic Python code** handles **100% of Rupee arithmetic, rates, wastage/scrap credits, variances, and ₹ Crore rollups** — zero LLM math hallucination.
5. **UI Aesthetic Preference (Important!):**
   * The user explicitly tested a light Apple-style theme and asked to **revert back to the dark industrial command-center aesthetic** (`#090D16` obsidian slate, `#0E1525` panels, `#E31837` Mahindra crimson, `#38BDF8` technical cyan, `#10B981` emerald savings, crisp `JetBrains Mono` numbers). Keep this dark industrial aesthetic as the visual foundation while keeping workflows clear and intuitive.

---

## 5. Immediate Roadmap for the New Antigravity Workspace

When picking up this project in its new standalone folder, here is the recommended build order:

1. **Phase 1 — Refactor Backend into `PRAMAN-CORE` + Pluggable `packs/` Architecture:**
   * Create a clean `backend/packs/` registry (`build_pack.py`, `solar_pack.py`, `claim_pack.py`, `freight_pack.py`, keeping `auto_pack.py` optional) where each pack registers its own:
     * Extraction schema & vision prompt rules
     * Local DNA Vault default rate cards & cluster/city parameters
     * Deterministic Python should-cost formula engine
     * Sample visual blueprints / schematics / estimates & vendor bids
2. **Phase 2 — Build `PRAMAN-BUILD` (Mahindra Lifespaces Flagship Vertical) Deeply:**
   * Generate crisp architectural/structural floor-plan & MEP schematic PNGs for realistic Lifespaces packages (e.g., *High-Rise RCC Tower Superstructure BOQ*, *Commercial Tower MEP & Chiller Plant*, *Unitized Curtain-Wall Facade*, *Mid-Project Extra-Item Variation Claim Audit*).
   * Build Mumbai, Pune, Bengaluru, and Chennai Construction DSR/Market Rate DNA cards (RMC, TMT Steel, Aluform shuttering, skilled labor, OH&P) + live What-If simulator (steel price, RMC grade, wastage %, Aluform vs. conventional).
   * Wire real `Power ₹/kWh` or dynamic rate dependencies and add **CSV/Excel BOQ & Rate-Card Import + Export**.
3. **Phase 3 — Wire Swappable Vertical Packs (`PRAMAN-SOLAR`, `PRAMAN-CLAIM`, `PRAMAN-FREIGHT`) into the UI:**
   * Add a **Live Vertical Pack Switcher** in the top command bar so a single live demo can seamlessly switch from **Lifespaces Construction (`PRAMAN-BUILD`)** → **Susten Solar (`PRAMAN-SOLAR`)** → **Warranty/Insurance (`PRAMAN-CLAIM`)** → **Logistics (`PRAMAN-FREIGHT`)**.
4. **Phase 4 — Build the External B2B Developer API & Sandbox Tab:**
   * Expose clean versioned REST endpoints (`/api/v1/packs`, `/api/v1/audit`, `/api/v1/recalculate`) with local API-key simulation, webhook payload previews, and an interactive **B2B API Console** tab showing `curl` & Python SDK examples so Mahindra leadership immediately sees the external B2B monetization path.
