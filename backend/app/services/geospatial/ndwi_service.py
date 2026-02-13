"""
NDWI (Normalized Difference Water Index) Service
"""

import ee
from typing import Dict, Any, List, Optional
from datetime import date, datetime
import logging

from app.services.geospatial.earth_engine import EarthEngineService
from app.services.geospatial.geometry_utils import geometry_to_ee_geometry

logger = logging.getLogger(__name__)


class NDWIService:
    """Service for NDWI calculation and water body detection"""
    
    # NDWI visualization parameters
    NDWI_VIS_PARAMS = {
        'min': -0.5,
        'max': 0.5,
        'palette': [
            '#ffffcc',  # Very low (land)
            '#a1dab4',  # Low
            '#41b6c4',  # Moderate
            '#2c7fb8',  # High
            '#253494'   # Very high (water)
        ]
    }
    
    # Water mask visualization
    WATER_VIS_PARAMS = {
        'min': 0,
        'max': 1,
        'palette': ['#f7fbff', '#08519c']
    }
    
    @staticmethod
    def calculate_ndwi(image: ee.Image) -> ee.Image:
        """
        Calculate NDWI from Sentinel-2 image.
        NDWI = (Green - NIR) / (Green + NIR)
        
        For Sentinel-2: Green = B3, NIR = B8
        
        Higher values indicate water bodies.
        """
        ndwi = image.normalizedDifference(['B3', 'B8']).rename('NDWI')
        return ndwi
    
    @staticmethod
    def calculate_mndwi(image: ee.Image) -> ee.Image:
        """
        Calculate Modified NDWI (MNDWI) for better water detection.
        MNDWI = (Green - SWIR) / (Green + SWIR)
        
        For Sentinel-2: Green = B3, SWIR = B11
        """
        mndwi = image.normalizedDifference(['B3', 'B11']).rename('MNDWI')
        return mndwi
    
    @classmethod
    def analyze(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        cloud_threshold: float = 20.0,
        water_threshold: float = 0.0
    ) -> Dict[str, Any]:
        """
        Perform complete NDWI analysis for water body detection.
        
        Args:
            geojson: GeoJSON geometry
            start_date: Analysis start date
            end_date: Analysis end date
            cloud_threshold: Maximum cloud cover percentage
            water_threshold: NDWI threshold for water detection
            
        Returns:
            Dictionary with NDWI statistics, water body stats, and tile URL
        """
        EarthEngineService.initialize()
        
        # Convert geometry
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get Sentinel-2 collection
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, cloud_threshold
        )
        
        # Calculate NDWI for each image
        ndwi_collection = collection.map(cls.calculate_ndwi)
        
        # Create median composite
        ndwi_composite = ndwi_collection.median()
        
        # Calculate statistics
        stats = cls._calculate_statistics(ndwi_composite, geometry)
        
        # Detect water bodies
        water_mask = ndwi_composite.gt(water_threshold)
        water_stats = cls._calculate_water_statistics(water_mask, geometry)
        
        # Calculate seasonal water presence
        seasonal_stats = cls._calculate_seasonal_water(
            ndwi_collection, geometry, water_threshold
        )
        
        # Generate tile URL
        tile_url = EarthEngineService.generate_tile_url(
            ndwi_composite, cls.NDWI_VIS_PARAMS
        )
        
        # Generate water mask tile URL
        water_tile_url = EarthEngineService.generate_tile_url(
            water_mask.selfMask(), cls.WATER_VIS_PARAMS
        )
        
        return {
            'statistics': stats,
            'water_stats': water_stats,
            'seasonal_stats': seasonal_stats,
            'tile_url': tile_url,
            'water_tile_url': water_tile_url
        }
    
    @staticmethod
    def _calculate_statistics(ndwi_image: ee.Image, geometry: ee.Geometry) -> Dict[str, float]:
        """Calculate NDWI statistics"""
        stats = ndwi_image.reduceRegion(
            reducer=ee.Reducer.mean()
                .combine(ee.Reducer.min(), '', True)
                .combine(ee.Reducer.max(), '', True)
                .combine(ee.Reducer.stdDev(), '', True),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        return {
            'mean': stats.get('NDWI_mean'),
            'min': stats.get('NDWI_min'),
            'max': stats.get('NDWI_max'),
            'std': stats.get('NDWI_stdDev')
        }
    
    @staticmethod
    def _calculate_water_statistics(
        water_mask: ee.Image,
        geometry: ee.Geometry
    ) -> Dict[str, float]:
        """Calculate water body statistics"""
        
        # Calculate areas
        pixel_area = ee.Image.pixelArea()
        water_area_image = water_mask.multiply(pixel_area)
        total_area_image = pixel_area.clip(geometry)
        
        water_area = water_area_image.reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        total_area = total_area_image.reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        water_sqm = water_area.get('NDWI', 0) or 0
        total_sqm = total_area.get('area', 1) or 1
        
        water_sqkm = water_sqm / 1_000_000
        water_percentage = (water_sqm / total_sqm) * 100 if total_sqm > 0 else 0
        
        return {
            'water_area_sqkm': round(water_sqkm, 4),
            'water_percentage': round(water_percentage, 2)
        }
    
    @staticmethod
    def _calculate_seasonal_water(
        ndwi_collection: ee.ImageCollection,
        geometry: ee.Geometry,
        water_threshold: float
    ) -> Dict[str, float]:
        """
        Calculate seasonal water presence.
        
        - Permanent water: Present > 80% of time
        - Seasonal water: Present 40-80% of time
        - Temporary water: Present < 40% of time
        """
        # Create water occurrence map
        def to_water_mask(image):
            return image.gt(water_threshold).rename('water')
        
        water_masks = ndwi_collection.map(to_water_mask)
        
        # Calculate water occurrence frequency
        occurrence = water_masks.mean()  # 0-1 frequency
        
        # Classify by permanence
        permanent = occurrence.gte(0.8)
        seasonal = occurrence.gte(0.4).And(occurrence.lt(0.8))
        temporary = occurrence.gt(0).And(occurrence.lt(0.4))
        
        # Calculate areas
        pixel_area = ee.Image.pixelArea()
        
        def get_area(mask):
            area = mask.multiply(pixel_area).reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=geometry,
                scale=30,
                maxPixels=1e8
            ).getInfo()
            return (area.get('water', 0) or 0) / 1_000_000  # Convert to sq km
        
        return {
            'permanent_water': round(get_area(permanent), 4),
            'seasonal_water': round(get_area(seasonal), 4),
            'temporary_water': round(get_area(temporary), 4)
        }
    
    @classmethod
    def get_water_body_geometry(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        water_threshold: float = 0.0
    ) -> Dict[str, Any]:
        """
        Extract water body geometry as GeoJSON.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, 20
        )
        
        ndwi_collection = collection.map(cls.calculate_ndwi)
        ndwi_composite = ndwi_collection.median()
        
        # Create water mask
        water_mask = ndwi_composite.gt(water_threshold)
        
        # Convert to vector
        vectors = water_mask.selfMask().reduceToVectors(
            geometry=geometry,
            scale=30,
            maxPixels=1e8,
            geometryType='polygon'
        )
        
        # Get as GeoJSON
        geojson_result = vectors.getInfo()
        
        return geojson_result
