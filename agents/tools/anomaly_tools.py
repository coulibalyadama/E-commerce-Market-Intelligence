from langchain_core.tools import tool

from agents.tools.api_client import data_api


@tool
def detect_price_anomalies() -> list:
    """
    Return up to five eBay listings with the largest non-zero observed
    price variations. Call this tool without arguments.
    """

    params = {
        "select": "*",
        "source": "eq.ebay",
        "price_variation_pct": "gt.0",
        "order": "price_variation_pct.desc",
        "limit": 5
    }

    return data_api.get(
        "int_product_metrics",
        params
    )