import logging
import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from services.execution.content_generator import generate_content
from services.execution.git_publisher import GitPublisher
from services.execution.qa import run_qa_checks
from services.ingestion.gsc import request_indexing
from shared.config import AutonomyMode, get_settings
from shared.db_models import ChangeLog, Keyword

logger = logging.getLogger(__name__)


def run_publish(db: Session) -> dict:
    settings = get_settings()
    mode = _get_autonomy_mode(db, settings)

    if mode == AutonomyMode.OBSERVE:
        return {"published": 0, "reason": "observe mode — no publish"}

    keywords = (
        db.query(Keyword)
        .filter(Keyword.recommended_action != "ignore")
        .order_by(Keyword.composite_score.desc())
        .limit(5)
        .all()
    )

    if not keywords:
        return {"published": 0, "reason": "no actionable keywords"}

    publisher = GitPublisher()
    published = 0
    results = []

    for kw in keywords:
        content = generate_content(kw.keyword, kw.intent, kw.recommended_action)
        qa = run_qa_checks(content, kw.keyword)

        if not qa.passed:
            results.append({"keyword": kw.keyword, "status": "qa_failed", "messages": qa.messages})
            continue

        change_id = str(uuid.uuid4())[:12]
        pre_metrics = _capture_pre_metrics(db, kw.keyword)

        if mode in (AutonomyMode.SUGGEST,):
            _log_change(db, change_id, kw.recommended_action, [], "draft", pre_metrics, None)
            results.append({"keyword": kw.keyword, "status": "draft_saved", "change_id": change_id})
            published += 1
            continue

        try:
            pr_result = publisher.publish(
                keyword=kw.keyword,
                content=content,
                action=kw.recommended_action,
                auto_merge=(mode == AutonomyMode.AUTO_PROD),
            )
            urls = pr_result.get("urls", [])
            for url in urls:
                request_indexing(url)

            _log_change(
                db,
                change_id,
                kw.recommended_action,
                urls,
                "published",
                pre_metrics,
                pr_result.get("pr_url"),
            )
            results.append({"keyword": kw.keyword, "status": "published", "pr_url": pr_result.get("pr_url")})
            published += 1
        except Exception as e:
            logger.error("Publish failed for %s: %s", kw.keyword, e)
            results.append({"keyword": kw.keyword, "status": "error", "error": str(e)})

    return {"published": published, "results": results}


def _get_autonomy_mode(db: Session, settings) -> AutonomyMode:
    from shared.db_models import AgentState

    row = db.query(AgentState).filter(AgentState.key == "autonomy_mode").first()
    if row:
        try:
            return AutonomyMode(row.value)
        except ValueError:
            pass
    return settings.autonomy_mode


def _capture_pre_metrics(db: Session, keyword: str) -> dict:
    from shared.db_models import GSCMetric

    rows = db.query(GSCMetric).filter(GSCMetric.query.ilike(f"%{keyword}%")).all()
    return {
        "clicks": sum(r.clicks for r in rows),
        "impressions": sum(r.impressions for r in rows),
        "avg_position": sum(r.position for r in rows) / len(rows) if rows else 0,
        "captured_at": datetime.utcnow().isoformat(),
    }


def _log_change(db, change_id, action, urls, status, pre_metrics, pr_url):
    db.add(
        ChangeLog(
            change_id=change_id,
            action=action,
            urls=urls,
            diff_hash=change_id,
            pre_metrics=pre_metrics,
            status=status,
            pr_url=pr_url,
        )
    )
    db.commit()
