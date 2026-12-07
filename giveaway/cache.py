"""Jeden Post nur einmal auswerten: Ergebnisse je post_id als JSON speichern."""
from __future__ import annotations

from pathlib import Path

from .schema import Extraction


class ExtractionCache:
    def __init__(self, directory: Path = Path("data/cache")):
        self.dir = directory
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, post_id: str) -> Path:
        return self.dir / f"{''.join(c if c.isalnum() or c in '-_.' else '_' for c in post_id)}.json"

    def get(self, post_id: str) -> Extraction | None:
        p = self._path(post_id)
        return Extraction.model_validate_json(p.read_text(encoding="utf-8")) if p.exists() else None

    def put(self, post_id: str, ex: Extraction) -> None:
        self._path(post_id).write_text(ex.model_dump_json(), encoding="utf-8")
