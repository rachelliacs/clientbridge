import argparse
import sys

from client import ApiClientError, BpsClient

ALL_YEARS = "120;121;122;123;124;125"  # 2020-2025 for variable 2479


def show_data() -> None:
    client = BpsClient()

    print("=== 5 provinces ===")
    for province in client.get_provinces()[:5]:
        print(province["id"], "-", province["name"])

    print("\n=== 5 subjects ===")
    for subject in client.get_subjects()[:5]:
        print(subject["id"], "-", subject["name"])


def show_variables(subject_id: int, page: int) -> None:
    client = BpsClient()
    print(f"=== Variables in subject {subject_id} (page {page}) ===")
    for variable in client.get_variables(subject_id, page=page):
        print(variable["id"], "-", variable["name"])


def show_periods(var_id: int) -> None:
    client = BpsClient()
    print(f"=== Periods for variable {var_id} ===")
    for period in client.get_periods(var_id):
        print(period["id"], "-", period["name"])


def show_raw_data(var_id: int, period: str) -> None:
    client = BpsClient()
    body = client.get_data_raw(var_id, period)
    print("Keys in response:", list(body.keys()))
    print("var:", body.get("var"))
    print("vervar (rows):", body.get("vervar", [])[:20])
    print("tahun (years):", body.get("tahun"))
    print("turtahun:", body.get("turtahun"))
    print("turvar:", body.get("turvar"))
    items = list(body["datacontent"].items())
    print("Number of values:", len(items))
    print("First 5 values:", items[:5])


def show_table(var_id: int, periods: str) -> None:
    client = BpsClient()
    rows = client.get_table(var_id, periods)
    print(f"Rows: {len(rows)}")
    for row in rows[:8]:
        print(row)
    print("Years found:", sorted({row["year"] for row in rows}))
    print("Periods found:", sorted({row["period"] for row in rows}))


def fail_test() -> None:
    # Uses a wrong key on purpose to show the error handling.
    BpsClient(api_key="wrong key").get_provinces()


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch data from the BPS WebAPI.")
    parser.add_argument(
        "--fail-test",
        action="store_true",
        help="use a wrong API key on purpose to see the error message",
    )
    parser.add_argument(
        "--variables",
        type=int,
        metavar="SUBJECT_ID",
        help="list the variables (tables) of a subject, e.g. 6 for Employment",
    )
    parser.add_argument(
        "--page", type=int, default=1, help="page number for --variables"
    )
    parser.add_argument(
        "--periods",
        type=int,
        metavar="VAR_ID",
        help="list the periods (years) of a variable, e.g. 2479",
    )
    parser.add_argument(
        "--data",
        type=int,
        metavar="VAR_ID",
        help="show the raw data structure of a variable for one year, e.g. 2479",
    )
    parser.add_argument(
        "--table",
        type=int,
        metavar="VAR_ID",
        help="parse a variable into rows for several years, e.g. 2479",
    )
    parser.add_argument(
        "--years",
        default=None,
        help="period ids: one for --data (default 125), several joined by ; for --table",
    )
    args = parser.parse_args()

    try:
        if args.fail_test:
            fail_test()
        elif args.variables is not None:
            show_variables(args.variables, args.page)
        elif args.periods is not None:
            show_periods(args.periods)
        elif args.data is not None:
            show_raw_data(args.data, args.years or "125")
        elif args.table is not None:
            show_table(args.table, args.years or ALL_YEARS)
        else:
            show_data()
    except ApiClientError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
