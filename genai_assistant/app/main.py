from fastapi import FastAPI
from app.queries import (
    get_top_product_categories,
    get_revenue_by_state,
    get_business_summary
)

app = FastAPI(
    title="Olist AI Business Insights Assistant",
    description="Business analytics API powered by PostgreSQL",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Olist Business Insights API is running"
    }


@app.get("/business-summary")
def business_summary():
    orders, revenue, items, customers = get_business_summary()

    return {
        "total_orders": orders,
        "product_revenue": float(revenue),
        "total_order_items": items,
        "total_customers": customers
    }


@app.get("/top-categories")
def top_categories():
    results = get_top_product_categories()

    return [
        {
            "category": category,
            "revenue": float(revenue)
        }
        for category, revenue in results
    ]


@app.get("/revenue-by-state")
def revenue_by_state():
    results = get_revenue_by_state()

    return [
        {
            "state": state,
            "revenue": float(revenue)
        }
        for state, revenue in results
    ]