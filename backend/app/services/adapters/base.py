from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass


@dataclass
class AdapterResult:
    """Result from a detection adapter."""

    score: float  # 0-1, higher = more likely AI generated
    confidence: float  # 0-1, confidence in the result
    raw_response: Optional[dict] = None
    error: Optional[str] = None

    @property
    def is_successful(self) -> bool:
        """Check if the detection was successful."""
        return self.error is None


class BaseAdapter(ABC):
    """Base class for detection adapters."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the adapter name."""
        pass

    @abstractmethod
    async def detect(self, image_bytes: bytes) -> AdapterResult:
        """
        Analyze an image for AI generation.

        Args:
            image_bytes: Raw image bytes to analyze

        Returns:
            AdapterResult with detection score and metadata
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the external service is available.

        Returns:
            True if the service is healthy, False otherwise
        """
        pass
