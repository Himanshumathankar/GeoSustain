"""
Background Tasks for Alert Monitoring and Webhook Delivery
"""

import asyncio
import hashlib
import hmac
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import httpx

from app.tasks.celery_app import celery_app
from app.core.database import AsyncSessionLocal
from app.core.config import settings
from app.models.alert import Alert, AlertLog, Webhook, WebhookLog

logger = logging.getLogger(__name__)


def run_async(coro):
    """Helper to run async code in sync context."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def generate_signature(payload: str, secret: str) -> str:
    """Generate HMAC signature for webhook payload."""
    return hmac.new(
        secret.encode('utf-8'),
        payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


async def check_alert(alert_id: int) -> Optional[Dict[str, Any]]:
    """Check if alert conditions are met."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        from sqlalchemy.orm import selectinload
        
        result = await session.execute(
            select(Alert)
            .options(selectinload(Alert.aoi))
            .where(Alert.id == alert_id, Alert.is_active == True)
        )
        alert = result.scalar_one_or_none()
        
        if not alert:
            return None
        
        # Get latest analysis data based on alert type
        from app.models.analysis import NDVIResult, NDWIResult, DeforestationResult
        
        current_value = None
        threshold_exceeded = False
        
        if alert.alert_type == "ndvi_drop":
            # Check latest NDVI
            ndvi_result = await session.execute(
                select(NDVIResult)
                .where(NDVIResult.aoi_id == alert.aoi_id, NDVIResult.status == "completed")
                .order_by(NDVIResult.created_at.desc())
                .limit(1)
            )
            ndvi = ndvi_result.scalar_one_or_none()
            
            if ndvi and ndvi.mean_ndvi:
                current_value = ndvi.mean_ndvi
                threshold = alert.ndvi_drop_threshold or alert.threshold_value or 0.3
                threshold_exceeded = current_value < threshold
        
        elif alert.alert_type == "deforestation":
            # Check latest deforestation
            def_result = await session.execute(
                select(DeforestationResult)
                .where(DeforestationResult.aoi_id == alert.aoi_id, DeforestationResult.status == "completed")
                .order_by(DeforestationResult.created_at.desc())
                .limit(1)
            )
            deforestation = def_result.scalar_one_or_none()
            
            if deforestation and deforestation.deforested_area_sqkm:
                current_value = deforestation.deforested_area_sqkm
                threshold = alert.deforestation_threshold or alert.threshold_value or 1.0
                threshold_exceeded = current_value > threshold
        
        elif alert.alert_type == "drought":
            # Check latest AI prediction
            from app.models.ai_prediction import AIPrediction
            pred_result = await session.execute(
                select(AIPrediction)
                .where(
                    AIPrediction.aoi_id == alert.aoi_id,
                    AIPrediction.prediction_type == "drought",
                    AIPrediction.status == "completed"
                )
                .order_by(AIPrediction.created_at.desc())
                .limit(1)
            )
            prediction = pred_result.scalar_one_or_none()
            
            if prediction and prediction.drought_risk_score:
                current_value = prediction.drought_risk_score
                threshold = alert.drought_risk_threshold or alert.threshold_value or 50
                threshold_exceeded = current_value > threshold
        
        elif alert.alert_type == "water_change":
            # Check latest NDWI
            ndwi_result = await session.execute(
                select(NDWIResult)
                .where(NDWIResult.aoi_id == alert.aoi_id, NDWIResult.status == "completed")
                .order_by(NDWIResult.created_at.desc())
                .limit(1)
            )
            ndwi = ndwi_result.scalar_one_or_none()
            
            if ndwi and ndwi.water_percentage is not None:
                current_value = ndwi.water_percentage
                threshold = alert.water_change_threshold or alert.threshold_value
                if threshold:
                    threshold_exceeded = abs(current_value - threshold) > 10
        
        # Update alert status
        alert.current_value = current_value
        alert.last_checked_at = datetime.utcnow()
        
        if threshold_exceeded and not alert.is_triggered:
            alert.is_triggered = True
            alert.last_triggered_at = datetime.utcnow()
            alert.trigger_count += 1
            
            # Determine risk level
            if alert.alert_type in ["drought", "deforestation"]:
                if current_value > 70:
                    alert.risk_level = "critical"
                elif current_value > 50:
                    alert.risk_level = "high"
                elif current_value > 30:
                    alert.risk_level = "medium"
                else:
                    alert.risk_level = "low"
            else:
                alert.risk_level = "medium"
            
            # Create alert log
            alert_log = AlertLog(
                alert_id=alert.id,
                trigger_value=current_value,
                threshold_value=threshold,
                risk_level=alert.risk_level,
                message=f"Alert triggered: {alert.alert_type} - Value: {current_value}"
            )
            session.add(alert_log)
            await session.flush()
            
            await session.commit()
            
            return {
                "alert_id": alert.id,
                "alert_log_id": alert_log.id,
                "user_id": alert.user_id,
                "aoi_id": alert.aoi_id,
                "alert_type": alert.alert_type,
                "current_value": current_value,
                "threshold": threshold,
                "risk_level": alert.risk_level,
                "notify_email": alert.notify_email,
                "notify_webhook": alert.notify_webhook
            }
        
        await session.commit()
        return None


