"""What an asteroid is made of, and what of it a mission brings home.

A run of calc 1.52.0 or later writes each class's minerals into the manifest
beside its results, with the elements of each.  A row names its class and what
the hold is filled with, so the three together say it by mineral and by element.
The makeup is the class's average: nobody has measured the asteroid itself.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional, Tuple

import pandas as pd


def manifest_path(results: str) -> str:
    """The manifest a run writes beside its results file."""
    name = results[:-3] if results.endswith(".gz") else results
    return os.path.splitext(name)[0] + ".manifest.json"


def record(results: str) -> Optional[Dict[str, Any]]:
    """The makeup in the manifest beside a results file, or None without one."""
    try:
        with open(manifest_path(results), encoding="utf-8") as fh:
            made = json.load(fh)["makeup"]
        return made if made["classes"] and made["minerals"] else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def loaded(mix: Any) -> Dict[str, float]:
    """`payload_mix` as kilograms by name; nothing for a raw load."""
    out: Dict[str, float] = {}
    for part in str(mix or "").split(";"):
        name, _, kg = part.strip().rpartition(" ")
        if name and kg.endswith("kg"):
            out[name] = out.get(name, 0.0) + float(kg[:-2].replace(",", ""))
    return out


def tables(made: Dict[str, Any], kind: Any, mix: Any, load_kg: float = 0.0
           ) -> Optional[Tuple[pd.DataFrame, pd.DataFrame]]:
    """(by mineral, by element), most of it first, or None for a class it lacks.

    A hold is written by what is sold: olivine rich in magnesium and olivine rich
    in iron are two minerals and one good.  Its kilograms are shared among them as
    the asteroid has them.  What the class has none of is a line of its own, so the
    column adds up to the load; its elements are not known from here.  A raw load
    has no mix: it is `load_kg` of the asteroid as it is.
    """
    parts = made["classes"].get(str(kind))
    if not parts:
        return None
    minerals, hold = made["minerals"], loaded(mix)
    good = {name: name if name in hold else minerals[name]["sold_as"] for name in parts}
    of_good: Dict[str, float] = {}
    for name, share in parts.items():
        of_good[good[name]] = of_good.get(good[name], 0.0) + share
    kg = {name: hold.get(good[name], 0.0) * share / of_good[good[name]] if hold
          else load_kg * share for name, share in parts.items()}
    rows = [dict(mineral=name, share=share, **{"sold as": minerals[name]["sold_as"],
                                               "loaded, kg": kg[name]})
            for name, share in parts.items()]
    rows += [{"mineral": name, "share": 0.0, "sold as": name, "loaded, kg": left}
             for name, left in hold.items() if name not in good.values()]
    share: Dict[str, float] = {}
    load: Dict[str, float] = {}
    for name, whole in parts.items():
        for element, frac in minerals[name]["elements"].items():
            share[element] = share.get(element, 0.0) + whole * frac
            load[element] = load.get(element, 0.0) + kg[name] * frac
    by_mineral = pd.DataFrame(rows, columns=["mineral", "share", "sold as", "loaded, kg"])
    by_element = pd.DataFrame({"element": list(share), "share": list(share.values()),
                               "loaded, kg": [load[e] for e in share]})
    return tuple(t.sort_values("share", ascending=False, kind="stable").reset_index(drop=True)
                 for t in (by_mineral, by_element))
