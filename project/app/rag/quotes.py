"""Literal citation passages from the matching stored and effective source.

Question/answer words rank source slices; they never become quote text.
Provenance fields are transient, not indexed. No model quote or label is trusted.
"""
from __future__ import annotations
import re
from difflib import SequenceMatcher
from app.models import Citation
from app.text import normalize, tokens

MAX_QUOTE = 300
STOP = set("the a an of in on to for and is are what which how from by with within".split())


def valid_quote(quote: object, chunk: dict) -> bool:
    if not isinstance(quote, str) or not quote.strip() or len(quote) > MAX_QUOTE:
        return False
    stored = chunk.get("_stored_text", chunk["text"])
    effective = chunk.get("_effective_text", chunk["text"])
    available = chunk.get("_quote_context", effective)
    return quote in stored and quote in effective and quote in available


def source_quote(chunk: dict, question: str, answer: str, preferred: str | None = None) -> str | None:
    if valid_quote(preferred, chunk):
        return preferred
    stored = chunk.get("_stored_text", chunk["text"])
    effective = chunk.get("_quote_context", chunk.get("_effective_text", chunk["text"]))
    candidates = set()
    # A matching block cannot cross a removed policy clause or deleted table row.
    for block in SequenceMatcher(None, stored, effective, autojunk=False).get_matching_blocks():
        if not block.size:
            continue
        segment = stored[block.a:block.a + block.size]
        if len(segment.strip()) < 8 and len(stored.strip()) >= 8:
            continue
        starts = {0, max(0, len(segment) - MAX_QUOTE)}
        starts.update(range(0, len(segment), MAX_QUOTE // 2))
        starts.update(m.end() for m in re.finditer(r"[.!?؟\n]\s*", segment))
        for start in starts:
            window = segment[start:start + MAX_QUOTE].strip()
            if valid_quote(window, chunk):
                candidates.add(window)
            end = re.search(r"[.!?؟\n](?:\s|$)", segment[start:])
            if end:
                sentence = segment[start:start + end.end()].strip()
                if valid_quote(sentence, chunk):
                    candidates.add(sentence)
    if not candidates:
        return None
    answer_words = set(tokens(answer)) - STOP
    query_words = set(tokens(question)) - STOP
    answer_numbers = set(re.findall(r"\d+(?:\.\d+)?", normalize(answer)))

    def score(value: str):
        words = set(tokens(value))
        numbers = set(re.findall(r"\d+(?:\.\d+)?", normalize(value)))
        return (len(answer_numbers & numbers), len(answer_words & words),
                len(query_words & words), -len(value), value)

    return max(candidates, key=score)


def citation_from_chunk(chunk: dict, question: str, answer: str,
                        preferred: str | None = None) -> Citation | None:
    quote = source_quote(chunk, question, answer, preferred)
    return Citation(file=chunk["file"], page=chunk["page"], quote=quote) if quote else None
