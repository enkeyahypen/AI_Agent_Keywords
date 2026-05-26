"""APScheduler for daily agent runs."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from apscheduler.schedulers.blocking import BlockingScheduler

from orchestrator.flows import run_full_pipeline
from services.monitoring.feedback import update_post_metrics
from services.monitoring.bandit import run_meta_experiments
from services.monitoring.ml_retrain import retrain_prioritization_model
from shared.database import get_session_factory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BlockingScheduler()


@scheduler.scheduled_job("cron", hour=2, minute=0)
def daily_pipeline():
    logger.info("Starting daily SEO pipeline")
    run_full_pipeline()


@scheduler.scheduled_job("cron", hour=4, minute=0)
def daily_feedback():
    db = get_session_factory()()
    try:
        update_post_metrics(db)
        run_meta_experiments(db)
    finally:
        db.close()


@scheduler.scheduled_job("cron", day_of_week="sun", hour=3, minute=0)
def weekly_retrain():
    db = get_session_factory()()
    try:
        retrain_prioritization_model(db)
    finally:
        db.close()


if __name__ == "__main__":
    logger.info("SEO Agent scheduler started")
    scheduler.start()
