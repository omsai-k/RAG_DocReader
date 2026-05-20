from typing import Any

import httpx

from app.config import get_settings
from app.services.embeddings import embed_texts
from app.services.vector_store import FaissStore


def retrieve(question: str, top_k: int | None = None) -> list[dict[str, Any]]:
    settings = get_settings()
    store = FaissStore()
    query_vector = embed_texts([question])[0]
    return store.search(query_vector, top_k=top_k or settings.top_k)


def build_prompt(question: str, chunks: list[dict[str, Any]]) -> str:
    context = "\n\n".join(
        [f"Source: {chunk.get('source', 'unknown')}\nText: {chunk['text']}" for chunk in chunks]
    )
    return (
        "You are a helpful assistant that answers only from provided context. "
        "If the context is insufficient, say you do not have enough information.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )


def generate_answer(question: str, chunks: list[dict[str, Any]]) -> str:
    settings = get_settings()
    prompt = build_prompt(question, chunks)

    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
    }

    try:
        with httpx.Client(timeout=90.0) as client:
            response = client.post(f"{settings.ollama_base_url}/api/generate", json=payload)
            response.raise_for_status()
            body = response.json()
        return body.get("response", "")
    except (httpx.HTTPError, ValueError):
        snippets = [chunk["text"] for chunk in chunks[:3] if chunk.get("text")]
        fallback = " ".join(snippets).strip()
        if not fallback:
            return "Ollama is unavailable and no fallback text could be generated from the indexed chunks."

        return (
            "Ollama is unavailable right now, so here is an extractive answer from the indexed document: "
            f"{fallback}"
        )
