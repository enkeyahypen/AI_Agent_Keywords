import logging
from pathlib import Path

from sqlalchemy.orm import Session

from shared.db_models import GSCMetric, Keyword

logger = logging.getLogger(__name__)


def retrain_prioritization_model(db: Session) -> dict:
    try:
        import numpy as np
        import xgboost as xgb
    except ImportError:
        return {"status": "skipped", "reason": "xgboost not available"}

    rows = db.query(GSCMetric).all()
    if len(rows) < 100:
        return {"status": "skipped", "reason": f"insufficient data ({len(rows)} rows)"}

    keywords = {k.keyword: k for k in db.query(Keyword).all()}
    if len(keywords) < 10:
        return {"status": "skipped", "reason": "insufficient keywords"}

    X, y = [], []
    for row in rows:
        kw = keywords.get(row.query.lower())
        if not kw:
            continue
        X.append([
            kw.search_momentum,
            kw.social_velocity,
            kw.competitor_gap,
            kw.business_fit,
            kw.difficulty,
        ])
        y.append(row.clicks)

    if len(X) < 50:
        return {"status": "skipped", "reason": f"insufficient training pairs ({len(X)})"}

    model = xgb.XGBRegressor(n_estimators=50, max_depth=4)
    model.fit(np.array(X), np.array(y))

    model_path = Path(__file__).resolve().parent.parent.parent / "data" / "models"
    model_path.mkdir(parents=True, exist_ok=True)
    model.save_model(str(model_path / "prioritization.json"))

    return {"status": "trained", "samples": len(X)}
