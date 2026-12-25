"""Turn the BPS rows into one result per tracked item for the dashboard."""


class ItemError(Exception):
    """Raised when one tracked item can't be found in the BPS data."""


def find_item_rows(rows: list[dict], name: str) -> list[dict]:
    """Return the rows of the one industry whose name contain 'name'."""
    matches = [row for row in rows if name.lower() in row["industry"].lower()]
    industries = list(dict.fromkeys(row["industry"] for row in matches))

    if not industries:
        raise ItemError(
            f"'{name}' isn't in the BPS data. Check the spelling in config.json."
        )
    if len(industries) > 1:
        raise ItemError(
            f"'{name}' fits {len(industries)} industries ({', '.join(industries)}). "
            "Write more of the name in config.json, so it fits only one."
        )
    return matches


def summarize_item(rows: list[dict], item: dict) -> dict:
    """Make one dashboard result: latest value, change and alert."""
    item_rows = find_item_rows(rows, item["name"])
    item_rows.sort(key=lambda row: int(row["year"]))
    latest = item_rows[-1]

    previous = next(
        (
            row
            for row in item_rows
            if row["period"] == latest["period"]
            and int(row["year"]) == int(latest["year"]) - 1
        ),
        None,
    )
    value = float(latest["value"])
    change = value - float(previous["value"]) if previous else None
    alert_above = item.get("alert_above")

    return {
        "name": item["name"],
        "industry": latest["industry"],
        "when": f"{latest['period']} {latest['year']}",
        "value": value,
        "change": change,
        "previous_when": (
            f"{previous['period']} {previous['year']}" if previous else None
        ),
        "alert_above": alert_above,
        "alert": alert_above is not None and value > alert_above,
        "error": None,
    }


def build_results(rows: list[dict], items: list[dict]) -> list[dict]:
    """Summarize every tracked item. A bad item gets an error, not a crash."""
    results = []
    for item in items:
        try:
            results.append(summarize_item(rows, item))
        except ItemError as ext:
            results.append({"name": item["name"], "error": str(ext)})
    return results
