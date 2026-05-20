from pathlib import Path

from pypdf import PdfReader

from app.config import get_settings
from app.services.chunking import chunk_text
from app.services.embeddings import embed_texts
from app.services.vector_store import FaissStore


def extract_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        pages = [(page.extract_text() or "") for page in reader.pages]
        return "\n".join(pages)

    raise ValueError(f"unsupported file type: {suffix}")


def run_ingestion(file_path: str, source_name: str) -> int:
    settings = get_settings()
    source_path = Path(file_path)

    text = extract_text(source_path)
    chunks = chunk_text(
        text,
        max_chunk_size=settings.max_chunk_size,
        overlap=settings.chunk_overlap,
    )
    if not chunks:
        return 0

    vectors = embed_texts(chunks)
    metadatas = [{"text": chunk, "source": source_name} for chunk in chunks]

    store = FaissStore()
    store.add(vectors, metadatas)
    return len(chunks)
