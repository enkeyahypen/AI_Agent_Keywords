from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from orchestrator.flows import run_analysis_flow, run_full_pipeline, run_ingestion_flow, run_publish_flow
from shared.database import get_db
from shared.db_models import AgentState

router = APIRouter()


def _is_paused(db: Session) -> bool:
    row = db.query(AgentState).filter(AgentState.key == "paused").first()
    return row is not None and row.value.lower() == "true"


@router.post("/run/{job}")
async def run_job(job: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    if _is_paused(db) and job not in ("ingestion",):
        raise HTTPException(423, "Agent is paused")

    jobs = {
        "ingestion": run_ingestion_flow,
        "analysis": run_analysis_flow,
        "publish": run_publish_flow,
        "full": run_full_pipeline,
    }
    if job not in jobs:
        raise HTTPException(400, f"Unknown job. Use: {list(jobs.keys())}")

    background_tasks.add_task(jobs[job])
    return {"message": f"Job '{job}' started", "job": job}
