"""Bounded local Ollama requests; no remote fallback or sensitive error bodies."""
from __future__ import annotations

import json
from typing import Any

import requests

from app.config import Settings
from app.core import ServiceError


class Ollama:
    def __init__(self, settings: Settings):
        self.settings = settings

    def request(self, endpoint: str, payload: dict | None = None) -> dict:
        try:
            with requests.Session() as session:
                session.trust_env = False
                url = self.settings.ollama_url + endpoint
                response = (session.get(url, timeout=(3, 5)) if payload is None else
                            session.post(url, json=payload, timeout=(3, self.settings.model_timeout)))
                response.raise_for_status()
                data = response.json()
                if not isinstance(data, dict) or data.get("error"):
                    raise ValueError("Invalid model response")
                return data
        except (requests.RequestException, ValueError) as exc:
            raise ServiceError("Ollama unavailable or returned an invalid response") from exc

    def models(self) -> list[dict]:
        return self.request("/api/tags").get("models", [])

    def embed(self, texts: list[str], *, query: bool = False) -> list[list[float]]:
        if query and self.settings.embed_model.startswith("qwen3-embedding"):
            texts = ["Instruct: Retrieve passages answering this shipping company question.\nQuery: " + t
                     for t in texts]
        data = self.request("/api/embed", {"model": self.settings.embed_model, "input": texts,
                                          "truncate": False, "keep_alive": "5m",
                                          "options": {"num_gpu": 0, "num_thread": self.settings.num_thread}})
        vectors = data.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts) or any(not v for v in vectors):
            raise ServiceError("Ollama returned invalid embeddings")
        return vectors

    def chat(self, messages: list[dict], *, schema: dict | None = None,
             tools: list[dict] | None = None, max_tokens: int | None = None) -> dict:
        payload: dict[str, Any] = {
            "model": self.settings.chat_model, "messages": messages, "stream": False,
            "keep_alive": "5m", "options": {"temperature": 0, "seed": 17, "num_gpu": 0,
                "num_ctx": self.settings.num_ctx, "num_predict": max_tokens or self.settings.max_tokens,
                "num_thread": self.settings.num_thread}}
        if schema:
            payload["format"] = schema
        if tools:
            payload["tools"] = tools
        message = self.request("/api/chat", payload).get("message")
        if not isinstance(message, dict):
            raise ServiceError("Ollama returned an invalid message")
        return message

    def json(self, messages: list[dict], schema: dict, *, max_tokens: int | None = None) -> dict:
        message = self.chat(messages, schema=schema, max_tokens=max_tokens)
        try:
            result = json.loads(message.get("content", ""))
            if not isinstance(result, dict):
                raise ValueError("Expected object")
            return result
        except (ValueError, TypeError) as exc:
            raise ServiceError("Ollama did not return a JSON object") from exc
