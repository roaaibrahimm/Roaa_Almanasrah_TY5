"""Hide explicitly amended old clauses from generation, preserving other rules.

Only already-authorized, effective chunks enter this function. Original indexed
text remains intact; citations for unchanged base rules retain their file/page.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from app.core import ClientConfig
from app.text import normalize


def effective_context(chunks: list[dict], config: ClientConfig) -> list[dict]:
    by_file: dict[str, list[str]] = {}
    for chunk in chunks:
        by_file.setdefault(chunk["file"], []).append(chunk["text"])
    edits: dict[str, tuple[set[str], list[str]]] = {}
    for file, texts in by_file.items():
        targets = config.documents[file].get("amends") or []
        if not targets:
            continue
        text = "\n".join(texts)
        clauses = set(re.findall(r"(?:clause|البند)\s*(\d+\.\d+)", text, re.I))
        replacements = re.findall(r"(?:following text|كما يلي)\s*[:：]\s*[\"“]?(.+?)(?:[\"”]|\.(?:\s|$))", text, re.S | re.I)
        for target in targets:
            nums, statements = edits.setdefault(target, (set(), []))
            nums.update(clauses)
            statements.extend(replacements)
    result = []
    for chunk in chunks:
        if chunk["file"] not in edits:
            result.append(chunk)
            continue
        text = chunk["text"]
        clauses, replacements = edits[chunk["file"]]
        for clause in clauses:
            text = re.sub(r"(?ms)^\s*" + re.escape(clause) + r"\b[^\n]*\n?.*?(?=^\s*\d+(?:\.\d+)*(?:[.)]|\s)|\Z)",
                          "[Updated clause: consult its effective amendment.]\n", text)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            words = re.sub(r"[\d\W_]+", " ", normalize(line)).strip()
            if len(words.split()) < 6 or not re.search(r"\d", line):
                continue
            for replacement in replacements:
                new_words = re.sub(r"[\d\W_]+", " ", normalize(replacement)).strip()
                if SequenceMatcher(None, words, new_words).ratio() >= .8:
                    old_numbers = re.findall(r"\d+(?:\.\d+)?", normalize(line))
                    new_numbers = re.findall(r"\d+(?:\.\d+)?", normalize(replacement))
                    if old_numbers != new_numbers:
                        lines[i] = "[Updated provision: consult its effective amendment.]"
                        if i and re.match(r"\s*س\s*\d", lines[i-1]):
                            lines[i-1] = ""
        result.append({**chunk, "text": "\n".join(lines)})
    return result
