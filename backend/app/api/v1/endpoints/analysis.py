"""
Geospatial Analysis Endpoints - NDVI, NDWI, Deforestation, LULC
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import datetime
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.aoi import AOI
from app.models.analysis import NDVIResult, NDWIResult, DeforestationResult, LULCResult
from app.schemas.analysis import (
    NDVIRequest, NDVIResponse, NDVIStatistics, NDVICategories, NDVITimeSeries,
    NDWIRequest, NDWIResponse, NDWIStatistics, WaterBodyStats,
    DeforestationRequest, DeforestationResponse, ForestStatistics, ChangeStatistics,
    LULCRequest, LULCResponse, LandCoverClasses, ClassificationMetrics,
    AnalysisListResponse, TaskStatusResponse
)
from app.services.geospatial.ndvi_service import NDVIService
from app.services.geospatial.ndwi_service import NDWIService
from app.services.geospatial.deforestation_service import DeforestationService
from app.services.geospatial.lulc_service import LULCService
from app.tasks.analysis_tasks import (
    process_ndvi_task,
    process_ndwi_task,
    process_deforestation_task,
    process_lulc_task
)

router = APIRouter()


# =====================================
# NDVI Endpoints
# =====================================

@router.post("/ndvi", response_model=NDVIResponse, status_code=status.HTTP_202_ACCEPTED)
async def calculate_ndvi(
    request: NDVIRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Calculate NDVI (Normalized Difference Vegetation Index) for an AOI.
    
    - Fetches Sentinel-2 imagery
    - Applies cloud masking
    - Calculates NDVI
    - Returns statistics and tile URL
    
    This is an async operation. Check status using task_id.
    """
    # Verify AOI exists and belongs to user
    result = await db.execute(
        select(AOI).where(AOI.id == request.aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Create NDVI result record
    ndvi_result = NDVIResult(
        aoi_id=request.aoi_id,
        start_date=request.start_date,
        end_date=request.end_date,
        status="pending"
    )
    
    db.add(ndvi_result)
    await db.flush()
    await db.refresh(ndvi_result)
    
    # Queue background task
    task_id = f"ndvi_{ndvi_result.id}_{datetime.utcnow().timestamp()}"
    ndvi_result.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_ndvi_task,
        ndvi_result.id,
        json.loads(aoi.geojson),
        request.start_date,
        request.end_date,
        request.cloud_threshold,
        request.generate_timeseries
    )
    
    return NDVIResponse(
        id=ndvi_result.id,
        aoi_id=ndvi_result.aoi_id,
        status=ndvi_result.status,
        start_date=ndvi_result.start_date,
        end_date=ndvi_result.end_date,
        statistics=None,
        categories=None,
        time_series=None,
        tile_url=None,
        pixel_count=None,
        task_id=ndvi_result.task_id,
        created_at=ndvi_result.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/ndvi/{result_id}", response_model=NDVIResponse)
async def get_ndvi_result(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get NDVI analysis result by ID.
    """
    result = await db.execute(
        select(NDVIResult)
        .join(AOI, NDVIResult.aoi_id == AOI.id)
        .where(NDVIResult.id == result_id, AOI.user_id == current_user.id)
    )
    ndvi_result = result.scalar_one_or_none()
    
    if not ndvi_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NDVI result not found"
        )
    
    # Build response
    statistics = None
    if ndvi_result.mean_ndvi is not None:
        statistics = NDVIStatistics(
            mean=ndvi_result.mean_ndvi,
            min=ndvi_result.min_ndvi,
            max=ndvi_result.max_ndvi,
            std=ndvi_result.std_ndvi
        )
    
    categories = None
    if ndvi_result.very_low_vegetation is not None:
        categories = NDVICategories(
            very_low=ndvi_result.very_low_vegetation,
            low=ndvi_result.low_vegetation,
            moderate=ndvi_result.moderate_vegetation,
            high=ndvi_result.high_vegetation,
            very_high=ndvi_result.very_high_vegetation
        )
    
    time_series = None
    if ndvi_result.time_series:
        time_series = [NDVITimeSeries(**ts) for ts in ndvi_result.time_series]
    
    return NDVIResponse(
        id=ndvi_result.id,
        aoi_id=ndvi_result.aoi_id,
        status=ndvi_result.status,
        start_date=ndvi_result.start_date,
        end_date=ndvi_result.end_date,
        statistics=statistics,
        categories=categories,
        time_series=time_series,
        tile_url=ndvi_result.tile_url,
        pixel_count=ndvi_result.pixel_count,
        task_id=ndvi_result.task_id,
        created_at=ndvi_result.created_at,
        completed_at=ndvi_result.completed_at,
        error_message=ndvi_result.error_message
    )


@router.get("/ndvi", response_model=AnalysisListResponse)
async def list_ndvi_results(
    aoi_id: Optional[int] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List NDVI analysis results.
    """
    query = (
        select(NDVIResult)
        .join(AOI, NDVIResult.aoi_id == AOI.id)
        .where(AOI.user_id == current_user.id)
    )
    
    if aoi_id:
        query = query.where(NDVIResult.aoi_id == aoi_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(NDVIResult.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return AnalysisListResponse(
        items=[{
            "id": r.id,
            "aoi_id": r.aoi_id,
            "status": r.status,
            "start_date": str(r.start_date),
            "end_date": str(r.end_date),
            "mean_ndvi": r.mean_ndvi,
            "created_at": r.created_at.isoformat()
        } for r in items],
        total=total,
        page=page,
        page_size=page_size
    )


# =====================================
# NDWI Endpoints
# =====================================

@router.post("/ndwi", response_model=NDWIResponse, status_code=status.HTTP_202_ACCEPTED)
async def calculate_ndwi(
    request: NDWIRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Calculate NDWI (Normalized Difference Water Index) for an AOI.
    
    - Detects water bodies
    - Calculates water area
    - Provides seasonal comparison
    """
    # Verify AOI exists and belongs to user
    result = await db.execute(
        select(AOI).where(AOI.id == request.aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Create NDWI result record
    ndwi_result = NDWIResult(
        aoi_id=request.aoi_id,
        start_date=request.start_date,
        end_date=request.end_date,
        status="pending"
    )
    
    db.add(ndwi_result)
    await db.flush()
    await db.refresh(ndwi_result)
    
    # Queue background task
    task_id = f"ndwi_{ndwi_result.id}_{datetime.utcnow().timestamp()}"
    ndwi_result.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_ndwi_task,
        ndwi_result.id,
        json.loads(aoi.geojson),
        request.start_date,
        request.end_date,
        request.cloud_threshold,
        request.water_threshold
    )
    
    return NDWIResponse(
        id=ndwi_result.id,
        aoi_id=ndwi_result.aoi_id,
        status=ndwi_result.status,
        start_date=ndwi_result.start_date,
        end_date=ndwi_result.end_date,
        statistics=None,
        water_stats=None,
        time_series=None,
        tile_url=None,
        water_geojson=None,
        task_id=ndwi_result.task_id,
        created_at=ndwi_result.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/ndwi/{result_id}", response_model=NDWIResponse)
async def get_ndwi_result(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get NDWI analysis result by ID.
    """
    result = await db.execute(
        select(NDWIResult)
        .join(AOI, NDWIResult.aoi_id == AOI.id)
        .where(NDWIResult.id == result_id, AOI.user_id == current_user.id)
    )
    ndwi_result = result.scalar_one_or_none()
    
    if not ndwi_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NDWI result not found"
        )
    
    statistics = None
    if ndwi_result.mean_ndwi is not None:
        statistics = NDWIStatistics(
            mean=ndwi_result.mean_ndwi,
            min=ndwi_result.min_ndwi,
            max=ndwi_result.max_ndwi,
            std=ndwi_result.std_ndwi
        )
    
    water_stats = None
    if ndwi_result.water_area_sqkm is not None:
        water_stats = WaterBodyStats(
            water_area_sqkm=ndwi_result.water_area_sqkm,
            water_percentage=ndwi_result.water_percentage,
            permanent_water=ndwi_result.permanent_water,
            seasonal_water=ndwi_result.seasonal_water,
            temporary_water=ndwi_result.temporary_water
        )
    
    return NDWIResponse(
        id=ndwi_result.id,
        aoi_id=ndwi_result.aoi_id,
        status=ndwi_result.status,
        start_date=ndwi_result.start_date,
        end_date=ndwi_result.end_date,
        statistics=statistics,
        water_stats=water_stats,
        time_series=ndwi_result.time_series,
        tile_url=ndwi_result.tile_url,
        water_geojson=None,  # Geometry to GeoJSON conversion needed
        task_id=ndwi_result.task_id,
        created_at=ndwi_result.created_at,
        completed_at=ndwi_result.completed_at,
        error_message=ndwi_result.error_message
    )


# =====================================
# Deforestation Endpoints
# =====================================

@router.post("/deforestation", response_model=DeforestationResponse, status_code=status.HTTP_202_ACCEPTED)
async def detect_deforestation(
    request: DeforestationRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Detect deforestation between two dates.
    
    - Multi-date comparison
    - Pixel differencing
    - Area change calculation
    - Highlights affected regions
    """
    # Verify AOI exists and belongs to user
    result = await db.execute(
        select(AOI).where(AOI.id == request.aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Create deforestation result record
    deforestation_result = DeforestationResult(
        aoi_id=request.aoi_id,
        baseline_date=request.baseline_date,
        analysis_date=request.analysis_date,
        status="pending"
    )
    
    db.add(deforestation_result)
    await db.flush()
    await db.refresh(deforestation_result)
    
    # Queue background task
    task_id = f"deforestation_{deforestation_result.id}_{datetime.utcnow().timestamp()}"
    deforestation_result.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_deforestation_task,
        deforestation_result.id,
        json.loads(aoi.geojson),
        request.baseline_date,
        request.analysis_date,
        request.cloud_threshold,
        request.forest_threshold
    )
    
    return DeforestationResponse(
        id=deforestation_result.id,
        aoi_id=deforestation_result.aoi_id,
        status=deforestation_result.status,
        baseline_date=deforestation_result.baseline_date,
        analysis_date=deforestation_result.analysis_date,
        baseline_statistics=None,
        analysis_statistics=None,
        change_statistics=None,
        deforested_geojson=None,
        baseline_tile_url=None,
        analysis_tile_url=None,
        difference_tile_url=None,
        task_id=deforestation_result.task_id,
        created_at=deforestation_result.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/deforestation/{result_id}", response_model=DeforestationResponse)
async def get_deforestation_result(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get deforestation detection result by ID.
    """
    result = await db.execute(
        select(DeforestationResult)
        .join(AOI, DeforestationResult.aoi_id == AOI.id)
        .where(DeforestationResult.id == result_id, AOI.user_id == current_user.id)
    )
    deforestation_result = result.scalar_one_or_none()
    
    if not deforestation_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deforestation result not found"
        )
    
    baseline_stats = None
    if deforestation_result.baseline_forest_area_sqkm is not None:
        baseline_stats = ForestStatistics(
            forest_area_sqkm=deforestation_result.baseline_forest_area_sqkm,
            forest_percentage=deforestation_result.baseline_forest_percentage
        )
    
    analysis_stats = None
    if deforestation_result.analysis_forest_area_sqkm is not None:
        analysis_stats = ForestStatistics(
            forest_area_sqkm=deforestation_result.analysis_forest_area_sqkm,
            forest_percentage=deforestation_result.analysis_forest_percentage
        )
    
    change_stats = None
    if deforestation_result.deforested_area_sqkm is not None:
        change_stats = ChangeStatistics(
            deforested_area_sqkm=deforestation_result.deforested_area_sqkm,
            deforestation_percentage=deforestation_result.deforestation_percentage,
            reforestation_area_sqkm=deforestation_result.reforestation_area_sqkm,
            net_change_sqkm=deforestation_result.net_change_sqkm
        )
    
    return DeforestationResponse(
        id=deforestation_result.id,
        aoi_id=deforestation_result.aoi_id,
        status=deforestation_result.status,
        baseline_date=deforestation_result.baseline_date,
        analysis_date=deforestation_result.analysis_date,
        baseline_statistics=baseline_stats,
        analysis_statistics=analysis_stats,
        change_statistics=change_stats,
        deforested_geojson=None,
        baseline_tile_url=deforestation_result.baseline_tile_url,
        analysis_tile_url=deforestation_result.analysis_tile_url,
        difference_tile_url=deforestation_result.difference_tile_url,
        task_id=deforestation_result.task_id,
        created_at=deforestation_result.created_at,
        completed_at=deforestation_result.completed_at,
        error_message=deforestation_result.error_message
    )


# =====================================
# LULC Endpoints
# =====================================

@router.post("/lulc", response_model=LULCResponse, status_code=status.HTTP_202_ACCEPTED)
async def classify_land_use(
    request: LULCRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Perform Land Use / Land Cover classification.
    
    - Supervised classification using Random Forest
    - Multiple land cover classes
    - Accuracy assessment with confusion matrix
    """
    # Verify AOI exists and belongs to user
    result = await db.execute(
        select(AOI).where(AOI.id == request.aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Create LULC result record
    lulc_result = LULCResult(
        aoi_id=request.aoi_id,
        analysis_date=request.analysis_date,
        model_type="RandomForest",
        status="pending"
    )
    
    db.add(lulc_result)
    await db.flush()
    await db.refresh(lulc_result)
    
    # Queue background task
    task_id = f"lulc_{lulc_result.id}_{datetime.utcnow().timestamp()}"
    lulc_result.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_lulc_task,
        lulc_result.id,
        json.loads(aoi.geojson),
        request.analysis_date,
        request.cloud_threshold,
        request.classification_scheme
    )
    
    return LULCResponse(
        id=lulc_result.id,
        aoi_id=lulc_result.aoi_id,
        status=lulc_result.status,
        analysis_date=lulc_result.analysis_date,
        model_type=lulc_result.model_type,
        land_cover_areas=None,
        class_percentages=None,
        metrics=None,
        tile_url=None,
        legend=None,
        task_id=lulc_result.task_id,
        created_at=lulc_result.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/lulc/{result_id}", response_model=LULCResponse)
async def get_lulc_result(
    result_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get LULC classification result by ID.
    """
    result = await db.execute(
        select(LULCResult)
        .join(AOI, LULCResult.aoi_id == AOI.id)
        .where(LULCResult.id == result_id, AOI.user_id == current_user.id)
    )
    lulc_result = result.scalar_one_or_none()
    
    if not lulc_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="LULC result not found"
        )
    
    land_cover = None
    if lulc_result.forest_area is not None:
        land_cover = LandCoverClasses(
            forest=lulc_result.forest_area,
            agriculture=lulc_result.agriculture_area,
            water=lulc_result.water_area,
            urban=lulc_result.urban_area,
            barren=lulc_result.barren_area,
            grassland=lulc_result.grassland_area,
            wetland=lulc_result.wetland_area,
            snow_ice=lulc_result.snow_ice_area
        )
    
    metrics = None
    if lulc_result.overall_accuracy is not None:
        metrics = ClassificationMetrics(
            overall_accuracy=lulc_result.overall_accuracy,
            kappa_coefficient=lulc_result.kappa_coefficient,
            confusion_matrix=lulc_result.confusion_matrix,
            class_accuracy=lulc_result.class_accuracy
        )
    
    return LULCResponse(
        id=lulc_result.id,
        aoi_id=lulc_result.aoi_id,
        status=lulc_result.status,
        analysis_date=lulc_result.analysis_date,
        model_type=lulc_result.model_type,
        land_cover_areas=land_cover,
        class_percentages=lulc_result.class_percentages,
        metrics=metrics,
        tile_url=lulc_result.tile_url,
        legend=lulc_result.legend_config,
        task_id=lulc_result.task_id,
        created_at=lulc_result.created_at,
        completed_at=lulc_result.completed_at,
        error_message=lulc_result.error_message
    )


# =====================================
# Task Status Endpoint
# =====================================

@router.get("/task/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get the status of a background analysis task.
    """
    # Check Celery task status
    from app.tasks.celery_app import celery_app
    
    result = celery_app.AsyncResult(task_id)
    
    return TaskStatusResponse(
        task_id=task_id,
        status=result.status,
        progress=result.info.get('progress') if isinstance(result.info, dict) else None,
        message=result.info.get('message') if isinstance(result.info, dict) else None
    )
