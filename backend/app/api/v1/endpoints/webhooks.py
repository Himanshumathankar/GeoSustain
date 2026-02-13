"""
Webhooks Endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime
import httpx
import hmac
import hashlib
import json
import time

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.alert import Webhook, WebhookLog
from app.schemas.webhook import (
    WebhookCreate, WebhookUpdate, WebhookResponse,
    WebhookLogResponse, WebhookListResponse,
    WebhookTestRequest, WebhookTestResponse
)

router = APIRouter()


@router.post("", response_model=WebhookResponse, status_code=status.HTTP_201_CREATED)
async def create_webhook(
    webhook_data: WebhookCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new webhook endpoint.
    
    Events you can subscribe to:
    - ndvi_alert: NDVI threshold alerts
    - deforestation_alert: Deforestation detected
    - drought_alert: Drought risk alerts
    - water_alert: Water body change alerts
    - analysis_complete: Analysis job completed
    - report_ready: Report generation completed
    """
    # Generate a secret if not provided
    secret = webhook_data.secret or hashlib.sha256(
        f"{current_user.id}_{datetime.utcnow().timestamp()}".encode()
    ).hexdigest()[:32]
    
    webhook = Webhook(
        user_id=current_user.id,
        name=webhook_data.name,
        url=webhook_data.url,
        secret=secret,
        headers=webhook_data.headers,
        events=[e.value for e in webhook_data.events],
        is_active=True
    )
    
    db.add(webhook)
    await db.flush()
    await db.refresh(webhook)
    
    return WebhookResponse.model_validate(webhook)


@router.get("", response_model=WebhookListResponse)
async def list_webhooks(
    is_active: Optional[bool] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all webhooks for the current user.
    """
    query = select(Webhook).where(Webhook.user_id == current_user.id)
    
    if is_active is not None:
        query = query.where(Webhook.is_active == is_active)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(Webhook.created_at.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    webhooks = result.scalars().all()
    
    return WebhookListResponse(
        items=[WebhookResponse.model_validate(w) for w in webhooks],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific webhook by ID.
    """
    result = await db.execute(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return WebhookResponse.model_validate(webhook)


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: int,
    webhook_data: WebhookUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a webhook.
    """
    result = await db.execute(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    # Update fields
    update_data = webhook_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            if field == 'events':
                setattr(webhook, field, [e.value for e in value])
            else:
                setattr(webhook, field, value)
    
    await db.flush()
    await db.refresh(webhook)
    
    return WebhookResponse.model_validate(webhook)


@router.delete("/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a webhook.
    """
    result = await db.execute(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    await db.delete(webhook)
    await db.flush()
    
    return None


@router.post("/{webhook_id}/test", response_model=WebhookTestResponse)
async def test_webhook(
    webhook_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a test payload to the webhook endpoint.
    """
    result = await db.execute(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == current_user.id)
    )
    webhook = result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    # Test payload
    payload = {
        "event_type": "test",
        "event_id": f"test_{datetime.utcnow().timestamp()}",
        "timestamp": datetime.utcnow().isoformat(),
        "user_id": current_user.id,
        "aoi_id": None,
        "data": {
            "message": "This is a test webhook payload from GeoSustain"
        }
    }
    
    # Create signature
    payload_bytes = json.dumps(payload).encode()
    signature = hmac.new(
        webhook.secret.encode() if webhook.secret else b'',
        payload_bytes,
        hashlib.sha256
    ).hexdigest()
    
    # Prepare headers
    headers = {
        "Content-Type": "application/json",
        "X-GeoSustain-Signature": signature,
        "X-GeoSustain-Event": "test",
        "X-GeoSustain-Delivery": payload["event_id"]
    }
    
    if webhook.headers:
        headers.update(webhook.headers)
    
    # Send request
    start_time = time.time()
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                webhook.url,
                json=payload,
                headers=headers,
                timeout=30.0
            )
        
        response_time = int((time.time() - start_time) * 1000)
        
        # Log the attempt
        log = WebhookLog(
            webhook_id=webhook.id,
            event_type="test",
            event_id=payload["event_id"],
            request_url=webhook.url,
            request_headers=headers,
            request_body=payload,
            response_status=response.status_code,
            response_body=response.text[:1000] if response.text else None,
            response_time_ms=response_time,
            is_success=200 <= response.status_code < 300
        )
        db.add(log)
        
        # Update webhook stats
        if 200 <= response.status_code < 300:
            webhook.last_success_at = datetime.utcnow()
            webhook.success_count += 1
        else:
            webhook.last_failure_at = datetime.utcnow()
            webhook.failure_count += 1
        
        await db.flush()
        
        return WebhookTestResponse(
            success=200 <= response.status_code < 300,
            status_code=response.status_code,
            response_time_ms=response_time,
            error_message=None if 200 <= response.status_code < 300 else response.text[:200]
        )
        
    except Exception as e:
        response_time = int((time.time() - start_time) * 1000)
        
        # Log the failure
        log = WebhookLog(
            webhook_id=webhook.id,
            event_type="test",
            event_id=payload["event_id"],
            request_url=webhook.url,
            request_headers=headers,
            request_body=payload,
            response_time_ms=response_time,
            is_success=False,
            error_message=str(e)[:500]
        )
        db.add(log)
        
        webhook.last_failure_at = datetime.utcnow()
        webhook.failure_count += 1
        await db.flush()
        
        return WebhookTestResponse(
            success=False,
            status_code=None,
            response_time_ms=response_time,
            error_message=str(e)[:200]
        )


@router.get("/{webhook_id}/logs", response_model=list)
async def get_webhook_logs(
    webhook_id: int,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get delivery logs for a specific webhook.
    """
    # Verify webhook belongs to user
    webhook_result = await db.execute(
        select(Webhook).where(Webhook.id == webhook_id, Webhook.user_id == current_user.id)
    )
    webhook = webhook_result.scalar_one_or_none()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    # Get logs
    offset = (page - 1) * page_size
    result = await db.execute(
        select(WebhookLog)
        .where(WebhookLog.webhook_id == webhook_id)
        .order_by(WebhookLog.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    logs = result.scalars().all()
    
    return [WebhookLogResponse.model_validate(log) for log in logs]
