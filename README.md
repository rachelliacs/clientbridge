# ClientBridge

A small Python client for the BPS WebAPI (Statistics Indonesia), with a simple command-line script.

## Features

- `BpsClient` with `get_provinces()` and `get_subjects()`, returning clean `{id, name}` dicts
- Readable errors: every failure raises `ApiClientError` with a clear message
- Retries: timeouts, connection errors and 5xx responses are retried twice (1s, then 2s)
- The API key is read from `.env` and never stored in the code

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

```bash
python main.py
```

Prints 5 provinces and 5 subjects. To see the error handling with a wrong key on purpose:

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
