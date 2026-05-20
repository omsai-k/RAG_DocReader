# Async RAG with FastAPI + Redis + Worker + FAISS + Ollama

This project implements the architecture you described:

1. FastAPI receives uploads and query requests.
2. Uploads are queued in Redis (`ingestion_jobs`).
3. Async worker ingests files, chunks text, creates embeddings, and updates a FAISS index.
4. Retrieval service performs semantic search over FAISS.
5. Ollama (Llama3/Mistral) generates the final answer from retrieved context.

## Directory Structure

```text
async_RAG/
  app/
    main.py
    config.py
    queue.py
    schemas.py
    services/
      chunking.py
      embeddings.py
      retrieval.py
      vector_store.py
  worker/
    worker.py
    tasks.py
  shared/
    job_payloads.py
  data/
    uploads/
    indexes/
  .env.example
  .gitignore
  Dockerfile
  docker-compose.yml
  requirements.txt
  README.md
```

## Prerequisites

- Python 3.11+
- Docker Desktop (optional but recommended for Redis/API/worker)
- Ollama installed locally

## Step 1: Configure Environment

Copy env template:

```powershell
Copy-Item .env.example .env
```

If your Ollama runs elsewhere, update `OLLAMA_BASE_URL` in `.env`.

## Step 2: Pull an Ollama Model

In a separate terminal:

```powershell
ollama pull llama3
```

You can also use `mistral` and set `OLLAMA_MODEL=mistral` in `.env`.

## Step 3A: Run with Docker (API + Worker + Redis)

```powershell
docker compose up --build
```

This starts:
- API at `http://localhost:8000`
- Redis at `localhost:6379`
- Worker consuming the queue

## Step 3B: Run Locally (without Docker)

Install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start Redis (Docker quick option):

```powershell
docker run --name async-rag-redis -p 6379:6379 -d redis:7-alpine
```

Run API terminal:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Run worker terminal:

```powershell
python -m worker.worker
```

## Step 4: Upload a Document

```powershell
curl -X POST "http://localhost:8000/upload" -F "file=@C:/path/to/your/doc.pdf"
```

Response includes `job_id`.

## Step 5: Check Job Status

```powershell
curl "http://localhost:8000/jobs/<job_id>"
```

Wait for `status=completed`.

## Step 6: Ask Questions

```powershell
curl -X POST "http://localhost:8000/query" ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"What are the key points?\", \"top_k\": 4}"
```

## API Endpoints

- `GET /health`
- `POST /upload` (multipart file, supports `.txt` and `.pdf`)
- `GET /jobs/{job_id}`
- `POST /query`

## Notes

- Embeddings use `sentence-transformers/all-MiniLM-L6-v2` by default.
- FAISS index and metadata are persisted in `data/indexes/`.
- Uploaded source files are stored in `data/uploads/`.
- For production, replace local FAISS files with a managed vector store and add auth, retries, and observability.
