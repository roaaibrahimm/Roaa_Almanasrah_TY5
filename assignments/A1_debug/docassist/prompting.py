"""Grounded prompt with numbered sources, and mapping of [n] citations back to files."""
import re
import unicodedata

SYSTEM_PROMPT = (
    "You are the internal assistant of Nabaa Water Services. Answer ONLY from the numbered "
    "sources in the user message. Cite every fact with the source number in square brackets, "
    "for example [1] or [2]. If the sources do not contain the answer, say that you do not know. "
    "If two sources disagree, prefer the one with the most recent effective date and say so. "
    "Answer in the language of the question. Be precise with numbers."
)

_CITE = re.compile(r"\[(\d+)\]")


def build_prompt(question: str, hits: list) -> list[dict]:
    blocks = []
    for n, hit in enumerate(hits, start=1):
        c = hit.chunk
        date = f", effective {c.effective_date}" if c.effective_date else ""
        # NFKC so that text exported from PDF files is readable for the LLM.
        text = unicodedata.normalize("NFKC", c.text)
        blocks.append(f"[{n}] (file: {c.file}{date})\n{text}")
    context = "\n\n".join(blocks) if blocks else "(no sources)"
    user = (f"Sources:\n\n{context}\n\nQuestion: {question}\n\n"
            "Answer in one to three sentences. After each fact, write the number of the source "
            "it comes from in square brackets, for example: The limit is 60 JOD [2].")
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]


def citation_map(hits: list) -> dict[int, str]:
    """Source number used in the prompt -> file name."""
    return {n: hit.chunk.file for n, hit in enumerate(hits, start=1)}


def resolve_citations(answer: str, hits: list) -> list[str]:
    """Files cited in the answer, in order of first mention, without duplicates."""
    cmap = citation_map(hits)
    files = []
    for num in _CITE.findall(answer):
        f = cmap.get(int(num))
        if f and f not in files:
            files.append(f)
    return files
