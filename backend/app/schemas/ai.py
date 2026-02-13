"""
AI Prediction Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, datetime


# =====================================
# Drought Prediction Schemas
# =====================================

class DroughtPredictionRequest(BaseModel):
    """Request schema for drought prediction"""
    aoi_id: int
    start_date: date  # Historical data start
    end_date: date    # Historical data end
    prediction_days: Optional[int] = Field(default=30, ge=7, le=180)


class DroughtSeverity(BaseModel):
    """Drought severity classification"""
    level: str  # none, mild, moderate, severe, extreme
    description: str


class DroughtPredictionResponse(BaseModel):
    """Response schema for drought prediction"""
    id: int
    aoi_id: int
    status: str
    prediction_type: str = "drought"
    
    # Input period
    input_start_date: Optional[date]
    input_end_date: Optional[date]
    prediction_date: Optional[date]
    
    # Predictions
    drought_risk_score: Optional[float] = Field(None, ge=0, le=100)
    drought_probability: Optional[float] = Field(None, ge=0, le=1)
    severity: Optional[DroughtSeverity]
    
    # Confidence
    confidence_score: Optional[float]
    
    # Time series data used
    ndvi_trend_data: Optional[List[Dict[str, Any]]]
    
    # Model info
    model_name: Optional[str]
    model_metrics: Optional[Dict[str, float]]
    
    # Visualization
    tile_url: Optional[str]
    
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# Deforestation Risk Schemas
# =====================================

class DeforestationRiskRequest(BaseModel):
    """Request schema for deforestation risk prediction"""
    aoi_id: int
    analysis_period_months: Optional[int] = Field(default=12, ge=6, le=60)


class RiskHotspot(BaseModel):
    """High-risk area for deforestation"""
    geometry: Dict[str, Any]  # GeoJSON
    risk_score: float
    area_sqkm: float
    factors: List[str]


class DeforestationRiskResponse(BaseModel):
    """Response schema for deforestation risk prediction"""
    id: int
    aoi_id: int
    status: str
    prediction_type: str = "deforestation_risk"
    
    # Risk assessment
    deforestation_risk_score: Optional[float] = Field(None, ge=0, le=100)
    deforestation_probability: Optional[float] = Field(None, ge=0, le=1)
    
    # Hotspots
    risk_hotspots: Optional[List[RiskHotspot]]
    total_risk_area_sqkm: Optional[float]
    
    # Trend analysis
    trend_analysis: Optional[Dict[str, Any]]
    anomaly_score: Optional[float]
    
    # Confidence
    confidence_score: Optional[float]
    
    # Model info
    model_name: Optional[str]
    model_metrics: Optional[Dict[str, float]]
    feature_importance: Optional[Dict[str, float]]
    
    # Visualization
    tile_url: Optional[str]
    
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# Crop Stress Schemas
# =====================================

class CropStressRequest(BaseModel):
    """Request schema for crop stress detection"""
    aoi_id: int
    start_date: date
    end_date: date
    crop_type: Optional[str] = None  # If known
    baseline_ndvi: Optional[float] = None  # Expected healthy NDVI


class StressRegion(BaseModel):
    """Stressed region details"""
    geometry: Dict[str, Any]  # GeoJSON
    stress_level: str  # low, moderate, high, critical
    area_sqkm: float
    ndvi_anomaly: float


class CropStressResponse(BaseModel):
    """Response schema for crop stress detection"""
    id: int
    aoi_id: int
    status: str
    prediction_type: str = "crop_stress"
    
    # Stress assessment
    crop_stress_level: Optional[str]  # none, low, moderate, high, critical
    crop_stress_score: Optional[float] = Field(None, ge=0, le=100)
    
    # Affected areas
    affected_area_sqkm: Optional[float]
    affected_area_percentage: Optional[float]
    stress_regions: Optional[List[StressRegion]]
    
    # NDVI analysis
    ndvi_anomaly_score: Optional[float]
    healthy_vegetation_percentage: Optional[float]
    stressed_vegetation_percentage: Optional[float]
    
    # Confidence
    confidence_score: Optional[float]
    
    # Model info
    model_name: Optional[str]
    model_metrics: Optional[Dict[str, float]]
    
    # Time series
    ndvi_history: Optional[List[Dict[str, Any]]]
    
    # Visualization
    tile_url: Optional[str]
    
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# Common AI Schemas
# =====================================

class ModelInfo(BaseModel):
    """Model information"""
    name: str
    version: str
    type: str
    training_date: Optional[datetime]
    accuracy: Optional[float]


class PredictionListResponse(BaseModel):
    """List of AI predictions"""
    items: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
