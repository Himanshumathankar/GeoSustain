"""
Report-related Pydantic schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date


class ReportSection(BaseModel):
    """Report section configuration"""
    title: str
    type: str  # text, chart, map, table, statistics
    content: Optional[Dict[str, Any]] = None


class ReportCreate(BaseModel):
    """Schema for creating a report"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    report_type: str = Field(default="analysis")  # analysis, summary, comparison, custom
    
    # AOIs to include
    aoi_ids: List[int] = Field(..., min_length=1)
    
    # Date range
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    
    # Content options
    include_ndvi: bool = True
    include_ndwi: bool = True
    include_deforestation: bool = True
    include_lulc: bool = True
    include_ai_predictions: bool = True
    include_alerts: bool = True
    
    # Custom sections
    sections: Optional[List[ReportSection]] = None


class ReportUpdate(BaseModel):
    """Schema for updating report metadata"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None


class ReportResponse(BaseModel):
    """Schema for report response"""
    id: int
    user_id: int
    title: str
    description: Optional[str]
    report_type: Optional[str]
    
    # Content configuration
    include_ndvi: bool
    include_ndwi: bool
    include_deforestation: bool
    include_lulc: bool
    include_ai_predictions: bool
    include_alerts: bool
    
    aoi_ids: Optional[List[int]]
    
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    
    # File info
    file_name: Optional[str]
    file_size: Optional[int]
    file_format: str
    
    # Status
    status: str
    error_message: Optional[str]
    task_id: Optional[str]
    
    # Download info
    download_count: int
    last_downloaded_at: Optional[datetime]
    expires_at: Optional[datetime]
    
    created_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    """List of reports response"""
    items: List[ReportResponse]
    total: int
    page: int
    page_size: int


class ReportDownloadResponse(BaseModel):
    """Response for report download"""
    download_url: str
    file_name: str
    file_size: int
    expires_at: datetime
