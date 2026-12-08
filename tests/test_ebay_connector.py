import unittest
from unittest.mock import patch

import requests

from ingestion.sources.ebay_connector import EbayConnector


class EbayConnectorTests(unittest.TestCase):

    def setUp(self):
        self.connector = EbayConnector()
        self.connector.access_token = "test-token"

    @staticmethod
    def make_response(data=None, status_code=200, headers=None):
        class FakeResponse:
            def __init__(self):
                self.status_code = status_code
                self.headers = headers or {}

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise requests.HTTPError(
                        f"HTTP {self.status_code}"
                    )

            def json(self):
                return data

        return FakeResponse()

    @patch("ingestion.sources.ebay_connector.requests.get")
    def test_pagination_is_capped_at_600_results(self, get):
        def response_for_page(_url, **kwargs):
            offset = kwargs["params"]["offset"]
            return self.make_response({
                "itemSummaries": [
                    {"itemId": str(item_id)}
                    for item_id in range(offset, offset + 200)
                ],
                "total": 12_000
            })

        get.side_effect = response_for_page

        result = self.connector.extract()

        self.assertEqual(len(result["items"]), 600)
        self.assertEqual(get.call_count, 3)
        self.assertEqual(
            [call.kwargs["params"]["offset"] for call in get.call_args_list],
            [0, 200, 400]
        )

    @patch("ingestion.sources.ebay_connector.time.sleep")
    @patch("ingestion.sources.ebay_connector.requests.get")
    def test_retries_rate_limit_using_retry_after(self, get, sleep):
        get.side_effect = [
            self.make_response(
                status_code=429,
                headers={"Retry-After": "0"}
            ),
            self.make_response({
                "itemSummaries": [],
                "total": 0
            })
        ]

        result = self.connector.extract()

        self.assertEqual(result["items"], [])
        self.assertEqual(get.call_count, 2)
        sleep.assert_called_once_with(0.0)

    @patch("ingestion.sources.ebay_connector.time.sleep")
    @patch("ingestion.sources.ebay_connector.requests.get")
    def test_stops_after_bounded_rate_limit_retries(self, get, sleep):
        get.return_value = self.make_response(
            status_code=429,
            headers={"Retry-After": "0"}
        )

        with self.assertRaises(requests.HTTPError):
            self.connector.extract()

        self.assertEqual(get.call_count, self.connector.MAX_RETRIES + 1)
        self.assertEqual(sleep.call_count, self.connector.MAX_RETRIES)


if __name__ == "__main__":
    unittest.main()
