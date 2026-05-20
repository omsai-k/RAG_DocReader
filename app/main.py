from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.config import get_settings
from app.queue import enqueue_ingestion_job, get_job_status, set_job_status
from app.schemas import JobStatusResponse, QueryRequest, QueryResponse, RetrievedChunk, UploadResponse
from app.services.retrieval import generate_answer, retrieve

app = FastAPI(title="Async RAG API", version="0.1.0")


@app.on_event("startup")
def startup() -> None:
    settings = get_settings()
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    Path(settings.index_dir).mkdir(parents=True, exist_ok=True)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/upload", response_model=UploadResponse)
def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    settings = get_settings()

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".txt", ".pdf"}:
        raise HTTPException(status_code=400, detail="only .txt and .pdf are supported")

    job_id = str(uuid4())
    target_path = settings.upload_path / f"{job_id}{suffix}"

    raw = file.file.read()
    target_path.write_bytes(raw)

    payload = {
        "job_id": job_id,
        "filename": file.filename or target_path.name,
        "file_path": str(target_path),
    }
    enqueue_ingestion_job(payload)
    set_job_status(job_id, "queued", "waiting for worker")

    return UploadResponse(job_id=job_id)


@app.get("/jobs/{job_id}", response_model=JobStatusResponse)
def job_status(job_id: str) -> JobStatusResponse:
    data = get_job_status(job_id)
    return JobStatusResponse(job_id=job_id, status=data.get("status", "unknown"), detail=data.get("detail", ""))


@app.post("/query", response_model=QueryResponse)
def query(payload: QueryRequest) -> QueryResponse:
    chunks = retrieve(payload.question, top_k=payload.top_k)
    if not chunks:
        return QueryResponse(answer="No indexed content found. Upload and ingest documents first.", chunks=[])

    answer = generate_answer(payload.question, chunks)
    response_chunks = [
        RetrievedChunk(text=item["text"], source=item.get("source", "unknown"), score=item.get("score", 0.0))
        for item in chunks
    ]
    return QueryResponse(answer=answer, chunks=response_chunks)
