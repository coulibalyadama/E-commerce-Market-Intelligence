from langchain_core.tools import tool

from agents.tools.api_client import data_api


@tool
def get_market_summary(
    source: str = None,
    category: str = None,
    currency: str = None
) -> list:
    """
    Retrieves a global market analysis.

    Returns product counts, total observations,
    average product price, lowest price, highest price,
    average price variation and number of products
    with high price variation.
    """

    params = {
        "select": "*",
        "order": "product_count.desc",
        "limit": 100
    }

    if source:
        params["source"] = f"eq.{source}"

    if category:
        params["category"] = f"eq.{category}"

    if currency:
        params["currency"] = f"eq.{currency}"

    return data_api.get(
        "mart_data_analysis",
        params
    )