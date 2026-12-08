import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from api.main import ChatRequest, categories, category_performance, chat


class CategoryAnalyticsTests(unittest.TestCase):

    @patch("api.main.data_api.get")
    def test_categories_are_unique_sorted_and_ebay_only(self, get):
        get.return_value = [
            {"category": "Shoes"},
            {"category": "Beauty"},
            {"category": "Beauty"},
            {"category": "unknown"},
            {"category": None}
        ]

        self.assertEqual(categories(), ["Beauty", "Shoes"])
        get.assert_called_once_with(
            "mart_category_performance",
            params={
                "select": "category",
                "source": "eq.ebay",
                "order": "category.asc",
                "limit": 1000
            }
        )

    @patch("api.main.data_api.get")
    def test_performance_is_limited_to_selected_ebay_category(self, get):
        category = "Cell Phone & Smartphone Parts"
        get.side_effect = [
            [{"category": category}],
            [{
                "source": "ebay",
                "category": category,
                "currency": "USD",
                "average_price": 12.5
            }]
        ]

        result = category_performance(category)

        self.assertEqual(result[0]["average_price"], 12.5)
        self.assertEqual(
            get.call_args_list[1].kwargs["params"]["category"],
            f"eq.{category}"
        )
        self.assertEqual(
            get.call_args_list[1].kwargs["params"]["source"],
            "eq.ebay"
        )

    @patch("api.main.data_api.get")
    def test_unknown_category_is_rejected(self, get):
        get.return_value = [{"category": "Beauty"}]

        with self.assertRaises(HTTPException) as error:
            category_performance("Shoes")

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(get.call_count, 1)

    @patch("api.main.ask_agent")
    def test_chat_returns_market_analyst_answer(self, ask_agent):
        ask_agent.return_value = "Price analysis"

        response = chat(ChatRequest(question="Analyze prices"))

        self.assertEqual(response.question, "Analyze prices")
        self.assertEqual(response.answer, "Price analysis")

    @patch("agents.tools.api_client.data_api.get")
    @patch("agents.market_analyst._market_analyst.invoke")
    def test_chat_greeting_does_not_require_analytics_services(
        self,
        market_analyst,
        get,
    ):
        market_analyst.return_value = {
            "messages": [SimpleNamespace(
                type="ai",
                tool_calls=[],
                content="Hello! I can help with eBay data.",
            )]
        }
        response = chat(ChatRequest(question="Hello"))

        self.assertIn("Hello!", response.answer)
        get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
