"""
Lifestyle Integration System

Composites products into appropriate lifestyle settings while maintaining
realistic scale, lighting, and interactions.
"""
from typing import Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()


@dataclass
class LifestyleScene:
    """Configuration for a lifestyle scene."""
    scene_id: str
    scene_name: str
    scene_type: str  # indoor, outdoor, abstract

    # Environment
    environment: str
    style: str
    time_of_day: str = "day"
    season: Optional[str] = None

    # Lighting
    lighting_type: str = "natural"
    lighting_color_temp: int = 5500  # Kelvin
    ambient_intensity: float = 0.7

    # Props and elements
    props: list = field(default_factory=list)
    furniture: list = field(default_factory=list)
    decor: list = field(default_factory=list)

    # Colors and materials
    color_palette: list = field(default_factory=list)
    dominant_materials: list = field(default_factory=list)

    # Product placement
    placement_zones: list = field(default_factory=list)
    scale_references: list = field(default_factory=list)

    # Mood and style
    mood_keywords: list = field(default_factory=list)
    style_keywords: list = field(default_factory=list)


class LifestyleIntegrationSystem:
    """
    Integrates products into lifestyle contexts with realistic
    composition and lighting.
    """

    # Predefined lifestyle scenes
    LIFESTYLE_SCENES = {
        # Living spaces
        "modern_apartment": {
            "scene_type": "indoor",
            "environment": "living_room",
            "style": "modern",
            "lighting_type": "natural_window",
            "lighting_color_temp": 5500,
            "furniture": ["sofa", "coffee_table", "side_table", "bookshelf"],
            "decor": ["plants", "art", "books", "candles"],
            "color_palette": ["white", "gray", "natural_wood", "green_accent"],
            "dominant_materials": ["fabric", "wood", "glass", "metal"],
            "mood_keywords": ["clean", "sophisticated", "urban"],
        },
        "cozy_home": {
            "scene_type": "indoor",
            "environment": "living_room",
            "style": "cozy",
            "time_of_day": "evening",
            "lighting_type": "warm_ambient",
            "lighting_color_temp": 3200,
            "furniture": ["comfortable_sofa", "armchair", "ottoman"],
            "decor": ["blankets", "pillows", "candles", "string_lights"],
            "color_palette": ["cream", "tan", "rust", "forest_green"],
            "dominant_materials": ["fabric", "wool", "wood"],
            "mood_keywords": ["warm", "inviting", "comfortable"],
        },
        "minimalist_space": {
            "scene_type": "indoor",
            "environment": "living_room",
            "style": "minimalist",
            "lighting_type": "diffused_natural",
            "furniture": ["simple_sofa", "minimal_table"],
            "decor": ["single_plant", "simple_vase"],
            "color_palette": ["white", "black", "gray"],
            "dominant_materials": ["concrete", "metal", "glass"],
            "mood_keywords": ["clean", "focused", "intentional"],
        },
        "luxury_interior": {
            "scene_type": "indoor",
            "environment": "living_room",
            "style": "luxury",
            "lighting_type": "dramatic_accent",
            "lighting_color_temp": 4000,
            "furniture": ["designer_sofa", "marble_table", "statement_chair"],
            "decor": ["art_pieces", "sculptures", "designer_objects"],
            "color_palette": ["black", "gold", "cream", "deep_blue"],
            "dominant_materials": ["marble", "velvet", "brass", "leather"],
            "mood_keywords": ["luxurious", "sophisticated", "exclusive"],
        },

        # Kitchen scenes
        "modern_kitchen": {
            "scene_type": "indoor",
            "environment": "kitchen",
            "style": "modern",
            "lighting_type": "task_natural",
            "furniture": ["island", "cabinets", "countertops"],
            "decor": ["herbs", "utensil_holder", "cookbooks"],
            "props": ["cutting_board", "bowl_fruit", "kitchen_tools"],
            "color_palette": ["white", "stainless", "wood"],
            "dominant_materials": ["stone", "stainless_steel", "wood"],
            "mood_keywords": ["functional", "clean", "organized"],
        },
        "rustic_kitchen": {
            "scene_type": "indoor",
            "environment": "kitchen",
            "style": "rustic",
            "lighting_type": "warm_natural",
            "lighting_color_temp": 4000,
            "furniture": ["wooden_table", "open_shelving"],
            "decor": ["dried_herbs", "copper_pots", "ceramic_jars"],
            "color_palette": ["wood_tones", "cream", "copper"],
            "dominant_materials": ["wood", "copper", "ceramic"],
            "mood_keywords": ["homey", "traditional", "authentic"],
        },

        # Bedroom scenes
        "serene_bedroom": {
            "scene_type": "indoor",
            "environment": "bedroom",
            "style": "serene",
            "time_of_day": "morning",
            "lighting_type": "soft_natural",
            "furniture": ["bed", "nightstand", "dresser"],
            "decor": ["fresh_flowers", "books", "candles"],
            "color_palette": ["white", "soft_blue", "natural_linen"],
            "dominant_materials": ["cotton", "linen", "wood"],
            "mood_keywords": ["peaceful", "restful", "calm"],
        },

        # Bathroom scenes
        "spa_bathroom": {
            "scene_type": "indoor",
            "environment": "bathroom",
            "style": "spa",
            "lighting_type": "soft_ambient",
            "decor": ["towels", "candles", "plants", "stones"],
            "props": ["bath_products", "loofa", "soap"],
            "color_palette": ["white", "sage", "natural_stone"],
            "dominant_materials": ["marble", "ceramic", "glass"],
            "mood_keywords": ["relaxing", "luxurious", "clean"],
        },

        # Office scenes
        "home_office": {
            "scene_type": "indoor",
            "environment": "office",
            "style": "modern",
            "lighting_type": "task_natural",
            "furniture": ["desk", "chair", "bookshelf"],
            "decor": ["plants", "desk_accessories", "art"],
            "props": ["laptop", "notebook", "coffee_cup"],
            "color_palette": ["white", "wood", "black_accents"],
            "dominant_materials": ["wood", "metal", "leather"],
            "mood_keywords": ["productive", "focused", "organized"],
        },

        # Outdoor scenes
        "urban_street": {
            "scene_type": "outdoor",
            "environment": "city",
            "style": "urban",
            "time_of_day": "golden_hour",
            "lighting_type": "natural_golden",
            "decor": ["street_elements", "architecture"],
            "color_palette": ["gray", "brick", "green_trees"],
            "mood_keywords": ["dynamic", "energetic", "authentic"],
        },
        "nature_park": {
            "scene_type": "outdoor",
            "environment": "nature",
            "style": "natural",
            "time_of_day": "day",
            "lighting_type": "natural_dappled",
            "decor": ["trees", "grass", "flowers"],
            "color_palette": ["green", "brown", "blue_sky"],
            "mood_keywords": ["fresh", "natural", "healthy"],
        },
        "beach_setting": {
            "scene_type": "outdoor",
            "environment": "beach",
            "style": "coastal",
            "time_of_day": "golden_hour",
            "lighting_type": "natural_warm",
            "decor": ["sand", "water", "shells"],
            "color_palette": ["sand", "ocean_blue", "white"],
            "mood_keywords": ["relaxed", "vacation", "carefree"],
        },
    }

    # Product category to scene mapping
    CATEGORY_SCENES = {
        "furniture": ["modern_apartment", "cozy_home", "minimalist_space", "luxury_interior"],
        "home_decor": ["modern_apartment", "cozy_home", "serene_bedroom"],
        "kitchen": ["modern_kitchen", "rustic_kitchen"],
        "beauty": ["spa_bathroom", "serene_bedroom"],
        "electronics": ["home_office", "modern_apartment"],
        "apparel": ["urban_street", "modern_apartment", "nature_park"],
        "footwear": ["urban_street", "nature_park", "beach_setting"],
        "bags": ["urban_street", "modern_apartment", "nature_park"],
        "jewelry": ["luxury_interior", "serene_bedroom"],
        "sports": ["nature_park", "home_office"],
    }

    def __init__(self):
        """Initialize the Lifestyle Integration System."""
        self.logger = logger.bind(engine="lifestyle_integration")

    async def get_scene_recommendations(
        self,
        product_characteristics: dict,
        num_recommendations: int = 3
    ) -> list[LifestyleScene]:
        """
        Get lifestyle scene recommendations for a product.

        Args:
            product_characteristics: Product analysis results
            num_recommendations: Number of scenes to recommend

        Returns:
            List of recommended lifestyle scenes
        """
        self.logger.info(
            "recommending_scenes",
            category=product_characteristics.get("category")
        )

        category = product_characteristics.get("category", "general")

        # Get category-appropriate scenes
        scene_ids = self.CATEGORY_SCENES.get(
            category,
            ["modern_apartment", "minimalist_space", "home_office"]
        )

        scenes = []
        for scene_id in scene_ids[:num_recommendations]:
            scene = await self.get_scene(scene_id)
            if scene:
                scenes.append(scene)

        return scenes

    async def get_scene(self, scene_id: str) -> Optional[LifestyleScene]:
        """Get a specific lifestyle scene configuration."""

        scene_data = self.LIFESTYLE_SCENES.get(scene_id)
        if not scene_data:
            return None

        return LifestyleScene(
            scene_id=scene_id,
            scene_name=scene_id.replace("_", " ").title(),
            scene_type=scene_data.get("scene_type", "indoor"),
            environment=scene_data.get("environment", "living_room"),
            style=scene_data.get("style", "modern"),
            time_of_day=scene_data.get("time_of_day", "day"),
            lighting_type=scene_data.get("lighting_type", "natural"),
            lighting_color_temp=scene_data.get("lighting_color_temp", 5500),
            props=scene_data.get("props", []),
            furniture=scene_data.get("furniture", []),
            decor=scene_data.get("decor", []),
            color_palette=scene_data.get("color_palette", []),
            dominant_materials=scene_data.get("dominant_materials", []),
            mood_keywords=scene_data.get("mood_keywords", []),
        )

    async def create_composite_config(
        self,
        product_characteristics: dict,
        scene: LifestyleScene,
        placement_preferences: Optional[dict] = None
    ) -> dict:
        """
        Create configuration for compositing product into scene.

        Args:
            product_characteristics: Product analysis results
            scene: Lifestyle scene to use
            placement_preferences: Optional placement preferences

        Returns:
            Composite configuration for video generation
        """
        # Determine product placement
        placement = self._determine_placement(
            product_characteristics,
            scene,
            placement_preferences
        )

        # Calculate lighting adjustments
        lighting = self._calculate_lighting(
            product_characteristics,
            scene
        )

        # Determine scale references
        scale_refs = self._determine_scale_references(
            product_characteristics,
            scene
        )

        # Build prompt additions
        prompt_elements = self._build_scene_prompt(scene, placement)

        return {
            "scene": scene.__dict__,
            "placement": placement,
            "lighting": lighting,
            "scale_references": scale_refs,
            "prompt_elements": prompt_elements,
        }

    def _determine_placement(
        self,
        characteristics: dict,
        scene: LifestyleScene,
        preferences: Optional[dict]
    ) -> dict:
        """Determine optimal product placement in scene."""

        placement = {
            "position": "center",
            "height": "eye_level",
            "angle": "hero",
            "prominence": "primary",
        }

        # Adjust based on product size
        size_class = characteristics.get("size_class", "medium")

        if size_class in ["tiny", "small"]:
            placement["position"] = "foreground"
            placement["prominence"] = "detail_focus"
        elif size_class in ["large", "oversized"]:
            placement["position"] = "background_integrated"
            placement["height"] = "floor"

        # Adjust based on category
        category = characteristics.get("category", "general")

        if category == "furniture":
            placement["height"] = "floor"
            placement["angle"] = "three_quarter"
        elif category == "jewelry":
            placement["position"] = "closeup"
            placement["prominence"] = "macro_focus"

        # Apply preferences
        if preferences:
            placement.update(preferences)

        return placement

    def _calculate_lighting(
        self,
        characteristics: dict,
        scene: LifestyleScene
    ) -> dict:
        """Calculate lighting adjustments for product in scene."""

        material_props = characteristics.get("material_properties", {})

        lighting = {
            "match_scene": True,
            "color_temperature": scene.lighting_color_temp,
            "adjustments": [],
        }

        # Adjust for reflective materials
        if material_props.get("has_reflection"):
            lighting["adjustments"].append({
                "type": "reduce_highlights",
                "reason": "Control reflections on product"
            })

        # Adjust for textured materials
        if material_props.get("has_texture"):
            lighting["adjustments"].append({
                "type": "add_side_light",
                "reason": "Reveal texture details"
            })

        return lighting

    def _determine_scale_references(
        self,
        characteristics: dict,
        scene: LifestyleScene
    ) -> list:
        """Determine scale reference objects."""

        size_class = characteristics.get("size_class", "medium")

        # Small products need scale references
        if size_class in ["tiny", "small"]:
            # Use scene props as references
            return scene.props[:2] if scene.props else ["hand", "coin"]

        return []

    def _build_scene_prompt(
        self,
        scene: LifestyleScene,
        placement: dict
    ) -> dict:
        """Build prompt elements for the lifestyle scene."""

        # Environment description
        env_desc = f"{scene.style} {scene.environment}"

        # Lighting description
        lighting_desc = f"{scene.lighting_type} lighting"
        if scene.time_of_day != "day":
            lighting_desc += f", {scene.time_of_day}"

        # Mood description
        mood_desc = ", ".join(scene.mood_keywords) if scene.mood_keywords else ""

        # Materials and colors
        materials = ", ".join(scene.dominant_materials) if scene.dominant_materials else ""

        return {
            "environment": env_desc,
            "lighting": lighting_desc,
            "mood": mood_desc,
            "materials": materials,
            "full_prompt": f"in a {env_desc}, {lighting_desc}, {mood_desc} atmosphere",
        }

    async def customize_scene(
        self,
        scene_id: str,
        customizations: dict
    ) -> LifestyleScene:
        """
        Customize a lifestyle scene with specific preferences.

        Args:
            scene_id: Base scene ID
            customizations: Customization parameters

        Returns:
            Customized scene
        """
        scene = await self.get_scene(scene_id)
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")

        # Apply customizations
        for key, value in customizations.items():
            if hasattr(scene, key):
                setattr(scene, key, value)

        return scene

    async def match_product_colors(
        self,
        product_colors: list,
        scene: LifestyleScene
    ) -> dict:
        """
        Analyze color compatibility between product and scene.

        Args:
            product_colors: Product's dominant colors
            scene: Lifestyle scene

        Returns:
            Color compatibility analysis
        """
        scene_palette = scene.color_palette

        compatibility = {
            "score": 0.7,  # Base compatibility
            "complementary_colors": [],
            "potential_clashes": [],
            "recommendations": [],
        }

        # In production, implement actual color theory analysis
        compatibility["recommendations"].append(
            "Product colors work well with scene palette"
        )

        return compatibility
