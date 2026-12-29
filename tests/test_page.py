"""The page, opened as Streamlit opens it on files made here, with every package
of the pipeline out of reach.

    python -m pytest
"""
import hashlib
import json
import logging
import sys

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from spaceview import columns, economy, page

# A result is opened on a machine that may have none of these.
PIPELINE = ("master", "modules", "run_pipeline", "ui_meta", "spacecost", "spacevalue",
            "spacemission")


class Apart:
    """Refuse the pipeline to whatever imports it."""

    def find_spec(self, name, path=None, target=None):
        """No module of that name."""
        if name.split(".")[0] in PIPELINE:
            raise ModuleNotFoundError("out of reach: " + name, name=name)


@pytest.fixture(autouse=True)
def apart(monkeypatch):
    """Put the pipeline out of reach."""
    monkeypatch.setattr(sys, "meta_path", [Apart()] + sys.meta_path)


@pytest.fixture
def results(tmp_path):
    """Two bodies, the better of them with no name, as most have none."""
    path = tmp_path / "cell.csv.gz"
    pd.DataFrame({
        "designation": ["2018 DT", "433"], "name": [None, "Eros"],
        "spectral_type": ["C", "S"], "viable": [False, False],
        "gross_value_usd": [1e9, 1e9], "total_cost_usd": [5e9, 9e9],
        "profit_usd": [-4e9, -8e9], "vehicle": ["New Glenn", "Starship"],
        "propellant": ["Iodine", None], "max_payload_kg": [1000.0, None],
        "semi_major_axis_au": [1.3, 1.458], "rendezvous_apsis": ["perihelion", "aphelion"],
        "dv_out_m_s": [5000.0, 6000.0],
        "launch_cost_usd": [1e9, 2e9], "hardware_cost_usd": [3.5e9, 6e9],
        "mining_rig_cost_usd": [2e9, 3e9], "capsule_cost_usd": [1e9, 2e9],
        "tank_cost_usd": [5e8, 1e9], "contingency_cost_usd": [5e8, 1e9],
        "rig_terminal_value_usd": [7e8, 7e8],
    }).to_csv(path, index=False)
    return path


ORBITS = {"eccentricity": [0.2, 0.223], "inclination_deg": [5.0, 10.8],
          "longitude_asc_node_deg": [10.0, 304.3], "arg_perihelion_deg": [20.0, 178.9],
          "orbit_condition_code": [7.0, 0.0], "observation_arc_days": [32.0, 46582.0],
          "n_observations": [40.0, 9130.0], "spectral_type_source": ["albedo", "source"]}


@pytest.fixture
def small(results):
    """The same as a small copy: the orbits are in the file itself."""
    frame = pd.read_csv(results, dtype={"designation": str}).assign(**ORBITS)
    frame.loc[1, ["launch_cost_usd", "tank_cost_usd"]] = None
    frame.to_csv(results, index=False)
    return results


@pytest.fixture
def catalog(tmp_path):
    """A catalog of the two bodies."""
    path = tmp_path / "asteroid_catalog.csv"
    pd.DataFrame({"designation": ["2018 DT", "433"], "semi_major_axis_au": [1.3, 1.458],
                  **ORBITS}).to_csv(path, index=False)
    return path


def opened(results, catalog="", ok=True):
    """The page as it comes up on `results`."""
    at = AppTest.from_string(
        "from spaceview.page import page\npage(%r, %r)\n" % (str(results), str(catalog)),
        default_timeout=120)
    at.run()
    assert not at.exception, at.exception
    return at


def charts(at):
    """The charts that were drawn, as Vega-Lite is told them."""
    return [json.loads(c.proto.spec) for kind in ("vega_lite_chart", "arrow_vega_lite_chart")
            for c in at.get(kind)]


def said(at):
    """Every caption and heading, as one text."""
    return " ".join(m.value for m in list(at.caption) + list(at.markdown))


