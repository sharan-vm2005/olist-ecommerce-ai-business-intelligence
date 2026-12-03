
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_products_dataset.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_products.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_products.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Read raw product data
    products = pd.read_csv(RAW_FILE)

    print("Raw product records:", len(products))

    # Standardise column names
    products.columns = products.columns.str.strip().str.lower()

    # Clean product ID
    products["product_id"] = (
        products["product_id"].astype("string").str.strip()
    )

    # Clean product category
    products["product_category_name"] = (
        products["product_category_name"]
        .astype("string")
        .str.strip()
    )

    # Convert numeric columns
    numeric_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for column in numeric_columns:
        products[column] = pd.to_numeric(
            products[column], errors="coerce"
        )

    # Identify invalid records
    invalid_mask = (
        products["product_id"].isna()
        | (products["product_id"] == "")
        | products["product_weight_g"].isna()
        | products["product_length_cm"].isna()
        | products["product_height_cm"].isna()
        | products["product_width_cm"].isna()
        | (products["product_weight_g"] <= 0)
        | (products["product_length_cm"] <= 0)
        | (products["product_height_cm"] <= 0)
        | (products["product_width_cm"] <= 0)
        | (products["product_name_lenght"] < 0)
        | (products["product_description_lenght"] < 0)
        | (products["product_photos_qty"] < 0)
    )

    # Check duplicate product IDs
    duplicate_mask = products.duplicated(
        subset=["product_id"], keep=False
    )

    rejected_mask = invalid_mask | duplicate_mask

    accepted = products.loc[~rejected_mask].copy()
    rejected = products.loc[rejected_mask].copy()

    # Record rejection reasons
    reasons = []

    for index, row in rejected.iterrows():

        row_reasons = []

        if pd.isna(row["product_id"]) or row["product_id"] == "":
            row_reasons.append("Missing product ID")

        if pd.isna(row["product_weight_g"]):
            row_reasons.append("Missing or invalid product weight")
        elif row["product_weight_g"] <= 0:
            row_reasons.append("Invalid product weight")

        for column in [
            "product_length_cm",
            "product_height_cm",
            "product_width_cm"
        ]:
            if pd.isna(row[column]):
                row_reasons.append(f"Missing or invalid {column}")
            elif row[column] <= 0:
                row_reasons.append(f"Invalid {column}")

        for column in [
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty"
        ]:
            if pd.notna(row[column]) and row[column] < 0:
                row_reasons.append(f"Negative value in {column}")

        if row["product_id"] in set(
            products.loc[duplicate_mask, "product_id"]
        ):
            row_reasons.append("Duplicate product ID")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # Save accepted and rejected records
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # Print summary
    print("\nPRODUCTS STAGING SUMMARY")
    print("----------------------------------------")
    print(f"Raw records:       {len(products):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
