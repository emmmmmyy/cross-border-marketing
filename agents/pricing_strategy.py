"""
💰 Pricing Strategy Agent - 动态定价 & 利润优化
负责：竞品比价、动态定价、利润优化、汇率转换
"""
import asyncio
import logging
import random
from datetime import datetime
from typing import Optional

from core.base_agent import BaseAgent
from core.models import AgentType
from core.message_bus import MessageBus

logger = logging.getLogger(__name__)

# 汇率表（模拟，实际调用汇率API）
EXCHANGE_RATES = {
    "USD": 1.0,
    "EUR": 0.92,
    "GBP": 0.79,
    "JPY": 149.50,
    "CAD": 1.36,
    "AUD": 1.53,
    "KRW": 1320.0,
}


class PricingStrategyAgent(BaseAgent):
    """定价策略 Agent"""

    def __init__(self, bus: MessageBus):
        super().__init__(AgentType.PRICING_STRATEGY, bus)

    @property
    def capabilities(self) -> list[str]:
        return [
            "price_calculation",
            "competitor_price_monitoring",
            "dynamic_pricing",
            "profit_optimization",
            "currency_conversion",
            "pricing_rules_engine"
        ]

    async def execute(self, payload: dict) -> dict:
        task = payload.get("task", "unknown")

        handlers = {
            "calculate_price": self._calculate_price,
            "optimize_prices": self._optimize_prices,
            "optimize_portfolio": self._optimize_portfolio,
            "monitor_competitors": self._monitor_competitors,
            "adjust_pricing": self._dynamic_adjust,
        }

        handler = handlers.get(task, self._calculate_price)
        return await handler(payload)

    async def _calculate_price(self, payload: dict) -> dict:
        """计算最优定价"""
        product = payload.get("product", {})
        market = payload.get("market", "US")
        market_data = payload.get("market_data", {})
        strategy = payload.get("strategy", "competitive")

        logger.info(f"💰 计算定价: {product.get('title', '?')} → {market} (策略: {strategy})")

        # 获取市场基准价
        avg_price = market_data.get("avg_price", 50.0) if isinstance(market_data, dict) else 50.0
        price_range = market_data.get("price_range", (20, 150)) if isinstance(market_data, dict) else (20, 150)

        # 计算成本（模拟）
        cost = avg_price * random.uniform(0.25, 0.45)

        # 根据策略定价
        pricing = self._apply_strategy(strategy, cost, avg_price, price_range, market)

        # 转换为目标市场货币
        currency = self._get_currency(market)
        price_in_currency = self._convert_currency(pricing["recommended_price"], "USD", market)

        return {
            "product_id": product.get("id", ""),
            "market": market,
            "currency": currency,
            "pricing": {
                "cost": round(cost, 2),
                "recommended_price": round(pricing["recommended_price"], 2),
                "price_in_local_currency": round(price_in_currency, 2),
                "min_price": round(pricing["min_price"], 2),
                "max_price": round(pricing["max_price"], 2),
                "strategy": strategy,
                "markup_percent": round(pricing["markup"], 1),
                "estimated_margin": round(pricing["margin"], 1),
            },
            "market_context": {
                "competitor_avg": round(avg_price, 2),
                "price_position": pricing["position"],
                "price_range": price_range,
            },
            "psychological_pricing": {
                "charm_price": self._charm_price(pricing["recommended_price"]),
                "bundle_suggestion": f"Buy 2 for ${round(pricing['recommended_price'] * 1.7, 2)}",
            },
            "calculated_at": datetime.utcnow().isoformat()
        }

    async def _optimize_prices(self, payload: dict) -> dict:
        """批量优化定价"""
        products = payload.get("products", [])
        market = payload.get("market", "US")
        results = []

        for product in products:
            result = await self._calculate_price({
                "product": product,
                "market": market,
                "strategy": "competitive"
            })
            results.append(result)

        return {
            "market": market,
            "optimized_count": len(results),
            "pricing_results": results,
            "avg_margin": round(sum(r["pricing"]["estimated_margin"] for r in results) / max(len(results), 1), 1),
        }

    async def _optimize_portfolio(self, payload: dict) -> dict:
        """产品组合定价优化"""
        market = payload.get("market", "US")
        analysis = payload.get("analysis", {})

        # 根据市场分析制定整体定价策略
        competition = "medium"
        if isinstance(analysis, dict):
            overview = analysis.get("overview", {})
            if isinstance(overview, dict):
                data = overview.get("data", overview)
                competition = data.get("competition_level", "medium") if isinstance(data, dict) else "medium"

        strategies = {
            "low": {
                "primary_strategy": "premium",
                "price_position": "above_market",
                "rationale": "低竞争市场，可采用高价策略获取更高利润",
                "recommended_markup": random.uniform(80, 150),
            },
            "medium": {
                "primary_strategy": "competitive",
                "price_position": "at_market",
                "rationale": "中等竞争市场，采用竞争定价保持市场份额",
                "recommended_markup": random.uniform(40, 80),
            },
            "high": {
                "primary_strategy": "penetration",
                "price_position": "below_market",
                "rationale": "高竞争市场，采用渗透定价快速获取市场份额",
                "recommended_markup": random.uniform(20, 50),
            },
        }

        strategy = strategies.get(competition, strategies["medium"])

        return {
            "market": market,
            "competition_level": competition,
            "strategy": strategy,
            "price_tiers": {
                "budget": {"position": "25th percentile", "markup": "20-30%"},
                "standard": {"position": "50th percentile", "markup": "40-60%"},
                "premium": {"position": "75th percentile", "markup": "80-120%"},
            },
            "dynamic_rules": [
                {"condition": "demand > 80", "action": "increase 5-10%"},
                {"condition": "competitor_price drops > 10%", "action": "match or differentiate"},
                {"condition": "inventory > threshold", "action": "promotional pricing"},
                {"condition": "season == peak", "action": "premium pricing"},
            ],
            "optimized_at": datetime.utcnow().isoformat()
        }

    async def _monitor_competitors(self, payload: dict) -> dict:
        """竞品价格监控"""
        market = payload.get("market", "US")
        category = payload.get("category", "")

        competitors = [
            {
                "name": f"Store_{chr(65+i)}",
                "current_price": round(random.uniform(20, 200), 2),
                "previous_price": round(random.uniform(20, 200), 2),
                "change_pct": round(random.uniform(-15, 15), 1),
                "last_updated": datetime.utcnow().isoformat(),
                "in_stock": random.choice([True, True, True, False]),
            }
            for i in range(5)
        ]

        for c in competitors:
            c["trend"] = "up" if c["change_pct"] > 0 else "down" if c["change_pct"] < 0 else "stable"

        return {
            "market": market,
            "category": category,
            "competitors": competitors,
            "avg_market_price": round(sum(c["current_price"] for c in competitors) / len(competitors), 2),
            "price_alerts": [
                c for c in competitors if abs(c["change_pct"]) > 10
            ],
            "recommendation": "Monitor closely - significant price movements detected" if any(abs(c["change_pct"]) > 10 for c in competitors) else "Market prices stable",
        }

    async def _dynamic_adjust(self, payload: dict) -> dict:
        """动态定价调整"""
        current_price = payload.get("current_price", 50)
        market_signals = payload.get("signals", {})

        demand = market_signals.get("demand_score", 50)
        competition = market_signals.get("competition_level", "medium")
        inventory = market_signals.get("inventory_status", "normal")

        adjustment = 0

        # 需求驱动
        if demand > 80:
            adjustment += 5
        elif demand < 30:
            adjustment -= 5

        # 竞争驱动
        if competition == "high":
            adjustment -= 3
        elif competition == "low":
            adjustment += 3

        # 库存驱动
        if inventory == "overstock":
            adjustment -= 8
        elif inventory == "low_stock":
            adjustment += 5

        new_price = max(current_price * (1 + adjustment / 100), current_price * 0.7)
        new_price = min(new_price, current_price * 1.3)  # 限制波动幅度

        return {
            "current_price": current_price,
            "new_price": round(new_price, 2),
            "adjustment_pct": round(adjustment, 1),
            "reasoning": {
                "demand_impact": f"{'+' if demand > 50 else ''}{round((demand - 50) / 10, 1)}%",
                "competition_impact": {"low": "+3%", "medium": "0%", "high": "-3%"}[competition],
                "inventory_impact": {"overstock": "-8%", "normal": "0%", "low_stock": "+5%"}[inventory],
            },
            "adjusted_at": datetime.utcnow().isoformat()
        }

    # ============ 内部方法 ============

    def _apply_strategy(self, strategy: str, cost: float, market_avg: float, price_range: tuple, market: str) -> dict:
        """应用定价策略"""
        if strategy == "competitive":
            price = market_avg * random.uniform(0.9, 1.05)
            position = "at_market"
        elif strategy == "premium":
            price = market_avg * random.uniform(1.15, 1.4)
            position = "above_market"
        elif strategy == "penetration":
            price = market_avg * random.uniform(0.7, 0.9)
            position = "below_market"
        elif strategy == "psychological":
            price = market_avg * random.uniform(0.95, 1.0)
            price = self._charm_price(price)
            position = "at_market"
        else:
            price = market_avg
            position = "at_market"

        margin = ((price - cost) / price) * 100
        markup = ((price - cost) / cost) * 100

        return {
            "recommended_price": price,
            "min_price": cost * 1.1,  # 最低 10% 利润
            "max_price": price * 1.5,
            "margin": margin,
            "markup": markup,
            "position": position,
        }

    def _get_currency(self, market: str) -> str:
        currencies = {"US": "USD", "UK": "GBP", "DE": "EUR", "JP": "JPY", "FR": "EUR", "CA": "CAD", "AU": "AUD", "KR": "KRW"}
        return currencies.get(market, "USD")

    def _convert_currency(self, amount: float, from_curr: str, market: str) -> float:
        to_curr = self._get_currency(market)
        usd_amount = amount / EXCHANGE_RATES.get(from_curr, 1.0)
        return usd_amount * EXCHANGE_RATES.get(to_curr, 1.0)

    def _charm_price(self, price: float) -> float:
        """心理定价：以 .99 或 .95 结尾"""
        if price >= 100:
            return float(f"{int(price)}.99")
        elif price >= 10:
            return float(f"{int(price)}.95")
        else:
            return float(f"{int(price)}.99")
