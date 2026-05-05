"""
跨境电商多Agent自动化营销系统 - 系统编排器
连接所有Agent，管理生命周期，提供统一的任务执行接口
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional

from core.models import AgentType, AgentMessage, MessageKind
from core.message_bus import MessageBus, InMemoryMessageBus
from core.database import Database
from agents.coordinator import CoordinatorAgent
from agents.market_research import MarketResearchAgent
from agents.content_generator import ContentGeneratorAgent
from agents.pricing_strategy import PricingStrategyAgent
from agents.customer_segment import CustomerSegmentAgent
from agents.campaign_manager import CampaignManagerAgent
from agents.analytics import AnalyticsAgent

logger = logging.getLogger(__name__)


class MarketingSystem:
    """营销系统编排器"""

    def __init__(self, redis_url: Optional[str] = None, db_url: Optional[str] = None):
        # 消息总线
        if redis_url:
            self.bus = MessageBus(redis_url)
        else:
            self.bus = InMemoryMessageBus()

        # 数据库
        self.db = Database(db_url) if db_url else None

        # Agent 实例
        self.agents: dict[AgentType, object] = {}
        self._initialized = False

    async def initialize(self):
        """初始化系统"""
        if self._initialized:
            return

        logger.info("🚀 初始化跨境电商营销系统...")

        # 连接消息总线
        await self.bus.connect()

        # 初始化数据库
        if self.db:
            await self.db.init()
            logger.info("✅ 数据库已初始化")

        # 创建所有 Agent
        self.agents = {
            AgentType.COORDINATOR: CoordinatorAgent(self.bus),
            AgentType.MARKET_RESEARCH: MarketResearchAgent(self.bus),
            AgentType.CONTENT_GENERATOR: ContentGeneratorAgent(self.bus),
            AgentType.PRICING_STRATEGY: PricingStrategyAgent(self.bus),
            AgentType.CUSTOMER_SEGMENT: CustomerSegmentAgent(self.bus),
            AgentType.CAMPAIGN_MANAGER: CampaignManagerAgent(self.bus),
            AgentType.ANALYTICS: AnalyticsAgent(self.bus),
        }

        # 启动所有 Agent
        for agent_type, agent in self.agents.items():
            await agent.start()

        self._initialized = True
        logger.info("✅ 系统初始化完成 | 7 个 Agent 已就绪")

    async def shutdown(self):
        """关闭系统"""
        logger.info("🛑 正在关闭系统...")
        for agent in self.agents.values():
            await agent.stop()
        await self.bus.disconnect()
        if self.db:
            await self.db.close()
        logger.info("✅ 系统已关闭")

    async def execute_task(self, task_name: str, payload: dict) -> dict:
        """执行任务 - 通过 Coordinator 编排"""
        if not self._initialized:
            await self.initialize()

        coordinator = self.agents.get(AgentType.COORDINATOR)
        if not coordinator:
            return {"error": "Coordinator not available"}

        payload["task"] = task_name
        try:
            result = await coordinator.execute(payload)
            return {
                "status": "success",
                "task": task_name,
                "result": result,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"任务执行失败: {task_name} - {e}")
            return {
                "status": "error",
                "task": task_name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }

    async def get_agent_status(self) -> dict:
        """获取所有 Agent 状态"""
        statuses = {}
        for agent_type, agent in self.agents.items():
            try:
                statuses[agent_type.value] = await agent.report_status()
            except Exception as e:
                statuses[agent_type.value] = {"error": str(e)}
        return {
            "system_status": "running" if self._initialized else "not_initialized",
            "agents": statuses,
            "timestamp": datetime.utcnow().isoformat()
        }

    async def direct_execute(self, agent_type: AgentType, task: str, payload: dict) -> dict:
        """直接执行特定 Agent 的任务（绕过 Coordinator）"""
        agent = self.agents.get(agent_type)
        if not agent:
            return {"error": f"Agent {agent_type.value} not found"}

        payload["task"] = task
        try:
            result = await agent.execute(payload)
            return {"status": "success", "result": result}
        except Exception as e:
            return {"status": "error", "error": str(e)}
