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
    / "flow_state_report.csv"
)

# Flow-state detection settings
MIN_FLOW_MINUTES = 90

# Events that interrupt a potential coding session
INTERRUPTION_EVENTS = [
    "slack_message",
    "meeting",
    "code_review",
    "ci_alert",
    "break"
]

print("Starting flow-state detection...")

# Load cleaned activity data
df = pl.read_csv(INPUT_FILE, try_parse_dates=True)

# Sort events for each developer
df = df.sort(["developer_id", "timestamp"])

# Detect continuous coding blocks
results = []

for developer_id in df["developer_id"].unique().sort().to_list():

    developer_df = df.filter(
        pl.col("developer_id") == developer_id
    )

    flow_start = None
    flow_end = None
    coding_minutes = 0

    for row in developer_df.iter_rows(named=True):

        event_type = row["event_type"]
        timestamp = row["timestamp"]
        duration = row["duration_minutes"]

        if event_type == "coding":

            if flow_start is None:
                flow_start = timestamp

            flow_end = timestamp
            coding_minutes += duration

        elif event_type in INTERRUPTION_EVENTS:

            if flow_start is not None:

                if coding_minutes >= MIN_FLOW_MINUTES:
                    results.append({
                        "developer_id": developer_id,
                        "flow_start": flow_start,
                        "flow_end": flow_end,
                        "coding_minutes": coding_minutes,
                        "flow_status": "Potential Flow Block"
                    })

                flow_start = None
                flow_end = None
                coding_minutes = 0

    # Check final coding block
    if flow_start is not None and coding_minutes >= MIN_FLOW_MINUTES:
        results.append({
            "developer_id": developer_id,
            "flow_start": flow_start,
            "flow_end": flow_end,
            "coding_minutes": coding_minutes,
            "flow_status": "Potential Flow Block"
        })

# Create report
columns = [
    "developer_id",
    "flow_start",
    "flow_end",
    "coding_minutes",
    "flow_status"
]

if results:
    report = pl.DataFrame(results)
else:
    report = pl.DataFrame(
        schema={
            "developer_id": pl.String,
            "flow_start": pl.Datetime,
            "flow_end": pl.Datetime,
            "coding_minutes": pl.Int64,
            "flow_status": pl.String
        }
    )

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
report.write_csv(OUTPUT_FILE)

print("\n--- FLOW STATE REPORT ---")
print(report)

print(f"\nPotential flow blocks detected: {report.height}")
print(f"Report saved to: {OUTPUT_FILE}")

print("\nFlow-state detection completed!")
