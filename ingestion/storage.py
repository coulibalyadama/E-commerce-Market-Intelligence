
import json
from pathlib import Path
from datetime import datetime, timezone


class Storage:

    def __init__(self, base_dir="data"):
        self.base_dir = Path(base_dir)

    def save_json(self, data, layer, source, run_id):
        """Save data into Bronze or Silver layer."""

        if layer not in {"bronze", "silver"}:
            raise ValueError(f"Unknown storage layer: {layer}")

        output_dir = self.base_dir / layer / source
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{source}_{run_id}.json"
        output_path = output_dir / filename

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path

    @staticmethod
    def generate_run_id():
        """Generate a unique timestamp for an extraction."""

        return datetime.now(timezone.utc).strftime(
            "%Y%m%d_%H%M%S"
        )
