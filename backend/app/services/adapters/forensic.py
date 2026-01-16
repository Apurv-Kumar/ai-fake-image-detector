from io import BytesIO
from PIL import Image
from PIL.ExifTags import TAGS
from .base import BaseAdapter, AdapterResult
from ...utils.logging import get_logger

logger = get_logger(__name__)


class ForensicAnalyzer(BaseAdapter):
    """
    Basic forensic analysis for AI-generated image detection.

    This performs lightweight checks that don't require external APIs:
    - EXIF metadata analysis (AI images often lack proper EXIF)
    - Image dimension patterns
    - Compression artifact analysis

    Note: This is a supplementary check, not a primary detection method.
    """

    def __init__(self, api_key: str = ""):
        # Forensic analyzer doesn't need an API key
        super().__init__(api_key)

    @property
    def name(self) -> str:
        return "forensic"

    async def detect(self, image_bytes: bytes) -> AdapterResult:
        """
        Perform forensic analysis on an image.

        Args:
            image_bytes: Raw image bytes to analyze

        Returns:
            AdapterResult with forensic score
        """
        try:
            img = Image.open(BytesIO(image_bytes))

            # Run various forensic checks
            exif_score = self._analyze_exif(img)
            dimension_score = self._analyze_dimensions(img)
            format_score = self._analyze_format(img)

            # Weighted combination of forensic indicators
            # These are weak signals, so we weight them conservatively
            combined_score = (
                exif_score * 0.4 +
                dimension_score * 0.3 +
                format_score * 0.3
            )

            return AdapterResult(
                score=combined_score,
                confidence=0.3,  # Low confidence - forensics alone isn't reliable
                raw_response={
                    "exif_score": exif_score,
                    "dimension_score": dimension_score,
                    "format_score": format_score
                }
            )

        except Exception as e:
            logger.error(f"Forensic analysis error: {e}")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error=str(e)
            )

    def _analyze_exif(self, img: Image.Image) -> float:
        """
        Analyze EXIF metadata.

        AI-generated images typically have minimal or no EXIF data.
        Real camera photos usually have camera model, date, GPS, etc.
        """
        try:
            exif_data = img._getexif()

            if exif_data is None:
                # No EXIF data - slightly suspicious but not conclusive
                return 0.4

            # Count meaningful EXIF tags
            meaningful_tags = 0
            camera_indicators = ["Make", "Model", "DateTime", "GPSInfo"]

            for tag_id, value in exif_data.items():
                tag_name = TAGS.get(tag_id, str(tag_id))
                if tag_name in camera_indicators:
                    meaningful_tags += 1

            if meaningful_tags >= 2:
                # Has camera metadata - likely a real photo
                return 0.1
            elif meaningful_tags == 1:
                return 0.25
            else:
                # Has EXIF but no camera indicators
                return 0.35

        except Exception:
            # Can't read EXIF - neutral
            return 0.3

    def _analyze_dimensions(self, img: Image.Image) -> float:
        """
        Analyze image dimensions.

        Many AI generators produce images at specific resolutions:
        - 512x512, 768x768 (Stable Diffusion)
        - 1024x1024 (DALL-E)
        - Various aspect ratios at power-of-2 dimensions
        """
        width, height = img.size

        # Common AI generation dimensions
        ai_dimensions = [
            (512, 512), (768, 768), (1024, 1024),
            (1024, 576), (576, 1024),  # 16:9
            (1152, 896), (896, 1152),  # Midjourney
            (1024, 1792), (1792, 1024),  # DALL-E 3
        ]

        if (width, height) in ai_dimensions:
            return 0.6  # Suspicious but not conclusive

        # Check for power-of-2 dimensions
        if (width & (width - 1) == 0) and (height & (height - 1) == 0):
            return 0.4

        # Check for common AI aspect ratios
        aspect_ratio = width / height
        ai_ratios = [1.0, 1.5, 0.667, 1.778, 0.5625]  # 1:1, 3:2, 2:3, 16:9, 9:16

        for ratio in ai_ratios:
            if abs(aspect_ratio - ratio) < 0.01:
                return 0.35

        # Unusual dimensions - likely a real photo
        return 0.2

    def _analyze_format(self, img: Image.Image) -> float:
        """
        Analyze image format and color mode.

        AI images are often in specific formats and color modes.
        """
        # PNG with RGB is common for AI generations
        if img.format == "PNG" and img.mode == "RGB":
            return 0.4

        # JPEG with standard modes is typical for photos
        if img.format == "JPEG":
            return 0.2

        # WEBP is increasingly used for AI images
        if img.format == "WEBP":
            return 0.35

        return 0.3

    async def health_check(self) -> bool:
        """Forensic analyzer is always available."""
        return True
