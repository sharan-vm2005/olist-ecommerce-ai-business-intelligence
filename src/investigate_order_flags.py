
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

file_path = PROJECT_ROOT / "data" / "processed" / "stg_orders.csv"

df = pd.read_csv(file_path)

flagged = df[df["timestamp_quality_issue"].notna()].copy()
flagged = flagged[
    flagged["timestamp_quality_issue"].str.strip() != ""
]

print("Total flagged records:", len(flagged))

print("\nIssue frequency:")

issue_counts = (
    flagged["timestamp_quality_issue"]
    .str.split("; ")
    .explode()
    .value_counts()
)

print(issue_counts)

print("\nFlagged records by order status:")
print(flagged["order_status"].value_counts())

print("\nExamples of flagged records:")
columns = [
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "timestamp_quality_issue"
]

print(flagged[columns].head(15).to_string(index=False))
