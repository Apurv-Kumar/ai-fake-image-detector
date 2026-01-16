from fastapi import APIRouter, HTTPException
from ...models.request import DetectionRequest, BatchDetectionRequest
from ...models.response import DetectionResponse
from ...services.detection_engine import DetectionEngine

router = APIRouter(prefix="/detect", tags=["detection"])

# Create a shared detection engine instance
_detection_engine = None


def get_detection_engine() -> DetectionEngine:
    """Get or create the detection engine singleton."""
    global _detection_engine
    if _detection_engine is None:
        _detection_engine = DetectionEngine()
    return _detection_engine


@router.post(
    "",
    response_model=DetectionResponse,
    summary="Detect AI-generated image",
    description="""
    Analyze a single image to determine if it's AI-generated.

    Provide either an image URL or base64-encoded image data.
    The API will return a confidence score and recommendation.

    **Risk Levels:**
    - `low` (score 0-0.30): Likely a real image, auto-approve
    - `medium` (score 0.30-0.60): Uncertain, recommend human review
    - `high` (score 0.60-0.85): Likely AI-generated, flag for review
    - `critical` (score 0.85-1.0): Very likely AI-generated, auto-reject
    """
)
async def detect_image(request: DetectionRequest) -> DetectionResponse:
    """
    Analyze a single image for AI generation.
    """
    engine = get_detection_engine()
    result = await engine.detect(request)

    if result.error:
        # Still return result but with error information
        return result

    return result


@router.post(
    "/batch",
    response_model=list[DetectionResponse],
    summary="Batch detect AI-generated images",
    description="""
    Analyze multiple images in a single request (max 10).

    Each image is processed independently and returns its own result.
    """
)
async def detect_batch(request: BatchDetectionRequest) -> list[DetectionResponse]:
    """
    Analyze multiple images for AI generation.
    """
    engine = get_detection_engine()

    results = []
    for image_request in request.images:
        result = await engine.detect(image_request)
        results.append(result)

    return results
