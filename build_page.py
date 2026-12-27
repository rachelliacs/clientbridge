"""Fill home.html with the latest BPS data and the code from the project files.

The top of the page looks like the Streamlit dashboard: the same title,
one card per tracked item from config.json, and the same tables.
The "All industries" table shows the 2020-2025 trend for every industry.

Run: python build_page.py
"""

import html
import re
from datetime import datetime
from pathlib import Path

from client import ApiClientError, BpsClient
from config_loader import ConfigError, load_config
from tracker import build_results

PAGE = Path("home.html")
CODE_FILES = [
    "main.py",
    "client.py",
    "test_client.py",
    ".env.example",
    ".gitignore",
    "requirements.txt",
]


def make_dashboard(config: dict, rows: list[dict]) -> str:
    """The title, one card per tracked item, and the tracked-items table."""
    unit = config["display"]["unit"]
    results = build_results(rows, config["tracked_items"])
    updated = datetime.now().strftime("%d %B %Y, %H:%M")

    cards = ""
    table_rows = ""
    for result in results:
        name = html.escape(result["name"])
        if result["error"]:
            error = html.escape(result["error"])
            cards += f'<div class="card"><p class="card-name">{name}</p><p class="box error">{error}</p></div>\n'
            table_rows += f'<tr class="row-error"><td>{name}</td><td>-</td><td>-</td><td class="num">-</td><td>Problem: {error}</td></tr>\n'
            continue

        change = result["change"]
        delta = ""
        if change is not None:
            kind = "up" if change >= 0 else "down"
            arrow = "↑" if change >= 0 else "↓"
            delta = f'<p class="delta {kind}">{arrow} {change:+,.0f} since {result["previous_when"]}</p>'
        alert = (
            f'<p class="box alert">Over your watch level of {result["alert_above"]:,.0f} {unit}</p>'
            if result["alert"]
            else ""
        )
        industry = html.escape(result["industry"])
        cards += (
            f'<div class="card"><p class="card-label">{industry}</p>'
            f'<p class="card-value">{result["value"]:,.0f} {unit}</p>'
            f'{delta}<p class="muted">BPS survey, {result["when"]}</p>{alert}</div>\n'
        )
        status = "Over watch level" if result["alert"] else "Normal"
        row_class = ' class="row-alert"' if result["alert"] else ""
        table_rows += (
            f"<tr{row_class}><td>{name}</td><td>{industry}</td><td>{result['when']}</td>"
            f'<td class="num">{result["value"]:,.0f}</td><td>{status}</td></tr>\n'
        )

    return (
        f'<h1>{html.escape(config["client_name"])}</h1>\n'
        f'<p class="muted">Workers by main industry · BPS table {config["variable_id"]}</p>\n'
        f"<p><strong>Last updated:</strong> {updated}</p>\n"
        f'<div class="cards">\n{cards}</div>\n'
        "<h2>All tracked items</h2>\n"
        '<div class="table-wrap"><table>\n'
        f'<thead><tr><th>Tracked item</th><th>BPS industry</th><th>When</th><th class="num">Value ({unit})</th><th>Status</th></tr></thead>\n'
        f"<tbody>\n{table_rows}</tbody>\n</table></div>"
    )


def describe_trend(values: list) -> tuple[str, str, str, str]:
    """Return (change text, change class, years-down text, steadiness label)."""
    if any(not isinstance(value, (int, float)) for value in values):
        return "-", "", "-", "-"

    change = (values[-1] / values[0] - 1) * 100
    steps = len(values) - 1
    down = sum(1 for before, after in zip(values, values[1:]) if after < before)

    if change < 0:
        label = "Shrinking"
    elif down <= 1:
        label = "Steady growth"
    else:
        label = "Mixed"
    return f"{change:+.1f}%", "up" if change >= 0 else "down", f"{down} of {steps}", label


