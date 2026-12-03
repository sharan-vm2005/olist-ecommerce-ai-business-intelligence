
from app.queries import (
    get_top_product_categories,
    get_revenue_by_state,
    get_business_summary
)

from app.gemini_service import ask_gemini


def answer_business_question(question):
    question_lower = question.lower()

    if any(word in question_lower for word in [
        "category", "categories", "product", "products"
    ]):
        results = get_top_product_categories()

        data = {
            "top_product_categories_by_revenue": [
                {"category": category, "revenue": float(revenue)}
                for category, revenue in results
            ]
        }

    elif any(word in question_lower for word in [
        "state", "states", "region", "regional"
    ]):
        results = get_revenue_by_state()

        data = {
            "revenue_by_customer_state": [
                {"state": state, "revenue": float(revenue)}
                for state, revenue in results
            ]
        }

    elif any(word in question_lower for word in [
        "summary", "orders", "customers", "revenue",
        "business", "overall", "dataset"
    ]):
        orders, revenue, items, customers = get_business_summary()

        data = {
            "total_orders": orders,
            "product_revenue": float(revenue),
            "total_order_items": items,
            "total_customers": customers
        }

    else:
        return (
            "I can currently answer questions about product categories, "
            "customer states, and overall business metrics. "
            "Please ask a question related to one of these areas."
        )

    prompt = f"""
You are an e-commerce business intelligence assistant.

Answer the user's question using ONLY the database results below.

Rules:
- Do not invent numbers or business facts.
- Explain the results in simple professional language.
- If the data cannot answer the question, say so.
- Clearly distinguish product revenue from total payment value.
- Give useful business insights when supported by the data.

Database Results:
{data}

User Question:
{question}
"""

    return ask_gemini(prompt)


if __name__ == "__main__":
    question = "Which product categories generate the most revenue?"

    print("\nUSER QUESTION")
    print(question)

    print("\nAI BUSINESS INSIGHT")
    print("-" * 45)

    answer = answer_business_question(question)
    print(answer)
