import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models.customer import Customer
from services.ingestion import FLASK_BASE_URL, fetch_all_customers, run_pipeline

DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/customer_db",
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Customer Data Pipeline",
    description="",
    version="1.0.0"
)

@app.post("/api/ingest")
def ingest_customers():
    try:
        customers = fetch_all_customers(FLASK_BASE_URL)
        if not customers:
            return {"status": "success", "records_processed": 0}
        count = run_pipeline(customers, DATABASE_URL)
        return {"status": "success", "records_processed": count}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/customers")
def list_customers(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    offset = (page - 1) * limit
    try:
        total: int = (
            db.execute(text("SELECT COUNT(*) FROM customers")).scalar() or 0
        )
        rows = (
            db.execute(
                text(
                    """
                    SELECT customer_id, first_name, last_name, email, phone, address,
                           date_of_birth, account_balance, created_at
                    FROM customers
                    ORDER BY created_at
                    LIMIT :limit OFFSET :offset
                    """
                ),
                {"limit": limit, "offset": offset},
            )
            .mappings()
            .all()
        )
        return {
            "data": [dict(r) for r in rows],
            "total": total,
            "page": page,
            "limit": limit,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    try:
        row = (
            db.execute(
                text(
                    """
                    SELECT customer_id, first_name, last_name, email, phone, address,
                           date_of_birth, account_balance, created_at
                    FROM customers
                    WHERE customer_id = :customer_id
                    """
                ),
                {"customer_id": customer_id},
            )
            .mappings()
            .first()
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    if row is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return dict(row)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
