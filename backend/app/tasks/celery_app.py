"""
Celery Application Configuration
"""

from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "geosustain",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.analysis_tasks",
        "app.tasks.ai_tasks",
        "app.tasks.alert_tasks",
        "app.tasks.report_tasks"
    ]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max
    task_soft_time_limit=3300,  # 55 minutes soft limit
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    result_expires=86400,  # Results expire after 24 hours
    
    # Retry settings
    task_default_retry_delay=60,
    task_max_retries=3,
    
    # Beat schedule for periodic tasks
    beat_schedule={
        "check-alerts-every-hour": {
            "task": "app.tasks.alert_tasks.check_all_alerts",
            "schedule": 3600.0,  # Every hour
        },
        "cleanup-old-results-daily": {
            "task": "app.tasks.cleanup_tasks.cleanup_old_results",
            "schedule": 86400.0,  # Every day
        },
    },
)

# Task routing
celery_app.conf.task_routes = {
    "app.tasks.analysis_tasks.*": {"queue": "analysis"},
    "app.tasks.ai_tasks.*": {"queue": "ai"},
    "app.tasks.alert_tasks.*": {"queue": "alerts"},
    "app.tasks.report_tasks.*": {"queue": "reports"},
}
