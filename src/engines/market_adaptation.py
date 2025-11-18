"""
Multi-Market Adaptation Engine

Adapts video content for different cultural markets while maintaining
consistent product presentation.
"""
from typing import Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()


@dataclass
class MarketAdaptation:
    """Configuration for market-specific adaptation."""
    market_code: str
    market_name: str
    region: str

    # Cultural adaptations
    color_adjustments: dict = field(default_factory=dict)
    style_preferences: dict = field(default_factory=dict)
    context_preferences: list = field(default_factory=list)

    # Model preferences
    model_preferences: dict = field(default_factory=dict)

    # Content preferences
    pacing_preference: str = "medium"
    detail_emphasis: str = "balanced"

    # Technical requirements
    aspect_ratio: str = "16:9"
    text_safe_zones: bool = False

    # Localization
    text_direction: str = "ltr"
    date_format: str = "MM/DD/YYYY"
    number_format: str = "1,000.00"


class MultiMarketAdaptationEngine:
    """
    Adapts product videos for different cultural markets.
    """

    # Market configurations
    MARKET_CONFIGS = {
        # North America
        "US": {
            "market_name": "United States",
            "region": "north_america",
            "style_preferences": {
                "aesthetic": "clean_modern",
                "energy": "dynamic",
                "approach": "direct",
            },
            "context_preferences": ["suburban_home", "urban_apartment", "outdoor"],
            "model_preferences": {
                "diversity": "high",
                "age_range": "25-45",
            },
            "pacing_preference": "medium_fast",
        },
        "CA": {
            "market_name": "Canada",
            "region": "north_america",
            "style_preferences": {
                "aesthetic": "natural_modern",
                "energy": "balanced",
                "approach": "friendly",
            },
            "context_preferences": ["nature", "cozy_home", "urban"],
            "model_preferences": {
                "diversity": "high",
                "age_range": "25-50",
            },
        },

        # Europe
        "UK": {
            "market_name": "United Kingdom",
            "region": "europe",
            "style_preferences": {
                "aesthetic": "sophisticated",
                "energy": "measured",
                "approach": "understated",
            },
            "context_preferences": ["classic_interior", "garden", "urban_london"],
            "model_preferences": {
                "diversity": "high",
                "age_range": "25-55",
            },
            "pacing_preference": "medium",
        },
        "DE": {
            "market_name": "Germany",
            "region": "europe",
            "style_preferences": {
                "aesthetic": "functional_minimal",
                "energy": "precise",
                "approach": "informative",
            },
            "context_preferences": ["minimal_interior", "organized_space"],
            "model_preferences": {
                "diversity": "medium",
                "age_range": "30-50",
            },
            "detail_emphasis": "high",
            "number_format": "1.000,00",
        },
        "FR": {
            "market_name": "France",
            "region": "europe",
            "style_preferences": {
                "aesthetic": "elegant",
                "energy": "refined",
                "approach": "artistic",
            },
            "context_preferences": ["parisian_apartment", "cafe_culture", "art_spaces"],
            "model_preferences": {
                "diversity": "medium",
                "age_range": "25-50",
            },
            "pacing_preference": "slow",
            "number_format": "1 000,00",
        },
        "IT": {
            "market_name": "Italy",
            "region": "europe",
            "style_preferences": {
                "aesthetic": "stylish",
                "energy": "passionate",
                "approach": "emotional",
            },
            "context_preferences": ["mediterranean", "historic_interior", "fashion_forward"],
            "model_preferences": {
                "diversity": "medium",
                "age_range": "25-55",
            },
        },

        # Asia Pacific
        "JP": {
            "market_name": "Japan",
            "region": "asia_pacific",
            "style_preferences": {
                "aesthetic": "refined_minimal",
                "energy": "calm",
                "approach": "detailed",
            },
            "context_preferences": ["japanese_interior", "zen_spaces", "organized"],
            "color_adjustments": {
                "preference": "soft_muted",
                "avoid": ["loud_colors"],
            },
            "model_preferences": {
                "diversity": "local",
                "age_range": "20-40",
            },
            "pacing_preference": "slow",
            "detail_emphasis": "very_high",
            "date_format": "YYYY/MM/DD",
        },
        "KR": {
            "market_name": "South Korea",
            "region": "asia_pacific",
            "style_preferences": {
                "aesthetic": "trendy_modern",
                "energy": "vibrant",
                "approach": "aspirational",
            },
            "context_preferences": ["modern_korean", "k_beauty_aesthetic", "urban_seoul"],
            "model_preferences": {
                "diversity": "local",
                "age_range": "18-35",
            },
            "pacing_preference": "fast",
            "date_format": "YYYY.MM.DD",
        },
        "CN": {
            "market_name": "China",
            "region": "asia_pacific",
            "style_preferences": {
                "aesthetic": "premium_modern",
                "energy": "dynamic",
                "approach": "aspirational",
            },
            "context_preferences": ["luxury_chinese", "modern_apartment", "tech_forward"],
            "color_adjustments": {
                "positive": ["red", "gold"],
                "avoid": ["white_dominant"],  # Cultural association
            },
            "model_preferences": {
                "diversity": "local",
                "age_range": "20-45",
            },
            "pacing_preference": "fast",
        },
        "AU": {
            "market_name": "Australia",
            "region": "asia_pacific",
            "style_preferences": {
                "aesthetic": "relaxed_modern",
                "energy": "laid_back",
                "approach": "casual",
            },
            "context_preferences": ["coastal", "outdoor_living", "modern_australian"],
            "model_preferences": {
                "diversity": "high",
                "age_range": "25-50",
            },
            "date_format": "DD/MM/YYYY",
        },

        # Middle East
        "AE": {
            "market_name": "United Arab Emirates",
            "region": "middle_east",
            "style_preferences": {
                "aesthetic": "luxury",
                "energy": "opulent",
                "approach": "aspirational",
            },
            "context_preferences": ["luxury_dubai", "modern_arabic", "opulent_interior"],
            "color_adjustments": {
                "positive": ["gold", "white", "deep_colors"],
            },
            "model_preferences": {
                "diversity": "international",
                "modesty_considerations": True,
            },
            "pacing_preference": "medium",
        },

        # Latin America
        "MX": {
            "market_name": "Mexico",
            "region": "latin_america",
            "style_preferences": {
                "aesthetic": "vibrant",
                "energy": "warm",
                "approach": "family_oriented",
            },
            "context_preferences": ["colorful_interior", "family_home", "outdoor"],
            "color_adjustments": {
                "positive": ["vibrant_colors"],
            },
            "model_preferences": {
                "diversity": "local",
                "family_focused": True,
            },
        },
        "BR": {
            "market_name": "Brazil",
            "region": "latin_america",
            "style_preferences": {
                "aesthetic": "vibrant_modern",
                "energy": "energetic",
                "approach": "social",
            },
            "context_preferences": ["brazilian_modern", "beach_lifestyle", "social_spaces"],
            "model_preferences": {
                "diversity": "high",
                "age_range": "20-45",
            },
            "date_format": "DD/MM/YYYY",
            "number_format": "1.000,00",
        },
    }

    def __init__(self):
        """Initialize the Multi-Market Adaptation Engine."""
        self.logger = logger.bind(engine="market_adaptation")

    async def get_market_adaptation(
        self,
        market_code: str
    ) -> Optional[MarketAdaptation]:
        """
        Get adaptation configuration for a specific market.

        Args:
            market_code: ISO country code

        Returns:
            Market adaptation configuration
        """
        config = self.MARKET_CONFIGS.get(market_code.upper())
        if not config:
            return None

        return MarketAdaptation(
            market_code=market_code.upper(),
            market_name=config.get("market_name", market_code),
            region=config.get("region", "global"),
            color_adjustments=config.get("color_adjustments", {}),
            style_preferences=config.get("style_preferences", {}),
            context_preferences=config.get("context_preferences", []),
            model_preferences=config.get("model_preferences", {}),
            pacing_preference=config.get("pacing_preference", "medium"),
            detail_emphasis=config.get("detail_emphasis", "balanced"),
            date_format=config.get("date_format", "MM/DD/YYYY"),
            number_format=config.get("number_format", "1,000.00"),
        )

    async def adapt_video_config(
        self,
        base_config: dict,
        target_markets: list[str]
    ) -> dict[str, dict]:
        """
        Create market-adapted video configurations.

        Args:
            base_config: Base video generation configuration
            target_markets: List of target market codes

        Returns:
            Dict of market_code -> adapted configuration
        """
        adapted_configs = {}

        for market_code in target_markets:
            adaptation = await self.get_market_adaptation(market_code)
            if not adaptation:
                self.logger.warning("market_not_found", market_code=market_code)
                continue

            # Create adapted config
            adapted = base_config.copy()

            # Apply style adaptations
            adapted["style_preferences"] = adaptation.style_preferences

            # Apply context preferences
            if adaptation.context_preferences:
                adapted["context_preferences"] = adaptation.context_preferences

            # Apply pacing
            adapted["pacing"] = adaptation.pacing_preference

            # Apply color adjustments
            if adaptation.color_adjustments:
                adapted["color_adjustments"] = adaptation.color_adjustments

            # Apply model preferences
            adapted["model_preferences"] = adaptation.model_preferences

            adapted_configs[market_code] = adapted

        return adapted_configs

    async def get_cultural_recommendations(
        self,
        product_characteristics: dict,
        market_code: str
    ) -> dict:
        """
        Get cultural recommendations for product visualization.

        Args:
            product_characteristics: Product analysis
            market_code: Target market code

        Returns:
            Cultural recommendations
        """
        adaptation = await self.get_market_adaptation(market_code)
        if not adaptation:
            return {"error": f"Market {market_code} not found"}

        recommendations = {
            "market": adaptation.market_name,
            "style_recommendations": [],
            "context_recommendations": [],
            "color_recommendations": [],
            "pacing_recommendation": adaptation.pacing_preference,
            "warnings": [],
        }

        # Style recommendations
        style = adaptation.style_preferences
        recommendations["style_recommendations"].append(
            f"Use {style.get('aesthetic', 'modern')} aesthetic"
        )
        recommendations["style_recommendations"].append(
            f"Maintain {style.get('energy', 'balanced')} energy level"
        )

        # Context recommendations
        if adaptation.context_preferences:
            recommendations["context_recommendations"] = [
                f"Consider {ctx} setting" for ctx in adaptation.context_preferences[:3]
            ]

        # Color recommendations
        color_adj = adaptation.color_adjustments
        if color_adj.get("positive"):
            recommendations["color_recommendations"].append(
                f"Favorable colors: {', '.join(color_adj['positive'])}"
            )
        if color_adj.get("avoid"):
            recommendations["warnings"].append(
                f"Avoid: {', '.join(color_adj['avoid'])}"
            )

        return recommendations

    async def generate_localized_prompt(
        self,
        base_prompt: str,
        market_code: str
    ) -> str:
        """
        Generate a market-localized video prompt.

        Args:
            base_prompt: Original video prompt
            market_code: Target market

        Returns:
            Localized prompt
        """
        adaptation = await self.get_market_adaptation(market_code)
        if not adaptation:
            return base_prompt

        # Add market-specific style keywords
        style = adaptation.style_preferences
        additions = []

        if aesthetic := style.get("aesthetic"):
            additions.append(f"{aesthetic} style")

        if energy := style.get("energy"):
            additions.append(f"{energy} mood")

        if additions:
            return f"{base_prompt}, {', '.join(additions)}"

        return base_prompt

    async def get_multi_market_plan(
        self,
        product_id: str,
        markets: list[str],
        budget_level: str = "standard"
    ) -> dict:
        """
        Create a multi-market video production plan.

        Args:
            product_id: Product identifier
            markets: Target markets
            budget_level: Budget tier (basic, standard, premium)

        Returns:
            Multi-market production plan
        """
        plan = {
            "product_id": product_id,
            "markets": [],
            "total_videos": 0,
            "shared_elements": [],
            "market_specific": [],
        }

        # Determine what can be shared
        if budget_level == "basic":
            # Share more, localize less
            plan["shared_elements"] = ["base_video", "core_shots"]
            plan["market_specific"] = ["text_overlays", "pacing"]
        elif budget_level == "premium":
            # Full localization
            plan["shared_elements"] = ["product_shots"]
            plan["market_specific"] = ["full_video", "models", "contexts"]
        else:
            # Standard - balanced approach
            plan["shared_elements"] = ["product_shots", "detail_shots"]
            plan["market_specific"] = ["lifestyle_contexts", "pacing"]

        # Build market-specific plans
        for market_code in markets:
            adaptation = await self.get_market_adaptation(market_code)
            if not adaptation:
                continue

            market_plan = {
                "market_code": market_code,
                "market_name": adaptation.market_name,
                "adaptations": [],
            }

            # Add specific adaptations
            if adaptation.context_preferences:
                market_plan["adaptations"].append({
                    "type": "context",
                    "value": adaptation.context_preferences[0],
                })

            if adaptation.pacing_preference != "medium":
                market_plan["adaptations"].append({
                    "type": "pacing",
                    "value": adaptation.pacing_preference,
                })

            plan["markets"].append(market_plan)

        plan["total_videos"] = len(plan["markets"])

        return plan

    def get_supported_markets(self) -> list[dict]:
        """Get list of all supported markets."""
        markets = []
        for code, config in self.MARKET_CONFIGS.items():
            markets.append({
                "code": code,
                "name": config.get("market_name", code),
                "region": config.get("region", "global"),
            })
        return markets
