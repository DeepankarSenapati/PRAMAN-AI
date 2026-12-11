"""
Abstract VerticalPack Plugin Contract for PRAMAN-AI.
Every vertical plugin (PRAMAN-BUILD, PRAMAN-SOLAR, PRAMAN-CLAIM, PRAMAN-FREIGHT,
PRAMAN-AUTO, or any future PRAMAN-xyz) subclasses VerticalPack and implements its
domain-specific DNA defaults, deterministic math kernel, visual blueprint renderer,
sample packages, and Gemini 4 Hydrogen prompt specialization.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional


class VerticalPack(ABC):
    """Base plugin contract for all PRAMAN-* vertical domain packs."""

    # Required pack metadata (overridden by each vertical plugin)
    pack_id: str = ""                 # e.g. "build", "solar", "claim", "freight", "auto"
    pack_code: str = ""               # e.g. "PRAMAN-BUILD"
    name: str = ""                    # e.g. "Construction & Real Estate BOQ"
    short_name: str = ""              # e.g. "BUILD"
    mahindra_entity: str = ""         # e.g. "Mahindra Lifespaces"
    external_b2b_market: str = ""     # e.g. "Developers & EPCs (Godrej, Prestige, L&T, Lodha)"
    tagline: str = ""
    badge: str = ""                   # e.g. "FLAGSHIP WEDGE #1"
    accent_color: str = "#E31837"
    icon: str = "Building2"
    display_order: int = 10

    # Domain unit & terminology descriptors for dynamic UI rendering
    primary_unit_label: str = "₹/unit"
    scale_unit_label: str = "units"
    cluster_label: str = "Region / Cluster"
    default_cluster_id: str = ""

    # Standardized 4 forensic comparison buckets (exact domain names per pack)
    bucket_labels: Dict[str, str] = {
        "b1": "Primary Material",
        "b2": "Conversion / Execution",
        "b3": "Equipment / Indirects",
        "b4": "Commercial & Margin",
    }

    # UI terminology labels so one shared workbench adapts natively to every vertical
    entity_labels: Dict[str, str] = {
        "item_singular": "Package",
        "item_plural": "Packages",
        "vendor_singular": "Vendor",
        "vendor_plural": "Vendors",
        "line_items_title": "Inspectable Line-Item Cost Build-Up",
        "dna_rates_title": "Cluster Execution Rates & Overheads",
        "dna_indices_title": "India Landed Rate Indices",
        "ve_title": "Value Engineering & Optimization Ideas",
        "doc_viewer_title": "Technical Blueprint & Scope Viewer",
        "extraction_title": "Multimodal Vision & Document Extraction",
        "email_title": "Counter-Offer / Action Notice Draft",
        "upload_hint": "Drop any floor plan, SLD, damage photo, BOQ, or PDF specification.",
        "quote_input_label": "Vendor Quote (₹)",
        "scale_input_label": "Project Scale",
    }

    # Live What-If simulator slider definitions
    sliders_config: List[Dict[str, Any]] = []

    # Domain-tailored Aven-M Copilot quick prompts
    copilot_quick_prompts: List[str] = []

    # Value propositions for Portfolio Command view
    strategic_advantages: List[Dict[str, str]] = []

    def get_metadata(self) -> Dict[str, Any]:
        return {
            "id": self.pack_id,
            "code": self.pack_code,
            "name": self.name,
            "short_name": self.short_name,
            "mahindra_entity": self.mahindra_entity,
            "external_b2b_market": self.external_b2b_market,
            "tagline": self.tagline,
            "badge": self.badge,
            "accent_color": self.accent_color,
            "icon": self.icon,
            "display_order": self.display_order,
            "primary_unit_label": self.primary_unit_label,
            "scale_unit_label": self.scale_unit_label,
            "cluster_label": self.cluster_label,
            "default_cluster_id": self.default_cluster_id,
            "bucket_labels": self.bucket_labels,
            "entity_labels": self.entity_labels,
            "sliders_config": self.sliders_config,
            "copilot_quick_prompts": self.copilot_quick_prompts,
            "strategic_advantages": self.strategic_advantages,
            "sample_count": len(self.get_samples()),
        }

    # ------------------------------------------------------------------
    # Abstract Methods Implemented by Each Vertical Plugin (~15% code)
    # ------------------------------------------------------------------

    @abstractmethod
    def get_default_dna(self) -> Dict[str, Any]:
        """Return default local Sovereign Company DNA JSON for this vertical."""

    @abstractmethod
    def get_samples(self) -> List[Dict[str, Any]]:
        """Return curated benchmark packages / RFQs / claims for this vertical."""

    @abstractmethod
    def calculate_should_cost(
        self,
        dna: Dict[str, Any],
        params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        100% deterministic Python math kernel. Zero LLM arithmetic!
        Must return a normalized ShouldCostResult dict containing:
          - pack_id, cluster_id, cluster_name
          - unit_should_cost (float), unit_symbol (str), unit_decimals (int)
          - total_package_should_cost_inr (float)
          - scale_value (float), scale_label (str)
          - annual_savings_multiplier (float): factor converting (quote_unit - sc_unit) into INR Cr/yr
          - lifecycle_years (int)
          - compare_buckets: {"b1": float, "b2": float, "b3": float, "b4": float}
          - detailed_buckets: [{"key", "name", "value", "color", "formatted"}]
          - kpi_cards: [{"label", "value", "subtext", "tone"}]
          - line_items: [{"code", "name", "rationale", "rate_code", "rate_name", "qty", "unit", "rate_inr", "factor", "factor_label", "total_inr", "unit_impact", "editable_fields"}]
          - sub_items: [{"name", "qty", "unit", "unit_cost_inr", "total_inr", "kind"}]
          - audit_checks: [{"title", "status", "detail", "impact_text"}]
          - assumptions: dict of active simulator parameters
          - summary_tiles: [{"label", "value", "tone"}] (3 tiles shown beneath What-If sliders)
        """

    @abstractmethod
    def render_blueprint(self, sample: Dict[str, Any], out_path: Path) -> None:
        """Render a crisp, domain-native technical blueprint / schematic / visual PNG."""

    # ------------------------------------------------------------------
    # Prompt Specialization Hooks for Gemini 4 Hydrogen Multi-Agent Core
    # ------------------------------------------------------------------

    @abstractmethod
    def build_extraction_prompt(self, dna: Dict[str, Any], context_hint: str) -> str:
        """Prompt for Agent 1 (Multimodal Vision & Document Extraction)."""

    @abstractmethod
    def build_routing_prompt(
        self,
        extraction: Dict[str, Any],
        dna: Dict[str, Any],
        cluster_id: str,
        params_hint: Dict[str, Any],
    ) -> str:
        """Prompt for Agent 2 (Line-Item / Scope / Routing Architect)."""

    @abstractmethod
    def build_forensics_prompt(
        self,
        item_meta: Dict[str, Any],
        extraction: Dict[str, Any],
        should_cost: Dict[str, Any],
        quote_analysis: Dict[str, Any],
    ) -> str:
        """Prompt for Agent 3 & 4 (Variance Forensics, Value Engineering & Action Draft)."""

    @abstractmethod
    def routing_to_calc_params(
        self,
        routing: Dict[str, Any],
        extraction: Dict[str, Any],
        dna: Dict[str, Any],
        cluster_id: str,
        base_params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Convert Agent 2 structured output into deterministic calculate_should_cost() params."""

    def build_synthetic_quotes(
        self,
        should_cost: Dict[str, Any],
        submitted_quote: Optional[float] = None,
        vendor_name: str = "Submitted Vendor Quote",
        notes: str = "",
    ) -> List[Dict[str, Any]]:
        """Create a normalized quote entry for custom uploaded documents or B2B API calls."""
        sc_u = float(should_cost["unit_should_cost"])
        cb = should_cost["compare_buckets"]
        q_val = float(submitted_quote) if submitted_quote and submitted_quote > 0 else round(sc_u * 1.18, 2)
        ratio = q_val / max(0.01, sc_u)
        b1 = round(cb["b1"] * (1 + (ratio - 1) * 0.75), 2)
        b2 = round(cb["b2"] * (1 + (ratio - 1) * 1.25), 2)
        b3 = round(cb["b3"] * (1 + (ratio - 1) * 0.90), 2)
        b4 = round(max(0.0, q_val - (b1 + b2 + b3)), 2)
        return [
            {
                "vendor_id": "CUSTOM-01",
                "vendor_name": vendor_name or "Submitted Quote",
                "location": should_cost.get("cluster_name", "India Domestic"),
                "lead_time_label": "Standard Schedule",
                "quoted_unit_value": round(q_val, 2),
                "b1": b1,
                "b2": b2,
                "b3": b3,
                "b4": b4,
                "vendor_notes": notes or f"Submitted quote benchmarked against {self.pack_code} deterministic should-cost.",
            }
        ]

    def get_sample_by_id(self, sample_id: str) -> Optional[Dict[str, Any]]:
        for s in self.get_samples():
            if s["id"] == sample_id:
                return s
        return None

    def get_api_sample_payload(self) -> Dict[str, Any]:
        """Return a ready-to-run B2B REST API v1 sample request payload for this pack."""
        samples = self.get_samples()
        first = samples[0] if samples else {}
        return {
            "pack_id": self.pack_id,
            "cluster_id": first.get("cluster_id", self.default_cluster_id),
            "sample_id": first.get("id"),
            "run_ai_forensics": False,
            "params": first.get("baseline_params", {}),
            "vendor_quotes": first.get("vendor_quotes", []),
            "webhook_url": "https://erp.customer-enterprise.in/webhooks/praman-audit",
        }
