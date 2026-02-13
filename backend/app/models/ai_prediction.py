"""
AI Prediction Models - Drought, Deforestation Risk, Crop Stress
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Date, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class AIPrediction(Base):
    """AI/ML Prediction results"""
    __tablename__ = "ai_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Prediction type
    prediction_type = Column(String(50), nullable=False, index=True)  # drought, deforestation_risk, crop_stress
    
    # Model information
    model_name = Column(String(100))
    model_version = Column(String(50))
    
    # Input data date range
    input_start_date = Column(Date)
    input_end_date = Column(Date)
    
    # Prediction target date
    prediction_date = Column(Date)
    
    # ===============================
    # DROUGHT PREDICTION FIELDS
    # ===============================
    drought_risk_score = Column(Float)  # 0-100
    drought_severity = Column(String(50))  # none, mild, moderate, severe, extreme
    drought_probability = Column(Float)  # 0-1
    
    # NDVI trend data used for prediction
    ndvi_trend_data = Column(JSON)
    
    # ===============================
    # DEFORESTATION RISK FIELDS
    # ===============================
    deforestation_risk_score = Column(Float)  # 0-100
    deforestation_probability = Column(Float)  # 0-1
    risk_hotspots = Column(JSON)  # GeoJSON of high-risk areas
    trend_analysis = Column(JSON)  # Historical trend data
    anomaly_score = Column(Float)
    
    # ===============================
    # CROP STRESS FIELDS
    # ===============================
    crop_stress_level = Column(String(50))  # none, low, moderate, high, critical
    crop_stress_score = Column(Float)  # 0-100
    affected_area_sqkm = Column(Float)
    affected_area_percentage = Column(Float)
    stress_regions = Column(JSON)  # GeoJSON of stressed regions
    ndvi_anomaly_score = Column(Float)
    
    # ===============================
    # COMMON FIELDS
    # ===============================
    # Confidence metrics
    confidence_score = Column(Float)  # Model confidence
    uncertainty = Column(Float)
    
    # Model evaluation metrics
    model_metrics = Column(JSON)  # accuracy, precision, recall, f1, etc.
    
    # Feature importance
    feature_importance = Column(JSON)
    
    # Raw prediction output
    raw_prediction = Column(JSON)
    
    # Visualization tile URL
    tile_url = Column(Text)
    
    # Processing status
    status = Column(String(50), default="processing")
    error_message = Column(Text)
    task_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    aoi = relationship("AOI", back_populates="ai_predictions")
    
    def __repr__(self):
        return f"<AIPrediction(id={self.id}, type={self.prediction_type})>"
