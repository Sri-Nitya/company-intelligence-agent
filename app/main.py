import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.pipeline import run_pipeline
from app.db import get_results

async def scheduler():
    while True:
        await asyncio.sleep(3600)

        try:
            await asyncio.to_thread(run_pipeline)
        except Exception as e:
            print(f"Scheduled run failed: {type(e).__name__}")

@asynccontextmanager
async def lifespan(app:FastAPI):
    task = None

    if os.getenv("SCHEDULE_ENABLED", "false").lower() == "true":
        task = asyncio.create_task(scheduler())
    
    yield

    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

app = FastAPI(
    title="Company Intelligence Agent",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def home():
    return {"message": "Company Intelligence agent is running"}

@app.post("/run")
def trigger_pipeline():
    return {"outcomes": run_pipeline()}

@app.get("/results")
def results():
    return get_results()
