"""
Satellite Image Model
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class SatelliteImage(Base):
    """Satellite image metadata model"""
    __tablename__ = "satellite_images"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Image metadata
    image_id = Column(String(255), unique=True, index=True)  # GEE image ID
    satellite = Column(String(50), default="Sentinel-2")  # Sentinel-2, Landsat, etc.
    collection = Column(String(100))  # e.g., COPERNICUS/S2_SR
    
    # Date information
    acquisition_date = Column(Date, nullable=False, index=True)
    
    # Quality metrics
    cloud_cover = Column(Float)
    snow_cover = Column(Float)
    
    # Bands available
    bands = Column(Text)  # JSON array of band names
    
    # Resolution in meters
    resolution = Column(Float, default=10.0)
    
    # Processing status
    status = Column(String(50), default="available")
    
    # Tile URL for map display
    tile_url = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    aoi = relationship("AOI", back_populates="satellite_images")
    
    def __repr__(self):
        return f"<SatelliteImage(id={self.id}, image_id={self.image_id})>"
