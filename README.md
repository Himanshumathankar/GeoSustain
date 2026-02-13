# GeoSustain - AI-Powered Natural Resource Management System

<p align="center">
  <img src="docs/logo.png" alt="GeoSustain Logo" width="200">
</p>

<p align="center">
  <strong>Monitor, Analyze, and Protect Earth's Natural Resources</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#tech-stack">Tech Stack</a> •
  <a href="#getting-started">Getting Started</a> •
  <a href="#api-documentation">API Docs</a> •
  <a href="#deployment">Deployment</a>
</p>

---

## Overview

GeoSustain is a comprehensive platform for monitoring and analyzing environmental changes using satellite imagery and AI. Built for conservation organizations, government agencies, and researchers, it provides real-time insights into deforestation, vegetation health, water resources, and land use changes.

## Features

### 🌍 Geospatial Analysis
- **NDVI Analysis** - Vegetation health monitoring using Normalized Difference Vegetation Index
- **NDWI Analysis** - Water body detection and moisture content analysis
- **Deforestation Detection** - Forest loss tracking with historical comparison
- **Land Use Classification** - Multi-class land cover mapping (Forest, Water, Urban, Agriculture, Barren)

### 🤖 AI-Powered Predictions
- **Drought Risk Prediction** - LSTM-based forecasting model
- **Deforestation Risk Assessment** - Random Forest classification
- **Crop Stress Detection** - Multi-factor vegetation stress analysis

### 🗺️ Interactive GIS Dashboard
- Full-screen map interface with Leaflet
- Multiple satellite basemap options (OpenStreetMap, Satellite, Terrain)
- Draw and manage Areas of Interest (AOI)
- Layer overlays for NDVI, NDWI, deforestation results
- Time-series slider for temporal analysis

### 📊 Analytics & Reporting
- Trend analysis with customizable date ranges
- Automated PDF report generation
- Data export (CSV, GeoJSON, PDF)
- Comparison tools for multiple AOIs

### 🔔 Alert System
- Configurable threshold-based alerts
- Multi-channel notifications (Email, Webhook)
- Alert history and acknowledgment tracking

### 🔌 API & Integrations
- RESTful API with comprehensive endpoints
- Webhook support for external integrations
- Google Earth Engine integration
- Sentinel-2 satellite imagery

## Tech Stack

### Frontend
- **React 18** with TypeScript
- **Vite** - Fast build tool
- **TailwindCSS** - Utility-first styling
- **Leaflet** - Interactive maps
- **Recharts** - Data visualization
- **Zustand** - State management
- **Framer Motion** - Animations

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Async ORM
- **PostgreSQL 15** with **PostGIS 3.3** - Spatial database
- **Redis** - Caching and message broker
- **Celery** - Distributed task queue

### AI/ML
- **TensorFlow/Keras** - Deep learning (LSTM)
- **Scikit-learn** - Machine learning (Random Forest, Isolation Forest)
- **NumPy/Pandas** - Data processing

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Google Earth Engine account (for satellite data)
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/geosustain.git
   cd geosustain
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Documentation

The API is documented with OpenAPI/Swagger. Access interactive docs at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login` | User authentication |
| GET | `/api/v1/aoi` | List Areas of Interest |
| POST | `/api/v1/analysis/ndvi` | Run NDVI analysis |
| POST | `/api/v1/analysis/deforestation` | Detect deforestation |
| GET | `/api/v1/ai/predictions/{aoi_id}` | Get AI predictions |
| POST | `/api/v1/alerts` | Create alert rule |
| GET | `/api/v1/reports` | List generated reports |

## Project Structure

```
GeoSustain/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Configuration, security
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   │   ├── ai/       # ML models
│   │   │   └── geospatial/
│   │   └── tasks/        # Celery tasks
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/        # React pages
│   │   ├── layouts/      # Layout components
│   │   ├── stores/       # Zustand stores
│   │   └── services/     # API client
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── ARCHITECTURE.md
```

## Deployment

### Production Deployment

1. **Set production environment**
   ```bash
   export ENVIRONMENT=production
   ```

2. **Configure secrets**
   - Use strong SECRET_KEY
   - Set up proper database credentials
   - Configure Google Earth Engine service account

3. **Deploy with Docker**
   ```bash
   docker-compose -f docker-compose.yml up -d
   ```

### Scaling

- **Backend**: Scale with `docker-compose up --scale backend=3`
- **Celery Workers**: Increase `--concurrency` or scale containers
- **Database**: Consider managed PostgreSQL for production

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key | Required |
| `DATABASE_URL` | PostgreSQL connection | Required |
| `REDIS_URL` | Redis connection | `redis://localhost:6379` |
| `GEE_PROJECT` | Google Earth Engine project | Required |
| `CORS_ORIGINS` | Allowed origins | `http://localhost:3000` |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Google Earth Engine](https://earthengine.google.com/) for satellite data
- [Copernicus Open Access Hub](https://scihub.copernicus.eu/) for Sentinel-2 imagery
- [PostGIS](https://postgis.net/) for spatial database capabilities

---

<p align="center">
  Built with ❤️ for a sustainable future
</p>
