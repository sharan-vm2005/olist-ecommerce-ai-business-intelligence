
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_customers_dataset.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_customers.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_customers.csv"


def load_customers():
    """Load the raw customers dataset."""
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Raw file not found: {RAW_FILE}")

    return pd.read_csv(RAW_FILE)


def clean_customers(df):
    """Standardise customer fields and identify invalid records."""
    df = df.copy()

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Clean text columns
    text_columns = ["customer_id", "customer_unique_id",
                    "customer_city", "customer_state"]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    # Standardise state codes
    df["customer_state"] = df["customer_state"].str.upper()

    # Convert ZIP code to string to preserve its identifier format
    df["customer_zip_code_prefix"] = (
        df["customer_zip_code_prefix"]
        .astype("string")
        .str.strip()
        .str.zfill(5)
    )

    # Identify invalid records
    invalid_mask = (
        df["customer_id"].isna()
        | df["customer_id"].eq("")
        | df["customer_unique_id"].isna()
        | df["customer_unique_id"].eq("")
        | df["customer_city"].isna()
        | df["customer_city"].eq("")
        | df["customer_state"].isna()
        | df["customer_state"].eq("")
        | df["customer_zip_code_prefix"].isna()
        | df["customer_zip_code_prefix"].eq("")
    )

    # Identify duplicate customer IDs
    duplicate_mask = df["customer_id"].duplicated(keep=False)

    rejected_mask = invalid_mask | duplicate_mask

    rejected = df.loc[rejected_mask].copy()
    accepted = df.loc[~rejected_mask].copy()

    # Add rejection reasons
    def rejection_reason(row):
        reasons = []

        if pd.isna(row["customer_id"]) or row["customer_id"] == "":
            reasons.append("Missing customer_id")

        if pd.isna(row["customer_unique_id"]) or row["customer_unique_id"] == "":
            reasons.append("Missing customer_unique_id")

        if pd.isna(row["customer_city"]) or row["customer_city"] == "":
            reasons.append("Missing customer_city")

        if pd.isna(row["customer_state"]) or row["customer_state"] == "":
            reasons.append("Missing customer_state")

        if (pd.isna(row["customer_zip_code_prefix"])
                or row["customer_zip_code_prefix"] == ""):
            reasons.append("Missing ZIP code")

        if row.name in df.index[duplicate_mask]:
            reasons.append("Duplicate customer_id")

        return "; ".join(reasons)

    if not rejected.empty:
        rejected["rejection_reason"] = rejected.apply(
            rejection_reason, axis=1
        )

    return accepted, rejected


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = load_customers()
    accepted_df, rejected_df = clean_customers(raw_df)

    # Save outputs
    accepted_df.to_csv(OUTPUT_FILE, index=False)
    rejected_df.to_csv(REJECTED_FILE, index=False)

    # Print data-quality summary
    print("\nCUSTOMERS STAGING SUMMARY")
    print("-" * 35)
    print(f"Raw records:       {len(raw_df):,}")
    print(f"Accepted records:  {len(accepted_df):,}")
    print(f"Rejected records:  {len(rejected_df):,}")
    print(f"Duplicate IDs:     {raw_df['customer_id'].duplicated().sum():,}")
    print(f"Output file:       {OUTPUT_FILE}")
    print(f"Rejected file:     {REJECTED_FILE}")


if __name__ == "__main__":
    main()
