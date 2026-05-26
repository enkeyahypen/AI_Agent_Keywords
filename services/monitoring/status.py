from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db_models import AgentState, ChangeLog, Keyword
from shared.models import AgentStatus


def get_agent_status(db: Session) -> AgentStatus:
    settings = get_settings()

    paused_row = db.query(AgentState).filter(AgentState.key == "paused").first()
    mode_row = db.query(AgentState).filter(AgentState.key == "autonomy_mode").first()

    def _parse_ts(key: str):
        row = db.query(AgentState).filter(AgentState.key == key).first()
        if row and row.value:
            from datetime import datetime
            try:
                return datetime.fromisoformat(row.value)
            except ValueError:
                return None
        return None

    pending = (
        db.query(ChangeLog)
        .filter(ChangeLog.status.in_(["pending", "draft", "published"]))
        .count()
    )
    pending_prs = db.query(ChangeLog).filter(ChangeLog.pr_url.isnot(None), ChangeLog.status == "published").count()
    queue = db.query(Keyword).filter(Keyword.recommended_action != "ignore").count()

    return AgentStatus(
        paused=paused_row.value.lower() == "true" if paused_row else settings.agent_paused,
        autonomy_mode=mode_row.value if mode_row else settings.autonomy_mode.value,
        last_ingestion=_parse_ts("last_ingestion"),
        last_analysis=_parse_ts("last_analysis"),
        last_publish=_parse_ts("last_publish"),
        queue_depth=queue,
        pending_prs=pending_prs,
    )
