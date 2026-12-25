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
    TIMEOUT = 30  # seconds
    ERROR_MESSAGES = {
        400: "BPS didn't understand the request. Check the IDs you used.",
        401: "BPS didn't accept your API key. Check BPS_API_KEY in your .env file.",
        403: "BPS says your API key isn't allowed to get this data.",
        404: "BPS couldn't find this. Check the variable or period ID.",
        429: "BPS got too many requests. Wait a minute, then try again.",
    }

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.getenv("BPS_API_KEY")
        if not self.api_key:
            raise ApiClientError(
                "No API key found. Add a line BPS_API_KEY=your_key to your .env file."
            )

    def _request(self, path: str, **params) -> dict:
        url = f"{self.BASE_URL}{path}"
        last_error = "unknown error"
        for attempt in range(self.MAX_RETRIES + 1):
            try:
                response = requests.get(url, params=params, timeout=self.TIMEOUT)
            except (requests.Timeout, requests.ConnectionError) as exc:
                last_error = "BPS didn't answer (no internet, or BPS is too slow)"
            except requests.RequestException as exc:
                raise ApiClientError(
                    f"The request to BPS failed ({type(exc).__name__})."
                ) from None
            else:
                if response.status_code >= 500:
                    last_error = (
                        f"BPS had a problem on its side (HTTP {response.status_code})"
                    )
                elif response.status_code != 200:
                    message = self.ERROR_MESSAGES.get(
                        response.status_code, "BPS sent an answer we didn't expect."
                    )
                    raise ApiClientError(f"{message} (HTTP {response.status_code})")
                else:
                    try:
                        return response.json()
                    except ValueError as exc:
                        raise ApiClientError(
                            "BPS sent an answer we couldn't read (not valid JSON)."
                        ) from exc
            if attempt < self.MAX_RETRIES:
                time.sleep(attempt + 1)  # waits 1s, then 2s
        raise ApiClientError(
            f"Tried {self.MAX_RETRIES + 1} times, but it didn't work: {last_error}. "
            "Try again in a few minutes."
        )

    def _get_list(self, path: str, **params) -> list[dict]:
        """Call BPS and return only the list of items."""
        body = self._request(f"{path}/key/{self.api_key}", **params)
        data = body.get("data")
        if body.get("status") != "OK" or not isinstance(data, list) or len(data) < 2:
            raise ApiClientError(
                f"BPS has no data for this request ({body.get('message', 'not found')})."
            )
        return data[1]

    def get_provinces(self) -> list[dict]:
        """Return all provinces as a list of {id, name}."""
        items = self._get_list("/api/domain/type/prov")
        return [{"id": i.get("domain_id"), "name": i.get("domain_name")} for i in items]

    def get_subjects(self, domain: str = "0000") -> list[dict]:
        """Return the first page of subjects as a list of {id, name}."""
        items = self._get_list(f"/api/list/model/subject/domain/{domain}", lang="eng")
        return [{"id": i.get("sub_id"), "name": i.get("title")} for i in items]

    def get_variables(
        self, subject_id: int, page: int = 1, domain: str = "0000"
    ) -> list[dict]:
        """Return the variables (tables) of a subject as a list of {id, name}."""
        items = self._get_list(
            f"/api/list/model/var/domain/{domain}",
            subject=subject_id,
            page=page,
            lang="eng",
        )
        return [{"id": i.get("var_id"), "name": i.get("title")} for i in items]

    def get_periods(self, var_id: int, domain: str = "0000") -> list[dict]:
        """Return the periods (years) available for a variable as {id, name}."""
        items = self._get_list(
            f"/api/list/model/th/domain/{domain}", var=var_id, lang="eng"
        )
        return [{"id": i.get("th_id"), "name": i.get("th")} for i in items]

    def get_data_raw(self, var_id: int, period: str, domain: str = "0000") -> dict:
        """Return the raw BPS data response for a variable and one period id, e.g. '125'."""
        body = self._request(
            f"/api/list/model/data/domain/{domain}/var/{var_id}/th/{period}"
            f"/key/{self.api_key}",
            lang="eng",
        )
        if body.get("status") != "OK" or "datacontent" not in body:
            raise ApiClientError(
                f"BPS has no data for this request ({body.get('message', 'not found')})."
            )
        return body

    @staticmethod
    def _parse_rows(body: dict, var_id: int) -> list[dict]:
        """Turn one raw BPS response into a flat list of rows."""
        rows = []
        for row in body["vervar"]:
            for turvar in body["turvar"]:
                for year in body["tahun"]:
                    for half in body["turtahun"]:
                        key = f"{row['val']}{var_id}{turvar['val']}{year['val']}{half['val']}"
                        value = body["datacontent"].get(key)
                        if value is None:
                            continue
                        rows.append(
                            {
                                "industry": row["label"],
                                "year": year["label"],
                                "period": half["label"],
                                "value": value,
                            }
                        )
        return rows

    def get_table(self, var_id: int, periods: str, domain: str = "0000") -> list[dict]:
        """Fetch each period id in 'periods' (e.g. '124;125') one by one and combine the rows."""
        rows = []
        for period in periods.split(";"):
            body = self.get_data_raw(var_id, period.strip(), domain)
            rows.extend(self._parse_rows(body, var_id))
        return rows
