"""
Alerts Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.aoi import AOI
from app.models.alert import Alert, AlertLog
from app.schemas.alert import (
    AlertCreate, AlertUpdate, AlertResponse,
    AlertLogResponse, AlertListResponse, AlertLogListResponse
)

router = APIRouter()


@router.post("", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(
    alert_data: AlertCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new alert rule.
    
    Alert types:
    - ndvi_drop: Triggered when NDVI drops below threshold
    - deforestation: Triggered when deforestation exceeds threshold
    - drought: Triggered when drought risk is high
    - water_change: Triggered when water body area changes
    """
    # Verify AOI exists and belongs to user
    result = await db.execute(
        select(AOI).where(AOI.id == alert_data.aoi_id, AOI.user_id == current_user.id)
    )
    aoi = result.scalar_one_or_none()
    
    if not aoi:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AOI not found"
        )
    
    # Create alert
    alert = Alert(
        user_id=current_user.id,
        aoi_id=alert_data.aoi_id,
        name=alert_data.name,
        description=alert_data.description,
        alert_type=alert_data.alert_type.value,
        threshold_operator=alert_data.threshold_operator.value if alert_data.threshold_operator else None,
        threshold_value=alert_data.threshold_value,
        ndvi_drop_threshold=alert_data.ndvi_drop_threshold,
        deforestation_threshold=alert_data.deforestation_threshold,
        drought_risk_threshold=alert_data.drought_risk_threshold,
        water_change_threshold=alert_data.water_change_threshold,
        notify_email=alert_data.notify_email,
        notify_webhook=alert_data.notify_webhook,
        check_frequency=alert_data.check_frequency,
        is_active=True
    )
    
    db.add(alert)
    await db.flush()
    await db.refresh(alert)
    
    return AlertResponse.model_validate(alert)


@router.get("", response_model=AlertListResponse)
async def list_alerts(
    aoi_id: Optional[int] = None,
    alert_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all alerts for the current user.
    """
    query = select(Alert).where(Alert.user_id == current_user.id)
    
    if aoi_id:
        query = query.where(Alert.aoi_id == aoi_id)
    if alert_type:
        query = query.where(Alert.alert_type == alert_type)
    if is_active is not None:
        query = query.where(Alert.is_active == is_active)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(Alert.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    alerts = result.scalars().all()
    
    return AlertListResponse(
        items=[AlertResponse.model_validate(a) for a in alerts],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific alert by ID.
    """
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    return AlertResponse.model_validate(alert)


@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    alert_data: AlertUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update an alert.
    """
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    # Update fields
    update_data = alert_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            if field == 'threshold_operator' and value:
                setattr(alert, field, value.value)
            else:
                setattr(alert, field, value)
    
    await db.flush()
    await db.refresh(alert)
    
    return AlertResponse.model_validate(alert)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete an alert.
    """
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    await db.delete(alert)
    await db.flush()
    
    return None


@router.post("/{alert_id}/activate", response_model=AlertResponse)
async def activate_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Activate an alert.
    """
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.is_active = True
    await db.flush()
    await db.refresh(alert)
    
    return AlertResponse.model_validate(alert)


@router.post("/{alert_id}/deactivate", response_model=AlertResponse)
async def deactivate_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate an alert.
    """
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.is_active = False
    await db.flush()
    await db.refresh(alert)
    
    return AlertResponse.model_validate(alert)


# =====================================
# Alert Logs
# =====================================

@router.get("/{alert_id}/logs", response_model=AlertLogListResponse)
async def get_alert_logs(
    alert_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get logs for a specific alert.
    """
    # Verify alert belongs to user
    alert_result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.user_id == current_user.id)
    )
    alert = alert_result.scalar_one_or_none()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    query = select(AlertLog).where(AlertLog.alert_id == alert_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(AlertLog.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return AlertLogListResponse(
        items=[AlertLogResponse.model_validate(log) for log in logs],
        total=total,
        page=page,
        page_size=page_size
    )


@router.post("/logs/{log_id}/resolve", response_model=AlertLogResponse)
async def resolve_alert_log(
    log_id: int,
    resolution_notes: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Mark an alert log as resolved.
    """
    from datetime import datetime
    
    result = await db.execute(
        select(AlertLog)
        .join(Alert, AlertLog.alert_id == Alert.id)
        .where(AlertLog.id == log_id, Alert.user_id == current_user.id)
    )
    log = result.scalar_one_or_none()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert log not found"
        )
    
    log.is_resolved = True
    log.resolved_at = datetime.utcnow()
    log.resolution_notes = resolution_notes
    
    await db.flush()
    await db.refresh(log)
    
    return AlertLogResponse.model_validate(log)
