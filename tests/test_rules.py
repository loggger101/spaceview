"""The package's own rules, by the checks the family shares (`samebytes`)."""
import os

import pytest
from samebytes import docs, source

import spaceview

PKG = os.path.dirname(os.path.abspath(spaceview.__file__))
ROOT = os.path.dirname(PKG)
SOURCES = sorted(os.path.join(PKG, f) for f in os.listdir(PKG) if f.endswith(".py"))
# What prints to a console; the page's words go to a browser.
PRINTS = [p for p in SOURCES if os.path.basename(p) in ("__main__.py", "small.py", "columns.py")]
DOCS = ["README.md", "CLAUDE.md", "CHANGELOG.md"]


def test_sources_found():
    """The rules below read real files, not an empty directory."""
    assert {os.path.basename(p) for p in SOURCES} >= {"__init__.py", "__main__.py", "page.py",
                                                     "small.py"} and len(PRINTS) == 3


@pytest.mark.parametrize("path", PRINTS, ids=os.path.basename)
def test_what_is_printed_is_ascii(path):
    """Windows picks cp1252 for a redirected stdout."""
    assert source.non_ascii(ROOT, [path]) == ([], 1)


@pytest.mark.parametrize("path", SOURCES, ids=os.path.basename)
def test_every_definition_has_a_docstring(path):
    """The page is mostly decisions; one without its reason gets undone."""
    bad, _ = source.docstrings(ROOT, [path])
    assert bad == []


def test_version_is_the_one_pyproject_reads():
    """pyproject.toml takes its version from `spaceview.__version__`."""
    assert source.version_written_once(ROOT, "spaceview") == ([], 1)


def test_the_docs_hold_together():
    """Links resolve, and tables and headings are whole."""
    links, _ = docs.links(ROOT, DOCS)
    structure, n = docs.structure(ROOT, DOCS)
    assert links + structure == [] and n == len(DOCS)


def test_git_pins_agree():
    """Every `github.com/loggger101/<repo>@<ref>` names one ref per repository, and
    the README installs this version."""
    files = ["pyproject.toml", ".github/workflows/tests.yml", "README.md", "CLAUDE.md"]
    bad, n = docs.pins(ROOT, files, "loggger101")
    assert bad == [] and n >= 3, "; ".join(bad)
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        assert "spaceview@v%s" % spaceview.__version__ in fh.read()
