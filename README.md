# Mahindra PRAMAN-AI — Sovereign Local ZBC & RFQ Execution OS

A 100% locally-hosted, Mahindra-sovereign AI Should-Costing (Zero-Based Costing / ZBC) and RFQ Execution workbench powered by **Gemini 4 Hydrogen (`gemini-4-hydrogen`)** via the Google GenAI Interactions API — built to replicate and surpass LevelPlane's industrial AI workflow with zero third-party SaaS lock-in and zero cloud persistence of CAD drawings or Company DNA.

## Architecture Highlights

1. **Aven-M Multi-Agent Pipeline (Live SSE Streaming + `gemini-4-hydrogen`)**:
   - **Agent 1 — Drawing & GD&T Vision Agent**: Reads real engineering drawing images / PDFs (dimensions, GD&T frames, surface finishes, material specs, net mass) and flags RFQ ambiguities before release.
   - **Agent 2 — Process Routing & Deterministic ZBC Engine**: Gemini 4 Hydrogen proposes right-sized manufacturing operations using Mahindra's local Company DNA machine list; a deterministic Python ZBC engine (`backend/company_dna.py`) computes every Rupee down to ₹0.01/pc with zero LLM arithmetic hallucination.
   - **Agent 3 & 4 — Quote Forensics, VAVE & Negotiation Advisor**: Normalizes Tier-1 supplier quotes bucket-by-bucket against ZBC, exposes exact press-tonnage / scrap / cycle-time / margin padding, proposes VAVE tear-down ideas, and drafts a ready-to-send Mahindra counter-offer email.
2. **Mahindra Sovereign "Company DNA" Vault**:
   - Local JSON rate cards (`backend/data/company_dna.json`) covering **Chakan/Pune**, **Chennai/MRV**, **Nashik**, and **Zaheerabad** clusters + Indian raw material indices (ADC12, A356-T6, 42CrMo4, HSLA 340, ETP Copper, PPS-GF40, SG500/7).
3. **Interactive What-If Cost Simulator**:
   - Live sliders (commodity rate, scrap %, annual volume, OEE %, target margin %) and inline operation table editing (machine selection, cycle time, cavity count) recalculate ZBC and ₹ Crore savings in real time.
4. **Beyond LevelPlane's Mechanical Ceiling**:
   - Includes all 4 classic mechanical commodities (**Casting & Machining**, **Forging**, **Sheet Metal & Fabrication**, **Wiring Harness**) PLUS an **INGLO 800V SiC Inverter Laminated Copper Busbar + PPS Overmold** benchmark — AND lets you upload any custom PNG/JPG/PDF drawing.

## Quick Start (100% Local)

```bash
cd /Users/deepankar/Desktop/FUTURE-ANTI/mahindra-praman-ai
./start.sh
```

- **Frontend UI:** `http://127.0.0.1:5173`
- **Backend API:** `http://127.0.0.1:8000`
- **Authentication:** Uses local `GOOGLE_APPLICATION_CREDENTIALS` pointing to `/Users/deepankar/Desktop/SALES-MAI/salesmaiserviceaccountsall/service-account-uat.json` strictly for `gemini-4-hydrogen` inference — no cloud storage or cloud deployment is used.
