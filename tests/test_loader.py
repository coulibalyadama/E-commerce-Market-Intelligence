import json
import os
import tempfile
import unittest
from unittest.mock import patch

from database.loader import load_products


class FakeCursor:
    def __init__(self):
        self.executed = []

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def execute(self, query, record):
        self.executed.append((query, record))


class FakeConnection:
    def __init__(self):
        self.fake_cursor = FakeCursor()
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self):
        return self.fake_cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


class LoaderTests(unittest.TestCase):

    @patch("database.loader.get_connection")
    def test_loads_only_fields_available_from_ebay(self, get_connection):
        connection = FakeConnection()
        get_connection.return_value = connection
        product = {
            "source": "ebay",
            "product_id": "v1|123|0",
            "title": "Example listing",
            "category": "Cell Phones",
            "price": 99.99,
            "currency": "USD",
            "brand": None,
            "rating": None,
            "stock": None,
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            json_path = os.path.join(temp_dir, "products.json")
            with open(json_path, "w", encoding="utf-8") as file:
                json.dump([product], file)
            load_products(json_path, "run-123")

        query, record = connection.fake_cursor.executed[0]

        self.assertNotIn("brand", query)
        self.assertNotIn("rating", query)
        self.assertNotIn("stock", query)
        self.assertEqual(
            set(record),
            {
                "source",
                "product_id",
                "title",
                "category",
                "price",
                "currency",
                "record_type",
                "run_id",
            },
        )
        self.assertEqual(record["record_type"], "product_listing")
        self.assertEqual(record["run_id"], "run-123")
        self.assertTrue(connection.committed)
        self.assertFalse(connection.rolled_back)
        self.assertTrue(connection.closed)


if __name__ == "__main__":
    unittest.main()
