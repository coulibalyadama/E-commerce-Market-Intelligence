
REQUIRED_FIELDS = [
    "source",
    "product_id",
    "title",
    "category",
    "price",
    "currency"
]

SUPPORTED_CURRENCIES = {"USD", "BRL", "EUR"}


def normalize_records(records):
    """Validate records produced by the source connectors."""

    validated_records = []

    for record in records:

        # Check required fields
        missing_fields = [
            field for field in REQUIRED_FIELDS
            if record.get(field) is None
        ]

        if missing_fields:
            raise ValueError(
                f"Missing fields: {missing_fields}"
            )

        # Validate price
        price = float(record["price"])

        if price < 0:
            raise ValueError("Price cannot be negative")

        # Validate currency
        if record["currency"] not in SUPPORTED_CURRENCIES:
            raise ValueError(
                f"Unsupported currency: {record['currency']}"
            )

        record["price"] = price

        validated_records.append(record)

    return validated_records
