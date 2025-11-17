"""
Celery application for background tasks
"""
from celery import Celery
from celery.schedules import crontab
from backend.core.config import settings

# Create Celery app
celery_app = Celery(
    "marketing_suite",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

# Configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3000,  # 50 minutes
)

# Periodic tasks
celery_app.conf.beat_schedule = {
    "check-scheduled-posts": {
        "task": "backend.workers.tasks.check_scheduled_posts",
        "schedule": crontab(minute="*/5"),  # Every 5 minutes
    },
    "update-seo-rankings": {
        "task": "backend.workers.tasks.update_seo_rankings",
        "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
    },
    "verify-backlinks": {
        "task": "backend.workers.tasks.verify_backlinks",
        "schedule": crontab(hour=3, minute=0),  # Daily at 3 AM
    },
    "generate-analytics-reports": {
        "task": "backend.workers.tasks.generate_analytics_reports",
        "schedule": crontab(hour=1, minute=0),  # Daily at 1 AM
    },
}

# Auto-discover tasks
celery_app.autodiscover_tasks(["backend.workers"])
