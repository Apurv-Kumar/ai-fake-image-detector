# AI-Generated/Altered Image Detection API for Food Delivery Platforms

## Project Summary

**Target**: Food delivery platforms (Deliveroo, Uber Eats, DoorDash)
**Approach**: Hybrid (aggregate existing APIs + custom food-specific model)
**Priority**: Accuracy first (minimize false positives)
**MVP Scope**: REST API + Demo Web UI

---

## Why This Use Case is Valid

### The Problem
- **Ghost kitchen fraud**: Virtual restaurants use stock/AI photos to appear as local eateries
- **Quality mismatch**: Customers receive food that doesn't match advertised images
- **Platform trust erosion**: DoorDash, Uber Eats face reputation damage
- **Regulatory pressure**: FTC and consumer groups pushing for transparency

### The Opportunity
- No specialized solution exists for food photography detection
- Existing tools have 15-30% false positive rates
- Domain-specific training could significantly improve accuracy for food images

---

## Technical Architecture

### System Overview
```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
├─────────────────────────────────────────────────────────────────┤
│   Demo Web UI (React/Next.js)    │    REST API Clients          │
└────────────────┬────────────────┴────────────────┬──────────────┘
                 │                                  │
                 ▼                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Gateway (FastAPI)                      │
├─────────────────────────────────────────────────────────────────┤
│  POST /api/v1/detect     │  GET /api/v1/results/{id}           │
│  POST /api/v1/batch      │  GET /api/v1/health                 │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Detection Engine                             │
├─────────────┬─────────────┬─────────────┬──────────────────────┤
│   Hive API  │  AI or Not  │  Custom     │  Forensic            │
│   Adapter   │  Adapter    │  CNN Model  │  Analyzer            │
└─────────────┴─────────────┴─────────────┴──────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Score Aggregator                             │
│  - Weighted ensemble scoring                                    │
│  - Confidence calibration                                       │
│  - Threshold tuning for accuracy-first approach                 │
└─────────────────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Response                                     │
│  {                                                              │
│    "is_ai_generated": false,                                    │
│    "confidence": 0.92,                                          │
│    "risk_level": "low",                                         │
│    "details": { ... },                                          │
│    "recommendation": "approve"                                  │
│  }                                                              │
└─────────────────────────────────────────────────────────────────┘
```

### Tech Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| **API Framework** | FastAPI (Python) | Async, fast, great docs, ML ecosystem |
| **Demo UI** | Next.js + React | Quick to build, modern UX |
| **Database** | PostgreSQL | Audit logs, result history |
| **Cache** | Redis | Rate limiting, API response caching |
| **External APIs** | Hive, AI or Not | Best-in-class detection |
| **ML Framework** | PyTorch | For future custom model |
| **Deployment** | Docker + Railway/Render | Easy MVP deployment |

---

## API Design

### Core Endpoints

#### `POST /api/v1/detect`
Single image detection (accuracy-first mode).

```json
// Request
{
  "image_url": "https://example.com/food.jpg",
  // OR
  "image_base64": "data:image/jpeg;base64,..."
}

// Response
{
  "request_id": "uuid",
  "is_ai_generated": false,
  "confidence": 0.87,
  "risk_level": "low",  // low, medium, high, critical
  "scores": {
    "hive_ai_detection": 0.12,
    "aiornot_score": 0.15,
    "forensic_score": 0.08,
    "aggregated": 0.13
  },
  "recommendation": "approve",  // approve, review, reject
  "processing_time_ms": 1250,
  "analyzed_at": "2025-01-16T10:30:00Z"
}
```

#### `POST /api/v1/batch`
Batch processing for multiple images.

#### `GET /api/v1/results/{request_id}`
Retrieve previous detection results.

#### `GET /api/v1/health`
Service health check.

### Risk Level Thresholds (Accuracy-First)

| Risk Level | Aggregated Score | Recommendation |
|------------|------------------|----------------|
| **Low** | 0.0 - 0.30 | Auto-approve |
| **Medium** | 0.30 - 0.60 | Human review |
| **High** | 0.60 - 0.85 | Flag for review |
| **Critical** | 0.85 - 1.0 | Auto-reject |

