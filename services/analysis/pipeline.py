import logging

from sqlalchemy.orm import Session

from services.analysis.clustering import cluster_keywords
from services.analysis.intent import classify_intents
from services.analysis.scoring import score_and_prioritize
from services.strategy.engine import apply_strategy_rules

logger = logging.getLogger(__name__)


def run_analysis(db: Session) -> dict:
    candidates = score_and_prioritize(db)
    if not candidates:
        return {"keywords_scored": 0}

    clustered = cluster_keywords(candidates)
    with_intent = classify_intents(clustered)
    saved = apply_strategy_rules(db, with_intent)

    return {"keywords_scored": len(saved), "top_keyword": saved[0].keyword if saved else None}
