"""
Product Intelligence Engine

Analyzes product data to build comprehensive understanding of each product's
characteristics, use cases, and visualization requirements.
"""
import asyncio
from typing import Any, Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()


@dataclass
class ProductCharacteristics:
    """Extracted product characteristics."""
    category: str
    subcategory: Optional[str] = None
    product_type: str = "general"

    # Physical properties
    is_wearable: bool = False
    is_usable: bool = False
    is_decorative: bool = False
    is_consumable: bool = False

    # Size classification
    size_class: str = "medium"  # tiny, small, medium, large, oversized

    # Material properties
    primary_material: Optional[str] = None
    material_properties: dict = field(default_factory=dict)

    # Usage context
    usage_contexts: list = field(default_factory=list)
    target_demographics: list = field(default_factory=list)

    # Visualization requirements
    requires_human_model: bool = False
    requires_environment: bool = False
    requires_action_demo: bool = False

    # Key features to highlight
    key_features: list = field(default_factory=list)
    selling_points: list = field(default_factory=list)


@dataclass
class VisualizationRequirements:
    """Requirements for product visualization."""
    primary_view_type: str = "studio"  # studio, lifestyle, action, detail
    recommended_duration: int = 15
    camera_movements: list = field(default_factory=list)
    lighting_style: str = "neutral"
    background_type: str = "solid"

    # Model requirements
    model_type: Optional[str] = None  # person, hand, mannequin
    model_demographics: dict = field(default_factory=dict)

    # Environment
    environment_type: Optional[str] = None
    environment_style: Optional[str] = None

    # Interactions
    interactions: list = field(default_factory=list)

    # Special requirements
    show_scale_reference: bool = False
    show_detail_closeups: bool = True
    show_360_rotation: bool = True


