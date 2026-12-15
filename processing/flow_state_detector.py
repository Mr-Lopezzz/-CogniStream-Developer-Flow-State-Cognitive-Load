import polars as pl
from pathlib import Path
from datetime import timedelta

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

# Detection settings
MIN_FLOW_MINUTES = 90
MAX_IDLE_GAP_MINUTES = 10

INTERRUPTION_EVENTS = [
    "slack_message",
    "meeting",
    "code_review",
    "ci_alert",
    "break"
]

print("Starting improved flow-state detection...")

# Load cleaned activity data
df = pl.read_csv(INPUT_FILE, try_parse_dates=True)

df = df.sort(["developer_id", "timestamp"])

results = []


def save_flow_block(developer_id, start, end, coding_minutes):
    """Save a qualifying potential flow block."""

    if coding_minutes >= MIN_FLOW_MINUTES:
        results.append({
            "developer_id": developer_id,
            "flow_start": start,
            "flow_end": end,
            "coding_minutes": coding_minutes,
            "flow_status": "Potential Flow Block"
        })


# Analyze each developer separately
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

            event_end = timestamp + timedelta(minutes=duration)

            if flow_start is None:
                flow_start = timestamp
                flow_end = event_end
                coding_minutes = duration

            else:
                idle_gap = (
                    timestamp - flow_end
                ).total_seconds() / 60

                if idle_gap > MAX_IDLE_GAP_MINUTES:

                    save_flow_block(
                        developer_id,
                        flow_start,
                        flow_end,
                        coding_minutes
                    )

                    flow_start = timestamp
                    flow_end = event_end
                    coding_minutes = duration

                else:
                    flow_end = max(flow_end, event_end)
                    coding_minutes += duration

        elif event_type in INTERRUPTION_EVENTS:

            if flow_start is not None:

                save_flow_block(
                    developer_id,
                    flow_start,
                    flow_end,
                    coding_minutes
                )

                flow_start = None
                flow_end = None
                coding_minutes = 0

    # Save final block for the developer
    if flow_start is not None:

        save_flow_block(
            developer_id,
            flow_start,
            flow_end,
            coding_minutes
        )


# Create report
schema = {
    "developer_id": pl.String,
    "flow_start": pl.Datetime,
    "flow_end": pl.Datetime,
    "coding_minutes": pl.Int64,
    "flow_status": pl.String
}

if results:
    report = pl.DataFrame(results)
else:
    report = pl.DataFrame(schema=schema)

# Save results
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
report.write_csv(OUTPUT_FILE)

print("\n--- IMPROVED FLOW STATE REPORT ---")
print(report)

print(f"\nPotential flow blocks detected: {report.height}")
print(f"Minimum coding minutes: {MIN_FLOW_MINUTES}")
print(f"Maximum idle gap: {MAX_IDLE_GAP_MINUTES} minutes")
print(f"Report saved to: {OUTPUT_FILE}")

print("\nImproved flow-state detection completed!")
