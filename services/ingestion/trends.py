import logging

import httpx
from sqlalchemy.orm import Session

from services.ingestion.brand_filter import filter_keywords
from shared.config import get_settings
from shared.db_models import SocialMention

logger = logging.getLogger(__name__)


def fetch_trends_signals(db: Session) -> dict:
    settings = get_settings()
    keywords: list[dict] = []

    if settings.serpapi_key:
        keywords = _fetch_serpapi_trends(settings.serpapi_key)
    else:
        keywords = _mock_trends()

    filtered = filter_keywords([k["keyword"] for k in keywords])
    count = 0
    for kw_data in keywords:
        if kw_data["keyword"] not in filtered:
            continue
        db.add(
            SocialMention(
                platform="google_trends",
                keyword=kw_data["keyword"],
                engagement_score=kw_data.get("score", 5.0),
                metadata=kw_data,
            )
        )
        count += 1

    db.commit()
    return {"keywords": count, "source": "serpapi" if settings.serpapi_key else "mock"}


def _fetch_serpapi_trends(api_key: str) -> list[dict]:
    settings = get_settings()
    seed_terms = ["herbal supplements", "ayurveda", "natural skincare", "ashwagandha"]
    results = []

    with httpx.Client(timeout=30) as client:
        for term in seed_terms:
            try:
                resp = client.get(
                    "https://serpapi.com/search",
                    params={
                        "engine": "google_trends",
                        "q": term,
                        "api_key": api_key,
                        "data_type": "RELATED_QUERIES",
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    for item in data.get("related_queries", {}).get("rising", [])[:5]:
                        results.append(
                            {
                                "keyword": item.get("query", term),
                                "score": float(item.get("value", 50)) / 10,
                                "source_term": term,
                            }
                        )
            except Exception as e:
                logger.warning("SerpAPI trends error for %s: %s", term, e)

    return results or _mock_trends()


def _mock_trends() -> list[dict]:
    return [
        {"keyword": "ashwagandha benefits 2026", "score": 8.5},
        {"keyword": "turmeric latte recipe", "score": 7.2},
        {"keyword": "adaptogens for stress", "score": 7.8},
        {"keyword": "natural collagen alternatives", "score": 6.9},
        {"keyword": "herbal tea for sleep", "score": 7.1},
    ]
