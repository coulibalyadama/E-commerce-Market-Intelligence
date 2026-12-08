
import argparse

from ingestion.sources.dummyjson_connector import DummyJSONConnector
from ingestion.sources.olist_connector import OlistConnector
from ingestion.sources.ebay_connector import EbayConnector

from ingestion.normalizer import normalize_records
from ingestion.storage import Storage


CONNECTORS = {
    "dummyjson": DummyJSONConnector,
    "olist": OlistConnector,
    "ebay": EbayConnector
}


def run_pipeline(source):
    """Execute the ingestion pipeline for a given source."""

    if source not in CONNECTORS:
        raise ValueError(f"Unknown source: {source}")

    print(f"\nStarting ingestion from {source}...")

    # Initialize connector
    connector = CONNECTORS[source]()

    # Extract raw data
    raw_data = connector.extract()

    print("Extraction completed.")

    # Normalize data
    normalized_data = connector.normalize(raw_data)

    # Validate normalized data
    validated_data = normalize_records(normalized_data)

    print(f"{len(validated_data)} records validated.")

    # Save data
    storage = Storage()
    run_id = storage.generate_run_id()

    bronze_path = storage.save_json(
        raw_data,
        layer="bronze",
        source=source,
        run_id=run_id
    )

    silver_path = storage.save_json(
        validated_data,
        layer="silver",
        source=source,
        run_id=run_id
    )

    print(f"Bronze data saved: {bronze_path}")
    print(f"Silver data saved: {silver_path}")

    print("\nPipeline completed successfully!")

    return {
        "run_id": run_id,
        "silver_path": str(silver_path)
    }


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="E-commerce data ingestion pipeline"
    )

    parser.add_argument(
        "--source",
        required=True,
        choices=CONNECTORS.keys(),
        help="Data source to extract"
    )

    args = parser.parse_args()

    run_pipeline(args.source)
