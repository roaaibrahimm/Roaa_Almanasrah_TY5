"""Configuration: every setting comes from an environment variable (or project/.env).

Read settings from here instead of hard coding paths, URLs or model names:

    from app.config import settings
    settings.chat_model, settings.data_dir ...

Defaults are for running WITHOUT Docker from the project/ folder (Tier B friendly:
Qdrant local mode in ./qdrant_data). docker-compose.yml overrides the paths and URLs.
Add your own settings (chunk size, top k, thresholds) here and document them in .env.example.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

try:  # python-dotenv is optional: .env is a convenience for local runs
    from dotenv import load_dotenv
    load_dotenv(PROJECT_DIR / ".env")
except ImportError:  # pragma: no cover
    pass


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    return value if value not in (None, "") else default


def _path(name: str, default: str) -> Path:
    p = Path(_env(name, default))
    return p if p.is_absolute() else (PROJECT_DIR / p).resolve()


@dataclass(frozen=True)
class Settings:
    # folders (relative paths are relative to project/)
    data_dir: Path = field(default_factory=lambda: _path("DATA_DIR", "data/docs"))
    config_dir: Path = field(default_factory=lambda: _path("CONFIG_DIR", "config"))
    schemas_dir: Path = field(default_factory=lambda: _path("SCHEMAS_DIR", "schemas"))
    state_dir: Path = field(default_factory=lambda: _path("STATE_DIR", "state"))

    # models: the delivered default must be local (LLM_BACKEND=ollama)
    llm_backend: str = field(default_factory=lambda: _env("LLM_BACKEND", "ollama"))
    ollama_url: str = field(default_factory=lambda: _env("OLLAMA_URL", "http://localhost:11434").rstrip("/"))
    chat_model: str = field(default_factory=lambda: _env("CHAT_MODEL", "qwen2.5:3b"))
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "bge-m3"))
    openai_api_key: str = field(default_factory=lambda: _env("OPENAI_API_KEY", ""))   # optional, justified

    # vector store: http URL (Docker), a folder path (Qdrant local mode) or ":memory:"
    qdrant_url: str = field(default_factory=lambda: _env("QDRANT_URL", "qdrant_data"))
    collection: str = field(default_factory=lambda: _env("COLLECTION", "ty5_docs"))

    # OCR
    ocr_langs: str = field(default_factory=lambda: _env("OCR_LANGS", "ara+eng"))

    # service
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO").upper())


settings = Settings()


def summary() -> str:
    """One line for the start up log (never print secrets)."""
    s = settings
    return (f"data_dir={s.data_dir} backend={s.llm_backend} chat={s.chat_model} embed={s.embed_model} "
            f"ollama={s.ollama_url} qdrant={s.qdrant_url} collection={s.collection}")
