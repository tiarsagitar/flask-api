import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")

with open(DATA_FILE, "r") as _f:
    CUSTOMERS: list[dict] = json.load(_f)

CUSTOMERS_BY_ID: dict[str, dict] = {c["customer_id"]: c for c in CUSTOMERS}

@app.route("/")
def root():
    return jsonify({"halo": "hai"})

@app.route("/api/customers")
def list_customers():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    page = max(page, 1)
    limit = max(min(limit, 100), 1)

    offset = (page - 1) * limit
    paginated = CUSTOMERS[offset : offset + limit]

    return jsonify(
        {
            "data": paginated,
            "total": len(CUSTOMERS),
            "page": page,
            "limit": limit,
        }
    )

@app.route("/api/customers/<customer_id>")
def get_customer(customer_id: str):
    customer = CUSTOMERS_BY_ID.get(customer_id)
    if customer is None:
        return (
            jsonify({"error": "Customer not found", "customer_id": customer_id}),
            404,
        )
    return jsonify(customer)

@app.route("/api/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
