import os
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from config.settings import Settings


class SettingsTests(unittest.TestCase):

    def test_reads_cors_origins_and_timeouts_from_environment(self):
        with patch.dict(os.environ, {
            "CORS_ORIGINS": "https://app.example.com, http://localhost:8502",
            "DATA_API_TIMEOUT_SECONDS": "5",
        }):
            settings = Settings.from_environment()

        self.assertEqual(
            [str(origin).rstrip("/") for origin in settings.cors_origins],
            ["https://app.example.com", "http://localhost:8502"],
        )
        self.assertEqual(settings.data_api_timeout_seconds, 5)

    def test_rejects_non_positive_service_timeouts(self):
        with patch.dict(os.environ, {"OLLAMA_TIMEOUT_SECONDS": "0"}):
            with self.assertRaises(ValidationError):
                Settings.from_environment()


if __name__ == "__main__":
    unittest.main()
