"""
PRAMAN-CORE Dynamic Plugin Registry.
Automatically discovers every *_pack.py module in backend/packs/ containing a concrete
VerticalPack subclass. Adding a future vertical (e.g., PRAMAN-PHARMA, PRAMAN-AERO,
PRAMAN-HOSPITALITY) requires dropping ONE plugin file into backend/packs/.
"""
from __future__ import annotations

import importlib
import inspect
import pkgutil
from pathlib import Path
from typing import Dict, List, Optional

from core.base_pack import VerticalPack

_REGISTRY: Dict[str, VerticalPack] = {}
_DISCOVERED = False


def discover_packs(force: bool = False) -> Dict[str, VerticalPack]:
    global _DISCOVERED
    if _DISCOVERED and not force:
        return _REGISTRY

    _REGISTRY.clear()
    packs_dir = Path(__file__).resolve().parent

    for module_info in pkgutil.iter_modules([str(packs_dir)]):
        if not module_info.name.endswith("_pack"):
            continue
        mod = importlib.import_module(f"packs.{module_info.name}")
        for _, obj in inspect.getmembers(mod, inspect.isclass):
            if issubclass(obj, VerticalPack) and obj is not VerticalPack and not inspect.isabstract(obj):
                instance = obj()
                if instance.pack_id:
                    _REGISTRY[instance.pack_id] = instance

    _DISCOVERED = True
    return _REGISTRY


def list_packs() -> List[VerticalPack]:
    discover_packs()
    return sorted(_REGISTRY.values(), key=lambda p: (p.display_order, p.pack_id))


def get_pack(pack_id: str) -> Optional[VerticalPack]:
    discover_packs()
    return _REGISTRY.get(pack_id)


def get_plugin_sdk_blueprint() -> Dict[str, object]:
    """Metadata & scaffolding guide explaining how to add any future PRAMAN-XYZ plugin."""
    return {
        "architecture": "PRAMAN-CORE (~85% shared) + Pluggable VerticalPack (~15% domain logic)",
        "auto_discovery_directory": "backend/packs/<xyz>_pack.py",
        "registered_packs": [p.pack_code for p in list_packs()],
        "required_interface_methods": [
            "get_default_dna() -> Dict",
            "get_samples() -> List[Dict]",
            "calculate_should_cost(dna, params) -> ShouldCostResult",
            "render_blueprint(sample, out_path) -> None",
            "build_extraction_prompt() / build_routing_prompt() / build_forensics_prompt()",
            "routing_to_calc_params() -> Dict",
        ],
        "future_prospects_examples": [
            {"code": "PRAMAN-HOSPITALITY", "entity": "Club Mahindra", "scope": "Resort capex BOQ, FF&E & renovation audits"},
            {"code": "PRAMAN-PHARMA", "entity": "External B2B Pharma", "scope": "Cleanroom EPC & API packaging ZBC"},
            {"code": "PRAMAN-DEFENCE", "entity": "Mahindra Defence", "scope": "Armored hull fabrication & tactical comms ZBC"},
            {"code": "PRAMAN-INFRA", "entity": "External B2B Infra", "scope": "Highway EPC, bridge girders & bitumen variation audits"},
        ],
        "skeleton_snippet": '''from core.base_pack import VerticalPack

class CustomXyzPack(VerticalPack):
    pack_id = "xyz"
    pack_code = "PRAMAN-XYZ"
    name = "Custom Vertical Cost Intelligence"
    mahindra_entity = "Enterprise Division"
    primary_unit_label = "₹/unit"

    def get_default_dna(self): ...
    def get_samples(self): ...
    def calculate_should_cost(self, dna, params): ...  # 100% deterministic Python math
    def render_blueprint(self, sample, out_path): ...
    def build_extraction_prompt(self, dna, context_hint): ...
    def build_routing_prompt(self, extraction, dna, cluster_id, params_hint): ...
    def build_forensics_prompt(self, item_meta, extraction, should_cost, quote_analysis): ...
    def routing_to_calc_params(self, routing, extraction, dna, cluster_id, base_params): ...
''',
    }
