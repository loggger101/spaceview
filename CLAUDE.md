# CLAUDE.md: working in this repo

One page, `spaceview/page.py`, and what makes a file for it. README.md says what it
shows and how to open it.

| file | is the authority for |
|---|---|
| `spaceview/columns.py` | what the page reads and calls it; a small copy is made from these lists |
| `spaceview/small.py` | the small copy's format |
| `NOTICE` | the code adapted from skyfield |

- **The page imports nothing of the model**, so it opens any release's file on any
  machine (`tests/test_page.py` puts the packages out of reach). What it knows of
  the model is typed here and held from the other side: economicspace's tests hold
  `A_MARS_AU` to the model's.
- **A column the page reads goes on a list in `columns.py`**, or a small copy will
  not have it. A test finds one that is not.
- **`spaceview`, `columns` and `small` load neither Streamlit nor pandas**:
  spaceruns makes a small copy on a machine that may show nothing.
- **The cost lines add up to the total.** `hardware_cost_usd` is the sum of its
  parts, `rig_terminal_value_usd` is already off the rig's cost, `tanker_cost_usd`
  already in the launch's: as lines of their own each is counted twice.
- **A small copy's value is the text it was read as.** Never parse and write one.
- **Every chart and table states its `width`.** Streamlit's default changed once,
  and drew the orbits as ovals. The orbit panels are `width="content"` with
  `autosize="pad"`, equal sides on one shared domain.
- A layered chart needs `resolve_scale(color="independent")`, and `mark_bar` on a
  log scale draws nothing.
- `usecols` intersects the header first. A blank name is NaN, which is true, so
  read a cell through `_cell`.
- The minimum Streamlit in `pyproject.toml` is the first with every setting the page
  uses; CI runs that one and the newest. economicspace's `requirements-ui.txt` asks
  for the same.
- What prints to a console is ASCII; the page's words go to a browser.
- `.githooks/` is samebytes' (opt in with `git config core.hooksPath .githooks`).
  Never `git stash`, and never commit a `*-DESKTOP-*` file: this tree may live in a
  synced folder.
