from celery import Celery
from dotenv import load_dotenv
load_dotenv()
import os

REDIS_URL=os.getenv('REDIS_URL')
BROKER_URL=os.getenv('BROKER_URL')
celery = Celery('tasks', broker=BROKER_URL, backend=REDIS_URL)

celery.conf.beat_schedule={
    ' '
}

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
)

# Import tasks to register them
from app import tasks