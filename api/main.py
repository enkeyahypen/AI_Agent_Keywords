from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from api.routes import agent, changes, experiments, keywords
from shared.config import AutonomyMode, get_settings
from shared.database import get_db, init_db
from shared.db_models import AgentState

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Autonomous SEO Agent",
    description="Control plane for Herbs Magic autonomous SEO",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agent.router, prefix="/agent", tags=["agent"])
app.include_router(keywords.router, prefix="/keywords", tags=["keywords"])
app.include_router(changes.router, prefix="/changes", tags=["changes"])
app.include_router(experiments.router, prefix="/experiments", tags=["experiments"])


@app.get("/health")
def health():
    return {"status": "ok", "autonomy_mode": settings.autonomy_mode.value}


def _get_agent_paused(db: Session) -> bool:
    row = db.query(AgentState).filter(AgentState.key == "paused").first()
    if row:
        return row.value.lower() == "true"
    return settings.agent_paused


@app.get("/agent/status")
def agent_status(db: Session = Depends(get_db)):
    from services.monitoring.status import get_agent_status

    return get_agent_status(db)


@app.post("/agent/pause")
def pause_agent(db: Session = Depends(get_db)):
    row = db.query(AgentState).filter(AgentState.key == "paused").first()
    if row:
        row.value = "true"
    else:
        db.add(AgentState(key="paused", value="true"))
    db.commit()
    return {"paused": True}


@app.post("/agent/resume")
def resume_agent(db: Session = Depends(get_db)):
    row = db.query(AgentState).filter(AgentState.key == "paused").first()
    if row:
        row.value = "false"
    else:
        db.add(AgentState(key="paused", value="false"))
    db.commit()
    return {"paused": False}


@app.post("/agent/autonomy/{mode}")
def set_autonomy(mode: str, db: Session = Depends(get_db)):
    try:
        AutonomyMode(mode)
    except ValueError:
        raise HTTPException(400, f"Invalid mode. Use: {[m.value for m in AutonomyMode]}")
    row = db.query(AgentState).filter(AgentState.key == "autonomy_mode").first()
    if row:
        row.value = mode
    else:
        db.add(AgentState(key="autonomy_mode", value=mode))
    db.commit()
    return {"autonomy_mode": mode}
