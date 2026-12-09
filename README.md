# Agentic Data Intelligence Platform for e-commerce

An e-commerce analytics platform built around active eBay listings. It collects listing observations, stores them in PostgreSQL, transforms them with dbt, and makes them available through a Streamlit dashboard and a conversational agent.

## Features

- Ingestion of data from eBay's API.
- Category analytics, including product and observation counts, average price, minimum, and maximum.
- Price variation tracking and price distribution analysis.
- Airflow orchestration for extraction, loading, dbt transformations, and tests.
- FastAPI and Streamlit interfaces.

## Architecture

| Service | Role |
| --- | --- |
| PostgreSQL | Stores listing observations and analytics models |
| Airflow + dbt | Orchestrates and transforms the data pipeline |
| PostgREST | Provides HTTP access to analytics models |
| FastAPI + LangChain | API for the Market Analyst agent |
| Market Analyst Agent | Local LLM with SQL-backed dbt analytics and Python price-distribution tools |
| Streamlit | Analytics dashboard and direct answers from the Market Analyst |
| Ollama | Local language model used by the Market Analyst |

## Requirements

- Docker Desktop with Docker Compose
- An eBay **Production** OAuth token with the scope `https://api.ebay.com/oauth/api_scope`
- Ollama installed on the host, with the `llama3.2:3b` model available

```powershell
ollama pull llama3.2:3b
```

## Setup

1. From the repository root, create or update `config/.env`:

   ```env
   EBAY_ACCESS_TOKEN=<your_ebay_oauth_token>
   # Optional when PostgREST requires an API key
   DATA_API_KEY=
   DATA_API_URL=http://localhost:3000
   DATA_API_SCHEMA=analytics
   DATA_API_TIMEOUT_SECONDS=20
   OLLAMA_BASE_URL=http://localhost:11434
   OLLAMA_MODEL=llama3.2:3b
   OLLAMA_TIMEOUT_SECONDS=180
   HEALTH_CHECK_TIMEOUT_SECONDS=3
   CORS_ORIGINS=http://localhost:8501,http://127.0.0.1:8501
   ```

   The service settings are validated at startup. Docker Compose overrides the internal API and Ollama URLs. The Streamlit host port defaults to `8501`; if you change it, update `CORS_ORIGINS` too.

2. Start PostgreSQL and initialize the database **only on the first installation**:

   ```powershell
   docker compose --env-file .\config\.env up -d postgres
   Get-Content .\database\schema.sql | docker compose --env-file .\config\.env exec -T postgres psql -U ecommerce_user -d ecommerce_db
   Get-Content .\database\permissions.sql | docker compose --env-file .\config\.env exec -T postgres psql -U ecommerce_user -d ecommerce_db
   ```

3. Build and start the services:

   ```powershell
   docker compose --env-file .\config\.env up --build -d
   ```

For an existing database, apply this migration once before triggering the Airflow DAG:

```powershell
Get-Content .\database\migrations\001_remove_unsupported_ebay_fields.sql | docker compose --env-file .\config\.env exec -T postgres psql -U ecommerce_user -d ecommerce_db
```

## Access

- **Streamlit:** `http://localhost:8501`
- **Airflow:** `http://localhost:8080`
- **FastAPI docs:** `http://localhost:8000/docs`
- **API readiness:** `http://localhost:8000/ready`
- **PostgREST:** `http://localhost:3000`

## Tests

Run the test suite from the repository root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

In Airflow, trigger the `ecommerce_pipeline` DAG. It runs ingestion, loads data into PostgreSQL, then runs `dbt run` and `dbt test`. The initial Airflow username is `admin`; set its password with:

```powershell
docker compose --env-file .\config\.env exec airflow airflow users reset-password --username admin
```

If the eBay token expires or changes, update `config/.env` and recreate the Airflow container so it reloads the value:

```powershell
docker compose --env-file .\config\.env up -d --force-recreate airflow
```
