# Autonomous SEO Agent — Herbs Magic

Production-grade, 5-layer autonomous SEO agent that ingests signals from Google Search Console, GA4, Trends, social platforms, and competitors; scores and prioritizes keywords; applies strategy rules; publishes updates to your custom React site via Git-as-CMS; and closes the loop with monitoring, bandit experiments, and circuit breakers.

## Architecture

| Layer | Path | Responsibility |
|-------|------|----------------|
| 1 Ingestion | `services/ingestion/` | GSC, GA4, Trends, social, competitors, site crawl |
| 2 Analysis | `services/analysis/` | Clustering, intent, multi-objective scoring |
| 3 Strategy | `services/strategy/` | E-E-A-T gates, decay, cannibalization, content gap |
| 4 Execution | `services/execution/` | RAG content, QA, Git publisher, GSC indexing |
| 5 Monitoring | `services/monitoring/` | Feedback, bandit, ML retrain, circuit breaker |

## Quick start

### 1. Infrastructure

```bash
cp .env.example .env
docker compose up -d postgres redis
```

### 2. Python backend

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```

### 3. Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Open http://localhost:5173

### 4. Run pipeline

```bash
python scripts/run_agent.py full
```

Or via API: `POST http://localhost:8000/agent/run/full`

## Autonomy modes

| Mode | Behavior |
|------|----------|
| `observe` | Ingest + score only |
| `suggest` | Generate drafts, log to audit (default) |
| `auto_staging` | Open GitHub PRs to staging branch |
| `auto_prod` | Merge PRs when QA passes |

Set via dashboard or `POST /agent/autonomy/{mode}`.

## Configuration

Copy `.env.example` to `.env` and configure:

- **Google:** `GOOGLE_APPLICATION_CREDENTIALS`, `GSC_SITE_URL`, `GA4_PROPERTY_ID`
- **LLM:** `GEMINI_API_KEY` or `OPENAI_API_KEY`
- **SERP/Trends:** `SERPAPI_KEY`
- **Social:** `REDDIT_CLIENT_ID`, `X_BEARER_TOKEN`, `YOUTUBE_API_KEY`
- **Git:** `GITHUB_TOKEN`, `GITHUB_REPO` for automated PRs
- **Site:** `SITE_URL`, `SITE_REPO_PATH` for local Git publishing

Without API keys, the agent runs in **mock mode** with sample wellness keywords for development.

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/agent/status` | Agent state |
| POST | `/agent/pause` | Emergency stop |
| POST | `/agent/resume` | Resume agent |
| POST | `/agent/run/{job}` | Run ingestion, analysis, publish, or full |
| GET | `/keywords/backlog` | Scored keyword backlog |
| GET | `/changes` | Audit trail |
| GET | `/experiments` | Active meta A/B tests |

## React site integration

The `GitPublisher` writes to your site repo:

```
content/blog/{slug}.mdx
content/seo/{slug}.json
content/schema/{slug}.json
content/linking-graph.json
public/sitemap.xml
```

Point `SITE_REPO_PATH` at your React/Next.js repo root.

## Scheduled runs

```bash
python scripts/scheduler.py
```

- 02:00 daily — full pipeline
- 04:00 daily — post-metrics + bandit
- Sunday 03:00 — XGBoost retrain

## Safety

- E-E-A-T brand filter (`config/brand_ontology.json`)
- Health disclaimer auto-injected
- QA gates: readability, keyword density, word count, schema
- Circuit breaker: auto-pause if traffic drops >15% WoW

## Tests

```bash
pytest tests/ -v
```

## Project structure

```
AI_AGENT/
├── api/                 # FastAPI control plane
├── services/            # 5-layer agent services
├── orchestrator/        # Pipeline flows
├── shared/              # Config, models, DB, LLM
├── dashboard/           # React admin UI
├── config/              # Brand ontology, disclaimers
├── scripts/             # CLI + scheduler
├── infra/               # Docker, CI
└── tests/
```
