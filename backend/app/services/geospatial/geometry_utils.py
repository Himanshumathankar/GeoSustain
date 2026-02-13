"""
Geometry Utility Functions
"""

from typing import Dict, Any, List, Tuple
from shapely.geometry import shape, mapping
from shapely.ops import transform
from shapely import wkb
import pyproj
import json
import math


def geojson_to_wkb(geojson: Dict[str, Any]) -> bytes:
    """Convert GeoJSON geometry to WKB format for PostGIS"""
    geom = shape(geojson)
    return wkb.dumps(geom, srid=4326)


def wkb_to_geojson(wkb_data: bytes) -> Dict[str, Any]:
    """Convert WKB to GeoJSON"""
    geom = wkb.loads(wkb_data)
    return mapping(geom)


def calculate_bounds(geojson: Dict[str, Any]) -> Dict[str, float]:
    """Calculate bounding box from GeoJSON geometry"""
    geom = shape(geojson)
    bounds = geom.bounds  # (minx, miny, maxx, maxy)
    
    return {
        'min_lon': bounds[0],
        'min_lat': bounds[1],
        'max_lon': bounds[2],
        'max_lat': bounds[3]
    }


def calculate_area(geojson: Dict[str, Any]) -> float:
    """
    Calculate area in square kilometers from GeoJSON geometry.
    Uses equal area projection for accurate calculation.
    """
    geom = shape(geojson)
    
    # Get centroid for projection
    centroid = geom.centroid
    
    # Create an equal area projection centered on the geometry
    proj_string = f"+proj=aea +lat_1={centroid.y - 1} +lat_2={centroid.y + 1} +lat_0={centroid.y} +lon_0={centroid.x}"
    
    # Define transformations
    wgs84 = pyproj.CRS('EPSG:4326')
    equal_area = pyproj.CRS(proj_string)
    
    project = pyproj.Transformer.from_crs(wgs84, equal_area, always_xy=True).transform
    
    # Transform to equal area projection
    geom_projected = transform(project, geom)
    
    # Calculate area in square meters, convert to sq km
    area_sqm = geom_projected.area
    area_sqkm = area_sqm / 1_000_000
    
    return round(area_sqkm, 4)


def buffer_point(lat: float, lon: float, radius_km: float) -> Dict[str, Any]:
    """
    Create a buffered polygon around a point.
    
    Args:
        lat: Latitude
        lon: Longitude
        radius_km: Buffer radius in kilometers
        
    Returns:
        GeoJSON polygon
    """
    from shapely.geometry import Point
    
    # Create point
    point = Point(lon, lat)
    
    # Approximate degrees for buffer (rough conversion)
    # 1 degree latitude ≈ 111 km
    # 1 degree longitude ≈ 111 * cos(lat) km
    lat_buffer = radius_km / 111.0
    lon_buffer = radius_km / (111.0 * math.cos(math.radians(lat)))
    
    # Create elliptical buffer
    buffer = point.buffer(max(lat_buffer, lon_buffer))
    
    return mapping(buffer)


def validate_geojson(geojson: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate GeoJSON structure.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        if 'type' not in geojson:
            return False, "Missing 'type' property"
        
        geom_type = geojson['type']
        
        if geom_type == 'FeatureCollection':
            if 'features' not in geojson:
                return False, "FeatureCollection missing 'features'"
            if not geojson['features']:
                return False, "FeatureCollection has no features"
            # Validate first feature
            return validate_geojson(geojson['features'][0])
        
        elif geom_type == 'Feature':
            if 'geometry' not in geojson:
                return False, "Feature missing 'geometry'"
            return validate_geojson(geojson['geometry'])
        
        elif geom_type in ['Polygon', 'MultiPolygon', 'Point', 'LineString']:
            if 'coordinates' not in geojson:
                return False, f"{geom_type} missing 'coordinates'"
            
            # Try to create shapely geometry
            geom = shape(geojson)
            if not geom.is_valid:
                return False, f"Invalid geometry: {geom.is_valid}"
            
            return True, ""
        
        else:
            return False, f"Unsupported geometry type: {geom_type}"
            
    except Exception as e:
        return False, str(e)


def simplify_geometry(geojson: Dict[str, Any], tolerance: float = 0.001) -> Dict[str, Any]:
    """
    Simplify geometry to reduce complexity.
    
    Args:
        geojson: Input GeoJSON geometry
        tolerance: Simplification tolerance in degrees
        
    Returns:
        Simplified GeoJSON
    """
    geom = shape(geojson)
    simplified = geom.simplify(tolerance, preserve_topology=True)
    return mapping(simplified)


def get_centroid(geojson: Dict[str, Any]) -> Tuple[float, float]:
    """Get centroid of geometry as (lat, lon)"""
    geom = shape(geojson)
    centroid = geom.centroid
    return (centroid.y, centroid.x)


def geometry_to_ee_geometry(geojson: Dict[str, Any]):
    """
    Convert GeoJSON to Google Earth Engine geometry.
    
    Returns:
        ee.Geometry object
    """
    import ee
    
    geom_type = geojson.get('type')
    
    if geom_type == 'Feature':
        return ee.Geometry(geojson['geometry'])
    elif geom_type == 'FeatureCollection':
        return ee.Geometry(geojson['features'][0]['geometry'])
    else:
        return ee.Geometry(geojson)


def extract_coordinates(geojson: Dict[str, Any]) -> List[List[List[float]]]:
    """Extract coordinates from GeoJSON"""
    if geojson['type'] == 'Feature':
        return geojson['geometry']['coordinates']
    elif geojson['type'] == 'FeatureCollection':
        return geojson['features'][0]['geometry']['coordinates']
    else:
        return geojson['coordinates']
