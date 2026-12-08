
import json

from database.connection import get_connection


def load_products(json_path, run_id):
    """Load normalized JSON records into PostgreSQL."""

    with open(json_path, encoding="utf-8") as file:
        products = json.load(file)

    query = """
        INSERT INTO product_observations (
            source,
            product_id,
            title,
            category,
            price,
            currency,
            record_type,
            run_id
        )
        VALUES (
            %(source)s,
            %(product_id)s,
            %(title)s,
            %(category)s,
            %(price)s,
            %(currency)s,
            %(record_type)s,
            %(run_id)s
        )
    """

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            for product in products:
                record = {
                    "source": product["source"],
                    "product_id": product["product_id"],
                    "title": product["title"],
                    "category": product.get("category"),
                    "price": product["price"],
                    "currency": product["currency"],
                    "record_type": product.get(
                        "record_type", "product_listing"
                    ),
                    "run_id": run_id,
                }
                cursor.execute(query, record)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print(f"{len(products)} products loaded into PostgreSQL.")
