import math
import os
import requests
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from dotenv import load_dotenv

from .base_connector import BaseConnector


load_dotenv(Path(__file__).resolve().parents[2] / "config" / ".env")


class EbayConnector(BaseConnector):

    BASE_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"
    PAGE_SIZE = 200
    MAX_RESULTS = 10000
    MAX_RETRIES = 3
    MAX_RETRY_DELAY_SECONDS = 30

    def __init__(self, query="smartphone"):
        self.query = query
        self.access_token = os.getenv("EBAY_ACCESS_TOKEN")

    @staticmethod
    def _retry_delay(retry_after, attempt):
        delay = float(2 ** attempt)

        if retry_after:
            try:
                delay = float(retry_after)
            except ValueError:
                try:
                    retry_time = parsedate_to_datetime(retry_after)
                    if retry_time.tzinfo is None:
                        retry_time = retry_time.replace(tzinfo=timezone.utc)
                    delay = (
                        retry_time - datetime.now(timezone.utc)
                    ).total_seconds()
                except (TypeError, ValueError, OverflowError):
                    delay = float(2 ** attempt)

        if not math.isfinite(delay):
            delay = float(2 ** attempt)

        return min(max(delay, 0), EbayConnector.MAX_RETRY_DELAY_SECONDS)

    def _get_page(self, params):
        for attempt in range(self.MAX_RETRIES + 1):
            response = requests.get(
                self.BASE_URL,
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                },
                params=params,
                timeout=30
            )

            if response.status_code != 429:
                response.raise_for_status()
                return response.json()

            if attempt == self.MAX_RETRIES:
                response.raise_for_status()

            delay = self._retry_delay(
                response.headers.get("Retry-After"),
                attempt
            )
            print(
                f"eBay rate limit reached; retrying in {delay:g} seconds "
                f"({attempt + 1}/{self.MAX_RETRIES})."
            )
            time.sleep(delay)

        raise RuntimeError("eBay page request ended without a response.")

    def extract(self):
        """Retrieve active listings from eBay."""

        if not self.access_token:
            raise ValueError(
                "Missing EBAY_ACCESS_TOKEN environment variable"
            )

        items = []
        offset = 0

        while offset < self.MAX_RESULTS:
            data = self._get_page({
                "q": self.query,
                "limit": self.PAGE_SIZE,
                "offset": offset
            })

            batch = data.get("itemSummaries", [])
            total = data.get("total", 0)

            if not batch:
                break

            items.extend(batch[: self.MAX_RESULTS - len(items)])

            if (
                offset + len(batch) >= total
                or len(items) >= self.MAX_RESULTS
            ):
                break

            if len(batch) < self.PAGE_SIZE:
                raise RuntimeError(
                    "eBay returned a partial page before the reported total; "
                    "stopping to avoid skipping listings."
                )

            offset += self.PAGE_SIZE

        return {"items": items, "total": len(items)}

    def normalize(self, data):
        """Convert eBay listings into the common schema."""

        normalized = []

        for item in data["items"]:
            price_info = item.get("price", {})

            normalized.append({
                "source": "ebay",
                "product_id": item.get("itemId"),
                "title": item.get("title"),
                "brand": None,
                "category": item.get("categories", [{}])[0].get(
                    "categoryName"
                ),
                "price": float(price_info["value"]),
                "currency": price_info["currency"],
                "rating": None,
                "stock": None
            })

        return normalized
