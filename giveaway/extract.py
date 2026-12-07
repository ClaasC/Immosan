"""Caption -> strukturierte Auswertung, inkl. Plausibilitätsregeln."""
from __future__ import annotations

import json
from datetime import timedelta
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from .cache import ExtractionCache
from .llm import LLM
from .prefilter import needs_images
from .schema import Extraction, Post

DEFAULT_TZ = ZoneInfo("Europe/Berlin")
MAX_DURATION = timedelta(days=60)

SYSTEM_PROMPT = """Du wertest Instagram-Gewinnspiel-Posts aus und antwortest ausschließlich mit JSON.
Regeln:
- Erfinde nichts. Was nicht eindeutig im Text steht, bleibt null/leer und wird in "unclear" genannt.
- Relative Fristen ("bis Sonntag", "48 Stunden") löst du gegen das Veröffentlichungsdatum auf
  und schreibst die Originalformulierung in "deadline_raw".
- Daten ohne Jahr: das nächste passende Datum nach der Veröffentlichung. Fehlt die Uhrzeit: 23:59.
  Zeitzone Europe/Berlin, sofern nichts anderes steht.
- Steht "Teilnahmebedingungen im Link"/"siehe Bio", setze terms_external=true.
- Verweist der Text auf Bild oder weitere Slides ("siehe Bild"), nenne das in "unclear".
- Preise einzeln in "prize_options" mit Anzahl Gewinner und Wert pro Gewinner (Euro, UVP-Schätzung
  erlaubt, dann value_estimated=true). Darf man im Kommentar einen Preis wählen: participant_chooses_prize=true.
- Kommentar-Vorgaben gehören in tasks[].comment: Wörter, die wörtlich vorkommen müssen
  ("Schreib ADVENT in die Kommentare" -> required_words=["ADVENT"]), Emojis, zu beantwortende Frage,
  Auswahl ("Kommentiere deinen Wunschgewinn" -> choose_from), Anzahl Markierungen im Kommentar.
- Aufgaben außerhalb von Instagram (Facebook, Formular, Newsletter) zusätzlich in "tasks_outside_instagram".
- confidence: 0..1, wie sicher die Auswertung insgesamt ist.
JSON-Schema:
""" + json.dumps(Extraction.model_json_schema(), ensure_ascii=False)


def build_user_prompt(post: Post) -> str:
    return (
        f"Veranstalter: @{post.host}\n"
        f"Veröffentlicht: {post.posted_at.isoformat()}\n"
        f"Caption:\n{post.caption}"
    )


def check_plausibility(post: Post, ex: Extraction) -> Extraction:
    """Ergänzt Warnungen; ändert keine Werte stillschweigend."""
    warnings = list(ex.warnings)
    if ex.deadline is not None:
        deadline = ex.deadline if ex.deadline.tzinfo else ex.deadline.replace(tzinfo=DEFAULT_TZ)
        posted = post.posted_at if post.posted_at.tzinfo else post.posted_at.replace(tzinfo=DEFAULT_TZ)
        if deadline <= posted:
            warnings.append("Enddatum liegt vor der Veröffentlichung")
        elif deadline - posted > MAX_DURATION:
            warnings.append("Laufzeit über 60 Tage – Jahr/Datum prüfen")
        ex = ex.model_copy(update={"deadline": deadline})
    elif ex.is_giveaway:
        warnings.append("Kein Enddatum gefunden")
    if ex.is_giveaway and not ex.tasks:
        warnings.append("Keine Teilnahmeaufgaben erkannt")
    for t in ex.tasks:
        if t.type.value == "follow" and not t.accounts:
            warnings.append("Folgen gefordert, aber kein Account genannt (Veranstalter annehmen?)")
        if t.type.value == "comment" and t.comment is None:
            warnings.append("Kommentar gefordert, aber keine Vorgaben erkannt – Post auf Pflichtwörter prüfen")
    return ex.model_copy(update={"warnings": warnings})


def extract(post: Post, llm: LLM, retries: int = 1, images: list[bytes] | None = None,
            cache: ExtractionCache | None = None) -> Extraction:
    """Bilder werden nur mitgeschickt, wenn der Text darauf verweist; Ergebnisse optional gecacht."""
    if cache and (hit := cache.get(post.post_id)):
        return hit
    imgs = images if images and needs_images(post.caption) else None
    user = build_user_prompt(post)
    last_err: Exception | None = None
    for _ in range(retries + 1):
        raw = llm.complete_json(SYSTEM_PROMPT, user, imgs) if imgs else llm.complete_json(SYSTEM_PROMPT, user)
        try:
            ex = check_plausibility(post, Extraction.model_validate(json.loads(raw)))
            if cache:
                cache.put(post.post_id, ex)
            return ex
        except (json.JSONDecodeError, ValidationError) as err:
            last_err = err
            user = f"{build_user_prompt(post)}\n\nDeine letzte Antwort war ungültig ({err}). Antworte nur mit gültigem JSON."
    raise ValueError(f"Keine gültige Auswertung für {post.post_id}: {last_err}")
