
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_sellers_dataset.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_sellers.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_sellers.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Read raw seller data
    sellers = pd.read_csv(RAW_FILE)

    print("Raw seller records:", len(sellers))

    # Standardise column names
    sellers.columns = sellers.columns.str.strip().str.lower()

    # Clean text columns
    for column in ["seller_id", "seller_city", "seller_state"]:
        sellers[column] = (
            sellers[column].astype("string").str.strip()
        )

    # Clean postal code
    sellers["seller_zip_code_prefix"] = (
        sellers["seller_zip_code_prefix"]
        .astype("string")
        .str.strip()
        .str.zfill(5)
    )

    # Identify invalid records
    invalid_mask = (
        sellers["seller_id"].isna()
        | (sellers["seller_id"] == "")
        | sellers["seller_zip_code_prefix"].isna()
        | (sellers["seller_zip_code_prefix"] == "")
        | sellers["seller_city"].isna()
        | (sellers["seller_city"] == "")
        | sellers["seller_state"].isna()
        | (sellers["seller_state"] == "")
        | (sellers["seller_state"].str.len() != 2)
    )

    # Check duplicate seller IDs
    duplicate_mask = sellers.duplicated(
        subset=["seller_id"], keep=False
    )

    rejected_mask = invalid_mask | duplicate_mask

    accepted = sellers.loc[~rejected_mask].copy()
    rejected = sellers.loc[rejected_mask].copy()

    # Record rejection reasons
    reasons = []

    for index, row in rejected.iterrows():

        row_reasons = []

        if pd.isna(row["seller_id"]) or row["seller_id"] == "":
            row_reasons.append("Missing seller ID")

        if (
            pd.isna(row["seller_zip_code_prefix"])
            or row["seller_zip_code_prefix"] == ""
        ):
            row_reasons.append("Missing postal code")

        if pd.isna(row["seller_city"]) or row["seller_city"] == "":
            row_reasons.append("Missing seller city")

        if pd.isna(row["seller_state"]) or row["seller_state"] == "":
            row_reasons.append("Missing seller state")
        elif len(row["seller_state"]) != 2:
            row_reasons.append("Invalid seller state")

        if row["seller_id"] in set(
            sellers.loc[duplicate_mask, "seller_id"]
        ):
            row_reasons.append("Duplicate seller ID")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # Save output files
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # Print summary
    print("\nSELLERS STAGING SUMMARY")
    print("----------------------------------------")
    print(f"Raw records:       {len(sellers):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
