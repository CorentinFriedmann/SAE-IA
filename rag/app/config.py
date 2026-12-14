"""Configuration lue dans les variables d'environnement (voir infra/.env.example)."""
import os
from dataclasses import dataclass, field
from pathlib import Path


def _env(name, default):
    return os.environ.get(name, default)


def _env_int(name, default):
    return int(os.environ.get(name, default))


def _env_float(name, default):
    return float(os.environ.get(name, default))


def _env_bool(name, default):
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "oui", "on"}


@dataclass(frozen=True)
class Settings:
    # Services
    ollama_url: str = field(default_factory=lambda: _env("OLLAMA_URL", "http://127.0.0.1:11434"))
    chroma_host: str = field(default_factory=lambda: _env("CHROMA_HOST", ""))  # vide = base embarquée
    chroma_port: int = field(default_factory=lambda: _env_int("CHROMA_PORT", 8000))
    chroma_path: str = field(default_factory=lambda: _env("CHROMA_PATH", "./chroma_data"))

    # Modèles
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "qwen2.5:7b"))
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "bge-m3"))
    llm_temperature: float = field(default_factory=lambda: _env_float("LLM_TEMPERATURE", 0.1))
    llm_num_ctx: int = field(default_factory=lambda: _env_int("LLM_NUM_CTX", 8192))
    llm_keep_alive: str = field(default_factory=lambda: _env("LLM_KEEP_ALIVE", "30m"))
    request_timeout: float = field(default_factory=lambda: _env_float("REQUEST_TIMEOUT", 600))

    # Corpus et découpage
    corpus_dir: Path = field(default_factory=lambda: Path(_env("CORPUS_DIR", "../data/corpus")))
    chunk_size: int = field(default_factory=lambda: _env_int("CHUNK_SIZE", 900))
    chunk_overlap: int = field(default_factory=lambda: _env_int("CHUNK_OVERLAP", 150))
    auto_ingest: bool = field(default_factory=lambda: _env_bool("AUTO_INGEST", True))

    # Recherche
    top_k: int = field(default_factory=lambda: _env_int("TOP_K", 5))
    candidates: int = field(default_factory=lambda: _env_int("CANDIDATES", 20))
    hybrid: bool = field(default_factory=lambda: _env_bool("HYBRID_SEARCH", True))
    # Similarité cosinus minimale du meilleur extrait pour interroger le LLM (0 = désactivé).
    min_score: float = field(default_factory=lambda: _env_float("MIN_SCORE", 0.0))

    # API
    rag_model_name: str = field(default_factory=lambda: _env("RAG_MODEL_NAME", "rag-iut-colmar"))
    admin_token: str = field(default_factory=lambda: _env("ADMIN_TOKEN", ""))  # protège /api/reindex (vide = désactivé)
    api_key: str = field(default_factory=lambda: _env("RAG_API_KEY", ""))  # clé exigée sur /v1/* (vide = libre)
    auto_pull: bool = field(default_factory=lambda: _env_bool("AUTO_PULL", True))
    cors_origins: str = field(default_factory=lambda: _env("CORS_ORIGINS", ""))


def get_settings() -> Settings:
    return Settings()
