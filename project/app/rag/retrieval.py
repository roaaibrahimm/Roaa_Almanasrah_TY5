"""Small-corpus BM25/dense reciprocal rank fusion, filtered before generation."""
from __future__ import annotations

import math
import re
from collections import Counter
from datetime import date

from app.config import Settings
from app.core import ClientConfig
from app.infrastructure.ollama import Ollama
from app.infrastructure.store import Store
from app.text import tokens
from app.rag.recency import effective_context
from app.rag.grounding import grounded_numeric_lookup, translate_location

STOP = set("what which is are the a an of in to for and on how with by from its it be do does our your this as".split())


def lexical_rank(question: str, chunks: list[dict]) -> list[tuple[dict, float]]:
    query = [t for t in tokens(question) if t not in STOP]
    bags = [Counter(tokens(c["text"])) for c in chunks]
    n = len(bags)
    avg = sum(sum(b.values()) for b in bags) / max(n, 1)
    df = Counter(t for b in bags for t in b)
    ranked = []
    codes = re.findall(r"\b[A-Z]{2,5}-\d{3,}\b", question, re.I)
    for chunk, bag in zip(chunks, bags):
        length = sum(bag.values())
        score = 0.
        for term in query:
            freq = bag[term]
            idf = math.log(1 + (n - df[term] + .5) / (df[term] + .5))
            score += idf * freq * 2.2 / (freq + 1.2 * (.25 + .75 * length / max(avg, 1)))
        if codes and all(code.casefold() in chunk["text"].casefold() for code in codes):
            score += 8
        if score > 0:
            ranked.append((chunk, score))
    return sorted(ranked, key=lambda row: row[1], reverse=True)


def active_files(config: ClientConfig, categories: list[str], today: date | None = None) -> set[str]:
    today = today or date.today()
    allowed = {f for f, m in config.documents.items() if m["category"] in categories
               and date.fromisoformat(m["effective_date"]) <= today}
    # A replacement hides an old document only when the replacement is accessible.
    superseded = {old for f in allowed for old in config.documents[f].get("supersedes") or []}
    return allowed - superseded


class Retriever:
    def __init__(self, settings: Settings, config: ClientConfig, store: Store, ollama: Ollama):
        self.settings, self.config, self.store, self.ollama = settings, config, store, ollama

    def authorized_chunks(self, role: str) -> list[dict]:
        categories = self.config.categories_for(role)
        if not categories:
            return []
        files = active_files(self.config, categories)
        ready = {r["file"] for r in self.store.files() if r["status"] == "ready"}
        allowed = [c for c in self.store.chunks(categories) if c["file"] in files & ready]
        originals = {c["id"]: c["text"] for c in allowed}
        return [{**c, "_stored_text": originals[c["id"]], "_effective_text": c["text"]}
                for c in effective_context(allowed, self.config)]

    def ground(self, question: str, role: str):
        if self.settings.fact_alignment == "off":
            return None
        return grounded_numeric_lookup(question, self.authorized_chunks(role),
                                       lambda name: translate_location(name, self.ollama))

    def retrieve(self, question: str, role: str) -> list[dict]:
        categories = self.config.categories_for(role)
        allowed = self.authorized_chunks(role)
        if not allowed:
            return []
        by_id = {c["id"]: c for c in allowed}
        sparse = lexical_rank(question, allowed)
        dense = []
        if self.settings.retrieval != "bm25":
            vector = self.ollama.embed([question], query=True)[0]
            dense = [(by_id[c["id"]], score) for c, score in self.store.search(vector, categories, 60)
                     if c["id"] in by_id]
        if self.settings.retrieval == "dense":
            ranked = [c for c, score in dense if score >= self.settings.min_dense_score]
        elif self.settings.retrieval == "bm25":
            ranked = [c for c, score in sparse if score > 0]
        else:
            dense = [(c, score) for c, score in dense if score >= self.settings.min_dense_score]
            scores: Counter = Counter()
            for ranking in (sparse[:30], dense[:30]):
                for rank, (chunk, _) in enumerate(ranking, 1):
                    scores[chunk["id"]] += 1 / (40 + rank)
            ranked = [by_id[key] for key, _ in scores.most_common()]
        selected = ranked[:self.settings.top_k]
        # Include effective amendments to any selected base, without discarding its other rules.
        bases = {c["file"] for c in selected}
        amendments = {c["file"] for c in allowed
                      if set(self.config.documents[c["file"]].get("amends") or []) & bases}
        for chunk in allowed:
            if chunk["file"] in amendments and chunk["id"] not in {c["id"] for c in selected}:
                selected.append(chunk)
        # Supersession is already resolved above. Dates of unrelated documents must
        # not overwrite relevance order (or push the best evidence out of context).
        return selected
