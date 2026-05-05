"""
跨境电商多Agent自动化营销系统 - 配置管理
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    """系统全局配置"""

    # 系统
    app_env: str = "development"
    debug: bool = True
    secret_key: str = "change-me"
    log_level: str = "INFO"

    # 数据库
    database_url: str = "sqlite+aiosqlite:///./data/marketing.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # AI 模型
    openai_api_key: Optional[str] = None
    openai_base_url: str = "https://api.openai.com/v1"
    default_model: str = "gpt-4o-mini"

    # Amazon
    amazon_seller_id: Optional[str] = None
    amazon_marketplace_id: str = "ATVPDKIKX0DER"

    # Shopify
    shopify_store_url: Optional[str] = None
    shopify_access_token: Optional[str] = None

    # Google Ads
    google_ads_developer_token: Optional[str] = None

    # Facebook Ads
    fb_access_token: Optional[str] = None
    fb_ad_account_id: Optional[str] = None

    # 邮件
    sendgrid_api_key: Optional[str] = None

    # Agent 配置
    agent_max_concurrent: int = 5
    agent_timeout_seconds: int = 300
    coordinator_check_interval: int = 10

    # 支持的市场
    supported_markets: dict = {
        "US": {"currency": "USD", "lang": "en", "timezone": "America/New_York"},
        "UK": {"currency": "GBP", "lang": "en", "timezone": "Europe/London"},
        "DE": {"currency": "EUR", "lang": "de", "timezone": "Europe/Berlin"},
        "JP": {"currency": "JPY", "lang": "ja", "timezone": "Asia/Tokyo"},
        "FR": {"currency": "EUR", "lang": "fr", "timezone": "Europe/Paris"},
        "CA": {"currency": "CAD", "lang": "en", "timezone": "America/Toronto"},
        "AU": {"currency": "AUD", "lang": "en", "timezone": "Australia/Sydney"},
    }

    # 支持的语言
    supported_languages: list = ["en", "de", "ja", "fr", "es", "it", "pt", "ko", "zh"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
