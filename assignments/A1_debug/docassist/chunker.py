"""Structure aware chunking for Markdown documents.

1. Split the document into blocks: paragraphs, and whole tables. A heading is
   glued to the block that follows it, so a chunk never starts with an orphan
   heading and never ends with one.
2. Long blocks are split (tables by rows with the header repeated, text by
   sentences).
3. Blocks are merged greedily into chunks of at most CHUNK_SIZE characters. A
   short last block is carried into the next chunk as overlap.
Every chunk starts with the document title (a "contextual header").
"""
import re
from dataclasses import dataclass

from . import config
from .loader import Document, detect_lang

_SENTENCE = re.compile(r"(?<=[.!?؟])\s+")


@dataclass
class Chunk:
    chunk_id: str
    file: str
    title: str
    text: str
    lang: str
    category: str
    effective_date: str = ""


def _is_table_line(line: str) -> bool:
    return line.strip().startswith("|")


def split_blocks(text: str) -> list[str]:
    blocks, current, pending_heading = [], [], []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if _is_table_line(line):
            if current:
                blocks.append("\n".join(pending_heading + current)); current, pending_heading = [], []
            table = []
            while i < len(lines) and _is_table_line(lines[i]):
                table.append(lines[i]); i += 1
            blocks.append("\n".join(pending_heading + table)); pending_heading = []
            continue
        if line.startswith("#"):
            if current:
                blocks.append("\n".join(pending_heading + current)); current, pending_heading = [], []
            pending_heading.append(line.strip())
        elif not line.strip():
            if current:
                blocks.append("\n".join(pending_heading + current)); current, pending_heading = [], []
        else:
            current.append(line.strip())
        i += 1
    if current or pending_heading:
        blocks.append("\n".join(pending_heading + current))
    return blocks


def _split_long(block: str, size: int) -> list[str]:
    if len(block) <= size:
        return [block]
    lines = block.split("\n")
    if any(_is_table_line(ln) for ln in lines):
        start = next(i for i, ln in enumerate(lines) if _is_table_line(ln))
        head, rows = lines[:start + 2], lines[start + 2:]      # heading + header row + separator
        parts, cur = [], []
        for row in rows:
            if cur and len("\n".join(head + cur + [row])) > size:
                parts.append("\n".join(head + cur)); cur = []
            cur.append(row)
        if cur:
            parts.append("\n".join(head + cur))
        return parts
    parts, cur = [], ""
    for sent in _SENTENCE.split(block):
        if cur and len(cur) + len(sent) + 1 > size:
            parts.append(cur); cur = ""
        cur = f"{cur} {sent}".strip()
    if cur:
        parts.append(cur)
    return parts


def _make(doc: Document, blocks: list[str], n: int) -> Chunk:
    body = "\n\n".join(blocks)
    return Chunk(chunk_id=f"{doc.file}#{n}", file=doc.file, title=doc.title,
                 text=f"Document: {doc.title}\n{body}", lang=detect_lang(body) if doc.lang == "ar" else doc.lang,
                 category=doc.category, effective_date=doc.effective_date)


def chunk_document(doc: Document, size: int = None, overlap: int = None) -> list[Chunk]:
    size = size or config.CHUNK_SIZE
    overlap = config.CHUNK_OVERLAP if overlap is None else overlap
    blocks = [p for b in split_blocks(doc.text) for p in _split_long(b, size)]
    chunks, buf, length = [], [], 0
    for block in blocks:
        if buf and length + len(block) > size:
            chunks.append(_make(doc, buf, len(chunks)))
            buf = [buf[-1]] if len(buf[-1]) <= overlap else []
            length = sum(len(b) for b in buf)
        buf.append(block)
        length += len(block)
    if buf:
        chunks.append(_make(doc, buf, len(chunks)))
    return chunks


def chunk_documents(docs: list[Document], size: int = None, overlap: int = None) -> list[Chunk]:
    return [c for d in docs for c in chunk_document(d, size, overlap)]
