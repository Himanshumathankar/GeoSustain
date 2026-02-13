"""
Background Tasks for AI Predictions
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, List
import logging

from app.tasks.celery_app import celery_app
from app.core.database import AsyncSessionLocal
from app.models.ai_prediction import AIPrediction
from app.services.ai.drought_model import DroughtPredictionModel
from app.services.ai.deforestation_risk_model import DeforestationRiskModel
from app.services.ai.crop_stress_model import CropStressModel

logger = logging.getLogger(__name__)


def run_async(coro):
    """Helper to run async code in sync context."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def update_prediction_result(prediction_id: int, data: Dict[str, Any], status: str):
    """Update AI prediction result in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(AIPrediction).where(AIPrediction.id == prediction_id)
        )
        prediction = result.scalar_one_or_none()
        
        if prediction:
            prediction.status = status
            
            if status == "completed":
                # Update based on prediction type
                if prediction.prediction_type == "drought":
                    prediction.drought_risk_score = data.get('risk_score')
                    prediction.drought_severity = data.get('severity', {}).get('level')
                    prediction.drought_probability = data.get('probability')
                    prediction.ndvi_trend_data = data.get('ndvi_trend_data')
                
                elif prediction.prediction_type == "deforestation_risk":
                    prediction.deforestation_risk_score = data.get('risk_score')
                    prediction.deforestation_probability = data.get('probability')
                    prediction.risk_hotspots = data.get('risk_hotspots')
                    prediction.trend_analysis = data.get('trend_analysis')
                    prediction.anomaly_score = data.get('anomaly_score')
                
                elif prediction.prediction_type == "crop_stress":
                    prediction.crop_stress_level = data.get('stress_level')
                    prediction.crop_stress_score = data.get('stress_score')
                    prediction.affected_area_percentage = data.get('affected_area_percentage')
                    prediction.stress_regions = data.get('stress_regions')
                    prediction.ndvi_anomaly_score = data.get('ndvi_anomaly_score')
                
                prediction.confidence_score = data.get('confidence_score')
                prediction.model_metrics = data.get('model_metrics')
                prediction.feature_importance = data.get('feature_importance')
                prediction.model_name = data.get('model_name')
                prediction.tile_url = data.get('tile_url')
                prediction.completed_at = datetime.utcnow()
                
            elif status == "failed":
                prediction.error_message = data.get('error_message')
            
            await session.commit()


def process_drought_prediction(
    prediction_id: int,
    ndvi_history: List[Dict],
    prediction_days: int
):
    """Process drought prediction task."""
    logger.info(f"Starting drought prediction for {prediction_id}")
    
    try:
        run_async(update_prediction_result(prediction_id, {}, "processing"))
        
        model = DroughtPredictionModel()
        result = model.predict(ndvi_history, prediction_days)
        
        run_async(update_prediction_result(prediction_id, result, "completed"))
        
        logger.info(f"Drought prediction completed for {prediction_id}")
        return result
        
    except Exception as e:
        logger.error(f"Drought prediction failed for {prediction_id}: {str(e)}")
        run_async(update_prediction_result(prediction_id, {"error_message": str(e)}, "failed"))
        raise


def process_deforestation_risk(
    prediction_id: int,
    ndvi_history: List[Dict],
    spatial_features: Dict = None
):
    """Process deforestation risk prediction task."""
    logger.info(f"Starting deforestation risk prediction for {prediction_id}")
    
    try:
        run_async(update_prediction_result(prediction_id, {}, "processing"))
        
        model = DeforestationRiskModel()
        result = model.predict(ndvi_history, spatial_features)
        
        run_async(update_prediction_result(prediction_id, result, "completed"))
        
        logger.info(f"Deforestation risk prediction completed for {prediction_id}")
        return result
        
    except Exception as e:
        logger.error(f"Deforestation risk prediction failed for {prediction_id}: {str(e)}")
        run_async(update_prediction_result(prediction_id, {"error_message": str(e)}, "failed"))
        raise


def process_crop_stress(
    prediction_id: int,
    ndvi_data: Dict,
    baseline_ndvi: float = None,
    historical_data: List[Dict] = None
):
    """Process crop stress detection task."""
    logger.info(f"Starting crop stress detection for {prediction_id}")
    
    try:
        run_async(update_prediction_result(prediction_id, {}, "processing"))
        
        model = CropStressModel()
        result = model.predict(ndvi_data, baseline_ndvi, historical_data)
        
        run_async(update_prediction_result(prediction_id, result, "completed"))
        
        logger.info(f"Crop stress detection completed for {prediction_id}")
        return result
        
    except Exception as e:
        logger.error(f"Crop stress detection failed for {prediction_id}: {str(e)}")
        run_async(update_prediction_result(prediction_id, {"error_message": str(e)}, "failed"))
        raise


# Celery task decorators
@celery_app.task(bind=True, max_retries=3)
def celery_drought_prediction(self, prediction_id: int, ndvi_history: List[Dict], 
                               prediction_days: int):
    """Celery task for drought prediction."""
    try:
        return process_drought_prediction(prediction_id, ndvi_history, prediction_days)
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def celery_deforestation_risk(self, prediction_id: int, ndvi_history: List[Dict],
                               spatial_features: Dict = None):
    """Celery task for deforestation risk prediction."""
    try:
        return process_deforestation_risk(prediction_id, ndvi_history, spatial_features)
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def celery_crop_stress(self, prediction_id: int, ndvi_data: Dict,
                       baseline_ndvi: float = None, historical_data: List[Dict] = None):
    """Celery task for crop stress detection."""
    try:
        return process_crop_stress(prediction_id, ndvi_data, baseline_ndvi, historical_data)
    except Exception as exc:
        self.retry(exc=exc, countdown=60)
