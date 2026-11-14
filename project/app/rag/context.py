"""Select explicit table rows and their shared keys; no answer values are coded."""
from __future__ import annotations

import re
from collections import Counter

from app.text import normalize, tokens
from app.models import AskResponse, Citation
from app.rag.quotes import citation_from_chunk


def focus_tables(question: str, chunks: list[dict]) -> list[dict]:
    chunks = [{**c, "_stored_text": c.get("_stored_text", c["text"]),
               "_effective_text": c.get("_effective_text", c["text"])} for c in chunks]
    rows = [line for c in chunks for line in c["text"].splitlines()
            if " | " in line and all(":" in cell for cell in line.split(" | "))]
    if len(rows) < 2:
        return chunks
    query = {t for t in tokens(question) if len(t) >= 3}
    counts = Counter(t for row in rows for t in set(tokens(row)) & query)
    if not counts:
        return chunks
    minimum = min(counts.values())
    if minimum > max(1,len(rows)//3):
        return chunks
    anchors = {t for t in counts if counts[t] == minimum}
    selected = {row for row in rows if set(tokens(row)) & anchors}
    # A short mixed letter/number cell can be a table key (zone, service, code).
    keys = set()
    for row in selected:
        for cell in row.split(" | "):
            value = cell.split(":",1)[1].strip()
            if len(value) <= 25 and re.search(r"[A-Za-z]",value) and re.search(r"\d",value):
                keys.add(normalize(value))
    for row in rows:
        # Join to the referenced row's identifier, not sibling rows sharing a value.
        identifier = normalize(row.split(" | ",1)[0].split(":",1)[1].strip())
        if identifier in keys:
            selected.add(row)
    result = []
    row_set = set(rows)
    for chunk in chunks:
        text = "\n".join(line for line in chunk["text"].splitlines() if line not in row_set or line in selected)
        if text.strip():
            result.append({**chunk,"text":text,"_quote_context":text})
    return result


def table_lookup(question: str, chunks: list[dict]) -> AskResponse | None:
    """Answer an explicit English table lookup from labelled cells, without a model.

    Arithmetic, hypothetical questions and translation stay on the generation path.
    All values and column names come from the authorized retrieved source rows.
    """
    if re.search(r"[\u0600-\u06ff]",question) or re.search(
            r"\b(calculate|sum|total|difference|combined|together|if|would|could|should|can)\b",question,re.I):
        return None
    def words(text):
        return {({"kilogram":"kg","kilograms":"kg"}.get(t,t[:-1] if len(t)>4 and t.endswith("s") else t))
                for t in tokens(text)}
    query = words(question)
    codes = re.findall(r"\b[A-Z]{2,5}[- ]?\d{3,}\b",question,re.I)
    rows = []
    seen = set()
    for chunk in chunks:
        for line in chunk["text"].splitlines():
            if line in seen or " | " not in line or not all(":" in c for c in line.split(" | ")):
                continue
            seen.add(line)
            rows.append((line,chunk))
    if not rows:
        return None
    # A column header alone is not evidence that a row answers the question.
    # Anchor a row by its identifier/value, then follow explicit source-cell keys.
    anchored = []
    references = set()
    for line, chunk in rows:
        cells = [part.split(":", 1) for part in line.split(" | ")]
        value_words = words(cells[0][1])
        specific = query - {"what", "is", "the", "per", "a", "an", "of", "for", "in", "to"}
        code_match = any(re.sub(r"\W", "", code).casefold() in re.sub(r"\W", "", line).casefold() for code in codes)
        label_match = len(specific) >= 3 and len(value_words & specific) / len(specific) >= .85
        value_match = bool(value_words) and len(value_words & query) / len(value_words) >= .75
        if code_match or label_match or value_match:
            anchored.append((line, chunk))
            references.update(normalize(value.strip()) for _, value in cells[1:])
    for line, chunk in rows:
        identifier = normalize(line.split(" | ", 1)[0].split(":", 1)[1].strip())
        if identifier in references and (line, chunk) not in anchored:
            anchored.append((line, chunk))
    rows = anchored
    if not 1 <= len(rows) <= 3:
        return None
    answers, citations = [], []
    for line,chunk in rows:
        cells = [part.split(":",1) for part in line.split(" | ")]
        scores = [len(words(header) & query) for header,_ in cells]
        if not any(scores[1:]):
            chosen = cells
        else:
            maximum = max(scores[1:],default=0)
            chosen = [cells[0]] + [cell for cell,score in zip(cells[1:],scores[1:])
                                  if score > 0 and ("and" in query or score == maximum)]
        answers.append("; ".join(f"{header.strip()}: {value.strip()}" for header,value in chosen))
        citation = citation_from_chunk(chunk, question, answers[-1], preferred=line)
        if citation is None:
            return None
        if not any((c.file, c.page) == (citation.file, citation.page) for c in citations):
            citations.append(citation)
    return AskResponse(answer="\n".join(answers),abstained=False,citations=citations)
