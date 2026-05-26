import json
import re
from pathlib import Path

from shared.config import get_settings
from shared.llm.client import generate_text


def generate_content(keyword: str, intent: str, action: str) -> dict:
    settings = get_settings()
    disclaimer = ""
    disclaimer_path = Path(settings.health_disclaimer_path)
    if not disclaimer_path.is_absolute():
        disclaimer_path = settings.project_root / disclaimer_path
    if disclaimer_path.exists():
        disclaimer = disclaimer_path.read_text(encoding="utf-8")

    system = (
        "You are an expert SEO content writer for Herbs Magic, a natural wellness brand. "
        "Write helpful, E-E-A-T aligned content. Never make unsubstantiated medical claims. "
        "Output valid JSON only."
    )

    prompt = f"""Create SEO content for keyword: "{keyword}"
Intent: {intent}
Action: {action}

Include AI Overview ready formatting: direct answer paragraph, FAQ section, step-by-step if applicable.

Return JSON:
{{
  "title": "max 60 chars",
  "meta_description": "max 155 chars",
  "h1": "string",
  "slug": "url-friendly-slug",
  "body": "markdown content 800+ words for commercial intent",
  "faq": [{{"question": "...", "answer": "..."}}],
  "schema": {{"@type": "Article", "headline": "...", "description": "..."}},
  "internal_links": ["/related-page-1", "/related-page-2"]
}}

Append this disclaimer at end of body:
{disclaimer}
"""

    raw = generate_text(prompt, system=system)
    return _parse_content(raw, keyword)


def _parse_content(raw: str, keyword: str) -> dict:
    try:
        clean = raw.strip()
        if "```json" in clean:
            clean = clean.split("```json")[1].split("```")[0].strip()
        elif "```" in clean:
            clean = clean.split("```")[1].split("```")[0].strip()
        return json.loads(clean)
    except json.JSONDecodeError:
        slug = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")
        return {
            "title": keyword.title()[:60],
            "meta_description": f"Discover {keyword} with Herbs Magic natural wellness guides."[:155],
            "h1": keyword.title(),
            "slug": slug,
            "body": raw[:5000] if raw else f"Guide to {keyword}.",
            "faq": [{"question": f"What is {keyword}?", "answer": f"Learn about {keyword} and natural wellness."}],
            "schema": {"@type": "Article", "headline": keyword.title()},
            "internal_links": ["/products", "/blog"],
        }
