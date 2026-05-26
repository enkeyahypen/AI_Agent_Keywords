from sqlalchemy.orm import Session

from shared.db_models import CompetitorPage, Page


def detect_content_gaps(db: Session) -> set[str]:
    our_titles = {p.title.lower() for p in db.query(Page).all() if p.title}
    gaps: set[str] = set()

    for comp in db.query(CompetitorPage).all():
        if not comp.title:
            continue
        title_lower = comp.title.lower()
        covered = any(t in title_lower or title_lower in t for t in our_titles if t)
        if not covered:
            gaps.add(title_lower[:100])

    return gaps
