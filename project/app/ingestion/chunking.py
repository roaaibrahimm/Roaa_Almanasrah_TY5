"""Stable page-local chunks; preserve tables and source text."""
from __future__ import annotations

import re
import uuid

from app.config import Settings
from app.ingestion.loaders import Page
from app.text import normalize


def split_text(text: str, size: int, overlap: int, strategy: str) -> list[str]:
    text = text.strip()
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if strategy == "structure" and end < len(text):
            for separator in ("\n\n", "\n", ". "):
                boundary = text.rfind(separator, start + size // 2, end)
                if boundary >= 0:
                    end = boundary + len(separator)
                    break
        part = text[start:end].strip()
        if part:
            chunks.append(part)
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def chunk_pages(file: str, pages: list[Page], metadata: dict, settings: Settings) -> list[dict]:
    result = []
    for page in pages:
        for offset, text in enumerate(split_text(page.text, settings.chunk_size,
                                                 settings.chunk_overlap, settings.chunk_strategy)):
            key = f"{file}:{page.number}:{offset}:{text}"
            result.append({**metadata, "id": str(uuid.uuid5(uuid.NAMESPACE_URL, key)),
                           "file": file, "page": page.number, "text": text,
                           "search_text": normalize(text), "route": page.route,
                           "page_text": page.original_text or page.text,
                           "quality": page.quality, "offset": offset})
    return result
