"""
Webhook-related Pydantic schemas
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class WebhookEvent(str, Enum):
    NDVI_ALERT = "ndvi_alert"
    DEFORESTATION_ALERT = "deforestation_alert"
    DROUGHT_ALERT = "drought_alert"
    WATER_ALERT = "water_alert"
    ANALYSIS_COMPLETE = "analysis_complete"
    REPORT_READY = "report_ready"


class WebhookCreate(BaseModel):
    """Schema for creating a webhook"""
    name: str = Field(..., min_length=1, max_length=255)
    url: str = Field(..., min_length=1, max_length=1000)
    secret: Optional[str] = Field(None, max_length=255)
    headers: Optional[Dict[str, str]] = None
    events: List[WebhookEvent] = Field(default=[WebhookEvent.NDVI_ALERT])


class WebhookUpdate(BaseModel):
    """Schema for updating a webhook"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    url: Optional[str] = Field(None, min_length=1, max_length=1000)
    secret: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    events: Optional[List[WebhookEvent]] = None
    is_active: Optional[bool] = None


class WebhookResponse(BaseModel):
    """Schema for webhook response"""
    id: int
    user_id: int
    name: str
    url: str
    events: List[str]
    is_active: bool
    
    # Health metrics
    last_success_at: Optional[datetime]
    last_failure_at: Optional[datetime]
    success_count: int
    failure_count: int
    
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class WebhookLogResponse(BaseModel):
    """Schema for webhook log response"""
    id: int
    webhook_id: int
    
    event_type: Optional[str]
    event_id: Optional[str]
    
    request_url: Optional[str]
    request_body: Optional[Dict[str, Any]]
    
    response_status: Optional[int]
    response_time_ms: Optional[int]
    
    is_success: bool
    error_message: Optional[str]
    
    attempt_number: int
    next_retry_at: Optional[datetime]
    
    created_at: datetime
    
    class Config:
        from_attributes = True


class WebhookListResponse(BaseModel):
    """List of webhooks response"""
    items: List[WebhookResponse]
    total: int
    page: int
    page_size: int


class WebhookPayload(BaseModel):
    """Standard webhook payload"""
    event_type: str
    event_id: str
    timestamp: datetime
    user_id: int
    aoi_id: int
    data: Dict[str, Any]
    
    # Alert-specific fields
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    
    # GeoJSON data
    geojson: Optional[Dict[str, Any]] = None


class WebhookTestRequest(BaseModel):
    """Request to test a webhook"""
    webhook_id: int


class WebhookTestResponse(BaseModel):
    """Response from webhook test"""
    success: bool
    status_code: Optional[int]
    response_time_ms: Optional[int]
    error_message: Optional[str]
