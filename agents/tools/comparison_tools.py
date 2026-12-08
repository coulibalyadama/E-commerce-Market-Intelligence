from langchain_core.tools import tool

from agents.tools.api_client import data_api


@tool
def compare_sources(
    category: str,
    currency: str
) -> list:
    """
    Compares category performance across data sources.

    Requires a category and a common currency.
    Returns average, minimum and maximum prices,
    product counts and observation counts for each source.
    """

    params = {
        "select": "*",
        "category": f"eq.{category}",
        "currency": f"eq.{currency}",
        "order": "average_price.asc",
        "limit": 100
    }

    results = data_api.get(
        "mart_category_performance",
        params
    )

    if len(results) < 2:
        return [{
            "message": (
                "Not enough sources available "
                "to compare this category."
            ),
            "results": results
        }]

    return results