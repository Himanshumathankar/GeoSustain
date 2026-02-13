"""
Alert-related Pydantic schemas
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class AlertType(str, Enum):
    NDVI_DROP = "ndvi_drop"
    DEFORESTATION = "deforestation"
    DROUGHT = "drought"
    WATER_CHANGE = "water_change"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ThresholdOperator(str, Enum):
    LT = "<"
    GT = ">"
    LTE = "<="
    GTE = ">="
    EQ = "=="


class AlertCreate(BaseModel):
    """Schema for creating an alert"""
    aoi_id: int
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    alert_type: AlertType
    
    # Threshold configuration
    threshold_operator: Optional[ThresholdOperator] = ThresholdOperator.LT
    threshold_value: Optional[float] = None
    
    # Type-specific thresholds
    ndvi_drop_threshold: Optional[float] = Field(None, ge=0, le=1)
    deforestation_threshold: Optional[float] = Field(None, ge=0)  # sq km
    drought_risk_threshold: Optional[float] = Field(None, ge=0, le=100)
    water_change_threshold: Optional[float] = Field(None)  # percentage
    
    # Notification settings
    notify_email: bool = True
    notify_webhook: bool = False
    
    # Check frequency in hours
    check_frequency: int = Field(default=24, ge=1, le=168)
    
    @field_validator('threshold_value')
    @classmethod
    def validate_threshold(cls, v, info):
        alert_type = info.data.get('alert_type')
        if not v and not any([
            info.data.get('ndvi_drop_threshold'),
            info.data.get('deforestation_threshold'),
            info.data.get('drought_risk_threshold'),
            info.data.get('water_change_threshold')
        ]):
            raise ValueError('At least one threshold must be specified')
        return v


class AlertUpdate(BaseModel):
    """Schema for updating an alert"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    
    threshold_operator: Optional[ThresholdOperator] = None
    threshold_value: Optional[float] = None
    
    ndvi_drop_threshold: Optional[float] = None
    deforestation_threshold: Optional[float] = None
    drought_risk_threshold: Optional[float] = None
    water_change_threshold: Optional[float] = None
    
    notify_email: Optional[bool] = None
    notify_webhook: Optional[bool] = None
    check_frequency: Optional[int] = None
    is_active: Optional[bool] = None


class AlertResponse(BaseModel):
    """Schema for alert response"""
    id: int
    user_id: int
    aoi_id: int
    name: str
    description: Optional[str]
    alert_type: str
    
    # Thresholds
    threshold_operator: Optional[str]
    threshold_value: Optional[float]
    ndvi_drop_threshold: Optional[float]
    deforestation_threshold: Optional[float]
    drought_risk_threshold: Optional[float]
    water_change_threshold: Optional[float]
    
    # Status
    is_active: bool
    is_triggered: bool
    last_triggered_at: Optional[datetime]
    trigger_count: int
    current_value: Optional[float]
    
    # Notification settings
    notify_email: bool
    notify_webhook: bool
    
    check_frequency: int
    last_checked_at: Optional[datetime]
    risk_level: Optional[str]
    
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class AlertLogResponse(BaseModel):
    """Schema for alert log response"""
    id: int
    alert_id: int
    triggered_at: datetime
    
    trigger_value: Optional[float]
    threshold_value: Optional[float]
    
    risk_level: Optional[str]
    risk_score: Optional[float]
    
    affected_area: Optional[Dict[str, Any]]
    message: Optional[str]
    
    email_sent: bool
    webhook_sent: bool
    
    is_resolved: bool
    resolved_at: Optional[datetime]
    resolution_notes: Optional[str]
    
    created_at: datetime
    
    class Config:
        from_attributes = True


class AlertListResponse(BaseModel):
    """List of alerts response"""
    items: List[AlertResponse]
    total: int
    page: int
    page_size: int


class AlertLogListResponse(BaseModel):
    """List of alert logs response"""
    items: List[AlertLogResponse]
    total: int
    page: int
    page_size: int


class AlertThresholdConfig(BaseModel):
    """Configuration for alert thresholds"""
    alert_type: AlertType
    operator: ThresholdOperator
    value: float
    description: str
