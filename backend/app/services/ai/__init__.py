"""
AI Services Module Initialization
"""

from app.services.ai.drought_model import DroughtPredictionService
from app.services.ai.deforestation_risk import DeforestationRiskService
from app.services.ai.crop_stress import CropStressDetectionService

__all__ = [
    'DroughtPredictionService',
    'DeforestationRiskService',
    'CropStressDetectionService'
]
