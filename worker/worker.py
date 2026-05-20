import json

from app.config import get_settings
from app.queue import get_redis_client, set_job_status
from worker.tasks import run_ingestion


def main() -> None:
    settings = get_settings()
    redis_client = get_redis_client()

    print("worker started; waiting for ingestion jobs...")
    while True:
        item = redis_client.brpop(settings.ingestion_queue, timeout=0)
        if not item:
            continue

        _, raw = item
        payload = json.loads(raw)
        job_id = payload["job_id"]
        file_path = payload["file_path"]
        filename = payload["filename"]

        try:
            set_job_status(job_id, "processing", "ingestion started")
            total = run_ingestion(file_path=file_path, source_name=filename)
            set_job_status(job_id, "completed", f"indexed {total} chunks")
        except Exception as exc:
            set_job_status(job_id, "failed", str(exc))


if __name__ == "__main__":
    main()
