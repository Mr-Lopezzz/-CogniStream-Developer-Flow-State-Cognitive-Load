import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "developer_activity_clean.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "developer_activity_metrics.csv"
)

print("Starting developer activity analysis...")

# Load cleaned dataset
df = pl.read_csv(
    INPUT_FILE,
    try_parse_dates=True
)

# Calculate metrics for each developer
metrics = (
    df.group_by("developer_id")
    .agg([
        pl.len().alias("total_events"),

        (pl.col("event_type") == "coding")
        .sum()
        .alias("coding_events"),

        pl.when(pl.col("event_type") == "coding")
        .then(pl.col("duration_minutes"))
        .otherwise(0)
        .sum()
        .alias("coding_minutes"),

        (pl.col("event_type") == "slack_message")
        .sum()
        .alias("slack_messages"),

        (pl.col("event_type") == "meeting")
        .sum()
        .alias("meeting_events"),

        (pl.col("event_type") == "commit")
        .sum()
        .alias("commits"),

        (pl.col("event_type") == "code_review")
        .sum()
        .alias("code_reviews"),

        (pl.col("event_type") == "ci_alert")
        .sum()
        .alias("ci_alerts"),

        (pl.col("event_type") == "break")
        .sum()
        .alias("break_events")
    ])
    .sort("developer_id")
)

# Save metrics report
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
metrics.write_csv(OUTPUT_FILE)

# Display results
print("\n--- DEVELOPER ACTIVITY METRICS ---")
print(metrics)

print(f"\nDevelopers analyzed: {metrics.height}")
print(f"Report saved to: {OUTPUT_FILE}")

print("\nDeveloper activity analysis completed successfully!")
