
CREATE SCHEMA IF NOT EXISTS analytics;

-- 1. Customer dimension
CREATE TABLE IF NOT EXISTS analytics.dim_customers (
    customer_key SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) UNIQUE,
    customer_unique_id VARCHAR(50),
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);

-- 2. Product dimension
CREATE TABLE IF NOT EXISTS analytics.dim_products (
    product_key SERIAL PRIMARY KEY,
    product_id VARCHAR(50) UNIQUE,
    product_category_name VARCHAR(100),
    product_category_english VARCHAR(100)
);

-- 3. Seller dimension
CREATE TABLE IF NOT EXISTS analytics.dim_sellers (
    seller_key SERIAL PRIMARY KEY,
    seller_id VARCHAR(50) UNIQUE,
    seller_city VARCHAR(100),
    seller_state VARCHAR(10)
);

-- 4. Date dimension
CREATE TABLE IF NOT EXISTS analytics.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    day INTEGER,
    day_of_week VARCHAR(20)
);

-- 5. Order Items Fact Table
CREATE TABLE IF NOT EXISTS analytics.fact_order_items (
    order_id VARCHAR(50),
    order_item_id INTEGER,
    customer_key INTEGER REFERENCES analytics.dim_customers(customer_key),
    product_key INTEGER REFERENCES analytics.dim_products(product_key),
    seller_key INTEGER REFERENCES analytics.dim_sellers(seller_key),
    order_purchase_date_key INTEGER REFERENCES analytics.dim_date(date_key),
    order_status VARCHAR(30),
    shipping_limit_date TIMESTAMP,
    price NUMERIC(12,2),
    freight_value NUMERIC(12,2),
    PRIMARY KEY (order_id, order_item_id)
);


-- 6. Payments Fact Table
CREATE TABLE IF NOT EXISTS analytics.fact_payments (
    order_id VARCHAR(50),
    payment_sequential INTEGER,
    payment_type VARCHAR(30),
    payment_installments INTEGER,
    payment_value NUMERIC(12,2),
    PRIMARY KEY (order_id, payment_sequential)
);


-- 7. Reviews Fact Table
CREATE TABLE IF NOT EXISTS analytics.fact_reviews (
    review_key SERIAL PRIMARY KEY,
    review_id VARCHAR(50),
    order_id VARCHAR(50),
    review_score INTEGER,
    review_creation_date TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);