async def send_webhook(webhook_id: int, payload: Dict[str, Any]) -> bool:
    """Send webhook notification."""
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        
        result = await session.execute(
            select(Webhook).where(Webhook.id == webhook_id, Webhook.is_active == True)
        )
        webhook = result.scalar_one_or_none()
        
        if not webhook:
            return False
        
        # Prepare payload
        payload_json = json.dumps(payload)
        
        # Generate signature
        signature = generate_signature(payload_json, webhook.secret or settings.WEBHOOK_SECRET)
        
        # Prepare headers
        headers = {
            "Content-Type": "application/json",
            "X-GeoSustain-Signature": signature,
            "X-GeoSustain-Event": payload.get("event_type", "unknown"),
            "User-Agent": "GeoSustain-Webhook/1.0"
        }
        
        if webhook.headers:
            headers.update(webhook.headers)
        
        # Create log entry
        webhook_log = WebhookLog(
            webhook_id=webhook.id,
            event_type=payload.get("event_type"),
            event_id=payload.get("event_id"),
            request_url=webhook.url,
            request_headers=headers,
            request_body=payload,
            attempt_number=1
        )
        session.add(webhook_log)
        await session.flush()
        
        # Send request
        try:
            start_time = datetime.utcnow()
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    webhook.url,
                    content=payload_json,
                    headers=headers
                )
            
            response_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            webhook_log.response_status = response.status_code
            webhook_log.response_body = response.text[:1000]  # Truncate if too long
            webhook_log.response_time_ms = response_time
            webhook_log.is_success = 200 <= response.status_code < 300
            
            if webhook_log.is_success:
                webhook.last_success_at = datetime.utcnow()
                webhook.success_count += 1
            else:
                webhook.last_failure_at = datetime.utcnow()
                webhook.failure_count += 1
                webhook_log.error_message = f"HTTP {response.status_code}"
            
        except Exception as e:
            webhook_log.is_success = False
            webhook_log.error_message = str(e)
            webhook.last_failure_at = datetime.utcnow()
            webhook.failure_count += 1
        
        await session.commit()
        return webhook_log.is_success


@celery_app.task
def check_all_alerts():
    """Periodic task to check all active alerts."""
    logger.info("Starting scheduled alert check")
    
    async def _check_all():
        async with AsyncSessionLocal() as session:
            from sqlalchemy import select
            
            result = await session.execute(
                select(Alert.id).where(Alert.is_active == True)
            )
            alert_ids = [row[0] for row in result.fetchall()]
        
        triggered = []
        for alert_id in alert_ids:
            result = await check_alert(alert_id)
            if result:
                triggered.append(result)
                
                # Send webhook if configured
                if result.get("notify_webhook"):
                    await _send_alert_webhooks(result)
        
        return triggered
    
    async def _send_alert_webhooks(alert_data: Dict):
        async with AsyncSessionLocal() as session:
            from sqlalchemy import select
            
            result = await session.execute(
                select(Webhook.id)
                .where(Webhook.user_id == alert_data["user_id"], Webhook.is_active == True)
            )
            webhook_ids = [row[0] for row in result.fetchall()]
        
        payload = {
            "event_type": f"{alert_data['alert_type']}_alert",
            "event_id": f"alert_{alert_data['alert_log_id']}_{datetime.utcnow().timestamp()}",
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": alert_data["user_id"],
            "aoi_id": alert_data["aoi_id"],
            "data": {
                "alert_type": alert_data["alert_type"],
                "current_value": alert_data["current_value"],
                "threshold": alert_data["threshold"],
            },
            "risk_score": alert_data["current_value"],
            "risk_level": alert_data["risk_level"]
        }
        
        for webhook_id in webhook_ids:
            await send_webhook(webhook_id, payload)
    
    return run_async(_check_all())


@celery_app.task(bind=True, max_retries=3)
def deliver_webhook(self, webhook_id: int, payload: Dict[str, Any]):
    """Celery task to deliver a webhook with retry."""
    try:
        success = run_async(send_webhook(webhook_id, payload))
        if not success:
            raise Exception("Webhook delivery failed")
        return success
    except Exception as exc:
        self.retry(exc=exc, countdown=settings.WEBHOOK_RETRY_DELAY)


@celery_app.task
def check_single_alert(alert_id: int):
    """Check a single alert."""
    return run_async(check_alert(alert_id))
