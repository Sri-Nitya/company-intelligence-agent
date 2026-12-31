from fastapi import FastAPI
from app.pipeline import run_pipeline
from app.db import get_results

app = FastAPI(
    title="Company Intelligence Agent",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Company Intelligence agent is running"}

@app.post("/run")
def trigger_pipeline():
    outcomes = run_pipeline()
    return {"status": "completed", "outcomes": outcomes}

@app.get("/results")
def results():
    return get_results()
