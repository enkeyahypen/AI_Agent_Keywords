from collections import defaultdict

from sqlalchemy.orm import Session

from shared.db_models import GSCMetric


def detect_cannibalization(db: Session) -> set[str]:
    query_pages: dict[str, list[str]] = defaultdict(list)

    for row in db.query(GSCMetric).filter(GSCMetric.impressions > 100).all():
        query_pages[row.query].append(row.page)

    cannibalized_queries = set()
    for query, pages in query_pages.items():
        if len(set(pages)) > 1:
            cannibalized_queries.add(query.lower())

    return cannibalized_queries
