import httpx
from typing import Optional
from .base import BaseAdapter, AdapterResult
from ...utils.logging import get_logger

logger = get_logger(__name__)


class HiveAdapter(BaseAdapter):
    """
    Adapter for Hive Moderation AI detection API.

    Hive detects AI-generated images from DALL-E, Midjourney, Stable Diffusion, etc.
    API Documentation: https://docs.thehive.ai
    """

    BASE_URL = "https://api.thehive.ai/api/v2/task/sync"

    @property
    def name(self) -> str:
        return "hive"

    async def detect(self, image_bytes: bytes) -> AdapterResult:
        """
        Analyze an image using Hive AI detection.

        Args:
            image_bytes: Raw image bytes to analyze

        Returns:
            AdapterResult with AI generation score
        """
        if not self.api_key:
            logger.warning("Hive API key not configured, returning mock result")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error="Hive API key not configured"
            )

        try:
            async with httpx.AsyncClient() as client:
                # Hive expects multipart form data with the image
                files = {"media": ("image.jpg", image_bytes, "image/jpeg")}
                headers = {"Authorization": f"Token {self.api_key}"}

                response = await client.post(
                    self.BASE_URL,
                    files=files,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                # Parse Hive response
                # Hive returns various classifications, we look for AI-generated content
                score = self._extract_ai_score(data)

                return AdapterResult(
                    score=score,
                    confidence=0.85,  # Hive is generally reliable
                    raw_response=data
                )

        except httpx.HTTPStatusError as e:
            logger.error(f"Hive API HTTP error: {e.response.status_code}")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error=f"HTTP error: {e.response.status_code}"
            )
        except Exception as e:
            logger.error(f"Hive API error: {e}")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error=str(e)
            )

    def _extract_ai_score(self, data: dict) -> float:
        """
        Extract AI generation score from Hive response.

        Hive response structure includes various model outputs.
        We look for the AI-generated content classification.
        """
        try:
            # Navigate Hive's nested response structure
            status = data.get("status", [])
            if not status:
                return 0.0

            for item in status:
                response = item.get("response", {})
                output = response.get("output", [])

                for result in output:
                    classes = result.get("classes", [])
                    for cls in classes:
                        # Look for AI-generated class
                        class_name = cls.get("class", "").lower()
                        if "ai_generated" in class_name or "synthetic" in class_name:
                            return cls.get("score", 0.0)

            # If no specific AI class found, return 0
            return 0.0

        except Exception as e:
            logger.warning(f"Error parsing Hive response: {e}")
            return 0.0

    async def health_check(self) -> bool:
        """Check if Hive API is accessible."""
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient() as client:
                # Simple request to check API key validity
                headers = {"Authorization": f"Token {self.api_key}"}
                response = await client.get(
                    "https://api.thehive.ai/api/v2/user/info",
                    headers=headers,
                    timeout=10.0
                )
                return response.status_code == 200
        except Exception:
            return False
