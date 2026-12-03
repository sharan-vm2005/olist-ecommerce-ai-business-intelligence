
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def test_customers_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_customers.csv")

    assert len(df) == 99441
    assert df["customer_id"].notna().all()
    assert df["customer_id"].is_unique


def test_orders_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_orders.csv")

    assert len(df) == 99441
    assert df["order_id"].notna().all()
    assert df["order_id"].is_unique


def test_order_items_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_order_items.csv")

    assert len(df) == 112650
    assert df["order_id"].notna().all()
    assert df["order_item_id"].notna().all()

    assert not df.duplicated(
        subset=["order_id", "order_item_id"]
    ).any()

def test_payments_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_order_payments.csv")

    assert len(df) == 103875
    assert df["order_id"].notna().all()
    assert df["payment_sequential"].notna().all()
    assert not df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).any()
    assert (df["payment_value"] > 0).all()


def test_products_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_products.csv")

    assert len(df) == 32945
    assert df["product_id"].notna().all()
    assert df["product_id"].is_unique


def test_sellers_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_sellers.csv")

    assert len(df) == 3095
    assert df["seller_id"].notna().all()
    assert df["seller_id"].is_unique


def test_category_translation_staging():
    df = pd.read_csv(
        PROCESSED_DIR / "stg_category_translation.csv"
    )

    assert len(df) == 71
    assert df["product_category_name"].notna().all()
    assert df["product_category_name"].is_unique


def test_reviews_staging():
    df = pd.read_csv(PROCESSED_DIR / "stg_reviews.csv")

    assert len(df) == 99224
    assert df["review_id"].notna().all()
    assert df["order_id"].notna().all()

def test_rejected_payments():
    df = pd.read_csv(
        PROCESSED_DIR / "rejected_order_payments.csv"
    )
    assert len(df) == 11


def test_rejected_products():
    df = pd.read_csv(
        PROCESSED_DIR / "rejected_products.csv"
    )
    assert len(df) == 6


def test_timestamp_anomalies():
    df = pd.read_csv(
        PROCESSED_DIR / "order_timestamp_anomalies.csv"
    )
    assert len(df) == 1382
