"""Open a results file in the browser: `python -m spaceview FILE [CATALOG]`."""

import argparse
import os
import subprocess
import sys

import spaceview

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")


def command(results, catalog=None, port=None):
    """What starts Streamlit on one file.

    By itself Streamlit answers the whole network, and on a computer's first use of
    it waits in the terminal for an email address before it opens anything."""
    where = ["--server.address", "localhost", "--server.showEmailPrompt", "false"]
    where += ["--server.port", str(port)] if port else []
    files = [os.path.abspath(p) for p in (results, catalog) if p]
    return [sys.executable, "-m", "streamlit", "run", APP, *where, "--", *files]


def main(argv=None):
    """The command line; the exit code."""
    ap = argparse.ArgumentParser(prog="spaceview", description="Open a results file of the "
                                 "asteroid-mining model in the browser.")
    ap.add_argument("results", metavar="FILE", help="a results CSV, compressed or not")
    ap.add_argument("catalog", metavar="CATALOG", nargs="?",
                    help="the catalog that run read, for the orbits; a small copy needs none "
                    "(default: asteroid_catalog.csv beside FILE)")
    ap.add_argument("--port", type=int, help="the port to serve on (Streamlit's own choice)")
    ap.add_argument("--version", action="version",
                    version="spaceview " + spaceview.__version__)
    args = ap.parse_args(argv)
    for path in filter(None, (args.results, args.catalog)):
        if not os.path.isfile(path):
            ap.error("there is no file " + path)
    try:
        return subprocess.call(command(args.results, args.catalog, args.port))
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
