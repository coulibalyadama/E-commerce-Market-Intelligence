
from typing import Annotated, Any

from langchain_core.tools import tool
from pydantic import BeforeValidator

from agents.tools.api_client import data_api


def _normalize_filter(value: Any) -> str | None:
    if value is None or (isinstance(value, dict) and not value):
        return None

    if not isinstance(value, str):
        raise ValueError("Filters must be strings or null.")

    normalized = value.strip()
    if normalized.casefold() in {
        "", "null", "<null>", "none", "all", "toutes", "tous"
    }:
        return None

    return normalized


_FilterInput = Annotated[str | None, BeforeValidator(_normalize_filter)]


def load_available_categories(
    timeout: float | None = None,
) -> list[str]:
    rows = data_api.get(
        "mart_category_performance",
        params={
            "select": "category",
            "source": "eq.ebay",
            "order": "category.asc",
            "limit": 1000,
        },
        timeout=timeout,
    )
    return sorted(
        {
            row["category"]
            for row in rows
            if row.get("category") and row["category"] != "unknown"
        },
        key=str.casefold,
    )


@tool
def get_available_categories() -> list[str]:
    """List the eBay categories present in the loaded analytics data."""

    return load_available_categories()


@tool
def get_category_performance(
    category: str,
    currency: _FilterInput = None
) -> list | dict:
    """
    Retrieves category performance metrics.

    Retrieves eBay category performance, optionally filtered by category
    and currency.
    Returns product counts, observation counts,
    average prices, minimum prices and maximum prices.
    """

    category = category.strip()
    currency = _normalize_filter(currency)

    if not category:
        return {
            "status": "no_data",
            "message": (
                "Précisez une catégorie eBay disponible dans le sélecteur."
            ),
            "results": []
        }

    params = {
        "select": "*",
        "source": "eq.ebay",
        "order": "average_price.desc",
        "limit": 100
    }

    if category:
        params["category"] = f"eq.{category}"

    if currency:
        params["currency"] = f"eq.{currency.upper()}"

    results = data_api.get("mart_category_performance", params)
    if not results:
        return {
            "status": "no_data",
            "message": (
                f"La catégorie « {category or 'demandée'} » n'est pas "
                "présente dans les données eBay chargées. Choisissez une "
                "catégorie disponible dans le sélecteur."
            ),
            "results": []
        }

    return results


@tool
def get_top_categories() -> dict:
    """
    Return the five eBay categories with the highest average product prices.

    Call this tool without arguments for questions asking which eBay
    categories are the most expensive.
    """

    params = {
        "select": "*",
        "order": "average_price.desc",
        "limit": 5,
        "source": "eq.ebay",
    }

    results = data_api.get(
        "mart_category_performance",
        params=params
    )

    if not results:
        return {
            "status": "no_data",
            "message": "Aucune donnée de catégorie eBay n'est disponible.",
            "results": []
        }

    return {
        "status": "success",
        "source": "ebay",
        "results": results
    }
