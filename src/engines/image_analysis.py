"""
Image Analysis Engine

Analyzes product images to extract visual information for video generation.
"""
import asyncio
import base64
from io import BytesIO
from typing import Any, Optional
from dataclasses import dataclass, field
import structlog
from PIL import Image
import numpy as np

logger = structlog.get_logger()


@dataclass
class ImageAnalysisResult:
    """Results from image analysis."""
    # Basic properties
    width: int
    height: int
    aspect_ratio: float
    file_size: int = 0

    # Color analysis
    dominant_colors: list = field(default_factory=list)
    color_palette: list = field(default_factory=list)
    brightness: float = 0.5
    contrast: float = 0.5
    saturation: float = 0.5

    # Object detection
    detected_objects: list = field(default_factory=list)
    main_subject_bbox: Optional[dict] = None
    background_type: str = "unknown"

    # Texture and material
    texture_features: dict = field(default_factory=dict)
    material_guess: Optional[str] = None

    # Quality metrics
    sharpness: float = 0.5
    noise_level: float = 0.0
    quality_score: float = 0.5

    # Composition
    composition_type: str = "center"
    has_transparency: bool = False
    is_product_isolated: bool = False


class ImageAnalysisEngine:
    """
    Analyzes product images to extract visual features for video generation.
    """

    def __init__(self):
        """Initialize the Image Analysis Engine."""
        self.logger = logger.bind(engine="image_analysis")

    async def analyze_image(
        self,
        image_source: str | bytes,
        detailed: bool = True
    ) -> ImageAnalysisResult:
        """
        Analyze a product image.

        Args:
            image_source: URL, file path, or bytes of the image
            detailed: Whether to perform detailed analysis

        Returns:
            ImageAnalysisResult with extracted features
        """
        self.logger.info("analyzing_image", detailed=detailed)

        # Load image
        image = await self._load_image(image_source)

        # Basic analysis
        result = ImageAnalysisResult(
            width=image.width,
            height=image.height,
            aspect_ratio=image.width / image.height,
        )

        # Perform analyses in parallel
        analyses = await asyncio.gather(
            self._analyze_colors(image),
            self._analyze_composition(image),
            self._analyze_quality(image),
            self._detect_objects(image) if detailed else asyncio.sleep(0),
            self._analyze_texture(image) if detailed else asyncio.sleep(0),
        )

        # Merge results
        color_analysis, composition, quality = analyses[0], analyses[1], analyses[2]

        result.dominant_colors = color_analysis.get("dominant_colors", [])
        result.color_palette = color_analysis.get("palette", [])
        result.brightness = color_analysis.get("brightness", 0.5)
        result.contrast = color_analysis.get("contrast", 0.5)
        result.saturation = color_analysis.get("saturation", 0.5)

        result.composition_type = composition.get("type", "center")
        result.has_transparency = composition.get("has_transparency", False)
        result.is_product_isolated = composition.get("is_isolated", False)
        result.background_type = composition.get("background_type", "unknown")

        result.sharpness = quality.get("sharpness", 0.5)
        result.noise_level = quality.get("noise", 0.0)
        result.quality_score = quality.get("score", 0.5)

        if detailed:
            objects = analyses[3]
            texture = analyses[4]

            if objects:
                result.detected_objects = objects.get("objects", [])
                result.main_subject_bbox = objects.get("main_bbox")

            if texture:
                result.texture_features = texture.get("features", {})
                result.material_guess = texture.get("material")

        return result

    async def _load_image(self, source: str | bytes) -> Image.Image:
        """Load image from various sources."""
        if isinstance(source, bytes):
            return Image.open(BytesIO(source))
        elif source.startswith(("http://", "https://")):
            # In production, use httpx to fetch
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(source)
                return Image.open(BytesIO(response.content))
        else:
            return Image.open(source)

    async def _analyze_colors(self, image: Image.Image) -> dict:
        """Analyze color properties of the image."""
        # Convert to RGB if needed
        if image.mode != "RGB":
            image = image.convert("RGB")

        # Resize for faster processing
        thumb = image.copy()
        thumb.thumbnail((150, 150))

        # Get pixel data
        pixels = np.array(thumb)

        # Calculate brightness
        brightness = np.mean(pixels) / 255

        # Calculate contrast
        contrast = np.std(pixels) / 128

        # Calculate saturation (simple approach)
        r, g, b = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]
        max_rgb = np.maximum(np.maximum(r, g), b)
        min_rgb = np.minimum(np.minimum(r, g), b)
        saturation = np.mean((max_rgb - min_rgb) / (max_rgb + 1))

        # Extract dominant colors using k-means-like approach
        dominant_colors = await self._extract_dominant_colors(pixels)

        return {
            "dominant_colors": dominant_colors,
            "palette": dominant_colors[:5],
            "brightness": float(brightness),
            "contrast": float(min(contrast, 1.0)),
            "saturation": float(saturation),
        }

    async def _extract_dominant_colors(self, pixels: np.ndarray, n_colors: int = 5) -> list:
        """Extract dominant colors from pixel array."""
        # Reshape to list of pixels
        pixels_flat = pixels.reshape(-1, 3)

        # Simple color quantization
        # In production, use sklearn KMeans or similar
        colors = []

        # Divide color space into buckets
        quantized = (pixels_flat // 32) * 32 + 16

        # Find unique colors and their counts
        unique, counts = np.unique(
            quantized, axis=0, return_counts=True
        )

        # Sort by frequency
        sorted_indices = np.argsort(-counts)

        for idx in sorted_indices[:n_colors]:
            color = unique[idx]
            percentage = counts[idx] / len(pixels_flat)
            colors.append({
                "rgb": [int(c) for c in color],
                "hex": "#{:02x}{:02x}{:02x}".format(*color),
                "percentage": float(percentage),
            })

        return colors

    async def _analyze_composition(self, image: Image.Image) -> dict:
        """Analyze image composition."""
        # Check for transparency
        has_transparency = image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        )

        # Analyze background
        background_type = "complex"
        is_isolated = False

        if has_transparency:
            # Check if product is isolated on transparent background
            if image.mode == "RGBA":
                alpha = np.array(image)[:, :, 3]
                edge_alpha = np.concatenate([
                    alpha[0, :], alpha[-1, :],
                    alpha[:, 0], alpha[:, -1]
                ])
                if np.mean(edge_alpha) < 10:  # Mostly transparent edges
                    is_isolated = True
                    background_type = "transparent"
        else:
            # Check for solid background
            img_array = np.array(image.convert("RGB"))
            edges = np.concatenate([
                img_array[0, :], img_array[-1, :],
                img_array[:, 0], img_array[:, -1]
            ])
            edge_std = np.std(edges)
            if edge_std < 20:
                background_type = "solid"
                is_isolated = True
            elif edge_std < 50:
                background_type = "gradient"

        # Determine composition type
        composition_type = "center"  # Default

        if image.width > image.height * 1.5:
            composition_type = "landscape"
        elif image.height > image.width * 1.5:
            composition_type = "portrait"

        return {
            "type": composition_type,
            "has_transparency": has_transparency,
            "is_isolated": is_isolated,
            "background_type": background_type,
        }

    async def _analyze_quality(self, image: Image.Image) -> dict:
        """Analyze image quality metrics."""
        # Convert to grayscale for analysis
        gray = image.convert("L")
        gray_array = np.array(gray)

        # Sharpness using Laplacian variance
        laplacian = np.array([
            [0, 1, 0],
            [1, -4, 1],
            [0, 1, 0]
        ])

        from scipy import ndimage
        try:
            edges = ndimage.convolve(gray_array.astype(float), laplacian)
            sharpness = np.var(edges) / 1000
            sharpness = min(sharpness, 1.0)
        except ImportError:
            # Fallback without scipy
            sharpness = 0.5

        # Noise estimation (simplified)
        noise = np.std(gray_array[::2, ::2] - gray_array[1::2, 1::2]) / 255
        noise = min(noise, 1.0)

        # Overall quality score
        quality_score = (
            0.4 * sharpness +
            0.3 * (1 - noise) +
            0.3 * min(image.width * image.height / 1000000, 1.0)  # Resolution
        )

        return {
            "sharpness": float(sharpness),
            "noise": float(noise),
            "score": float(quality_score),
        }

    async def _detect_objects(self, image: Image.Image) -> dict:
        """
        Detect objects in the image.

        In production, this would use a vision API like Google Cloud Vision
        or a local model.
        """
        # Placeholder - in production use actual object detection
        return {
            "objects": [],
            "main_bbox": {
                "x": 0.1,
                "y": 0.1,
                "width": 0.8,
                "height": 0.8
            }
        }

    async def _analyze_texture(self, image: Image.Image) -> dict:
        """Analyze texture features of the product."""
        gray = image.convert("L")
        gray_array = np.array(gray)

        # Simple texture metrics
        # In production, use GLCM or deep learning features

        # Local variance as texture measure
        local_var = np.var(gray_array)

        # Determine material guess based on texture
        material = None
        if local_var < 500:
            material = "smooth"
        elif local_var < 2000:
            material = "matte"
        else:
            material = "textured"

        return {
            "features": {
                "variance": float(local_var),
                "smoothness": float(1 / (1 + local_var)),
            },
            "material": material,
        }

    async def analyze_multiple_images(
        self,
        images: list[str | bytes],
        aggregate: bool = True
    ) -> dict:
        """
        Analyze multiple product images.

        Args:
            images: List of image sources
            aggregate: Whether to aggregate results

        Returns:
            Analysis results for all images
        """
        results = await asyncio.gather(*[
            self.analyze_image(img) for img in images
        ])

        if not aggregate:
            return {"images": [r.__dict__ for r in results]}

        # Aggregate results
        all_colors = []
        total_brightness = 0
        best_quality_idx = 0
        best_quality = 0

        for i, result in enumerate(results):
            all_colors.extend(result.dominant_colors)
            total_brightness += result.brightness

            if result.quality_score > best_quality:
                best_quality = result.quality_score
                best_quality_idx = i

        return {
            "images": [r.__dict__ for r in results],
            "aggregate": {
                "dominant_colors": all_colors[:10],
                "avg_brightness": total_brightness / len(results),
                "best_image_index": best_quality_idx,
                "best_quality_score": best_quality,
            }
        }

    async def compare_images(
        self,
        image1: str | bytes,
        image2: str | bytes
    ) -> dict:
        """
        Compare two product images for consistency.

        Useful for ensuring product images match across variants.
        """
        result1 = await self.analyze_image(image1, detailed=False)
        result2 = await self.analyze_image(image2, detailed=False)

        # Color similarity
        colors1 = set(c["hex"] for c in result1.dominant_colors)
        colors2 = set(c["hex"] for c in result2.dominant_colors)
        color_similarity = len(colors1 & colors2) / max(len(colors1 | colors2), 1)

        # Brightness similarity
        brightness_diff = abs(result1.brightness - result2.brightness)

        # Aspect ratio match
        aspect_match = abs(result1.aspect_ratio - result2.aspect_ratio) < 0.1

        return {
            "color_similarity": color_similarity,
            "brightness_difference": brightness_diff,
            "aspect_ratio_match": aspect_match,
            "overall_consistency": (
                0.4 * color_similarity +
                0.3 * (1 - brightness_diff) +
                0.3 * float(aspect_match)
            ),
        }
