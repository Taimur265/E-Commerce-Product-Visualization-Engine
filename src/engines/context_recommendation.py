"""
Context Recommendation Engine

Recommends appropriate visualization contexts based on product type and target market.
"""
from typing import Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()


@dataclass
class ContextRecommendation:
    """Recommended visualization context."""
    context_id: str
    context_name: str
    context_type: str  # studio, lifestyle, action, detail

    # Environment settings
    environment: str
    environment_style: str
    background_color: Optional[str] = None

    # Lighting
    lighting_setup: str
    lighting_mood: str

    # Props and elements
    props: list = field(default_factory=list)

    # Camera
    camera_style: str = "professional"

    # Score
    relevance_score: float = 0.0
    reason: str = ""


class ContextRecommendationEngine:
    """
    Recommends visualization contexts based on product characteristics
    and target market.
    """

    # Predefined context templates
    CONTEXT_TEMPLATES = {
        # Studio contexts
        "studio_minimal": {
            "context_type": "studio",
            "environment": "studio",
            "environment_style": "minimal",
            "lighting_setup": "three_point",
            "lighting_mood": "clean",
            "camera_style": "professional",
        },
        "studio_dramatic": {
            "context_type": "studio",
            "environment": "studio",
            "environment_style": "dramatic",
            "lighting_setup": "spotlight",
            "lighting_mood": "dramatic",
            "camera_style": "cinematic",
        },
        "studio_bright": {
            "context_type": "studio",
            "environment": "studio",
            "environment_style": "airy",
            "lighting_setup": "softbox",
            "lighting_mood": "bright",
            "camera_style": "commercial",
        },

        # Lifestyle contexts - Living spaces
        "modern_living_room": {
            "context_type": "lifestyle",
            "environment": "living_room",
            "environment_style": "modern",
            "lighting_setup": "natural",
            "lighting_mood": "warm",
            "props": ["sofa", "coffee_table", "plants"],
            "camera_style": "lifestyle",
        },
        "cozy_living_room": {
            "context_type": "lifestyle",
            "environment": "living_room",
            "environment_style": "cozy",
            "lighting_setup": "warm_ambient",
            "lighting_mood": "cozy",
            "props": ["blankets", "candles", "books"],
            "camera_style": "lifestyle",
        },
        "minimalist_space": {
            "context_type": "lifestyle",
            "environment": "living_room",
            "environment_style": "minimalist",
            "lighting_setup": "natural",
            "lighting_mood": "clean",
            "props": [],
            "camera_style": "architectural",
        },

        # Lifestyle contexts - Kitchen
        "modern_kitchen": {
            "context_type": "lifestyle",
            "environment": "kitchen",
            "environment_style": "modern",
            "lighting_setup": "task_ambient",
            "lighting_mood": "functional",
            "props": ["countertop", "utensils", "ingredients"],
            "camera_style": "lifestyle",
        },
        "rustic_kitchen": {
            "context_type": "lifestyle",
            "environment": "kitchen",
            "environment_style": "rustic",
            "lighting_setup": "warm_natural",
            "lighting_mood": "warm",
            "props": ["wooden_elements", "herbs", "ceramics"],
            "camera_style": "lifestyle",
        },

        # Lifestyle contexts - Bedroom
        "serene_bedroom": {
            "context_type": "lifestyle",
            "environment": "bedroom",
            "environment_style": "serene",
            "lighting_setup": "soft_natural",
            "lighting_mood": "peaceful",
            "props": ["bedding", "pillows", "nightstand"],
            "camera_style": "lifestyle",
        },

        # Lifestyle contexts - Bathroom
        "spa_bathroom": {
            "context_type": "lifestyle",
            "environment": "bathroom",
            "environment_style": "spa",
            "lighting_setup": "soft_ambient",
            "lighting_mood": "relaxing",
            "props": ["towels", "plants", "candles"],
            "camera_style": "lifestyle",
        },

        # Lifestyle contexts - Office
        "home_office": {
            "context_type": "lifestyle",
            "environment": "office",
            "environment_style": "modern",
            "lighting_setup": "task_natural",
            "lighting_mood": "productive",
            "props": ["desk", "chair", "monitor", "plants"],
            "camera_style": "lifestyle",
        },

        # Lifestyle contexts - Outdoor
        "outdoor_urban": {
            "context_type": "lifestyle",
            "environment": "outdoor",
            "environment_style": "urban",
            "lighting_setup": "natural_daylight",
            "lighting_mood": "energetic",
            "props": ["street_elements"],
            "camera_style": "street",
        },
        "outdoor_nature": {
            "context_type": "lifestyle",
            "environment": "outdoor",
            "environment_style": "nature",
            "lighting_setup": "golden_hour",
            "lighting_mood": "natural",
            "props": ["greenery", "natural_elements"],
            "camera_style": "lifestyle",
        },

        # Fashion contexts
        "fashion_editorial": {
            "context_type": "lifestyle",
            "environment": "studio",
            "environment_style": "editorial",
            "lighting_setup": "fashion",
            "lighting_mood": "dramatic",
            "props": [],
            "camera_style": "fashion",
        },
        "fashion_street": {
            "context_type": "lifestyle",
            "environment": "outdoor",
            "environment_style": "street",
            "lighting_setup": "natural",
            "lighting_mood": "authentic",
            "props": [],
            "camera_style": "street",
        },

        # Action contexts
        "action_sports": {
            "context_type": "action",
            "environment": "outdoor",
            "environment_style": "athletic",
            "lighting_setup": "natural_bright",
            "lighting_mood": "energetic",
            "props": ["sports_equipment"],
            "camera_style": "action",
        },
        "action_fitness": {
            "context_type": "action",
            "environment": "gym",
            "environment_style": "modern",
            "lighting_setup": "bright_even",
            "lighting_mood": "motivating",
            "props": ["gym_equipment"],
            "camera_style": "action",
        },

        # Detail contexts
        "macro_detail": {
            "context_type": "detail",
            "environment": "studio",
            "environment_style": "minimal",
            "lighting_setup": "ring_light",
            "lighting_mood": "revealing",
            "props": [],
            "camera_style": "macro",
        },
        "texture_focus": {
            "context_type": "detail",
            "environment": "studio",
            "environment_style": "textured_background",
            "lighting_setup": "raking_light",
            "lighting_mood": "textural",
            "props": [],
            "camera_style": "detail",
        },
    }

    # Category to context mapping
    CATEGORY_CONTEXTS = {
        "apparel": [
            "fashion_editorial",
            "fashion_street",
            "studio_bright",
            "outdoor_urban",
        ],
        "footwear": [
            "studio_dramatic",
            "fashion_street",
            "action_sports",
            "outdoor_urban",
        ],
        "jewelry": [
            "macro_detail",
            "studio_dramatic",
            "fashion_editorial",
        ],
        "electronics": [
            "home_office",
            "studio_minimal",
            "modern_living_room",
        ],
        "furniture": [
            "modern_living_room",
            "minimalist_space",
            "cozy_living_room",
        ],
        "home_decor": [
            "modern_living_room",
            "minimalist_space",
            "serene_bedroom",
        ],
        "kitchen": [
            "modern_kitchen",
            "rustic_kitchen",
            "studio_bright",
        ],
        "beauty": [
            "spa_bathroom",
            "macro_detail",
            "studio_bright",
        ],
        "sports": [
            "action_sports",
            "action_fitness",
            "outdoor_nature",
        ],
        "bags": [
            "fashion_street",
            "fashion_editorial",
            "outdoor_urban",
        ],
        "watches": [
            "studio_dramatic",
            "macro_detail",
            "fashion_editorial",
        ],
    }

    # Price point styling
    PRICE_POINT_STYLES = {
        "budget": {
            "lighting_mood_modifier": "bright",
            "environment_style_modifier": "casual",
        },
        "mid": {
            "lighting_mood_modifier": "balanced",
            "environment_style_modifier": "modern",
        },
        "premium": {
            "lighting_mood_modifier": "dramatic",
            "environment_style_modifier": "luxurious",
        },
        "luxury": {
            "lighting_mood_modifier": "cinematic",
            "environment_style_modifier": "exclusive",
        },
    }

    def __init__(self):
        """Initialize the Context Recommendation Engine."""
        self.logger = logger.bind(engine="context_recommendation")

    async def recommend_contexts(
        self,
        product_characteristics: dict,
        target_market: Optional[dict] = None,
        num_recommendations: int = 3
    ) -> list[ContextRecommendation]:
        """
        Recommend visualization contexts for a product.

        Args:
            product_characteristics: Product analysis from ProductIntelligenceEngine
            target_market: Optional target market information
            num_recommendations: Number of contexts to recommend

        Returns:
            List of context recommendations sorted by relevance
        """
        self.logger.info(
            "recommending_contexts",
            category=product_characteristics.get("category"),
            num_recommendations=num_recommendations
        )

        # Get category-specific contexts
        category = product_characteristics.get("category", "general")
        context_ids = self.CATEGORY_CONTEXTS.get(
            category,
            ["studio_minimal", "studio_bright", "modern_living_room"]
        )

        # Build recommendations
        recommendations = []

        for context_id in context_ids[:num_recommendations * 2]:  # Get extras for filtering
            template = self.CONTEXT_TEMPLATES.get(context_id)
            if not template:
                continue

            # Create recommendation
            recommendation = ContextRecommendation(
                context_id=context_id,
                context_name=context_id.replace("_", " ").title(),
                context_type=template["context_type"],
                environment=template["environment"],
                environment_style=template["environment_style"],
                lighting_setup=template["lighting_setup"],
                lighting_mood=template["lighting_mood"],
                props=template.get("props", []),
                camera_style=template.get("camera_style", "professional"),
            )

            # Calculate relevance score
            score, reason = self._calculate_relevance(
                recommendation,
                product_characteristics,
                target_market
            )
            recommendation.relevance_score = score
            recommendation.reason = reason

            recommendations.append(recommendation)

        # Sort by relevance and return top N
        recommendations.sort(key=lambda x: x.relevance_score, reverse=True)
        return recommendations[:num_recommendations]

    def _calculate_relevance(
        self,
        recommendation: ContextRecommendation,
        characteristics: dict,
        target_market: Optional[dict]
    ) -> tuple[float, str]:
        """Calculate relevance score for a context recommendation."""

        score = 0.5  # Base score
        reasons = []

        # Match visualization requirements
        viz_reqs = characteristics.get("visualization_requirements", {})

        # Context type match
        primary_type = viz_reqs.get("primary_view_type", "studio")
        if recommendation.context_type == primary_type:
            score += 0.2
            reasons.append(f"Matches {primary_type} view type")

        # Environment match
        if viz_reqs.get("requires_environment"):
            env_type = viz_reqs.get("environment_type", "")
            if env_type in recommendation.environment:
                score += 0.15
                reasons.append(f"Matches {env_type} environment")

        # Lighting match
        material_props = characteristics.get("material_properties", {})
        if material_props.get("has_reflection"):
            if "dramatic" in recommendation.lighting_mood:
                score += 0.1
                reasons.append("Dramatic lighting for reflective material")
        elif material_props.get("has_texture"):
            if "revealing" in recommendation.lighting_mood or "textural" in recommendation.lighting_mood:
                score += 0.1
                reasons.append("Revealing lighting for textured material")

        # Price point adjustment
        if target_market:
            price_point = target_market.get("price_point", "mid")
            style_modifier = self.PRICE_POINT_STYLES.get(
                price_point, {}
            ).get("environment_style_modifier", "")

            if style_modifier and style_modifier in recommendation.environment_style:
                score += 0.05
                reasons.append(f"Matches {price_point} price point styling")

        # Cap at 1.0
        score = min(score, 1.0)

        return score, "; ".join(reasons) if reasons else "General recommendation"

    async def get_context_details(self, context_id: str) -> Optional[dict]:
        """Get full details for a specific context."""

        template = self.CONTEXT_TEMPLATES.get(context_id)
        if not template:
            return None

        return {
            "context_id": context_id,
            "context_name": context_id.replace("_", " ").title(),
            **template,
            "prompt_elements": self._generate_prompt_elements(context_id, template),
        }

    def _generate_prompt_elements(self, context_id: str, template: dict) -> dict:
        """Generate prompt elements for the context."""

        elements = {
            "environment_description": self._describe_environment(template),
            "lighting_description": self._describe_lighting(template),
            "mood_keywords": self._get_mood_keywords(template),
            "camera_keywords": self._get_camera_keywords(template),
        }

        return elements

    def _describe_environment(self, template: dict) -> str:
        """Generate environment description for prompt."""

        env = template["environment"]
        style = template["environment_style"]

        descriptions = {
            "studio": f"{style} studio setting",
            "living_room": f"{style} living room",
            "kitchen": f"{style} kitchen",
            "bedroom": f"{style} bedroom",
            "bathroom": f"{style} bathroom",
            "office": f"{style} home office",
            "outdoor": f"{style} outdoor setting",
            "gym": f"{style} fitness space",
        }

        return descriptions.get(env, f"{style} environment")

    def _describe_lighting(self, template: dict) -> str:
        """Generate lighting description for prompt."""

        setup = template["lighting_setup"]
        mood = template["lighting_mood"]

        return f"{mood} {setup} lighting"

    def _get_mood_keywords(self, template: dict) -> list[str]:
        """Get mood keywords for the context."""

        mood_keywords = {
            "clean": ["clean", "crisp", "professional"],
            "dramatic": ["dramatic", "bold", "striking"],
            "warm": ["warm", "inviting", "cozy"],
            "cozy": ["cozy", "comfortable", "homey"],
            "peaceful": ["peaceful", "serene", "calm"],
            "relaxing": ["relaxing", "spa-like", "tranquil"],
            "productive": ["productive", "focused", "modern"],
            "energetic": ["energetic", "dynamic", "vibrant"],
            "authentic": ["authentic", "real", "natural"],
        }

        return mood_keywords.get(template["lighting_mood"], [])

    def _get_camera_keywords(self, template: dict) -> list[str]:
        """Get camera style keywords."""

        camera_keywords = {
            "professional": ["professional", "commercial"],
            "cinematic": ["cinematic", "film-like"],
            "commercial": ["commercial", "advertising"],
            "lifestyle": ["lifestyle", "editorial"],
            "architectural": ["architectural", "spatial"],
            "street": ["street", "candid"],
            "fashion": ["fashion", "editorial"],
            "action": ["action", "dynamic"],
            "macro": ["macro", "close-up"],
            "detail": ["detail", "close-up"],
        }

        return camera_keywords.get(template.get("camera_style", "professional"), [])

    async def customize_context(
        self,
        context_id: str,
        customizations: dict
    ) -> dict:
        """
        Customize a context template with user preferences.

        Args:
            context_id: Base context template ID
            customizations: User customizations to apply

        Returns:
            Customized context configuration
        """
        base_context = await self.get_context_details(context_id)
        if not base_context:
            return {}

        # Apply customizations
        for key, value in customizations.items():
            if key in base_context:
                base_context[key] = value

        # Regenerate prompt elements
        base_context["prompt_elements"] = self._generate_prompt_elements(
            context_id, base_context
        )

        return base_context

    async def get_contexts_for_campaign(
        self,
        campaign_theme: str,
        products: list[dict]
    ) -> dict:
        """
        Get cohesive contexts for a marketing campaign.

        Args:
            campaign_theme: Theme of the campaign (e.g., "summer", "holiday")
            products: List of products in the campaign

        Returns:
            Recommended contexts that work well together
        """
        # Theme-based context selection
        theme_contexts = {
            "summer": ["outdoor_nature", "outdoor_urban", "studio_bright"],
            "holiday": ["cozy_living_room", "studio_dramatic", "serene_bedroom"],
            "fitness": ["action_fitness", "action_sports", "studio_minimal"],
            "luxury": ["studio_dramatic", "fashion_editorial", "minimalist_space"],
            "casual": ["fashion_street", "modern_living_room", "outdoor_urban"],
        }

        contexts = theme_contexts.get(campaign_theme, ["studio_minimal"])

        return {
            "campaign_theme": campaign_theme,
            "recommended_contexts": contexts,
            "context_details": [
                await self.get_context_details(ctx)
                for ctx in contexts
            ],
        }
