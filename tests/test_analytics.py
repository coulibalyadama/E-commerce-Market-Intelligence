import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from api.main import (
    ChatRequest,
    categories,
    category_performance,
    chat,
    readiness,
)
from agents.market_analyst import MarketAnalystUnavailableError
from agents.tools.api_client import DataAPIError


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
            },
            timeout=None,
        )

    @patch("api.main.data_api.get")
    def test_performance_is_limited_to_selected_ebay_category(self, get):
        category = "Cell Phone & Smartphone Parts"
        get.return_value = [{
            "source": "ebay",
            "category": category,
            "currency": "USD",
            "observation_count": 8,
            "unique_products": 2,
            "average_price": 12.5,
            "minimum_price": 10.0,
            "maximum_price": 15.0,
        }]

        result = category_performance(category)

        self.assertEqual(result[0].average_price, 12.5)
        self.assertEqual(
            get.call_args.kwargs["params"]["category"],
            f"eq.{category}"
        )
        self.assertEqual(
            get.call_args.kwargs["params"]["source"],
            "eq.ebay"
        )
        get.assert_called_once()

    @patch("api.main.data_api.get")
    def test_unknown_category_is_rejected(self, get):
        get.return_value = []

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

    @patch("api.main.ask_agent", side_effect=DataAPIError("private detail"))
    def test_chat_hides_data_service_error_details(self, ask_agent):
        with self.assertRaises(HTTPException) as error:
            chat(ChatRequest(question="Analyze prices"))

        ask_agent.assert_called_once()
        self.assertEqual(error.exception.status_code, 502)
        self.assertEqual(
            error.exception.detail,
            "Analytics data service is unavailable.",
        )

    @patch(
        "api.main.ask_agent",
        side_effect=MarketAnalystUnavailableError("private detail"),
    )
    def test_chat_maps_model_connection_errors_to_service_unavailable(
        self,
        ask_agent,
    ):
        with self.assertRaises(HTTPException) as error:
            chat(ChatRequest(question="Analyze prices"))

        ask_agent.assert_called_once()
        self.assertEqual(error.exception.status_code, 503)
        self.assertEqual(
            error.exception.detail,
            "Market Analyst service is unavailable.",
        )

    @patch("api.main._ollama_model_available", return_value=True)
    @patch("api.main.load_available_categories", return_value=["Phones"])
    def test_readiness_checks_both_services(
        self,
        load_categories,
        ollama,
    ):
        self.assertEqual(
            readiness(),
            {
                "status": "ready",
                "dependencies": {
                    "data_api": "ready",
                    "ollama": "ready",
                },
            },
        )
        load_categories.assert_called_once()
        ollama.assert_called_once()

    @patch("api.main._ollama_model_available", return_value=False)
    @patch(
        "api.main.load_available_categories",
        side_effect=DataAPIError("private detail"),
    )
    def test_readiness_reports_unavailable_dependencies(
        self,
        load_categories,
        ollama,
    ):
        with self.assertRaises(HTTPException) as error:
            readiness()

        self.assertEqual(error.exception.status_code, 503)
        self.assertEqual(
            error.exception.detail["dependencies"],
            {
                "data_api": "unavailable",
                "ollama": "model_missing",
            },
        )
        load_categories.assert_called_once()
        ollama.assert_called_once()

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
