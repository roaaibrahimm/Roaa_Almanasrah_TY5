"""High-overlap factual source sentences; generation remains the fallback.

This uses document content, never evaluation questions/answers. A conservative
coverage/margin gate avoids answering from a merely related sentence.
"""
from __future__ import annotations

import re

from app.models import AskResponse, Citation
from app.rag.quotes import citation_from_chunk
from app.text import normalize, tokens

STOP = set("what which who when where why how many much is are was were the a an of in to for and on at as by "
           "from with its it be do does our your this company's must made any one per after within "
           "ما كم هل اي من في علي عن الي خلال قبل بعد هو هي يتم ان".split())


def content_words(text: str) -> set[str]:
    for word in ("collected", "delivered", "claimed", "paid", "insured"):
        text = re.sub(r"\bun" + word + r"\b", "not " + word, text, flags=re.I)
    return {t[:-1] if t.endswith("s") and len(t)>4 else t for t in tokens(text) if t not in STOP}


def factual_sentences(text: str) -> list[tuple[str,str]]:
    # Keep FAQ questions for ranking, but only their answers are returned.
    lines = [line for line in text.splitlines() if not re.search(r"Fictional|Page \d",line)]
    text = "\n".join(lines)
    result = []
    # Quoted replacements are independent facts even when the PDF extractor puts
    # several amended clauses in the same paragraph. Retain the exact source text.
    for match in re.finditer(r'following text:\s*["“]([^"”]+)["”]', text, re.I):
        body = re.sub(r"\s+", " ", match.group(1)).strip()
        if len(body) <= 500 and len(body.split()) >= 5 and re.search(r"\d", normalize(body)):
            result.append((body, body))
    question = ""
    for line in lines:
        if re.match(r"\s*س\s*\d",line):
            question = line
        elif re.match(r"\s*ج\s*[:：]",line):
            answer = re.sub(r"^\s*ج\s*[:：]\s*","",line).strip()
            result.append((answer,question+" "+answer))
    groups = re.split(r"\n\s*\n|\n(?=\s*\d+\.\s+[A-Z])|\n(?=\s*\d+\.\d+\s)",text)
    for group in groups:
        if re.search(r'following text:\s*["“]', group, re.I):
            continue  # Already parsed as bounded, independent quoted replacements.
        is_table = any(" | " in line and all(":" in cell for cell in line.split(" | "))
                       for line in group.splitlines())
        if is_table or re.search(r"^\s*[سج]\s*\d?\s*[:：]",group):
            continue
        group = re.sub(r"\s+"," ",group).strip()
        for sentence in re.split(r"(?<=[.!?])\s+",group):
            sentence = re.sub(r"^\s*\d+(?:\.\d+)*[.)]?\s+","",sentence).strip()
            if "following text:" in sentence:
                sentence = sentence.split("following text:",1)[1].strip(' "')
            if (len(sentence) > 500 or len(sentence.split()) < 5 or "?" in sentence or "؟" in sentence
                    or not re.search(r"\d",normalize(sentence))
                    or re.search(r"Document code:|Issue date:|Effective date:|Fictional|Page \d",sentence)):
                continue
            result.append((sentence,sentence))
    return result


def extractive_lookup(question: str, chunks: list[dict]) -> AskResponse | None:
    if re.search(r"\b(calculate|sum|total|difference|combined|together|if|would|could|should|can)\b",question,re.I):
        return None
    query = content_words(question)
    if len(query) < 3:
        return None
    arabic = bool(re.search(r"[\u0600-\u06ff]",question))
    candidates = {}
    for chunk in chunks:
        for answer, context in factual_sentences(chunk["text"]):
            if bool(re.search(r"[\u0600-\u06ff]",answer)) != arabic:
                continue
            context_words = content_words(context)
            if not (query & {"not", "never", "without"}) <= context_words:
                continue
            score = len(context_words & query) / len(query)
            if score >= .72:
                key = normalize(answer)
                if key not in candidates or score > candidates[key][0]:
                    candidates[key] = (score,answer,chunk)
    ranked = sorted(candidates.values(),key=lambda r:r[0],reverse=True)
    if not ranked or len(ranked)>1 and ranked[0][0]-ranked[1][0] < .12:
        return None
    _,answer,chunk = ranked[0]
    citation = citation_from_chunk(chunk, question, answer, preferred=answer)
    return AskResponse(answer=answer,abstained=False,citations=[citation]) if citation else None
