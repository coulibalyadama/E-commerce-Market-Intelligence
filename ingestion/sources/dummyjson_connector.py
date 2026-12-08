
import requests

from .base_connector import BaseConnector


class DummyJSONConnector(BaseConnector):

    BASE_URL = "https://dummyjson.com"

    def extract(self):
        """Retrieve all products from DummyJSON."""

        products = []
        limit = 100
        skip = 0

        while True:
            response = requests.get(
                f"{self.BASE_URL}/products",
                params={"limit": limit, "skip": skip},
                timeout=30
            )

            response.raise_for_status()
            data = response.json()

            batch = data["products"]
            products.extend(batch)

            skip += len(batch)

            if skip >= data["total"] or not batch:
                break

        return {
            "products": products,
            "total": len(products)
        }

    def normalize(self, data):
        """Convert products into the common schema."""

        normalized = []

        for product in data["products"]:
            normalized.append({
                "source": "dummyjson",
                "product_id": str(product["id"]),
                "title": product["title"],
                "brand": product.get("brand"),
                "category": product["category"],
                "price": float(product["price"]),
                "currency": "USD",
                "rating": product.get("rating"),
                "stock": product.get("stock")
            })

        return normalized
