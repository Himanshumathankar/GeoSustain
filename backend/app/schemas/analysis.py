"""
Analysis-related Pydantic schemas (NDVI, NDWI, Deforestation, LULC)
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import date, datetime


# =====================================
# NDVI Schemas
# =====================================

class NDVIRequest(BaseModel):
    """Request schema for NDVI analysis"""
    aoi_id: int
    start_date: date
    end_date: date
    cloud_threshold: Optional[float] = Field(default=20.0, ge=0, le=100)
    generate_timeseries: Optional[bool] = True
    
    @field_validator('end_date')
    @classmethod
    def validate_dates(cls, v, info):
        if 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v


class NDVIStatistics(BaseModel):
    """NDVI statistics"""
    mean: Optional[float]
    min: Optional[float]
    max: Optional[float]
    std: Optional[float]


class NDVICategories(BaseModel):
    """NDVI vegetation categories (percentage)"""
    very_low: Optional[float]  # < 0.1
    low: Optional[float]       # 0.1 - 0.2
    moderate: Optional[float]  # 0.2 - 0.4
    high: Optional[float]      # 0.4 - 0.6
    very_high: Optional[float] # > 0.6


class NDVITimeSeries(BaseModel):
    """Single time series data point"""
    date: str
    mean_ndvi: float


class NDVIResponse(BaseModel):
    """Response schema for NDVI analysis"""
    id: int
    aoi_id: int
    status: str
    start_date: date
    end_date: date
    statistics: Optional[NDVIStatistics]
    categories: Optional[NDVICategories]
    time_series: Optional[List[NDVITimeSeries]]
    tile_url: Optional[str]
    pixel_count: Optional[int]
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# NDWI Schemas
# =====================================

class NDWIRequest(BaseModel):
    """Request schema for NDWI analysis"""
    aoi_id: int
    start_date: date
    end_date: date
    cloud_threshold: Optional[float] = Field(default=20.0, ge=0, le=100)
    water_threshold: Optional[float] = Field(default=0.0)  # NDWI threshold for water detection
    
    @field_validator('end_date')
    @classmethod
    def validate_dates(cls, v, info):
        if 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v


class NDWIStatistics(BaseModel):
    """NDWI statistics"""
    mean: Optional[float]
    min: Optional[float]
    max: Optional[float]
    std: Optional[float]


class WaterBodyStats(BaseModel):
    """Water body statistics"""
    water_area_sqkm: Optional[float]
    water_percentage: Optional[float]
    permanent_water: Optional[float]
    seasonal_water: Optional[float]
    temporary_water: Optional[float]


class NDWIResponse(BaseModel):
    """Response schema for NDWI analysis"""
    id: int
    aoi_id: int
    status: str
    start_date: date
    end_date: date
    statistics: Optional[NDWIStatistics]
    water_stats: Optional[WaterBodyStats]
    time_series: Optional[List[Dict[str, Any]]]
    tile_url: Optional[str]
    water_geojson: Optional[Dict[str, Any]]
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# Deforestation Schemas
# =====================================

class DeforestationRequest(BaseModel):
    """Request schema for deforestation detection"""
    aoi_id: int
    baseline_date: date
    analysis_date: date
    cloud_threshold: Optional[float] = Field(default=20.0, ge=0, le=100)
    forest_threshold: Optional[float] = Field(default=0.4)  # NDVI threshold for forest
    
    @field_validator('analysis_date')
    @classmethod
    def validate_dates(cls, v, info):
        if 'baseline_date' in info.data and v <= info.data['baseline_date']:
            raise ValueError('analysis_date must be after baseline_date')
        return v


class ForestStatistics(BaseModel):
    """Forest statistics for a single time period"""
    forest_area_sqkm: Optional[float]
    forest_percentage: Optional[float]


class ChangeStatistics(BaseModel):
    """Deforestation change statistics"""
    deforested_area_sqkm: Optional[float]
    deforestation_percentage: Optional[float]
    reforestation_area_sqkm: Optional[float]
    net_change_sqkm: Optional[float]


class DeforestationResponse(BaseModel):
    """Response schema for deforestation detection"""
    id: int
    aoi_id: int
    status: str
    baseline_date: date
    analysis_date: date
    baseline_statistics: Optional[ForestStatistics]
    analysis_statistics: Optional[ForestStatistics]
    change_statistics: Optional[ChangeStatistics]
    deforested_geojson: Optional[Dict[str, Any]]
    baseline_tile_url: Optional[str]
    analysis_tile_url: Optional[str]
    difference_tile_url: Optional[str]
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# LULC (Land Use Land Cover) Schemas
# =====================================

class LULCRequest(BaseModel):
    """Request schema for LULC classification"""
    aoi_id: int
    analysis_date: date
    cloud_threshold: Optional[float] = Field(default=20.0, ge=0, le=100)
    classification_scheme: Optional[str] = "default"  # default, corine, custom


class LandCoverClasses(BaseModel):
    """Land cover class areas (sq km)"""
    forest: Optional[float]
    agriculture: Optional[float]
    water: Optional[float]
    urban: Optional[float]
    barren: Optional[float]
    grassland: Optional[float]
    wetland: Optional[float]
    snow_ice: Optional[float]


class ClassificationMetrics(BaseModel):
    """Classification accuracy metrics"""
    overall_accuracy: Optional[float]
    kappa_coefficient: Optional[float]
    confusion_matrix: Optional[List[List[int]]]
    class_accuracy: Optional[Dict[str, float]]


class LegendItem(BaseModel):
    """Legend item for visualization"""
    class_name: str
    color: str
    value: int


class LULCResponse(BaseModel):
    """Response schema for LULC classification"""
    id: int
    aoi_id: int
    status: str
    analysis_date: date
    model_type: Optional[str]
    land_cover_areas: Optional[LandCoverClasses]
    class_percentages: Optional[Dict[str, float]]
    metrics: Optional[ClassificationMetrics]
    tile_url: Optional[str]
    legend: Optional[List[LegendItem]]
    task_id: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


# =====================================
# Common Response Schemas
# =====================================

class AnalysisListResponse(BaseModel):
    """Generic list response for analyses"""
    items: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int


class TaskStatusResponse(BaseModel):
    """Task status response"""
    task_id: str
    status: str
    progress: Optional[float]
    message: Optional[str]
