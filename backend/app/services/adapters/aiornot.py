import httpx
import base64
from .base import BaseAdapter, AdapterResult
from ...utils.logging import get_logger

logger = get_logger(__name__)


class AIOrNotAdapter(BaseAdapter):
    """
    Adapter for AI or Not detection API.

    AI or Not provides simple binary detection with confidence scores.
    API Documentation: https://www.aiornot.com/docs
    """

    BASE_URL = "https://api.aiornot.com/v1/reports/image"

    @property
    def name(self) -> str:
        return "aiornot"

    async def detect(self, image_bytes: bytes) -> AdapterResult:
        """
        Analyze an image using AI or Not detection.

        Args:
            image_bytes: Raw image bytes to analyze

        Returns:
            AdapterResult with AI generation score
        """
        if not self.api_key:
            logger.warning("AI or Not API key not configured, returning mock result")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error="AI or Not API key not configured"
            )

        try:
            # AI or Not accepts base64 encoded images
            image_base64 = base64.b64encode(image_bytes).decode("utf-8")

            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "object": f"data:image/jpeg;base64,{image_base64}"
                }

                response = await client.post(
                    self.BASE_URL,
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                # Parse AI or Not response
                score, confidence = self._extract_scores(data)

                return AdapterResult(
                    score=score,
                    confidence=confidence,
                    raw_response=data
                )

        except httpx.HTTPStatusError as e:
            logger.error(f"AI or Not API HTTP error: {e.response.status_code}")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error=f"HTTP error: {e.response.status_code}"
            )
        except Exception as e:
            logger.error(f"AI or Not API error: {e}")
            return AdapterResult(
                score=0.0,
                confidence=0.0,
                error=str(e)
            )

    def _extract_scores(self, data: dict) -> tuple[float, float]:
        """
        Extract detection score and confidence from AI or Not response.

        AI or Not response structure:
        {
            "report": {
                "verdict": "ai" or "human",
                "ai": { "confidence": 0.95 },
                "human": { "confidence": 0.05 }
            }
        }
        """
        try:
            report = data.get("report", {})

            # Get AI confidence as the score
            ai_data = report.get("ai", {})
            ai_confidence = ai_data.get("confidence", 0.0)

            # Confidence in the result is based on how decisive the verdict is
            human_confidence = report.get("human", {}).get("confidence", 0.0)
            result_confidence = abs(ai_confidence - human_confidence)

            return ai_confidence, result_confidence

        except Exception as e:
            logger.warning(f"Error parsing AI or Not response: {e}")
            return 0.0, 0.0

    async def health_check(self) -> bool:
        """Check if AI or Not API is accessible."""
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient() as client:
                headers = {"Authorization": f"Bearer {self.api_key}"}
                # Check API status
                response = await client.get(
                    "https://api.aiornot.com/v1/status",
                    headers=headers,
                    timeout=10.0
                )
                return response.status_code in [200, 404]  # 404 on status is OK
        except Exception:
            return False
