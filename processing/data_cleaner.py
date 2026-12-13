import polars as pl
from pathlib import Path

# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "developer_activity_clean.csv"

print("Starting CogniStream data-cleaning pipeline...")

# 1. Load raw dataset
df = pl.read_csv(INPUT_FILE)

initial_records = df.height

# 2. Convert timestamp column into datetime
df = df.with_columns(
    pl.col("timestamp").str.to_datetime(
        format="%Y-%m-%dT%H:%M:%S",
        strict=False
    )
)

# 3. Remove records with missing critical values
df = df.drop_nulls(
    subset=["developer_id", "timestamp", "event_type"]
)

# 4. Remove duplicate records
df = df.unique()

# 5. Sort chronologically by developer
df = df.sort(["developer_id", "timestamp"])

# 6. Save cleaned dataset
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.write_csv(OUTPUT_FILE)

# 7. Display cleaning report
print("\n--- CLEANING REPORT ---")
print(f"Initial records: {initial_records}")
print(f"Final records: {df.height}")
print(f"Records removed: {initial_records - df.height}")
print(f"Missing values remaining: {df.null_count().sum_horizontal().item()}")

print("\n--- CLEANED DATA TYPES ---")
print(df.schema)

print("\n--- FIRST 5 CLEANED RECORDS ---")
print(df.head(5))

print(f"\nCleaned dataset saved to: {OUTPUT_FILE}")
print("\nCogniStream data cleaning completed successfully!")
