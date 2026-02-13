"""
API V1 Router - Combines all endpoint routers
"""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, aoi, analysis, ai, alerts, webhooks, reports

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    aoi.router,
    prefix="/aoi",
    tags=["Area of Interest"]
)

api_router.include_router(
    analysis.router,
    prefix="/analysis",
    tags=["Geospatial Analysis"]
)

api_router.include_router(
    ai.router,
    prefix="/ai",
    tags=["AI Predictions"]
)

api_router.include_router(
    alerts.router,
    prefix="/alerts",
    tags=["Alerts"]
)

api_router.include_router(
    webhooks.router,
    prefix="/webhooks",
    tags=["Webhooks"]
)

api_router.include_router(
    reports.router,
    prefix="/reports",
    tags=["Reports"]
)
