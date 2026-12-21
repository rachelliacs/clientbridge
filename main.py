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
    args = parser.parse_args()

    try:
        if args.fail_test:
            fail_test()
        else:
            show_data()
    except ApiClientError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())