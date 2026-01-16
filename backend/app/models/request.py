from pydantic import BaseModel, Field, model_validator
from typing import Optional


class DetectionRequest(BaseModel):
    """Request model for single image detection."""

    image_url: Optional[str] = Field(
        default=None,
        description="URL of the image to analyze",
        examples=["https://example.com/food.jpg"]
    )
    image_base64: Optional[str] = Field(
        default=None,
        description="Base64 encoded image data",
        examples=["data:image/jpeg;base64,/9j/4AAQ..."]
    )

    @model_validator(mode="after")
    def validate_image_source(self):
        """Ensure exactly one image source is provided."""
        if not self.image_url and not self.image_base64:
            raise ValueError("Either image_url or image_base64 must be provided")
        if self.image_url and self.image_base64:
            raise ValueError("Provide only one of image_url or image_base64, not both")
        return self


class BatchDetectionRequest(BaseModel):
    """Request model for batch image detection."""

    images: list[DetectionRequest] = Field(
        ...,
        description="List of images to analyze",
        min_length=1,
        max_length=10
    )
