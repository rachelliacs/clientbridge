# ClientBridge

A small Python client for the BPS WebAPI (Statistics Indonesia), with a simple command-line script.

## Features

- `BpsClient` with `get_provinces()` and `get_subjects()`, returning clean `{id, name}` dicts
- `get_variables(subject_id)` lists the data tables of a subject (for example, 6 = Employment)
- Readable errors: every failure raises `ApiClientError` with a clear message
- Retries: timeouts, connection errors and 5xx responses are retried twice (1s, then 2s)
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

See the error handling with a wrong key on purpose:

```bash
python main.py --fail-test
```

Expected output:

```text
Error: Invalid or missing API key. Check BPS_API_KEY in your .env file. (HTTP 401)
```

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
| `test_client.py` | Tests for success, bad key, invalid JSON, retries            |
| `.env.example`   | Template for your key (the real `.env` is never uploaded)    |
