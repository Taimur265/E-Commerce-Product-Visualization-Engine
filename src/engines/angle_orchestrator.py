"""
Dynamic Angle Orchestrator

Plans camera movements and angles that reveal product features progressively.
"""
from typing import Optional
from dataclasses import dataclass, field
import structlog

logger = structlog.get_logger()


@dataclass
class CameraShot:
    """Individual camera shot configuration."""
    shot_name: str
    shot_type: str  # establishing, feature, detail, glory
    duration: float  # seconds

    # Camera position
    camera_angle: str  # front, side, top, low, hero
    camera_distance: str  # close, medium, wide

    # Movement
    movement_type: Optional[str] = None  # static, pan, orbit, dolly, zoom
    movement_speed: str = "medium"
    movement_direction: Optional[str] = None

    # Focus
    focus_point: str = "product_center"
    depth_of_field: str = "medium"

    # Purpose
    purpose: str = ""
    features_to_show: list = field(default_factory=list)


@dataclass
class CameraSequence:
    """Complete camera sequence for a product video."""
    total_duration: float
    shots: list[CameraShot] = field(default_factory=list)
    transitions: list[str] = field(default_factory=list)
    narrative_flow: str = "introduction_to_detail"


class DynamicAngleOrchestrator:
    """
    Plans camera movements and shot sequences for product videos.
    """

    # Standard shot types
    SHOT_TEMPLATES = {
        "establishing": {
            "camera_angle": "hero",
            "camera_distance": "wide",
            "movement_type": "static",
            "depth_of_field": "deep",
            "purpose": "Introduce the product",
        },
        "orbit_360": {
            "camera_angle": "eye_level",
            "camera_distance": "medium",
            "movement_type": "orbit",
            "movement_speed": "slow",
            "depth_of_field": "medium",
            "purpose": "Show all angles",
        },
        "feature_highlight": {
            "camera_angle": "varies",
            "camera_distance": "close",
            "movement_type": "dolly",
            "depth_of_field": "shallow",
            "purpose": "Highlight specific features",
        },
        "detail_closeup": {
            "camera_angle": "macro",
            "camera_distance": "close",
            "movement_type": "static",
            "depth_of_field": "shallow",
            "purpose": "Show texture and detail",
        },
        "glory_shot": {
            "camera_angle": "hero",
            "camera_distance": "medium",
            "movement_type": "slow_zoom_out",
            "depth_of_field": "medium",
            "purpose": "Final impressive view",
        },
        "action_shot": {
            "camera_angle": "dynamic",
            "camera_distance": "medium",
            "movement_type": "tracking",
            "movement_speed": "fast",
            "depth_of_field": "medium",
            "purpose": "Show product in use",
        },
        "lifestyle_context": {
            "camera_angle": "natural",
            "camera_distance": "wide",
            "movement_type": "dolly",
            "depth_of_field": "deep",
            "purpose": "Show product in context",
        },
        "top_down": {
            "camera_angle": "top",
            "camera_distance": "medium",
            "movement_type": "static",
            "depth_of_field": "medium",
            "purpose": "Overhead view",
        },
        "low_angle": {
            "camera_angle": "low",
            "camera_distance": "medium",
            "movement_type": "static",
            "depth_of_field": "medium",
            "purpose": "Dramatic perspective",
        },
    }

    # Category-specific shot sequences
    CATEGORY_SEQUENCES = {
        "apparel": [
            ("establishing", 3),
            ("orbit_360", 5),
            ("detail_closeup", 3),
            ("lifestyle_context", 4),
        ],
        "footwear": [
            ("establishing", 2),
            ("orbit_360", 4),
            ("detail_closeup", 3),
            ("low_angle", 2),
            ("action_shot", 4),
        ],
        "jewelry": [
            ("establishing", 2),
            ("orbit_360", 4),
            ("detail_closeup", 4),
            ("glory_shot", 3),
        ],
        "electronics": [
            ("establishing", 3),
            ("orbit_360", 4),
            ("feature_highlight", 4),
            ("action_shot", 4),
        ],
        "furniture": [
            ("lifestyle_context", 4),
            ("establishing", 3),
            ("orbit_360", 4),
            ("detail_closeup", 2),
            ("glory_shot", 2),
        ],
        "kitchen": [
            ("establishing", 2),
            ("orbit_360", 3),
            ("action_shot", 5),
            ("detail_closeup", 2),
            ("glory_shot", 3),
        ],
        "beauty": [
            ("establishing", 2),
            ("detail_closeup", 4),
            ("action_shot", 4),
            ("glory_shot", 3),
        ],
        "bags": [
            ("establishing", 3),
            ("orbit_360", 4),
            ("detail_closeup", 3),
            ("action_shot", 3),
            ("glory_shot", 2),
        ],
        "watches": [
            ("establishing", 2),
            ("orbit_360", 4),
            ("detail_closeup", 4),
            ("glory_shot", 3),
        ],
    }

    # Narrative flows
    NARRATIVE_FLOWS = {
        "introduction_to_detail": {
            "description": "Start wide, end with details",
            "shot_order": ["establishing", "orbit", "features", "details"],
        },
        "detail_to_context": {
            "description": "Start with details, reveal context",
            "shot_order": ["details", "features", "establishing", "context"],
        },
        "action_focused": {
            "description": "Emphasize product in use",
            "shot_order": ["establishing", "action", "features", "glory"],
        },
        "360_showcase": {
            "description": "Full rotation emphasis",
            "shot_order": ["establishing", "orbit", "details", "glory"],
        },
        "storytelling": {
            "description": "Context to product to detail",
            "shot_order": ["context", "establishing", "features", "glory"],
        },
    }

    def __init__(self):
        """Initialize the Dynamic Angle Orchestrator."""
        self.logger = logger.bind(engine="angle_orchestrator")

    async def create_sequence(
        self,
        product_characteristics: dict,
        duration: int = 15,
        narrative_style: Optional[str] = None
    ) -> CameraSequence:
        """
        Create a camera sequence for product visualization.

        Args:
            product_characteristics: Product analysis results
            duration: Target video duration in seconds
            narrative_style: Optional preferred narrative flow

        Returns:
            CameraSequence with planned shots
        """
        self.logger.info(
            "creating_sequence",
            category=product_characteristics.get("category"),
            duration=duration
        )

        category = product_characteristics.get("category", "general")

        # Get category-specific sequence or default
        shot_sequence = self.CATEGORY_SEQUENCES.get(
            category,
            [
                ("establishing", 3),
                ("orbit_360", 5),
                ("feature_highlight", 4),
                ("glory_shot", 3),
            ]
        )

        # Adjust durations to match target
        total_planned = sum(d for _, d in shot_sequence)
        scale_factor = duration / total_planned

        # Build shots
        shots = []
        for shot_type, base_duration in shot_sequence:
            shot_duration = base_duration * scale_factor
            shot = self._create_shot(
                shot_type,
                shot_duration,
                product_characteristics
            )
            shots.append(shot)

        # Determine transitions
        transitions = self._plan_transitions(shots)

        # Determine narrative flow
        if not narrative_style:
            narrative_style = self._determine_narrative(product_characteristics)

        return CameraSequence(
            total_duration=duration,
            shots=shots,
            transitions=transitions,
            narrative_flow=narrative_style,
        )

    def _create_shot(
        self,
        shot_type: str,
        duration: float,
        characteristics: dict
    ) -> CameraShot:
        """Create a camera shot configuration."""
        template = self.SHOT_TEMPLATES.get(shot_type, self.SHOT_TEMPLATES["establishing"])

        # Get features to highlight
        features = characteristics.get("key_features", [])

        shot = CameraShot(
            shot_name=f"{shot_type}_{int(duration)}s",
            shot_type=shot_type.split("_")[0],
            duration=duration,
            camera_angle=template["camera_angle"],
            camera_distance=template["camera_distance"],
            movement_type=template.get("movement_type"),
            movement_speed=template.get("movement_speed", "medium"),
            depth_of_field=template.get("depth_of_field", "medium"),
            purpose=template["purpose"],
            features_to_show=features[:2] if shot_type == "feature_highlight" else [],
        )

        return shot

    def _plan_transitions(self, shots: list[CameraShot]) -> list[str]:
        """Plan transitions between shots."""
        transitions = []

        for i in range(len(shots) - 1):
            current = shots[i]
            next_shot = shots[i + 1]

            # Determine transition based on shot types
            if current.movement_type == "orbit" and next_shot.shot_type == "detail":
                transitions.append("smooth_zoom")
            elif current.camera_distance == "wide" and next_shot.camera_distance == "close":
                transitions.append("push_in")
            elif current.shot_type == "action" and next_shot.shot_type == "glory":
                transitions.append("slow_dissolve")
            else:
                transitions.append("cut")

        return transitions

    def _determine_narrative(self, characteristics: dict) -> str:
        """Determine best narrative flow for product."""
        viz_reqs = characteristics.get("visualization_requirements", {})

        if viz_reqs.get("primary_view_type") == "action":
            return "action_focused"
        elif viz_reqs.get("primary_view_type") == "lifestyle":
            return "storytelling"
        elif viz_reqs.get("show_360_rotation"):
            return "360_showcase"
        else:
            return "introduction_to_detail"

    async def generate_shot_prompts(
        self,
        sequence: CameraSequence,
        product_name: str
    ) -> list[dict]:
        """
        Generate VEO prompts for each shot in the sequence.

        Args:
            sequence: Camera sequence
            product_name: Name of the product

        Returns:
            List of shot prompts with timing
        """
        prompts = []

        for i, shot in enumerate(sequence.shots):
            prompt = self._build_shot_prompt(shot, product_name)

            prompts.append({
                "shot_number": i + 1,
                "shot_name": shot.shot_name,
                "duration": shot.duration,
                "prompt": prompt,
                "camera_instruction": self._get_camera_instruction(shot),
            })

        return prompts

    def _build_shot_prompt(self, shot: CameraShot, product_name: str) -> str:
        """Build prompt for a single shot."""
        parts = []

        # Camera angle description
        angle_descriptions = {
            "hero": "hero angle view",
            "front": "front view",
            "side": "side profile view",
            "top": "top-down view",
            "low": "low angle dramatic view",
            "eye_level": "eye level view",
            "macro": "extreme close-up",
            "dynamic": "dynamic camera angle",
            "natural": "natural perspective",
        }

        parts.append(f"{product_name}")
        parts.append(angle_descriptions.get(shot.camera_angle, ""))

        # Distance
        if shot.camera_distance == "close":
            parts.append("close-up shot")
        elif shot.camera_distance == "wide":
            parts.append("wide shot showing full product")

        # Movement
        if shot.movement_type == "orbit":
            parts.append("camera slowly orbiting around the product")
        elif shot.movement_type == "dolly":
            parts.append("camera dolly movement")
        elif shot.movement_type == "zoom":
            parts.append("smooth zoom")
        elif shot.movement_type == "tracking":
            parts.append("camera tracking the action")

        # Depth of field
        if shot.depth_of_field == "shallow":
            parts.append("with shallow depth of field and bokeh background")

        return ", ".join(filter(None, parts))

    def _get_camera_instruction(self, shot: CameraShot) -> str:
        """Get camera movement instruction for VEO."""
        instructions = []

        if shot.movement_type:
            instructions.append(f"Movement: {shot.movement_type}")

        if shot.movement_speed:
            instructions.append(f"Speed: {shot.movement_speed}")

        instructions.append(f"Distance: {shot.camera_distance}")
        instructions.append(f"Angle: {shot.camera_angle}")

        return " | ".join(instructions)

    async def customize_for_features(
        self,
        sequence: CameraSequence,
        features_to_highlight: list[str]
    ) -> CameraSequence:
        """
        Customize sequence to highlight specific product features.

        Args:
            sequence: Base camera sequence
            features_to_highlight: Features to emphasize

        Returns:
            Modified sequence with feature highlights
        """
        # Find or add feature highlight shots
        feature_shots_added = False

        for shot in sequence.shots:
            if shot.shot_type in ["feature", "detail"]:
                shot.features_to_show = features_to_highlight[:2]
                feature_shots_added = True

        # Add feature shots if not present
        if not feature_shots_added and features_to_highlight:
            feature_shot = CameraShot(
                shot_name="feature_highlight_custom",
                shot_type="feature",
                duration=3.0,
                camera_angle="varies",
                camera_distance="close",
                movement_type="dolly",
                depth_of_field="shallow",
                purpose="Highlight requested features",
                features_to_show=features_to_highlight[:3],
            )

            # Insert before glory shot
            sequence.shots.insert(-1, feature_shot)

        return sequence

    async def create_comparison_sequence(
        self,
        products: list[dict],
        duration: int = 20
    ) -> CameraSequence:
        """
        Create sequence for comparing multiple products.

        Args:
            products: List of products to compare
            duration: Total duration

        Returns:
            CameraSequence for comparison video
        """
        shots = []
        duration_per_product = duration / (len(products) + 1)  # +1 for comparison shot

        # Individual product shots
        for i, product in enumerate(products):
            shot = CameraShot(
                shot_name=f"product_{i+1}_showcase",
                shot_type="establishing",
                duration=duration_per_product,
                camera_angle="hero",
                camera_distance="medium",
                movement_type="orbit",
                purpose=f"Showcase product {i+1}",
            )
            shots.append(shot)

        # Side-by-side comparison shot
        comparison_shot = CameraShot(
            shot_name="comparison_shot",
            shot_type="comparison",
            duration=duration_per_product,
            camera_angle="front",
            camera_distance="wide",
            movement_type="static",
            purpose="Side-by-side comparison",
        )
        shots.append(comparison_shot)

        return CameraSequence(
            total_duration=duration,
            shots=shots,
            transitions=["dissolve"] * (len(shots) - 1),
            narrative_flow="comparison",
        )
