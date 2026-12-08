import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, SecretStr


_DEFAULT_CORS_ORIGINS = (
    "http://localhost:8501",
    "http://127.0.0.1:8501",
)


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True, validate_default=True)

    data_api_url: AnyHttpUrl
    data_api_schema: str = Field(min_length=1)
    data_api_key: SecretStr | None = None
    data_api_timeout_seconds: float = Field(default=20, gt=0)
    ollama_base_url: AnyHttpUrl
    ollama_model: str = Field(min_length=1)
    ollama_timeout_seconds: float = Field(default=180, gt=0)
    health_check_timeout_seconds: float = Field(default=3, gt=0)
    cors_origins: list[AnyHttpUrl]

    @classmethod
    def from_environment(cls) -> "Settings":
        load_dotenv(Path(__file__).resolve().with_name(".env"))
        configured_origins = os.getenv("CORS_ORIGINS")
        origins = (
            [
                value.strip()
                for value in configured_origins.split(",")
                if value.strip()
            ]
            if configured_origins is not None
            else list(_DEFAULT_CORS_ORIGINS)
        )
        return cls(
            data_api_url=os.getenv("DATA_API_URL", "http://localhost:3000"),
            data_api_schema=os.getenv("DATA_API_SCHEMA", "analytics"),
            data_api_key=os.getenv("DATA_API_KEY") or None,
            data_api_timeout_seconds=os.getenv(
                "DATA_API_TIMEOUT_SECONDS",
                "20",
            ),
            ollama_base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434",
            ),
            ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2:3b"),
            ollama_timeout_seconds=os.getenv("OLLAMA_TIMEOUT_SECONDS", "180"),
            health_check_timeout_seconds=os.getenv(
                "HEALTH_CHECK_TIMEOUT_SECONDS",
                "3",
            ),
            cors_origins=origins,
        )


settings = Settings.from_environment()
