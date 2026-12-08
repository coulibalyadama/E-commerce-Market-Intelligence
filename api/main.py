
import logging

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.market_analyst import (
    MarketAnalystResponseError,
    MarketAnalystUnavailableError,
    ask_agent,
)
from agents.tools.api_client import DataAPIError, data_api
from agents.tools.category_tools import load_available_categories
from config.settings import settings


logger = logging.getLogger(__name__)

app = FastAPI(
    title="E-commerce Market Intelligence API",
    description="API for the Agentic E-commerce Market Intelligence Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        str(origin).rstrip("/")
        for origin in settings.cors_origins
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Business question about e-commerce data"
    )


class ChatResponse(BaseModel):
    question: str
    answer: str


class CategoryPerformance(BaseModel):
    source: str
    category: str
    currency: str
    observation_count: int
    unique_products: int
    average_price: float
    minimum_price: float | None = None
    maximum_price: float | None = None


@app.get("/")
def root():
    return {
        "message": "E-commerce Market Intelligence API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "alive"}


def _ollama_model_available() -> bool:
    response = requests.get(
        f"{str(settings.ollama_base_url).rstrip('/')}/api/tags",
        timeout=settings.health_check_timeout_seconds,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(
        payload.get("models"),
        list,
    ):
        raise ValueError("Ollama returned an invalid model list.")
    return any(
        isinstance(model, dict)
        and model.get("name") == settings.ollama_model
        for model in payload["models"]
    )


@app.get("/ready")
def readiness():
    dependencies = {"data_api": "ready", "ollama": "ready"}
    try:
        load_available_categories(
            timeout=settings.health_check_timeout_seconds
        )
    except DataAPIError:
        logger.exception("Data API readiness check failed.")
        dependencies["data_api"] = "unavailable"

    try:
        if not _ollama_model_available():
            dependencies["ollama"] = "model_missing"
    except (requests.RequestException, ValueError):
        logger.exception("Ollama readiness check failed.")
        dependencies["ollama"] = "unavailable"

    if any(status != "ready" for status in dependencies.values()):
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "dependencies": dependencies,
            },
        )
    return {"status": "ready", "dependencies": dependencies}


@app.get("/categories", response_model=list[str])
def categories():
    try:
        return load_available_categories()
    except DataAPIError as error:
        logger.exception("Could not load eBay categories.")
        raise HTTPException(
            status_code=502,
            detail="Analytics data service is unavailable."
        ) from error


@app.get(
    "/category-performance",
    response_model=list[CategoryPerformance],
)
def category_performance(
    category: str = Query(min_length=1),
) -> list[CategoryPerformance]:
    try:
        rows = data_api.get(
            "mart_category_performance",
            params={
                "select": "*",
                "source": "eq.ebay",
                "category": f"eq.{category}",
                "order": "currency.asc",
                "limit": 100
            }
        )
    except DataAPIError as error:
        logger.exception("Could not load eBay category performance.")
        raise HTTPException(
            status_code=502,
            detail="Analytics data service is unavailable."
        ) from error
    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"Unknown eBay category: {category}",
        )
    return [CategoryPerformance.model_validate(row) for row in rows]


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        return ChatResponse(
            question=request.question,
            answer=ask_agent(request.question),
        )
    except DataAPIError as error:
        logger.exception("Market Analyst could not access analytics data.")
        raise HTTPException(
            status_code=502,
            detail="Analytics data service is unavailable.",
        ) from error
    except MarketAnalystUnavailableError as error:
        logger.exception("Market Analyst service is unavailable.")
        raise HTTPException(
            status_code=503,
            detail="Market Analyst service is unavailable.",
        ) from error
    except MarketAnalystResponseError as error:
        logger.exception("Market Analyst returned no usable answer.")
        raise HTTPException(
            status_code=502,
            detail="Market Analyst returned an invalid response.",
        ) from error
