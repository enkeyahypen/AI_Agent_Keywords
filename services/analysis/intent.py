from shared.models import ScoredKeyword, SearchIntent

COMMERCIAL_SIGNALS = ["buy", "price", "best", "review", "shop", "product", "supplement"]
TRANSACTIONAL_SIGNALS = ["order", "discount", "coupon", "deal", "purchase"]
NAVIGATIONAL_SIGNALS = ["herbs magic", "login", "contact", "official"]
INFORMATIONAL_SIGNALS = ["how", "what", "why", "guide", "benefits", "tips", "recipe"]


def classify_intents(keywords: list[ScoredKeyword]) -> list[ScoredKeyword]:
    for kw in keywords:
        kw.intent = _classify_single(kw.keyword)
    return keywords


def _classify_single(keyword: str) -> SearchIntent:
    kw = keyword.lower()
    if any(s in kw for s in NAVIGATIONAL_SIGNALS):
        return SearchIntent.NAVIGATIONAL
    if any(s in kw for s in TRANSACTIONAL_SIGNALS):
        return SearchIntent.TRANSACTIONAL
    if any(s in kw for s in COMMERCIAL_SIGNALS):
        return SearchIntent.COMMERCIAL
    if any(s in kw for s in INFORMATIONAL_SIGNALS):
        return SearchIntent.INFORMATIONAL
    return SearchIntent.INFORMATIONAL