def make_table(rows: list[dict], tracked: set[str]) -> str:
    """All industries: one row each, every year, the change and a steadiness label."""
    # Each year is the average of the February and August surveys.
    grouped: dict[tuple[str, int], list] = {}
    for row in rows:
        grouped.setdefault((row["industry"], int(row["year"])), []).append(row["value"])
    yearly = {key: sum(values) / len(values) for key, values in grouped.items()}

    years = sorted({year for _, year in yearly})
    industries = list(dict.fromkeys(row["industry"] for row in rows))

    # Most people first, using the latest year. "Total" stays at the bottom.
    latest = years[-1]
    industries.sort(key=lambda name: (name == "Total", -(yearly.get((name, latest)) or 0)))

    head = "".join(f'<th class="num">{year}</th>' for year in years)
    body = ""
    for industry in industries:
        values = [yearly.get((industry, year)) for year in years]
        cells = "".join(
            f'<td class="num">{value:,.0f}</td>' if value is not None else '<td class="num">-</td>'
            for value in values
        )

        change_text, change_class, down_text, label = describe_trend(values)
        label_class = {"Steady growth": "up", "Shrinking": "down"}.get(label, "")
        cells += (
            f'<td class="num {change_class}">{change_text}</td>'
            f'<td class="num">{down_text}</td>'
            f'<td class="{label_class}">{label}</td>'
        )

        is_tracked = any(name.lower() in industry.lower() for name in tracked)
        row_class = ' class="row-tracked"' if is_tracked else ""
        body += f"<tr{row_class}><td>{html.escape(industry)}</td>{cells}</tr>\n"

    first = years[0]
    return (
        '<div class="table-wrap">\n<table>\n'
        f'<thead><tr><th>Industry</th>{head}<th class="num">Change {first}-{latest}</th>'
        '<th class="num">Years down</th><th>Steadiness</th></tr></thead>\n'
        f"<tbody>\n{body}</tbody>\n</table>\n</div>\n"
        '<p class="muted">'
        "Each year is the average of the February and August surveys. "
        '"Years down" counts the years when fewer people worked than the year before. '
        f"Steady growth: more workers in {latest} than in {first}, and a fall in at most 1 year. "
        f"Mixed: more workers in {latest}, but a fall in 2 or more years. "
        f"Shrinking: fewer workers in {latest} than in {first}. "
        "2020 was affected by COVID-19. "
        "This shows how many people work in each field, not pay or AI risk."
        "</p>\n"
        f'<p class="muted">{len(rows)} rows from the API. '
        "Rows with a cyan line are the fields tracked in the dashboard.</p>"
    )


def make_code(filename: str) -> str:
    """Return the file's code, made safe to show inside HTML."""
    path = Path(filename)
    if not path.exists():
        return f'<p class="muted">{html.escape(filename)} not found.</p>'
    code = path.read_text(encoding="utf-8").rstrip()
    return f"<!-- prettier-ignore -->\n<pre><code>{html.escape(code)}</code></pre>"


def fill(page: str, name: str, content: str) -> str:
    """Put content between <!-- name:START --> and <!-- name:END -->."""
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    pattern = re.compile(re.escape(start) + ".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(page):
        print(f"Skipped {name}: markers not found in {PAGE}")
        return page
    return pattern.sub(lambda _: f"{start}\n{content}\n{end}", page)


def fill_data(page: str, config: dict, rows: list[dict]) -> str:
    """Fill the dashboard part and the all-industries table."""
    tracked = {item["name"] for item in config["tracked_items"]}
    page = fill(page, "DASHBOARD", make_dashboard(config, rows))
    return fill(page, "DATA", make_table(rows, tracked))


def main() -> None:
    page = PAGE.read_text(encoding="utf-8")

    try:
        config = load_config("config.json")
        rows = BpsClient().get_table(config["variable_id"], config["periods"])
        page = fill_data(page, config, rows)
        print(f"Data updated: {len(rows)} rows")
    except (ConfigError, ApiClientError) as error:
        print(f"Page data not updated: {error}")

    for filename in CODE_FILES:
        page = fill(page, f"CODE:{filename}", make_code(filename))

    PAGE.write_text(page, encoding="utf-8")
    print(f"{PAGE} updated")


if __name__ == "__main__":
    main()