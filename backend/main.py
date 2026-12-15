from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import polars as pl

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "reports"
    / "cognistream_dashboard_data.csv"
)

# Initialize application
app = FastAPI(
    title="CogniStream API",
    description="Developer Flow-State and Cognitive Load Analytics API",
    version="1.0.0"
)

# Frontend connection settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "project": "CogniStream",
        "message": "Developer Analytics API is running!",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CogniStream API"
    }


@app.get("/api/developers")
def get_developers():

    if not DATA_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Dashboard dataset not found."
        )

    df = pl.read_csv(DATA_FILE)

    return {
        "total_developers": df.height,
        "developers": df.to_dicts()
    }


@app.get("/api/developers/{developer_id}")
def get_developer(developer_id: str):

    if not DATA_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Dashboard dataset not found."
        )

    df = pl.read_csv(DATA_FILE)

    result = df.filter(
        pl.col("developer_id") == developer_id
    )

    if result.is_empty():
        raise HTTPException(
            status_code=404,
            detail="Developer not found."
        )

    return result.to_dicts()[0]
