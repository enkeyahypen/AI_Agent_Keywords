import logging
from datetime import datetime

from sqlalchemy.orm import Session

from shared.database import get_session_factory
from shared.db_models import AgentState

logger = logging.getLogger(__name__)


def _update_state(db: Session, key: str) -> None:
    row = db.query(AgentState).filter(AgentState.key == key).first()
    now = datetime.utcnow().isoformat()
    if row:
        row.value = now
    else:
        db.add(AgentState(key=key, value=now))
    db.commit()


def run_ingestion_flow() -> dict:
    from services.ingestion.pipeline import run_ingestion

    db = get_session_factory()()
    try:
        result = run_ingestion(db)
        _update_state(db, "last_ingestion")
        return result
    finally:
        db.close()


def run_analysis_flow() -> dict:
    from services.analysis.pipeline import run_analysis

    db = get_session_factory()()
    try:
        result = run_analysis(db)
        _update_state(db, "last_analysis")
        return result
    finally:
        db.close()


def run_publish_flow() -> dict:
    from services.execution.pipeline import run_publish

    db = get_session_factory()()
    try:
        result = run_publish(db)
        _update_state(db, "last_publish")
        return result
    finally:
        db.close()


def run_full_pipeline() -> dict:
    from services.monitoring.circuit_breaker import check_and_pause_if_needed

    ingestion = run_ingestion_flow()
    analysis = run_analysis_flow()

    db = get_session_factory()()
    try:
        if check_and_pause_if_needed(db):
            return {"paused": True, "ingestion": ingestion, "analysis": analysis}
    finally:
        db.close()

    publish = run_publish_flow()

    db = get_session_factory()()
    try:
        from services.monitoring.feedback import update_post_metrics
        from services.monitoring.bandit import run_meta_experiments

        update_post_metrics(db)
        run_meta_experiments(db)
    finally:
        db.close()

    return {"ingestion": ingestion, "analysis": analysis, "publish": publish}
