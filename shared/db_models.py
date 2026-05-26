from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import Base


class RawSignal(Base):
    __tablename__ = "raw_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(64), index=True)
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Keyword(Base):
    __tablename__ = "keywords"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    keyword: Mapped[str] = mapped_column(String(512), unique=True, index=True)
    cluster_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    intent: Mapped[str] = mapped_column(String(32), default="informational")
    composite_score: Mapped[float] = mapped_column(Float, default=0.0)
    search_momentum: Mapped[float] = mapped_column(Float, default=0.0)
    social_velocity: Mapped[float] = mapped_column(Float, default=0.0)
    competitor_gap: Mapped[float] = mapped_column(Float, default=0.0)
    business_fit: Mapped[float] = mapped_column(Float, default=0.0)
    conversion_proxy: Mapped[float] = mapped_column(Float, default=0.0)
    difficulty: Mapped[float] = mapped_column(Float, default=0.0)
    seasonality_risk: Mapped[float] = mapped_column(Float, default=0.0)
    recommended_action: Mapped[str] = mapped_column(String(32), default="ignore")
    explanation: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Page(Base):
    __tablename__ = "pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(String(2048), unique=True, index=True)
    title: Mapped[str | None] = mapped_column(String(512), nullable=True)
    meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    h1: Mapped[str | None] = mapped_column(String(512), nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, default=0)
    schema_types: Mapped[list] = mapped_column(JSON, default=list)
    cwv_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_crawled: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class GSCMetric(Base):
    __tablename__ = "gsc_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    query: Mapped[str] = mapped_column(String(512), index=True)
    page: Mapped[str] = mapped_column(String(2048), index=True)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    ctr: Mapped[float] = mapped_column(Float, default=0.0)
    position: Mapped[float] = mapped_column(Float, default=0.0)
    date: Mapped[str] = mapped_column(String(10), index=True)


class GA4Metric(Base):
    __tablename__ = "ga4_metrics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    page_path: Mapped[str] = mapped_column(String(2048, index=True))
    sessions: Mapped[int] = mapped_column(Integer, default=0)
    engaged_sessions: Mapped[int] = mapped_column(Integer, default=0)
    conversions: Mapped[float] = mapped_column(Float, default=0.0)
    bounce_rate: Mapped[float] = mapped_column(Float, default=0.0)
    date: Mapped[str] = mapped_column(String(10), index=True)


class CompetitorPage(Base):
    __tablename__ = "competitor_pages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    domain: Mapped[str] = mapped_column(String(256), index=True)
    url: Mapped[str] = mapped_column(String(2048))
    title: Mapped[str | None] = mapped_column(String(512), nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SocialMention(Base):
    __tablename__ = "social_mentions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    platform: Mapped[str] = mapped_column(String(32), index=True)
    keyword: Mapped[str] = mapped_column(String(512), index=True)
    engagement_score: Mapped[float] = mapped_column(Float, default=0.0)
    metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ChangeLog(Base):
    __tablename__ = "change_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    change_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    action: Mapped[str] = mapped_column(String(64))
    urls: Mapped[list] = mapped_column(JSON, default=list)
    diff_hash: Mapped[str] = mapped_column(String(64))
    pre_metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    post_metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    pr_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Experiment(Base):
    __tablename__ = "experiments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    page_url: Mapped[str] = mapped_column(String(2048, index=True))
    variant_a: Mapped[dict] = mapped_column(JSON)
    variant_b: Mapped[dict] = mapped_column(JSON)
    winner: Mapped[str | None] = mapped_column(String(1), nullable=True)
    impressions_a: Mapped[int] = mapped_column(Integer, default=0)
    impressions_b: Mapped[int] = mapped_column(Integer, default=0)
    clicks_a: Mapped[int] = mapped_column(Integer, default=0)
    clicks_b: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AgentState(Base):
    __tablename__ = "agent_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(64), unique=True)
    value: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
