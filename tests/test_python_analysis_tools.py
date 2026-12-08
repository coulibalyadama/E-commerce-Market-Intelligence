import unittest
from unittest.mock import patch

from agents.tools.python_analysis_tools import analyze_price_distribution


class PriceDistributionToolTests(unittest.TestCase):

    @patch("agents.tools.python_analysis_tools.data_api.get")
    def test_computes_python_price_statistics_per_currency(self, get):
        get.return_value = [
            {"average_price": 10, "currency": "USD"},
            {"average_price": 20, "currency": "USD"},
            {"average_price": 50, "currency": "EUR"}
        ]

        result = analyze_price_distribution.invoke({})

        self.assertEqual(result["status"], "success")
        self.assertEqual(
            [group["currency"] for group in result["groups"]],
            ["EUR", "USD"]
        )
        usd = result["groups"][1]
        self.assertEqual(usd["product_count"], 2)
        self.assertEqual(usd["average_price"], 15.0)
        self.assertEqual(usd["median_price"], 15.0)
        self.assertEqual(
            sum(bucket["product_count"] for bucket in usd["buckets"]),
            2
        )

    @patch("agents.tools.python_analysis_tools.data_api.get")
    def test_returns_explicit_no_data_result(self, get):
        get.return_value = []

        result = analyze_price_distribution.invoke({})

        self.assertEqual(result["status"], "no_data")
        self.assertIn("Aucune annonce", result["message"])


if __name__ == "__main__":
    unittest.main()
