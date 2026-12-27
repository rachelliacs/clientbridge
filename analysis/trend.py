"""Employment trend per industry, from BPS table 2479."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from client import ApiClientError, BpsClient

VAR_ID = 2479
YEARS = "120;121;122;123;124;125"  # 2020-2025
OUT_DIR = Path(__file__).resolve().parent / "data"


def load_rows() -> pd.DataFrame:
    rows = BpsClient().get_table(VAR_ID, YEARS)
    df = pd.DataFrame(rows)
    df["year"] = df["year"].astype(int)
    return df


def summarise(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df[df["industry"] != "Total"]
    # Average February and August so the seasonal swing does not distort the trend.
    yearly = df.groupby(["industry", "year"])["value"].mean().unstack("year")
    growth = yearly.pct_change(axis=1, fill_method=None).iloc[:, 1:] * 100

    # Scenario only: straight line through 2021-2025 (2020 is distorted by COVID).
    fit_years = np.array([2021, 2022, 2023, 2024, 2025])
    projection = {}
    for industry in yearly.index:
        slope, intercept = np.polyfit(
            fit_years, yearly.loc[industry, fit_years].values, 1
        )
        projection[industry] = intercept + slope * 2030

    summary = pd.DataFrame(
        {
            "people_2020": yearly[2020],
            "people_2025": yearly[2025],
            "change_pct": (yearly[2025] / yearly[2020] - 1) * 100,
            "volatility": growth.std(axis=1),
            "years_down": (growth < 0).sum(axis=1),
            "scenario_2030": pd.Series(projection),
        }
    ).sort_values("change_pct", ascending=False)
    return yearly, summary


def main() -> int:
    try:
        df = load_rows()
    except ApiClientError as exc:
        print(f"Error: {exc}")
        return 1

    yearly, summary = summarise(df)
    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_DIR / "employment_by_industry.csv", index=False)
    summary.round(1).to_csv(OUT_DIR / "industry_summary.csv")

    pd.set_option("display.width", 200)
    print(summary.round(1).to_string())
    print("\nScenario_2030 is a straight-line scenario, not a prediction.")
    print(f"Saved CSV files in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
