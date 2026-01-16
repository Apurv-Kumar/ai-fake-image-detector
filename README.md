# AI Fake Image Detector

Detect AI-generated images for food delivery platforms (Deliveroo, Uber Eats, DoorDash).

## Features

- **Multi-source detection**: Aggregates Hive AI, AI or Not, and forensic analysis
- **Accuracy-first approach**: Conservative thresholds minimize false positives
- **REST API**: Simple POST endpoint for image analysis
- **Demo UI**: Web interface for testing and demonstration

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys from [Hive](https://thehive.ai) and [AI or Not](https://www.aiornot.com) (optional for testing)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy and configure environment
cp ../.env.example .env
# Edit .env with your API keys

# Run the server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Docker Setup

```bash
# Copy environment file
cp .env.example .env
# Edit .env with your API keys

# Run with Docker Compose
docker-compose up --build
```

## API Usage

### Detect AI-Generated Image

```bash
# Using image URL
curl -X POST http://localhost:8000/api/v1/detect \
  -H "Content-Type: application/json" \
  -d '{"image_url": "https://example.com/food.jpg"}'

# Using base64
curl -X POST http://localhost:8000/api/v1/detect \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "data:image/jpeg;base64,..."}'
```

### Response

```json
{
  "request_id": "uuid",
  "is_ai_generated": false,
  "confidence": 0.87,
  "risk_level": "low",
  "scores": {
    "hive_score": 0.12,
    "aiornot_score": 0.15,
    "forensic_score": 0.08,
    "aggregated": 0.13
  },
  "recommendation": "approve",
  "processing_time_ms": 1250,
  "analyzed_at": "2025-01-16T10:30:00Z"
}
```

### Risk Levels

| Risk Level | Score Range | Recommendation |
|------------|-------------|----------------|
| Low | 0.0 - 0.30 | Auto-approve |
| Medium | 0.30 - 0.60 | Human review |
| High | 0.60 - 0.85 | Flag for review |
| Critical | 0.85 - 1.0 | Auto-reject |

## Architecture

```
┌─────────────────────────────────────────┐
│           Demo Web UI (Next.js)         │
└────────────────────┬────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────┐
│          API Gateway (FastAPI)          │
└────────────────────┬────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────┐
│           Detection Engine              │
├─────────┬─────────┬─────────┬──────────┤
│  Hive   │ AI or   │ Custom  │ Forensic │
│  API    │   Not   │   CNN   │ Analyzer │
└─────────┴─────────┴─────────┴──────────┘
                     │
                     ▼
┌─────────────────────────────────────────┐
│           Score Aggregator              │
│    (Weighted Ensemble + Thresholds)     │
└─────────────────────────────────────────┘
```

## Configuration

Environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `HIVE_API_KEY` | Hive Moderation API key | - |
| `AIORNOT_API_KEY` | AI or Not API key | - |
| `DEBUG` | Enable debug logging | false |
| `THRESHOLD_LOW` | Low risk threshold | 0.30 |
| `THRESHOLD_MEDIUM` | Medium risk threshold | 0.60 |
| `THRESHOLD_HIGH` | High risk threshold | 0.85 |

## Development

### Running Tests

```bash
cd backend
pytest
```

### API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

MIT
