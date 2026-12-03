
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_order_reviews_dataset.csv"
ORDERS_FILE = PROJECT_ROOT / "data" / "processed" / "stg_orders.csv"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_reviews.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_reviews.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Read raw review data
    reviews = pd.read_csv(RAW_FILE)
    orders = pd.read_csv(ORDERS_FILE)

    print("Raw review records:", len(reviews))

    # Standardise column names
    reviews.columns = reviews.columns.str.strip().str.lower()
    orders.columns = orders.columns.str.strip().str.lower()

    # Clean text columns
    for column in [
        "review_id",
        "order_id",
        "review_comment_title",
        "review_comment_message"
    ]:
        reviews[column] = (
            reviews[column].astype("string").str.strip()
        )

    # Convert review score to numeric
    reviews["review_score"] = pd.to_numeric(
        reviews["review_score"], errors="coerce"
    )

    # Convert date columns
    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for column in date_columns:
        reviews[column] = pd.to_datetime(
            reviews[column], errors="coerce"
        )

    # Identify invalid records
    invalid_mask = (
        reviews["review_id"].isna()
        | (reviews["review_id"] == "")
        | reviews["order_id"].isna()
        | (reviews["order_id"] == "")
        | reviews["review_score"].isna()
        | (~reviews["review_score"].between(1, 5))
        | (reviews["review_score"] % 1 != 0)
        | reviews["review_creation_date"].isna()
    )

    # Validate order references
    valid_order_ids = set(orders["order_id"].dropna())

    invalid_reference_mask = ~reviews["order_id"].isin(valid_order_ids)

    # Do not reject repeated review IDs.
    # The same review ID can be associated with multiple orders.

    rejected_mask = invalid_mask | invalid_reference_mask

    accepted = reviews.loc[~rejected_mask].copy()
    rejected = reviews.loc[rejected_mask].copy()

    # Record rejection reasons
    reasons = []

    for index, row in rejected.iterrows():

        row_reasons = []

        if pd.isna(row["review_id"]) or row["review_id"] == "":
            row_reasons.append("Missing review ID")

        if pd.isna(row["order_id"]) or row["order_id"] == "":
            row_reasons.append("Missing order ID")
        elif row["order_id"] not in valid_order_ids:
            row_reasons.append("Order not found")

        if pd.isna(row["review_score"]):
            row_reasons.append("Missing or invalid review score")
        elif (
            row["review_score"] < 1
            or row["review_score"] > 5
            or row["review_score"] % 1 != 0
        ):
            row_reasons.append("Review score must be an integer from 1 to 5")

        if pd.isna(row["review_creation_date"]):
            row_reasons.append("Missing or invalid review creation date")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # Save output files
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # Print summary
    print("\nREVIEWS STAGING SUMMARY")
    print("----------------------------------------")
    print(f"Raw records:       {len(reviews):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nReview score distribution:")
    print(accepted["review_score"].value_counts().sort_index())

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nRepeated review IDs in accepted records:")
    print(
        accepted["review_id"].duplicated().sum()
    )

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
