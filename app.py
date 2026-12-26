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

# Smaller big numbers on the cards (the rest is set in .streamlit/config.toml).
st.markdown(
    "<style>[data-testid='stMetricValue'] {font-size: 1.6rem;}</style>",
    unsafe_allow_html=True,
)

try:
    config = load_config(CONFIG_PATH)
except ConfigError as ext:
    st.error(f"There's a problem in the settings file: {ext}")
    st.stop()

unit = config["display"]["unit"]
refresh_seconds = config["display"]["refresh_minutes"] * 60


@st.cache_data(ttl=refresh_seconds, show_spinner="Loading data from BPS...")
def fetch_rows(variable_id: int, periods: str) -> tuple[list[dict], datetime]:
    """Call BPS once and remember when."""
    rows = BpsClient().get_table(variable_id, periods)
    return rows, datetime.now()


st.title(config["client_name"])
st.caption(f"Workers by main industry · BPS table {config['variable_id']}")

if st.button("Refresh data from BPS"):
    fetch_rows.clear()

try:
    rows, fetched_at = fetch_rows(config["variable_id"], config["periods"])
except ApiClientError as ext:
    st.error(f"Couldn't get the data from BPS. {ext}")
    st.stop()

st.write(f"**Last updated:** {fetched_at:%d %B %Y, %H:%M}")

results = build_results(rows, config["tracked_items"])
for start in range(0, len(results), 3):
    # A new row of 3 columns for every 3 cards, so the cards line up like the HTML.
    columns = st.columns(3)
    for column, result in zip(columns, results[start : start + 3]):
        with column:
            with st.container(border=True, height="stretch"):
                if result["error"]:
                    st.markdown(f"**{result['name']}**")
                    st.error(result["error"])
                    continue
                change = result["change"]
                st.metric(
                    label=result["industry"],
                    value=f"{result['value']:,.0f} {unit}",
                    delta=(
                        f"{change:+,.0f} since {result['previous_when']}"
                        if change is not None
                        else None
                    ),
                )
                st.caption(f"BPS survey, {result['when']}")
                if result["alert"]:
                    st.warning(
                        f"Over your watch level of {result['alert_above']:,.0f} {unit}"
                    )


def status(result: dict) -> str:
    """Return a status string for the result."""
    if result["error"]:
        return f"Problem: {result['error']}"
    return "Over watch level" if result["alert"] else "Normal"


table = pd.DataFrame(
    {
        "Tracked item": [r["name"] for r in results],
        "BPS industry": [r.get("industry", "-") for r in results],
        "When": [r.get("when", "-") for r in results],
        f"Value ({unit})": [r.get("value", float("nan")) for r in results],
        "Status": [status(r) for r in results],
    }
)


def highlight(row: pd.Series) -> list[str]:
    if row["Status"].startswith("Problem"):
        color = "background-color: rgba(239, 83, 80, 0.18)"  # dark red
    elif row["Status"] == "Over watch level":
        color = "background-color: rgba(77, 208, 225, 0.14)"  # dark cyan
    else:
        color = ""
    return [color] * len(row)


st.subheader("All tracked items")
st.dataframe(
    table.style.apply(highlight, axis=1).format(
        {f"Value ({unit})": "{:,.0f}"}, na_rep="-"
    ),
    hide_index=True,
    width="stretch",
)
