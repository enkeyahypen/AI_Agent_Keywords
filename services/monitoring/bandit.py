import random

from sqlalchemy.orm import Session

from shared.db_models import Experiment, GSCMetric


def run_meta_experiments(db: Session) -> dict:
    experiments = db.query(Experiment).filter(Experiment.active == True).all()  # noqa: E712
    concluded = 0

    for exp in experiments:
        rows = db.query(GSCMetric).filter(GSCMetric.page == exp.page_url).all()
        if not rows:
            continue

        total_impressions = sum(r.impressions for r in rows)
        total_clicks = sum(r.clicks for r in rows)

        if exp.impressions_a + exp.impressions_b < 100 and total_impressions > 100:
            if random.random() < 0.5:
                exp.impressions_a += total_impressions // 2
                exp.clicks_a += total_clicks // 2
            else:
                exp.impressions_b += total_impressions // 2
                exp.clicks_b += total_clicks // 2

        ctr_a = exp.clicks_a / exp.impressions_a if exp.impressions_a else 0
        ctr_b = exp.clicks_b / exp.impressions_b if exp.impressions_b else 0

        if exp.impressions_a > 500 and exp.impressions_b > 500:
            exp.winner = "a" if ctr_a > ctr_b else "b"
            exp.active = False
            concluded += 1

    db.commit()
    return {"active": len(experiments) - concluded, "concluded": concluded}


def create_meta_experiment(db: Session, page_url: str, variant_a: dict, variant_b: dict) -> Experiment:
    exp = Experiment(page_url=page_url, variant_a=variant_a, variant_b=variant_b)
    db.add(exp)
    db.commit()
    return exp
