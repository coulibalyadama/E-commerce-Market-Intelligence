import unittest
from unittest.mock import patch

from agents.tools.category_tools import (
    get_available_categories,
    get_category_performance,
    get_top_categories
)


class AvailableCategoryToolTests(unittest.TestCase):

    @patch("agents.tools.category_tools.data_api.get")
    def test_lists_unique_known_ebay_categories(self, get):
        get.return_value = [
            {"category": "Shoes"},
            {"category": "Beauty"},
            {"category": "Beauty"},
            {"category": "unknown"},
            {"category": None},
        ]

        result = get_available_categories.invoke({})

        self.assertEqual(result, ["Beauty", "Shoes"])
        get.assert_called_once_with(
            "mart_category_performance",
            params={
                "select": "category",
                "source": "eq.ebay",
                "order": "category.asc",
                "limit": 1000,
            },
            timeout=None,
        )


class TopCategoryToolTests(unittest.TestCase):

    @patch("agents.tools.category_tools.data_api.get")
    def test_returns_top_five_ebay_categories_without_arguments(self, get):
        rows = [
            {"source": "ebay", "category": "Phones"},
            {"source": "ebay", "category": "Printers"}
        ]
        get.return_value = rows

        result = get_top_categories.invoke({})

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["source"], "ebay")
        self.assertEqual(result["results"], rows)
        get.assert_called_once_with(
            "mart_category_performance",
            params={
                "select": "*",
                "order": "average_price.desc",
                "limit": 5,
                "source": "eq.ebay"
            }
        )

    @patch("agents.tools.category_tools.data_api.get")
    def test_category_filter_preserves_ebay_category_case(self, get):
        category = "Cell Phone & Smartphone Parts"
        get.return_value = [{"category": category, "source": "ebay"}]

        result = get_category_performance.invoke({
            "category": category,
            "currency": "USD"
        })

        self.assertEqual(result[0]["category"], category)
        self.assertEqual(
            get.call_args.args[1]["category"],
            f"eq.{category}"
        )
        self.assertEqual(
            get.call_args.args[1]["source"],
            "eq.ebay"
        )

    @patch("agents.tools.category_tools.data_api.get")
    def test_unavailable_category_returns_explanation(self, get):
        get.return_value = []

        result = get_category_performance.invoke({"category": "beauty"})

        self.assertEqual(result["status"], "no_data")
        self.assertIn("beauty", result["message"])
        self.assertIn("eBay", result["message"])


if __name__ == "__main__":
    unittest.main()
