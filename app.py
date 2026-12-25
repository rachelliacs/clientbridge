"""ClientBridge dashboard. What it shows comes from config.json, not from this code.

Run: streamlit run app.py
Test another config: streamlit run app.py -- examples/config_broken.json
"""

import sys
from datetime import datetime

import pandas as pd
import streamlit as st

from client import ApiClientError, BpsClient
from config_loader import ConfigError, load_config
from tracker import build_results

CONFIG_PATH = sys.argv[1] if len(sys.argv) > 1 else "config.json"

st.set_page_config(page_title="ClientBridge Dashboard", page_icon="📊", layout="wide")

try:
    config = load_config(CONFIG_PATH)
except ConfigError as ext:
    st.error(f"Config error: {ext}")
    st.stop()

unit = config["display"]["unit"]
refresh_seconds = config["display"]["refresh_minutes"] * 60


@st.cache_data(ttl=refresh_seconds, show_spinner="Loading data from BPS...")
def fetch_rows(variable_id: int, periods: str) -> tuple[list[dict], datetime]:
    """Call BPS once and remember when."""
    rows = BpsClient().get_table(variable_id, periods)
    return rows, datetime.now()


st.title(config["client_name"])
st.caption(f"Workers by main industry")

if st.button("Refresh data from BPS"):
    fetch_rows.clear()

try:
    rows, fetched_at = fetch_rows(config["variable_id"], config["periods"])
except ApiClientError as ext:
    st.error(f"Could not get data from BPS: {ext}")
    st.stop()

st.write(
    f"**Last updated:** {fetched_at:%d %B %Y, %H:%M:%S} · "
    f"refreshes every {config['display']['refresh_minutes']} minutes"
)

results = build_results(rows, config["tracked_items"])
columns = st.columns(3)
for number, result in enumerate(results):
    with columns[number % 3]:
        with st.container(border=True):
            if result["error"]:
                st.markdown(f"**{result['name']}**")
                st.error(result["error"])
                continue
            change = result["change"]
            st.metric(
                label=result["industry"],
                value=f"{result['value']:,.0f} {unit}",
                delta=(
                    f"{change:+,.0f} vs a year before" if change is not None else None
                ),
            )
            st.caption(result["when"])
            if result["alert"]:
                st.warning("Above the alert line config.json")


def status(result: dict) -> str:
    """Return a status string for the result."""
    if result["error"]:
        return f"Error: {result['error']}"
    return "Above alert line" if result["alert"] else "OK"


table = pd.DataFrame(
    {
        "Tracked item": [r["name"] for r in results],
        "Industry": [r.get("industry", "-") for r in results],
        "When": [r.get("when", "-") for r in results],
        f"Value ({unit})": [r.get("value", float("nan")) for r in results],
        "Status": [status(r) for r in results],
    }
)


def highlight(row: pd.Series) -> list[str]:
    if row["Status"].startswith("Error"):
        color = "background-color: rgba(239, 83, 80, 0.18)"  # dark red
    elif row["Status"] == "Above alert line":
        color = "background-color: rgba(77, 208, 225, 0.14)"  # dark cyan
    else:
        color = ""
    return [color] * len(row)


st.subheader("Data Table")
st.dataframe(
    table.style.apply(highlight, axis=1).format(
        {f"Value ({unit})": "{:,.0f}"}, na_rep="-"
    ),
    hide_index=True,
    width="stretch",
)
