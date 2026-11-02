"""In-memory vector store (numpy, exact search) and a small BM25 keyword index.

Both return (row, score) pairs, best first, where a HIGHER score is better.
`allowed` is an optional boolean mask over rows: rows that are False are never
returned (used for role based access control).
"""
import math
from collections import Counter

import numpy as np


class VectorStore:
    def __init__(self, vectors: np.ndarray):
        self.vectors = np.asarray(vectors, dtype=np.float32)   # rows are L2 normalised

    def __len__(self):
        return len(self.vectors)

    def search(self, query_vec: np.ndarray, n: int, allowed: np.ndarray = None) -> list[tuple[int, float]]:
        dist = 1.0 - self.vectors @ np.asarray(query_vec, dtype=np.float32)
        if allowed is not None:
            dist = np.where(allowed, dist, np.inf)
        order = np.argsort(dist)[:n]
        return [(int(i), float(dist[i])) for i in order if np.isfinite(dist[i])]


class BM25:
    def __init__(self, tokenized_docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = [Counter(toks) for toks in tokenized_docs]
        self.lengths = [len(toks) for toks in tokenized_docs]
        self.avg_len = (sum(self.lengths) / len(self.lengths)) if self.lengths else 0.0
        self.k1, self.b = k1, b
        df = Counter(tok for toks in tokenized_docs for tok in set(toks))
        n = len(tokenized_docs)
        self.idf = {tok: math.log(1 + (n - f + 0.5) / (f + 0.5)) for tok, f in df.items()}

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        out = np.zeros(len(self.docs), dtype=np.float32)
        for row, (tf, length) in enumerate(zip(self.docs, self.lengths)):
            s = 0.0
            for tok in query_tokens:
                if tok in tf:
                    f = tf[tok]
                    s += self.idf[tok] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
            out[row] = s
        return out

    def search(self, query_tokens: list[str], n: int, allowed: np.ndarray = None) -> list[tuple[int, float]]:
        scores = self.scores(query_tokens)
        if allowed is not None:
            scores = np.where(allowed, scores, 0.0)
        order = np.argsort(-scores)[:n]
        return [(int(i), float(scores[i])) for i in order if scores[i] > 0]
