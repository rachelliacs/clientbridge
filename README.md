# ClientBridge

A small dashboard and Python client for the BPS WebAPI (Statistics Indonesia). It helps job seekers find stable fields: it shows how many people work in the fields they choose, and whether each one grew from a year before. What it tracks is set in one file, `config.json`.

**Live page:** https://rachelliacs.github.io/clientbridge/home.html

## Features

- **Dashboard** (`app.py`, Streamlit): one card per tracked field with the latest number of workers and the change since a year before, a Refresh button, the Last updated time, and a table
- **Config-driven**: the fields to track live in `config.json`, checked by `load_config()` with clear messages
- **One bad field doesn't break the page**: it shows its own red error, and the other cards still work
- `BpsClient` with `get_provinces()` and `get_subjects()`, returning clean `{id, name}` dicts
- `get_variables(subject_id)` lists the data tables of a subject (for example, 6 = Employment)
- `get_periods(var_id)` lists the years available for a variable
- `get_table(var_id, periods)` turns the raw BPS response into simple rows: `{industry, year, period, value}`
- `build_page.py` fills `home.html` with the same cards and tables as the dashboard, plus the project code
- Readable errors: every failure raises `ApiClientError` with a clear message
- Retries: timeouts, connection errors and 5xx responses are retried twice (1s, then 2s), with a 30s timeout per request
- The API key is read from `.env` and never stored in the code

## Project goal

**Ask Question:** What is the most stable job 5 years after AI born?

Who it helps: job seekers (such as fresh graduates, or people whose jobs are taken over by AI) who want a more stable field and the skills to prepare for it, and business owners who want a preview of which fields are stable now.

Approach: predictive analytics on employment trends. This repo is the first step (Get Data): it pulls employment data from the BPS WebAPI (Indonesia). Results are trend-based scenarios, not certain predictions.

## Setup

1. Get an API key: register at https://webapi.bps.go.id/developer, then click **Register Key**.
2. Install:

```bash
git clone https://github.com/rachelliacs/clientbridge.git
cd clientbridge
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and put your key in it:

```bash
copy .env.example .env
```

```text
BPS_API_KEY=your_key_here
```

## Usage

Print 5 provinces and 5 subjects:

```bash
python main.py
```

List the tables (variables) of a subject, for example 6 = Employment (add `--page 2` for more):

```bash
python main.py --variables 6
```

List the years available for a variable, for example 2479 (workers by main industry):

```bash
python main.py --periods 2479
```

Show the raw BPS response for one year (period id 125 = 2025):

```bash
python main.py --data 2479 --years 125
```

Turn a variable into rows for 2020-2025 (period ids 120 to 125):

```bash
python main.py --table 2479
```

Expected output (start):

```text
Rows: 216
{'industry': 'Agriculture, Forestry, and Fishing', 'year': '2020', 'period': 'February', 'value': 38956801}
...
Years found: ['2020', '2021', '2022', '2023', '2024', '2025']
Periods found: ['August', 'February']
```

See the error handling with a wrong key on purpose:

```bash
python main.py --fail-test
```

Expected output:

```text
Error: BPS didn't accept your API key. Check BPS_API_KEY in your .env file. (HTTP 401)
```

## Dashboard

`app.py` is a small Streamlit dashboard for an imagined client: **job seekers**, such as fresh graduates and people whose jobs are being taken over by AI. They want to see which fields have many jobs and keep growing, so they can choose which skills to learn and where to apply. It's the first step towards the project goal above.

```bash
streamlit run app.py
```

The first time, Streamlit may ask for your email in the terminal: press Enter to skip. Your browser opens `http://localhost:8501`. Press `Ctrl + C` in the terminal to stop it.

The page shows one card per field (the latest number of workers and the change since a year before), a **Refresh data from BPS** button, the **Last updated** time, and a table of all tracked fields. A field above its watch level gets a yellow box. A wrong field gets a red box, and the rest of the page still works. The dark look is set in `.streamlit/config.toml`.

BPS is only asked for new data when the saved answer is older than `refresh_minutes`, or when you click Refresh, so clicking around the page doesn't send extra requests.

