"""An asteroid by mineral and by element, and what of each a mission loads."""
import json

import pytest

from spaceview import made_of

MADE = {"classes": {"C": {"olivine (Mg)": 0.3, "olivine (Fe)": 0.1, "water": 0.5, "taenite": 0.1}},
        "minerals": {"olivine (Mg)": {"sold_as": "olivine", "elements": {"magnesium": 1.0}},
                     "olivine (Fe)": {"sold_as": "olivine", "elements": {"iron": 1.0}},
                     "taenite": {"sold_as": "nickel-iron", "elements": {"iron": 0.8, "nickel": 0.2}},
                     "water": {"sold_as": "water", "elements": {"oxygen": 0.75, "hydrogen": 0.25}}}}


def shown(mix, load_kg=0.0):
    """Both tables, by name."""
    minerals, elements = made_of.tables(MADE, "C", mix, load_kg)
    return minerals.set_index("mineral"), elements.set_index("element")


def test_a_good_is_shared_among_the_minerals_it_is():
    minerals, elements = shown("water 1,000kg; olivine 400kg")
    assert list(minerals.index)[0] == "water"                       # most of it first
    assert minerals["loaded, kg"].to_dict() == pytest.approx(
        {"water": 1000.0, "olivine (Mg)": 300.0, "olivine (Fe)": 100.0, "taenite": 0.0})
    assert elements["loaded, kg"].to_dict() == pytest.approx(
        {"oxygen": 750.0, "hydrogen": 250.0, "magnesium": 300.0, "iron": 100.0, "nickel": 0.0})
    assert elements["share"].sum() == pytest.approx(1.0) == minerals["share"].sum()
    assert elements.loc["iron", "share"] == pytest.approx(0.18)


def test_what_the_asteroid_has_none_of_is_a_line_of_its_own():
    minerals, _ = shown("water 1,000kg; platinum 3kg")
    assert minerals.loc["platinum", "share"] == 0.0 and minerals["loaded, kg"].sum() == 1003.0


def test_a_mineral_named_in_the_mix_is_itself():
    minerals, _ = shown("taenite 50kg")
    assert minerals.loc["taenite", "loaded, kg"] == 50.0 == minerals["loaded, kg"].sum()


@pytest.mark.parametrize("mix", [None, "", float("nan")])
def test_a_raw_load_is_the_asteroid_as_it_is(mix):
    minerals, _ = shown(mix, 200.0)
    assert minerals["loaded, kg"].to_dict() == pytest.approx(
        {"water": 100.0, "olivine (Mg)": 60.0, "olivine (Fe)": 20.0, "taenite": 20.0})


def test_a_class_it_lacks_shows_nothing():
    assert made_of.tables(MADE, "S", "water 1kg") is None is made_of.tables(MADE, None, "")


def test_the_record_is_the_manifest_beside_the_file(tmp_path):
    for name in ("cell.csv", "cell.csv.gz"):
        assert made_of.record(str(tmp_path / name)) is None
    beside = tmp_path / "cell.manifest.json"
    for text in ("not json", "[]", json.dumps({"file": {}}), json.dumps({"makeup": None}),
                 json.dumps({"makeup": {"classes": {}, "minerals": {}}})):
        beside.write_text(text, encoding="utf-8")
        assert made_of.record(str(tmp_path / "cell.csv.gz")) is None, text
    beside.write_text(json.dumps({"makeup": MADE}), encoding="utf-8")
    assert made_of.record(str(tmp_path / "cell.csv")) == MADE
    assert made_of.record(str(tmp_path / "cell.csv.gz")) == MADE
