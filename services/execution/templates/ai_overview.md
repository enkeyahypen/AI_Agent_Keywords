# AI Overview Content Template

Use this structure for pages targeting Google AI Overviews / SGE extraction.

## Required blocks

1. **Direct answer** (40-60 words immediately after H1)
   - Answer the primary query in plain language.

2. **Key takeaways** (bulleted, 3-5 items)
   - Scannable facts with specifics (dosages only if cited).

3. **Step-by-step** (for how-to queries)
   - Numbered steps with `HowTo` schema.

4. **FAQ block** (minimum 3 Q&As)
   - Match People Also Ask phrasing.
   - Include `FAQPage` JSON-LD.

5. **Citations / sources**
   - Link to authoritative references (NIH, WHO, peer-reviewed where applicable).

6. **Disclaimer**
   - Auto-inject from `config/health_disclaimer.txt`.

## Schema bundle

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "Article", "headline": "...", "author": {"@type": "Organization", "name": "Herbs Magic"}},
    {"@type": "FAQPage", "mainEntity": []},
    {"@type": "HowTo", "name": "...", "step": []}
  ]
}
```
