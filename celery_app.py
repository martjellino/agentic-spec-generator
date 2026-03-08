import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

# Get Redis URL from environment variable (mandatory)
redis_url = os.environ["REDIS_URL"]

celery_app = Celery(
    "agentic_workflow",
    broker=redis_url,
    backend=redis_url,
    include=["tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
