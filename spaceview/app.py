"""What `python -m spaceview` hands to Streamlit: the page, on the file it names."""

import os
import sys

import streamlit as st

from spaceview.page import load_results, page


def app(argv) -> None:
    """The page for one results file, with what wrote it under its name."""
    st.set_page_config(page_title="Asteroid results", page_icon="🪐", layout="wide")
    if not argv or not os.path.isfile(argv[0]):
        st.error("There is no results file %s" % (argv[0] if argv else "named"))
        return
    results = argv[0]
    catalog = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(results)), "asteroid_catalog.csv")
    st.title(os.path.basename(results))
    df = load_results(results, os.path.getmtime(results))
    if not df.empty and {"pipeline_version", "catalog_date"} <= set(df.columns):
        st.caption(f"Stage 4 {df['pipeline_version'].iloc[0]}, "
                   f"written {df['catalog_date'].iloc[0]}.")
    page(results, catalog)


if __name__ == "__main__":
    app(sys.argv[1:])
