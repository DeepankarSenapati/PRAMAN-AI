"""
PRAMAN-CORE Sovereign Multi-Vertical & Multi-Tenant Local DNA Vault.
Each vertical pack owns its own isolated local JSON rate book under backend/data/dna/<pack_id>.json
(or tenant-isolated under backend/data/dna/tenants/<tenant_id>/<pack_id>.json).
Zero cloud persistence — 100% local sovereign storage.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any, Dict, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DNA_DIR = DATA_DIR / "dna"


def _safe_slug(val: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]", "_", val.strip())[:64] or "default"


def _dna_path(pack_id: str, tenant_id: Optional[str] = None) -> Path:
    pid = _safe_slug(pack_id)
    if tenant_id and tenant_id != "mahindra_default":
        tid = _safe_slug(tenant_id)
        return DNA_DIR / "tenants" / tid / f"{pid}.json"
    return DNA_DIR / f"{pid}.json"


def load_pack_dna(
    pack_id: str,
    default_dna: Dict[str, Any],
    tenant_id: Optional[str] = None,
) -> Dict[str, Any]:
    path = _dna_path(pack_id, tenant_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        save_pack_dna(pack_id, copy.deepcopy(default_dna), tenant_id=tenant_id)
        return copy.deepcopy(default_dna)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_pack_dna(
    pack_id: str,
    dna: Dict[str, Any],
    tenant_id: Optional[str] = None,
) -> Dict[str, Any]:
    path = _dna_path(pack_id, tenant_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dna, f, indent=2)
    return dna


def reset_pack_dna(
    pack_id: str,
    default_dna: Dict[str, Any],
    tenant_id: Optional[str] = None,
) -> Dict[str, Any]:
    return save_pack_dna(pack_id, copy.deepcopy(default_dna), tenant_id=tenant_id)
