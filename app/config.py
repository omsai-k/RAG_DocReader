from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    redis_url: str = "redis://localhost:6379/0"
    ingestion_queue: str = "ingestion_jobs"

    upload_dir: str = "./data/uploads"
    index_dir: str = "./data/indexes"
    index_name: str = "documents.faiss"
    metadata_name: str = "metadata.json"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    top_k: int = 4

    max_chunk_size: int = 800
    chunk_overlap: int = 120

    @property
    def upload_path(self) -> Path:
        return Path(self.upload_dir)

    @property
    def index_path(self) -> Path:
        return Path(self.index_dir) / self.index_name

    @property
    def metadata_path(self) -> Path:
        return Path(self.index_dir) / self.metadata_name


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
