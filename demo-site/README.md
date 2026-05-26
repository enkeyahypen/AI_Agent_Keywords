# Demo site (Git-as-CMS target)

The SEO agent writes content here during prototype runs:

- `content/blog/*.mdx` — page content
- `content/seo/*.json` — title & meta
- `content/schema/*.json` — JSON-LD
- `content/linking-graph.json` — internal links
- `public/sitemap.xml` — auto-updated sitemap

Point your real React repo via `SITE_REPO_PATH` in `.env` when ready.
