"""The small copy of a results file: every body, a quarter of the size, and
everything the page shows, the orbits included.

    python -m spaceview.small RESULT CATALOG OUT.csv.gz

What the ranked table shows is there for every body, with the columns the page
would otherwise read from the catalog.  The costs, masses and model terms of one
mission (`columns.DETAIL`) are there for the best BEST bodies, and blank for the
rest: the page lists no more than that, and opens no more than 300.

A value is the text the result or the catalog has, never a number read and
written again.  Standard library only.
"""

import argparse
import csv
import gzip
import hashlib
import heapq
import math
import os
import sys

from spaceview.columns import DETAIL, FROM_CATALOG, NEEDED, PROVENANCE, TABLE

# As many as the table can list.
BEST = 5000
# A semi-major axis read from the result and from the catalog it came from.
SAME = 1e-9
_CHUNK = 1 << 20


class SmallCopyError(Exception):
    """These two files do not make a small copy."""


def _open(path):
    """A CSV, compressed or not, as its rows."""
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", newline="")
    return open(path, encoding="utf-8", newline="")


def _number(text):
    """A cell as a number, NaN when it is blank."""
    return float(text) if text else math.nan


def _ratio(cost, gross):
    """What the page ranks by: cost over value, and nothing without a value."""
    cost, gross = _number(cost), _number(gross)
    return cost / gross if gross > 0 else math.nan


def _places(header, wanted, path):
    """Where each of `wanted` is in a header; refused if one is not there."""
    gone = [c for c in wanted if c not in header]
    if gone:
        raise SmallCopyError("%s has no %s" % (path, ", ".join(gone)))
    return [header.index(c) for c in wanted]


def _bodies(result, best):
    """Each body's semi-major axis, and which rows are the best ones."""
    axes, ranked = {}, []
    with _open(result) as fh:
        rows = csv.reader(fh)
        at = _places(next(rows, []), NEEDED + ("semi_major_axis_au",), result)
        for n, row in enumerate(rows):
            body, cost, gross, axis = (row[i] for i in at)
            if body in axes:
                raise SmallCopyError("%s has %s twice" % (result, body))
            axes[body] = axis
            ratio = _ratio(cost, gross)
            if ratio == ratio:
                ranked.append((ratio, n))
    if not axes:
        raise SmallCopyError("%s has no rows" % result)
    return axes, {n for _, n in heapq.nsmallest(best, ranked)}


def _from_catalog(catalog, axes):
    """The catalog's columns for those bodies, held to be the same bodies.

    Another build's catalog would draw another orbit beside this run's numbers,
    so each body's semi-major axis has to be the one its result was flown on.
    """
    found = {}
    with _open(catalog) as fh:
        rows = csv.reader(fh)
        header = next(rows, [])
        body_at, axis_at = _places(header, ("designation", "semi_major_axis_au"), catalog)
        at = _places(header, FROM_CATALOG, catalog)
        for row in rows:
            body = row[body_at]
            if body not in axes or body in found:
                continue
            flown, here = _number(axes[body]), _number(row[axis_at])
            if not abs(flown - here) <= SAME * abs(flown):
                raise SmallCopyError(
                    "%s is not the catalog of this result: %s is at %s AU there and %s here"
                    % (catalog, body, row[axis_at], axes[body]))
            # One string a body rather than nine: a full run has a million.
            found[body] = "\0".join(row[i] for i in at)
    gone = [body for body in axes if body not in found]
    if gone:
        raise SmallCopyError("%s is not the catalog of this result: it has no %s, and %d more"
                             % (catalog, gone[0], len(gone) - 1))
    return found


class _Hashing:
    """A binary file that keeps the sha256 of what is written to it."""

    def __init__(self, fh):
        """`fh` is where the bytes go."""
        self.fh, self.sha = fh, hashlib.sha256()

    def write(self, data):
        """Write and count."""
        self.sha.update(data)
        return self.fh.write(data)

    def flush(self):
        """Pass it on."""
        self.fh.flush()


def _sha_inside(path):
    """sha256 of what a gzip file holds."""
    sha = hashlib.sha256()
    with gzip.open(path, "rb") as fh:
        while chunk := fh.read(_CHUNK):
            sha.update(chunk)
    return sha.hexdigest()


class _Lines:
    """What csv writes to, encoded."""

    def __init__(self, fh):
        """`fh` takes bytes."""
        self.fh = fh

    def write(self, text):
        """One row."""
        return self.fh.write(text.encode("utf-8"))


def write(result, catalog, out, best=BEST):
    """Write the small copy of `result` to `out`; what is in it.

    The file is read back before it gets its name, and the same two files give
    the same bytes each time.
    """
    axes, detailed = _bodies(result, best)
    orbits = _from_catalog(catalog, axes)
    part = str(out) + ".part"
    with _open(result) as src, open(part, "wb") as raw:
        rows = csv.reader(src)
        header = next(rows)
        whole = {*TABLE, *PROVENANCE}
        keep = [(i, c in whole) for i, c in enumerate(header) if c in whole or c in DETAIL]
        body_at = header.index("designation")
        with gzip.GzipFile(filename="", mode="wb", compresslevel=9, fileobj=raw, mtime=0) as gz:
            hashing = _Hashing(gz)
            lines = csv.writer(_Lines(hashing), lineterminator="\r\n")
            lines.writerow([header[i] for i, _ in keep] + list(FROM_CATALOG))
            for n, row in enumerate(rows):
                full = n in detailed
                lines.writerow([row[i] if full or always else "" for i, always in keep]
                               + orbits[row[body_at]].split("\0"))
    if _sha_inside(part) != hashing.sha.hexdigest():
        os.remove(part)
        raise SmallCopyError("%s does not read back as it was written" % part)
    os.replace(part, out)
    return {"rows": len(axes), "detailed": len(detailed),
            "columns": len(keep) + len(FROM_CATALOG)}


def main(argv=None):
    """The command line; the exit code."""
    ap = argparse.ArgumentParser(prog="python -m spaceview.small",
                                 description="Make the small copy of a results file.")
    ap.add_argument("result", metavar="RESULT", help="a results CSV, compressed or not")
    ap.add_argument("catalog", metavar="CATALOG", help="the catalog that run read")
    ap.add_argument("out", metavar="OUT", help="the file to write, a .csv.gz")
    args = ap.parse_args(argv)
    if not args.out.endswith(".csv.gz"):
        ap.error("OUT is a .csv.gz")
    if os.path.exists(args.out):
        ap.error("%s is there already" % args.out)
    try:
        got = write(args.result, args.catalog, args.out)
    except (OSError, SmallCopyError) as exc:
        print(exc)
        return 1
    print("%s: %d bodies, %d of them in full, %d columns, %.1f MB"
          % (args.out, got["rows"], got["detailed"], got["columns"],
             os.path.getsize(args.out) / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(main())
