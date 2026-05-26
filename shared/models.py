from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class SearchIntent(str, Enum):
    INFORMATIONAL = "informational"
    COMMERCIAL = "commercial"
    TRANSACTIONAL = "transactional"
    NAVIGATIONAL = "navigational"


class RecommendedAction(str, Enum):
    NEW_PAGE = "new_page"
    REFRESH = "refresh"
    META_REWRITE = "meta_rewrite"
    INTERNAL_LINKS = "internal_links"
    SCHEMA_ADD = "schema_add"
    IGNORE = "ignore"


class KeywordCandidate(BaseModel):
    keyword: str
    source: str
    raw_score: float = 0.0
    metadata: dict[str, Any] = Field(default_factory=dict)


class ScoredKeyword(BaseModel):
    keyword: str
    cluster_id: str | None = None
    intent: SearchIntent = SearchIntent.INFORMATIONAL
    composite_score: float
    search_momentum: float = 0.0
    social_velocity: float = 0.0
    competitor_gap: float = 0.0
    business_fit: float = 0.0
    conversion_proxy: float = 0.0
    difficulty: float = 0.0
    seasonality_risk: float = 0.0
    recommended_action: RecommendedAction = RecommendedAction.IGNORE
    explanation: str = ""


class AgentStatus(BaseModel):
    paused: bool
    autonomy_mode: str
    last_ingestion: datetime | None = None
    last_analysis: datetime | None = None
    last_publish: datetime | None = None
    queue_depth: int = 0
    pending_prs: int = 0


class ChangeRecord(BaseModel):
    change_id: str
    action: str
    urls: list[str]
    diff_hash: str
    pre_metrics: dict[str, Any] = Field(default_factory=dict)
    post_metrics: dict[str, Any] = Field(default_factory=dict)
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class QAResult(BaseModel):
    passed: bool
    checks: dict[str, bool] = Field(default_factory=dict)
    messages: list[str] = Field(default_factory=list)
