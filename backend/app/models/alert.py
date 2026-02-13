"""
Alert and Webhook Models
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Alert(Base):
    """Alert configuration and status"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    aoi_id = Column(Integer, ForeignKey("aoi.id"), nullable=False, index=True)
    
    # Alert configuration
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Alert type
    alert_type = Column(String(50), nullable=False, index=True)  # ndvi_drop, deforestation, drought, water_change
    
    # Threshold configuration
    threshold_operator = Column(String(10))  # <, >, <=, >=, ==
    threshold_value = Column(Float)
    
    # For NDVI drop alerts
    ndvi_drop_threshold = Column(Float)  # e.g., 0.1 (10% drop)
    
    # For deforestation alerts
    deforestation_threshold = Column(Float)  # Area in sq km
    
    # For drought alerts
    drought_risk_threshold = Column(Float)  # Risk score threshold
    
    # For water change alerts
    water_change_threshold = Column(Float)  # Percentage change
    
    # Alert status
    is_active = Column(Boolean, default=True)
    is_triggered = Column(Boolean, default=False)
    last_triggered_at = Column(DateTime(timezone=True))
    trigger_count = Column(Integer, default=0)
    
    # Current monitored value
    current_value = Column(Float)
    
    # Notification settings
    notify_email = Column(Boolean, default=True)
    notify_webhook = Column(Boolean, default=False)
    
    # Check frequency (in hours)
    check_frequency = Column(Integer, default=24)
    last_checked_at = Column(DateTime(timezone=True))
    
    # Risk level when triggered
    risk_level = Column(String(50))  # low, medium, high, critical
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="alerts")
    aoi = relationship("AOI", back_populates="alerts")
    logs = relationship("AlertLog", back_populates="alert", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Alert(id={self.id}, type={self.alert_type})>"


class AlertLog(Base):
    """Log of triggered alerts"""
    __tablename__ = "alert_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=False, index=True)
    
    # Trigger information
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Values at trigger time
    trigger_value = Column(Float)
    threshold_value = Column(Float)
    
    # Risk assessment
    risk_level = Column(String(50))
    risk_score = Column(Float)
    
    # Location data (GeoJSON)
    affected_area = Column(JSON)
    
    # Message
    message = Column(Text)
    
    # Notification status
    email_sent = Column(Boolean, default=False)
    webhook_sent = Column(Boolean, default=False)
    
    # Resolution
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime(timezone=True))
    resolution_notes = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    alert = relationship("Alert", back_populates="logs")
    
    def __repr__(self):
        return f"<AlertLog(id={self.id}, alert_id={self.alert_id})>"


class Webhook(Base):
    """User-registered webhook endpoints"""
    __tablename__ = "webhooks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Webhook configuration
    name = Column(String(255), nullable=False)
    url = Column(String(1000), nullable=False)
    
    # Authentication
    secret = Column(String(255))  # For HMAC signature
    headers = Column(JSON)  # Custom headers
    
    # Event subscriptions
    events = Column(JSON)  # List of events to subscribe to
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Health metrics
    last_success_at = Column(DateTime(timezone=True))
    last_failure_at = Column(DateTime(timezone=True))
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="webhooks")
    logs = relationship("WebhookLog", back_populates="webhook", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Webhook(id={self.id}, url={self.url})>"


class WebhookLog(Base):
    """Log of webhook delivery attempts"""
    __tablename__ = "webhook_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    webhook_id = Column(Integer, ForeignKey("webhooks.id"), nullable=False, index=True)
    
    # Event information
    event_type = Column(String(100))
    event_id = Column(String(100))  # Unique event identifier
    
    # Request details
    request_url = Column(String(1000))
    request_headers = Column(JSON)
    request_body = Column(JSON)
    
    # Response details
    response_status = Column(Integer)
    response_body = Column(Text)
    response_time_ms = Column(Integer)
    
    # Delivery status
    is_success = Column(Boolean, default=False)
    error_message = Column(Text)
    
    # Retry information
    attempt_number = Column(Integer, default=1)
    next_retry_at = Column(DateTime(timezone=True))
    max_retries = Column(Integer, default=3)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    webhook = relationship("Webhook", back_populates="logs")
    
    def __repr__(self):
        return f"<WebhookLog(id={self.id}, status={self.response_status})>"
