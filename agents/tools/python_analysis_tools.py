import math
from statistics import fmean, median, quantiles

from langchain_core.tools import tool

from agents.tools.api_client import data_api


PAGE_SIZE = 1000
MAX_ROWS = 10000


def _price_buckets(values: list[float], currency: str) -> list[dict]:
    minimum = min(values)
    maximum = max(values)

    if minimum == maximum:
        return [{
            "price_range": f"{minimum:.2f} {currency}",
            "product_count": len(values)
        }]

    bucket_count = min(5, len(values))
    width = (maximum - minimum) / bucket_count
    counts = [0] * bucket_count

    for value in values:
        index = min(int((value - minimum) / width), bucket_count - 1)
        counts[index] += 1

    buckets = []
    for index, count in enumerate(counts):
        lower_bound = minimum + index * width
        upper_bound = (
            maximum
            if index == bucket_count - 1
            else minimum + (index + 1) * width
        )
        buckets.append({
            "price_range": (
                f"{lower_bound:.2f} - {upper_bound:.2f} {currency}"
            ),
            "product_count": count
        })
    return buckets


@tool
def analyze_price_distribution(
    category: str | None = None,
    currency: str | None = None
) -> dict:
    """Analyze the distribution of eBay listing average prices using Python.

    Optionally filter by an exact eBay category and currency. Results are
    based on per-listing average prices from the dbt product metrics model.
    """

    category = category.strip() if category else None
    currency = currency.strip().upper() if currency else None
    rows = []
    offset = 0
    truncated = False

    while offset <= MAX_ROWS:
        page_size = min(PAGE_SIZE, MAX_ROWS + 1 - offset)
        params = {
            "select": "currency,average_price",
            "source": "eq.ebay",
            "order": "average_price.asc",
            "limit": page_size,
            "offset": offset
        }
        if category:
            params["category"] = f"eq.{category}"
        if currency:
            params["currency"] = f"eq.{currency}"

        page = data_api.get("int_product_metrics", params)
        rows.extend(page)

        if len(rows) > MAX_ROWS:
            rows = rows[:MAX_ROWS]
            truncated = True
            break
        if len(page) < page_size:
            break
        offset += page_size

    grouped_prices: dict[str, list[float]] = {}

    for row in rows:
        price = row.get("average_price")
        if price is None:
            raise ValueError(
                "The product metrics API returned an item without an average price."
            )
        try:
            numeric_price = float(price)
        except (TypeError, ValueError) as error:
            raise ValueError(
                "The product metrics API returned a non-numeric average price."
            ) from error

        if not math.isfinite(numeric_price) or numeric_price < 0:
            raise ValueError(
                "The product metrics API returned an invalid average price."
            )

        item_currency = row.get("currency")
        if not item_currency:
            raise ValueError(
                "The product metrics API returned an item without a currency."
            )
        grouped_prices.setdefault(item_currency, []).append(numeric_price)

    if not grouped_prices:
        return {
            "status": "no_data",
            "message": "Aucune annonce eBay ne correspond aux filtres."
        }

    groups = []
    for item_currency, values in sorted(grouped_prices.items()):
        quartiles = (
            quantiles(values, n=4, method="inclusive")
            if len(values) > 1
            else [values[0], values[0], values[0]]
        )
        groups.append({
            "currency": item_currency,
            "product_count": len(values),
            "average_price": round(fmean(values), 2),
            "median_price": round(median(values), 2),
            "minimum_price": round(min(values), 2),
            "maximum_price": round(max(values), 2),
            "first_quartile": round(quartiles[0], 2),
            "third_quartile": round(quartiles[2], 2),
            "buckets": _price_buckets(values, item_currency)
        })

    return {
        "status": "success",
        "source": "ebay",
        "category": category,
        "truncated": truncated,
        "groups": groups
    }
