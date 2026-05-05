"""
数据访问层 - 数据库模型和仓储
"""
from datetime import datetime
from typing import Optional
import sqlalchemy as sa
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
import json


class Base(DeclarativeBase):
    pass


class ProductRow(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    sku: Mapped[str] = mapped_column(sa.String(100), unique=True, index=True)
    title: Mapped[str] = mapped_column(sa.String(500))
    description: Mapped[str] = mapped_column(sa.Text, default="")
    category: Mapped[str] = mapped_column(sa.String(200), default="")
    brand: Mapped[str] = mapped_column(sa.String(200), default="")
    images_json: Mapped[str] = mapped_column(sa.Text, default="[]")
    attributes_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    source_language: Mapped[str] = mapped_column(sa.String(10), default="zh")
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ContentRow(Base):
    __tablename__ = "contents"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    product_id: Mapped[str] = mapped_column(sa.String(36), sa.ForeignKey("products.id"), index=True)
    market: Mapped[str] = mapped_column(sa.String(10), index=True)
    language: Mapped[str] = mapped_column(sa.String(10))
    content_type: Mapped[str] = mapped_column(sa.String(50))  # title, description, ad_copy, seo
    content: Mapped[str] = mapped_column(sa.Text)
    quality_score: Mapped[float] = mapped_column(sa.Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)


class PricingRow(Base):
    __tablename__ = "pricings"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    product_id: Mapped[str] = mapped_column(sa.String(36), sa.ForeignKey("products.id"), index=True)
    market: Mapped[str] = mapped_column(sa.String(10), index=True)
    currency: Mapped[str] = mapped_column(sa.String(10))
    base_price: Mapped[float] = mapped_column(sa.Float)
    current_price: Mapped[float] = mapped_column(sa.Float)
    min_price: Mapped[float] = mapped_column(sa.Float, default=0.0)
    max_price: Mapped[float] = mapped_column(sa.Float, default=0.0)
    strategy: Mapped[str] = mapped_column(sa.String(50), default="competitive")
    competitor_avg: Mapped[float] = mapped_column(sa.Float, default=0.0)
    last_adjusted: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)
    active: Mapped[bool] = mapped_column(sa.Boolean, default=True)


class CustomerRow(Base):
    __tablename__ = "customers"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    market: Mapped[str] = mapped_column(sa.String(10), index=True)
    email: Mapped[str] = mapped_column(sa.String(255), index=True)
    segment: Mapped[str] = mapped_column(sa.String(100), default="")
    tags_json: Mapped[str] = mapped_column(sa.Text, default="[]")
    lifetime_value: Mapped[float] = mapped_column(sa.Float, default=0.0)
    churn_risk: Mapped[float] = mapped_column(sa.Float, default=0.0)
    last_active: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)


class CampaignRow(Base):
    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    name: Mapped[str] = mapped_column(sa.String(300))
    campaign_type: Mapped[str] = mapped_column(sa.String(50))
    market: Mapped[str] = mapped_column(sa.String(10), index=True)
    target_segment: Mapped[str] = mapped_column(sa.String(100), default="")
    budget: Mapped[float] = mapped_column(sa.Float, default=0.0)
    spent: Mapped[float] = mapped_column(sa.Float, default=0.0)
    status: Mapped[str] = mapped_column(sa.String(20), default="draft")
    content_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    metrics_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    start_date: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)


class TaskRow(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    name: Mapped[str] = mapped_column(sa.String(300))
    agent_type: Mapped[str] = mapped_column(sa.String(50), index=True)
    status: Mapped[str] = mapped_column(sa.String(20), default="pending", index=True)
    priority: Mapped[int] = mapped_column(sa.Integer, default=5)
    input_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    output_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    error: Mapped[Optional[str]] = mapped_column(sa.Text, nullable=True)
    parent_task_id: Mapped[Optional[str]] = mapped_column(sa.String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)


class MarketDataRow(Base):
    __tablename__ = "market_data"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    market: Mapped[str] = mapped_column(sa.String(10), index=True)
    category: Mapped[str] = mapped_column(sa.String(200), index=True)
    data_json: Mapped[str] = mapped_column(sa.Text)
    collected_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)


class AnalyticsRow(Base):
    __tablename__ = "analytics"

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    report_type: Mapped[str] = mapped_column(sa.String(50), index=True)
    period_start: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    period_end: Mapped[Optional[datetime]] = mapped_column(sa.DateTime, nullable=True)
    metrics_json: Mapped[str] = mapped_column(sa.Text, default="{}")
    insights_json: Mapped[str] = mapped_column(sa.Text, default="[]")
    generated_at: Mapped[datetime] = mapped_column(sa.DateTime, default=datetime.utcnow)


# ============ 数据库引擎 ============

class Database:
    """异步数据库管理器"""

    def __init__(self, url: str):
        self.engine = create_async_engine(url, echo=False)
        self.session_factory = async_sessionmaker(self.engine, expire_on_commit=False)

    async def init(self):
        """创建所有表"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def close(self):
        await self.engine.dispose()

    def session(self) -> AsyncSession:
        return self.session_factory()
