# GeoSustain - System Architecture

## AI-Powered Natural Resource Management System

---

## 1. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              FRONTEND LAYER                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    React + TypeScript + Leaflet                      │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │   │
│  │  │ Landing  │ │   Auth   │ │Dashboard │ │Analytics │ │ Reports  │  │   │
│  │  │  Page    │ │  Module  │ │  (GIS)   │ │  Panel   │ │ Generator│  │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                             API GATEWAY LAYER                                │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         FastAPI Gateway                              │   │
│  │     Rate Limiting │ JWT Auth │ CORS │ Request Validation            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
          ┌──────────────────────────┼──────────────────────────┐
          ▼                          ▼                          ▼
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│   AUTH SERVICE  │      │  GEO SERVICE    │      │   AI SERVICE    │
│  ┌───────────┐  │      │  ┌───────────┐  │      │  ┌───────────┐  │
│  │   Users   │  │      │  │   NDVI    │  │      │  │  Drought  │  │
│  │   Roles   │  │      │  │   NDWI    │  │      │  │Prediction │  │
│  │   JWT     │  │      │  │  LULC     │  │      │  │ Deforest  │  │
│  │  Refresh  │  │      │  │ Deforest  │  │      │  │   Risk    │  │
│  └───────────┘  │      │  └───────────┘  │      │  │CropStress │  │
└─────────────────┘      └─────────────────┘      │  └───────────┘  │
                                                  └─────────────────┘
          │                          │                          │
          ▼                          ▼                          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            DATA LAYER                                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ PostgreSQL   │  │   PostGIS    │  │    Redis     │  │  File Store  │    │
│  │   + PostGIS  │  │   Spatial    │  │    Cache     │  │   (Reports)  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL SERVICES                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                       │
│  │Google Earth  │  │  Sentinel-2  │  │   Webhook    │                       │
│  │   Engine     │  │    Data      │  │   Targets    │                       │
│  └──────────────┘  └──────────────┘  └──────────────┘                       │
└─────────────────────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        BACKGROUND WORKERS                                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Celery     │  │   Satellite  │  │    Report    │  │    Alert     │    │
│  │   Workers    │  │  Processing  │  │  Generation  │  │  Monitoring  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Service Architecture

### 2.1 Auth Service
- User registration and authentication
- JWT token generation and validation
- Role-based access control (Admin, Researcher, Govt User)
- Token refresh mechanism
- Password hashing (bcrypt)

### 2.2 Geospatial Processing Service
- Google Earth Engine integration
- Sentinel-2 data fetching
- NDVI calculation and analysis
- NDWI water detection
- Deforestation detection
- Land Use/Land Cover classification
- Cloud masking
- Tile generation for maps

### 2.3 AI/ML Service
- Drought prediction (LSTM model)
- Deforestation risk prediction
- Crop stress detection
- Model training pipeline
- Model versioning
- Inference endpoints

### 2.4 Alert Service
- Threshold monitoring
- Webhook dispatching
- Alert logging
- Retry mechanism
- Notification queue

### 2.5 Report Service
- PDF generation
- Map exports
- Analytics compilation
- Scheduled reports

---

## 3. Data Flow

```
User Request Flow:
─────────────────
1. User → React Frontend (UI Interaction)
2. React → FastAPI Gateway (HTTP Request)
3. Gateway → Auth Middleware (JWT Validation)
4. Gateway → Service Router (Route to Service)
5. Service → Earth Engine (Satellite Data)
6. Service → PostgreSQL (Store/Retrieve)
7. Service → Redis (Cache Check)
8. Service → AI Module (If needed)
9. Response → Frontend (JSON/GeoJSON)

Background Task Flow:
────────────────────
1. API → Celery Task Queue
2. Celery Worker → Earth Engine
3. Worker → Database (Store Results)
4. Worker → Alert Service (Check Thresholds)
5. Alert Service → Webhook (Notify)
```

---

## 4. Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, TypeScript, Leaflet, Recharts, TailwindCSS |
| Backend | FastAPI, Python 3.11+, Pydantic |
| Database | PostgreSQL 15+ with PostGIS 3.3+ |
| Cache | Redis 7+ |
| Task Queue | Celery 5+ |
| Satellite | Google Earth Engine Python API |
| ML/AI | Scikit-learn, TensorFlow/Keras |
| Auth | JWT (python-jose), bcrypt |
| Docs | Swagger/OpenAPI |
| Container | Docker, Docker Compose |
| CI/CD | GitHub Actions |

---

## 5. Environment Variables

