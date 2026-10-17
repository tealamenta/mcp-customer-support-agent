"""Runtime configuration, read from environment variables (see .env.example)."""

import os
from dataclasses import dataclass, field
from pathlib import Path


def _env_path(name: str, default: str) -> Path:
    return Path(os.getenv(name, default))


@dataclass
class Config:
    # Paths
    data_dir: Path = field(default_factory=lambda: _env_path("DATA_DIR", "data"))
    db_path: Path = field(default_factory=lambda: _env_path("DB_PATH", "data/database/support.db"))
    knowledge_dir: Path = field(default_factory=lambda: _env_path("KNOWLEDGE_DIR", "data/knowledge"))

    # RAG
    embedding_model: str = field(default_factory=lambda: os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2"))
    chroma_path: Path = field(default_factory=lambda: _env_path("CHROMA_PATH", "data/chroma"))

    # API
    api_host: str = field(default_factory=lambda: os.getenv("API_HOST", "0.0.0.0"))
    api_port: int = field(default_factory=lambda: int(os.getenv("API_PORT", "8000")))


CONFIG = Config()
