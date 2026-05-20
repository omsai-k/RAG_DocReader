import json
from typing import Any

from redis import Redis

from app.config import get_settings


def get_redis_client() -> Redis:
    settings = get_settings()
    return Redis.from_url(settings.redis_url, decode_responses=True)


def enqueue_ingestion_job(payload: dict[str, Any]) -> None:
    settings = get_settings()
    client = get_redis_client()
    client.lpush(settings.ingestion_queue, json.dumps(payload))


def set_job_status(job_id: str, status: str, detail: str = "") -> None:
    client = get_redis_client()
    key = f"job:{job_id}"
    client.hset(key, mapping={"status": status, "detail": detail})


def get_job_status(job_id: str) -> dict[str, str]:
    client = get_redis_client()
    key = f"job:{job_id}"
    result = client.hgetall(key)
    if not result:
        return {"status": "unknown", "detail": "job id not found"}
    return result
