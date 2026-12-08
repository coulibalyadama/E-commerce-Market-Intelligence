
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.market_analyst import ask_agent
from agents.tools.api_client import data_api

app = FastAPI(
    title="E-commerce Market Intelligence API",
    description="API for the Agentic E-commerce Market Intelligence Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Business question about e-commerce data"
    )


class ChatResponse(BaseModel):
    question: str
    answer: str


def _get_ebay_categories() -> list[str]:
    rows = data_api.get(
        "mart_category_performance",
        params={
            "select": "category",
            "source": "eq.ebay",
            "order": "category.asc",
            "limit": 1000
        }
    )

    return sorted({
        category
        for row in rows
        if (category := row.get("category"))
        and category != "unknown"
    }, key=str.casefold)


@app.get("/")
def root():
    return {
        "message": "E-commerce Market Intelligence API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/categories", response_model=list[str])
def categories():
    try:
        return _get_ebay_categories()
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to load eBay categories: {error}"
        ) from error


@app.get("/category-performance")
def category_performance(category: str = Query(min_length=1)):
    try:
        if category not in _get_ebay_categories():
            raise HTTPException(
                status_code=404,
                detail=f"Unknown eBay category: {category}"
            )

        return data_api.get(
            "mart_category_performance",
            params={
                "select": "*",
                "source": "eq.ebay",
                "category": f"eq.{category}",
                "order": "currency.asc",
                "limit": 100
            }
        )
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to load eBay category performance: {error}"
        ) from error


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        return ChatResponse(
            question=request.question,
            answer=ask_agent(request.question),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
