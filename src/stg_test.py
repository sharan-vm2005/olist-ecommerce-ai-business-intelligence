
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

file_path = PROJECT_ROOT / "data" / "processed" / "stg_customers.csv"

df = pd.read_csv(file_path)

print("Rows:", len(df))
print("Columns:", df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate customer IDs:",
      df["customer_id"].duplicated().sum())
