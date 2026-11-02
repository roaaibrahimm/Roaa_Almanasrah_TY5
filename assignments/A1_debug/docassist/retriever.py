"""Hybrid retrieval: dense (cosine) + BM25, fused with Reciprocal Rank Fusion,
restricted to the documents the user's role may read, with a relevance gate."""
import unicodedata
from dataclasses import dataclass

import numpy as np

from . import config
from .arabic import normalize_arabic, tokenize
from .chunker import Chunk, chunk_documents
from .embedder import embed_documents, embed_query
from .loader import load_documents, load_roles
from .store import BM25, VectorStore


@dataclass
class Hit:
    chunk: Chunk
    similarity: float      # cosine similarity of the dense retriever (0 if only BM25 found it)
    fused: float           # RRF score used for ranking


@dataclass
class Retrieval:
    hits: list
    abstain: bool
    best_similarity: float


class Index:
    def __init__(self, chunks: list[Chunk], roles: dict):
        self.chunks = chunks
        self.roles = roles
        self.store = VectorStore(embed_documents([unicodedata.normalize("NFKC", c.text) for c in chunks]))
        self.bm25 = BM25([tokenize(normalize_arabic(c.text)) for c in chunks])

    @classmethod
    def build(cls, folder=None):
        chunks = chunk_documents(load_documents(folder))
        return cls(chunks, load_roles())

    def allowed_mask(self, role: str) -> np.ndarray:
        categories = set(self.roles.get(role, []))
        return np.array([c.category in categories for c in self.chunks], dtype=bool)


def rrf(rankings: list[list[tuple[int, float]]], k: int = config.RRF_K) -> list[tuple[int, float]]:
    fused = {}
    for ranking in rankings:
        for rank, (row, _) in enumerate(ranking, start=1):
            fused[row] = fused.get(row, 0.0) + 1.0 / (k + rank)
    return sorted(fused.items(), key=lambda kv: -kv[1])


def retrieve(index: Index, question: str, role: str, k: int = None) -> Retrieval:
    k = k or config.TOP_K
    allowed = index.allowed_mask(role)
    query = normalize_arabic(question)
    dense = index.store.search(embed_query(question), config.CANDIDATES, allowed=allowed)
    sparse = index.bm25.search(tokenize(query), config.CANDIDATES, allowed=allowed)
    sim = dict(dense)
    hits = [Hit(index.chunks[row], sim.get(row, 0.0), score) for row, score in rrf([dense, sparse])[:k]]
    best = dense[0][1] if dense else 0.0          # the closest chunk the role may read
    return Retrieval(hits=hits, abstain=(not hits or best < config.MIN_SIMILARITY), best_similarity=best)
