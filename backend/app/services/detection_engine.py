import asyncio
import uuid
import time
from datetime import datetime, timezone
from typing import Optional

from ..config import get_settings
from ..models.request import DetectionRequest
from ..models.response import DetectionResponse, DetectionScores
from ..utils.image import get_image_bytes
from ..utils.logging import get_logger
from .adapters import HiveAdapter, AIOrNotAdapter, ForensicAnalyzer
from .aggregator import ScoreAggregator

logger = get_logger(__name__)


class DetectionEngine:
    """
    Main orchestrator for AI image detection.

    Coordinates multiple detection adapters, aggregates their scores,
    and produces a final detection result.
    """

    def __init__(
        self,
        hive_adapter: Optional[HiveAdapter] = None,
        aiornot_adapter: Optional[AIOrNotAdapter] = None,
        forensic_analyzer: Optional[ForensicAnalyzer] = None,
        aggregator: Optional[ScoreAggregator] = None
    ):
        """
        Initialize the detection engine.

        If adapters are not provided, they will be created from settings.
        """
        settings = get_settings()

        self.hive_adapter = hive_adapter or HiveAdapter(settings.hive_api_key)
        self.aiornot_adapter = aiornot_adapter or AIOrNotAdapter(settings.aiornot_api_key)
        self.forensic_analyzer = forensic_analyzer or ForensicAnalyzer()
        self.aggregator = aggregator or ScoreAggregator.from_settings()

    async def detect(self, request: DetectionRequest) -> DetectionResponse:
        """
        Perform AI detection on an image.

        Args:
            request: Detection request with image URL or base64 data

        Returns:
            DetectionResponse with aggregated results
        """
        request_id = str(uuid.uuid4())
        start_time = time.time()

        try:
            # Get image bytes
            image_bytes = await get_image_bytes(
                image_url=request.image_url,
                image_base64=request.image_base64
            )

            # Run all adapters concurrently
            hive_result, aiornot_result, forensic_result = await asyncio.gather(
                self.hive_adapter.detect(image_bytes),
                self.aiornot_adapter.detect(image_bytes),
                self.forensic_analyzer.detect(image_bytes),
                return_exceptions=True
            )

            # Extract scores, handling any exceptions
            hive_score = None
            aiornot_score = None
            forensic_score = None

            if not isinstance(hive_result, Exception) and hive_result.is_successful:
                hive_score = hive_result.score
            else:
                logger.warning(f"Hive detection failed: {hive_result}")

            if not isinstance(aiornot_result, Exception) and aiornot_result.is_successful:
                aiornot_score = aiornot_result.score
            else:
                logger.warning(f"AI or Not detection failed: {aiornot_result}")

            if not isinstance(forensic_result, Exception) and forensic_result.is_successful:
                forensic_score = forensic_result.score
            else:
                logger.warning(f"Forensic analysis failed: {forensic_result}")

            # Aggregate scores
            aggregated = self.aggregator.aggregate(
                hive_score=hive_score,
                aiornot_score=aiornot_score,
                forensic_score=forensic_score
            )

            processing_time = int((time.time() - start_time) * 1000)

            return DetectionResponse(
                request_id=request_id,
                is_ai_generated=aggregated.aggregated_score >= 0.5,
                confidence=1 - abs(0.5 - aggregated.aggregated_score) * 2,  # Higher near extremes
                risk_level=aggregated.risk_level,
                scores=DetectionScores(
                    hive_score=hive_score,
                    aiornot_score=aiornot_score,
                    forensic_score=forensic_score,
                    aggregated=aggregated.aggregated_score
                ),
                recommendation=aggregated.recommendation,
                processing_time_ms=processing_time,
                analyzed_at=datetime.now(timezone.utc)
            )

        except ValueError as e:
            # Image fetch/validation error
            processing_time = int((time.time() - start_time) * 1000)
            return DetectionResponse(
                request_id=request_id,
                is_ai_generated=False,
                confidence=0.0,
                risk_level=aggregated.risk_level if 'aggregated' in locals() else "medium",
                scores=DetectionScores(aggregated=0.0),
                recommendation="review",
                processing_time_ms=processing_time,
                analyzed_at=datetime.now(timezone.utc),
                error=str(e)
            )

        except Exception as e:
            logger.error(f"Detection error: {e}", exc_info=True)
            processing_time = int((time.time() - start_time) * 1000)
            return DetectionResponse(
                request_id=request_id,
                is_ai_generated=False,
                confidence=0.0,
                risk_level="medium",
                scores=DetectionScores(aggregated=0.0),
                recommendation="review",
                processing_time_ms=processing_time,
                analyzed_at=datetime.now(timezone.utc),
                error=f"Detection failed: {str(e)}"
            )

    async def health_check(self) -> dict[str, bool]:
        """
        Check health of all detection services.

        Returns:
            Dict mapping service name to health status
        """
        hive_healthy, aiornot_healthy, forensic_healthy = await asyncio.gather(
            self.hive_adapter.health_check(),
            self.aiornot_adapter.health_check(),
            self.forensic_analyzer.health_check(),
            return_exceptions=True
        )

        return {
            "hive": hive_healthy if isinstance(hive_healthy, bool) else False,
            "aiornot": aiornot_healthy if isinstance(aiornot_healthy, bool) else False,
            "forensic": forensic_healthy if isinstance(forensic_healthy, bool) else False
        }
