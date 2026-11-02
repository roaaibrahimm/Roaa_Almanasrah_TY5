"""Embeddings through the local Ollama server, with a small on-disk cache.

The cache key is the model name plus the exact text sent to the model, so a
change in chunking, prefixes or normalisation is picked up automatically.
"""
import hashlib
import json

import numpy as np
import requests

from . import config

_cache = None


def _cache_file():
    return config.CACHE_DIR / f"embeddings_{config.EMBED_MODEL.replace(':', '_').replace('/', '_')}.json"


def _load_cache() -> dict:
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(_cache_file().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cache = {}
    return _cache


def _save_cache() -> None:
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    _cache_file().write_text(json.dumps(_load_cache()), encoding="utf-8")


def _key(model: str, text: str) -> str:
    return hashlib.sha1(f"{model}\x00{text}".encode("utf-8")).hexdigest()


def ollama_embed(texts: list[str], model: str) -> list[list[float]]:
    """One call to Ollama /api/embed. Returns one vector per input text."""
    resp = requests.post(f"{config.OLLAMA_URL}/api/embed",
                         json={"model": model, "input": texts}, timeout=600)
    if resp.status_code != 200:
        raise RuntimeError(f"Ollama embed failed ({resp.status_code}): {resp.text[:200]}. "
                           f"Is Ollama running and is '{model}' pulled?")
    return resp.json()["embeddings"]


def _embed(texts: list[str], model: str, batch_size: int = 16) -> np.ndarray:
    cache = _load_cache()
    missing = [t for t in dict.fromkeys(texts) if _key(model, t) not in cache]
    for start in range(0, len(missing), batch_size):
        batch = missing[start:start + batch_size]
        for text, vec in zip(batch, ollama_embed(batch, model)):
            cache[_key(model, text)] = vec
    if missing:
        _save_cache()
    vecs = np.array([cache[_key(model, t)] for t in texts], dtype=np.float32)
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    return vecs / np.clip(norms, 1e-12, None)


def embed_documents(texts: list[str]) -> np.ndarray:
    """Document side: each passage gets the retrieval instruction."""
    return _embed([config.QUERY_INSTRUCTION + t for t in texts], config.EMBED_MODEL)


def embed_query(text: str) -> np.ndarray:
    """Query side: the question as the user typed it."""
    return _embed([text], config.EMBED_MODEL)[0]