### Config file format

Everything the dashboard shows comes from `config.json`. To add or remove a field, edit this file and refresh the browser. No code changes are needed.

```json
{
  "client_name": "Stable Jobs Dashboard for Job Seekers",
  "variable_id": 2479,
  "periods": "124;125",
  "tracked_items": [
    { "name": "Information and Communication", "alert_above": 1000000 },
    { "name": "Education" },
    { "name": "Human Health", "alert_above": 2400000 },
    { "name": "Manufacturing" },
    { "name": "Agriculture" }
  ],
  "display": {
    "unit": "people",
    "refresh_minutes": 60
  }
}
```

| Key | Required | Meaning |
| --- | --- | --- |
| `client_name` | yes | Title at the top of the page (text) |
| `variable_id` | yes | BPS table ID (number). `2479` = workers by main industry |
| `periods` | yes | BPS period IDs joined by `;` (text). `124` = 2024, `125` = 2025 |
| `tracked_items` | yes | The fields to show (list). Each one needs a `name` |
| `tracked_items[].name` | yes | Part of the BPS industry name, e.g. `"Education"` (any case). It must fit only one industry |
| `tracked_items[].alert_above` | no | The watch level: the card gets a yellow box when the latest number is above it |
| `display.unit` | yes | Word shown after each number, e.g. `people` |
| `display.refresh_minutes` | yes | Minutes to keep the BPS answer before asking again (1 or more) |

Check a config file without opening the dashboard:

```bash
python config_loader.py
# OK: config.json is fine and tracks 5 fields.

python config_loader.py examples/config_missing_key.json
# Problem in the settings: 'tracked_items' is missing. Add it to the settings (see the README for an example).
```

Try the dashboard with one wrong field (`"Manufactring"`):

```bash
streamlit run app.py -- examples/config_broken.json
```

That card says `'Manufactring' isn't in the BPS data. Check the spelling in config.json.`, and the other 4 cards still show their numbers.

## Project page

`home.html` looks like the dashboard: the same title, cards and tables, built from `config.json`, plus a table of all industries (2024 and 2025, with the change) and all the project code. To refresh it with the latest data and code:

```bash
python build_page.py
```

Then open `home.html` in a browser, or push it to GitHub to update the live page: https://rachelliacs.github.io/clientbridge/home.html The all-industries table lists each industry from the most people to the fewest (August survey, latest year), with `Total` at the bottom, and a cyan line marks the fields tracked in the dashboard. The script only changes the parts between the `<!-- ...:START -->` and `<!-- ...:END -->` markers, and the API key is never shown on the page.

## Tests

18 tests (client, config and tracker). They use fake responses, so they need no key or internet:

```bash
python -m pytest
```

## Project files

| File             | Purpose                                                      |
| ---------------- | ------------------------------------------------------------ |
| `app.py`         | The Streamlit dashboard                                      |
| `config.json`    | What the dashboard tracks and how it shows it                |
| `config_loader.py` | `load_config()`: reads and checks the config               |
| `tracker.py`     | Turns BPS rows into one result per tracked field             |
| `.streamlit/config.toml` | The dashboard's dark theme                           |
| `examples/`      | A config with one wrong field and one with a missing key     |
| `client.py`      | `ApiClientError` and `BpsClient` (requests, errors, retries) |
| `main.py`        | Command-line script                                          |
| `build_page.py`  | Fills `home.html` with the dashboard cards, data and code    |
| `home.html`      | Project page: dashboard cards, data tables and code          |
| `test_client.py` | Tests for success, bad key, invalid JSON, retries            |
| `test_config_loader.py`, `test_tracker.py` | Tests for the config and the tracker |
| `.env.example`   | Template for your key (the real `.env` is never uploaded)    |
| `.gitignore`     | Keeps `.env`, `.venv/` and cache folders out of Git          |

## Internship

This project was built during the remote [forward deployed engineer internship](https://www.skill-me-intern.in/internships/forward-deployed-engineer?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe forward deployed engineer internship](https://img.shields.io/static/v1?label=SkillMe&message=forward%20deployed%20engineer%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=2886)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=2886
