from services.analysis.extractor import extract_candidates
from services.ingestion.brand_filter import business_fit_score
from shared.models import RecommendedAction, ScoredKeyword, SearchIntent
from sqlalchemy.orm import Session


WEIGHTS = {
    "search_momentum": 0.25,
    "social_velocity": 0.15,
    "competitor_gap": 0.15,
    "business_fit": 0.20,
    "conversion_proxy": 0.15,
    "difficulty": -0.10,
    "seasonality_risk": -0.05,
}


def score_and_prioritize(db: Session) -> list[ScoredKeyword]:
    candidates = extract_candidates(db)
    scored: list[ScoredKeyword] = []

    for c in candidates:
        kw = c["keyword"]
        gsc_impressions = c.get("gsc_impressions", 0)
        gsc_clicks = c.get("gsc_clicks", 0)
        position = c.get("position", 50)
        social_score = c.get("social_score", 0)

        search_momentum = min(100, (gsc_impressions / 100) + (gsc_clicks * 2))
        social_velocity = min(100, social_score * 10)
        competitor_gap = 70.0 if c.get("competitor") else 40.0
        business_fit = business_fit_score(kw) * 100
        conversion_proxy = min(100, gsc_clicks * 1.5)
        difficulty = min(100, position * 3)
        seasonality_risk = 10.0

        composite = (
            WEIGHTS["search_momentum"] * search_momentum
            + WEIGHTS["social_velocity"] * social_velocity
            + WEIGHTS["competitor_gap"] * competitor_gap
            + WEIGHTS["business_fit"] * business_fit
            + WEIGHTS["conversion_proxy"] * conversion_proxy
            + WEIGHTS["difficulty"] * difficulty
            + WEIGHTS["seasonality_risk"] * seasonality_risk
        )

        action = _recommend_action(position, gsc_impressions, business_fit, composite)

        scored.append(
            ScoredKeyword(
                keyword=kw,
                composite_score=round(composite, 2),
                search_momentum=round(search_momentum, 2),
                social_velocity=round(social_velocity, 2),
                competitor_gap=round(competitor_gap, 2),
                business_fit=round(business_fit, 2),
                conversion_proxy=round(conversion_proxy, 2),
                difficulty=round(difficulty, 2),
                seasonality_risk=round(seasonality_risk, 2),
                recommended_action=action,
                explanation=_explain(action, kw, composite),
            )
        )

    scored.sort(key=lambda x: x.composite_score, reverse=True)
    return scored


def _recommend_action(position: float, impressions: int, business_fit: float, score: float) -> RecommendedAction:
    if business_fit < 35:
        return RecommendedAction.IGNORE
    if impressions < 100 and score > 60 and business_fit > 50:
        return RecommendedAction.NEW_PAGE
    if 4 <= position <= 15:
        return RecommendedAction.META_REWRITE
    if position > 15 and impressions > 500:
        return RecommendedAction.REFRESH
    if score > 50:
        return RecommendedAction.SCHEMA_ADD
    return RecommendedAction.IGNORE


def _explain(action: RecommendedAction, kw: str, score: float) -> str:
    return f"'{kw}' scored {score:.1f} → {action.value}"
