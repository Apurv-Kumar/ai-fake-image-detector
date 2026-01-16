from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    app_name: str = "AI Fake Image Detector"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # External API Keys
    hive_api_key: str = ""
    aiornot_api_key: str = ""

    # Detection Thresholds (accuracy-first approach)
    threshold_low: float = 0.30
    threshold_medium: float = 0.60
    threshold_high: float = 0.85

    # Adapter Weights for Aggregation
    weight_hive: float = 0.4
    weight_aiornot: float = 0.4
    weight_forensic: float = 0.2

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
