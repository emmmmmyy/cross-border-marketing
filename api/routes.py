"""
🌐 API Gateway - FastAPI 路由层
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["Marketing API"])

# 全局引用（由 main.py 注入）
_system = None


def set_system(system):
    global _system
    _system = system


# ============ 请求模型 ============

class LaunchProductRequest(BaseModel):
    title: str
    sku: str = ""
    category: str = ""
    brand: str = ""
    description: str = ""
    attributes: dict = {}
    markets: list[str] = ["US"]


class AnalyzeMarketRequest(BaseModel):
    market: str = "US"
    category: str = ""


class CreateCampaignRequest(BaseModel):
    name: str = "New Campaign"
    market: str = "US"
    type: str = "multi_channel"
    budget: float = 1000
    target_segment: str = ""


class PricingRequest(BaseModel):
    product_id: str = ""
    market: str = "US"
    strategy: str = "competitive"
    base_price: float = 0.0


class FullMarketingRequest(BaseModel):
    market: str = "US"
    category: str = ""
    budget: float = 5000
    product: dict = {}


class GenerateContentRequest(BaseModel):
    product: dict
    market: str = "US"
    content_type: str = "listing"


# ============ API 路由 ============

@router.get("/health")
async def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@router.get("/agents/status")
async def agents_status():
    """获取所有 Agent 状态"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    return await _system.get_agent_status()


@router.post("/workflow/launch-product")
async def launch_product(req: LaunchProductRequest):
    """商品上架全流程"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("launch_product", {
        "product": {
            "id": f"prod_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "title": req.title,
            "sku": req.sku,
            "category": req.category,
            "brand": req.brand,
            "description": req.description,
            "attributes": req.attributes,
        },
        "markets": req.markets,
    })
    return result


@router.post("/workflow/full-marketing")
async def full_marketing(req: FullMarketingRequest):
    """完整营销闭环"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("full_marketing", {
        "market": req.market,
        "category": req.category,
        "budget": req.budget,
        "product": req.product,
    })
    return result


@router.post("/market/analyze")
async def analyze_market(req: AnalyzeMarketRequest):
    """市场分析"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("analyze_market", {
        "market": req.market,
        "category": req.category,
    })
    return result


@router.post("/campaign/create")
async def create_campaign(req: CreateCampaignRequest):
    """创建营销活动"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("create_campaign", req.model_dump())
    return result


@router.post("/pricing/optimize")
async def optimize_pricing(req: PricingRequest):
    """定价优化"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("optimize_pricing", req.model_dump())
    return result


@router.post("/content/generate")
async def generate_content(req: GenerateContentRequest):
    """生成内容"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("generate_content", req.model_dump())
    return result


@router.get("/analytics/dashboard")
async def dashboard_data():
    """仪表盘数据"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("dashboard_data", {})
    return result


@router.get("/analytics/report/{period}")
async def generate_report(period: str, market: str = "US"):
    """生成分析报告"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("generate_report", {
        "period": period,
        "market": market,
    })
    return result


@router.get("/customers/segments")
async def customer_segments(market: str = "US"):
    """客户分群"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("segment_customers", {"market": market})
    return result


@router.get("/market/trends/{market}")
async def market_trends(market: str, category: str = ""):
    """市场趋势"""
    if not _system:
        raise HTTPException(500, "System not initialized")
    result = await _system.execute_task("analyze_market", {
        "market": market,
        "category": category,
    })
    return result
