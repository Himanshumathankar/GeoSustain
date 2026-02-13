"""
Land Use / Land Cover (LULC) Classification Service
Supervised classification using Random Forest
"""

import ee
from typing import Dict, Any, List, Optional
from datetime import date
import logging

from app.services.geospatial.earth_engine import EarthEngineService
from app.services.geospatial.geometry_utils import geometry_to_ee_geometry
from app.services.geospatial.ndvi_service import NDVIService
from app.services.geospatial.ndwi_service import NDWIService

logger = logging.getLogger(__name__)


class LULCService:
    """Service for Land Use/Land Cover classification"""
    
    # Standard LULC classes
    LULC_CLASSES = {
        0: {'name': 'Water', 'color': '#0000ff'},
        1: {'name': 'Dense Forest', 'color': '#006400'},
        2: {'name': 'Open Forest', 'color': '#228b22'},
        3: {'name': 'Shrubland', 'color': '#90ee90'},
        4: {'name': 'Grassland', 'color': '#ffff00'},
        5: {'name': 'Agriculture', 'color': '#ffa500'},
        6: {'name': 'Barren Land', 'color': '#d2691e'},
        7: {'name': 'Built-up', 'color': '#ff0000'},
        8: {'name': 'Snow/Ice', 'color': '#ffffff'}
    }
    
    # Visualization parameters
    LULC_VIS_PARAMS = {
        'min': 0,
        'max': 8,
        'palette': [
            '#0000ff',  # Water
            '#006400',  # Dense Forest
            '#228b22',  # Open Forest
            '#90ee90',  # Shrubland
            '#ffff00',  # Grassland
            '#ffa500',  # Agriculture
            '#d2691e',  # Barren Land
            '#ff0000',  # Built-up
            '#ffffff'   # Snow/Ice
        ]
    }
    
    # Spectral indices used for classification
    INDICES = ['NDVI', 'NDWI', 'NDBI', 'EVI', 'SAVI']
    
    @classmethod
    def classify(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        training_points: Optional[Dict[str, Any]] = None,
        cloud_threshold: float = 20.0
    ) -> Dict[str, Any]:
        """
        Perform LULC classification.
        
        If training_points not provided, uses rule-based unsupervised classification.
        
        Args:
            geojson: Area of interest as GeoJSON
            start_date: Analysis start date
            end_date: Analysis end date
            training_points: Optional GeoJSON FeatureCollection with 'lulc_class' property
            cloud_threshold: Maximum cloud cover percentage
            
        Returns:
            Classification results with statistics and tile URL
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        # Get Sentinel-2 composite
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, cloud_threshold
        )
        
        # Create median composite
        composite = collection.median()
        
        # Add spectral indices
        composite_with_indices = cls._add_spectral_indices(composite)
        
        # Classify
        if training_points:
            # Supervised classification with Random Forest
            classified = cls._supervised_classification(
                composite_with_indices, geometry, training_points
            )
        else:
            # Rule-based classification
            classified = cls._rule_based_classification(composite_with_indices, geometry)
        
        # Calculate class statistics
        class_stats = cls._calculate_class_statistics(classified, geometry)
        
        # Generate tile URL
        tile_url = EarthEngineService.generate_tile_url(
            classified, cls.LULC_VIS_PARAMS
        )
        
        return {
            'class_statistics': class_stats,
            'tile_url': tile_url,
            'classes': cls.LULC_CLASSES,
            'method': 'supervised' if training_points else 'rule-based'
        }
    
    @staticmethod
    def _add_spectral_indices(image: ee.Image) -> ee.Image:
        """Add spectral indices to the image for classification"""
        
        # NDVI - Vegetation
        ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
        
        # NDWI - Water
        ndwi = image.normalizedDifference(['B3', 'B8']).rename('NDWI')
        
        # NDBI - Built-up
        # NDBI = (SWIR - NIR) / (SWIR + NIR)
        ndbi = image.normalizedDifference(['B11', 'B8']).rename('NDBI')
        
        # EVI - Enhanced Vegetation Index
        evi = image.expression(
            '2.5 * ((NIR - RED) / (NIR + 6 * RED - 7.5 * BLUE + 1))',
            {
                'NIR': image.select('B8'),
                'RED': image.select('B4'),
                'BLUE': image.select('B2')
            }
        ).rename('EVI')
        
        # SAVI - Soil Adjusted Vegetation Index
        savi = image.expression(
            '((NIR - RED) / (NIR + RED + 0.5)) * 1.5',
            {
                'NIR': image.select('B8'),
                'RED': image.select('B4')
            }
        ).rename('SAVI')
        
        # BSI - Bare Soil Index
        bsi = image.expression(
            '((SWIR + RED) - (NIR + BLUE)) / ((SWIR + RED) + (NIR + BLUE))',
            {
                'SWIR': image.select('B11'),
                'RED': image.select('B4'),
                'NIR': image.select('B8'),
                'BLUE': image.select('B2')
            }
        ).rename('BSI')
        
        return image.addBands([ndvi, ndwi, ndbi, evi, savi, bsi])
    
    @classmethod
    def _rule_based_classification(
        cls,
        image: ee.Image,
        geometry: ee.Geometry
    ) -> ee.Image:
        """
        Rule-based unsupervised classification using spectral indices.
        """
        # Extract indices
        ndvi = image.select('NDVI')
        ndwi = image.select('NDWI')
        ndbi = image.select('NDBI')
        bsi = image.select('BSI')
        
        # NIR band for brightness
        nir = image.select('B8')
        
        # Classification rules (order matters - first match wins)
        
        # Water: High NDWI
        water = ndwi.gt(0.0)
        
        # Snow/Ice: High NIR reflectance + low NDVI
        snow = nir.gt(3000).And(ndvi.lt(0.2)).And(ndwi.lt(0))
        
        # Built-up: High NDBI, low NDVI
        builtup = ndbi.gt(0).And(ndvi.lt(0.2)).And(ndwi.lt(0))
        
        # Barren: High BSI, low NDVI, not water
        barren = bsi.gt(0).And(ndvi.lt(0.15)).And(ndwi.lt(0))
        
        # Dense Forest: Very high NDVI
        dense_forest = ndvi.gt(0.6)
        
        # Open Forest: High NDVI
        open_forest = ndvi.gt(0.4).And(ndvi.lte(0.6))
        
        # Shrubland: Moderate NDVI
        shrubland = ndvi.gt(0.25).And(ndvi.lte(0.4))
        
        # Agriculture: Moderate-high NDVI (seasonal variation)
        agriculture = ndvi.gt(0.2).And(ndvi.lte(0.5)).And(ndbi.lt(0))
        
        # Grassland: Low-moderate NDVI
        grassland = ndvi.gt(0.1).And(ndvi.lte(0.25))
        
        # Build classification image
        classified = ee.Image(6)  # Default: Barren
        
        classified = classified.where(grassland, 4)
        classified = classified.where(agriculture, 5)
        classified = classified.where(shrubland, 3)
        classified = classified.where(open_forest, 2)
        classified = classified.where(dense_forest, 1)
        classified = classified.where(builtup, 7)
        classified = classified.where(snow, 8)
        classified = classified.where(water, 0)
        
        return classified.clip(geometry).rename('lulc')
    
    @classmethod
    def _supervised_classification(
        cls,
        image: ee.Image,
        geometry: ee.Geometry,
        training_points: Dict[str, Any]
    ) -> ee.Image:
        """
        Supervised classification using Random Forest.
        
        training_points should be a GeoJSON FeatureCollection with 'lulc_class' property.
        """
        # Convert training points to ee.FeatureCollection
        training_fc = ee.FeatureCollection(training_points)
        
        # Define bands to use for classification
        bands = ['B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B11', 'B12',
                 'NDVI', 'NDWI', 'NDBI', 'EVI', 'SAVI', 'BSI']
        
        # Sample the image at training points
        training_data = image.select(bands).sampleRegions(
            collection=training_fc,
            properties=['lulc_class'],
            scale=10
        )
        
        # Train Random Forest classifier
        classifier = ee.Classifier.smileRandomForest(
            numberOfTrees=100,
            minLeafPopulation=1,
            seed=42
        ).train(
            features=training_data,
            classProperty='lulc_class',
            inputProperties=bands
        )
        
        # Classify the image
        classified = image.select(bands).classify(classifier)
        
        return classified.clip(geometry).rename('lulc')
    
    @classmethod
    def _calculate_class_statistics(
        cls,
        classified: ee.Image,
        geometry: ee.Geometry
    ) -> List[Dict[str, Any]]:
        """Calculate area statistics for each LULC class"""
        
        pixel_area = ee.Image.pixelArea()
        
        results = []
        
        for class_id, class_info in cls.LULC_CLASSES.items():
            class_mask = classified.eq(class_id)
            area = class_mask.multiply(pixel_area).reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=geometry,
                scale=10,
                maxPixels=1e9
            ).getInfo()
            
            area_sqkm = (area.get('lulc', 0) or 0) / 1_000_000
            
            results.append({
                'class_id': class_id,
                'class_name': class_info['name'],
                'color': class_info['color'],
                'area_sqkm': round(area_sqkm, 4)
            })
        
        # Calculate percentages
        total_area = sum(r['area_sqkm'] for r in results)
        
        for result in results:
            result['percentage'] = round(
                (result['area_sqkm'] / total_area) * 100, 2
            ) if total_area > 0 else 0
        
        return results
    
    @classmethod
    def compare_lulc(
        cls,
        geojson: Dict[str, Any],
        period1_start: date,
        period1_end: date,
        period2_start: date,
        period2_end: date
    ) -> Dict[str, Any]:
        """
        Compare LULC between two time periods.
        
        Returns change matrix and statistics.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        # Classify period 1
        collection1 = EarthEngineService.get_sentinel2_collection(
            geometry, period1_start, period1_end, 20
        )
        composite1 = cls._add_spectral_indices(collection1.median())
        lulc1 = cls._rule_based_classification(composite1, geometry)
        
        # Classify period 2
        collection2 = EarthEngineService.get_sentinel2_collection(
            geometry, period2_start, period2_end, 20
        )
        composite2 = cls._add_spectral_indices(collection2.median())
        lulc2 = cls._rule_based_classification(composite2, geometry)
        
        # Calculate statistics for both periods
        stats1 = cls._calculate_class_statistics(lulc1, geometry)
        stats2 = cls._calculate_class_statistics(lulc2, geometry)
        
        # Calculate change for each class
        changes = []
        for i, (s1, s2) in enumerate(zip(stats1, stats2)):
            change = s2['area_sqkm'] - s1['area_sqkm']
            changes.append({
                'class_id': i,
                'class_name': s1['class_name'],
                'period1_area_sqkm': s1['area_sqkm'],
                'period2_area_sqkm': s2['area_sqkm'],
                'change_sqkm': round(change, 4),
                'change_percentage': round(
                    (change / s1['area_sqkm']) * 100, 2
                ) if s1['area_sqkm'] > 0 else 0
            })
        
        # Generate tile URLs
        tile_urls = {
            'period1': EarthEngineService.generate_tile_url(lulc1, cls.LULC_VIS_PARAMS),
            'period2': EarthEngineService.generate_tile_url(lulc2, cls.LULC_VIS_PARAMS)
        }
        
        return {
            'period1_statistics': stats1,
            'period2_statistics': stats2,
            'changes': changes,
            'tile_urls': tile_urls,
            'periods': {
                'period1': {
                    'start': period1_start.isoformat(),
                    'end': period1_end.isoformat()
                },
                'period2': {
                    'start': period2_start.isoformat(),
                    'end': period2_end.isoformat()
                }
            }
        }
    
    @classmethod
    def get_lulc_time_series(
        cls,
        geojson: Dict[str, Any],
        start_year: int,
        end_year: int
    ) -> List[Dict[str, Any]]:
        """
        Calculate annual LULC statistics for time series analysis.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        results = []
        
        for year in range(start_year, end_year + 1):
            year_start = date(year, 1, 1)
            year_end = date(year, 12, 31)
            
            try:
                collection = EarthEngineService.get_sentinel2_collection(
                    geometry, year_start, year_end, 30
                )
                
                composite = cls._add_spectral_indices(collection.median())
                classified = cls._rule_based_classification(composite, geometry)
                
                class_stats = cls._calculate_class_statistics(classified, geometry)
                
                results.append({
                    'year': year,
                    'statistics': class_stats
                })
                
            except Exception as e:
                logger.warning(f"Error processing LULC for year {year}: {e}")
                results.append({
                    'year': year,
                    'error': str(e)
                })
        
        return results
    
    @classmethod
    def export_training_data(
        cls,
        geojson: Dict[str, Any],
        start_date: date,
        end_date: date,
        sample_points: int = 1000
    ) -> Dict[str, Any]:
        """
        Generate stratified random sample points for collecting training data.
        
        Returns GeoJSON FeatureCollection of sample points with spectral values.
        """
        EarthEngineService.initialize()
        
        geometry = geometry_to_ee_geometry(geojson)
        
        collection = EarthEngineService.get_sentinel2_collection(
            geometry, start_date, end_date, 20
        )
        
        composite = cls._add_spectral_indices(collection.median())
        
        # Define bands to sample
        bands = ['B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B11', 'B12',
                 'NDVI', 'NDWI', 'NDBI', 'EVI', 'SAVI', 'BSI']
        
        # Generate stratified random points
        samples = composite.select(bands).stratifiedSample(
            numPoints=sample_points // len(cls.LULC_CLASSES),
            classBand='NDVI',  # Use NDVI for stratification
            region=geometry,
            scale=10,
            seed=42,
            geometries=True
        )
        
        # Get as GeoJSON
        geojson_result = samples.limit(1000).getInfo()
        
        return geojson_result
