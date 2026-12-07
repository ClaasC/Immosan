"""Austauschbarer LLM-Zugang: Gemini (Gratis-Kontingent) und Mistral. Auswahl per LLM_PROVIDER."""
from __future__ import annotations

import base64
import os
from typing import Protocol

import httpx


class LLM(Protocol):
    def complete_json(self, system: str, user: str, images: list[bytes] | None = None) -> str: ...


class MistralLLM:
    URL = "https://api.mistral.ai/v1/chat/completions"

    def __init__(self, model: str | None = None, api_key: str | None = None, timeout: float = 60):
        self.model = model or os.environ.get("MISTRAL_MODEL", "mistral-small-latest")
        self.api_key = api_key or os.environ["MISTRAL_API_KEY"]
        self.timeout = timeout

    def complete_json(self, system: str, user: str, images: list[bytes] | None = None) -> str:
        content: list[dict] | str = user
        if images:
            content = [{"type": "text", "text": user}] + [
                {"type": "image_url", "image_url": "data:image/jpeg;base64," + base64.b64encode(i).decode()}
                for i in images]
        resp = httpx.post(
            self.URL,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"model": self.model, "temperature": 0, "response_format": {"type": "json_object"},
                  "messages": [{"role": "system", "content": system}, {"role": "user", "content": content}]},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


class GeminiLLM:
    URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, model: str | None = None, api_key: str | None = None, timeout: float = 60):
        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
        self.api_key = api_key or os.environ["GEMINI_API_KEY"]
        self.timeout = timeout

    def complete_json(self, system: str, user: str, images: list[bytes] | None = None) -> str:
        parts: list[dict] = [{"text": user}] + [
            {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(i).decode()}} for i in images or []]
        resp = httpx.post(
            self.URL.format(model=self.model),
            headers={"x-goog-api-key": self.api_key},
            json={"system_instruction": {"parts": [{"text": system}]},
                  "contents": [{"role": "user", "parts": parts}],
                  "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


def from_env(provider: str | None = None) -> LLM:
    provider = (provider or os.environ.get("LLM_PROVIDER", "gemini")).lower()
    return {"gemini": GeminiLLM, "mistral": MistralLLM}[provider]()
