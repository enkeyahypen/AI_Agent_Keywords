#!/usr/bin/env python3
"""One-command prototype demo: init DB + full pipeline + print results."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared.database import init_db, get_session_factory
from orchestrator.flows import run_full_pipeline


def main():
    print("=" * 60)
    print("  Autonomous SEO Agent — Prototype Quickstart")
    print("=" * 60)

    db_path = ROOT / "seo_agent.db"
    if db_path.exists():
        db_path.unlink()
        print("[1/4] Cleared old database")
    else:
        print("[1/4] Fresh database")

    init_db()
    print("[2/4] Database initialized")

    print("[3/4] Running full pipeline (ingest → analyze → publish)...")
    result = run_full_pipeline()
    print(json.dumps(result, indent=2, default=str))

    db = get_session_factory()()
    from shared.db_models import Keyword, ChangeLog, Page

    kw_count = db.query(Keyword).count()
    changes = db.query(ChangeLog).count()
    pages = db.query(Page).count()
    top = db.query(Keyword).order_by(Keyword.composite_score.desc()).limit(5).all()
    db.close()

    demo = ROOT / "demo-site" / "content" / "blog"
    mdx_files = list(demo.glob("*.mdx")) if demo.exists() else []

    print("\n[4/4] Results")
    print(f"  Keywords scored: {kw_count}")
    print(f"  Site pages crawled: {pages}")
    print(f"  Changes logged: {changes}")
    print(f"  MDX drafts written: {len(mdx_files)}")
    if top:
        print("\n  Top keywords:")
        for k in top:
            print(f"    - {k.keyword} ({k.composite_score}) → {k.recommended_action}")
    if mdx_files:
        print(f"\n  Demo content: {mdx_files[0]}")

    print("\n" + "=" * 60)
    print("  Next: uvicorn api.main:app --reload --port 8000")
    print("  Dashboard: cd dashboard && npm install && npm run dev")
    print("=" * 60)


if __name__ == "__main__":
    main()
