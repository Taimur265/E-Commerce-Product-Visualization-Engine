"""
Celery application configuration.
"""
from celery import Celery
from config.settings import settings

# Create Celery app
celery_app = Celery(
    "product_visualization",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "src.tasks.video_tasks",
        "src.tasks.integration_tasks",
        "src.tasks.analytics_tasks",
    ]
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour
    task_soft_time_limit=3300,  # 55 minutes
    worker_prefetch_multiplier=1,
    worker_concurrency=4,
)

# Configure task routing
celery_app.conf.task_routes = {
    "src.tasks.video_tasks.*": {"queue": "video"},
    "src.tasks.integration_tasks.*": {"queue": "integration"},
    "src.tasks.analytics_tasks.*": {"queue": "analytics"},
}

# Configure periodic tasks
celery_app.conf.beat_schedule = {
    "sync-integrations": {
        "task": "src.tasks.integration_tasks.sync_all_integrations",
        "schedule": 3600,  # Every hour
    },
    "aggregate-analytics": {
        "task": "src.tasks.analytics_tasks.aggregate_daily_analytics",
        "schedule": 86400,  # Daily
    },
    "cleanup-old-jobs": {
        "task": "src.tasks.video_tasks.cleanup_old_jobs",
        "schedule": 86400,  # Daily
    },
}
