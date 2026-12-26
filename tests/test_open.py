"""`python -m spaceview FILE`: what it starts, and the page it comes up with."""
import os
import subprocess
import sys

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import spaceview
from spaceview import __main__ as opener


@pytest.fixture
def results(tmp_path):
    """One body, as a release of the model wrote it."""
    path = tmp_path / "cell.csv.gz"
    pd.DataFrame({"designation": ["433"], "gross_value_usd": [1.0], "total_cost_usd": [9.0],
                  "pipeline_version": ["1.50.1"], "catalog_date": ["2026-12-25"]}
                 ).to_csv(path, index=False)
    return str(path)


def _open(monkeypatch, *argv):
    """What Streamlit shows for those arguments."""
    monkeypatch.setattr(sys, "argv", [opener.APP, *argv])
    return AppTest.from_file(opener.APP, default_timeout=120).run()


def test_it_starts_streamlit_on_the_file(results, monkeypatch):
    ran = []
    monkeypatch.setattr(opener.subprocess, "call", lambda cmd: ran.append(cmd) or 0)
    assert opener.main([results, "--port", "8600"]) == 0
    assert ran[0][1:5] == ["-m", "streamlit", "run", opener.APP]
    assert ran[0][5:] == ["--server.address", "localhost", "--server.port", "8600", "--",
                          os.path.abspath(results)]


def test_a_file_that_is_not_there_is_named(capsys):
    with pytest.raises(SystemExit):
        opener.main(["nothing.csv.gz"])
    assert "there is no file nothing.csv.gz" in capsys.readouterr().err


def test_the_page_says_which_release_wrote_the_file(results, monkeypatch):
    at = _open(monkeypatch, results)
    assert not at.exception and at.title[0].value == "cell.csv.gz"
    assert "Stage 4 1.50.1, written 2026-12-25." in [c.value for c in at.caption]


def test_a_missing_file_is_named_on_the_page(monkeypatch):
    assert "gone.csv" in _open(monkeypatch, "gone.csv").error[0].value


def test_it_runs_as_a_command():
    ran = subprocess.run([sys.executable, "-m", "spaceview", "--version"],
                         capture_output=True, text=True, timeout=60)
    assert ran.stdout.strip() == "spaceview " + spaceview.__version__


@pytest.mark.parametrize("module", ["spaceview", "spaceview.columns", "spaceview.small"])
def test_a_small_copy_is_made_without_streamlit(module):
    """What publishes a run asks for these, on a machine that may show nothing."""
    code = "import sys, %s; print({'streamlit', 'pandas', 'numpy'} & set(sys.modules))" % module
    ran = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         timeout=60)
    assert ran.stdout.strip() == "set()", ran.stderr
