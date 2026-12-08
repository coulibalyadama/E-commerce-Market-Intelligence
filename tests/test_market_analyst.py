import unittest
from types import SimpleNamespace
from unittest.mock import patch

from agents.market_analyst import ask_agent


class MarketAnalystTests(unittest.TestCase):

    @patch("agents.market_analyst._market_analyst.invoke")
    def test_returns_final_answer_after_tool_calls(self, invoke):
        invoke.return_value = {
            "messages": [
                SimpleNamespace(
                    type="ai",
                    tool_calls=[{"name": "get_top_categories"}],
                    content="",
                ),
                SimpleNamespace(type="tool", content="tool result"),
                SimpleNamespace(
                    type="ai",
                    tool_calls=[],
                    content="Les catégories les plus chères sont…",
                ),
            ]
        }

        answer = ask_agent("Quelles sont les catégories les plus chères ?")

        self.assertEqual(answer, "Les catégories les plus chères sont…")
        invoke.assert_called_once_with({
            "messages": [{
                "role": "user",
                "content": "Quelles sont les catégories les plus chères ?",
            }]
        })

    @patch("agents.market_analyst._market_analyst.invoke")
    def test_rejects_missing_final_answer(self, invoke):
        invoke.return_value = {
            "messages": [
                SimpleNamespace(
                    type="ai",
                    tool_calls=[],
                    content=" ",
                )
            ]
        }

        with self.assertRaisesRegex(RuntimeError, "text answer"):
            ask_agent("Bonjour")


if __name__ == "__main__":
    unittest.main()
