from celery import Celery
from .settings import settings

celery = Celery(
    settings.APP_NAME,
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery.conf.task_acks_late = True
celery.conf.worker_prefetch_multiplier = 1
celery.conf.broker_transport_options = {"visibility_timeout": 3600}

import app.tasks  # noqa: F401
celery.autodiscover_tasks(["app"])