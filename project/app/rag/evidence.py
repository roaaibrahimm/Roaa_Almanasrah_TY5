"""Verbatim factual units, retaining the authorized source file and page."""
from __future__ import annotations

import re

from app.rag.extractive import factual_sentences
from app.text import normalize


def evidence_units(chunks: list[dict]) -> list[dict]:
    result = []
    seen = set()
    for chunk in chunks:
        facts = [answer for answer, _ in factual_sentences(chunk["text"])]
        # Short printed fee rows and wrapped clauses are not necessarily sentences.
        for line in chunk["text"].splitlines():
            line = re.sub(r"^\s*\d+(?:\.\d+)*[.)]?\s+", "", line).strip()
            if (4 <= len(line.split()) and len(line) <= 380
                    and re.search(r"\d", normalize(line))
                    and not re.search(r"Document code:|Issue date:|Effective date:|Fictional|Page \d|رمز الوثيقة|تاريخ الإصدار|تاريخ السريان|صفحة|الإصدار|Classification", line)):
                facts.append(line)
        for text in facts:
            key = (chunk["file"], chunk["page"], normalize(text))
            if key in seen:
                continue
            seen.add(key)
            result.append({**chunk, "text": text})
    return result
