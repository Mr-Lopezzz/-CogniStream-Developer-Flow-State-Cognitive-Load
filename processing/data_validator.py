import polars as pl
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"

df = pl.read_csv(CSV_FILE)

print("\n--- DATASET OVERVIEW ---")
print(f"Total records: {df.height}")
print(f"Total columns: {df.width}")

print("\n--- COLUMN NAMES ---")
print(df.columns)

print("\n--- FIRST 5 RECORDS ---")
print(df.head(5))

print("\n--- EVENTS BY TYPE ---")
print(
    df.group_by("event_type")
    .len()
    .sort("len", descending=True)
)

print("\n--- RECORDS BY DEVELOPER ---")
print(
    df.group_by("developer_id")
    .len()
    .sort("developer_id")
)
