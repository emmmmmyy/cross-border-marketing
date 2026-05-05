"""
👥 Customer Segment Agent - 客户分群 & 行为分析
负责：客户分群、行为分析、标签体系、客户生命周期管理
"""
import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Optional

from core.base_agent import BaseAgent
from core.models import AgentType
from core.message_bus import MessageBus

logger = logging.getLogger(__name__)


class CustomerSegmentAgent(BaseAgent):
    """客户分群 Agent"""

    def __init__(self, bus: MessageBus):
        super().__init__(AgentType.CUSTOMER_SEGMENT, bus)

    @property
    def capabilities(self) -> list[str]:
        return [
            "customer_segmentation",
            "behavior_analysis",
            "lifetime_value_prediction",
            "churn_prediction",
            "tag_management",
            "persona_generation"
        ]

    async def execute(self, payload: dict) -> dict:
        task = payload.get("task", "unknown")

        handlers = {
            "segment_customers": self._segment_customers,
            "analyze_behavior": self._analyze_behavior,
            "predict_churn": self._predict_churn,
            "calculate_ltv": self._calculate_ltv,
            "generate_personas": self._generate_personas,
            "tag_customer": self._tag_customer,
        }

        handler = handlers.get(task, self._segment_customers)
        return await handler(payload)

    async def _segment_customers(self, payload: dict) -> dict:
        """客户分群"""
        market = payload.get("market", "US")
        logger.info(f"👥 执行客户分群: {market}")

        # 定义客户分群
        segments = [
            {
                "name": "price_sensitive",
                "display_name": "价格敏感型",
                "description": "关注价格和折扣，对品牌忠诚度较低",
                "size_percent": 30,
                "avg_order_value": round(random.uniform(15, 40), 2),
                "purchase_frequency": "low",
                "preferred_channels": ["email", "social_ads"],
                "key_motivators": ["discounts", "free shipping", "flash sales"],
                "recommended_strategy": "penetration pricing + frequent promotions",
                "tags": ["budget", "deal_hunter", "comparison_shopper"],
            },
            {
                "name": "quality_seeker",
                "display_name": "品质追求型",
                "description": "注重产品质量和品牌声誉，愿意支付溢价",
                "size_percent": 25,
                "avg_order_value": round(random.uniform(50, 150), 2),
                "purchase_frequency": "medium",
                "preferred_channels": ["email", "search", "direct"],
                "key_motivators": ["quality", "reviews", "brand reputation"],
                "recommended_strategy": "premium positioning + quality content",
                "tags": ["premium", "quality_first", "brand_loyal"],
            },
            {
                "name": "trend_follower",
                "display_name": "潮流追随型",
                "description": "追求新品和潮流，社交媒体活跃用户",
                "size_percent": 20,
                "avg_order_value": round(random.uniform(30, 80), 2),
                "purchase_frequency": "high",
                "preferred_channels": ["social_media", "influencer", "push"],
                "key_motivators": ["new arrivals", "trending", "social proof"],
                "recommended_strategy": "social marketing + influencer partnerships",
                "tags": ["trendy", "social_shopper", "early_adopter"],
            },
            {
                "name": "loyalist",
                "display_name": "忠诚客户型",
                "description": "高复购率、高品牌忠诚度的核心客户",
                "size_percent": 15,
                "avg_order_value": round(random.uniform(40, 120), 2),
                "purchase_frequency": "very_high",
                "preferred_channels": ["email", "app", "direct"],
                "key_motivators": ["loyalty rewards", "exclusive access", "personalization"],
                "recommended_strategy": "VIP program + personalized experience",
                "tags": ["vip", "repeat_buyer", "brand_advocate"],
            },
            {
                "name": "impulse_buyer",
                "display_name": "冲动消费型",
                "description": "受视觉和情绪驱动，容易被限时促销打动",
                "size_percent": 10,
                "avg_order_value": round(random.uniform(20, 60), 2),
                "purchase_frequency": "medium",
                "preferred_channels": ["social_media", "push", "display_ads"],
                "key_motivators": ["urgency", "visual appeal", "limited offers"],
                "recommended_strategy": "retargeting + urgency-based messaging",
                "tags": ["impulse", "visual_shopper", "mobile_first"],
            },
        ]

        # 生成各分群的营销策略
        for seg in segments:
            seg["marketing_plan"] = self._generate_segment_plan(seg["name"])

        return {
            "market": market,
            "total_segments": len(segments),
            "segments": segments,
            "segmentation_model": "RFM + Behavioral",
            "confidence_score": round(random.uniform(0.80, 0.95), 2),
            "analyzed_customers": random.randint(5000, 50000),
            "generated_at": datetime.utcnow().isoformat()
        }

    async def _analyze_behavior(self, payload: dict) -> dict:
        """行为分析"""
        market = payload.get("market", "US")

        return {
            "market": market,
            "behavior_patterns": {
                "peak_shopping_hours": ["10:00-12:00", "19:00-22:00"],
                "peak_days": ["Saturday", "Sunday", "Wednesday"],
                "avg_session_duration_min": round(random.uniform(3, 15), 1),
                "bounce_rate": round(random.uniform(30, 60), 1),
                "cart_abandonment_rate": round(random.uniform(50, 80), 1),
                "mobile_vs_desktop": {"mobile": 65, "desktop": 35},
            },
            "purchase_journey": {
                "avg_touchpoints": round(random.uniform(3, 8), 1),
                "avg_days_to_purchase": round(random.uniform(1, 14), 1),
                "top_channels": ["organic_search", "social_media", "email", "direct"],
            },
            "engagement_metrics": {
                "email_open_rate": round(random.uniform(15, 35), 1),
                "email_click_rate": round(random.uniform(2, 8), 1),
                "social_engagement_rate": round(random.uniform(1, 5), 1),
                "repeat_purchase_rate": round(random.uniform(20, 45), 1),
            },
        }

    async def _predict_churn(self, payload: dict) -> dict:
        """流失预测"""
        customers = payload.get("customers", [])

        # 模拟流失预测结果
        predictions = [
            {
                "customer_id": f"cust_{i}",
                "churn_probability": round(random.uniform(0, 1), 3),
                "risk_level": random.choice(["low", "medium", "high", "critical"]),
                "days_since_last_purchase": random.randint(1, 180),
                "recommended_action": random.choice([
                    "Send re-engagement email",
                    "Offer personalized discount",
                    "Trigger win-back campaign",
                    "Assign to loyalty program",
                    "No action needed"
                ]),
            }
            for i in range(min(len(customers) or 20, 20))
        ]

        return {
            "total_analyzed": len(predictions),
            "at_risk_count": len([p for p in predictions if p["risk_level"] in ["high", "critical"]]),
            "predictions": predictions,
            "overall_churn_rate": round(random.uniform(5, 15), 1),
        }

    async def _calculate_ltv(self, payload: dict) -> dict:
        """客户生命周期价值计算"""
        return {
            "ltv_segments": {
                "high_value": {"range": "$500+", "percent": 15, "avg_ltv": 850},
                "medium_value": {"range": "$100-$500", "percent": 35, "avg_ltv": 250},
                "low_value": {"range": "$0-$100", "percent": 50, "avg_ltv": 45},
            },
            "avg_ltv": round(random.uniform(100, 300), 2),
            "ltv_trend": "increasing",
            "retention_impact": "10% improvement in retention = 25% increase in LTV",
        }

    async def _generate_personas(self, payload: dict) -> dict:
        """生成客户画像"""
        personas = [
            {
                "name": "Budget-Savvy Sarah",
                "age_range": "25-34",
                "income": "$30k-$50k",
                "behavior": "Compares prices across 3+ sites before buying",
                "channels": ["Instagram", "Email", "Google Search"],
                "motivation": "Getting the best deal",
                "pain_point": "Hidden fees and shipping costs",
            },
            {
                "name": "Quality-First James",
                "age_range": "35-50",
                "income": "$75k-$120k",
                "behavior": "Reads reviews thoroughly, prefers established brands",
                "channels": ["Google Search", "Email", "Direct"],
                "motivation": "Reliability and quality assurance",
                "pain_point": "Inconsistent product quality",
            },
            {
                "name": "Trendy Tina",
                "age_range": "18-28",
                "income": "$25k-$45k",
                "behavior": "Discovers products through TikTok and Instagram",
                "channels": ["TikTok", "Instagram", "Push Notifications"],
                "motivation": "Being first to have the latest trends",
                "pain_point": "Products going out of stock",
            },
        ]

        return {"personas": personas, "market": payload.get("market", "US")}

    async def _tag_customer(self, payload: dict) -> dict:
        """客户标签管理"""
        customer_id = payload.get("customer_id", "")
        tags = payload.get("tags", [])
        return {
            "customer_id": customer_id,
            "tags_added": tags,
            "status": "success"
        }

    def _generate_segment_plan(self, segment: str) -> dict:
        """为分群生成营销计划"""
        plans = {
            "price_sensitive": {
                "email_frequency": "3x/week",
                "content_type": "deals, coupons, flash sales",
                "ad_budget_split": "30%",
                "recommended_offers": ["10% first order", "Free shipping over $25", "Bundle deals"],
            },
            "quality_seeker": {
                "email_frequency": "1x/week",
                "content_type": "product stories, quality certifications, reviews",
                "ad_budget_split": "25%",
                "recommended_offers": ["Premium tier access", "Extended warranty", "Quality guarantee"],
            },
            "trend_follower": {
                "email_frequency": "2x/week",
                "content_type": "new arrivals, trending items, social proof",
                "ad_budget_split": "25%",
                "recommended_offers": ["Early access", "Trending bundle", "Social share discount"],
            },
            "loyalist": {
                "email_frequency": "1x/week",
                "content_type": "exclusive content, VIP offers, loyalty rewards",
                "ad_budget_split": "10%",
                "recommended_offers": ["VIP discount", "Birthday reward", "Referral bonus"],
            },
            "impulse_buyer": {
                "email_frequency": "2x/week",
                "content_type": "limited offers, countdown timers, visual ads",
                "ad_budget_split": "10%",
                "recommended_offers": ["Flash sale", "Limited edition", "Buy now pay later"],
            },
        }
        return plans.get(segment, plans["price_sensitive"])
