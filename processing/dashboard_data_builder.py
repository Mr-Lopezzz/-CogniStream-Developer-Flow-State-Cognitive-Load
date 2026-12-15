import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORTS_DIR = PROJECT_ROOT / "data" / "reports"

ACTIVITY_FILE = REPORTS_DIR / "developer_activity_metrics.csv"
FLOW_FILE = REPORTS_DIR / "flow_state_report.csv"
CONTEXT_FILE = REPORTS_DIR / "context_switch_report.csv"
COGNITIVE_FILE = REPORTS_DIR / "cognitive_load_report.csv"

OUTPUT_FILE = REPORTS_DIR / "cognistream_dashboard_data.csv"

print("Building CogniStream dashboard dataset...")

# Load reports
activity = pl.read_csv(ACTIVITY_FILE)
flow = pl.read_csv(FLOW_FILE)
context = pl.read_csv(CONTEXT_FILE)
cognitive = pl.read_csv(COGNITIVE_FILE)

# Aggregate flow-state data per developer
flow_summary = (
    flow.group_by("developer_id")
    .agg([
        pl.len().alias("potential_flow_blocks"),
        pl.col("coding_minutes").sum().alias("flow_coding_minutes")
    ])
)

# Select only the required cognitive-load columns
cognitive = cognitive.select([
    "developer_id",
    "context_switch_rate",
    "cognitive_load_indicator",
    "load_category"
])

# Merge all reports
dashboard = (
    activity
    .join(context, on="developer_id", how="left")
    .join(cognitive, on="developer_id", how="left")
    .join(flow_summary, on="developer_id", how="left")
)

# Replace missing flow values with zero
dashboard = dashboard.with_columns([
    pl.col("potential_flow_blocks").fill_null(0),
    pl.col("flow_coding_minutes").fill_null(0)
])

# Calculate flow-block percentage
dashboard = dashboard.with_columns(
    (
        pl.col("potential_flow_blocks")
        / pl.col("total_events")
        * 100
    ).round(2).alias("flow_block_rate")
)

# Remove duplicate columns created by joins
dashboard = dashboard.select([
    "developer_id",
    "total_events",
    "coding_events",
    "coding_minutes",
    "slack_messages",
    "meeting_events",
    "commits",
    "code_reviews",
    "ci_alerts",
    "break_events",
    "context_switches",
    "slack_related_switches",
    "meeting_related_switches",
    "context_switch_rate",
    "cognitive_load_indicator",
    "load_category",
    "potential_flow_blocks",
    "flow_coding_minutes",
    "flow_block_rate"
]).sort("developer_id")

# Save consolidated dashboard dataset
dashboard.write_csv(OUTPUT_FILE)

print("\n--- COGNISTREAM DASHBOARD DATA ---")
print(dashboard)

print(f"\nDevelopers included: {dashboard.height}")
print(f"Total dashboard columns: {dashboard.width}")
print(f"Saved to: {OUTPUT_FILE}")

print("\nDashboard data preparation completed successfully!")
