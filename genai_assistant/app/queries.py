from app.database import get_connection


def get_top_product_categories(limit=10):
    conn = get_connection()

    query = """
        SELECT
            p.product_category_english,
            SUM(f.price) AS total_revenue
        FROM analytics.fact_order_items f
        JOIN analytics.dim_products p
            ON f.product_key = p.product_key
        GROUP BY p.product_category_english
        ORDER BY total_revenue DESC
        LIMIT %s;
    """

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (limit,))
            results = cursor.fetchall()

        return results

    finally:
        conn.close()

def get_revenue_by_state(limit=10):
    conn = get_connection()

    query = """
        SELECT
            c.customer_state,
            SUM(f.price) AS total_revenue
        FROM analytics.fact_order_items f
        JOIN analytics.dim_customers c
            ON f.customer_key = c.customer_key
        GROUP BY c.customer_state
        ORDER BY total_revenue DESC
        LIMIT %s;
    """

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, (limit,))
            return cursor.fetchall()

    finally:
        conn.close()

def get_business_summary():
    conn = get_connection()

    query = """
        SELECT
            COUNT(DISTINCT f.order_id) AS total_orders,
            SUM(f.price) AS product_revenue,
            COUNT(*) AS total_order_items,
            COUNT(DISTINCT c.customer_unique_id) AS total_customers
        FROM analytics.fact_order_items f
        JOIN analytics.dim_customers c
            ON f.customer_key = c.customer_key;
    """

    try:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchone()

    finally:
        conn.close()

if __name__ == "__main__":
    print("\nTOP 10 PRODUCT CATEGORIES BY REVENUE")
    print("-" * 45)

    for category, revenue in get_top_product_categories():
        print(f"{category}: R$ {revenue:,.2f}")

    print("\nTOP CUSTOMER STATES BY REVENUE")
    print("-" * 45)

    for state, revenue in get_revenue_by_state():
        print(f"{state}: R$ {revenue:,.2f}")

    print("\nBUSINESS SUMMARY")
    print("-" * 45)

    orders, revenue, items, customers = get_business_summary()

    print(f"Total Orders: {orders:,}")
    print(f"Product Revenue: R$ {revenue:,.2f}")
    print(f"Total Order Items: {items:,}")
    print(f"Total Customers: {customers:,}")