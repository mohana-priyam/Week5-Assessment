from fastapi import FastAPI, BackgroundTasks, HTTPException
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import sys
import uuid

PROJECT_ROOT = Path(__file__).resolve().parents[2]

app = FastAPI(title="Task 1 Document Ingestion API")

TASKS = {}


def execute_ingestion(task_id: str):
    TASKS[task_id]["status"] = "RUNNING"

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "Task1_MultiFormat_Ingestion.index.index_documents"
            ],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=300
        )

        TASKS[task_id]["output"] = result.stdout
        TASKS[task_id]["error_output"] = result.stderr

        if result.returncode == 0:
            TASKS[task_id]["status"] = "COMPLETED"
        else:
            TASKS[task_id]["status"] = "FAILED"

        TASKS[task_id]["completed_at"] = datetime.now(
            timezone.utc
        ).isoformat()

    except Exception as error:
        TASKS[task_id]["status"] = "FAILED"
        TASKS[task_id]["error"] = str(error)


@app.get("/")
def home():
    return {
        "message": "Document Ingestion API is running",
        "available_endpoint": "POST /ingest"
    }


@app.post("/ingest", status_code=202)
def ingest_documents(background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())

    TASKS[task_id] = {
        "task_id": task_id,
        "status": "QUEUED",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    background_tasks.add_task(execute_ingestion, task_id)

    return {
        "message": "Ingestion task accepted",
        "task_id": task_id,
        "status": "QUEUED"
    }


@app.get("/ingest/{task_id}")
def get_task_status(task_id: str):
    if task_id not in TASKS:
        raise HTTPException(
            status_code=404,
            detail="Task ID not found"
        )

    return TASKS[task_id]

