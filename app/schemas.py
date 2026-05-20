from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    job_id: str
    status: str = "queued"


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    detail: str = ""


class QueryRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int | None = None


class RetrievedChunk(BaseModel):
    text: str
    source: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    chunks: list[RetrievedChunk]
