"""
AOI (Area of Interest) Pydantic schemas
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
import json


class GeoJSONPolygon(BaseModel):
    """GeoJSON Polygon geometry"""
    type: str = "Polygon"
    coordinates: List[List[List[float]]]
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v):
        if v not in ["Polygon", "MultiPolygon"]:
            raise ValueError('Geometry type must be Polygon or MultiPolygon')
        return v


class GeoJSONFeature(BaseModel):
    """GeoJSON Feature"""
    type: str = "Feature"
    geometry: Dict[str, Any]
    properties: Optional[Dict[str, Any]] = {}


class AOICreate(BaseModel):
    """Schema for creating an AOI"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    geojson: Dict[str, Any]  # Can be Feature or FeatureCollection
    
    @field_validator('geojson')
    @classmethod
    def validate_geojson(cls, v):
        if 'type' not in v:
            raise ValueError('GeoJSON must have a type property')
        if v['type'] not in ['Feature', 'FeatureCollection', 'Polygon', 'MultiPolygon']:
            raise ValueError('Invalid GeoJSON type')
        return v


class AOIUpdate(BaseModel):
    """Schema for updating an AOI"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class AOIResponse(BaseModel):
    """Schema for AOI response"""
    id: int
    user_id: int
    name: str
    description: Optional[str]
    geojson: Optional[Dict[str, Any]]
    min_lat: Optional[float]
    max_lat: Optional[float]
    min_lon: Optional[float]
    max_lon: Optional[float]
    area_sqkm: Optional[float]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class AOIList(BaseModel):
    """Schema for list of AOIs"""
    items: List[AOIResponse]
    total: int
    page: int
    page_size: int


class AOIBounds(BaseModel):
    """Bounding box for AOI"""
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float


class CoordinateSearch(BaseModel):
    """Schema for coordinate-based search"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    buffer_km: Optional[float] = Field(default=10, ge=0.1, le=100)
