# ClientBridge

A small Python client for the BPS WebAPI (Statistics Indonesia), with a simple command-line script.

**Live page:** https://rachelliacs.github.io/clientbridge/home.html

## Features

- `BpsClient` with `get_provinces()` and `get_subjects()`, returning clean `{id, name}` dicts
- `get_variables(subject_id)` lists the data tables of a subject (for example, 6 = Employment)
- `get_periods(var_id)` lists the years available for a variable
- `get_table(var_id, periods)` turns the raw BPS response into simple rows: `{industry, year, period, value}`
- `build_page.py` fills `home.html` with the latest data table and the project code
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
Error: Invalid or missing API key. Check BPS_API_KEY in your .env file. (HTTP 401)
```

## Project page

`home.html` shows the data and all the project code on one page. To refresh it with the latest data and code:

```bash
python build_page.py
```

Then open `home.html` in a browser, or push it to GitHub to update the live page: https://rachelliacs.github.io/clientbridge/home.html The table lists each industry from the most people to the fewest (August survey, latest year), with `Total` at the bottom. The script only changes the parts between the `<!-- ...:START -->` and `<!-- ...:END -->` markers, and the API key is never shown on the page.

## Tests

The tests use fake responses, so they need no key or internet:

```bash
python test_client.py
```

## Project files

| File             | Purpose                                                      |
| ---------------- | ------------------------------------------------------------ |
| `client.py`      | `ApiClientError` and `BpsClient` (requests, errors, retries) |
| `main.py`        | Command-line script                                          |
| `build_page.py`  | Fills `home.html` with the latest data and code              |
| `home.html`      | Project page with the data table and code                    |
| `test_client.py` | Tests for success, bad key, invalid JSON, retries            |
| `.env.example`   | Template for your key (the real `.env` is never uploaded)    |
| `.gitignore`     | Keeps `.env`, `.venv/` and cache folders out of Git          |

## Internship

This project was built during the remote [forward deployed engineer internship](https://www.skill-me-intern.in/internships/forward-deployed-engineer?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe forward deployed engineer internship](https://img.shields.io/static/v1?label=SkillMe&message=forward%20deployed%20engineer%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=2886)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=2886
