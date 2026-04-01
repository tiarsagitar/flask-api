import os
from datetime import date as date_type
from datetime import datetime

import dlt
import requests

FLASK_BASE_URL: str = os.getenv("FLASK_BASE_URL", "http://localhost:5000")


def fetch_all_customers(base_url: str | None = None) -> list[dict]:
    if base_url is None:
        base_url = FLASK_BASE_URL

    customers: list[dict] = []
    page = 1
    limit = 100

    while True:
        response = requests.get(
            f"{base_url}/api/customers",
            params={"page": page, "limit": limit},
            timeout=30,
        )
        response.raise_for_status()
        payload: dict = response.json()

        batch: list[dict] = payload.get("data", [])
        customers.extend(batch)

        total: int = payload.get("total", 0)
        if not batch or len(customers) >= total:
            break
        page += 1

    return customers


@dlt.resource(name="customers", primary_key="customer_id", write_disposition="merge")
def customers_resource(records: list[dict]):
    for r in records:
        yield {
            "customer_id": r["customer_id"],
            "first_name": r["first_name"],
            "last_name": r["last_name"],
            "email": r["email"],
            "phone": r.get("phone"),
            "address": r.get("address"),
            "date_of_birth": (
                date_type.fromisoformat(r["date_of_birth"])
                if r.get("date_of_birth")
                else None
            ),
            "account_balance": (
                float(r["account_balance"])
                if r.get("account_balance") is not None
                else None
            ),
            "created_at": (
                datetime.fromisoformat(r["created_at"])
                if r.get("created_at")
                else None
            ),
        }


def run_pipeline(customers: list[dict], database_url: str) -> int:
    pipeline = dlt.pipeline(
        pipeline_name="customer_pipeline",
        destination=dlt.destinations.postgres(credentials=database_url),
        dataset_name="public",
    )
    pipeline.run(customers_resource(customers))
    return len(customers)
