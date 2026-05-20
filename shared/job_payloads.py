from typing import TypedDict


class IngestionJobPayload(TypedDict):
    job_id: str
    filename: str
    file_path: str
