import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()


class ApiClientError(Exception):
    """Raised for any failure when calling the API."""


class BpsClient:
    BASE_URL = "https://webapi.bps.go.id/v1"
    MAX_RETRIES = 2
    TIMEOUT = 10  # seconds

    def __init__(self) -> None:
        self.api_key = os.getenv("BPS_API_KEY")
        if not self.api_key:
            raise ApiClientError("BPS_API_KEY is missing. Add it to your .env file.")

    def _request(self, path: str, **params) -> dict:
        url = f"{self.BASE_URL}{path}"
        last_error = "unknown error"
        for attempt in range(self.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.TIMEOUT)
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = f"network error ({type(exc).__name__})"
            else:
                if response.status_code >= 500:
                    last_error = f"server error {response.status_code}"
                elif response.status_code != 200:
                    raise ApiClientError(
                        f"API returned {response.status_code}: {response.text[:200]}"
                    )
                else:
                    try:
                        return response.json()
                    except ValueError as exc:
                        raise ApiClientError("Response was not valid JSON") from exc
            if attempt < self.MAX_RETRIES:
                time.sleep(attempt + 1)  # waits 1s, then 2s
        raise ApiClientError(f"Request failed after retries: {last_error}")

    def get_subjects(self) -> dict:
        # TODO: check the BPS docs for the right path and how to send the key,
        # then call self._request(...) and return a clean dict.
        raise NotImplementedError