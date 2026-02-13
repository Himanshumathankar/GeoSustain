"""
Deforestation Detection Service
Multi-temporal analysis for forest change detection
"""

import ee
from typing import Dict, Any, List, Optional, Tuple
from datetime import date, datetime
import logging

from app.services.geospatial.earth_engine import EarthEngineService
from app.services.geospatial.geometry_utils import geometry_to_ee_geometry
from app.services.geospatial.ndvi_service import NDVIService

logger = logging.getLogger(__name__)


class DeforestationService:
    """Service for deforestation detection and forest monitoring"""
    
    # Forest/Non-forest visualization
    FOREST_VIS_PARAMS = {
        'min': 0,
        'max': 1,
        'palette': ['#f5f5f5', '#228b22']  # Light gray, Forest green
    }
    
    # Change visualization (loss in red, gain in green)
    CHANGE_VIS_PARAMS = {
        'min': -1,
        'max': 1,
        'palette': ['#ff0000', '#f5f5f5', '#00ff00']  # Loss, No change, Gain
    }
    
    # NDVI threshold for forest classification
    FOREST_NDVI_THRESHOLD = 0.4
    
    @classmethod
    def detect_change(
        cls,
        geojson: Dict[str, Any],
        baseline_start: date,
        baseline_end: date,
        current_start: date,
        current_end: date,
        cloud_threshold: float = 20.0,
        ndvi_change_threshold: float = 0.15
    ) -> Dict[str, Any]:
        """
        Detect deforestation by comparing two time periods.
        
        Args:
            geojson: Area of interest as GeoJSON
            baseline_start/end: Reference period dates
            current_start/end: Current period dates
            cloud_threshold: Maximum cloud cover percentage
            ndvi_change_threshold: Minimum NDVI decrease to classify as loss
            
        Returns:
            Dictionary with change statistics and tile URLs
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get baseline NDVI composite
        baseline_collection = EarthEngineService.get_sentinel2_collection(
            geometry, baseline_start, baseline_end, cloud_threshold
        )
        baseline_ndvi = baseline_collection.map(NDVIService.calculate_ndvi).median()
        
        # Get current NDVI composite
        current_collection = EarthEngineService.get_sentinel2_collection(
            geometry, current_start, current_end, cloud_threshold
        )
        current_ndvi = current_collection.map(NDVIService.calculate_ndvi).median()
        
        # Calculate NDVI difference
        ndvi_change = current_ndvi.subtract(baseline_ndvi).rename('change')
        
        # Classify forest in baseline
        baseline_forest = baseline_ndvi.gte(cls.FOREST_NDVI_THRESHOLD).rename('baseline_forest')
        
        # Detect loss (significant NDVI decrease in forested areas)
        forest_loss = baseline_forest.And(
            ndvi_change.lt(-ndvi_change_threshold)
        ).rename('forest_loss')
        
        # Detect gain (significant NDVI increase in non-forest to forest)
        non_forest_baseline = baseline_ndvi.lt(cls.FOREST_NDVI_THRESHOLD)
        forest_current = current_ndvi.gte(cls.FOREST_NDVI_THRESHOLD)
        forest_gain = non_forest_baseline.And(forest_current).And(
            ndvi_change.gt(ndvi_change_threshold)
        ).rename('forest_gain')
        
        # Calculate statistics
        change_stats = cls._calculate_change_statistics(
            baseline_forest, forest_loss, forest_gain, geometry
        )
        
        # Generate tile URLs
        change_image = forest_gain.multiply(1).subtract(forest_loss.multiply(1))
        
        tile_urls = {
            'baseline_forest': EarthEngineService.generate_tile_url(
                baseline_forest.selfMask(), cls.FOREST_VIS_PARAMS
            ),
            'change': EarthEngineService.generate_tile_url(
                change_image.selfMask(), cls.CHANGE_VIS_PARAMS
            ),
            'ndvi_baseline': EarthEngineService.generate_tile_url(
                baseline_ndvi, NDVIService.NDVI_VIS_PARAMS
            ),
            'ndvi_current': EarthEngineService.generate_tile_url(
                current_ndvi, NDVIService.NDVI_VIS_PARAMS
            )
        }
        
        return {
            'statistics': change_stats,
            'tile_urls': tile_urls,
            'analysis_periods': {
                'baseline': {
                    'start': baseline_start.isoformat(),
                    'end': baseline_end.isoformat()
                },
                'current': {
                    'start': current_start.isoformat(),
                    'end': current_end.isoformat()
                }
            }
        }
    
    @staticmethod
    def _calculate_change_statistics(
        baseline_forest: ee.Image,
        forest_loss: ee.Image,
        forest_gain: ee.Image,
        geometry: ee.Geometry
    ) -> Dict[str, float]:
        """Calculate forest change statistics"""
        
        pixel_area = ee.Image.pixelArea()
        
        # Calculate areas
        baseline_area = baseline_forest.multiply(pixel_area).reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        loss_area = forest_loss.multiply(pixel_area).reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        gain_area = forest_gain.multiply(pixel_area).reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        total_area = pixel_area.reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=1e9
        ).getInfo()
        
        # Convert to sq km
        baseline_sqkm = (baseline_area.get('baseline_forest', 0) or 0) / 1_000_000
        loss_sqkm = (loss_area.get('forest_loss', 0) or 0) / 1_000_000
        gain_sqkm = (gain_area.get('forest_gain', 0) or 0) / 1_000_000
        total_sqkm = (total_area.get('area', 1) or 1) / 1_000_000
        
        net_change = gain_sqkm - loss_sqkm
        
        return {
            'total_area_sqkm': round(total_sqkm, 4),
            'baseline_forest_sqkm': round(baseline_sqkm, 4),
            'baseline_forest_percentage': round((baseline_sqkm / total_sqkm) * 100, 2),
            'forest_loss_sqkm': round(loss_sqkm, 4),
            'forest_gain_sqkm': round(gain_sqkm, 4),
            'net_change_sqkm': round(net_change, 4),
            'loss_percentage': round((loss_sqkm / baseline_sqkm) * 100, 2) if baseline_sqkm > 0 else 0
        }
    
    @classmethod
    def get_annual_forest_change(
        cls,
        geojson: Dict[str, Any],
        start_year: int,
        end_year: int
    ) -> List[Dict[str, Any]]:
        """
        Calculate annual forest change over multiple years.
        
        Returns yearly statistics for trend analysis.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        results = []
        
        previous_ndvi = None
        previous_forest_area = None
        
        for year in range(start_year, end_year + 1):
            year_start = date(year, 1, 1)
            year_end = date(year, 12, 31)
            
            try:
                collection = EarthEngineService.get_sentinel2_collection(
                    geometry, year_start, year_end, 30
                )
                
                # Calculate median NDVI
                ndvi = collection.map(NDVIService.calculate_ndvi).median()
                
                # Classify forest
                forest = ndvi.gte(cls.FOREST_NDVI_THRESHOLD)
                
                # Calculate forest area
                pixel_area = ee.Image.pixelArea()
                forest_area = forest.multiply(pixel_area).reduceRegion(
                    reducer=ee.Reducer.sum(),
                    geometry=geometry,
                    scale=30,
                    maxPixels=1e8
                ).getInfo()
                
                forest_sqkm = (forest_area.get('NDVI', 0) or 0) / 1_000_000
                
                # Calculate change from previous year
                annual_change = None
                if previous_forest_area is not None:
                    annual_change = forest_sqkm - previous_forest_area
                
                results.append({
                    'year': year,
                    'forest_area_sqkm': round(forest_sqkm, 4),
                    'annual_change_sqkm': round(annual_change, 4) if annual_change else None
                })
                
                previous_ndvi = ndvi
                previous_forest_area = forest_sqkm
                
            except Exception as e:
                logger.warning(f"Error processing year {year}: {e}")
                results.append({
                    'year': year,
                    'error': str(e)
                })
        
        return results
    
    @classmethod
    def detect_disturbance_hotspots(
        cls,
        geojson: Dict[str, Any],
        baseline_start: date,
        baseline_end: date,
        current_start: date,
        current_end: date,
        min_patch_size: float = 0.01  # sq km
    ) -> Dict[str, Any]:
        """
        Identify and cluster disturbance hotspots.
        
        Returns vector polygons of disturbance areas larger than threshold.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get NDVI composites
        baseline_collection = EarthEngineService.get_sentinel2_collection(
            geometry, baseline_start, baseline_end, 20
        )
        baseline_ndvi = baseline_collection.map(NDVIService.calculate_ndvi).median()
        
        current_collection = EarthEngineService.get_sentinel2_collection(
            geometry, current_start, current_end, 20
        )
        current_ndvi = current_collection.map(NDVIService.calculate_ndvi).median()
        
        # Calculate change
        ndvi_change = current_ndvi.subtract(baseline_ndvi)
        
        # Identify significant loss
        significant_loss = ndvi_change.lt(-0.15).And(
            baseline_ndvi.gte(cls.FOREST_NDVI_THRESHOLD)
        )
        
        # Apply morphological cleaning (remove noise)
        kernel = ee.Kernel.circle(radius=30, units='meters')
        cleaned = significant_loss.focal_min(kernel=kernel).focal_max(kernel=kernel)
        
        # Convert to vectors
        min_area_m2 = min_patch_size * 1_000_000
        
        vectors = cleaned.selfMask().reduceToVectors(
            geometry=geometry,
            scale=30,
            maxPixels=1e8,
            geometryType='polygon'
        )
        
        # Filter by minimum size
        def add_area(feature):
            return feature.set('area_sqkm', feature.geometry().area().divide(1_000_000))
        
        with_area = vectors.map(add_area)
        filtered = with_area.filter(ee.Filter.gte('area_sqkm', min_patch_size))
        
        # Get statistics
        count = filtered.size().getInfo()
        
        total_loss = filtered.aggregate_sum('area_sqkm').getInfo()
        
        # Get hotspots as GeoJSON
        hotspots_geojson = filtered.getInfo() if count < 1000 else None
        
        return {
            'hotspot_count': count,
            'total_disturbance_sqkm': round(total_loss or 0, 4),
            'hotspots': hotspots_geojson
        }
    
    @classmethod
    def calculate_fragmentation_metrics(
        cls,
        geojson: Dict[str, Any],
        analysis_date: date
    ) -> Dict[str, float]:
        """
        Calculate landscape fragmentation metrics for forest.
        
        Metrics:
        - Number of patches
        - Mean patch size
        - Edge density (perimeter/area ratio)
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get forest mask for date
        start_date = date(analysis_date.year, 1, 1)
        end_date = date(analysis_date.year, 12, 31)
        
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, 20
        )
        
        ndvi = collection.map(NDVIService.calculate_ndvi).median()
        forest = ndvi.gte(cls.FOREST_NDVI_THRESHOLD).selfMask()
        
        # Convert to vectors for patch analysis
        patches = forest.reduceToVectors(
            geometry=geometry,
            scale=30,
            maxPixels=1e8,
            geometryType='polygon'
        )
        
        # Calculate metrics
        def calc_metrics(feature):
            geom = feature.geometry()
            area = geom.area()
            perimeter = geom.perimeter()
            return feature.set({
                'area_sqkm': area.divide(1_000_000),
                'perimeter_km': perimeter.divide(1000),
                'shape_index': perimeter.divide(area.sqrt().multiply(4))
            })
        
        with_metrics = patches.map(calc_metrics)
        
        # Aggregate statistics
        num_patches = with_metrics.size().getInfo()
        total_area = with_metrics.aggregate_sum('area_sqkm').getInfo() or 0
        mean_size = total_area / num_patches if num_patches > 0 else 0
        total_perimeter = with_metrics.aggregate_sum('perimeter_km').getInfo() or 0
        
        return {
            'num_patches': num_patches,
            'total_forest_area_sqkm': round(total_area, 4),
            'mean_patch_size_sqkm': round(mean_size, 4),
            'total_edge_km': round(total_perimeter, 4),
            'edge_density': round(total_perimeter / total_area, 4) if total_area > 0 else 0,
            'fragmentation_score': cls._calculate_fragmentation_score(
                num_patches, mean_size, total_area
            )
        }
    
    @staticmethod
    def _calculate_fragmentation_score(
        num_patches: int,
        mean_patch_size: float,
        total_area: float
    ) -> float:
        """
        Calculate a simplified fragmentation score (0-100).
        Higher values indicate more fragmentation.
        """
        if total_area == 0:
            return 0
        
        # More patches = more fragmented
        patch_factor = min(num_patches / 100, 1) * 50
        
        # Smaller mean patch size = more fragmented
        size_factor = max(0, (1 - min(mean_patch_size / 10, 1))) * 50
        
        return round(patch_factor + size_factor, 2)
