from fastapi import APIRouter
from ...models.response import HealthResponse
from ...services.detection_engine import DetectionEngine

router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "",
    response_model=HealthResponse,
    summary="Health check",
    description="Check the health status of the API and its dependencies."
)
async def health_check() -> HealthResponse:
    """
    Check API health and external service status.
    """
    engine = DetectionEngine()
    services = await engine.health_check()

    # Overall status is healthy if at least forensic (local) is working
    is_healthy = services.get("forensic", False)

    return HealthResponse(
        status="healthy" if is_healthy else "degraded",
        version="1.0.0",
        services=services
    )
