"""
✍️ Content Generator Agent - 多语言内容生成
负责：商品标题、描述、广告文案、SEO内容的多语言生成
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

# 多语言模板库
TEMPLATES = {
    "en": {
        "title_formats": [
            "{brand} {product} - Premium Quality | {feature}",
            "{product} by {brand} | {benefit} | {feature}",
            "【{brand}】{product} - {feature} | Best for {use_case}",
        ],
        "description_intro": "Discover the ultimate {product} designed for {audience}. ",
        "features_header": "✨ Key Features:",
        "cta": "🛒 Order now and experience the difference!",
        "ad_hooks": [
            "Tired of {pain_point}? Try {brand} {product}!",
            "🔥 {discount}% OFF on {brand} {product} - Limited Time!",
            "Why {number}+ customers choose {brand} {product}...",
        ]
    },
    "de": {
        "title_formats": [
            "{brand} {product} - Premium Qualität | {feature}",
            "{product} von {brand} | {benefit} | Hochwertig",
        ],
        "description_intro": "Entdecken Sie das ultimative {product} für {audience}. ",
        "features_header": "✨ Hauptmerkmale:",
        "cta": "🛒 Jetzt bestellen und den Unterschied spüren!",
    },
    "ja": {
        "title_formats": [
            "{brand} {product} - プレミアム品質 | {feature}",
            "【{brand}】{product} | {benefit} | 高品質",
        ],
        "description_intro": "{audience}のために設計された究極の{product}をご覧ください。 ",
        "features_header": "✨ 主な特徴：",
        "cta": "🛒 今すぐ注文して、違いを体験してください！",
    },
    "fr": {
        "title_formats": [
            "{brand} {product} - Qualité Premium | {feature}",
            "{product} par {brand} | {benefit} | Haut de gamme",
        ],
        "description_intro": "Découvrez le {product} ultime conçu pour {audience}. ",
        "features_header": "✨ Caractéristiques principales :",
        "cta": "🛒 Commandez maintenant et vivez la différence !",
    },
    "ko": {
        "title_formats": [
            "{brand} {product} - 프리미엄 품질 | {feature}",
            "【{brand}】{product} | {benefit} | 고품질",
        ],
        "description_intro": "{audience}를 위해 디자인된 궁극의 {product}를 만나보세요. ",
        "features_header": "✨ 주요 특징:",
        "cta": "🛒 지금 주문하고 차이를 경험하세요!",
    },
}

# 翻译映射（模拟，实际会调用翻译API）
TRANSLATIONS = {
    "en": {"shipping": "Free Shipping", "warranty": "2-Year Warranty", "quality": "Premium Quality"},
    "de": {"shipping": "Kostenloser Versand", "warranty": "2 Jahre Garantie", "quality": "Premium Qualität"},
    "ja": {"shipping": "送料無料", "warranty": "2年保証", "quality": "プレミアム品質"},
    "fr": {"shipping": "Livraison Gratuite", "warranty": "Garantie 2 Ans", "quality": "Qualité Premium"},
    "ko": {"shipping": "무료 배송", "warranty": "2년 보증", "quality": "프리미엄 품질"},
    "es": {"shipping": "Envío Gratis", "warranty": "Garantía 2 Años", "quality": "Calidad Premium"},
}


class ContentGeneratorAgent(BaseAgent):
    """内容生成 Agent"""

    def __init__(self, bus: MessageBus):
        super().__init__(AgentType.CONTENT_GENERATOR, bus)

    @property
    def capabilities(self) -> list[str]:
        return [
            "listing_generation",
            "ad_copy_creation",
            "seo_content",
            "multilingual_translation",
            "email_copy",
            "social_media_content",
            "product_description"
        ]

    async def execute(self, payload: dict) -> dict:
        task = payload.get("task", "unknown")

        handlers = {
            "generate_listing": self._generate_listing,
            "generate_campaign_content": self._generate_campaign_content,
            "generate_ad_copy": self._generate_ad_copy,
            "generate_email": self._generate_email,
            "translate_content": self._translate_content,
            "generate_seo": self._generate_seo,
        }

        handler = handlers.get(task, self._generate_listing)
        return await handler(payload)

    async def _generate_listing(self, payload: dict) -> dict:
        """生成完整的商品 listing"""
        product = payload.get("product", {})
        market = payload.get("market", "US")
        market_data = payload.get("market_data", {})

        lang_map = {"US": "en", "UK": "en", "DE": "de", "JP": "ja", "FR": "fr", "KR": "ko", "AU": "en", "CA": "en"}
        lang = lang_map.get(market, "en")

        logger.info(f"✍️ 生成商品内容: {product.get('title', '?')} → {market} ({lang})")

        title = self._generate_title(product, lang)
        description = self._generate_description(product, lang, market_data)
        bullet_points = self._generate_bullet_points(product, lang)
        seo_keywords = self._extract_seo_keywords(market_data, lang)

        return {
            "product_id": product.get("id", ""),
            "market": market,
            "language": lang,
            "content": {
                "title": title,
                "description": description,
                "bullet_points": bullet_points,
                "seo_keywords": seo_keywords,
                "meta_description": description[:160] + "...",
            },
            "quality_score": round(random.uniform(0.75, 0.98), 2),
            "generated_at": datetime.utcnow().isoformat()
        }

    async def _generate_campaign_content(self, payload: dict) -> dict:
        """生成营销活动内容"""
        market = payload.get("market", "US")
        segments = payload.get("segments", {})
        lang_map = {"US": "en", "UK": "en", "DE": "de", "JP": "ja", "FR": "fr"}
        lang = lang_map.get(market, "en")

        # 为不同客户群体生成差异化内容
        segment_contents = {}
        segment_list = segments.get("segments", []) if isinstance(segments, dict) else []

        for segment in segment_list[:3]:
            seg_name = segment.get("name", "general") if isinstance(segment, dict) else str(segment)
            segment_contents[seg_name] = {
                "email_subject": self._generate_email_subject(seg_name, lang),
                "ad_headline": self._generate_ad_headline(seg_name, lang),
                "ad_body": self._generate_ad_body(seg_name, lang),
                "social_post": self._generate_social_post(seg_name, lang),
                "push_notification": self._generate_push(seg_name, lang),
            }

        return {
            "market": market,
            "language": lang,
            "segment_contents": segment_contents,
            "general_content": {
                "brand_story": self._generate_brand_story(lang),
                "value_proposition": self._generate_value_prop(lang),
            },
            "generated_at": datetime.utcnow().isoformat()
        }

    async def _generate_ad_copy(self, payload: dict) -> dict:
        """生成广告文案"""
        product = payload.get("product", {})
        market = payload.get("market", "US")
        platform = payload.get("platform", "google")

        lang_map = {"US": "en", "UK": "en", "DE": "de", "JP": "ja", "FR": "fr"}
        lang = lang_map.get(market, "en")
        templates = TEMPLATES.get(lang, TEMPLATES["en"])

        if platform == "google":
            return {
                "platform": "google",
                "market": market,
                "ads": [
                    {
                        "headline_1": f"Shop {product.get('title', 'Products')}",
                        "headline_2": f"Premium Quality - Best Price",
                        "headline_3": f"Free Shipping Over $50",
                        "description_1": f"Discover {product.get('brand', 'our')} {product.get('category', 'collection')}. Top-rated products with fast delivery.",
                        "description_2": f"Join 10,000+ happy customers. {random.choice(templates.get('ad_hooks', ['Shop now!']))}",
                    }
                    for _ in range(3)
                ]
            }
        elif platform == "facebook":
            return {
                "platform": "facebook",
                "market": market,
                "ads": [
                    {
                        "primary_text": f"🌟 {random.choice(templates.get('ad_hooks', ['Special offer!']))}\n\n"
                                       f"✅ Premium {product.get('category', 'products')}\n"
                                       f"✅ Fast & Free Shipping\n"
                                       f"✅ 30-Day Money Back\n\n"
                                       f"Limited time offer - Don't miss out!",
                        "headline": f"{product.get('brand', 'Shop')} - Up to {random.randint(20,50)}% OFF",
                        "description": f"Premium quality at unbeatable prices. Shop now!",
                    }
                    for _ in range(3)
                ]
            }
        return {"error": f"Unsupported platform: {platform}"}

    async def _generate_email(self, payload: dict) -> dict:
        """生成邮件内容"""
        email_type = payload.get("email_type", "promotional")
        market = payload.get("market", "US")

        templates = {
            "welcome": {
                "subject": "Welcome to the Family! 🎉 Here's 15% OFF",
                "body": "Welcome email with brand introduction and discount code"
            },
            "abandoned_cart": {
                "subject": "Did you forget something? 🛒 Your cart is waiting",
                "body": "Cart recovery email with urgency and incentive"
            },
            "post_purchase": {
                "subject": "Thank you for your order! ⭐",
                "body": "Order confirmation with cross-sell recommendations"
            },
            "win_back": {
                "subject": "We miss you! Here's 20% OFF to come back 💝",
                "body": "Re-engagement email with special offer"
            },
            "promotional": {
                "subject": f"🔥 Flash Sale - Up to {random.randint(30,60)}% OFF!",
                "body": "Promotional email with featured products"
            },
        }

        template = templates.get(email_type, templates["promotional"])

        return {
            "email_type": email_type,
            "market": market,
            "subject": template["subject"],
            "preview_text": template["body"][:100],
            "body_html": self._build_email_html(template),
            "body_text": template["body"],
            "cta_text": "Shop Now",
            "generated_at": datetime.utcnow().isoformat()
        }

    async def _translate_content(self, payload: dict) -> dict:
        """翻译内容到目标语言"""
        content = payload.get("content", {})
        target_lang = payload.get("target_language", "en")
        return {
            "original_language": "auto-detected",
            "target_language": target_lang,
            "translated_content": content,  # 实际会调用翻译API
            "quality_score": 0.9,
        }

    async def _generate_seo(self, payload: dict) -> dict:
        """生成SEO优化内容"""
        product = payload.get("product", {})
        market = payload.get("market", "US")

        return {
            "market": market,
            "meta_title": f"{product.get('title', 'Product')} | Best Price Online",
            "meta_description": f"Shop {product.get('title', 'products')} at the best price. "
                              f"Free shipping, easy returns. ⭐ Top rated by customers.",
            "h1": product.get("title", "Product"),
            "alt_texts": [f"{product.get('title', 'Product')} - Image {i+1}" for i in range(4)],
            "internal_links": ["/category", "/brand", "/sale", "/new-arrivals"],
            "schema_markup": {
                "@type": "Product",
                "name": product.get("title", ""),
                "brand": product.get("brand", ""),
            }
        }

    # ============ 内部生成方法 ============

    def _generate_title(self, product: dict, lang: str) -> str:
        templates = TEMPLATES.get(lang, TEMPLATES["en"])
        fmt = random.choice(templates.get("title_formats", ["{brand} {product}"]))
        return fmt.format(
            brand=product.get("brand", "Brand"),
            product=product.get("title", "Product"),
            feature=random.choice(["Premium", "Professional", "Advanced", "Smart"]),
            benefit=random.choice(["Best Value", "Top Rated", "Bestseller"]),
            use_case=product.get("category", "everyday use"),
        )

    def _generate_description(self, product: dict, lang: str, market_data: dict) -> str:
        templates = TEMPLATES.get(lang, TEMPLATES["en"])
        trans = TRANSLATIONS.get(lang, TRANSLATIONS["en"])

        intro = templates.get("description_intro", "").format(
            product=product.get("title", "product"),
            audience="modern consumers"
        )

        features = product.get("attributes", {})
        feature_text = ""
        for key, val in list(features.items())[:5]:
            feature_text += f"• {key}: {val}\n"

        return (
            f"{intro}\n\n"
            f"{templates.get('features_header', 'Features:')}\n"
            f"{feature_text}\n"
            f"📦 {trans.get('shipping', 'Free Shipping')}\n"
            f"🛡️ {trans.get('warranty', 'Warranty')}\n"
            f"💎 {trans.get('quality', 'Premium Quality')}\n\n"
            f"{templates.get('cta', 'Order now!')}"
        )

    def _generate_bullet_points(self, product: dict, lang: str) -> list[str]:
        trans = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
        return [
            f"✅ {trans.get('quality', 'Premium Quality')} - {product.get('title', 'Product')}",
            f"📦 {trans.get('shipping', 'Free Shipping')} worldwide",
            f"🛡️ {trans.get('warranty', '2-Year Warranty')} included",
            f"⭐ Customer satisfaction guaranteed",
            f"🔄 Easy 30-day returns",
        ]

    def _extract_seo_keywords(self, market_data: dict, lang: str) -> list[str]:
        if isinstance(market_data, dict):
            top_kw = market_data.get("top_keywords", [])
            if isinstance(top_kw, list):
                return [k.get("keyword", k) if isinstance(k, dict) else str(k) for k in top_kw[:10]]
        return ["product", "best", "quality", "shop online", "free shipping"]

    def _generate_email_subject(self, segment: str, lang: str) -> str:
        subjects = {
            "price_sensitive": "💰 Exclusive Deals Just For You!",
            "quality_seeker": "⭐ Premium Collection - Handpicked for You",
            "trend_follower": "🔥 Trending Now - Don't Miss Out!",
            "loyalist": "💝 VIP Early Access - Just for Our Best Customers",
        }
        return subjects.get(segment, "🌟 Special Offer Inside!")

    def _generate_ad_headline(self, segment: str, lang: str) -> str:
        headlines = {
            "price_sensitive": "Best Deals - Up to 60% OFF",
            "quality_seeker": "Premium Quality, Uncompromised",
            "trend_follower": "What's Hot Right Now 🔥",
            "loyalist": "Your Exclusive Rewards Await",
        }
        return headlines.get(segment, "Shop the Best Products")

    def _generate_ad_body(self, segment: str, lang: str) -> str:
        return f"Targeted ad copy for {segment} segment - optimized for conversion"

    def _generate_social_post(self, segment: str, lang: str) -> str:
        return f"📱 Social media post for {segment} - engaging and shareable"

    def _generate_push(self, segment: str, lang: str) -> str:
        return f"🔔 Push notification for {segment}"

    def _generate_brand_story(self, lang: str) -> str:
        return "Brand story that resonates with the target market..."

    def _generate_value_prop(self, lang: str) -> str:
        return "Unique value proposition tailored to market needs..."

    def _build_email_html(self, template: dict) -> str:
        return f"""
        <div style="max-width:600px;margin:0 auto;font-family:Arial,sans-serif;">
            <h1>{template['subject']}</h1>
            <p>{template['body']}</p>
            <a href="#" style="background:#007bff;color:#fff;padding:12px 24px;text-decoration:none;border-radius:4px;">
                Shop Now
            </a>
        </div>
        """
