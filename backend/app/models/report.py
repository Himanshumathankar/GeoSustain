"""
Report Model
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Report(Base):
    """Generated report model"""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Report metadata
    title = Column(String(255), nullable=False)
    description = Column(Text)
    report_type = Column(String(50))  # analysis, summary, comparison, custom
    
    # Content configuration
    include_ndvi = Column(Boolean, default=True)
    include_ndwi = Column(Boolean, default=True)
    include_deforestation = Column(Boolean, default=True)
    include_lulc = Column(Boolean, default=True)
    include_ai_predictions = Column(Boolean, default=True)
    include_alerts = Column(Boolean, default=True)
    
    # AOIs included
    aoi_ids = Column(JSON)  # List of AOI IDs
    
    # Date range for report
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    
    # Report content (sections)
    sections = Column(JSON)
    
    # Generated file info
    file_path = Column(String(500))
    file_name = Column(String(255))
    file_size = Column(Integer)  # in bytes
    file_format = Column(String(10), default="pdf")
    
    # Processing status
    status = Column(String(50), default="pending")  # pending, generating, completed, failed
    error_message = Column(Text)
    task_id = Column(String(100))
    
    # Download tracking
    download_count = Column(Integer, default=0)
    last_downloaded_at = Column(DateTime(timezone=True))
    
    # Expiry
    expires_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    user = relationship("User", back_populates="reports")
    
    def __repr__(self):
        return f"<Report(id={self.id}, title={self.title})>"
