from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.db_models import Keyword

router = APIRouter()


@router.get("/backlog")
def get_backlog(
    limit: int = Query(50, le=200),
    action: str | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(Keyword).order_by(Keyword.composite_score.desc())
    if action:
        q = q.filter(Keyword.recommended_action == action)
    rows = q.limit(limit).all()
    return {
        "items": [
            {
                "keyword": r.keyword,
                "cluster_id": r.cluster_id,
                "intent": r.intent,
                "composite_score": round(r.composite_score, 2),
                "recommended_action": r.recommended_action,
                "explanation": r.explanation,
                "scores": {
                    "search_momentum": r.search_momentum,
                    "social_velocity": r.social_velocity,
                    "competitor_gap": r.competitor_gap,
                    "business_fit": r.business_fit,
                    "conversion_proxy": r.conversion_proxy,
                    "difficulty": r.difficulty,
                    "seasonality_risk": r.seasonality_risk,
                },
            }
            for r in rows
        ],
        "total": len(rows),
    }
