
from pathlib import Path
import pandas as pd


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_order_items_dataset.csv"
ORDERS_FILE = PROJECT_ROOT / "data" / "processed" / "stg_orders.csv"
PRODUCTS_FILE = PROJECT_ROOT / "data" / "raw" / "olist_products_dataset.csv"
SELLERS_FILE = PROJECT_ROOT / "data" / "raw" / "olist_sellers_dataset.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_order_items.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_order_items.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load datasets
    items = pd.read_csv(RAW_FILE)
    orders = pd.read_csv(ORDERS_FILE)
    products = pd.read_csv(PRODUCTS_FILE)
    sellers = pd.read_csv(SELLERS_FILE)

    print("Raw order items:", len(items))

    # 2. Standardise column names
    for df in [items, orders, products, sellers]:
        df.columns = df.columns.str.strip().str.lower()

    # 3. Clean text identifiers
    for column in ["order_id", "product_id", "seller_id"]:
        items[column] = items[column].astype("string").str.strip()

    # 4. Convert numeric columns
    items["order_item_id"] = pd.to_numeric(
        items["order_item_id"], errors="coerce"
    )

    items["price"] = pd.to_numeric(
        items["price"], errors="coerce"
    )

    items["freight_value"] = pd.to_numeric(
        items["freight_value"], errors="coerce"
    )

    # 5. Convert shipping date
    items["shipping_limit_date"] = pd.to_datetime(
        items["shipping_limit_date"], errors="coerce"
    )

    # 6. Identify invalid records
    invalid_mask = (
        items["order_id"].isna()
        | items["product_id"].isna()
        | items["seller_id"].isna()
        | items["order_item_id"].isna()
        | items["price"].isna()
        | items["freight_value"].isna()
        | items["shipping_limit_date"].isna()
        | (items["price"] <= 0)
        | (items["freight_value"] < 0)
        | (items["order_item_id"] <= 0)
        | (items["order_item_id"] % 1 != 0)
    )

    # 7. Check composite key duplicates
    duplicate_mask = items.duplicated(
        subset=["order_id", "order_item_id"],
        keep=False
    )

    # 8. Check relationships
    valid_order_ids = set(orders["order_id"].dropna())
    valid_product_ids = set(products["product_id"].dropna())
    valid_seller_ids = set(sellers["seller_id"].dropna())

    invalid_reference_mask = (
        ~items["order_id"].isin(valid_order_ids)
        | ~items["product_id"].isin(valid_product_ids)
        | ~items["seller_id"].isin(valid_seller_ids)
    )

    rejected_mask = (
        invalid_mask
        | duplicate_mask
        | invalid_reference_mask
    )

    # 9. Separate accepted and rejected records
    accepted = items.loc[~rejected_mask].copy()
    rejected = items.loc[rejected_mask].copy()

    # 10. Add rejection reasons
    reasons = []

    for index, row in rejected.iterrows():
        row_reasons = []

        if pd.isna(row["order_id"]):
            row_reasons.append("Missing order_id")

        if pd.isna(row["product_id"]):
            row_reasons.append("Missing product_id")

        if pd.isna(row["seller_id"]):
            row_reasons.append("Missing seller_id")

        if pd.isna(row["order_item_id"]):
            row_reasons.append("Invalid order_item_id")

        if pd.isna(row["price"]) or row["price"] <= 0:
            row_reasons.append("Invalid price")

        if pd.isna(row["freight_value"]) or row["freight_value"] < 0:
            row_reasons.append("Invalid freight value")

        if pd.isna(row["shipping_limit_date"]):
            row_reasons.append("Invalid shipping date")

        if row["order_id"] in valid_order_ids:
            pass
        else:
            row_reasons.append("Order not found")

        if row["product_id"] not in valid_product_ids:
            row_reasons.append("Product not found")

        if row["seller_id"] not in valid_seller_ids:
            row_reasons.append("Seller not found")

        if (
            pd.notna(row["order_item_id"])
            and (row["order_id"], row["order_item_id"])
            in set(
                zip(
                    items.loc[duplicate_mask, "order_id"],
                    items.loc[duplicate_mask, "order_item_id"]
                )
            )
        ):
            row_reasons.append("Duplicate order-item key")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # 11. Save results
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # 12. Print summary
    print("\nORDER ITEMS STAGING SUMMARY")
    print("-" * 40)

    print(f"Raw records:       {len(items):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
