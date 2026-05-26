from services.analysis.intent import classify_intents
from services.ingestion.brand_filter import business_fit_score, filter_keywords
from shared.models import ScoredKeyword, SearchIntent


def test_business_fit_herbs():
    assert business_fit_score("ashwagandha benefits") > 0.3
    assert business_fit_score("crypto trading tips") == 0.0


def test_filter_keywords():
    kws = ["turmeric benefits", "bitcoin price", "herbal tea sleep"]
    filtered = filter_keywords(kws)
    assert "bitcoin price" not in filtered
    assert "turmeric benefits" in filtered


def test_intent_classification():
    kw = ScoredKeyword(keyword="how to use ashwagandha", composite_score=50)
    result = classify_intents([kw])
    assert result[0].intent == SearchIntent.INFORMATIONAL
