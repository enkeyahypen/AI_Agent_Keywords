from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.db_models import Experiment

router = APIRouter()


@router.get("")
def list_experiments(db: Session = Depends(get_db)):
    rows = db.query(Experiment).filter(Experiment.active == True).all()  # noqa: E712
    return {
        "experiments": [
            {
                "id": r.id,
                "page_url": r.page_url,
                "variant_a": r.variant_a,
                "variant_b": r.variant_b,
                "winner": r.winner,
                "impressions_a": r.impressions_a,
                "impressions_b": r.impressions_b,
                "clicks_a": r.clicks_a,
                "clicks_b": r.clicks_b,
            }
            for r in rows
        ]
    }
