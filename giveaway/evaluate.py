"""Vergleicht KI-Auswertungen mit dem handgelabelten Testdatensatz."""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .extract import DEFAULT_TZ
from .schema import Extraction, Post

FIELDS = ["is_giveaway", "tasks", "deadline", "deadline_day", "prize_value_eur",
          "number_of_winners", "countries", "terms_external"]


@dataclass
class Report:
    n: int = 0
    correct: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    total: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    review_flagged: int = 0
    errors_caught_by_review: int = 0
    errors_total: int = 0
    mistakes: list[str] = field(default_factory=list)

    def accuracy(self, f: str) -> float | None:
        return self.correct[f] / self.total[f] if self.total[f] else None

    def render(self) -> str:
        lines = [f"Posts: {self.n}", "", "Feld                 Genauigkeit  (n)"]
        for f in FIELDS:
            acc = self.accuracy(f)
            lines.append(f"{f:<20} {'–' if acc is None else f'{acc:6.0%}':>11}  ({self.total[f]})")
        lines += ["",
                  f"Zur Prüfung markiert: {self.review_flagged}/{self.n}",
                  f"Fehlerhafte Posts davon erkannt: {self.errors_caught_by_review}/{self.errors_total}"]
        if self.mistakes:
            lines += ["", "Abweichungen:"] + [f"  - {m}" for m in self.mistakes]
        return "\n".join(lines)


def load_testset(path: Path) -> list[tuple[Post, dict]]:
    items = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("//"):
            continue
        obj = json.loads(line)
        items.append((Post.model_validate(obj["post"]), obj["gold"]))
    return items


def _dt(value: str | None) -> datetime | None:
    if value is None:
        return None
    d = datetime.fromisoformat(value)
    return d if d.tzinfo else d.replace(tzinfo=DEFAULT_TZ)


def compare(gold: dict, ex: Extraction) -> dict[str, bool]:
    """Nur Felder, die im Gold-Label vorkommen, werden bewertet."""
    res: dict[str, bool] = {}
    if "is_giveaway" in gold:
        res["is_giveaway"] = gold["is_giveaway"] == ex.is_giveaway
    if "tasks" in gold:
        res["tasks"] = set(gold["tasks"]) == {t.type.value for t in ex.tasks}
    if "deadline" in gold:
        g, p = _dt(gold["deadline"]), ex.deadline
        res["deadline"] = (g is None and p is None) or (g is not None and p is not None and abs((g - p).total_seconds()) <= 60)
        res["deadline_day"] = (g is None and p is None) or (g is not None and p is not None and g.astimezone(DEFAULT_TZ).date() == p.astimezone(DEFAULT_TZ).date())
    if "prize_value_eur" in gold:
        g, p = gold["prize_value_eur"], ex.prize_value_eur
        res["prize_value_eur"] = (g is None and p is None) or (g is not None and p is not None and abs(g - p) <= 0.1 * g)
    for f in ("number_of_winners", "terms_external"):
        if f in gold:
            res[f] = gold[f] == getattr(ex, f)
    if "countries" in gold:
        res["countries"] = set(gold["countries"]) == set(ex.countries)
    return res


def evaluate(items: list[tuple[Post, Extraction, dict]]) -> Report:
    r = Report()
    for post, ex, gold in items:
        r.n += 1
        res = compare(gold, ex)
        for f, ok in res.items():
            r.total[f] += 1
            r.correct[f] += ok
        wrong = [f for f, ok in res.items() if not ok]
        if ex.needs_review:
            r.review_flagged += 1
        if wrong:
            r.errors_total += 1
            r.errors_caught_by_review += ex.needs_review
            r.mistakes.append(f"{post.post_id}: {', '.join(wrong)}{'' if ex.needs_review else '  (NICHT zur Prüfung markiert!)'}")
    return r
