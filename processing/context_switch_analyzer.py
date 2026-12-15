import polars as pl
from pathlib import Path
from collections import Counter, defaultdict

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "developer_activity_clean.csv"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "context_switch_report.csv"
)

TRANSITION_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "context_transition_summary.csv"
)

print("Starting context-switching analysis...")

# Load cleaned activity data
df = pl.read_csv(INPUT_FILE, try_parse_dates=True)

# Sort events chronologically for each developer
df = df.sort(["developer_id", "timestamp"])

developer_results = []
transition_counts = Counter()
developer_switch_counts = defaultdict(int)

# Analyze each developer
for developer_id in df["developer_id"].unique().sort().to_list():

    developer_df = df.filter(
        pl.col("developer_id") == developer_id
    )

    events = developer_df["event_type"].to_list()

    total_switches = 0
    slack_switches = 0
    meeting_switches = 0

    # Compare consecutive activity types
    for previous, current in zip(events, events[1:]):

        if previous != current:

            total_switches += 1
            transition_counts[(previous, current)] += 1

            if "slack_message" in [previous, current]:
                slack_switches += 1

            if "meeting" in [previous, current]:
                meeting_switches += 1

    developer_switch_counts[developer_id] = total_switches

    developer_results.append({
        "developer_id": developer_id,
        "total_events": len(events),
        "context_switches": total_switches,
        "slack_related_switches": slack_switches,
        "meeting_related_switches": meeting_switches
    })

# Create developer report
developer_report = pl.DataFrame(developer_results)

# Create activity transition report
transition_results = [
    {
        "from_activity": previous,
        "to_activity": current,
        "transition_count": count
    }
    for (previous, current), count in transition_counts.items()
]

transition_report = pl.DataFrame(
    transition_results,
    schema={
        "from_activity": pl.String,
        "to_activity": pl.String,
        "transition_count": pl.Int64
    }
).sort("transition_count", descending=True)

# Save reports
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

developer_report.write_csv(REPORT_FILE)
transition_report.write_csv(TRANSITION_FILE)

# Display results
print("\n--- DEVELOPER CONTEXT-SWITCH REPORT ---")
print(developer_report)

print("\n--- MOST FREQUENT ACTIVITY TRANSITIONS ---")
print(transition_report.head(10))

print(f"\nDevelopers analyzed: {developer_report.height}")
print(f"Total context switches: {sum(developer_switch_counts.values())}")

print(f"\nDeveloper report saved to: {REPORT_FILE}")
print(f"Transition report saved to: {TRANSITION_FILE}")

print("\nContext-switching analysis completed successfully!")
