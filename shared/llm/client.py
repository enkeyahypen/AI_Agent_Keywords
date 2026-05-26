from shared.config import get_settings


def generate_text(prompt: str, system: str = "") -> str:
    settings = get_settings()
    if settings.gemini_api_key:
        return _generate_gemini(prompt, system, settings.gemini_api_key)
    if settings.openai_api_key:
        return _generate_openai(prompt, system, settings.openai_api_key)
    return _mock_response(prompt)


def _generate_gemini(prompt: str, system: str, api_key: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    full = f"{system}\n\n{prompt}" if system else prompt
    response = model.generate_content(full)
    return response.text or ""


def _generate_openai(prompt: str, system: str, api_key: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = client.chat.completions.create(model="gpt-4o-mini", messages=messages)
    return response.choices[0].message.content or ""


def _mock_response(prompt: str) -> str:
    import re

    kw_match = re.search(r'keyword:\s*"([^"]+)"', prompt, re.I)
    keyword = kw_match.group(1) if kw_match else "herbal wellness"
    slug = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")
    body = (
        f"# {keyword.title()}\n\n"
        f"{keyword.title()} is a growing topic in natural wellness. Herbs Magic explores evidence-informed "
        f"perspectives on {keyword}, focusing on quality sourcing and transparent education.\n\n"
        + " ".join([f"Wellness insight paragraph {i} about herbs and holistic routines." for i in range(1, 25)])
        + "\n\nThis content is for informational purposes only and is not intended as medical advice. "
        "Consult a qualified healthcare professional before using supplements.\n"
    )
    import json

    return json.dumps(
        {
            "title": f"{keyword.title()[:50]} | Herbs Magic",
            "meta_description": f"Learn about {keyword} with Herbs Magic — natural wellness guides and herbal education."[:155],
            "h1": keyword.title(),
            "slug": slug,
            "body": body,
            "faq": [
                {"question": f"What is {keyword}?", "answer": f"{keyword.title()} relates to herbal wellness practices."},
                {"question": f"Is {keyword} safe?", "answer": "Speak with a healthcare provider for personalized guidance."},
            ],
            "schema": {"@type": "Article", "headline": keyword.title()},
            "internal_links": ["/products", "/blog"],
        }
    )
