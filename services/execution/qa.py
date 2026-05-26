import json
import re

import textstat

from shared.config import get_settings
from shared.models import QAResult


def run_qa_checks(content: dict, keyword: str) -> QAResult:
    settings = get_settings()
    checks: dict[str, bool] = {}
    messages: list[str] = []

    body = content.get("body", "")
    title = content.get("title", "")
    meta = content.get("meta_description", "")

    checks["has_title"] = bool(title) and len(title) <= 60
    if not checks["has_title"]:
        messages.append("Title missing or too long (>60 chars)")

    checks["has_meta"] = bool(meta) and len(meta) <= 160
    if not checks["has_meta"]:
        messages.append("Meta description missing or too long")

    checks["has_h1"] = bool(content.get("h1"))
    checks["has_body"] = len(body.split()) >= 100

    word_count = len(re.findall(r"\w+", body))
    intent_commercial = any(s in keyword.lower() for s in ["buy", "best", "product", "supplement", "shop"])
    if settings.prototype_mode:
        min_words = 80
    else:
        min_words = settings.min_commercial_words if intent_commercial else 300
    checks["min_word_count"] = word_count >= min_words
    if not checks["min_word_count"]:
        messages.append(f"Content too thin: {word_count} words (min {min_words})")

    density = _keyword_density(body, keyword)
    checks["keyword_density"] = density <= settings.max_keyword_density
    if not checks["keyword_density"]:
        messages.append(f"Keyword density too high: {density:.2%}")

    try:
        readability = textstat.flesch_reading_ease(body)
        checks["readability"] = readability >= 30
        if not checks["readability"]:
            messages.append(f"Readability too low: {readability}")
    except Exception:
        checks["readability"] = True

    checks["has_schema"] = bool(content.get("schema"))
    checks["has_faq"] = bool(content.get("faq")) and len(content.get("faq", [])) >= 1
    checks["has_disclaimer"] = "informational purposes" in body.lower() or "medical advice" in body.lower()

    schema_valid = _validate_schema(content.get("schema", {}))
    checks["schema_valid"] = schema_valid

    passed = all(checks.values())
    return QAResult(passed=passed, checks=checks, messages=messages)


def _keyword_density(text: str, keyword: str) -> float:
    words = re.findall(r"\w+", text.lower())
    if not words:
        return 0.0
    kw_words = keyword.lower().split()
    count = 0
    for i in range(len(words) - len(kw_words) + 1):
        if words[i : i + len(kw_words)] == kw_words:
            count += 1
    return count * len(kw_words) / len(words)


def _validate_schema(schema: dict) -> bool:
    if not schema:
        return False
    return "@type" in schema or "type" in schema.get("@type", schema.get("type", ""))
