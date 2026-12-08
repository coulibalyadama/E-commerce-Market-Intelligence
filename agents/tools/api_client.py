import os
import requests

from dotenv import load_dotenv

load_dotenv()


class DataAPIClient:

    def __init__(self):
        self.base_url = os.getenv(
            "DATA_API_URL",
            "http://localhost:3000"
        ).rstrip("/")

        self.schema = os.getenv(
            "DATA_API_SCHEMA",
            "analytics"
        )

        self.api_key = os.getenv("DATA_API_KEY")

        self.session = requests.Session()

        self.session.headers.update({
            "Accept-Profile": self.schema,
            "Content-Profile": self.schema,
            "Accept": "application/json"
        })

        if self.api_key:
            self.session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "apikey": self.api_key
            })

    def get(self, table, params=None):

        url = f"{self.base_url}/{table}"

        try:
            response = self.session.get(
                url,
                params=params or {},
                timeout=20
            )

            response.raise_for_status()

            return response.json()

        except requests.RequestException as error:
            raise RuntimeError(
                f"Data API error on {table}: {error}"
            ) from error


data_api = DataAPIClient()