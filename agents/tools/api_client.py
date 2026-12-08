from collections.abc import Mapping
from typing import Any

import requests

from config.settings import settings


class DataAPIError(RuntimeError):
    """Raised when the analytics API request or response is invalid."""


class DataAPIClient:

    def __init__(self) -> None:
        self.base_url = str(settings.data_api_url).rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Accept-Profile": settings.data_api_schema,
            "Content-Profile": settings.data_api_schema,
            "Accept": "application/json",
        })

        if settings.data_api_key:
            api_key = settings.data_api_key.get_secret_value()
            self.session.headers.update({
                "Authorization": f"Bearer {api_key}",
                "apikey": api_key,
            })

    def get(
        self,
        table: str,
        params: Mapping[str, str | int | float] | None = None,
        *,
        timeout: float | None = None,
    ) -> list[dict[str, Any]]:
        try:
            response = self.session.get(
                f"{self.base_url}/{table}",
                params=params or {},
                timeout=(
                    settings.data_api_timeout_seconds
                    if timeout is None
                    else timeout
                ),
            )
            response.raise_for_status()
            rows = response.json()
        except (requests.RequestException, ValueError) as error:
            raise DataAPIError(
                f"Analytics API request failed for {table}."
            ) from error

        if not isinstance(rows, list) or any(
            not isinstance(row, dict) for row in rows
        ):
            raise DataAPIError(
                f"Analytics API returned an invalid response for {table}."
            )
        return rows


data_api = DataAPIClient()
