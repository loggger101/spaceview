# Changelog

## Unreleased

- **A mission's masses show its mining rig** (`mining_rig_kg`), the size a run of calc
  1.52.0 or later chose for that body. An older result has no such column and shows
  what it did.

## v0.1.2 (2026-12-26)

- **The two orbit charts no longer lie over each other in a narrow window.** Each has
  a fixed size, which its half of the page can be smaller than; they go one under the
  other when there is no room side by side.

## v0.1.1 (2026-12-26)

- **The first use of Streamlit on a computer no longer stops at a question.** It asked
  in the terminal for an email address, and opened nothing until it was answered.

## v0.1.0 (2026-12-26)

First release: the Results page of economicspace's dashboard (`results_view.py`
and `orbital.py`, as of economicspace 24fb4f1), with their history.

What changed in moving it:

- **The costs of one mission add up.** The table listed the hardware's total
  beside the rig, capsule, power system and propulsion stage it is the sum of,
  listed the rig's resale although it is already off the rig's cost, and left out
  the tanks. Each cost is now there once: over the first 100,000 rows of three
  full results the lines come to the total within 1 part in 10^15. A share of the
  total also reads as a percentage, where 29% had read as 0.3%.
- **The orbits are round again.** Streamlit came to stretch a chart to its column
  by default, so Mars's circle was drawn as an oval.
- **`width=` replaces `use_container_width`**, which Streamlit is removing. The
  oldest Streamlit that takes it everywhere the page needs it is 1.51.
- **A small copy opens on its own.** `spaceview.small` makes one a quarter of the
  size of a full result, with the orbits in it, so the 500 MB catalog is not
  needed to draw them.
- **`python -m spaceview FILE`** opens a file, on this machine only, and says which
  release wrote it.
