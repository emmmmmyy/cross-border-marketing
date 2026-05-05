"""
核心数据模型 - 所有Agent共享的数据结构
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Optional
import uuid
import json


# ============ 枚举类型 ============

class AgentType(str, Enum):
    COORDINATOR = "coordinator"
    MARKET_RESEARCH = "market_research"
    CONTENT_GENERATOR = "content_generator"
    PRICING_STRATEGY = "pricing_strategy"
    CUSTOMER_SEGMENT = "customer_segment"
    CAMPAIGN_MANAGER = "campaign_manager"
    ANALYTICS = "analytics"


class TaskStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(int, Enum):
    LOW = 1
    NORMAL = 5
    HIGH = 8
    CRITICAL = 10


class MessageKind(str, Enum):
    REQUEST = "request"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    HEARTBEAT = "heartbeat"
    ERROR = "error"
    DELEGATION = "delegation"


# ============ 消息协议 ============

@dataclass
class AgentMessage:
    """Agent间通信消息"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: AgentType = AgentType.COORDINATOR
    receiver: AgentType = AgentType.COORDINATOR
    kind: MessageKind = MessageKind.REQUEST
    task_id: Optional[str] = None
    payload: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    reply_to: Optional[str] = None
    ttl: int = 300  # 秒

    def to_dict(self) -> dict:
        d = asdict(self)
        d["timestamp"] = self.timestamp.isoformat()
        d["sender"] = self.sender.value
        d["receiver"] = self.receiver.value
        d["kind"] = self.kind.value
        return d

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict) -> "AgentMessage":
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        data["sender"] = AgentType(data["sender"])
        data["receiver"] = AgentType(data["receiver"])
        data["kind"] = MessageKind(data["kind"])
        return cls(**data)


# ============ 任务定义 ============

@dataclass
class Task:
    """任务定义"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    agent_type: AgentType = AgentType.COORDINATOR
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.NORMAL
    input_data: dict = field(default_factory=dict)
    output_data: dict = field(default_factory=dict)
    error: Optional[str] = None
    parent_task_id: Optional[str] = None
    subtasks: list = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["created_at"] = self.created_at.isoformat()
        d["started_at"] = self.started_at.isoformat() if self.started_at else None
        d["completed_at"] = self.completed_at.isoformat() if self.completed_at else None
        d["status"] = self.status.value
        d["priority"] = self.priority.value
        d["agent_type"] = self.agent_type.value
        return d


# ============ 业务数据模型 ============

@dataclass
class Product:
    """商品信息"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sku: str = ""
    title: str = ""
    description: str = ""
    category: str = ""
    brand: str = ""
    images: list = field(default_factory=list)
    attributes: dict = field(default_factory=dict)
    source_language: str = "zh"
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MarketData:
    """市场数据"""
    market: str = ""  # US, UK, DE, etc.
    category: str = ""
    avg_price: float = 0.0
    price_range: tuple = (0.0, 0.0)
    demand_score: float = 0.0  # 0-100
    competition_level: str = "medium"  # low, medium, high
    trending_keywords: list = field(default_factory=list)
    top_competitors: list = field(default_factory=list)
    seasonality: dict = field(default_factory=dict)
    collected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CustomerProfile:
    """客户画像"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    market: str = ""
    segment: str = ""  # price_sensitive, quality_seeker, trend_follower, etc.
    tags: list = field(default_factory=list)
    purchase_history: list = field(default_factory=list)
    preferences: dict = field(default_factory=dict)
    lifetime_value: float = 0.0
    churn_risk: float = 0.0  # 0-1
    last_active: Optional[datetime] = None


@dataclass
class PricingRule:
    """定价规则"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    market: str = ""
    base_price: float = 0.0
    currency: str = "USD"
    min_price: float = 0.0
    max_price: float = 0.0
    strategy: str = "competitive"  # competitive, premium, penetration, psychological
    markup_percent: float = 0.0
    competitor_factor: float = 0.5  # 竞品价格影响权重
    demand_factor: float = 0.3     # 需求弹性权重
    active: bool = True


@dataclass
class Campaign:
    """营销活动"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    type: str = ""  # email, social, ppc, influencer
    market: str = ""
    target_segment: str = ""
    budget: float = 0.0
    spent: float = 0.0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: str = "draft"  # draft, active, paused, completed
    content: dict = field(default_factory=dict)
    metrics: dict = field(default_factory=dict)
    ab_variants: list = field(default_factory=list)


@dataclass
class AnalyticsReport:
    """分析报告"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    report_type: str = ""  # daily, weekly, campaign, product
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    metrics: dict = field(default_factory=dict)
    insights: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.utcnow)


# ============ 工作流定义 ============

@dataclass
class WorkflowStep:
    """工作流步骤"""
    agent_type: AgentType
    task_name: str
    input_mapping: dict = field(default_factory=dict)
    output_key: str = ""
    condition: Optional[str] = None  # 条件执行


@dataclass
class Workflow:
    """营销工作流"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    steps: list = field(default_factory=list)  # List[WorkflowStep]
    context: dict = field(default_factory=dict)
    current_step: int = 0
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.utcnow)
