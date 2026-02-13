"""
Background Tasks for Geospatial Analysis
"""

import asyncio
from datetime import date, datetime
from typing import Dict, Any
import logging

from app.tasks.celery_app import celery_app
from app.core.database import AsyncSessionLocal
from app.models.analysis import NDVIResult, NDWIResult, DeforestationResult, LULCResult
from app.services.geospatial.ndvi_service import NDVIService
from app.services.geospatial.ndwi_service import NDWIService
from app.services.geospatial.deforestation_service import DeforestationService
from app.services.geospatial.lulc_service import LULCService

logger = logging.getLogger(__name__)


def run_async(coro):
    """Helper to run async code in sync context."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def update_ndvi_result(result_id: int, data: Dict[str, Any], status: str):
    """Update NDVI result in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(NDVIResult).where(NDVIResult.id == result_id)
        )
        ndvi_result = result.scalar_one_or_none()
        
        if ndvi_result:
            ndvi_result.status = status
            
            if status == "completed":
                ndvi_result.mean_ndvi = data.get('mean_ndvi')
                ndvi_result.min_ndvi = data.get('min_ndvi')
                ndvi_result.max_ndvi = data.get('max_ndvi')
                ndvi_result.std_ndvi = data.get('std_ndvi')
                ndvi_result.very_low_vegetation = data.get('very_low_vegetation')
                ndvi_result.low_vegetation = data.get('low_vegetation')
                ndvi_result.moderate_vegetation = data.get('moderate_vegetation')
                ndvi_result.high_vegetation = data.get('high_vegetation')
                ndvi_result.very_high_vegetation = data.get('very_high_vegetation')
                ndvi_result.pixel_count = data.get('pixel_count')
                ndvi_result.valid_pixel_count = data.get('valid_pixel_count')
                ndvi_result.time_series = data.get('time_series')
                ndvi_result.tile_url = data.get('tile_url')
                ndvi_result.completed_at = datetime.utcnow()
            elif status == "failed":
                ndvi_result.error_message = data.get('error_message')
            
            await session.commit()


async def update_ndwi_result(result_id: int, data: Dict[str, Any], status: str):
    """Update NDWI result in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(NDWIResult).where(NDWIResult.id == result_id)
        )
        ndwi_result = result.scalar_one_or_none()
        
        if ndwi_result:
            ndwi_result.status = status
            
            if status == "completed":
                ndwi_result.mean_ndwi = data.get('mean_ndwi')
                ndwi_result.min_ndwi = data.get('min_ndwi')
                ndwi_result.max_ndwi = data.get('max_ndwi')
                ndwi_result.std_ndwi = data.get('std_ndwi')
                ndwi_result.water_area_sqkm = data.get('water_area_sqkm')
                ndwi_result.water_percentage = data.get('water_percentage')
                ndwi_result.permanent_water = data.get('permanent_water')
                ndwi_result.seasonal_water = data.get('seasonal_water')
                ndwi_result.temporary_water = data.get('temporary_water')
                ndwi_result.time_series = data.get('time_series')
                ndwi_result.tile_url = data.get('tile_url')
                ndwi_result.completed_at = datetime.utcnow()
            elif status == "failed":
                ndwi_result.error_message = data.get('error_message')
            
            await session.commit()


async def update_deforestation_result(result_id: int, data: Dict[str, Any], status: str):
    """Update Deforestation result in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(DeforestationResult).where(DeforestationResult.id == result_id)
        )
        deforestation_result = result.scalar_one_or_none()
        
        if deforestation_result:
            deforestation_result.status = status
            
            if status == "completed":
                deforestation_result.baseline_forest_area_sqkm = data.get('baseline_forest_area_sqkm')
                deforestation_result.baseline_forest_percentage = data.get('baseline_forest_percentage')
                deforestation_result.analysis_forest_area_sqkm = data.get('analysis_forest_area_sqkm')
                deforestation_result.analysis_forest_percentage = data.get('analysis_forest_percentage')
                deforestation_result.deforested_area_sqkm = data.get('deforested_area_sqkm')
                deforestation_result.deforestation_percentage = data.get('deforestation_percentage')
                deforestation_result.reforestation_area_sqkm = data.get('reforestation_area_sqkm')
                deforestation_result.net_change_sqkm = data.get('net_change_sqkm')
                deforestation_result.baseline_tile_url = data.get('baseline_tile_url')
                deforestation_result.analysis_tile_url = data.get('analysis_tile_url')
                deforestation_result.difference_tile_url = data.get('difference_tile_url')
                deforestation_result.change_data = data.get('change_data')
                deforestation_result.completed_at = datetime.utcnow()
            elif status == "failed":
                deforestation_result.error_message = data.get('error_message')
            
            await session.commit()


