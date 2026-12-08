
import os
import sys
import subprocess
from pathlib import Path
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator


# Project paths
PROJECT_DIR = Path("/opt/airflow/project")
DBT_PROJECT_DIR = PROJECT_DIR / "ecommerce_dbt"

# Make project modules accessible to Airflow
sys.path.insert(0, str(PROJECT_DIR))


def extract_data(**context):
    """Extract and normalize data from eBay."""

    os.chdir(PROJECT_DIR)

    from ingestion.extractor import run_pipeline

    result = run_pipeline("ebay")

    print(f"Extraction completed: {result}")

    return result


def load_data(**context):
    """Load Silver JSON data into PostgreSQL."""

    os.chdir(PROJECT_DIR)

    from database.loader import load_products

    # Retrieve extraction result from the previous task
    extraction_result = context["ti"].xcom_pull(
        task_ids="extract_data"
    )

    silver_path = extraction_result["silver_path"]
    run_id = extraction_result["run_id"]

    print(f"Loading file: {silver_path}")

    load_products(silver_path, run_id)


def run_dbt():
    """Execute dbt transformations."""

    subprocess.run(
        ["dbt", "run"],
        cwd=DBT_PROJECT_DIR,
        check=True
    )


def test_dbt():
    """Execute dbt data quality tests."""

    subprocess.run(
        ["dbt", "test"],
        cwd=DBT_PROJECT_DIR,
        check=True
    )


# DAG definition
with DAG(
    dag_id="ecommerce_pipeline",
    description="E-commerce data ingestion and transformation pipeline",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["ecommerce", "data-engineering"]
) as dag:

    extract_task = PythonOperator(
        task_id="extract_data",
        python_callable=extract_data
    )

    load_task = PythonOperator(
        task_id="load_data",
        python_callable=load_data
    )

    dbt_run_task = PythonOperator(
        task_id="dbt_run",
        python_callable=run_dbt
    )

    dbt_test_task = PythonOperator(
        task_id="dbt_test",
        python_callable=test_dbt
    )

    # Task dependencies
    extract_task >> load_task >> dbt_run_task >> dbt_test_task
