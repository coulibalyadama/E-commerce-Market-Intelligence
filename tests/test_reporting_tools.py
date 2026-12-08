import unittest
from unittest.mock import patch

from agents.tools.anomaly_tools import detect_price_anomalies


class EbayReportingToolTests(unittest.TestCase):

    @patch("agents.tools.anomaly_tools.data_api.get")
    def test_price_variations_returns_largest_nonzero_ebay_changes(self, get):
        rows = [{"price_variation_pct": 44.93}]
        get.return_value = rows

        result = detect_price_anomalies.invoke({})

        self.assertEqual(result, rows)
        get.assert_called_once_with(
            "int_product_metrics",
            {
                "select": "*",
                "source": "eq.ebay",
                "price_variation_pct": "gt.0",
                "order": "price_variation_pct.desc",
                "limit": 5
            }
        )

if __name__ == "__main__":
    unittest.main()