class ProductIntelligenceEngine:
    """
    Analyzes product information to understand characteristics and
    determine visualization requirements.
    """

    # Category to characteristics mapping
    CATEGORY_MAPPINGS = {
        "apparel": {
            "is_wearable": True,
            "requires_human_model": True,
            "primary_view_type": "lifestyle",
            "usage_contexts": ["wearing", "styling", "outfit"],
        },
        "footwear": {
            "is_wearable": True,
            "requires_human_model": True,
            "primary_view_type": "lifestyle",
            "usage_contexts": ["walking", "running", "styling"],
        },
        "jewelry": {
            "is_wearable": True,
            "requires_human_model": True,
            "size_class": "tiny",
            "primary_view_type": "detail",
            "usage_contexts": ["wearing", "gift"],
        },
        "electronics": {
            "is_usable": True,
            "requires_action_demo": True,
            "primary_view_type": "action",
            "usage_contexts": ["using", "setup", "features"],
        },
        "furniture": {
            "is_decorative": True,
            "requires_environment": True,
            "size_class": "large",
            "primary_view_type": "lifestyle",
            "usage_contexts": ["room", "interior", "living"],
        },
        "home_decor": {
            "is_decorative": True,
            "requires_environment": True,
            "primary_view_type": "lifestyle",
            "usage_contexts": ["room", "styling", "interior"],
        },
        "kitchen": {
            "is_usable": True,
            "requires_action_demo": True,
            "requires_environment": True,
            "primary_view_type": "action",
            "usage_contexts": ["cooking", "kitchen", "food"],
        },
        "beauty": {
            "is_consumable": True,
            "size_class": "small",
            "primary_view_type": "detail",
            "usage_contexts": ["application", "beauty", "skincare"],
        },
        "toys": {
            "is_usable": True,
            "requires_action_demo": True,
            "primary_view_type": "action",
            "usage_contexts": ["playing", "children", "fun"],
        },
        "sports": {
            "is_usable": True,
            "requires_action_demo": True,
            "requires_human_model": True,
            "primary_view_type": "action",
            "usage_contexts": ["sports", "exercise", "outdoor"],
        },
        "bags": {
            "is_wearable": True,
            "requires_human_model": True,
            "primary_view_type": "lifestyle",
            "usage_contexts": ["carrying", "travel", "fashion"],
        },
        "watches": {
            "is_wearable": True,
            "requires_human_model": True,
            "size_class": "small",
            "primary_view_type": "detail",
            "usage_contexts": ["wearing", "fashion", "time"],
        },
    }

    # Material properties
    MATERIAL_PROPERTIES = {
        "fabric": {
            "has_drape": True,
            "has_texture": True,
            "light_interaction": "diffuse",
            "physics_type": "cloth",
        },
        "leather": {
            "has_texture": True,
            "light_interaction": "subtle_shine",
            "physics_type": "semi_rigid",
        },
        "metal": {
            "has_reflection": True,
            "light_interaction": "reflective",
            "physics_type": "rigid",
        },
        "plastic": {
            "light_interaction": "slight_shine",
            "physics_type": "rigid",
        },
        "glass": {
            "has_transparency": True,
            "has_reflection": True,
            "light_interaction": "transparent_reflective",
            "physics_type": "rigid",
        },
        "wood": {
            "has_texture": True,
            "light_interaction": "matte",
            "physics_type": "rigid",
        },
        "ceramic": {
            "light_interaction": "slight_shine",
            "physics_type": "rigid",
        },
    }

    def __init__(self):
        """Initialize the Product Intelligence Engine."""
        self.logger = logger.bind(engine="product_intelligence")

    async def analyze_product(
        self,
        product_data: dict,
        image_analysis: Optional[dict] = None
    ) -> dict:
        """
        Analyze a product and determine its characteristics and
        visualization requirements.

        Args:
            product_data: Product information from database
            image_analysis: Optional results from image analysis

        Returns:
            Complete analysis with characteristics and requirements
        """
        self.logger.info("analyzing_product", product_id=product_data.get("id"))

        # Extract characteristics
        characteristics = await self._extract_characteristics(product_data, image_analysis)

        # Determine visualization requirements
        requirements = await self._determine_visualization_requirements(
            characteristics, product_data, image_analysis
        )

        # Generate prompt suggestions
        prompt_suggestions = await self._generate_prompt_suggestions(
            characteristics, requirements, product_data
        )

        # Identify key selling points
        selling_points = await self._identify_selling_points(
            product_data, characteristics, image_analysis
        )

        return {
            "characteristics": characteristics.__dict__,
            "visualization_requirements": requirements.__dict__,
            "prompt_suggestions": prompt_suggestions,
            "selling_points": selling_points,
            "confidence_score": self._calculate_confidence(product_data, image_analysis),
        }

    async def _extract_characteristics(
        self,
        product_data: dict,
        image_analysis: Optional[dict]
    ) -> ProductCharacteristics:
        """Extract product characteristics from available data."""

        # Determine category
        category = self._determine_category(product_data)
        category_mapping = self.CATEGORY_MAPPINGS.get(category, {})

        # Initialize characteristics with category defaults
        characteristics = ProductCharacteristics(
            category=category,
            subcategory=product_data.get("subcategory"),
            product_type=product_data.get("product_type", "general"),
        )

        # Apply category mappings
        for key, value in category_mapping.items():
            if hasattr(characteristics, key):
                setattr(characteristics, key, value)

        # Determine size class
        characteristics.size_class = self._determine_size_class(product_data)

        # Extract material properties
        materials = product_data.get("materials", [])
        if materials:
            primary_material = materials[0].lower() if isinstance(materials[0], str) else materials[0]
            characteristics.primary_material = primary_material
            characteristics.material_properties = self.MATERIAL_PROPERTIES.get(
                primary_material, {}
            )

        # Extract from description
        description = product_data.get("description", "")
        characteristics.key_features = self._extract_features_from_text(description)

        # Use image analysis if available
        if image_analysis:
            if image_analysis.get("detected_objects"):
                characteristics.key_features.extend(
                    image_analysis["detected_objects"][:5]
                )

        return characteristics

    async def _determine_visualization_requirements(
        self,
        characteristics: ProductCharacteristics,
        product_data: dict,
        image_analysis: Optional[dict]
    ) -> VisualizationRequirements:
        """Determine how the product should be visualized."""

        requirements = VisualizationRequirements()

        # Set primary view type based on characteristics
        if characteristics.requires_human_model:
            requirements.primary_view_type = "lifestyle"
            requirements.model_type = "person"
        elif characteristics.requires_action_demo:
            requirements.primary_view_type = "action"
        elif characteristics.requires_environment:
            requirements.primary_view_type = "lifestyle"
        else:
            requirements.primary_view_type = "studio"

        # Determine duration based on complexity
        if characteristics.requires_action_demo:
            requirements.recommended_duration = 20
        elif len(characteristics.key_features) > 5:
            requirements.recommended_duration = 20
        else:
            requirements.recommended_duration = 15

        # Set camera movements
        requirements.camera_movements = self._determine_camera_movements(
            characteristics, product_data
        )

        # Set lighting style based on material
        if characteristics.material_properties.get("has_reflection"):
            requirements.lighting_style = "dramatic"
        elif characteristics.material_properties.get("has_texture"):
            requirements.lighting_style = "textured"
        else:
            requirements.lighting_style = "neutral"

        # Set background
        if characteristics.requires_environment:
            requirements.background_type = "environment"
            requirements.environment_type = self._suggest_environment(
                characteristics, product_data
            )
        else:
            requirements.background_type = "gradient"

        # Model demographics based on target market
        if requirements.model_type:
            requirements.model_demographics = self._suggest_model_demographics(
                product_data
            )

        # Determine interactions
        requirements.interactions = self._determine_interactions(
            characteristics, product_data
        )

        # Scale reference for size ambiguity
        if characteristics.size_class in ["tiny", "small"]:
            requirements.show_scale_reference = True

        return requirements

    async def _generate_prompt_suggestions(
        self,
        characteristics: ProductCharacteristics,
        requirements: VisualizationRequirements,
        product_data: dict
    ) -> list[str]:
        """Generate video generation prompt suggestions."""

        prompts = []
        product_name = product_data.get("name", "product")

        # Primary prompt
        primary_prompt = self._build_primary_prompt(
            product_name, characteristics, requirements
        )
        prompts.append(primary_prompt)

        # Alternative prompts
        if requirements.primary_view_type == "lifestyle":
            prompts.append(
                f"Studio showcase of {product_name} with dramatic lighting, "
                f"rotating slowly to show all angles and details"
            )
        else:
            prompts.append(
                f"{product_name} shown in natural environment, "
                f"demonstrating everyday use"
            )

        # Feature-focused prompt
        if characteristics.key_features:
            features = ", ".join(characteristics.key_features[:3])
            prompts.append(
                f"Close-up detail shots of {product_name} highlighting {features}"
            )

        return prompts

    def _build_primary_prompt(
        self,
        product_name: str,
        characteristics: ProductCharacteristics,
        requirements: VisualizationRequirements
    ) -> str:
        """Build the primary video generation prompt."""

        parts = []

        # Opening
        if requirements.primary_view_type == "lifestyle":
            if characteristics.is_wearable:
                parts.append(f"Model wearing {product_name}")
            else:
                parts.append(f"{product_name} in stylish environment")
        elif requirements.primary_view_type == "action":
            parts.append(f"{product_name} being used")
        else:
            parts.append(f"Professional showcase of {product_name}")

        # Lighting
        parts.append(f"with {requirements.lighting_style} lighting")

        # Camera movement
        if requirements.camera_movements:
            movement = requirements.camera_movements[0]
            parts.append(f"camera {movement}")

        # Material emphasis
        if characteristics.material_properties.get("has_texture"):
            parts.append("emphasizing texture and material quality")
        elif characteristics.material_properties.get("has_reflection"):
            parts.append("showing beautiful reflections and shine")

        return ", ".join(parts)

    async def _identify_selling_points(
        self,
        product_data: dict,
        characteristics: ProductCharacteristics,
        image_analysis: Optional[dict]
    ) -> list[dict]:
        """Identify key selling points to highlight in video."""

        selling_points = []

        # Price point
        price = product_data.get("price", 0)
        compare_price = product_data.get("compare_at_price")
        if compare_price and price < compare_price:
            selling_points.append({
                "type": "value",
                "point": "discounted_price",
                "emphasis": "high"
            })

        # Material quality
        if characteristics.primary_material in ["leather", "silk", "cashmere"]:
            selling_points.append({
                "type": "quality",
                "point": f"premium_{characteristics.primary_material}",
                "emphasis": "high"
            })

        # Brand
        brand = product_data.get("brand")
        if brand:
            selling_points.append({
                "type": "brand",
                "point": brand,
                "emphasis": "medium"
            })

        # Features from description
        for feature in characteristics.key_features[:3]:
            selling_points.append({
                "type": "feature",
                "point": feature,
                "emphasis": "medium"
            })

        return selling_points

    def _determine_category(self, product_data: dict) -> str:
        """Determine product category from available data."""

        # Check explicit category
        if category := product_data.get("category"):
            category_lower = category.lower()
            for known_cat in self.CATEGORY_MAPPINGS:
                if known_cat in category_lower:
                    return known_cat

        # Check tags
        tags = product_data.get("tags", [])
        for tag in tags:
            tag_lower = tag.lower()
            for known_cat in self.CATEGORY_MAPPINGS:
                if known_cat in tag_lower:
                    return known_cat

        # Check product name/description
        name = product_data.get("name", "").lower()
        description = product_data.get("description", "").lower()
        text = f"{name} {description}"

        # Simple keyword matching
        category_keywords = {
            "apparel": ["shirt", "dress", "pants", "jacket", "sweater", "top", "blouse"],
            "footwear": ["shoe", "boot", "sneaker", "sandal", "heel"],
            "jewelry": ["ring", "necklace", "bracelet", "earring", "pendant"],
            "electronics": ["phone", "laptop", "tablet", "camera", "headphone"],
            "furniture": ["chair", "table", "sofa", "desk", "bed", "cabinet"],
            "kitchen": ["pan", "pot", "knife", "blender", "mixer", "cookware"],
            "beauty": ["cream", "serum", "lipstick", "mascara", "foundation"],
            "bags": ["bag", "purse", "backpack", "tote", "clutch"],
            "watches": ["watch", "timepiece"],
        }

        for cat, keywords in category_keywords.items():
            if any(kw in text for kw in keywords):
                return cat

        return "general"

    def _determine_size_class(self, product_data: dict) -> str:
        """Determine size classification from dimensions/weight."""

        dimensions = product_data.get("dimensions", {})
        weight = product_data.get("weight", 0)

        # Calculate volume if dimensions available
        if all(k in dimensions for k in ["length", "width", "height"]):
            volume = (
                dimensions["length"] *
                dimensions["width"] *
                dimensions["height"]
            )

            if volume < 100:
                return "tiny"
            elif volume < 1000:
                return "small"
            elif volume < 50000:
                return "medium"
            elif volume < 500000:
                return "large"
            else:
                return "oversized"

        # Use weight as fallback
        if weight:
            if weight < 0.1:
                return "tiny"
            elif weight < 0.5:
                return "small"
            elif weight < 5:
                return "medium"
            elif weight < 30:
                return "large"
            else:
                return "oversized"

        return "medium"

    def _extract_features_from_text(self, text: str) -> list[str]:
        """Extract key features from product description."""

        features = []

        # Common feature indicators
        feature_patterns = [
            "features",
            "includes",
            "with",
            "made from",
            "crafted",
            "designed",
        ]

        text_lower = text.lower()

        # Simple extraction (in production, use NLP)
        for pattern in feature_patterns:
            if pattern in text_lower:
                # Extract words following the pattern
                idx = text_lower.find(pattern)
                snippet = text_lower[idx:idx+100]
                words = snippet.split()[:10]
                features.extend([w.strip(",.;:") for w in words if len(w) > 3])

        return list(set(features))[:10]

    def _determine_camera_movements(
        self,
        characteristics: ProductCharacteristics,
        product_data: dict
    ) -> list[str]:
        """Determine appropriate camera movements."""

        movements = []

        # 360 rotation for most products
        if characteristics.size_class not in ["oversized"]:
            movements.append("orbit")

        # Zoom for detail products
        if characteristics.size_class in ["tiny", "small"]:
            movements.append("zoom_in")

        # Pan for large products
        if characteristics.size_class in ["large", "oversized"]:
            movements.append("pan")

        # Dolly for lifestyle
        if characteristics.requires_environment:
            movements.append("dolly")

        return movements

    def _suggest_environment(
        self,
        characteristics: ProductCharacteristics,
        product_data: dict
    ) -> str:
        """Suggest appropriate environment for product."""

        category = characteristics.category

        environment_map = {
            "furniture": "modern_living_room",
            "home_decor": "stylish_interior",
            "kitchen": "modern_kitchen",
            "beauty": "bathroom_vanity",
            "electronics": "home_office",
            "sports": "outdoor_setting",
        }

        return environment_map.get(category, "neutral_studio")

    def _suggest_model_demographics(self, product_data: dict) -> dict:
        """Suggest model demographics based on target market."""

        # Default diverse representation
        return {
            "age_range": "25-35",
            "gender": "neutral",
            "diversity": True,
        }

    def _determine_interactions(
        self,
        characteristics: ProductCharacteristics,
        product_data: dict
    ) -> list[str]:
        """Determine how product should interact in video."""

        interactions = []

        if characteristics.is_wearable:
            interactions.extend(["wearing", "adjusting", "showing_fit"])

        if characteristics.is_usable:
            interactions.extend(["demonstrating", "operating"])

        if characteristics.material_properties.get("has_drape"):
            interactions.append("fabric_movement")

        if characteristics.requires_action_demo:
            interactions.append("action_sequence")

        return interactions

    def _calculate_confidence(
        self,
        product_data: dict,
        image_analysis: Optional[dict]
    ) -> float:
        """Calculate confidence score for the analysis."""

        score = 0.5  # Base score

        # More data = higher confidence
        if product_data.get("description"):
            score += 0.1
        if product_data.get("materials"):
            score += 0.1
        if product_data.get("dimensions"):
            score += 0.1
        if product_data.get("brand"):
            score += 0.05
        if image_analysis:
            score += 0.15

        return min(score, 1.0)

    async def batch_analyze(
        self,
        products: list[dict],
        image_analyses: Optional[dict[str, dict]] = None
    ) -> list[dict]:
        """
        Analyze multiple products in parallel.

        Args:
            products: List of product data dictionaries
            image_analyses: Optional dict mapping product_id to image analysis

        Returns:
            List of analysis results
        """
        tasks = []
        for product in products:
            product_id = str(product.get("id", ""))
            image_analysis = (
                image_analyses.get(product_id) if image_analyses else None
            )
            tasks.append(self.analyze_product(product, image_analysis))

        return await asyncio.gather(*tasks)
