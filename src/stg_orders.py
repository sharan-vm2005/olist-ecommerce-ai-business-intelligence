
from pathlib import Path
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_orders_dataset.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "stg_orders.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_orders.csv"

ANOMALY_FILE = PROCESSED_DIR / "order_timestamp_anomalies.csv"


VALID_STATUSES = {
    "delivered",
    "shipped",
    "canceled",
    "unavailable",
    "invoiced",
    "processing",
    "created",
    "approved"
}

TIMESTAMP_COLUMNS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]


def load_orders():
    """Load the raw orders dataset."""
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"File not found: {RAW_FILE}")

    return pd.read_csv(RAW_FILE)


def clean_orders(df):
    """Clean, validate and separate accepted and rejected orders."""

    df = df.copy()

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Clean identifier and status columns
    for column in ["order_id", "customer_id", "order_status"]:
        df[column] = df[column].astype("string").str.strip()

    df["order_status"] = df["order_status"].str.lower()

    # Convert timestamps into datetime format
    original_timestamps = {}

    for column in TIMESTAMP_COLUMNS:
        original_timestamps[column] = df[column].copy()

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # Identify duplicate order IDs
    duplicate_mask = df["order_id"].duplicated(keep=False)

    # Identify records that must be rejected
    missing_order_id = (
        df["order_id"].isna() | df["order_id"].eq("")
    )

    missing_customer_id = (
        df["customer_id"].isna() | df["customer_id"].eq("")
    )

    missing_status = (
        df["order_status"].isna() | df["order_status"].eq("")
    )

    invalid_status = ~df["order_status"].isin(VALID_STATUSES)

    missing_purchase_date = df["order_purchase_timestamp"].isna()

    invalid_purchase_date = (
        original_timestamps["order_purchase_timestamp"].notna()
        & df["order_purchase_timestamp"].isna()
    )

    rejected_mask = (
        missing_order_id
        | missing_customer_id
        | duplicate_mask
        | missing_status
        | invalid_status
        | missing_purchase_date
    )

    # Build rejection reasons
    reasons = pd.Series("", index=df.index, dtype="string")

    checks = [
        (missing_order_id, "Missing order_id"),
        (missing_customer_id, "Missing customer_id"),
        (duplicate_mask, "Duplicate order_id"),
        (missing_status, "Missing order_status"),
        (invalid_status, "Invalid order_status"),
        (missing_purchase_date, "Missing or invalid purchase timestamp")
    ]

    for mask, message in checks:
        reasons.loc[mask] = reasons.loc[mask].apply(
            lambda current: (
                f"{current}; {message}" if current else message
            )
        )

    # Separate accepted and rejected records
    accepted = df.loc[~rejected_mask].copy()
    rejected = df.loc[rejected_mask].copy()

    rejected["rejection_reason"] = reasons.loc[rejected_mask]

    # Flag timestamp sequence problems without deleting records
    def timestamp_issues(row):
        issues = []

        purchase = row["order_purchase_timestamp"]
        approved = row["order_approved_at"]
        carrier = row["order_delivered_carrier_date"]
        delivered = row["order_delivered_customer_date"]

        if approved is not pd.NaT and pd.notna(approved):
            if approved < purchase:
                issues.append("Approval before purchase")

        if pd.notna(carrier) and pd.notna(approved):
            if carrier < approved:
                issues.append("Carrier date before approval")

        if pd.notna(delivered) and pd.notna(carrier):
            if delivered < carrier:
                issues.append("Customer delivery before carrier handoff")

        if pd.notna(delivered) and delivered < purchase:
            issues.append("Customer delivery before purchase")

        # Flag non-empty timestamps that could not be parsed
        for column in TIMESTAMP_COLUMNS:
            original_value = original_timestamps[column].loc[row.name]

            if pd.notna(original_value) and pd.isna(row[column]):
                issues.append(f"Invalid timestamp: {column}")

        return "; ".join(issues)

    accepted["timestamp_quality_issue"] = accepted.apply(
        timestamp_issues,
        axis=1
    )

    return accepted, rejected


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = load_orders()
    accepted_df, rejected_df = clean_orders(raw_df)

    # Extract timestamp anomalies for separate investigation
    anomalies_df = accepted_df[
        accepted_df["timestamp_quality_issue"].notna()
        & (accepted_df["timestamp_quality_issue"] != "")
        ].copy()

    anomalies_df.to_csv(ANOMALY_FILE, index=False)

    accepted_df.to_csv(OUTPUT_FILE, index=False)
    rejected_df.to_csv(REJECTED_FILE, index=False)

    print("\nORDERS STAGING SUMMARY")
    print("-" * 40)

    print(f"Raw records:       {len(raw_df):,}")
    print(f"Accepted records:  {len(accepted_df):,}")
    print(f"Rejected records:  {len(rejected_df):,}")

    print("\nTimestamp quality issues:")
    print(
        "Flagged accepted records:",
        (accepted_df["timestamp_quality_issue"] != "").sum()
    )

    print("\nMissing timestamps in accepted records:")
    print(accepted_df[TIMESTAMP_COLUMNS].isna().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)
    print(f"Timestamp anomalies: {len(anomalies_df):,}")
    print("Anomaly file:", ANOMALY_FILE)

if __name__ == "__main__":
    main()
