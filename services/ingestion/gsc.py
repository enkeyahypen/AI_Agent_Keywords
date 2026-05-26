import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db_models import GSCMetric

logger = logging.getLogger(__name__)


def _get_gsc_service():
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    settings = get_settings()
    if not settings.google_application_credentials:
        return None
    creds = service_account.Credentials.from_service_account_file(
        settings.google_application_credentials,
        scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
    )
    return build("searchconsole", "v1", credentials=creds)


def sync_gsc_metrics(db: Session, days: int = 28) -> dict:
    settings = get_settings()
    service = _get_gsc_service()

    if not service or not settings.gsc_site_url:
        return _sync_mock_gsc(db, days)

    end = datetime.utcnow().date()
    start = end - timedelta(days=days)
    body = {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "dimensions": ["query", "page"],
        "rowLimit": 25000,
    }
    response = (
        service.searchanalytics()
        .query(siteUrl=settings.gsc_site_url, body=body)
        .execute()
    )
    rows = response.get("rows", [])
    count = 0
    date_str = end.isoformat()

    for row in rows:
        keys = row.get("keys", ["", ""])
        query, page = keys[0], keys[1] if len(keys) > 1 else ""
        clicks = int(row.get("clicks", 0))
        impressions = int(row.get("impressions", 0))
        ctr = float(row.get("ctr", 0))
        position = float(row.get("position", 0))

        existing = (
            db.query(GSCMetric)
            .filter(GSCMetric.query == query, GSCMetric.page == page, GSCMetric.date == date_str)
            .first()
        )
        if existing:
            existing.clicks = clicks
            existing.impressions = impressions
            existing.ctr = ctr
            existing.position = position
        else:
            db.add(
                GSCMetric(
                    query=query,
                    page=page,
                    clicks=clicks,
                    impressions=impressions,
                    ctr=ctr,
                    position=position,
                    date=date_str,
                )
            )
        count += 1

    db.commit()
    return {"synced": count, "source": "gsc_api"}


def _sync_mock_gsc(db: Session, days: int) -> dict:
    date_str = datetime.utcnow().date().isoformat()
    db.query(GSCMetric).filter(GSCMetric.date == date_str).delete()
    db.commit()

    mock_data = [
        ("ashwagandha benefits", "/blog/ashwagandha", 120, 4500, 0.027, 8.2),
        ("turmeric for skin", "/blog/turmeric-skin", 85, 3200, 0.026, 11.5),
        ("herbal supplements india", "/products", 200, 8900, 0.022, 6.1),
        ("natural immunity boosters", "/blog/immunity", 45, 2100, 0.021, 14.3),
        ("ayurvedic herbs list", "/blog/ayurveda-herbs", 90, 5100, 0.018, 9.8),
    ]
    for query, page, clicks, impressions, ctr, position in mock_data:
        db.add(
            GSCMetric(
                query=query,
                page=page,
                clicks=clicks,
                impressions=impressions,
                ctr=ctr,
                position=position,
                date=date_str,
            )
        )
    db.commit()
    return {"synced": len(mock_data), "source": "mock"}


def request_indexing(url: str) -> dict:
    settings = get_settings()
    service = _get_gsc_service()

    if not service or not settings.gsc_site_url:
        logger.info("Mock indexing request for %s", url)
        return {"url": url, "status": "mock_submitted"}

    body = {
        "inspectionUrl": url,
        "siteUrl": settings.gsc_site_url,
    }
    try:
        result = service.urlInspection().index().inspect(body=body).execute()
        return {"url": url, "result": result}
    except Exception as e:
        logger.error("Indexing request failed for %s: %s", url, e)
        return {"url": url, "error": str(e)}
