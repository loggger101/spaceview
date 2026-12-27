"""Working a mission out again from its own row: it agrees when the row is right,
says so when any figure is not, and never passes what it could not read."""
import math

import pandas as pd
import pytest

from spaceview import check


@pytest.fixture
def row():
    """A mission made up here to add up, by the same rules as a run's."""
    v = dict(payload_mix="nickel-iron 1,200kg; water 300kg", max_payload_kg=1500.3,
             m_dry_return_kg=700.0, tps_mass_kg=90.0, m_tank_return_kg=12.0,
             ep_return_unit_kg=400.0, isp_s=2000.0, dv_ret_effective_m_s=3300.0,
             dv_out_m_s=7500.0, hardware_total_kg=3800.0, isru_plant_kg=0.0,
             isru_return=False, m_tank_outbound_kg=20.0)
    burn = lambda dv: math.exp(dv / (2000.0 * check.G0_M_S2)) - 1.0
    v["m_return_prop_kg"] = (1500.3 + 700.0 + 90.0 + 12.0 + 400.0) * burn(3300.0)
    v["m_at_asteroid_kg"] = 3800.0 + 700.0 + 90.0 + 12.0 + v["m_return_prop_kg"]
    v["m_outbound_prop_kg"] = (v["m_at_asteroid_kg"] + 20.0) * burn(7500.0)
    v["m_launch_kg"] = v["m_at_asteroid_kg"] + v["m_outbound_prop_kg"] + 20.0
    v.update(is_electric=True, thruster_efficiency=0.6, ep_thrust_yr=3.0)
    v["ep_power_w"] = (0.5 * (v["m_return_prop_kg"] + v["m_outbound_prop_kg"])
                       * (2000.0 * check.G0_M_S2) ** 2 / (0.6 * 3.0 * 365.25 * 86400.0))
    v.update({c: 1e6 * (i + 1) for i, c in enumerate(check.HARDWARE + check.BASE)})
    v["hardware_cost_usd"] = sum(v[c] for c in check.HARDWARE)
    v["contingency_cost_usd"] = 0.2 * sum(v[c] for c in check.BASE)
    v["total_cost_usd"] = 1.2 * sum(v[c] for c in check.BASE)
    v.update(upfront_cost_usd=0.7 * v["total_cost_usd"], ongoing_cost_usd=0.2 * v["total_cost_usd"],
             end_of_mission_cost_usd=0.1 * v["total_cost_usd"], delivered_value_usd_per_kg=5e4)
    v["gross_value_usd"] = 1500.3 * 5e4
    v["profit_usd"] = v["gross_value_usd"] - v["total_cost_usd"]
    v["usd_per_kg_cost"] = v["total_cost_usd"] / 1500.3
    return pd.Series(v)


def test_a_row_that_adds_up_agrees_on_every_line(row):
    assert list(check.worked(row)["agrees"]) == [True] * len(check.LINES)


@pytest.mark.parametrize("line", check.LINES, ids=lambda line: line.figure)
def test_each_line_notices_its_own_figure_being_wrong(row, line):
    """Out by a thousandth, or by more than the mix's rounding."""
    row[line.column] = row[line.column] * (0.9 if line.at_most else 1.001) + (not line.at_most)
    lines = check.worked(row).set_index("figure")
    assert lines.loc[line.figure, "agrees"] is False


def test_propellant_made_there_does_not_ride_out(row):
    row["isru_return"] = True
    lines = check.worked(row).set_index("figure")
    assert lines.loc["Arriving at the asteroid", "agrees"] is False


@pytest.mark.parametrize("blank", [None, float("nan")])
def test_a_figure_that_is_not_there_is_never_a_pass(row, blank):
    row["m_tank_return_kg"] = blank
    lines = check.worked(row).set_index("figure")
    for figure in ("Return propellant", "Arriving at the asteroid"):
        assert lines.loc[figure, "agrees"] is None
    assert check.worked(pd.Series({"designation": "433"}))["agrees"].isna().all()


def test_an_engine_too_small_for_its_fuel_is_caught(row):
    """As a mission that makes its return fuel there was sized at calc 1.51.0."""
    row["ep_power_w"] /= 5.0
    lines = check.worked(row).set_index("figure")
    assert lines.loc["Engine burn time, years", "agrees"] is False
    assert lines.loc["Engine burn time, years", "worked out again"] == pytest.approx(15.0)
    row["is_electric"] = False
    assert "Engine burn time, years" not in set(check.worked(row)["figure"])
