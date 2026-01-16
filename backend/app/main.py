from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .api.routes import detect_router, health_router
from .utils.logging import setup_logging

# Initialize settings and logging
settings = get_settings()
logger = setup_logging(debug=settings.debug)

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="""
    AI Fake Image Detector API

    Detect AI-generated images for food delivery platforms.
    Aggregates multiple detection sources (Hive, AI or Not, forensic analysis)
    to provide accurate results with accuracy-first approach.

    ## Features
    - Single image detection via URL or base64
    - Batch processing (up to 10 images)
    - Risk level classification
    - Actionable recommendations (approve/review/reject)

    ## Use Cases
    - Detect fake restaurant photos on delivery platforms
    - Flag AI-generated food imagery
    - Quality control for uploaded images
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(detect_router, prefix=settings.api_v1_prefix)
app.include_router(health_router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
