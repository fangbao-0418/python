"""Celery application setup."""
from __future__ import annotations

from celery import Celery

from app.core.config import settings

broker_url = settings.celery_broker_url or settings.rabbitmq_url
backend_url = settings.celery_result_backend

celery_app = Celery(
    "app",
    broker=broker_url,
    backend=backend_url,
    include=["app.tasks.export_tasks", "app.tasks.import_tasks"],
)

celery_app.conf.update(
    task_track_started=True,
    result_expires=settings.celery_result_expires,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_default_queue=settings.celery_default_queue,
    broker_connection_retry_on_startup=True,
)
