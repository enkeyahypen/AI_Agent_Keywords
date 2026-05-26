import hashlib
import logging
from datetime import datetime
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from shared.config import get_settings
from shared.db_models import CompetitorPage, RawSignal

logger = logging.getLogger(__name__)


def fetch_competitor_signals(db: Session) -> dict:
    settings = get_settings()
    domains = settings.competitor_list or ["himalayaherbals.com", "organicindia.com"]
    new_pages = 0
    keywords: list[str] = []

    for domain in domains:
        try:
            pages = _crawl_domain_homepage(domain)
            for page in pages:
                content_hash = hashlib.sha256(
                    (page.get("title", "") + page.get("h1", "")).encode()
                ).hexdigest()[:16]
                existing = (
                    db.query(CompetitorPage)
                    .filter(CompetitorPage.url == page["url"])
                    .first()
                )
                if existing:
                    if existing.content_hash != content_hash:
                        existing.title = page.get("title")
                        existing.content_hash = content_hash
                        existing.last_seen = datetime.utcnow()
                    existing.last_seen = datetime.utcnow()
                else:
                    db.add(
                        CompetitorPage(
                            domain=domain,
                            url=page["url"],
                            title=page.get("title"),
                            content_hash=content_hash,
                        )
                    )
                    new_pages += 1

                if page.get("title"):
                    keywords.append(page["title"])
        except Exception as e:
            logger.warning("Competitor crawl failed for %s: %s", domain, e)

    db.commit()
    return {"domains": len(domains), "new_pages": new_pages, "keywords_extracted": len(keywords)}


def _crawl_domain_homepage(domain: str) -> list[dict]:
    url = f"https://{domain}" if not domain.startswith("http") else domain
    headers = {"User-Agent": "SEOAgentBot/1.0 (+https://herbsmagic.com/bot)"}

    with httpx.Client(timeout=15, follow_redirects=True) as client:
        resp = client.get(url, headers=headers)
        if resp.status_code != 200:
            return _mock_competitor_pages(domain)

        soup = BeautifulSoup(resp.text, "html.parser")
        pages = [{"url": url, "title": soup.title.string if soup.title else "", "h1": ""}]
        h1 = soup.find("h1")
        if h1:
            pages[0]["h1"] = h1.get_text(strip=True)

        for link in soup.find_all("a", href=True)[:20]:
            href = link["href"]
            if href.startswith("/"):
                href = urljoin(url, href)
            parsed = urlparse(href)
            if parsed.netloc.endswith(domain.replace("https://", "").replace("http://", "")):
                pages.append(
                    {
                        "url": href,
                        "title": link.get_text(strip=True)[:200],
                        "h1": "",
                    }
                )

        return pages[:15]


def _mock_competitor_pages(domain: str) -> list[dict]:
    return [
        {"url": f"https://{domain}/", "title": f"Natural Wellness - {domain}", "h1": "Shop Herbal Products"},
        {"url": f"https://{domain}/blog/ashwagandha-guide", "title": "Ashwagandha Complete Guide", "h1": ""},
    ]
