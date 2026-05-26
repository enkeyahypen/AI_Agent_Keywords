from sqlalchemy.orm import Session

from shared.db_models import CompetitorPage, GSCMetric, SocialMention


def extract_candidates(db: Session) -> list[dict]:
    candidates: dict[str, dict] = {}

    for row in db.query(GSCMetric).all():
        kw = row.query.lower().strip()
        if len(kw) < 3:
            continue
        if kw not in candidates:
            candidates[kw] = {"keyword": kw, "sources": [], "gsc_clicks": 0, "gsc_impressions": 0, "position": 99}
        candidates[kw]["sources"].append("gsc")
        candidates[kw]["gsc_clicks"] += row.clicks
        candidates[kw]["gsc_impressions"] += row.impressions
        candidates[kw]["position"] = min(candidates[kw]["position"], row.position)

    for row in db.query(SocialMention).all():
        kw = row.keyword.lower().strip()[:200]
        if kw not in candidates:
            candidates[kw] = {"keyword": kw, "sources": [], "social_score": 0}
        candidates[kw]["sources"].append(row.platform)
        candidates[kw]["social_score"] = candidates[kw].get("social_score", 0) + row.engagement_score

    for row in db.query(CompetitorPage).all():
        if row.title:
            kw = row.title.lower().strip()[:200]
            if kw not in candidates:
                candidates[kw] = {"keyword": kw, "sources": [], "competitor": True}
            candidates[kw]["sources"].append("competitor")

    return list(candidates.values())
