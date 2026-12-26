"""The small copy: every body, the best of them in full, and the orbits."""
import csv
import gzip

import pytest

from spaceview import small
from spaceview.columns import DETAIL, FROM_CATALOG, PROVENANCE, TABLE

HEAD = ["designation", "name", "total_cost_usd", "gross_value_usd", "semi_major_axis_au",
        "launch_cost_usd", "payload_mix", "fairing_volume_m3", "catalog_date",
        "pipeline_version"]
ROWS = [["2018 DT", "", "5.10", "1.0", "1.30", "1.5000", "ice 3 kg; iron 4 kg", "9", "d", "v"],
        ["433", "Eros", "9.0", "1.0", "1.4580000000000002", "2.5", "", "9", "d", "v"],
        ["1 A", "", "1.0", "0", "2.0", "7", "", "9", "d", "v"],
        ["7", "Iris", "2.0", "1.0", "2.386", "8", "stone 1 kg", "9", "d", "v"]]


def _write(path, header, rows):
    """A CSV as the model writes one."""
    with open(path, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh, lineterminator="\r\n").writerows([header, *rows])
    return str(path)


def _read(path):
    """A small copy as a list of dicts."""
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture
def result(tmp_path):
    """Four bodies; one has no value, so no rank."""
    return _write(tmp_path / "result.csv", HEAD, ROWS)


def catalog_of(tmp_path, change=None, drop=None):
    """The catalog those bodies are in, with one more that the run left out."""
    header = ["designation", "semi_major_axis_au", *FROM_CATALOG, "albedo"]
    rows = [[r[0], r[4], *("%s of %s" % (c, r[0]) for c in FROM_CATALOG), "0.1"]
            for r in ROWS + [["left out", "", "", "", "3.0"]] if r[0] != drop]
    for row in rows:
        if change and row[0] == change[0]:
            row[1] = change[1]
    return _write(tmp_path / "catalog.csv", header, rows[::-1])


def test_every_body_is_there_and_the_best_are_in_full(result, tmp_path):
    out = tmp_path / "small.csv.gz"
    got = small.write(result, catalog_of(tmp_path), str(out), best=2)
    rows = {r["designation"]: r for r in _read(out)}
    assert got["rows"] == 4 and got["detailed"] == 2
    assert list(rows) == [r[0] for r in ROWS]
    # 7 at 2.0 and 2018 DT at 5.1 are the best; 1 A has no value and no rank.
    assert [rows[b]["launch_cost_usd"] for b in ("7", "2018 DT", "433", "1 A")] == [
        "8", "1.5000", "", ""]
    assert rows["2018 DT"]["payload_mix"] == "ice 3 kg; iron 4 kg"
    assert rows["433"]["semi_major_axis_au"] == "1.4580000000000002"
    assert rows["433"]["eccentricity"] == "eccentricity of 433"
    assert rows["433"]["pipeline_version"] == "v"
    assert "fairing_volume_m3" not in rows["433"] and "albedo" not in rows["433"]


def test_the_same_files_give_the_same_bytes(result, tmp_path):
    a, b = tmp_path / "a.csv.gz", tmp_path / "b.csv.gz"
    for out in (a, b):
        small.write(result, catalog_of(tmp_path), str(out))
    assert a.read_bytes() == b.read_bytes()


@pytest.mark.parametrize("wrong, words", [
    (dict(change=("433", "1.4581")), "433 is at 1.4581 AU there"),
    (dict(change=("433", "")), "433 is at  AU there"),
    (dict(drop="433"), "it has no 433")])
def test_another_builds_catalog_is_refused(result, tmp_path, wrong, words):
    with pytest.raises(small.SmallCopyError, match=words):
        small.write(result, catalog_of(tmp_path, **wrong), str(tmp_path / "s.csv.gz"))
    assert not list(tmp_path.glob("s.csv.gz*"))


@pytest.mark.parametrize("header, rows, words", [
    (HEAD, [], "no rows"), (HEAD, ROWS + [ROWS[0]], "2018 DT twice"),
    (HEAD[:3], [], "has no gross_value_usd")])
def test_what_is_not_a_result_is_refused(tmp_path, header, rows, words):
    bad = _write(tmp_path / "bad.csv", header, rows)
    with pytest.raises(small.SmallCopyError, match=words):
        small.write(bad, catalog_of(tmp_path), str(tmp_path / "s.csv.gz"))


def test_a_copy_that_does_not_read_back_is_not_kept(result, tmp_path, monkeypatch):
    monkeypatch.setattr(small, "_sha_inside", lambda path: "another")
    with pytest.raises(small.SmallCopyError, match="does not read back"):
        small.write(result, catalog_of(tmp_path), str(tmp_path / "s.csv.gz"))
    assert not list(tmp_path.glob("s.csv.gz*"))


def test_the_command_says_what_it_made(result, tmp_path, capsys):
    out = str(tmp_path / "s.csv.gz")
    assert small.main([result, catalog_of(tmp_path), out]) == 0
    assert "4 bodies, 3 of them in full" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        small.main([result, catalog_of(tmp_path), out])
    assert "there already" in capsys.readouterr().err


def test_no_column_is_in_two_lists():
    """One in both would be blanked or kept by whichever list was asked first."""
    groups = [set(TABLE), set(DETAIL), set(FROM_CATALOG), set(PROVENANCE)]
    assert sum(map(len, groups)) == len(set().union(*groups))