```env
# Application
APP_NAME=GeoSustain
APP_ENV=development
DEBUG=true
SECRET_KEY=your-super-secret-key-change-in-production
API_VERSION=v1

# Database
DATABASE_URL=postgresql://geosustain:password@localhost:5432/geosustain
POSTGRES_USER=geosustain
POSTGRES_PASSWORD=password
POSTGRES_DB=geosustain

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# JWT
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Google Earth Engine
GEE_SERVICE_ACCOUNT=your-service-account@project.iam.gserviceaccount.com
GEE_PRIVATE_KEY_PATH=/path/to/private-key.json
GEE_PROJECT_ID=your-gee-project-id

# Frontend
VITE_API_URL=http://localhost:8000/api/v1
VITE_MAPBOX_TOKEN=your-mapbox-token

# Webhooks
WEBHOOK_SECRET=your-webhook-secret
WEBHOOK_RETRY_COUNT=3
WEBHOOK_RETRY_DELAY=60

# Storage
REPORTS_STORAGE_PATH=/app/storage/reports
MODELS_STORAGE_PATH=/app/storage/models

# Monitoring
LOG_LEVEL=INFO
SENTRY_DSN=your-sentry-dsn
```

---

## 6. API Endpoints Overview

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/auth/register | User registration |
| POST | /api/v1/auth/login | User login |
| POST | /api/v1/auth/refresh | Refresh token |
| GET | /api/v1/auth/me | Get current user |

### AOI (Area of Interest)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/aoi | Create AOI |
| GET | /api/v1/aoi | List user AOIs |
| GET | /api/v1/aoi/{id} | Get AOI details |
| PUT | /api/v1/aoi/{id} | Update AOI |
| DELETE | /api/v1/aoi/{id} | Delete AOI |

### Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/analysis/ndvi | Calculate NDVI |
| GET | /api/v1/analysis/ndvi/{id} | Get NDVI results |
| POST | /api/v1/analysis/ndwi | Calculate NDWI |
| GET | /api/v1/analysis/ndwi/{id} | Get NDWI results |
| POST | /api/v1/analysis/deforestation | Detect deforestation |
| POST | /api/v1/analysis/lulc | Land use classification |

### AI Predictions
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/ai/drought | Drought prediction |
| POST | /api/v1/ai/deforestation-risk | Deforestation risk |
| POST | /api/v1/ai/crop-stress | Crop stress detection |

### Alerts & Webhooks
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/alerts | Create alert rule |
| GET | /api/v1/alerts | List alerts |
| POST | /api/v1/webhooks | Register webhook |
| GET | /api/v1/webhooks | List webhooks |

### Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/v1/reports/generate | Generate report |
| GET | /api/v1/reports | List reports |
| GET | /api/v1/reports/{id}/download | Download report |

---

## 7. Security Measures

1. **Authentication**: JWT with refresh tokens
2. **Authorization**: Role-based access control
3. **Rate Limiting**: Token bucket algorithm
4. **Input Validation**: Pydantic models
5. **SQL Injection**: SQLAlchemy ORM
6. **XSS Protection**: Content Security Policy
7. **CORS**: Configured allowed origins
8. **HTTPS**: TLS in production
9. **Webhook Security**: HMAC signatures

---

## 8. Performance Optimizations

1. **Tile Caching**: Redis cache for map tiles
2. **Query Optimization**: PostgreSQL indexes
3. **Spatial Indexing**: PostGIS GiST indexes
4. **Lazy Loading**: Frontend map tiles
5. **Background Processing**: Celery async tasks
6. **Connection Pooling**: SQLAlchemy pool
7. **Compression**: gzip responses

---

## 9. Monitoring & Logging

1. **Structured Logging**: JSON format
2. **Error Tracking**: Sentry integration
3. **API Metrics**: Request latency, error rates
4. **Health Checks**: /health endpoint
5. **Alert Logs**: Database storage

---

## 10. Deployment Architecture

```
Production Deployment:
─────────────────────
┌─────────────────────────────────────────────────────┐
│                    Load Balancer                     │
│                    (Nginx/Traefik)                   │
└─────────────────────────────────────────────────────┘
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  Frontend   │  │  Frontend   │  │  Frontend   │
│  Container  │  │  Container  │  │  Container  │
└─────────────┘  └─────────────┘  └─────────────┘
                          │
┌─────────────────────────────────────────────────────┐
│                   API Gateway                        │
└─────────────────────────────────────────────────────┘
                          │
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   Backend   │  │   Backend   │  │   Backend   │
│  Container  │  │  Container  │  │  Container  │
└─────────────┘  └─────────────┘  └─────────────┘
         │                │                │
         └────────────────┼────────────────┘
                          ▼
         ┌────────────────┼────────────────┐
         ▼                ▼                ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ PostgreSQL  │  │    Redis    │  │   Celery    │
│  (Primary)  │  │   Cluster   │  │  Workers    │
└─────────────┘  └─────────────┘  └─────────────┘
```
