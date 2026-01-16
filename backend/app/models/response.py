from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    """Risk level classification for detected images."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Recommendation(str, Enum):
    """Recommended action based on detection results."""
    APPROVE = "approve"
    REVIEW = "review"
    REJECT = "reject"


class DetectionScores(BaseModel):
    """Individual scores from each detection source."""

    hive_score: Optional[float] = Field(
        default=None,
        description="Score from Hive AI detection (0-1)",
        ge=0,
        le=1
    )
    aiornot_score: Optional[float] = Field(
        default=None,
        description="Score from AI or Not detection (0-1)",
        ge=0,
        le=1
    )
    forensic_score: Optional[float] = Field(
        default=None,
        description="Score from forensic analysis (0-1)",
        ge=0,
        le=1
    )
    aggregated: float = Field(
        ...,
        description="Weighted aggregate score (0-1)",
        ge=0,
        le=1
    )


class DetectionResponse(BaseModel):
    """Response model for image detection results."""

    request_id: str = Field(
        ...,
        description="Unique identifier for this detection request"
    )
    is_ai_generated: bool = Field(
        ...,
        description="Whether the image is likely AI-generated"
    )
    confidence: float = Field(
        ...,
        description="Confidence score (0-1, higher = more likely AI)",
        ge=0,
        le=1
    )
    risk_level: RiskLevel = Field(
        ...,
        description="Risk classification based on confidence"
    )
    scores: DetectionScores = Field(
        ...,
        description="Individual scores from each detection source"
    )
    recommendation: Recommendation = Field(
        ...,
        description="Recommended action"
    )
    processing_time_ms: int = Field(
        ...,
        description="Time taken to process the request in milliseconds"
    )
    analyzed_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when analysis was performed"
    )
    error: Optional[str] = Field(
        default=None,
        description="Error message if detection failed"
    )


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(default="healthy")
    version: str = Field(default="1.0.0")
    services: dict[str, bool] = Field(
        default_factory=dict,
        description="Status of external services"
    )
