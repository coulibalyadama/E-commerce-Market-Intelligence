
import csv
from collections import defaultdict
from pathlib import Path

from .base_connector import BaseConnector


class OlistConnector(BaseConnector):

    def __init__(self, data_dir="data/olist"):
        self.data_dir = Path(data_dir)

    def extract(self):
        """Read products and order items from CSV files."""

        products_path = self.data_dir / "olist_products_dataset.csv"
        items_path = self.data_dir / "olist_order_items_dataset.csv"

        with open(products_path, encoding="utf-8") as file:
            products = list(csv.DictReader(file))

        with open(items_path, encoding="utf-8") as file:
            order_items = list(csv.DictReader(file))

        return {
            "products": products,
            "order_items": order_items
        }

    def normalize(self, data):
        """Create one record per product with its average transaction price."""

        prices = defaultdict(list)

        for item in data["order_items"]:
            prices[item["product_id"]].append(float(item["price"]))

        normalized = []

        for product in data["products"]:
            product_id = product["product_id"]
            product_prices = prices.get(product_id, [])

            if not product_prices:
                continue

            average_price = sum(product_prices) / len(product_prices)

            normalized.append({
                "source": "olist",
                "product_id": product_id,
                "title": f"Product {product_id}",
                "brand": None,
                "category": product.get("product_category_name"),
                "price": round(average_price, 2),
                "currency": "BRL",
                "rating": None,
                "stock": None
            })

        return normalized