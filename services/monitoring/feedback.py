import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from shared.db_models import ChangeLog, GSCMetric

logger = logging.getLogger(__name__)


def update_post_metrics(db: Session, days_after: int = 14) -> dict:
    cutoff = datetime.utcnow() - timedelta(days=days_after)
    changes = (
        db.query(ChangeLog)
        .filter(ChangeLog.created_at <= cutoff, ChangeLog.status.in_(["published", "draft"]))
        .all()
    )

    updated = 0
    for change in changes:
        if change.post_metrics:
            continue

        post = {}
        for url in change.urls or []:
            path = url.split("/", 3)[-1] if "://" in url else url
            path = "/" + path if not path.startswith("/") else path
            rows = db.query(GSCMetric).filter(GSCMetric.page.contains(path)).all()
            post["clicks"] = post.get("clicks", 0) + sum(r.clicks for r in rows)
            post["impressions"] = post.get("impressions", 0) + sum(r.impressions for r in rows)

        change.post_metrics = post
        change.status = "measured"
        updated += 1

    db.commit()
    return {"updated": updated}


def should_rollback(change: ChangeLog, threshold_pct: float = 10.0) -> bool:
    pre = change.pre_metrics or {}
    post = change.post_metrics or {}
    pre_clicks = pre.get("clicks", 0)
    post_clicks = post.get("clicks", 0)

    if pre_clicks < 10:
        return False

    drop = (pre_clicks - post_clicks) / pre_clicks * 100
    return drop > threshold_pct