def test_it_opens_a_compressed_archive_without_the_pipeline(results):
    at = opened(results)
    shown = {m.label: m.value for m in at.metric}
    assert shown["Asteroids evaluated"] == "2"
    assert shown["Best cost / revenue"].startswith("5.00")


def test_a_body_with_no_name_goes_by_its_designation(results):
    at = opened(results)
    assert {m.label: m.value for m in at.metric}["Best target"] == "2018 DT"
    target = next(box for box in at.selectbox if box.label == "Target")
    assert "2018 DT" in target.options[0] and "Eros" in target.options[1]


def test_what_a_mission_chose_for_itself_is_shown(results):
    frame = pd.read_csv(results, dtype={"designation": str})
    frame["power_source"], frame["load_limit_kg"] = ["fission", "solar"], [None, 900.0]
    frame["landing_stage_kg"], frame["ep_burn_limit_yr"] = [5342.6, 0.0], [5.87, None]
    frame.to_csv(results, index=False)
    at = opened(results)
    shown = " ".join(d.value.to_string() for d in at.dataframe)
    for words in ("nuclear reactor", "all the ship can carry", "Landing stage", "5342.6",
                  "5.87"):
        assert words in shown, words
    frame["power_source"], frame["load_limit_kg"] = "something new", 900.0
    frame.to_csv(results, index=False)
    shown = " ".join(d.value.to_string() for d in opened(results).dataframe)
    assert "something new" in shown and "held down to 900 kg" in shown


MAKEUP = {"classes": {"C": {"olivine (Mg)": 0.3, "olivine (Fe)": 0.1, "water": 0.6}},
          "minerals": {"olivine (Mg)": {"sold_as": "olivine", "elements": {"magnesium": 1.0}},
                       "olivine (Fe)": {"sold_as": "olivine", "elements": {"iron": 1.0}},
                       "water": {"sold_as": "water",
                                 "elements": {"oxygen": 0.75, "hydrogen": 0.25}}}}


def test_a_body_is_shown_by_mineral_and_by_element(results):
    frame = pd.read_csv(results, dtype={"designation": str})
    frame["comp_class"], frame["payload_mix"] = ["C", "S"], "water 1,000kg; olivine 400kg"
    frame["programme_missions"], frame["ships_built"] = 6.0, 2.0
    frame["reflown_share"], frame["launches_per_ship"] = 2.0 / 3.0, 3.0
    frame["hold_pieces"] = 2.0
    frame.to_csv(results, index=False)
    assert "What it is made of" not in said(opened(results))        # no manifest beside it
    beside = results.parent / "cell.manifest.json"
    beside.write_text(json.dumps({"makeup": MAKEUP}), encoding="utf-8")
    at = opened(results)
    assert "What it is made of" in said(at) and "type C" in said(at)
    shown = " ".join(d.value.to_string() for d in at.dataframe)
    assert "olivine (Fe)" in shown and "hydrogen" in shown
    assert "6 missions; 2 ships built, 67% of the flights" in shown
    assert "3 launches to load and fuel each; a hold in 2 pieces" in shown
    at.selectbox[-1].set_value(1).run()                              # an S, which it lacks
    assert not at.exception and "What it is made of" not in said(at)


def economy_beside(results, **wrong):
    """The files a solar system run leaves beside `results`, and the manifest that names them."""
    tables = {"programmes": pd.DataFrame({
        "picked": [1, 2, 3], "delivery_destination": ["leo", "geo", "leo"],
        "designation": ["433", "2018 DT", "69260"], "ratio": [3.0, 2.5, 9.0],
        "economy_ratio": [3.0, 2.75, 4.5], "vehicle": "Starship",
        "payload_dominant_phase": "water"}),
        "hubs": pd.DataFrame({
            "hub": ["leo", "geo"], "hub_size": [1.25, 1.0], "market": "in-space propellant",
            "wanted_kg_per_yr": [100.0, 200.0], "supplied_kg_per_yr": [50.0, 20.0],
            "from_asteroids": [0.5, 0.1], "otherwise_from": "Earth"})}
    files = {}
    for name, table in tables.items():
        raw = table.to_csv(index=False).encode("utf-8")
        (results.parent / f"economy_{name}.csv").write_bytes(raw)
        files[name] = {"name": f"economy_{name}.csv", "sha256": hashlib.sha256(raw).hexdigest()}
    (results.parent / "cell.manifest.json").write_text(json.dumps({"economy": dict({
        "hubs": ["leo", "geo", "gto"], "programmes": 3, "best_programmes": 2,
        "best_ratio": 2.75, "files": files}, **wrong)}), encoding="utf-8")


