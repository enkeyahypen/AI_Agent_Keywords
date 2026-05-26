import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db_models import AgentState, GSCMetric

logger = logging.getLogger(__name__)


def check_and_pause_if_needed(db: Session) -> bool:
    settings = get_settings()
    threshold = settings.traffic_drop_pause_pct / 100.0

    now = datetime.utcnow().date()
    week_ago = (now - timedelta(days=7)).isoformat()
    two_weeks_ago = (now - timedelta(days=14)).isoformat()

    recent = (
        db.query(GSCMetric)
        .filter(GSCMetric.date >= week_ago)
        .all()
    )
    previous = (
        db.query(GSCMetric)
        .filter(GSCMetric.date >= two_weeks_ago, GSCMetric.date < week_ago)
        .all()
    )

    if not recent or not previous:
        return False

    recent_clicks = sum(r.clicks for r in recent)
    previous_clicks = sum(r.clicks for r in previous)

    if previous_clicks == 0:
        return False

    drop = (previous_clicks - recent_clicks) / previous_clicks
    if drop >= threshold:
        logger.warning("Traffic drop %.1f%% — pausing agent", drop * 100)
        row = db.query(AgentState).filter(AgentState.key == "paused").first()
        if row:
            row.value = "true"
        else:
            db.add(AgentState(key="paused", value="true"))
        db.commit()
        return True

    return False
