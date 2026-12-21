import pytest
import requests

import client as client_module
from client import ApiClientError, BpsClient

GOOD_BODY = {
    "status": "OK",
    "data": ["meta", [{"domain_id": "1100", "domain_name": "Aceh"}]],
}


class FakeResponse:
    def __init__(self, status_code=200, json_data=None, bad_json=False):
        self.status_code = status_code
        self._json_data = json_data
        self._bad_json = bad_json
        self.text = ""

    def json(self):
        if self._bad_json:
            raise ValueError("not json")
        return self._json_data


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    # Skip the real 1s and 2s waits between retries.
    monkeypatch.setattr(client_module.time, "sleep", lambda seconds: None)


def make_client() -> BpsClient:
    return BpsClient(api_key="test-key")


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("BPS_API_KEY", raising=False)
    with pytest.raises(ApiClientError, match="BPS_API_KEY is missing"):
        BpsClient()


def test_get_provinces_returns_clean_list(monkeypatch):
    monkeypatch.setattr(
        client_module.requests, "get", lambda *a, **k: FakeResponse(200, GOOD_BODY)
    )
    assert make_client().get_provinces() == [{"id": "1100", "name": "Aceh"}]


def test_bad_key_raises_readable_error(monkeypatch):
    monkeypatch.setattr(
        client_module.requests, "get", lambda *a, **k: FakeResponse(401)
    )
    with pytest.raises(ApiClientError, match="Invalid or missing API key"):
        make_client().get_provinces()


def test_invalid_json_raises(monkeypatch):
    monkeypatch.setattr(
        client_module.requests, "get", lambda *a, **k: FakeResponse(200, bad_json=True)
    )
    with pytest.raises(ApiClientError, match="not valid JSON"):
        make_client().get_provinces()


def test_timeout_is_retried_then_succeeds(monkeypatch):
    calls = {"count": 0}

    def fake_get(*args, **kwargs):
        calls["count"] += 1
        if calls["count"] < 3:
            raise requests.Timeout()
        return FakeResponse(200, GOOD_BODY)

    monkeypatch.setattr(client_module.requests, "get", fake_get)
    assert make_client().get_provinces()[0]["name"] == "Aceh"
    assert calls["count"] == 3  # 1 try + 2 retries


def test_gives_up_after_retries(monkeypatch):
    calls = {"count": 0}

    def fake_get(*args, **kwargs):
        calls["count"] += 1
        raise requests.Timeout()

    monkeypatch.setattr(client_module.requests, "get", fake_get)
    with pytest.raises(ApiClientError, match="after retries"):
        make_client().get_provinces()
    assert calls["count"] == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
