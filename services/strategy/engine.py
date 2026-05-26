from datetime import datetime

from sqlalchemy.orm import Session

from services.strategy.cannibalization import detect_cannibalization
from services.strategy.content_gap import detect_content_gaps
from services.strategy.decay import detect_content_decay
from services.strategy.eeat import validate_eeat
from shared.db_models import Keyword
from shared.models import RecommendedAction, ScoredKeyword


def apply_strategy_rules(db: Session, keywords: list[ScoredKeyword]) -> list[ScoredKeyword]:
    cannibalized = detect_cannibalization(db)
    decaying = detect_content_decay(db)
    gaps = detect_content_gaps(db)

    saved: list[ScoredKeyword] = []

    for kw in keywords:
        passed, reason = validate_eeat(kw.keyword, kw.intent.value)
        if not passed:
            kw.recommended_action = RecommendedAction.IGNORE
            kw.explanation = reason
            _upsert_keyword(db, kw)
            continue

        if kw.keyword in cannibalized:
            kw.recommended_action = RecommendedAction.INTERNAL_LINKS
            kw.explanation = "Cannibalization detected — consolidate internal links"

        if any(kw.keyword in d for d in decaying):
            kw.recommended_action = RecommendedAction.REFRESH
            kw.explanation = "Content decay detected — refresh recommended"

        if kw.keyword in gaps:
            if kw.recommended_action == RecommendedAction.IGNORE:
                kw.recommended_action = RecommendedAction.NEW_PAGE
            kw.explanation = "Content gap vs competitors"

        _upsert_keyword(db, kw)
        if kw.recommended_action != RecommendedAction.IGNORE:
            saved.append(kw)

    db.commit()
    return saved


def _upsert_keyword(db: Session, kw: ScoredKeyword) -> None:
    existing = db.query(Keyword).filter(Keyword.keyword == kw.keyword).first()
    if existing:
        existing.cluster_id = kw.cluster_id
        existing.intent = kw.intent.value
        existing.composite_score = kw.composite_score
        existing.search_momentum = kw.search_momentum
        existing.social_velocity = kw.social_velocity
        existing.competitor_gap = kw.competitor_gap
        existing.business_fit = kw.business_fit
        existing.conversion_proxy = kw.conversion_proxy
        existing.difficulty = kw.difficulty
        existing.seasonality_risk = kw.seasonality_risk
        existing.recommended_action = kw.recommended_action.value
        existing.explanation = kw.explanation
        existing.updated_at = datetime.utcnow()
    else:
        db.add(
            Keyword(
                keyword=kw.keyword,
                cluster_id=kw.cluster_id,
                intent=kw.intent.value,
                composite_score=kw.composite_score,
                search_momentum=kw.search_momentum,
                social_velocity=kw.social_velocity,
                competitor_gap=kw.competitor_gap,
                business_fit=kw.business_fit,
                conversion_proxy=kw.conversion_proxy,
                difficulty=kw.difficulty,
                seasonality_risk=kw.seasonality_risk,
                recommended_action=kw.recommended_action.value,
                explanation=kw.explanation,
            )
        )
