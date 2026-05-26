import logging

import httpx
from sqlalchemy.orm import Session

from services.ingestion.meta import fetch_meta_signals
from services.ingestion.brand_filter import filter_keywords
from shared.config import get_settings
from shared.db_models import SocialMention

logger = logging.getLogger(__name__)


def fetch_social_signals(db: Session) -> dict:
    all_keywords: list[dict] = []

    all_keywords.extend(_fetch_reddit())
    all_keywords.extend(_fetch_x())
    all_keywords.extend(_fetch_youtube())
    all_keywords.extend(fetch_meta_signals())

    filtered_kws = filter_keywords([k["keyword"] for k in all_keywords])
    count = 0
    for item in all_keywords:
        if item["keyword"] not in filtered_kws:
            continue
        db.add(
            SocialMention(
                platform=item["platform"],
                keyword=item["keyword"],
                engagement_score=item.get("score", 1.0),
                metadata=item.get("metadata", {}),
            )
        )
        count += 1

    db.commit()
    return {"mentions": count}


def _fetch_reddit() -> list[dict]:
    settings = get_settings()
    if not settings.reddit_client_id:
        return _mock_reddit()

    try:
        import base64

        auth = base64.b64encode(
            f"{settings.reddit_client_id}:{settings.reddit_client_secret}".encode()
        ).decode()
        with httpx.Client(timeout=15) as client:
            token_resp = client.post(
                "https://www.reddit.com/api/v1/access_token",
                headers={"Authorization": f"Basic {auth}", "User-Agent": "SEOAgent/1.0"},
                data={"grant_type": "client_credentials"},
            )
            token = token_resp.json().get("access_token")
            if not token:
                return _mock_reddit()

            resp = client.get(
                "https://oauth.reddit.com/r/herbalism/hot",
                headers={"Authorization": f"Bearer {token}", "User-Agent": "SEOAgent/1.0"},
                params={"limit": 10},
            )
            posts = resp.json().get("data", {}).get("children", [])
            return [
                {
                    "platform": "reddit",
                    "keyword": p["data"]["title"][:100],
                    "score": min(10, p["data"]["score"] / 100),
                    "metadata": {"subreddit": "herbalism", "url": p["data"]["url"]},
                }
                for p in posts[:5]
            ]
    except Exception as e:
        logger.warning("Reddit API failed: %s", e)
        return _mock_reddit()


def _fetch_x() -> list[dict]:
    settings = get_settings()
    if not settings.x_bearer_token:
        return _mock_x()

    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get(
                "https://api.twitter.com/2/tweets/search/recent",
                headers={"Authorization": f"Bearer {settings.x_bearer_token}"},
                params={"query": "herbs wellness -is:retweet", "max_results": 10},
            )
            tweets = resp.json().get("data", [])
            return [
                {
                    "platform": "x",
                    "keyword": t["text"][:100],
                    "score": 5.0,
                    "metadata": {"id": t["id"]},
                }
                for t in tweets[:5]
            ]
    except Exception as e:
        logger.warning("X API failed: %s", e)
        return _mock_x()


def _fetch_youtube() -> list[dict]:
    settings = get_settings()
    if not settings.youtube_api_key:
        return _mock_youtube()

    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get(
                "https://www.googleapis.com/youtube/v3/search",
                params={
                    "part": "snippet",
                    "q": "herbal wellness ayurveda",
                    "type": "video",
                    "order": "viewCount",
                    "maxResults": 5,
                    "key": settings.youtube_api_key,
                },
            )
            items = resp.json().get("items", [])
            return [
                {
                    "platform": "youtube",
                    "keyword": i["snippet"]["title"][:100],
                    "score": 6.0,
                    "metadata": {"video_id": i["id"]["videoId"]},
                }
                for i in items
            ]
    except Exception as e:
        logger.warning("YouTube API failed: %s", e)
        return _mock_youtube()


def _mock_reddit() -> list[dict]:
    return [
        {"platform": "reddit", "keyword": "best adaptogens for anxiety", "score": 7.5},
        {"platform": "reddit", "keyword": "homemade turmeric face mask", "score": 6.8},
    ]


def _mock_x() -> list[dict]:
    return [
        {"platform": "x", "keyword": "herbal wellness trends 2026", "score": 6.2},
        {"platform": "x", "keyword": "ayurvedic morning routine", "score": 5.9},
    ]


def _mock_youtube() -> list[dict]:
    return [
        {"platform": "youtube", "keyword": "ashwagandha benefits explained", "score": 7.0},
        {"platform": "youtube", "keyword": "herbal tea for better sleep", "score": 6.5},
    ]
