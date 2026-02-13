"""
NDVI (Normalized Difference Vegetation Index) Service
"""

import ee
from typing import Dict, Any, List, Optional
from datetime import date, datetime, timedelta
import logging

from app.services.geospatial.earth_engine import EarthEngineService
from app.services.geospatial.geometry_utils import geometry_to_ee_geometry

logger = logging.getLogger(__name__)


class NDVIService:
    """Service for NDVI calculation and analysis"""
    
    # NDVI visualization parameters
    NDVI_VIS_PARAMS = {
        'min': -0.2,
        'max': 0.8,
        'palette': [
            '#d73027',  # Very low (red)
            '#fc8d59',  # Low (orange)
            '#fee08b',  # Moderate (yellow)
            '#d9ef8b',  # Medium (light green)
            '#91cf60',  # High (green)
            '#1a9850'   # Very high (dark green)
        ]
    }
    
    @staticmethod
    def calculate_ndvi(image: ee.Image) -> ee.Image:
        """
        Calculate NDVI from Sentinel-2 image.
        NDVI = (NIR - Red) / (NIR + Red)
        
        For Sentinel-2: NIR = B8, Red = B4
        """
        ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
        return ndvi
    
    @classmethod
    def analyze(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        cloud_threshold: float = 20.0,
        generate_timeseries: bool = True
    ) -> Dict[str, Any]:
        """
        Perform complete NDVI analysis for an area.
        
        Args:
            geojson: GeoJSON geometry
            start_date: Analysis start date
            end_date: Analysis end date
            cloud_threshold: Maximum cloud cover percentage
            generate_timeseries: Whether to generate time series data
            
        Returns:
            Dictionary with NDVI statistics, categories, time series, and tile URL
        """
        EarthEngineService.initialize()
        
        # Convert geometry
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get Sentinel-2 collection
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, cloud_threshold
        )
        
        # Calculate NDVI for each image
        ndvi_collection = collection.map(cls.calculate_ndvi)
        
        # Create median composite
        ndvi_composite = ndvi_collection.median()
        
        # Calculate statistics
        stats = cls._calculate_statistics(ndvi_composite, geometry)
        
        # Calculate vegetation categories
        categories = cls._calculate_categories(ndvi_composite, geometry)
        
        # Generate time series if requested
        time_series = None
        if generate_timeseries:
            time_series = cls._generate_time_series(
                ndvi_collection, geometry, start_date, end_date
            )
        
        # Generate tile URL
        tile_url = EarthEngineService.generate_tile_url(
            ndvi_composite, cls.NDVI_VIS_PARAMS
        )
        
        # Get pixel count
        pixel_count = cls._get_pixel_count(ndvi_composite, geometry)
        
        return {
            'statistics': stats,
            'categories': categories,
            'time_series': time_series,
            'tile_url': tile_url,
            'pixel_count': pixel_count
        }
    
    @staticmethod
    def _calculate_statistics(ndvi_image: ee.Image, geometry: ee.Geometry) -> Dict[str, float]:
        """Calculate NDVI statistics"""
        stats = ndvi_image.reduceRegion(
            reducer=ee.Reducer.mean()
                .combine(ee.Reducer.min(), '', True)
                .combine(ee.Reducer.max(), '', True)
                .combine(ee.Reducer.stdDev(), '', True),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        return {
            'mean': stats.get('NDVI_mean'),
            'min': stats.get('NDVI_min'),
            'max': stats.get('NDVI_max'),
            'std': stats.get('NDVI_stdDev')
        }
    
    @staticmethod
    def _calculate_categories(ndvi_image: ee.Image, geometry: ee.Geometry) -> Dict[str, float]:
        """
        Calculate percentage of area in each NDVI category.
        
        Categories:
        - Very low: < 0.1
        - Low: 0.1 - 0.2
        - Moderate: 0.2 - 0.4
        - High: 0.4 - 0.6
        - Very high: > 0.6
        """
        # Create classification
        classified = ee.Image(0) \
            .where(ndvi_image.lt(0.1), 1) \
            .where(ndvi_image.gte(0.1).And(ndvi_image.lt(0.2)), 2) \
            .where(ndvi_image.gte(0.2).And(ndvi_image.lt(0.4)), 3) \
            .where(ndvi_image.gte(0.4).And(ndvi_image.lt(0.6)), 4) \
            .where(ndvi_image.gte(0.6), 5) \
            .rename('class')
        
        # Calculate area for each class
        pixel_area = ee.Image.pixelArea()
        area_image = classified.addBands(pixel_area)
        
        areas = area_image.reduceRegion(
            reducer=ee.Reducer.sum().group(
                groupField=0,
                groupName='class'
            ),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        # Parse results
        groups = areas.get('groups', [])
        total_area = sum([g['sum'] for g in groups])
        
        categories = {
            'very_low': 0,
            'low': 0,
            'moderate': 0,
            'high': 0,
            'very_high': 0
        }
        
        class_map = {1: 'very_low', 2: 'low', 3: 'moderate', 4: 'high', 5: 'very_high'}
        
        for group in groups:
            class_name = class_map.get(group['class'])
            if class_name and total_area > 0:
                categories[class_name] = round((group['sum'] / total_area) * 100, 2)
        
        return categories
    
    @staticmethod
    def _generate_time_series(
        ndvi_collection: ee.ImageCollection,
        geometry: ee.Geometry,
        start_date: date,
        end_date: date
    ) -> List[Dict[str, Any]]:
        """Generate NDVI time series data"""
        
        def get_mean_ndvi(image):
            """Get mean NDVI for an image"""
            stats = image.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=geometry,
                scale=30,  # Lower resolution for time series
                maxPixels=1e8
            )
            return ee.Feature(None, {
                'date': image.date().format('YYYY-MM-dd'),
                'mean_ndvi': stats.get('NDVI')
            })
        
        # Map over collection
        time_series_fc = ndvi_collection.map(get_mean_ndvi)
        
        # Get as list
        result = time_series_fc.filterMetadata('mean_ndvi', 'not_equals', None) \
            .aggregate_array('date').zip(
                time_series_fc.aggregate_array('mean_ndvi')
            ).getInfo()
        
        # Format result
        time_series = []
        for item in result:
            if item[1] is not None:
                time_series.append({
                    'date': item[0],
                    'mean_ndvi': round(item[1], 4) if item[1] else None
                })
        
        # Sort by date
        time_series.sort(key=lambda x: x['date'])
        
        return time_series
    
    @staticmethod
    def _get_pixel_count(ndvi_image: ee.Image, geometry: ee.Geometry) -> int:
        """Get count of valid pixels"""
        count = ndvi_image.reduceRegion(
            reducer=ee.Reducer.count(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        return count.get('NDVI', 0)
    
    @classmethod
    def get_ndvi_trend(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        interval_days: int = 16
    ) -> List[Dict[str, Any]]:
        """
        Get NDVI trend over time with regular intervals.
        
        This is useful for AI model input.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        trends = []
        current_date = start_date
        
        while current_date < end_date:
            period_end = min(current_date + timedelta(days=interval_days), end_date)
            
            try:
                collection = EarthEngineService.get_sentinel2_collection(
                    geometry, current_date, period_end, 30
                )
                
                ndvi_collection = collection.map(cls.calculate_ndvi)
                ndvi_composite = ndvi_collection.median()
                
                # Get mean NDVI
                mean = ndvi_composite.reduceRegion(
                    reducer=ee.Reducer.mean(),
                    geometry=geometry,
                    scale=30,
                    maxPixels=1e8
                ).getInfo()
                
                trends.append({
                    'date': current_date.isoformat(),
                    'mean_ndvi': mean.get('NDVI')
                })
            except Exception as e:
                logger.warning(f"Failed to get NDVI for {current_date}: {e}")
                trends.append({
                    'date': current_date.isoformat(),
                    'mean_ndvi': None
                })
            
            current_date = period_end
        
        return trends
