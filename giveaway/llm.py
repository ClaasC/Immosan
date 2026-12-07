"""Austauschbarer LLM-Zugang. Standard: Mistral (Chat Completions, JSON-Modus)."""
from __future__ import annotations

import os
from typing import Protocol

import httpx


class LLM(Protocol):
    def complete_json(self, system: str, user: str) -> str: ...


class MistralLLM:
    URL = "https://api.mistral.ai/v1/chat/completions"

    def __init__(self, model: str | None = None, api_key: str | None = None, timeout: float = 60):
        self.model = model or os.environ.get("MISTRAL_MODEL", "mistral-small-latest")
        self.api_key = api_key or os.environ["MISTRAL_API_KEY"]
        self.timeout = timeout

    def complete_json(self, system: str, user: str) -> str:
        resp = httpx.post(
            self.URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "temperature": 0,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]
