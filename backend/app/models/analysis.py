"""
Analysis Result Models - NDVI, NDWI, Deforestation, LULC
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Date, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry

from app.core.database import Base


class NDVIResult(Base):
    """NDVI (Normalized Difference Vegetation Index) analysis results"""
    __tablename__ = "ndvi_results"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Analysis date range
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    
    # NDVI statistics
    mean_ndvi = Column(Float)
    min_ndvi = Column(Float)
    max_ndvi = Column(Float)
    std_ndvi = Column(Float)
    
    # NDVI by category (percentage of area)
    very_low_vegetation = Column(Float)  # NDVI < 0.1
    low_vegetation = Column(Float)       # 0.1 - 0.2
    moderate_vegetation = Column(Float)  # 0.2 - 0.4
    high_vegetation = Column(Float)      # 0.4 - 0.6
    very_high_vegetation = Column(Float) # > 0.6
    
    # Pixel data
    pixel_count = Column(Integer)
    valid_pixel_count = Column(Integer)
    
    # Time series data (JSON array)
    time_series = Column(JSON)  # [{date: "2024-01-01", mean_ndvi: 0.45}, ...]
    
    # Tile URL for map display
    tile_url = Column(Text)
    
    # Processing status
    status = Column(String(50), default="processing")
    error_message = Column(Text)
    
    # Task ID for async processing
    task_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    aoi = relationship("AOI", back_populates="ndvi_results")
    
    def __repr__(self):
        return f"<NDVIResult(id={self.id}, mean_ndvi={self.mean_ndvi})>"


class NDWIResult(Base):
    """NDWI (Normalized Difference Water Index) analysis results"""
    __tablename__ = "ndwi_results"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Analysis date range
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    
    # NDWI statistics
    mean_ndwi = Column(Float)
    min_ndwi = Column(Float)
    max_ndwi = Column(Float)
    std_ndwi = Column(Float)
    
    # Water body statistics
    water_area_sqkm = Column(Float)
    water_percentage = Column(Float)
    
    # Seasonal water presence
    permanent_water = Column(Float)    # Water present > 80% of time
    seasonal_water = Column(Float)     # Water present 40-80% of time
    temporary_water = Column(Float)    # Water present < 40% of time
    
    # Water body geometry (detected water bodies)
    water_geometry = Column(Geometry(geometry_type='MULTIPOLYGON', srid=4326))
    
    # Time series data
    time_series = Column(JSON)
    
    # Tile URL
    tile_url = Column(Text)
    
    # Processing status
    status = Column(String(50), default="processing")
    error_message = Column(Text)
    task_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    aoi = relationship("AOI", back_populates="ndwi_results")
    
    def __repr__(self):
        return f"<NDWIResult(id={self.id}, water_area_sqkm={self.water_area_sqkm})>"


class DeforestationResult(Base):
    """Deforestation detection analysis results"""
    __tablename__ = "deforestation_results"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Comparison dates
    baseline_date = Column(Date, nullable=False)
    analysis_date = Column(Date, nullable=False)
    
    # Forest statistics (baseline)
    baseline_forest_area_sqkm = Column(Float)
    baseline_forest_percentage = Column(Float)
    
    # Forest statistics (analysis)
    analysis_forest_area_sqkm = Column(Float)
    analysis_forest_percentage = Column(Float)
    
    # Change statistics
    deforested_area_sqkm = Column(Float)
    deforestation_percentage = Column(Float)
    reforestation_area_sqkm = Column(Float)
    net_change_sqkm = Column(Float)
    
    # Affected regions geometry
    deforested_geometry = Column(Geometry(geometry_type='MULTIPOLYGON', srid=4326))
    
    # Pixel difference map URL
    difference_tile_url = Column(Text)
    baseline_tile_url = Column(Text)
    analysis_tile_url = Column(Text)
    
    # Detailed change data
    change_data = Column(JSON)  # Per-region breakdown
    
    # Processing status
    status = Column(String(50), default="processing")
    error_message = Column(Text)
    task_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    aoi = relationship("AOI", back_populates="deforestation_results")
    
    def __repr__(self):
        return f"<DeforestationResult(id={self.id}, deforested_area={self.deforested_area_sqkm})>"


class LULCResult(Base):
    """Land Use / Land Cover Classification results"""
    __tablename__ = "lulc_results"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Analysis date
    analysis_date = Column(Date, nullable=False)
    
    # Classification model info
    model_type = Column(String(50), default="RandomForest")
    model_version = Column(String(50))
    
    # Land cover classes (area in sq km)
    forest_area = Column(Float)
    agriculture_area = Column(Float)
    water_area = Column(Float)
    urban_area = Column(Float)
    barren_area = Column(Float)
    grassland_area = Column(Float)
    wetland_area = Column(Float)
    snow_ice_area = Column(Float)
    
    # Class percentages (JSON)
    class_percentages = Column(JSON)
    
    # Accuracy metrics
    overall_accuracy = Column(Float)
    kappa_coefficient = Column(Float)
    
    # Confusion matrix (JSON)
    confusion_matrix = Column(JSON)
    
    # Per-class accuracy
    class_accuracy = Column(JSON)
    
    # Tile URL
    tile_url = Column(Text)
    
    # Legend configuration
    legend_config = Column(JSON)
    
    # Processing status
    status = Column(String(50), default="processing")
    error_message = Column(Text)
    task_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    aoi = relationship("AOI", back_populates="lulc_results")
    
    def __repr__(self):
        return f"<LULCResult(id={self.id}, accuracy={self.overall_accuracy})>"
