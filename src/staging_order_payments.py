
from pathlib import Path
import pandas as pd

# Project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Input files
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "olist_order_payments_dataset.csv"
ORDERS_FILE = PROJECT_ROOT / "data" / "processed" / "stg_orders.csv"

# Output folder
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Output files
OUTPUT_FILE = PROCESSED_DIR / "stg_order_payments.csv"
REJECTED_FILE = PROCESSED_DIR / "rejected_order_payments.csv"


def main():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Read datasets
    payments = pd.read_csv(RAW_FILE)
    orders = pd.read_csv(ORDERS_FILE)

    print("Raw payment records:", len(payments))

    # Standardise column names
    payments.columns = payments.columns.str.strip().str.lower()
    orders.columns = orders.columns.str.strip().str.lower()

    # Clean text columns
    for column in ["order_id", "payment_type"]:
        payments[column] = (
            payments[column].astype("string").str.strip()
        )

    # Convert numeric columns
    payments["payment_sequential"] = pd.to_numeric(
        payments["payment_sequential"], errors="coerce"
    )

    payments["payment_installments"] = pd.to_numeric(
        payments["payment_installments"], errors="coerce"
    )

    payments["payment_value"] = pd.to_numeric(
        payments["payment_value"], errors="coerce"
    )

    # Valid payment types in the Olist dataset
    valid_payment_types = {
        "credit_card",
        "boleto",
        "voucher",
        "debit_card",
        "not_defined"
    }

    # Basic validation
    invalid_mask = (
        payments["order_id"].isna()
        | payments["payment_type"].isna()
        | payments["payment_sequential"].isna()
        | payments["payment_installments"].isna()
        | payments["payment_value"].isna()
        | (payments["payment_sequential"] <= 0)
        | (payments["payment_sequential"] % 1 != 0)
        | (payments["payment_installments"] <= 0)
        | (payments["payment_installments"] % 1 != 0)
        | (payments["payment_value"] <= 0)
        | (~payments["payment_type"].isin(valid_payment_types))
    )

    # Check duplicate payment records
    duplicate_mask = payments.duplicated(
        subset=["order_id", "payment_sequential"],
        keep=False
    )

    # Check whether orders exist
    valid_order_ids = set(orders["order_id"].dropna())

    invalid_reference_mask = ~payments["order_id"].isin(valid_order_ids)

    # Final rejection condition
    rejected_mask = (
        invalid_mask
        | duplicate_mask
        | invalid_reference_mask
    )

    accepted = payments.loc[~rejected_mask].copy()
    rejected = payments.loc[rejected_mask].copy()

    # Record rejection reasons
    reasons = []

    for index, row in rejected.iterrows():

        row_reasons = []

        if pd.isna(row["order_id"]):
            row_reasons.append("Missing order_id")

        elif row["order_id"] not in valid_order_ids:
            row_reasons.append("Order not found")

        if pd.isna(row["payment_type"]) or row["payment_type"] not in valid_payment_types:
            row_reasons.append("Invalid payment type")

        if (
            pd.isna(row["payment_sequential"])
            or row["payment_sequential"] <= 0
            or row["payment_sequential"] % 1 != 0
        ):
            row_reasons.append("Invalid payment sequential")

        if (
            pd.isna(row["payment_installments"])
            or row["payment_installments"] <= 0
            or row["payment_installments"] % 1 != 0
        ):
            row_reasons.append("Invalid payment installments")

        if pd.isna(row["payment_value"]) or row["payment_value"] <= 0:
            row_reasons.append("Invalid payment value")

        if (
            pd.notna(row["order_id"])
            and pd.notna(row["payment_sequential"])
            and (row["order_id"], row["payment_sequential"])
            in set(
                zip(
                    payments.loc[duplicate_mask, "order_id"],
                    payments.loc[duplicate_mask, "payment_sequential"]
                )
            )
        ):
            row_reasons.append("Duplicate payment key")

        reasons.append("; ".join(row_reasons))

    if not rejected.empty:
        rejected["rejection_reason"] = reasons

    # Save output files
    accepted.to_csv(OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_FILE, index=False)

    # Print summary
    print("\nORDER PAYMENTS STAGING SUMMARY")
    print("----------------------------------------")
    print(f"Raw records:       {len(payments):,}")
    print(f"Accepted records:  {len(accepted):,}")
    print(f"Rejected records:  {len(rejected):,}")

    print("\nMissing values in accepted records:")
    print(accepted.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)
    print("Rejected file:", REJECTED_FILE)


if __name__ == "__main__":
    main()
