from collections import defaultdict

from sqlalchemy.orm import Session

from shared.db_models import GA4Metric, GSCMetric


def detect_content_decay(db: Session) -> list[str]:
    decaying: list[str] = []

    ga4_by_page: dict[str, list] = defaultdict(list)
    for row in db.query(GA4Metric).all():
        ga4_by_page[row.page_path].append(row)

    gsc_by_page: dict[str, list] = defaultdict(list)
    for row in db.query(GSCMetric).all():
        gsc_by_page[row.page].append(row)

    for page, metrics in gsc_by_page.items():
        total_impressions = sum(m.impressions for m in metrics)
        if total_impressions < 200:
            continue

        ga4_rows = ga4_by_page.get(page, [])
        if ga4_rows:
            avg_bounce = sum(r.bounce_rate for r in ga4_rows) / len(ga4_rows)
            if avg_bounce > 0.55:
                for m in metrics:
                    decaying.append(m.query.lower())

    return decaying