def test_the_solar_system_has_a_tab_of_its_own(results):
    economy_beside(results)
    at = opened(results)
    shown = {m.label: m.value for m in at.metric}
    assert shown["Best cost / revenue, all together"].startswith("2.75")
    assert shown["With this many programmes"] == "2 of 3"
    assert shown["Hubs served by then"] == "2 of 3"
    tables = " ".join(d.value.to_string() for d in at.dataframe)
    assert "69260 " in tables and "in-space propellant" in tables and "50.0" in tables
    assert "size, was 1" in tables and "1.25" in tables


def test_another_runs_economy_is_not_shown(results):
    """A run to one place leaves the files there: its manifest does not name them."""
    economy_beside(results)
    (results.parent / "economy_hubs.csv").write_text("hub,market\nleo,water\n")
    assert economy.record(str(results)) is None
    economy_beside(results)
    assert economy.record(str(results))["best_ratio"] == 2.75
    (results.parent / "cell.manifest.json").write_text("{}")
    assert economy.record(str(results)) is None
    assert "all together" not in " ".join(m.label for m in opened(results).metric)


def test_an_asteroid_says_what_it_came_to_at_every_hub(results):
    frame = pd.read_csv(results, dtype={"designation": str})
    assert "At each hub" not in said(opened(results))
    frame["ratio_at_leo"], frame["ratio_at_geo"] = [7.0, 9.0], [5.0, None]
    frame.to_csv(results, index=False)
    at = opened(results)
    assert "At each hub" in said(at)
    hubs = economy.at_each_hub(frame.iloc[0])
    assert list(hubs["hub"]) == ["geo", "leo"] and list(hubs["cost / revenue"]) == [5.0, 7.0]
    assert economy.at_each_hub(frame.iloc[1])["cost / revenue"].isna().tolist() == [False, True]


@pytest.mark.parametrize("full, words", [(True, "that is what is sold"),
                                         (False, "bulk-silicate floor"),
                                         (None, "bulk-silicate floor")])
def test_the_broad_groups_say_what_the_rest_of_the_rock_is_worth(results, full, words):
    """Since calc 1.52.0 a run may name and price all of an asteroid."""
    frame = pd.read_csv(results, dtype={"designation": str}).assign(full_makeup=full)
    frame.to_csv(results, index=False)
    at = opened(results)
    both = ("that is what is sold", "bulk-silicate floor")
    assert [w for w in both if w in said(at)] == [words]


def test_a_column_the_file_lacks_reads_as_absent(results):
    frame = pd.read_csv(results, dtype={"designation": str})
    frame[["designation", "gross_value_usd", "total_cost_usd"]].to_csv(results, index=False)
    at = opened(results)
    text = [m.value for m in at.metric] + [m.value for m in at.markdown]
    assert not [t for t in text if "nan" in str(t).split()]


@pytest.mark.parametrize("make, words", [
    (lambda p: p.unlink(), "No profitability catalog"),
    (lambda p: pd.DataFrame({"designation": []}).to_csv(p, index=False), "empty")])
def test_a_file_with_nothing_in_it_says_so(results, make, words):
    make(results)
    at = opened(results)
    assert words in " ".join(m.value for m in list(at.info) + list(at.warning))


