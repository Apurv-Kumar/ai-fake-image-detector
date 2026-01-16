import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestHealthEndpoint:
    """Test cases for the health endpoint."""

    def test_health_check(self):
        """Test that health check returns expected structure."""
        response = client.get("/api/v1/health")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "services" in data
        assert "forensic" in data["services"]


class TestDetectEndpoint:
    """Test cases for the detect endpoint."""

    def test_detect_requires_image(self):
        """Test that detect endpoint requires image data."""
        response = client.post("/api/v1/detect", json={})
        assert response.status_code == 422  # Validation error

    def test_detect_rejects_both_sources(self):
        """Test that providing both URL and base64 is rejected."""
        response = client.post("/api/v1/detect", json={
            "image_url": "https://example.com/image.jpg",
            "image_base64": "data:image/jpeg;base64,test"
        })
        assert response.status_code == 422


class TestRootEndpoint:
    """Test cases for the root endpoint."""

    def test_root_returns_info(self):
        """Test that root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data
