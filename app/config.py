
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )

    # --------------------------------------------------
    # Existing Render PostgreSQL
    # --------------------------------------------------
    database_url: str = ""

    # --------------------------------------------------
    # Gemini API: LLM generation
    # --------------------------------------------------
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # --------------------------------------------------
    # Local embeddings: Sentence Transformers
    # --------------------------------------------------
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    local_embed_dim: int = 384
    embedding_device: str = "cpu"

    # --------------------------------------------------
    # Local infrastructure
    # --------------------------------------------------
    chroma_persist_directory: str = "data/chroma"
    local_upload_directory: str = "data/uploads"

    # --------------------------------------------------
    # Application settings
    # --------------------------------------------------
    max_upload_bytes: int = 10485760
    min_relevance: float = 0.25
    hitl_enabled: bool = True
    memory_turns: int = 6



@lru_cache
def settings() -> Settings:
    return Settings()
