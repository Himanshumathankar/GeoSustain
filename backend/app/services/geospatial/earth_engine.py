"""
Google Earth Engine Service - Core initialization and utilities
"""

import ee
from typing import Optional, Dict, Any
from datetime import date, datetime
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class EarthEngineService:
    """Google Earth Engine service wrapper"""
    
    _initialized = False
    
    @classmethod
    def initialize(cls):
        """Initialize Earth Engine with service account credentials"""
        if cls._initialized:
            return
        
        try:
            if settings.GEE_SERVICE_ACCOUNT and settings.GEE_PRIVATE_KEY_PATH:
                # Use service account credentials
                credentials = ee.ServiceAccountCredentials(
                    settings.GEE_SERVICE_ACCOUNT,
                    settings.GEE_PRIVATE_KEY_PATH
                )
                ee.Initialize(credentials, project=settings.GEE_PROJECT_ID)
            else:
                # Use default credentials (for development)
                ee.Initialize()
            
            cls._initialized = True
            logger.info("Earth Engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Earth Engine: {e}")
            raise
    
    @staticmethod
    def get_sentinel2_collection(
        geometry: ee.Geometry,
        start_date: date,
        end_date: date,
        cloud_threshold: float = 20.0
    ) -> ee.ImageCollection:
        """
        Get Sentinel-2 Surface Reflectance collection with cloud masking.
        
        Args:
            geometry: Area of interest
            start_date: Start date for imagery
            end_date: End date for imagery
            cloud_threshold: Maximum cloud cover percentage
            
        Returns:
            Filtered and cloud-masked image collection
        """
        EarthEngineService.initialize()
        
        def mask_clouds(image):
            """Cloud masking function for Sentinel-2"""
            # Get QA band
            qa = image.select('QA60')
            
            # Bits 10 and 11 are clouds and cirrus
            cloud_bit_mask = 1 << 10
            cirrus_bit_mask = 1 << 11
            
            # Create mask
            mask = (qa.bitwiseAnd(cloud_bit_mask).eq(0)
                   .And(qa.bitwiseAnd(cirrus_bit_mask).eq(0)))
            
            return image.updateMask(mask).divide(10000)  # Scale to 0-1
        
        # Get collection
        collection = (
            ee.ImageCollection('COPERNICUS/S2_SR')
            .filterBounds(geometry)
            .filterDate(start_date.isoformat(), end_date.isoformat())
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_threshold))
            .map(mask_clouds)
        )
        
        return collection
    
    @staticmethod
    def get_landsat8_collection(
        geometry: ee.Geometry,
        start_date: date,
        end_date: date,
        cloud_threshold: float = 20.0
    ) -> ee.ImageCollection:
        """
        Get Landsat 8 Surface Reflectance collection with cloud masking.
        """
        EarthEngineService.initialize()
        
        def mask_clouds(image):
            """Cloud masking for Landsat 8"""
            qa = image.select('QA_PIXEL')
            
            # Bit values for clouds
            cloud_shadow = 1 << 3
            clouds = 1 << 4
            
            mask = (qa.bitwiseAnd(cloud_shadow).eq(0)
                   .And(qa.bitwiseAnd(clouds).eq(0)))
            
            return image.updateMask(mask).divide(10000)
        
        collection = (
            ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
            .filterBounds(geometry)
            .filterDate(start_date.isoformat(), end_date.isoformat())
            .filter(ee.Filter.lt('CLOUD_COVER', cloud_threshold))
            .map(mask_clouds)
        )
        
        return collection
    
    @staticmethod
    def generate_tile_url(image: ee.Image, vis_params: Dict[str, Any]) -> str:
        """
        Generate tile URL for displaying image on map.
        
        Args:
            image: Earth Engine image
            vis_params: Visualization parameters
            
        Returns:
            Tile URL template
        """
        EarthEngineService.initialize()
        
        map_id = image.getMapId(vis_params)
        return map_id['tile_fetcher'].url_format
    
    @staticmethod
    def compute_statistics(
        image: ee.Image,
        geometry: ee.Geometry,
        band: str,
        scale: int = 10
    ) -> Dict[str, float]:
        """
        Compute statistics for an image band over a geometry.
        
        Returns:
            Dictionary with mean, min, max, std statistics
        """
        EarthEngineService.initialize()
        
        stats = image.select(band).reduceRegion(
            reducer=ee.Reducer.mean()
                .combine(ee.Reducer.min(), '', True)
                .combine(ee.Reducer.max(), '', True)
                .combine(ee.Reducer.stdDev(), '', True),
            geometry=geometry,
            scale=scale,
            maxPixels=1e9
        )
        
        return stats.getInfo()
    
    @staticmethod
    def compute_histogram(
        image: ee.Image,
        geometry: ee.Geometry,
        band: str,
        min_val: float,
        max_val: float,
        num_buckets: int = 100,
        scale: int = 10
    ) -> Dict[str, Any]:
        """
        Compute histogram for an image band.
        """
        EarthEngineService.initialize()
        
        histogram = image.select(band).reduceRegion(
            reducer=ee.Reducer.histogram(num_buckets, min_val, (max_val - min_val) / num_buckets),
            geometry=geometry,
            scale=scale,
            maxPixels=1e9
        )
        
        return histogram.getInfo()
    
    @staticmethod
    def export_to_drive(
        image: ee.Image,
        description: str,
        folder: str,
        region: ee.Geometry,
        scale: int = 10,
        file_format: str = 'GeoTIFF'
    ) -> ee.batch.Task:
        """
        Export image to Google Drive.
        """
        EarthEngineService.initialize()
        
        task = ee.batch.Export.image.toDrive(
            image=image,
            description=description,
            folder=folder,
            region=region,
            scale=scale,
            fileFormat=file_format
        )
        task.start()
        
        return task
