"""Gewinnchance, Erwartungswert und Tagesauswahl (Vorgriff auf Meilenstein 2/3)."""
from __future__ import annotations

from dataclasses import dataclass

from .schema import Extraction, PrizeOption

MINUTES_PER_TASK = {"follow": 0.2, "like": 0.1, "comment": 0.4, "tag_friends": 0.3,
                    "story_share": 0.5, "save": 0.1, "answer_question": 0.5,
                    "external_link": 2.0, "other": 1.0}


@dataclass
class Score:
    option: PrizeOption | None      # empfohlener Preis (bei Wahlmöglichkeit)
    chance: float                   # geschätzte Gewinnwahrscheinlichkeit
    expected_value_eur: float
    minutes: float

    @property
    def value_per_minute(self) -> float:
        return self.expected_value_eur / self.minutes if self.minutes else 0.0


def estimate_participants(comments: int, multiple_entries_allowed: bool | None, growth_factor: float = 1.0) -> float:
    """Kommentare -> Teilnehmer. Bei erlaubter Mehrfachteilnahme grob halbieren; growth_factor = Hochrechnung bis Ende."""
    people = comments * (0.5 if multiple_entries_allowed else 0.9)
    return max(1.0, people * growth_factor)


def minutes_for(ex: Extraction) -> float:
    return 0.3 + sum(MINUTES_PER_TASK.get(t.type.value, 1.0) for t in ex.tasks) + 1.0 * len(ex.tasks_outside_instagram)


def score(ex: Extraction, comments: int, growth_factor: float = 1.0) -> Score:
    participants = estimate_participants(comments, ex.multiple_entries_allowed, growth_factor)
    options = ex.prize_options or [PrizeOption(name=ex.prize or "?", winners=ex.number_of_winners, value_eur=ex.prize_value_eur)]
    n_opt = len(options) if ex.participant_chooses_prize else 1

    def ev(o: PrizeOption) -> tuple[float, float]:
        # Bei Wahl verteilen sich Teilnehmer grob gleichmäßig auf die Optionen.
        chance = min(1.0, (o.winners or 1) / (participants / n_opt))
        return chance, chance * (o.value_eur or 0)

    if ex.participant_chooses_prize:
        best = max(options, key=lambda o: ev(o)[1])
        chance, value = ev(best)
        return Score(best, chance, value, minutes_for(ex))
    chance = min(1.0, sum(o.winners or 1 for o in options) / participants)
    value = sum(ev(o)[1] for o in options) / max(1, len(options)) if len(options) > 1 else ev(options[0])[1]
    return Score(None, chance, value, minutes_for(ex))


def daily_selection(scored: list[tuple[str, Score]], shortlist: int = 30, budget_minutes: float = 15, max_entries: int = 15):
    """Alle Kandidaten -> Top-30 nach Erwartungswert -> so viele wie in 15 Min / max. 15 passen."""
    top = sorted(scored, key=lambda x: x[1].value_per_minute, reverse=True)[:shortlist]
    today, used = [], 0.0
    for gid, s in top:
        if len(today) >= max_entries:
            break
        if used + s.minutes <= budget_minutes:
            today.append((gid, s)); used += s.minutes
    return top, today
