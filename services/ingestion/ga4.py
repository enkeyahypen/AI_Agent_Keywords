import logging
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db_models import GA4Metric

logger = logging.getLogger(__name__)


def sync_ga4_metrics(db: Session, days: int = 28) -> dict:
    settings = get_settings()
    if not settings.ga4_property_id or not settings.google_application_credentials:
        return _sync_mock_ga4(db)

    try:
        from google.analytics.data_v1beta import BetaAnalyticsDataClient
        from google.analytics.data_v1beta.types import DateRange, Dimension, Metric, RunReportRequest
        from google.oauth2 import service_account

        creds = service_account.Credentials.from_service_account_file(
            settings.google_application_credentials,
            scopes=["https://www.googleapis.com/auth/analytics.readonly"],
        )
        client = BetaAnalyticsDataClient(credentials=creds)
        end = datetime.utcnow().date()
        start = end - timedelta(days=days)

        request = RunReportRequest(
            property=f"properties/{settings.ga4_property_id}",
            dimensions=[Dimension(name="pagePath")],
            metrics=[
                Metric(name="sessions"),
                Metric(name="engagedSessions"),
                Metric(name="conversions"),
                Metric(name="bounceRate"),
            ],
            date_ranges=[DateRange(start_date=start.isoformat(), end_date=end.isoformat())],
            limit=10000,
        )
        response = client.run_report(request)
        date_str = end.isoformat()
        count = 0

        for row in response.rows:
            page_path = row.dimension_values[0].value
            sessions = int(row.metric_values[0].value)
            engaged = int(row.metric_values[1].value)
            conversions = float(row.metric_values[2].value)
            bounce = float(row.metric_values[3].value)

            db.add(
                GA4Metric(
                    page_path=page_path,
                    sessions=sessions,
                    engaged_sessions=engaged,
                    conversions=conversions,
                    bounce_rate=bounce,
                    date=date_str,
                )
            )
            count += 1

        db.commit()
        return {"synced": count, "source": "ga4_api"}
    except Exception as e:
        logger.warning("GA4 API failed, using mock: %s", e)
        return _sync_mock_ga4(db)


def _sync_mock_ga4(db: Session) -> dict:
    date_str = datetime.utcnow().date().isoformat()
    db.query(GA4Metric).filter(GA4Metric.date == date_str).delete()
    db.commit()

    mock = [
        ("/blog/ashwagandha", 1200, 800, 12.0, 0.42),
        ("/blog/turmeric-skin", 890, 520, 8.0, 0.48),
        ("/products", 3400, 2100, 45.0, 0.35),
        ("/blog/immunity", 450, 280, 3.0, 0.55),
    ]
    for path, sessions, engaged, conv, bounce in mock:
        db.add(
            GA4Metric(
                page_path=path,
                sessions=sessions,
                engaged_sessions=engaged,
                conversions=conv,
                bounce_rate=bounce,
                date=date_str,
            )
        )
    db.commit()
    return {"synced": len(mock), "source": "mock"}
