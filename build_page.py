"""Fill home.html with the latest BPS data and the code from the project files.

Run: python build_page.py
"""

import html
import re
from datetime import datetime
from pathlib import Path

from client import ApiClientError, BpsClient

PAGE = Path("home.html")
VAR_ID = 2479  # workers by main industry
YEARS = "120;121;122;123;124;125"  # 2020-2025
CODE_FILES = [
    "main.py",
    "client.py",
    "test_client.py",
    ".env.example",
    ".gitignore",
    "requirements.txt",
]


def make_table(rows: list[dict]) -> str:
    """Build an HTML table: one row per industry, one column per year (August)."""
    years = sorted({row["year"] for row in rows})
    values = {
        (row["industry"], row["year"]): row["value"]
        for row in rows
        if row["period"] == "August"
    }
    industries = list(dict.fromkeys(row["industry"] for row in rows))

    # Sort from the most people to the fewest, using the latest year.
    # "Total" is all industries added together, so it stays at the bottom.
    latest = years[-1]
    industries.sort(
        key=lambda name: (name == "Total", -(values.get((name, latest)) or 0))
    )

    head = "".join(f'<th class="num">{year}</th>' for year in years)
    body = ""
    for industry in industries:
        cells = ""
        for year in years:
            value = values.get((industry, year))
            text = f"{value:,}" if isinstance(value, (int, float)) else "-"
            cells += f'<td class="num">{text}</td>'
        body += f"<tr><td>{html.escape(industry)}</td>{cells}</tr>\n"

    updated = datetime.now().strftime("%d %B %Y, %H:%M")
    return (
        '<div class="table-wrap">\n<table>\n'
        f"<thead><tr><th>Industry</th>{head}</tr></thead>\n"
        f"<tbody>\n{body}</tbody>\n</table>\n</div>\n"
        f'<p class="muted">{len(rows)} rows from the API. Last updated: {updated}.</p>'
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


def main() -> None:
    page = PAGE.read_text(encoding="utf-8")

    try:
        rows = BpsClient().get_table(VAR_ID, YEARS)
        page = fill(page, "DATA", make_table(rows))
        print(f"Data updated: {len(rows)} rows")
    except ApiClientError as error:
        print(f"Data not updated: {error}")

    for filename in CODE_FILES:
        page = fill(page, f"CODE:{filename}", make_code(filename))

    PAGE.write_text(page, encoding="utf-8")
    print(f"{PAGE} updated")


if __name__ == "__main__":
    main()
