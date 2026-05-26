import logging

import httpx

from shared.config import get_settings

logger = logging.getLogger(__name__)


def fetch_meta_signals() -> list[dict]:
    settings = get_settings()
    if not settings.meta_access_token:
        return _mock_meta()

    try:
        with httpx.Client(timeout=15) as client:
            resp = client.get(
                "https://graph.facebook.com/v21.0/search",
                params={
                    "type": "hashtag",
                    "q": "herbalwellness",
                    "access_token": settings.meta_access_token,
                },
            )
            tags = resp.json().get("data", [])
            return [
                {
                    "platform": "instagram",
                    "keyword": t.get("name", "herbal wellness"),
                    "score": 6.0,
                    "metadata": {"id": t.get("id")},
                }
                for t in tags[:5]
            ]
    except Exception as e:
        logger.warning("Meta Graph API failed: %s", e)
        return _mock_meta()


def _mock_meta() -> list[dict]:
    return [
        {"platform": "instagram", "keyword": "herbal skincare routine", "score": 7.2},
        {"platform": "facebook", "keyword": "natural supplements trends", "score": 6.5},
    ]
