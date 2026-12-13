import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Project root and output location
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "raw" / "developer_activity.csv"

random.seed(42)

developers = ["DEV001", "DEV002", "DEV003", "DEV004", "DEV005"]
event_types = [
    "coding",
    "commit",
    "slack_message",
    "meeting",
    "code_review",
    "ci_alert",
    "break"
]

repositories = [
    "cognistream-api",
    "cognistream-dashboard",
    "data-pipeline"
]

start_time = datetime(2026, 12, 1, 9, 0, 0)
records = []

for developer in developers:
    current_time = start_time

    for _ in range(120):
        event_type = random.choices(
            event_types,
            weights=[45, 10, 15, 8, 8, 6, 8],
            k=1
        )[0]

        duration = random.randint(2, 30)

        records.append({
            "developer_id": developer,
            "timestamp": current_time.isoformat(),
            "event_type": event_type,
            "duration_minutes": duration,
            "repository": random.choice(repositories),
            "source": random.choice(
                ["VS Code", "GitHub", "Slack", "Jira"]
            )
        })

        current_time += timedelta(minutes=random.randint(5, 20))

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)

print("Mock developer activity data generated successfully!")
print(f"Total records: {len(records)}")
print(f"Saved to: {OUTPUT_FILE}")
