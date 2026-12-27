"""One mission worked out again from its own row.

A FIRST VERSION of the verification sheet inside the dashboard.  Every line takes
figures the row carries, adds them up or puts them through the rocket equation,
and holds the answer to what the run wrote.  It proves the row agrees with
itself: that no cost or kilogram goes missing and no total is stale.  It does not
prove the inputs or the choice of mission; spacesheet's worksheet derives those
from the equations and the tables.
"""
import math
from typing import Any, Callable, Dict, List, NamedTuple, Optional

import pandas as pd

G0_M_S2 = 9.80665
# What a row may be out by: a results file keeps every digit, a payload mix is
# printed to the kilogram.
CLOSE = 1e-9


class Line(NamedTuple):
    """One figure the run wrote and one way to get it again."""
    group: str
    figure: str
    column: str
    how: str
    again: Callable[[Dict[str, float]], float]
    # The run's figure is a limit, and the answer may come in under it
    at_most: bool = False


def _mix_kg(v: Dict[str, Any]) -> float:
    """The payload mix, added up."""
    return sum(float(part.rpartition(" ")[2][:-2].replace(",", ""))
               for part in str(v["payload_mix"]).split("; "))


def _burn(v: Dict[str, float], dv: str, *masses: str) -> float:
    """Propellant for one burn, from the masses it pushes."""
    return sum(v[m] for m in masses) * (math.exp(v[dv] / (v["isp_s"] * G0_M_S2)) - 1.0)


def _burn_years(v: Dict[str, float]) -> float:
    """How long the electric engine takes over the fuel aboard, at the power bought."""
    jet_j = 0.5 * (v["m_outbound_prop_kg"] + v["m_return_prop_kg"]) * (v["isp_s"] * G0_M_S2) ** 2
    return jet_j / (v["ep_power_w"] * v["thruster_efficiency"]) / (365.25 * 86400.0)


BASE = ("launch_cost_usd", "outbound_prop_cost_usd", "return_prop_cost_usd",
        "tanker_cost_usd", "hardware_cost_usd", "heat_shield_cost_usd", "nre_cost_usd",
        "autonomy_nre_cost_usd", "ops_cost_usd", "recovery_cost_usd",
        "liability_cost_usd", "licensing_cost_usd", "launch_insurance_cost_usd")
HARDWARE = ("mining_rig_cost_usd", "capsule_cost_usd", "power_system_cost_usd",
            "ep_system_cost_usd", "tank_cost_usd")

LINES: List[Line] = [
    Line("Mass", "Cargo", "max_payload_kg", "the payload mix, added up", _mix_kg),
    Line("Mass", "Return propellant", "m_return_prop_kg",
         "the rocket equation on cargo + dry vehicle + heat shield + tank + electric stage",
         lambda v: _burn(v, "dv_ret_effective_m_s", "max_payload_kg", "m_dry_return_kg",
                         "tps_mass_kg", "m_tank_return_kg", "ep_return_unit_kg")),
    Line("Mass", "Arriving at the asteroid", "m_at_asteroid_kg",
         "mining hardware + dry vehicle + heat shield + tank + return propellant, "
         "unless that is made there",
         lambda v: v["hardware_total_kg"] + v["isru_plant_kg"] + v["m_dry_return_kg"]
         + v["tps_mass_kg"] + v["m_tank_return_kg"]
         + (0.0 if v["isru_return"] else v["m_return_prop_kg"])),
    Line("Mass", "Outbound propellant", "m_outbound_prop_kg",
         "the rocket equation on what arrives + its tank",
         lambda v: _burn(v, "dv_out_m_s", "m_at_asteroid_kg", "m_tank_outbound_kg")),
    Line("Mass", "Launched", "m_launch_kg", "what arrives + outbound propellant + its tank",
         lambda v: v["m_at_asteroid_kg"] + v["m_outbound_prop_kg"] + v["m_tank_outbound_kg"]),
    Line("Mass", "Engine burn time, years", "ep_thrust_yr",
         "all the fuel aboard at the power bought; no longer than the run says",
         _burn_years, at_most=True),
    Line("Cost", "Hardware", "hardware_cost_usd", "rig + capsule + power + propulsion + tanks",
         lambda v: sum(v[c] for c in HARDWARE)),
    Line("Cost", "Total", "total_cost_usd", "every line of the ledger + contingency",
         lambda v: sum(v[c] for c in BASE) + v["contingency_cost_usd"]),
    Line("Cost", "Total, by when it is paid", "total_cost_usd", "before + during + at the end",
         lambda v: v["upfront_cost_usd"] + v["ongoing_cost_usd"] + v["end_of_mission_cost_usd"]),
    Line("Sale", "Revenue", "gross_value_usd", "cargo x what a delivered kilogram fetched",
         lambda v: v["max_payload_kg"] * v["delivered_value_usd_per_kg"]),
    Line("Sale", "Profit", "profit_usd", "revenue - cost",
         lambda v: v["gross_value_usd"] - v["total_cost_usd"]),
    Line("Sale", "Cost of a kilogram", "usd_per_kg_cost", "cost / cargo",
         lambda v: v["total_cost_usd"] / v["max_payload_kg"]),
]


def worked(row: pd.Series) -> pd.DataFrame:
    """Each line: what the run wrote, what comes out again, and whether they agree.

    `agrees` is None where the row lacks a figure, which is never a pass: an older
    file or a small copy leaves columns out.  A cost of capital, charged on top of
    the ledger, does show as a total that disagrees.
    """
    values = {k: (None if pd.isna(v) else v) for k, v in row.items()}
    out = []
    for line in LINES:
        if line.again is _burn_years and values.get("is_electric") in (False, "False", 0.0):
            continue                    # a chemical engine is not sized on time
        wrote, again = values.get(line.column), None        # type: Any, Optional[float]
        try:
            again = float(line.again(values))
        except (KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError):
            pass
        agrees = None
        if wrote is not None and again is not None:
            slack = CLOSE * abs(float(wrote))
            if line.again is _mix_kg:
                slack += 0.5 * len(str(values["payload_mix"]).split("; ")) + 1e-6
            if line.at_most:            # the sizing loop settles to a hundredth
                agrees = bool(again <= 1.01 * float(wrote))
            else:
                agrees = bool(abs(float(wrote) - again) <= slack)
        out.append((line.group, line.figure, wrote, again, agrees, line.how))
    frame = pd.DataFrame(out, columns=["group", "figure", "the run wrote", "worked out again",
                                       "agrees", "how"])
    # as Python's own True, False and None, which a column of booleans is not
    frame["agrees"] = pd.Series([line[4] for line in out], dtype=object)
    return frame
