import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from shared.config import get_settings

logger = logging.getLogger(__name__)


class SitePublisher:
    def publish(self, keyword: str, content: dict, action: str, auto_merge: bool = False) -> dict:
        raise NotImplementedError


class GitPublisher(SitePublisher):
    def publish(self, keyword: str, content: dict, action: str, auto_merge: bool = False) -> dict:
        settings = get_settings()
        slug = content.get("slug", re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-"))

        if settings.github_token and settings.github_repo:
            return self._publish_via_github(keyword, content, slug, action, auto_merge)

        return self._publish_local(keyword, content, slug, action)


    def _publish_local(self, keyword: str, content: dict, slug: str, action: str) -> dict:
        settings = get_settings()
        repo_path = Path(settings.site_repo_path)
        if not repo_path.is_absolute():
            repo_path = settings.project_root / repo_path

        content_dir = repo_path / "content" / "blog"
        content_dir.mkdir(parents=True, exist_ok=True)

        mdx_path = content_dir / f"{slug}.mdx"
        seo_path = repo_path / "content" / "seo" / f"{slug}.json"
        seo_path.parent.mkdir(parents=True, exist_ok=True)
        schema_path = repo_path / "content" / "schema" / f"{slug}.json"
        schema_path.parent.mkdir(parents=True, exist_ok=True)

        mdx_content = self._build_mdx(content, keyword)
        mdx_path.write_text(mdx_content, encoding="utf-8")

        seo_data = {
            "title": content.get("title"),
            "description": content.get("meta_description"),
            "canonical": f"{settings.site_url}/blog/{slug}",
        }
        seo_path.write_text(json.dumps(seo_data, indent=2), encoding="utf-8")

        schema = content.get("schema", {})
        schema["@context"] = "https://schema.org"
        schema_path.write_text(json.dumps(schema, indent=2), encoding="utf-8")

        self._update_linking_graph(repo_path, slug, content.get("internal_links", []))
        self._update_sitemap(repo_path, slug)

        url = f"{settings.site_url}/blog/{slug}"
        return {"urls": [url], "local_path": str(mdx_path), "pr_url": None}


    def _publish_via_github(self, keyword: str, content: dict, slug: str, action: str, auto_merge: bool) -> dict:
        from github import Github

        settings = get_settings()
        g = Github(settings.github_token)
        repo = g.get_repo(settings.github_repo)

        branch_name = f"seo-agent/{slug}-{action}"
        base = repo.get_branch(settings.github_staging_branch if not auto_merge else settings.github_default_branch)
        ref = repo.create_git_ref(f"refs/heads/{branch_name}", base.commit.sha)

        files_to_update = self._prepare_files(content, slug, keyword)
        for path, file_content in files_to_update.items():
            try:
                existing = repo.get_contents(path, ref=branch_name)
                repo.update_file(path, f"SEO: update {slug}", file_content, existing.sha, branch=branch_name)
            except Exception:
                repo.create_file(path, f"SEO: add {slug}", file_content, branch=branch_name)

        pr = repo.create_pull(
            title=f"[SEO Agent] {action}: {keyword}",
            body=f"Automated SEO update for keyword: {keyword}\n\nAction: {action}",
            head=branch_name,
            base=settings.github_staging_branch,
        )

        if auto_merge and pr.mergeable:
            pr.merge(merge_method="squash")

        url = f"{settings.site_url}/blog/{slug}"
        return {"urls": [url], "pr_url": pr.html_url}


    def _prepare_files(self, content: dict, slug: str, keyword: str) -> dict[str, str]:
        settings = get_settings()
        return {
            f"content/blog/{slug}.mdx": self._build_mdx(content, keyword),
            f"content/seo/{slug}.json": json.dumps(
                {
                    "title": content.get("title"),
                    "description": content.get("meta_description"),
                    "canonical": f"{settings.site_url}/blog/{slug}",
                },
                indent=2,
            ),
            f"content/schema/{slug}.json": json.dumps(
                {**content.get("schema", {}), "@context": "https://schema.org"},
                indent=2,
            ),
        }


    def _build_mdx(self, content: dict, keyword: str) -> str:
        faq_section = ""
        for item in content.get("faq", []):
            faq_section += f"\n### {item.get('question', '')}\n\n{item.get('answer', '')}\n"

        return f"""---
title: "{content.get('title', keyword)}"
description: "{content.get('meta_description', '')}"
date: "{__import__('datetime').datetime.utcnow().date().isoformat()}"
keywords: ["{keyword}"]
aiOverviewReady: true
---

# {content.get('h1', keyword)}

{content.get('body', '')}

## Frequently Asked Questions
{faq_section}
"""


    def _update_linking_graph(self, repo_path: Path, slug: str, links: list[str]) -> None:
        graph_path = repo_path / "content" / "linking-graph.json"
        graph: dict = {}
        if graph_path.exists():
            graph = json.loads(graph_path.read_text(encoding="utf-8"))
        graph[f"/blog/{slug}"] = links
        graph_path.parent.mkdir(parents=True, exist_ok=True)
        graph_path.write_text(json.dumps(graph, indent=2), encoding="utf-8")


    def _update_sitemap(self, repo_path: Path, slug: str) -> None:
        settings = get_settings()
        sitemap_path = repo_path / "public" / "sitemap.xml"
        if not sitemap_path.exists():
            sitemap_path.parent.mkdir(parents=True, exist_ok=True)
            entries = []
        else:
            text = sitemap_path.read_text(encoding="utf-8")
            entries = re.findall(r"<loc>(.*?)</loc>", text)

        new_url = f"{settings.site_url}/blog/{slug}"
        if new_url not in entries:
            entries.append(new_url)

        urls_xml = "\n".join(f"  <url><loc>{u}</loc></url>" for u in entries)
        sitemap_path.write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>',
            encoding="utf-8",
        )
