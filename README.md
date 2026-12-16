# CogniStream -- Developer Flow-State & Cognitive Load Analytics

CogniStream explores developer work patterns using activity-event data.
It analyzes coding activity, interruptions, context switching, potential
focus periods, and an activity-based cognitive-load indicator, then
presents the results in a web dashboard.

> **Important:** The current project uses simulated activity data.
> Flow-state and cognitive-load values are analytical proxies inferred
> from events; they are not direct, clinical, or validated measurements
> of a developer's mental state or productivity.

## Objectives

-   Understand how developer activity is distributed across event types.
-   Identify potential uninterrupted coding periods.
-   Measure activity transitions as a context-switching proxy.
-   Calculate an experimental, activity-based cognitive-load indicator.
-   Present team-level metrics in a dashboard.

## Technology stack

  Area              Technology
  ----------------- ----------------------------------------------------
  Data processing   Python, Polars
  API               FastAPI
  Frontend          React, Vite
  UI and charts     Tailwind CSS, Tremor
  Data storage      CSV files
  Development       VS Code, Python virtual environment, Node.js / npm

## Project structure

``` text
CogniStream/
├── airflow/
│   ├── dags/
│   ├── logs/
│   └── plugins/
├── backend/
│   └── main.py
├── data/
│   ├── raw/
│   ├── processed/
│   └── reports/
├── docs/
├── frontend/
│   ├── public/
│   └── src/
│       ├── App.jsx
│       └── index.css
├── ingestion/
│   └── mock_data_generator.py
├── processing/
│   ├── data_validator.py
│   ├── data_cleaner.py
│   ├── activity_metrics.py
│   ├── flow_state_detector.py
│   ├── context_switch_analyzer.py
│   ├── cognitive_load_analyzer.py
│   └── dashboard_data_builder.py
├── tests/
└── requirements.txt
```

The tree shows the main project files and folders; local configuration
files and generated reports may add further entries.

## Data pipeline

1.  **Mock data generation:** creates 600 simulated activity events for
    five developers.
2.  **Validation:** checks expected columns, event types, and developer
    records.
3.  **Cleaning:** parses timestamps, handles invalid or duplicate
    records, sorts the data, and writes a cleaned CSV.
4.  **Activity metrics:** summarizes coding time, commits, Slack
    messages, meetings, code reviews, CI alerts, breaks, and event
    totals.
5.  **Potential flow detection:** identifies candidate coding periods
    using duration and interruption rules.
6.  **Context-switch analysis:** counts transitions between consecutive
    activity types.
7.  **Cognitive-load indicator:** combines normalized
    activity-transition indicators into a dataset-relative score and
    category.
8.  **Dashboard dataset:** combines the reports into one developer-level
    CSV.
9.  **API and frontend:** FastAPI serves the consolidated data to the
    React dashboard.

## Current sample results

  Metric                                           Current result
  ---------------------------------- ----------------------------
  Simulated activity records                                  600
  Developers                                                    5
  Total recorded coding time           4,698 minutes (78.3 hours)
  Potential flow blocks                                         5
  Context switches                                            431
  Average cognitive-load indicator                     66.9 / 100
  Cognitive-load categories                    3 Moderate, 2 High

These figures describe the current mock dataset and may change when data
is regenerated or analysis rules are updated.

## Understanding the indicators

-   **Potential flow block:** a candidate period that meets the current
    coding-duration and interruption rules. It is not proof that a
    developer was psychologically in a flow state.
-   **Context switch:** a transition between consecutive recorded event
    types. It is a workflow-change proxy, not a direct measurement of
    attention.
-   **Cognitive-load indicator:** an experimental, dataset-relative
    score based on activity and transition indicators. It is not a
    validated cognitive-load scale.

The current flow detector uses a minimum coding-duration threshold of 90
minutes and an interruption-gap rule. Cognitive-load values are
normalized against the current dataset, so scores and categories depend
on the data being analyzed.

## Run locally

Open the `CogniStream` folder in VS Code. Use two separate terminals.

### 1. Start the FastAPI backend

In Terminal 1, from the project root:

``` powershell
cd "C:\Users\nithi\OneDrive\Desktop\Project 2\CogniStream"
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --reload
```

If PowerShell blocks virtual-environment activation in this terminal
session, run this first:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Backend URLs:

-   API root: http://127.0.0.1:8000/
-   Health check: http://127.0.0.1:8000/health
-   Developer data: http://127.0.0.1:8000/api/developers
-   API documentation: http://127.0.0.1:8000/docs

Keep Terminal 1 running.

### 2. Start the React frontend

In Terminal 2:

``` powershell
cd "C:\Users\nithi\OneDrive\Desktop\Project 2\CogniStream\frontend"
```

If Node.js is not recognized in this terminal, add its installation
folder to the current session:

``` powershell
$env:Path += ";C:\Program Files\nodejs"
```

Install dependencies if needed, then start Vite:

``` powershell
npm install
npm run dev
```

Open the local URL printed by Vite, normally http://localhost:5173/.
Keep Terminal 2 running.

## Rebuild the analytics reports

Run these commands from the project root, in order:

``` powershell
python ingestion/mock_data_generator.py
python processing/data_validator.py
python processing/data_cleaner.py
python processing/activity_metrics.py
python processing/flow_state_detector.py
python processing/context_switch_analyzer.py
python processing/cognitive_load_analyzer.py
python processing/dashboard_data_builder.py
```

Regenerating mock data changes the input and may change all downstream
results. Rebuild the reports before refreshing the dashboard.

## API endpoints

  ----------------------------------------------------------------------------------
  Method                  Endpoint                           Purpose
  ----------------------- ---------------------------------- -----------------------
  GET                     `/`                                API welcome/status
                                                             message

  GET                     `/health`                          Health check

  GET                     `/api/developers`                  Returns all developer
                                                             analytics

  GET                     `/api/developers/{developer_id}`   Returns one developer's
                                                             analytics
  ----------------------------------------------------------------------------------

## Dashboard features

-   API connection status and developer count.
-   KPI cards for total activity events, total coding time, potential
    flow blocks, and average load indicator.
-   Bar chart showing context switches by developer.
-   Donut chart showing developers by cognitive-load category.
-   Developer performance table ranked by recorded coding minutes.

## Planned improvements

-   Add an interactive developer selector and individual developer
    detail view.
-   Add charts for activity composition, interruptions, and potential
    focus periods.
-   Improve and test flow-block detection against varied event patterns.
-   Review the cognitive-load scoring method and document its
    limitations.
-   Add automated tests and stronger data-quality checks.
-   Explore scheduled ingestion with Apache Airflow.
-   Evaluate an analytical database such as ClickHouse.
-   Consider real data integrations only with appropriate authorization,
    privacy safeguards, and consent.

## Privacy and responsible use

The current dataset is simulated and does not represent real employee
monitoring. If real developer activity data is introduced, obtain
appropriate authorization, minimize collected data, protect identifiers,
define retention rules, and communicate clearly how the data will be
used. Do not use experimental scores as the sole basis for employee
evaluation or performance decisions.

## Project status

**Current milestone:** Python analytics pipeline, FastAPI endpoints, and
React/Tremor dashboard are running with simulated data.

**Next development task:** Build the interactive Developer Details
section.

------------------------------------------------------------------------

*CogniStream -- Developer Flow-State & Cognitive Load Analytics*
