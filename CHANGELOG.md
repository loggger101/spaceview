# Changelog

## v0.2.0 (2027-01-01)

- **A mission's masses show its mining rig** (`mining_rig_kg`), the size a run of calc
  1.52.0 or later chose for that body. An older result has no such column and shows
  what it did.
- **And the rest of what such a run chose**: what powers the mission, a load held below
  the most the ship could carry, the stage that lands the cargo on the Moon or Mars, and
  the longest the electric engine may burn.
- **What it is made of**: opening an asteroid shows every mineral of its type and every
  element in them, as shares of the asteroid, and how many kilograms of each one mission
  brings home. It needs the manifest beside the results of a run of calc 1.52.0 or later,
  and is left out without it. Beside such a run the broad groups no longer say
  that the rest of the asteroid is worth a floor.
- **The programme behind a mission**: how many missions, how many ships are built and
  how many flights are by a ship that flew before, how many launches fill one, and how
  many rigs follow one another.
- **The solar system as one economy**: a run to `solar_system` gets a tab with what all
  its programmes come to together, one by one, and what each hub needs, what it gets from
  asteroids and how large that made it. An asteroid that is opened shows what it came to at every hub.
- **Check this mission** works a body's own figures out again: twelve of them, its masses,
  its costs, its sale, and whether its engine is big enough for its fuel. It says which
  agree, and shows a figure the file lacks as not checked.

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
