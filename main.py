import argparse
import sys

from client import ApiClientError, BpsClient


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
    args = parser.parse_args()

    try:
        if args.fail_test:
            fail_test()
        elif args.variables is not None:
            show_variables(args.variables, args.page)
        elif args.periods is not None:
            show_periods(args.periods)
        else:
            show_data()
    except ApiClientError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