def test_the_cost_lines_add_up_to_the_total(results):
    """Hardware is the sum of its parts and the rig's cost is less its resale: with
    either as a line of its own, the shares come to more than the whole."""
    row = page.load_results(str(results), 0.0).iloc[0]
    lines = page._cost_lines(row)
    assert lines["usd"].sum() == pytest.approx(row["total_cost_usd"])
    assert lines["share"].sum() == pytest.approx(1.0)
    assert "Not broken out here" not in set(lines["line"])
    assert dict(zip(lines["line"], lines["share"]))["Propellant tanks"] == pytest.approx(0.1)


def test_a_cost_the_lines_leave_out_is_a_line_of_its_own(results):
    row = page.load_results(str(results), 0.0).iloc[0].drop("tank_cost_usd")
    lines = page._cost_lines(row)
    assert dict(zip(lines["line"], lines["usd"]))["Not broken out here"] == pytest.approx(5e8)
    assert lines["share"].sum() == pytest.approx(1.0)


def test_the_orbit_comes_from_the_catalog(results, catalog):
    without, with_one = opened(results), opened(results, catalog)
    assert "needs the Stage 1 catalog" in said(without)
    assert "Where it is" in said(with_one)
    orbits = [c for c in charts(with_one) if "Edge" in str(c) or "ecliptic" in str(c)]
    assert len(orbits) == 2 and len(charts(with_one)) == len(charts(without)) + 2
    # Square, or a circle is drawn as an oval.
    assert all(c["width"] == c["height"] and c["autosize"] in ("pad", {"type": "pad"})
               for c in orbits)
    assert "Catalog provenance: 50%" in with_one.expander[0].label


def test_the_orbits_are_a_row_that_wraps():
    """Each has a fixed size: in a column narrower than that it lies over the next one."""
    code = open(page.__file__, encoding="utf-8").read()
    assert code.count("width=\"content\")") == 2
    row = code.split("with st.container(horizontal=True):")[1].split("st.caption(")[0]
    assert row.count("width=\"content\")") == 2


def test_a_small_copy_needs_no_catalog(small):
    at = opened(small)
    assert "Where it is" in said(at)
    assert {m.label: m.value for m in at.metric}["Observation arc"] == "32 days"
    assert "The bodies in this file: 50%" in at.expander[0].label
    assert "terms of the best 1 only" in said(at)


def test_a_whole_file_is_not_called_a_small_copy(results):
    assert "small copy" not in said(opened(results))


def test_streamlit_has_nothing_to_complain_of(small, caplog):
    """It logs a deprecated setting each time one is used, and then drops it."""
    with caplog.at_level(logging.WARNING):
        opened(small)
    old = [r.getMessage() for r in caplog.records if "removed" in r.getMessage()
           or "deprecat" in r.getMessage().lower()]
    assert not old


def test_the_table_lists_no_more_than_a_small_copy_fills():
    """Its limit is typed in two files, and a small copy blanks what is past it."""
    import inspect

    from spaceview import small
    assert "max_value=%s," % format(small.BEST, "_") in inspect.getsource(page._render_table)


def test_every_column_the_page_names_is_listed():
    """A column read here and listed nowhere would be missing from a small copy."""
    import re
    listed = {*columns.TABLE, *columns.DETAIL, *columns.FROM_CATALOG, *columns.PROVENANCE}
    with open(page.__file__, encoding="utf-8") as fh:
        text = fh.read()
    named = set(re.findall(r'(?:_cell\(row, |row\.get\(|best\.get\(|row\[|view\[|ranked\[)'
                           r'["\']([a-z_]+)["\']', text))
    assert len(named) > 15 and named <= listed, named - listed


def test_every_chart_says_how_wide_it_is():
    """Streamlit's own default has changed once, and drew the orbits as ovals."""
    import ast
    with open(page.__file__, encoding="utf-8") as fh:
        calls = [n for n in ast.walk(ast.parse(fh.read())) if isinstance(n, ast.Call)
                 and getattr(n.func, "attr", "") in ("altair_chart", "dataframe")]
    widths = [{k.arg: getattr(k.value, "value", None) for k in n.keywords}.get("width")
              for n in calls]
    assert widths.count("content") == 2 and widths.count("stretch") == len(widths) - 2 > 5
