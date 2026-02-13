"""
Area of Interest (AOI) Model with PostGIS geometry support
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry

from app.core.database import Base


class AOI(Base):
    """Area of Interest model with spatial geometry"""
    __tablename__ = "aoi"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # PostGIS geometry column (Polygon or MultiPolygon)
    geometry = Column(Geometry(geometry_type='GEOMETRY', srid=4326), nullable=False)
    
    # Bounding box for quick filtering
    min_lat = Column(Float)
    max_lat = Column(Float)
    min_lon = Column(Float)
    max_lon = Column(Float)
    
    # Area in square kilometers
    area_sqkm = Column(Float)
    
    # GeoJSON representation (stored for quick access)
    geojson = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="aois")
    ndvi_results = relationship("NDVIResult", back_populates="aoi", cascade="all, delete-orphan")
    ndwi_results = relationship("NDWIResult", back_populates="aoi", cascade="all, delete-orphan")
    deforestation_results = relationship("DeforestationResult", back_populates="aoi", cascade="all, delete-orphan")
    lulc_results = relationship("LULCResult", back_populates="aoi", cascade="all, delete-orphan")
    ai_predictions = relationship("AIPrediction", back_populates="aoi", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="aoi", cascade="all, delete-orphan")
    satellite_images = relationship("SatelliteImage", back_populates="aoi", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<AOI(id={self.id}, name={self.name})>"
