"""
🎯 Coordinator Agent - 任务编排 & 决策中枢
负责：接收用户指令 → 分解任务 → 分发给专业Agent → 聚合结果
"""
import asyncio
import logging
from datetime import datetime
from typing import Optional

from core.base_agent import BaseAgent
from core.models import (
    AgentType, AgentMessage, MessageKind,
    Task, TaskStatus, TaskPriority, Workflow, WorkflowStep
)
from core.message_bus import MessageBus

logger = logging.getLogger(__name__)


class CoordinatorAgent(BaseAgent):
    """协调者Agent - 系统的中央调度器"""

    def __init__(self, bus: MessageBus):
        super().__init__(AgentType.COORDINATOR, bus)
        self._workflows: dict[str, Workflow] = {}
        self._task_results: dict[str, dict] = {}

    @property
    def capabilities(self) -> list[str]:
        return [
            "task_decomposition",
            "agent_orchestration",
            "workflow_management",
            "conflict_resolution",
            "result_aggregation"
        ]

    async def execute(self, payload: dict) -> dict:
        """处理用户指令"""
        action = payload.get("task", "unknown")

        handlers = {
            "launch_product": self._launch_product_workflow,
            "optimize_pricing": self._optimize_pricing,
            "create_campaign": self._create_campaign,
            "analyze_market": self._analyze_market,
            "generate_report": self._generate_report,
            "full_marketing": self._full_marketing_workflow,
        }

        handler = handlers.get(action, self._generic_task)
        return await handler(payload)

    # ============ 预定义工作流 ============

    async def _launch_product_workflow(self, payload: dict) -> dict:
        """商品上架全流程：市场调研 → 内容生成 → 定价 → 营销"""
        product = payload.get("product", {})
        markets = payload.get("markets", ["US"])
        results = {"workflow": "launch_product", "steps": [], "product": product}

        for market in markets:
            logger.info(f"🚀 启动商品上架流程: {product.get('title', '?')} → {market}")

            # Step 1: 市场调研
            market_result = await self.delegate(
                AgentType.MARKET_RESEARCH,
                "analyze_market",
                {"category": product.get("category", ""), "market": market}
            )
            market_data = self._extract_result(market_result)
            results["steps"].append({"step": "market_research", "market": market, "data": market_data})

            # Step 2: 生成多语言内容
            content_result = await self.delegate(
                AgentType.CONTENT_GENERATOR,
                "generate_listing",
                {"product": product, "market": market, "market_data": market_data}
            )
            content_data = self._extract_result(content_result)
            results["steps"].append({"step": "content_generation", "market": market, "data": content_data})

            # Step 3: 定价策略
            pricing_result = await self.delegate(
                AgentType.PRICING_STRATEGY,
                "calculate_price",
                {"product": product, "market": market, "market_data": market_data}
            )
            pricing_data = self._extract_result(pricing_result)
            results["steps"].append({"step": "pricing", "market": market, "data": pricing_data})

            # Step 4: 创建营销活动
            campaign_result = await self.delegate(
                AgentType.CAMPAIGN_MANAGER,
                "create_launch_campaign",
                {
                    "product": product,
                    "market": market,
                    "content": content_data,
                    "pricing": pricing_data
                }
            )
            campaign_data = self._extract_result(campaign_result)
            results["steps"].append({"step": "campaign", "market": market, "data": campaign_data})

        results["status"] = "completed"
        results["summary"] = f"商品 {product.get('title', '')} 已在 {len(markets)} 个市场上架"
        return results

    async def _full_marketing_workflow(self, payload: dict) -> dict:
        """完整营销闭环：分析 → 策略 → 执行 → 监控"""
        results = {"workflow": "full_marketing", "steps": []}

        # Step 1: 市场全景分析
        analysis = await self.delegate(
            AgentType.MARKET_RESEARCH,
            "full_analysis",
            payload
        )
        analysis_data = self._extract_result(analysis)
        results["steps"].append({"step": "analysis", "data": analysis_data})

        # Step 2: 客户分群
        segmentation = await self.delegate(
            AgentType.CUSTOMER_SEGMENT,
            "segment_customers",
            {"market": payload.get("market", "US"), "analysis": analysis_data}
        )
        segment_data = self._extract_result(segmentation)
        results["steps"].append({"step": "segmentation", "data": segment_data})

        # Step 3: 制定策略 (并行执行定价和内容)
        pricing_task = self.delegate(
            AgentType.PRICING_STRATEGY,
            "optimize_portfolio",
            {"market": payload.get("market", "US"), "analysis": analysis_data}
        )
        content_task = self.delegate(
            AgentType.CONTENT_GENERATOR,
            "generate_campaign_content",
            {"market": payload.get("market", "US"), "segments": segment_data}
        )

        pricing_data, content_data = await asyncio.gather(
            pricing_task, content_task
        )
        results["steps"].append({"step": "pricing_optimization", "data": self._extract_result(pricing_data)})
        results["steps"].append({"step": "content_creation", "data": self._extract_result(content_data)})

        # Step 4: 执行营销活动
        campaign = await self.delegate(
            AgentType.CAMPAIGN_MANAGER,
            "execute_campaign",
            {
                "pricing": self._extract_result(pricing_data),
                "content": self._extract_result(content_data),
                "segments": segment_data,
                "market": payload.get("market", "US")
            }
        )
        results["steps"].append({"step": "campaign_execution", "data": self._extract_result(campaign)})

        # Step 5: 效果分析
        analytics = await self.delegate(
            AgentType.ANALYTICS,
            "generate_report",
            {"campaign": self._extract_result(campaign), "period": "weekly"}
        )
        results["steps"].append({"step": "analytics", "data": self._extract_result(analytics)})

        results["status"] = "completed"
        return results

    async def _optimize_pricing(self, payload: dict) -> dict:
        """定价优化流程"""
        result = await self.delegate(AgentType.PRICING_STRATEGY, "optimize_prices", payload)
        return {"workflow": "pricing_optimization", "result": self._extract_result(result)}

    async def _create_campaign(self, payload: dict) -> dict:
        """创建营销活动"""
        result = await self.delegate(AgentType.CAMPAIGN_MANAGER, "create_campaign", payload)
        return {"workflow": "campaign_creation", "result": self._extract_result(result)}

    async def _analyze_market(self, payload: dict) -> dict:
        """市场分析"""
        result = await self.delegate(AgentType.MARKET_RESEARCH, "analyze_market", payload)
        return {"workflow": "market_analysis", "result": self._extract_result(result)}

    async def _generate_report(self, payload: dict) -> dict:
        """生成报告"""
        result = await self.delegate(AgentType.ANALYTICS, "generate_report", payload)
        return {"workflow": "report_generation", "result": self._extract_result(result)}

    async def _generic_task(self, payload: dict) -> dict:
        """通用任务处理"""
        target_agent = payload.get("target_agent")
        if target_agent:
            try:
                agent_type = AgentType(target_agent)
                result = await self.delegate(agent_type, payload.get("task", ""), payload)
                return self._extract_result(result)
            except ValueError:
                return {"error": f"未知的 Agent 类型: {target_agent}"}
        return {"error": "未指定目标 Agent", "available_agents": [a.value for a in AgentType]}

    def _extract_result(self, response: Optional[AgentMessage]) -> dict:
        """从 Agent 响应中提取结果"""
        if response is None:
            return {"status": "timeout", "data": None}
        if response.kind == MessageKind.ERROR:
            return {"status": "error", "error": response.payload.get("error", "unknown")}
        return response.payload.get("result", response.payload)
