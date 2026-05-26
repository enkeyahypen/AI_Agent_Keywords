from services.ingestion.brand_filter import business_fit_score
from shared.config import get_settings


def validate_eeat(keyword: str, intent: str) -> tuple[bool, str]:
    settings = get_settings()
    fit = business_fit_score(keyword)

    min_fit = 0.35
    try:
        import json
        from pathlib import Path

        path = Path(settings.brand_ontology_path)
        if not path.is_absolute():
            path = settings.project_root / path
        if path.exists():
            min_fit = json.loads(path.read_text()).get("min_business_fit", 0.35)
    except Exception:
        pass

    if fit < min_fit:
        return False, f"E-E-A-T: keyword off-brand (fit={fit:.2f} < {min_fit})"

    return True, "Passed E-E-A-T brand alignment"
