from client import ApiClientError, BpsClient


def main() -> None:
    try:
        client = BpsClient()

        print("=== 5 provinces ===")
        for province in client.get_provinces()[:5]:
            print(province["id"], "-", province["name"])

        print("\n=== 5 subjects ===")
        for subject in client.get_subjects()[:5]:
            print(subject["id"], "-", subject["name"])
    except ApiClientError as error:
        print("Error:", error)

    print("\n=== Failure test: wrong API key ===")
    try:
        BpsClient(api_key="wrong_key").get_provinces()
        print("Hmm, no error was raised")
    except ApiClientError as error:
        print("Caught it:", error)


if __name__ == "__main__":
    main()
