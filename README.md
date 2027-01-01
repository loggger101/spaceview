# spaceview

[![tests](https://github.com/loggger101/spaceview/actions/workflows/tests.yml/badge.svg)](https://github.com/loggger101/spaceview/actions/workflows/tests.yml)

Opens a results file of
[economicspace](https://github.com/loggger101/economicspace), an asteroid-mining
model, in the browser: every body ranked by what its mission costs over what it
earns, charted, and one at a time with its costs, masses and orbit.

It needs nothing of the model and none of its inputs. economicspace's dashboard
shows a run's results with the same page.

## Install

```bash
pip install "spaceview @ git+https://github.com/loggger101/spaceview@v0.2.0"
```

Python 3.10 or later, with pandas and Streamlit 1.51 or later.

## Open a published result

[spaceruns](https://github.com/loggger101/spaceruns/releases) publishes each full
run: the whole results, about 500 MB for one destination, and a small copy of
each, about a quarter of that, which is all this page needs. Download one and open
it:

```bash
gh release download results-run15 -R loggger101/spaceruns -p "cislunar*__small.csv.gz"
python -m spaceview cislunar__benef__search-on__calc-1.50.1__small.csv.gz
```

It is served to this machine only. `--port N` picks the port.

## Open any other

```bash
python -m spaceview FILE [CATALOG]
```

FILE is any results CSV the model wrote, `.gz` or not, whatever release wrote it;
a column it lacks reads as absent. CATALOG is the asteroid catalog that run read,
for the orbits and for how many classes were measured; without it, one named
`asteroid_catalog.csv` beside FILE is used, and with neither those two are left
out.

An asteroid you open also shows what it is made of, by mineral and by element, and
how much of each a mission brings home. That is read from the manifest the model
writes beside FILE (`FILE.manifest.json` in place of `.csv`), since calc 1.52.0.

From another Streamlit app:

```python
from spaceview.page import page

page("profitability_catalog.csv", "asteroid_catalog.csv")
```

## What it shows

- **Ranked table**: cost over value, ascending; 1.0 breaks even. Filter by class,
  search by name, choose columns, download what is left. Not ranked by profit:
  value is far below cost nearly everywhere, so a ranking by profit is a ranking
  by cost.
- **Charts**: cost over value against the Delta-v to get there, the best of each
  class, and what the search chose.
- **One asteroid**: its mission, its costs line by line, its masses, what it
  carries home, and its orbit beside Earth's and Mars's, with how well that orbit
  is known. A provisional one is flagged: the top of the ranking is enriched
  threefold in them.

It reads and draws. Every number is the file's, but for the ratio it ranks by and
each cost's share of the total.

## The small copy

`python -m spaceview.small RESULT CATALOG OUT.csv.gz` makes one. It has every
body, with the columns of the ranked table and the ones the page would otherwise
read from the catalog. The costs, masses and model terms of one mission are there
for the best 5,000 bodies and blank for the others: the table lists no more than
that, and the page opens the best 300.

Every value is the text the result or the catalog has, never a number rounded or
written again. The catalog has to be the one the run read, which is held to each
body's semi-major axis. `spaceview.columns` lists what goes in. This part needs
Python alone, without Streamlit or pandas.

## Develop

```bash
pip install -e ".[test]"
python -m pytest
```

The tests open the page as Streamlit does, with the model's packages out of
reach.

A release bumps `spaceview.__version__`, the one place the version is written, and
the tag in this file; adds a [CHANGELOG](CHANGELOG.md) entry; and tags `vX.Y.Z`.
economicspace and spaceruns pin the tag.

## Licence

MIT, see [LICENSE](LICENSE). The orbit routine is adapted from
[skyfield](https://github.com/skyfielders/python-skyfield), MIT, Copyright (c)
2013-2018 Brandon Rhodes: see [NOTICE](NOTICE). Drawing an orbit from its elements
follows [spacekit](https://github.com/typpo/spacekit) (MIT); no code of its is
here.

That covers the code. A results file carries the terms of the catalog behind it,
part of which is non-commercial; the release it was published in says which.
