
from pathlib import Path
from getpass import getpass

import pandas as pd
from sqlalchemy import create_engine, URL, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DATABASE = "olist_analytics"
USERNAME = "postgres"
HOST = "localhost"
PORT = 5432

TABLES = {
    "stg_customers": "stg_customers.csv",
    "stg_orders": "stg_orders.csv",
    "stg_order_items": "stg_order_items.csv",
    "stg_order_payments": "stg_order_payments.csv",
    "stg_products": "stg_products.csv",
    "stg_sellers": "stg_sellers.csv",
    "stg_category_translation": "stg_category_translation.csv",
    "stg_reviews": "stg_reviews.csv"
}

DATE_COLUMNS = {
    "stg_orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],
    "stg_order_items": ["shipping_limit_date"],
    "stg_reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ]
}

INTEGER_COLUMNS = {
    "stg_order_items": ["order_item_id"],
    "stg_order_payments": [
        "payment_sequential",
        "payment_installments"
    ],
    "stg_products": [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty"
    ],
    "stg_reviews": ["review_score"]
}


def main():

    password = getpass("Enter PostgreSQL password: ")

    database_url = URL.create(
        "postgresql+psycopg2",
        username=USERNAME,
        password=password,
        host=HOST,
        port=PORT,
        database=DATABASE
    )

    engine = create_engine(database_url)

    try:
        with engine.begin() as connection:

            # Prevent accidental duplicate loading
            for table in TABLES:
                count = connection.execute(
                    text(f"SELECT COUNT(*) FROM staging.{table}")
                ).scalar()

                if count > 0:
                    print(
                        f"STOP: staging.{table} already contains {count} rows."
                    )
                    print("No CSV files were loaded.")
                    return

            # Load each CSV file
            for table, filename in TABLES.items():

                file_path = PROCESSED_DIR / filename

                df = pd.read_csv(file_path)

                # Convert date columns
                if table in DATE_COLUMNS:
                    for column in DATE_COLUMNS[table]:
                        df[column] = pd.to_datetime(
                            df[column], errors="coerce"
                        )

                # Convert nullable integer columns
                if table in INTEGER_COLUMNS:
                    for column in INTEGER_COLUMNS[table]:
                        df[column] = df[column].astype("Int64")

                # Load data into PostgreSQL
                df.to_sql(
                    name=table,
                    con=connection,
                    schema="staging",
                    if_exists="append",
                    index=False,
                    chunksize=1000,
                    method="multi"
                )

                print(f"Loaded {len(df):,} rows into staging.{table}")

        print("\nSTAGING DATA LOAD COMPLETED SUCCESSFULLY")

    except Exception as error:
        print("\nDATA LOADING FAILED")
        print(error)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