async def update_lulc_result(result_id: int, data: Dict[str, Any], status: str):
    """Update LULC result in database."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(LULCResult).where(LULCResult.id == result_id)
        )
        lulc_result = result.scalar_one_or_none()
        
        if lulc_result:
            lulc_result.status = status
            
            if status == "completed":
                lulc_result.forest_area = data.get('forest_area')
                lulc_result.agriculture_area = data.get('agriculture_area')
                lulc_result.water_area = data.get('water_area')
                lulc_result.urban_area = data.get('urban_area')
                lulc_result.barren_area = data.get('barren_area')
                lulc_result.grassland_area = data.get('grassland_area')
                lulc_result.wetland_area = data.get('wetland_area')
                lulc_result.snow_ice_area = data.get('snow_ice_area')
                lulc_result.class_percentages = data.get('class_percentages')
                lulc_result.overall_accuracy = data.get('overall_accuracy')
                lulc_result.kappa_coefficient = data.get('kappa_coefficient')
                lulc_result.confusion_matrix = data.get('confusion_matrix')
                lulc_result.class_accuracy = data.get('class_accuracy')
                lulc_result.tile_url = data.get('tile_url')
                lulc_result.legend_config = data.get('legend_config')
                lulc_result.completed_at = datetime.utcnow()
            elif status == "failed":
                lulc_result.error_message = data.get('error_message')
            
            await session.commit()


def process_ndvi_task(
    result_id: int,
    geojson: Dict[str, Any],
    start_date: date,
    end_date: date,
    cloud_threshold: float,
    generate_timeseries: bool
):
    """
    Process NDVI analysis task.
    
    This function is called from the API endpoint as a background task.
    """
    logger.info(f"Starting NDVI processing for result {result_id}")
    
    try:
        # Update status to processing
        run_async(update_ndvi_result(result_id, {}, "processing"))
        
        # Initialize service
        ndvi_service = NDVIService()
        
        # Process NDVI
        result = ndvi_service.calculate_ndvi(
            geojson=geojson,
            start_date=start_date,
            end_date=end_date,
            cloud_threshold=cloud_threshold,
            generate_timeseries=generate_timeseries
        )
        
        # Update with results
        run_async(update_ndvi_result(result_id, result, "completed"))
        
        logger.info(f"NDVI processing completed for result {result_id}")
        return result
        
    except Exception as e:
        logger.error(f"NDVI processing failed for result {result_id}: {str(e)}")
        run_async(update_ndvi_result(result_id, {"error_message": str(e)}, "failed"))
        raise


def process_ndwi_task(
    result_id: int,
    geojson: Dict[str, Any],
    start_date: date,
    end_date: date,
    cloud_threshold: float,
    water_threshold: float
):
    """Process NDWI analysis task."""
    logger.info(f"Starting NDWI processing for result {result_id}")
    
    try:
        run_async(update_ndwi_result(result_id, {}, "processing"))
        
        ndwi_service = NDWIService()
        
        result = ndwi_service.calculate_ndwi(
            geojson=geojson,
            start_date=start_date,
            end_date=end_date,
            cloud_threshold=cloud_threshold,
            water_threshold=water_threshold
        )
        
        run_async(update_ndwi_result(result_id, result, "completed"))
        
        logger.info(f"NDWI processing completed for result {result_id}")
        return result
        
    except Exception as e:
        logger.error(f"NDWI processing failed for result {result_id}: {str(e)}")
        run_async(update_ndwi_result(result_id, {"error_message": str(e)}, "failed"))
        raise


def process_deforestation_task(
    result_id: int,
    geojson: Dict[str, Any],
    baseline_date: date,
    analysis_date: date,
    cloud_threshold: float,
    forest_threshold: float
):
    """Process deforestation detection task."""
    logger.info(f"Starting deforestation detection for result {result_id}")
    
    try:
        run_async(update_deforestation_result(result_id, {}, "processing"))
        
        deforestation_service = DeforestationService()
        
        result = deforestation_service.detect_deforestation(
            geojson=geojson,
            baseline_date=baseline_date,
            analysis_date=analysis_date,
            cloud_threshold=cloud_threshold,
            forest_threshold=forest_threshold
        )
        
        run_async(update_deforestation_result(result_id, result, "completed"))
        
        logger.info(f"Deforestation detection completed for result {result_id}")
        return result
        
    except Exception as e:
        logger.error(f"Deforestation detection failed for result {result_id}: {str(e)}")
        run_async(update_deforestation_result(result_id, {"error_message": str(e)}, "failed"))
        raise


def process_lulc_task(
    result_id: int,
    geojson: Dict[str, Any],
    analysis_date: date,
    cloud_threshold: float,
    classification_scheme: str
):
    """Process LULC classification task."""
    logger.info(f"Starting LULC classification for result {result_id}")
    
    try:
        run_async(update_lulc_result(result_id, {}, "processing"))
        
        lulc_service = LULCService()
        
        result = lulc_service.classify_land_cover(
            geojson=geojson,
            analysis_date=analysis_date,
            cloud_threshold=cloud_threshold,
            classification_scheme=classification_scheme
        )
        
        run_async(update_lulc_result(result_id, result, "completed"))
        
        logger.info(f"LULC classification completed for result {result_id}")
        return result
        
    except Exception as e:
        logger.error(f"LULC classification failed for result {result_id}: {str(e)}")
        run_async(update_lulc_result(result_id, {"error_message": str(e)}, "failed"))
        raise


# Celery task decorators for async processing
@celery_app.task(bind=True, max_retries=3)
def celery_process_ndvi(self, result_id: int, geojson: Dict, 
                        start_date: str, end_date: str,
                        cloud_threshold: float, generate_timeseries: bool):
    """Celery task wrapper for NDVI processing."""
    try:
        from datetime import datetime
        start = datetime.fromisoformat(start_date).date()
        end = datetime.fromisoformat(end_date).date()
        
        return process_ndvi_task(
            result_id, geojson, start, end, cloud_threshold, generate_timeseries
        )
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def celery_process_ndwi(self, result_id: int, geojson: Dict,
                        start_date: str, end_date: str,
                        cloud_threshold: float, water_threshold: float):
    """Celery task wrapper for NDWI processing."""
    try:
        from datetime import datetime
        start = datetime.fromisoformat(start_date).date()
        end = datetime.fromisoformat(end_date).date()
        
        return process_ndwi_task(
            result_id, geojson, start, end, cloud_threshold, water_threshold
        )
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def celery_process_deforestation(self, result_id: int, geojson: Dict,
                                  baseline_date: str, analysis_date: str,
                                  cloud_threshold: float, forest_threshold: float):
    """Celery task wrapper for deforestation detection."""
    try:
        from datetime import datetime
        baseline = datetime.fromisoformat(baseline_date).date()
        analysis = datetime.fromisoformat(analysis_date).date()
        
        return process_deforestation_task(
            result_id, geojson, baseline, analysis, cloud_threshold, forest_threshold
        )
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def celery_process_lulc(self, result_id: int, geojson: Dict,
                        analysis_date: str, cloud_threshold: float,
                        classification_scheme: str):
    """Celery task wrapper for LULC classification."""
    try:
        from datetime import datetime
        analysis = datetime.fromisoformat(analysis_date).date()
        
        return process_lulc_task(
            result_id, geojson, analysis, cloud_threshold, classification_scheme
        )
    except Exception as exc:
        self.retry(exc=exc, countdown=60)
