"""Full pipeline: retrieve -> prompt -> LLM (Ollama) -> answer with citations."""
from dataclasses import dataclass, field

import requests

from . import config
from .prompting import build_prompt, citation_map, resolve_citations
from .retriever import Index, retrieve


@dataclass
class Answer:
    question: str
    role: str
    text: str
    abstained: bool
    citations: list = field(default_factory=list)
    hits: list = field(default_factory=list)
    messages: list = field(default_factory=list)
    best_similarity: float = 0.0


def generate(messages: list[dict]) -> str:
    resp = requests.post(f"{config.OLLAMA_URL}/api/chat", timeout=600, json={
        "model": config.CHAT_MODEL, "messages": messages, "stream": False,
        "options": {"temperature": config.TEMPERATURE, "num_predict": config.MAX_ANSWER_TOKENS},
    })
    if resp.status_code != 200:
        raise RuntimeError(f"Ollama chat failed ({resp.status_code}): {resp.text[:200]}")
    return resp.json()["message"]["content"].strip()


def ask(index: Index, question: str, role: str, use_llm: bool = True) -> Answer:
    r = retrieve(index, question, role)
    messages = build_prompt(question, r.hits)
    if r.abstain:
        return Answer(question, role, config.NO_ANSWER, True, [], r.hits, messages, r.best_similarity)
    if not use_llm:
        # Diagnostic mode for weak laptops: no generation, show what the LLM would receive.
        cmap = citation_map(r.hits)
        text = "(--no-llm) citation map: " + ", ".join(f"[{n}] {f}" for n, f in cmap.items())
        return Answer(question, role, text, False, list(dict.fromkeys(cmap.values())), r.hits, messages,
                      r.best_similarity)
    text = generate(messages)
    return Answer(question, role, text, False, resolve_citations(text, r.hits), r.hits, messages,
                  r.best_similarity)
