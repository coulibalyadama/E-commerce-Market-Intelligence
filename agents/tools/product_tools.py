from langchain_core.tools import tool

from agents.tools.api_client import data_api


@tool
def get_product_metrics(
    product_id: str = None,
    title: str = None,
    source: str = None
) -> list:
    """
    Retrieves historical metrics for an e-commerce product.

    Search using a product ID or a product title.
    Can also filter by source.

    Returns average, minimum and maximum prices,
    observation count and price variation.
    """

    if not product_id and not title:
        return [{
            "error": "Provide either product_id or title."
        }]

    params = {
        "select": "*",
        "limit": 100
    }

    if product_id:
        params["product_id"] = f"eq.{product_id}"

    if title:
        params["title"] = f"ilike.*{title}*"

    if source:
        params["source"] = f"eq.{source}"

    return data_api.get(
        "int_product_metrics",
        params
    )