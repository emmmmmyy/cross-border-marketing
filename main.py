"""
跨境电商多Agent自动化营销系统 - 主入口
"""
import asyncio
import logging
import os
import sys
from pathlib import Path

# 确保项目根目录在 path 中
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
import uvicorn

from config.settings import settings
from core.system import MarketingSystem
from api.routes import router as api_router, set_system

# ============ 日志配置 ============
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# ============ FastAPI 应用 ============
app = FastAPI(
    title="🌐 跨境电商多Agent自动化营销系统",
    description="基于多Agent协同架构的跨境电商自动化营销平台",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 静态文件和模板
templates_dir = Path(__file__).parent / "dashboard"
templates = Jinja2Templates(directory=str(templates_dir))

# 系统实例
system: MarketingSystem = None


@app.on_event("startup")
async def startup():
    """系统启动"""
    global system

    logger.info("=" * 60)
    logger.info("🌐 跨境电商多Agent自动化营销系统")
    logger.info("=" * 60)

    # 创建数据目录
    os.makedirs("data", exist_ok=True)

    # 初始化营销系统
    redis_url = settings.redis_url if settings.redis_url != "redis://localhost:6379/0" else None
    db_url = settings.database_url

    system = MarketingSystem(redis_url=redis_url, db_url=db_url)
    await system.initialize()

    # 注入系统到 API 路由
    set_system(system)

    logger.info("🚀 服务已启动: http://localhost:8000")
    logger.info("📊 Dashboard: http://localhost:8000/dashboard")
    logger.info("📖 API Docs: http://localhost:8000/docs")


@app.on_event("shutdown")
async def shutdown():
    """系统关闭"""
    if system:
        await system.shutdown()
    logger.info("✅ 服务已停止")


# ============ 页面路由 ============

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """仪表盘页面"""
    return templates.TemplateResponse("index.html", {"request": request})


# ============ 注册 API 路由 ============
app.include_router(api_router)


# ============ 启动入口 ============
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
