from dataclasses import dataclass
from pathlib import Path

@dataclass
class Config:
    # Paths
    data_dir: Path = Path("data")
    db_path: Path = Path("data/database/support.db")
    knowledge_dir: Path = Path("data/knowledge")
    
    # LLM
    ollama_url: str = "http://localhost:11434/api/generate"
    model: str = "mistral"
    
    # RAG
    embedding_model: str = "all-MiniLM-L6-v2"
    chroma_path: Path = Path("data/chroma")
    
    # Agent
    max_iterations: int = 5
    temperature: float = 0.3

CONFIG = Config()
