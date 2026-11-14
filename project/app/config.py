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
    chat_model: str = field(default_factory=lambda: _env("CHAT_MODEL", "qwen2.5:1.5b"))
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "qwen3-embedding:0.6b"))

    # vector store: http URL (Docker), a folder path (Qdrant local mode) or ":memory:"
    qdrant_url: str = field(default_factory=lambda: _env("QDRANT_URL", "qdrant_data"))
    collection: str = field(default_factory=lambda: _env("COLLECTION", "ty5_docs"))

    # OCR
    ocr_langs: str = field(default_factory=lambda: _env("OCR_LANGS", "ara+eng"))
    tesseract_cmd: str = field(default_factory=lambda: _env("TESSERACT_CMD", "tesseract"))
    ocr_dpi: int = field(default_factory=lambda: int(_env("OCR_DPI", "220")))
    ocr_psm: int = field(default_factory=lambda: int(_env("OCR_PSM", "6")))
    ocr_preprocess: str = field(default_factory=lambda: _env("OCR_PREPROCESS", "basic"))
    chunk_size: int = field(default_factory=lambda: int(_env("CHUNK_SIZE", "1400")))
    chunk_overlap: int = field(default_factory=lambda: int(_env("CHUNK_OVERLAP", "160")))
    chunk_strategy: str = field(default_factory=lambda: _env("CHUNK_STRATEGY", "structure"))
    retrieval: str = field(default_factory=lambda: _env("RETRIEVAL", "dense"))
    fact_alignment: str = field(default_factory=lambda: _env("FACT_ALIGNMENT", "bilingual"))
    top_k: int = field(default_factory=lambda: int(_env("TOP_K", "5")))
    min_dense_score: float = field(default_factory=lambda: float(_env("MIN_DENSE_SCORE", "0.35")))
    model_timeout: float = field(default_factory=lambda: float(_env("MODEL_TIMEOUT", "90")))
    num_ctx: int = field(default_factory=lambda: int(_env("NUM_CTX", "4096")))
    max_tokens: int = field(default_factory=lambda: int(_env("MAX_TOKENS", "320")))
    num_thread: int = field(default_factory=lambda: int(_env("NUM_THREAD", "8")))
    max_upload_mb: int = field(default_factory=lambda: int(_env("MAX_UPLOAD_MB", "12")))
    max_pdf_pages: int = field(default_factory=lambda: int(_env("MAX_PDF_PAGES", "40")))

    def __post_init__(self) -> None:
        if self.llm_backend != "ollama":
            raise ValueError("Only local Ollama is supported")
        if not 100 <= self.chunk_size <= 12000 or not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("Invalid chunk size/overlap")
        if self.chunk_strategy not in {"fixed", "structure"} or self.retrieval not in {"dense", "bm25", "hybrid"}:
            raise ValueError("Invalid chunk/retrieval strategy")
        if self.fact_alignment not in {"off", "bilingual"}:
            raise ValueError("Invalid fact alignment strategy")
        if not 1 <= self.top_k <= 12 or not 0 <= self.min_dense_score <= 1:
            raise ValueError("Invalid retrieval settings")
        if min(self.ocr_dpi, self.num_ctx, self.max_tokens, self.num_thread, self.max_upload_mb,
               self.max_pdf_pages, self.model_timeout) <= 0:
            raise ValueError("Resource limits must be positive")

    # service
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO").upper())


settings = Settings()


def summary() -> str:
    """One line for the start up log (never print secrets)."""
    s = settings
    return (f"data_dir={s.data_dir} backend={s.llm_backend} chat={s.chat_model} embed={s.embed_model} "
            f"ollama={s.ollama_url} qdrant={s.qdrant_url} collection={s.collection}")
