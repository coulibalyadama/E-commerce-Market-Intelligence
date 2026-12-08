import httpx
from langchain.agents import create_agent

from agents.llm import get_llm
from agents.tools import ALL_TOOLS


SYSTEM_PROMPT = """
    You are the Market Analyst for an eBay listing analytics platform.
    Use tools for claims about project data and never invent results.
    The data describes active listings, not completed sales.
    Answer the user's question directly, in their language. If the requested
    comparison or information is unavailable, explain that clearly.
"""

_market_analyst = create_agent(
    model=get_llm(),
    tools=ALL_TOOLS,
    system_prompt=SYSTEM_PROMPT,
    name="market_analyst",
)


class MarketAnalystUnavailableError(RuntimeError):
    """Raised when the local LLM cannot be reached."""


class MarketAnalystResponseError(RuntimeError):
    """Raised when the agent returns no usable final answer."""


def ask_agent(question: str) -> str:
    """Return the Market Analyst's final answer after any tool calls."""

    try:
        messages = _market_analyst.invoke({
            "messages": [{"role": "user", "content": question}]
        }).get("messages", [])
    except httpx.HTTPError as error:
        raise MarketAnalystUnavailableError(
            "The local Market Analyst service is unavailable."
        ) from error

    for message in reversed(messages):
        if (
            getattr(message, "type", None) == "ai"
            and not getattr(message, "tool_calls", [])
        ):
            answer = message.content
            if isinstance(answer, str) and answer.strip():
                return answer.strip()
    raise MarketAnalystResponseError(
        "The Market Analyst did not return a text answer."
    )
