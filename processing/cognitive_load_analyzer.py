import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

ACTIVITY_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "developer_activity_metrics.csv"
)

CONTEXT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "context_switch_report.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "cognitive_load_report.csv"
)

print("Starting cognitive-load indicator analysis...")

# Load reports
activity = pl.read_csv(ACTIVITY_FILE)
context = pl.read_csv(CONTEXT_FILE)

# Combine developer metrics
df = activity.join(
    context,
    on="developer_id",
    how="inner"
)

# Calculate activity indicators
df = df.with_columns([
    (
        pl.col("context_switches")
        / pl.col("total_events")
        * 100
    ).round(2).alias("context_switch_rate"),

    (
        pl.col("slack_related_switches")
        / pl.col("total_events")
        * 100
    ).round(2).alias("slack_switch_rate"),

    (
        pl.col("meeting_related_switches")
        / pl.col("total_events")
        * 100
    ).round(2).alias("meeting_switch_rate")
])


# Normalize indicators using fixed reference thresholds
# These are experimental model benchmarks, not clinical standards.

CONTEXT_REFERENCE = 100.0
SLACK_REFERENCE = 40.0
MEETING_REFERENCE = 20.0

df = df.with_columns([
    (
        pl.col("context_switch_rate")
        / CONTEXT_REFERENCE
        * 100
    ).clip(upper_bound=100).round(2).alias("normalized_context"),

    (
        pl.col("slack_switch_rate")
        / SLACK_REFERENCE
        * 100
    ).clip(upper_bound=100).round(2).alias("normalized_slack"),

    (
        pl.col("meeting_switch_rate")
        / MEETING_REFERENCE
        * 100
    ).clip(upper_bound=100).round(2).alias("normalized_meetings")
])

# Weighted cognitive-load proxy
df = df.with_columns(
    (
        pl.col("normalized_context") * 0.50
        + pl.col("normalized_slack") * 0.30
        + pl.col("normalized_meetings") * 0.20
    ).round(2).alias("cognitive_load_indicator")
)

# Categorize indicator
df = df.with_columns(
    pl.when(pl.col("cognitive_load_indicator") >= 70)
    .then(pl.lit("High"))
    .when(pl.col("cognitive_load_indicator") >= 40)
    .then(pl.lit("Moderate"))
    .otherwise(pl.lit("Low"))
    .alias("load_category")
)

# Select report columns
report = df.select([
    "developer_id",
    "total_events",
    "coding_minutes",
    "context_switches",
    "slack_related_switches",
    "meeting_related_switches",
    "context_switch_rate",
    "slack_switch_rate",
    "meeting_switch_rate",
    "cognitive_load_indicator",
    "load_category"
]).sort("cognitive_load_indicator", descending=True)

# Save report
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
report.write_csv(OUTPUT_FILE)

# Display results
print("\n--- COGNITIVE LOAD INDICATOR REPORT ---")
print(report)

print(f"\nDevelopers analyzed: {report.height}")
print(f"Report saved to: {OUTPUT_FILE}")

print("\nCognitive-load indicator analysis completed!")
