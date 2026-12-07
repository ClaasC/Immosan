"""Kommentarvorschläge, die alle Vorgaben (Pflichtwörter, Emojis, Auswahl, Markierungen) sicher erfüllen."""
from __future__ import annotations

import re
import unicodedata

from .llm import LLM
from .schema import CommentRequirement, Extraction


def _norm(s: str) -> str:
    return unicodedata.normalize("NFKC", s).casefold()


def check_comment(text: str, req: CommentRequirement, tags: list[str] | None = None) -> list[str]:
    """Liefert eine Liste verletzter Vorgaben (leer = Kommentar ist gültig)."""
    problems = []
    t = _norm(text)
    for w in req.required_words:
        if not re.search(r"(?<!\w)" + re.escape(_norm(w)) + r"(?!\w)", t):
            problems.append(f"Pflichtwort fehlt: „{w}“")
    for e in req.required_emojis:
        if e not in text:
            problems.append(f"Emoji fehlt: {e}")
    if req.choose_from and not any(_norm(o) in t for o in req.choose_from):
        problems.append("Keine der Optionen genannt: " + ", ".join(req.choose_from))
    n_tags = len(re.findall(r"@[\w.]+", text))
    if req.tag_count and n_tags < req.tag_count:
        problems.append(f"Zu wenige Markierungen: {n_tags} statt {req.tag_count}")
    if req.min_words and len(text.split()) < req.min_words:
        problems.append(f"Zu kurz: mindestens {req.min_words} Wörter")
    return problems


def requirements_of(ex: Extraction) -> CommentRequirement | None:
    reqs = [t.comment for t in ex.tasks if t.type.value == "comment" and t.comment]
    if not reqs:
        return None
    merged = CommentRequirement()
    for r in reqs:
        merged.required_words += r.required_words
        merged.required_emojis += r.required_emojis
        merged.choose_from += r.choose_from
        merged.question = merged.question or r.question
        merged.tag_count = max(merged.tag_count or 0, r.tag_count or 0) or None
        merged.min_words = max(merged.min_words or 0, r.min_words or 0) or None
    tag_task = next((t for t in ex.tasks if t.type.value == "tag_friends"), None)
    if tag_task and not merged.tag_count:
        merged.tag_count = tag_task.count or 1
    return merged


def suggest_comment(ex: Extraction, llm: LLM, friends: list[str], preferred_option: str | None = None, retries: int = 2) -> str:
    """Kurzer, natürlicher Kommentar; wird gegen die Vorgaben geprüft und notfalls nachgebessert."""
    req = requirements_of(ex) or CommentRequirement()
    tags = [f"@{f.lstrip('@')}" for f in friends[: req.tag_count or 0]]
    system = ("Du schreibst einen kurzen, natürlichen, freundlichen Instagram-Kommentar (max. 2 Sätze) für eine "
              "Gewinnspiel-Teilnahme auf Deutsch. Kein Spam, keine Hashtag-Listen, keine Übertreibung. "
              'Antworte als JSON: {"comment": "..."}')
    user = (f"Preis: {ex.prize or ', '.join(o.name for o in ex.prize_options)}\n"
            f"Pflichtwörter (wörtlich): {req.required_words}\nPflicht-Emojis: {req.required_emojis}\n"
            f"Frage: {req.question}\nNenne diese Option: {preferred_option or (req.choose_from[:1] or None)}\n"
            f"Markiere genau: {' '.join(tags) or 'niemanden'}")
    import json
    last = ""
    for _ in range(retries + 1):
        last = json.loads(llm.complete_json(system, user))["comment"]
        problems = check_comment(last, req)
        if not problems:
            return last
        user += f"\nDein letzter Vorschlag „{last}“ verletzt: {problems}. Korrigiere ihn."
    # Fallback: Pflichtteile deterministisch anhängen, damit die Teilnahme nie ungültig ist.
    missing = [w for w in req.required_words if f"Pflichtwort fehlt: „{w}“" in check_comment(last, req)]
    extra = " ".join(missing + [e for e in req.required_emojis if e not in last] +
                     [t for t in tags if t not in last])
    return f"{last} {extra}".strip()