The "accuracy-first" approach means:
- Conservative thresholds to minimize false positives
- Medium confidence scores routed to human review
- Only high-confidence AI detections auto-rejected

---

## Project Structure

```
ai-fake-image-detector/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry
│   │   ├── config.py               # Settings/env vars
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── detect.py       # Detection endpoints
│   │   │   │   ├── health.py       # Health check
│   │   │   │   └── batch.py        # Batch processing
│   │   │   └── dependencies.py     # Auth, rate limiting
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── detection_engine.py # Main orchestrator
│   │   │   ├── aggregator.py       # Score aggregation
│   │   │   └── adapters/
│   │   │       ├── hive.py         # Hive API adapter
│   │   │       ├── aiornot.py      # AI or Not adapter
│   │   │       └── forensic.py     # Basic forensic checks
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── request.py          # Pydantic models
│   │   │   └── response.py
│   │   └── utils/
│   │       ├── image.py            # Image preprocessing
│   │       └── logging.py
│   ├── tests/
│   │   ├── test_detect.py
│   │   └── test_aggregator.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx            # Main demo page
│   │   │   └── layout.tsx
│   │   └── components/
│   │       ├── ImageUploader.tsx
│   │       ├── ResultDisplay.tsx
│   │       └── ConfidenceMeter.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Implementation Plan

### Phase 1: MVP API (Current Focus)
1. **Set up project structure** - FastAPI backend scaffold
2. **Implement Hive API adapter** - Primary detection source
3. **Implement AI or Not adapter** - Secondary detection source
4. **Build score aggregator** - Weighted ensemble with calibration
5. **Create API endpoints** - `/detect`, `/health`
6. **Add basic forensic checks** - EXIF analysis, compression detection
7. **Build demo web UI** - Simple upload + results display
8. **Deploy MVP** - Docker + Railway/Render

### Phase 2: Production Hardening (Future)
- API key authentication
- Rate limiting with Redis
- Result caching
- Audit logging to PostgreSQL
- Error handling and monitoring

### Phase 3: Custom Model (Future)
- Collect food photography dataset
- Train domain-specific classifier
- A/B test against aggregated approach

---

## External API Integration

### Hive Moderation
- **Endpoint**: `POST https://api.thehive.ai/api/v2/task/sync`
- **Pricing**: Usage-based, free tier available for testing
- **Detects**: DALL-E, Midjourney, Stable Diffusion

### AI or Not
- **Endpoint**: `POST https://api.aiornot.com/v1/reports/image`
- **Pricing**: Pay-per-request
- **Features**: Simple binary detection with confidence score

---

## Verification Plan

### Testing the MVP
1. **Unit tests** for each adapter and aggregator
2. **Integration tests** with real API calls (test images)
3. **Manual testing** via demo UI:
   - Upload known AI-generated food images
   - Upload real food photos from restaurants
   - Upload edge cases (heavily edited, stock photos)
4. **Accuracy measurement**:
   - Track false positive rate on real images
   - Track detection rate on AI images
   - Target: <10% false positive rate

### Test Image Sources
- **AI-generated**: Generate with Midjourney/DALL-E using food prompts
- **Real photos**: Scrape from restaurant review sites (with permission)
- **Edge cases**: Stock photos, heavily filtered Instagram food posts

---

## Key Files to Create

| File | Purpose |
|------|---------|
| `backend/app/main.py` | FastAPI application entry point |
| `backend/app/services/detection_engine.py` | Main detection orchestration |
| `backend/app/services/adapters/hive.py` | Hive API integration |
| `backend/app/services/adapters/aiornot.py` | AI or Not API integration |
| `backend/app/services/aggregator.py` | Score combination logic |
| `backend/app/api/routes/detect.py` | Detection API endpoints |
| `frontend/src/app/page.tsx` | Demo UI main page |
| `frontend/src/components/ImageUploader.tsx` | Drag-drop upload component |

---

## Success Criteria for MVP

- [ ] API accepts image URL or base64 upload
- [ ] Returns confidence score within 3 seconds
- [ ] Aggregates at least 2 detection sources
- [ ] Demo UI allows upload and displays results
- [ ] False positive rate <15% on test set
- [ ] Documentation for API usage
