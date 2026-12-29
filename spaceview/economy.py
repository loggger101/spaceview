"""The solar system as one economy: programmes to every hub, in markets they share.

A run to `solar_system` (calc 1.52.0 or later) writes three tables beside its
results and names them in its manifest, with the sha256 of each.  Only the
manifest says they are that run's: a later run to one place leaves them lying
there, so a file it does not name, or that is not the one it names, is not read.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
from typing import Any, Dict, Optional

import pandas as pd

from .made_of import manifest_path

RATIO_AT = "ratio_at_"          # a solar system row's cost over revenue at each hub


def record(results: str) -> Optional[Dict[str, Any]]:
    """What the manifest says of the economy, with its tables, or None without one."""
    try:
        with open(manifest_path(results), encoding="utf-8") as fh:
            said = dict(json.load(fh)["economy"], tables={})
        for name, entry in said["files"].items():
            with open(os.path.join(os.path.dirname(results), entry["name"]), "rb") as fh:
                raw = fh.read()
            if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
                return None
            said["tables"][name] = pd.read_csv(io.BytesIO(raw), dtype={"designation": str})
        return said if {"programmes", "hubs"} <= set(said["tables"]) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def at_each_hub(row: pd.Series) -> pd.DataFrame:
    """What one asteroid came to at every hub, its best first; empty for a run to one."""
    rows = [(str(name)[len(RATIO_AT):], ratio) for name, ratio in row.items()
            if str(name).startswith(RATIO_AT)]
    out = pd.DataFrame(rows, columns=["hub", "cost / revenue"])
    out["cost / revenue"] = pd.to_numeric(out["cost / revenue"], errors="coerce")
    return out.sort_values("cost / revenue", kind="stable").reset_index(drop=True)
