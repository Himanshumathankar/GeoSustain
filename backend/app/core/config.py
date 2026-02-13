"""
Application Configuration Settings
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "GeoSustain"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    API_VERSION: str = "v1"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://geosustain:password@localhost:5432/geosustain"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # JWT
    JWT_SECRET_KEY: str = "your-jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Google Earth Engine
    GEE_SERVICE_ACCOUNT: str = ""
    GEE_PRIVATE_KEY_PATH: str = ""
    GEE_PROJECT_ID: str = ""
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Webhooks
    WEBHOOK_SECRET: str = "your-webhook-secret"
    WEBHOOK_RETRY_COUNT: int = 3
    WEBHOOK_RETRY_DELAY: int = 60
    
    # Storage
    REPORTS_STORAGE_PATH: str = "./storage/reports"
    MODELS_STORAGE_PATH: str = "./storage/models"
    
    # Monitoring
    LOG_LEVEL: str = "INFO"
    SENTRY_DSN: str = ""
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Create storage directories if they don't exist
os.makedirs(settings.REPORTS_STORAGE_PATH, exist_ok=True)
os.makedirs(settings.MODELS_STORAGE_PATH, exist_ok=True)
