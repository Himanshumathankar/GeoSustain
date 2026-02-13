"""
AI Prediction Endpoints - Drought, Deforestation Risk, Crop Stress
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.aoi import AOI
from app.models.ai_prediction import AIPrediction
from app.schemas.ai import (
    DroughtPredictionRequest, DroughtPredictionResponse, DroughtSeverity,
    DeforestationRiskRequest, DeforestationRiskResponse,
    CropStressRequest, CropStressResponse,
    PredictionListResponse
)
from app.tasks.ai_tasks import (
    process_drought_prediction,
    process_deforestation_risk,
    process_crop_stress
)

router = APIRouter()


# =====================================
# Drought Prediction Endpoints
# =====================================

@router.post("/drought", response_model=DroughtPredictionResponse, status_code=status.HTTP_202_ACCEPTED)
async def predict_drought(
    request: DroughtPredictionRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Predict drought risk using LSTM model on NDVI time series.
    
    - Input: Historical NDVI time series
    - Model: LSTM neural network
    - Output: Drought Risk Score (0-100)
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
    
    # Create prediction record
    prediction = AIPrediction(
        aoi_id=request.aoi_id,
        prediction_type="drought",
        input_start_date=request.start_date,
        input_end_date=request.end_date,
        model_name="LSTM_Drought_v1",
        status="pending"
    )
    
    db.add(prediction)
    await db.flush()
    await db.refresh(prediction)
    
    # Queue background task
    task_id = f"drought_{prediction.id}_{datetime.utcnow().timestamp()}"
    prediction.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_drought_prediction,
        prediction.id,
        json.loads(aoi.geojson),
        request.start_date,
        request.end_date,
        request.prediction_days
    )
    
    return DroughtPredictionResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        input_start_date=prediction.input_start_date,
        input_end_date=prediction.input_end_date,
        prediction_date=None,
        drought_risk_score=None,
        drought_probability=None,
        severity=None,
        confidence_score=None,
        ndvi_trend_data=None,
        model_name=prediction.model_name,
        model_metrics=None,
        tile_url=None,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/drought/{prediction_id}", response_model=DroughtPredictionResponse)
async def get_drought_prediction(
    prediction_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get drought prediction result by ID.
    """
    result = await db.execute(
        select(AIPrediction)
        .join(AOI, AIPrediction.aoi_id == AOI.id)
        .where(
            AIPrediction.id == prediction_id,
            AIPrediction.prediction_type == "drought",
            AOI.user_id == current_user.id
        )
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Drought prediction not found"
        )
    
    severity = None
    if prediction.drought_severity:
        severity_descriptions = {
            "none": "No drought conditions detected",
            "mild": "Mild drought - minor vegetation stress",
            "moderate": "Moderate drought - noticeable impacts",
            "severe": "Severe drought - significant impact on vegetation",
            "extreme": "Extreme drought - critical conditions"
        }
        severity = DroughtSeverity(
            level=prediction.drought_severity,
            description=severity_descriptions.get(prediction.drought_severity, "")
        )
    
    return DroughtPredictionResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        input_start_date=prediction.input_start_date,
        input_end_date=prediction.input_end_date,
        prediction_date=prediction.prediction_date,
        drought_risk_score=prediction.drought_risk_score,
        drought_probability=prediction.drought_probability,
        severity=severity,
        confidence_score=prediction.confidence_score,
        ndvi_trend_data=prediction.ndvi_trend_data,
        model_name=prediction.model_name,
        model_metrics=prediction.model_metrics,
        tile_url=prediction.tile_url,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=prediction.completed_at,
        error_message=prediction.error_message
    )


# =====================================
# Deforestation Risk Endpoints
# =====================================

@router.post("/deforestation-risk", response_model=DeforestationRiskResponse, status_code=status.HTTP_202_ACCEPTED)
async def predict_deforestation_risk(
    request: DeforestationRiskRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Predict deforestation risk using trend analysis and anomaly detection.
    
    - Analyzes historical forest cover trends
    - Detects anomalies in vegetation patterns
    - Identifies high-risk hotspots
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
    
    # Create prediction record
    prediction = AIPrediction(
        aoi_id=request.aoi_id,
        prediction_type="deforestation_risk",
        model_name="TrendAnalysis_v1",
        status="pending"
    )
    
    db.add(prediction)
    await db.flush()
    await db.refresh(prediction)
    
    # Queue background task
    task_id = f"deforestation_risk_{prediction.id}_{datetime.utcnow().timestamp()}"
    prediction.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_deforestation_risk,
        prediction.id,
        json.loads(aoi.geojson),
        request.analysis_period_months
    )
    
    return DeforestationRiskResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        deforestation_risk_score=None,
        deforestation_probability=None,
        risk_hotspots=None,
        total_risk_area_sqkm=None,
        trend_analysis=None,
        anomaly_score=None,
        confidence_score=None,
        model_name=prediction.model_name,
        model_metrics=None,
        feature_importance=None,
        tile_url=None,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/deforestation-risk/{prediction_id}", response_model=DeforestationRiskResponse)
