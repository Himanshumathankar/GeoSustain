"""
Area of Interest (AOI) Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.aoi import AOI
from app.schemas.aoi import AOICreate, AOIUpdate, AOIResponse, AOIList
from app.services.geospatial.geometry_utils import (
    geojson_to_wkb,
    calculate_bounds,
    calculate_area
)

router = APIRouter()


@router.post("", response_model=AOIResponse, status_code=status.HTTP_201_CREATED)
async def create_aoi(
    aoi_data: AOICreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new Area of Interest.
    
    - **name**: Name for the AOI
    - **description**: Optional description
    - **geojson**: GeoJSON Feature or FeatureCollection
    """
    try:
        # Extract geometry from GeoJSON
        geojson = aoi_data.geojson
        
        if geojson['type'] == 'FeatureCollection':
            # Get first feature's geometry
            if not geojson.get('features'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="FeatureCollection must have at least one feature"
                )
            geometry = geojson['features'][0]['geometry']
        elif geojson['type'] == 'Feature':
            geometry = geojson['geometry']
        else:
            geometry = geojson
        
        # Calculate bounds
        bounds = calculate_bounds(geometry)
        
        # Calculate area
        area_sqkm = calculate_area(geometry)
        
        # Convert to WKB for PostGIS
        wkb_geometry = geojson_to_wkb(geometry)
        
        # Create AOI
        new_aoi = AOI(
            user_id=current_user.id,
            name=aoi_data.name,
            description=aoi_data.description,
            geometry=wkb_geometry,
            geojson=json.dumps(aoi_data.geojson),
            min_lat=bounds['min_lat'],
            max_lat=bounds['max_lat'],
            min_lon=bounds['min_lon'],
            max_lon=bounds['max_lon'],
            area_sqkm=area_sqkm
        )
        
        db.add(new_aoi)
        await db.flush()
        await db.refresh(new_aoi)
        
        # Convert geojson back to dict for response
        response = AOIResponse(
            id=new_aoi.id,
            user_id=new_aoi.user_id,
            name=new_aoi.name,
            description=new_aoi.description,
            geojson=json.loads(new_aoi.geojson) if new_aoi.geojson else None,
            min_lat=new_aoi.min_lat,
            max_lat=new_aoi.max_lat,
            min_lon=new_aoi.min_lon,
            max_lon=new_aoi.max_lon,
            area_sqkm=new_aoi.area_sqkm,
            created_at=new_aoi.created_at,
            updated_at=new_aoi.updated_at
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid GeoJSON: {str(e)}"
        )


@router.get("", response_model=AOIList)
async def list_aois(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all AOIs for the current user.
    """
    # Get total count
    count_result = await db.execute(
        select(func.count(AOI.id)).where(AOI.user_id == current_user.id)
    )
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        select(AOI)
        .where(AOI.user_id == current_user.id)
        .order_by(AOI.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    aois = result.scalars().all()
    
    # Convert to response format
    items = []
    for aoi in aois:
        items.append(AOIResponse(
            id=aoi.id,
            user_id=aoi.user_id,
            name=aoi.name,
            description=aoi.description,
            geojson=json.loads(aoi.geojson) if aoi.geojson else None,
            min_lat=aoi.min_lat,
            max_lat=aoi.max_lat,
            min_lon=aoi.min_lon,
            max_lon=aoi.max_lon,
            area_sqkm=aoi.area_sqkm,
            created_at=aoi.created_at,
            updated_at=aoi.updated_at
        ))
    
    return AOIList(
        items=items,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{aoi_id}", response_model=AOIResponse)
async def get_aoi(
    aoi_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific AOI by ID.
    """
    result = await db.execute(
        select(AOI).where(AOI.id == aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    return AOIResponse(
        id=aoi.id,
        user_id=aoi.user_id,
        name=aoi.name,
        description=aoi.description,
        geojson=json.loads(aoi.geojson) if aoi.geojson else None,
        min_lat=aoi.min_lat,
        max_lat=aoi.max_lat,
        min_lon=aoi.min_lon,
        max_lon=aoi.max_lon,
        area_sqkm=aoi.area_sqkm,
        created_at=aoi.created_at,
        updated_at=aoi.updated_at
    )


@router.put("/{aoi_id}", response_model=AOIResponse)
async def update_aoi(
    aoi_id: int,
    aoi_data: AOIUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update an AOI.
    """
    result = await db.execute(
        select(AOI).where(AOI.id == aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Update fields
    if aoi_data.name:
        aoi.name = aoi_data.name
    if aoi_data.description is not None:
        aoi.description = aoi_data.description
    
    await db.flush()
    await db.refresh(aoi)
    
    return AOIResponse(
        id=aoi.id,
        user_id=aoi.user_id,
        name=aoi.name,
        description=aoi.description,
        geojson=json.loads(aoi.geojson) if aoi.geojson else None,
        min_lat=aoi.min_lat,
        max_lat=aoi.max_lat,
        min_lon=aoi.min_lon,
        max_lon=aoi.max_lon,
        area_sqkm=aoi.area_sqkm,
        created_at=aoi.created_at,
        updated_at=aoi.updated_at
    )


@router.delete("/{aoi_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_aoi(
    aoi_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete an AOI.
    """
    result = await db.execute(
        select(AOI).where(AOI.id == aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    await db.delete(aoi)
    await db.flush()
    
    return None
