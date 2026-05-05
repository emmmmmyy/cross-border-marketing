# 🌐 跨境电商多Agent自动化营销系统

## 架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                     🎯 Coordinator Agent                        │
│                   (任务编排 & 决策中枢)                           │
├─────────┬──────────┬──────────┬──────────┬──────────┬───────────┤
│ Market  │ Content  │ Pricing  │ Customer │ Campaign │ Analytics │
│Research │Generator │Strategy  │ Segmant  │ Manager  │  Agent    │
│ Agent   │ Agent    │ Agent    │ Agent    │ Agent    │          │
├─────────┴──────────┴──────────┴──────────┴──────────┴───────────┤
│                    📨 Message Bus (Redis)                       │
├─────────────────────────────────────────────────────────────────┤
│  🗄️ Data Layer  │  📊 Dashboard  │  🔌 API Gateway (FastAPI)   │
└─────────────────────────────────────────────────────────────────┘
```

## 核心Agent职责

| Agent | 职责 | 输入 | 输出 |
|-------|------|------|------|
| **Coordinator** | 任务编排、Agent调度、冲突解决 | 用户指令 | 执行计划 |
| **MarketResearch** | 市场趋势、竞品分析、需求预测 | 品类/关键词 | 市场报告 |
| **ContentGenerator** | 多语言商品描述、广告文案、SEO内容 | 商品信息 | 多语言内容 |
| **PricingStrategy** | 动态定价、利润优化、竞品比价 | 商品/市场数据 | 定价方案 |
| **CustomerSegment** | 客户分群、行为分析、标签体系 | 订单/行为数据 | 客户画像 |
| **CampaignManager** | 营销活动策划、渠道投放、A/B测试 | 营销目标 | 活动方案 |
| **Analytics** | 效果追踪、归因分析、ROI计算 | 活动数据 | 分析报告 |

## 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境
cp .env.example .env
# 编辑 .env 填入 API keys

# 3. 启动 Redis
docker run -d -p 6379:6379 redis:alpine

# 4. 初始化数据库
python scripts/init_db.py

# 5. 启动系统
python main.py

# 6. 访问 Dashboard
open http://localhost:8000/dashboard
```

## 技术栈

- **Runtime**: Python 3.11+ / asyncio
- **API**: FastAPI + Uvicorn
- **消息队列**: Redis Streams
- **数据库**: SQLite (dev) / PostgreSQL (prod)
- **模板**: Jinja2
- **前端**: Vanilla JS + Chart.js + TailwindCSS
