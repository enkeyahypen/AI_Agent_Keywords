from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.db_models import ChangeLog

router = APIRouter()


@router.get("")
def list_changes(limit: int = Query(50, le=200), db: Session = Depends(get_db)):
    rows = db.query(ChangeLog).order_by(ChangeLog.created_at.desc()).limit(limit).all()
    return {
        "changes": [
            {
                "change_id": r.change_id,
                "action": r.action,
                "urls": r.urls,
                "status": r.status,
                "pre_metrics": r.pre_metrics,
                "post_metrics": r.post_metrics,
                "pr_url": r.pr_url,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
    }
