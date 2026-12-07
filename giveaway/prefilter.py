"""Kostenloser Vorfilter ohne KI: nur wahrscheinliche Gewinnspiele gehen an das LLM."""
from __future__ import annotations

import re

_GIVEAWAY = re.compile(
    r"gewinnspiel|verlos|giveaway|give\s?away|zu gewinnen|gewinne?n?\b|teilnahme|lostopf|auslos|"
    r"adventskalender|türchen|tuerchen", re.I)
_TASK = re.compile(r"folg|like|kommentier|markier|teil(t|e)|tag\b|story", re.I)
_IMAGE_HINT = re.compile(r"siehe bild|im bild|auf dem bild|swipe|wischen|slide|nächste[nr]? (bild|seite)|"
                         r"bedingungen (im|auf)|➡️|👉\s*$", re.I)


def is_candidate(caption: str) -> bool:
    """True, wenn der Text nach Gewinnspiel mit Teilnahmeaufgabe aussieht."""
    return bool(_GIVEAWAY.search(caption)) and bool(_TASK.search(caption))


def needs_images(caption: str) -> bool:
    """Bilder nur auswerten, wenn der Text darauf verweist oder sehr kurz ist."""
    return bool(_IMAGE_HINT.search(caption)) or len(caption.strip()) < 80