async def get_deforestation_risk_prediction(
    prediction_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get deforestation risk prediction result by ID.
    """
    result = await db.execute(
        select(AIPrediction)
        .join(AOI, AIPrediction.aoi_id == AOI.id)
        .where(
            AIPrediction.id == prediction_id,
            AIPrediction.prediction_type == "deforestation_risk",
            AOI.user_id == current_user.id
        )
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deforestation risk prediction not found"
        )
    
    return DeforestationRiskResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        deforestation_risk_score=prediction.deforestation_risk_score,
        deforestation_probability=prediction.deforestation_probability,
        risk_hotspots=prediction.risk_hotspots,
        total_risk_area_sqkm=None,  # Calculated from hotspots
        trend_analysis=prediction.trend_analysis,
        anomaly_score=prediction.anomaly_score,
        confidence_score=prediction.confidence_score,
        model_name=prediction.model_name,
        model_metrics=prediction.model_metrics,
        feature_importance=prediction.feature_importance,
        tile_url=prediction.tile_url,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=prediction.completed_at,
        error_message=prediction.error_message
    )


# =====================================
# Crop Stress Endpoints
# =====================================

@router.post("/crop-stress", response_model=CropStressResponse, status_code=status.HTTP_202_ACCEPTED)
async def detect_crop_stress(
    request: CropStressRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Detect crop stress using NDVI anomaly detection.
    
    - Analyzes vegetation health patterns
    - Identifies stressed regions
    - Classifies stress levels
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
    
    # Create prediction record
    prediction = AIPrediction(
        aoi_id=request.aoi_id,
        prediction_type="crop_stress",
        input_start_date=request.start_date,
        input_end_date=request.end_date,
        model_name="CropStress_v1",
        status="pending"
    )
    
    db.add(prediction)
    await db.flush()
    await db.refresh(prediction)
    
    # Queue background task
    task_id = f"crop_stress_{prediction.id}_{datetime.utcnow().timestamp()}"
    prediction.task_id = task_id
    await db.flush()
    
    # Start background processing
    background_tasks.add_task(
        process_crop_stress,
        prediction.id,
        json.loads(aoi.geojson),
        request.start_date,
        request.end_date,
        request.crop_type,
        request.baseline_ndvi
    )
    
    return CropStressResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        crop_stress_level=None,
        crop_stress_score=None,
        affected_area_sqkm=None,
        affected_area_percentage=None,
        stress_regions=None,
        ndvi_anomaly_score=None,
        healthy_vegetation_percentage=None,
        stressed_vegetation_percentage=None,
        confidence_score=None,
        model_name=prediction.model_name,
        model_metrics=None,
        ndvi_history=None,
        tile_url=None,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=None,
        error_message=None
    )


@router.get("/crop-stress/{prediction_id}", response_model=CropStressResponse)
async def get_crop_stress_detection(
    prediction_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get crop stress detection result by ID.
    """
    result = await db.execute(
        select(AIPrediction)
        .join(AOI, AIPrediction.aoi_id == AOI.id)
        .where(
            AIPrediction.id == prediction_id,
            AIPrediction.prediction_type == "crop_stress",
            AOI.user_id == current_user.id
        )
    )
    prediction = result.scalar_one_or_none()
    
    if not prediction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crop stress detection not found"
        )
    
    return CropStressResponse(
        id=prediction.id,
        aoi_id=prediction.aoi_id,
        status=prediction.status,
        prediction_type=prediction.prediction_type,
        crop_stress_level=prediction.crop_stress_level,
        crop_stress_score=prediction.crop_stress_score,
        affected_area_sqkm=prediction.affected_area_sqkm,
        affected_area_percentage=prediction.affected_area_percentage,
        stress_regions=prediction.stress_regions,
        ndvi_anomaly_score=prediction.ndvi_anomaly_score,
        healthy_vegetation_percentage=None,
        stressed_vegetation_percentage=None,
        confidence_score=prediction.confidence_score,
        model_name=prediction.model_name,
        model_metrics=prediction.model_metrics,
        ndvi_history=prediction.ndvi_trend_data,
        tile_url=prediction.tile_url,
        task_id=prediction.task_id,
        created_at=prediction.created_at,
        completed_at=prediction.completed_at,
        error_message=prediction.error_message
    )


# =====================================
# List Predictions
# =====================================

@router.get("/predictions", response_model=PredictionListResponse)
async def list_predictions(
    aoi_id: Optional[int] = None,
    prediction_type: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all AI predictions for the current user.
    """
    query = (
        select(AIPrediction)
        .join(AOI, AIPrediction.aoi_id == AOI.id)
        .where(AOI.user_id == current_user.id)
    )
    
    if aoi_id:
        query = query.where(AIPrediction.aoi_id == aoi_id)
    if prediction_type:
        query = query.where(AIPrediction.prediction_type == prediction_type)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(AIPrediction.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    items = result.scalars().all()
    
    return PredictionListResponse(
        items=[{
            "id": p.id,
            "aoi_id": p.aoi_id,
            "prediction_type": p.prediction_type,
            "status": p.status,
            "model_name": p.model_name,
            "created_at": p.created_at.isoformat()
        } for p in items],
        total=total,
        page=page,
        page_size=page_size
    )
