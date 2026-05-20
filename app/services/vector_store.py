import json
from pathlib import Path
from typing import Any

import faiss
import numpy as np

from app.config import get_settings


class FaissStore:
    def __init__(self) -> None:
        settings = get_settings()
        self.index_path: Path = settings.index_path
        self.metadata_path: Path = settings.metadata_path

        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.metadata_path.parent.mkdir(parents=True, exist_ok=True)

    def _load_metadata(self) -> list[dict[str, Any]]:
        if not self.metadata_path.exists():
            return []
        with self.metadata_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _save_metadata(self, metadata: list[dict[str, Any]]) -> None:
        with self.metadata_path.open("w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=True, indent=2)

    def _load_index(self) -> faiss.Index | None:
        if not self.index_path.exists():
            return None
        return faiss.read_index(str(self.index_path))

    def add(self, vectors: list[list[float]], metadatas: list[dict[str, Any]]) -> None:
        if not vectors:
            return

        arr = np.array(vectors, dtype=np.float32)
        faiss.normalize_L2(arr)

        index = self._load_index()
        if index is None:
            index = faiss.IndexFlatIP(arr.shape[1])

        index.add(arr)
        faiss.write_index(index, str(self.index_path))

        existing_metadata = self._load_metadata()
        existing_metadata.extend(metadatas)
        self._save_metadata(existing_metadata)

    def search(self, query_vector: list[float], top_k: int = 4) -> list[dict[str, Any]]:
        index = self._load_index()
        if index is None:
            return []

        metadata = self._load_metadata()
        if not metadata:
            return []

        query = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(query)
        distances, indices = index.search(query, top_k)

        results: list[dict[str, Any]] = []
        for score, idx in zip(distances[0], indices[0]):
            if idx < 0 or idx >= len(metadata):
                continue
            item = dict(metadata[idx])
            item["score"] = float(score)
            results.append(item)

        return results
