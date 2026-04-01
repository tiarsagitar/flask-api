# Customer Data Pipeline

## Project Structure

```
path/to/project/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                  # Flask REST API
│   ├── data/customers.json     # 22 seed customer records
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py                 # FastAPI app & endpoints
    ├── database.py             # SQLAlchemy engine / session
    ├── models/
    │   └── customer.py         # ORM model (customers table)
    ├── services/
    │   └── ingestion.py        # dlt pipeline + pagination helper
    ├── Dockerfile
    └── requirements.txt
```

## Quick Start

```bash
# Build images and start all three services
docker compose up -d --build

# Confirm all services are healthy
docker compose ps
```

## API Reference

### Flask Mock Server — `http://localhost:5000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `GET` | `/api/customers` | Paginated customer list (`?page=1&limit=10`) |
| `GET` | `/api/customers/{id}` | Single customer by ID |

**Paginated response shape:**
```json
{
  "data": [...],
  "total": 22,
  "page": 1,
  "limit": 10
}
```

### FastAPI Pipeline Service — `http://localhost:8000`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/ingest` | Fetch all from Flask → upsert into PostgreSQL |
| `GET` | `/api/customers` | Paginated results from database (`?page=1&limit=10`) |
| `GET` | `/api/customers/{id}` | Single customer from database |

Interactive API docs: **http://localhost:8000/docs**

---

## Test Commands

```bash

# Health check
curl http://localhost:5000/api/health

```

---

## Stopping Services

```bash
# Stop containers
docker compose down
```
