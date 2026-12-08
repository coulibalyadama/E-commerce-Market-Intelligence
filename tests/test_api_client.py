import unittest
from unittest.mock import Mock, patch

import requests

from agents.tools.api_client import DataAPIClient, DataAPIError


class DataAPIClientTests(unittest.TestCase):

    def setUp(self):
        self.client = DataAPIClient()

    def test_get_returns_rows_and_uses_configured_timeout(self):
        response = Mock()
        response.json.return_value = [{"category": "Phones"}]

        with patch.object(
            self.client.session,
            "get",
            return_value=response,
        ) as get:
            rows = self.client.get(
                "mart_category_performance",
                {"limit": 1},
                timeout=2,
            )

        self.assertEqual(rows, [{"category": "Phones"}])
        self.assertEqual(get.call_args.kwargs["params"], {"limit": 1})
        self.assertEqual(get.call_args.kwargs["timeout"], 2)

    def test_get_wraps_request_failures_in_data_api_error(self):
        with patch.object(
            self.client.session,
            "get",
            side_effect=requests.Timeout("private detail"),
        ):
            with self.assertRaises(DataAPIError) as error:
                self.client.get("mart_category_performance")

        self.assertNotIn("private detail", str(error.exception))

    def test_get_rejects_non_list_responses(self):
        response = Mock()
        response.json.return_value = {"error": "unexpected shape"}

        with patch.object(self.client.session, "get", return_value=response):
            with self.assertRaisesRegex(DataAPIError, "invalid response"):
                self.client.get("mart_category_performance")


if __name__ == "__main__":
    unittest.main()
