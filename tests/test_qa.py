from services.execution.qa import run_qa_checks


def test_qa_passes_good_content():
    content = {
        "title": "Ashwagandha Benefits Guide",
        "meta_description": "Learn ashwagandha benefits for stress and wellness naturally.",
        "h1": "Ashwagandha Benefits",
        "body": " ".join(["ashwagandha"] * 50)
        + " This content is for informational purposes only and is not intended as medical advice. "
        + " ".join(["wellness"] * 200),
        "faq": [{"question": "What is ashwagandha?", "answer": "An adaptogenic herb."}],
        "schema": {"@type": "Article", "headline": "Ashwagandha"},
    }
    result = run_qa_checks(content, "ashwagandha benefits")
    assert result.checks.get("has_title")
    assert result.checks.get("has_schema")
