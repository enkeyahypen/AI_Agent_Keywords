import json
from pathlib import Path

from shared.config import get_settings

_ontology_cache: dict | None = None


def load_ontology() -> dict:
    global _ontology_cache
    if _ontology_cache is None:
        settings = get_settings()
        path = Path(settings.brand_ontology_path)
        if not path.is_absolute():
            path = settings.project_root / path
        if path.exists():
            _ontology_cache = json.loads(path.read_text(encoding="utf-8"))
        else:
            _ontology_cache = {"topics": [], "excluded_topics": [], "min_business_fit": 0.35}
    return _ontology_cache


def business_fit_score(keyword: str) -> float:
    ontology = load_ontology()
    kw_lower = keyword.lower()
    topics = ontology.get("topics", [])
    excluded = ontology.get("excluded_topics", [])

    for ex in excluded:
        if ex.lower() in kw_lower:
            return 0.0

    if not topics:
        return 0.5

    matches = sum(1 for t in topics if t.lower() in kw_lower or kw_lower in t.lower())
    return min(1.0, matches / max(1, len(topics) * 0.15) + 0.2)


def filter_keywords(keywords: list[str]) -> list[str]:
    ontology = load_ontology()
    min_fit = ontology.get("min_business_fit", 0.35)
    return [kw for kw in keywords if business_fit_score(kw) >= min_fit]
