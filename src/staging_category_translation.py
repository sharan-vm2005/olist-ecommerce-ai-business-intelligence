
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "product_category_name_translation.csv"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_category_translation.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_category_translation.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Read raw category translation data
    categories = pd.read_csv(RAW_FILE)

    print("Raw category records:", len(categories))

    # Standardise column names
    categories.columns = categories.columns.str.strip().str.lower()

    # Clean text columns
    for column in [
        "product_category_name",
        "product_category_name_english"
    ]:
        categories[column] = (
            categories[column].astype("string").str.strip().str.lower()
        )

    # Identify invalid records
    invalid_mask = (
        categories["product_category_name"].isna()
        | (categories["product_category_name"] == "")
        | categories["product_category_name_english"].isna()
        | (categories["product_category_name_english"] == "")
    )

    # Check duplicate Portuguese category names
    duplicate_mask = categories.duplicated(
        subset=["product_category_name"],
        keep=False
    )

    rejected_mask = invalid_mask | duplicate_mask

    accepted = categories.loc[~rejected_mask].copy()
    rejected = categories.loc[rejected_mask].copy()

    # Record rejection reasons
    reasons = []

    for index, row in rejected.iterrows():

        row_reasons = []

        if (
            pd.isna(row["product_category_name"])
            or row["product_category_name"] == ""
        ):
            row_reasons.append("Missing Portuguese category name")

        if (
            pd.isna(row["product_category_name_english"])
            or row["product_category_name_english"] == ""
        ):
            row_reasons.append("Missing English category name")

        if row["product_category_name"] in set(
            categories.loc[duplicate_mask, "product_category_name"]
        ):
            row_reasons.append("Duplicate Portuguese category name")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # Save output files
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # Print summary
    print("\nCATEGORY TRANSLATION STAGING SUMMARY")
    print("----------------------------------------")
    print(f"Raw records:       {len(categories):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
