import logging

from sqlalchemy.orm import Session

from services.ingestion.competitor import fetch_competitor_signals
from services.ingestion.crawler import crawl_site
from services.ingestion.ga4 import sync_ga4_metrics
from services.ingestion.gsc import sync_gsc_metrics, request_indexing
from services.ingestion.social import fetch_social_signals
from services.ingestion.trends import fetch_trends_signals
from shared.db_models import RawSignal

logger = logging.getLogger(__name__)


def _store_signal(db: Session, source: str, payload: dict) -> None:
    db.add(RawSignal(source=source, payload=payload))
    db.commit()


def run_ingestion(db: Session) -> dict:
    results = {}

    try:
        gsc = sync_gsc_metrics(db)
        results["gsc"] = gsc
        _store_signal(db, "gsc", gsc)
    except Exception as e:
        logger.warning("GSC sync failed: %s", e)
        results["gsc"] = {"error": str(e)}

    try:
        ga4 = sync_ga4_metrics(db)
        results["ga4"] = ga4
        _store_signal(db, "ga4", ga4)
    except Exception as e:
        logger.warning("GA4 sync failed: %s", e)
        results["ga4"] = {"error": str(e)}

    try:
        trends = fetch_trends_signals(db)
        results["trends"] = trends
        _store_signal(db, "trends", trends)
    except Exception as e:
        logger.warning("Trends fetch failed: %s", e)
        results["trends"] = {"error": str(e)}

    try:
        social = fetch_social_signals(db)
        results["social"] = social
        _store_signal(db, "social", social)
    except Exception as e:
        logger.warning("Social fetch failed: %s", e)
        results["social"] = {"error": str(e)}

    try:
        comp = fetch_competitor_signals(db)
        results["competitors"] = comp
        _store_signal(db, "competitors", comp)
    except Exception as e:
        logger.warning("Competitor fetch failed: %s", e)
        results["competitors"] = {"error": str(e)}

    try:
        crawl = crawl_site(db)
        results["crawl"] = crawl
        _store_signal(db, "crawl", crawl)
    except Exception as e:
        logger.warning("Site crawl failed: %s", e)
        results["crawl"] = {"error": str(e)}

    return results
