import json
from pathlib import Path

import pytest

from giveaway.evaluate import evaluate, load_testset
from giveaway.extract import extract
from giveaway.schema import Extraction, Post

TESTSET = Path(__file__).parent.parent / "data/testset/testset.example.jsonl"


class FakeLLM:
    def __init__(self, *answers: str):
        self.answers = list(answers)
        self.calls = 0

    def complete_json(self, system, user):
        self.calls += 1
        return self.answers.pop(0)


POST = Post(post_id="p1", host="shop", posted_at="2026-11-20T10:00:00+01:00", caption="Gewinnspiel ...")


def answer(**kw):
    base = {"is_giveaway": True, "tasks": [{"type": "like"}], "deadline": "2026-11-23T20:00:00+01:00", "confidence": 0.9}
    base.update(kw)
    return json.dumps(base)


def test_valid_answer_passes_without_warnings():
    ex = extract(POST, FakeLLM(answer()))
    assert ex.warnings == [] and not ex.needs_review


def test_retry_on_invalid_json():
    llm = FakeLLM("kein json", answer())
    ex = extract(POST, llm)
    assert llm.calls == 2 and ex.is_giveaway


def test_gives_up_after_retries():
    with pytest.raises(ValueError):
        extract(POST, FakeLLM("x", "y"))


@pytest.mark.parametrize("deadline,warning", [
    ("2026-11-19T10:00:00+01:00", "vor der Veröffentlichung"),
    ("2027-11-23T20:00:00+01:00", "über 60 Tage"),
    (None, "Kein Enddatum"),
])
def test_plausibility_warnings(deadline, warning):
    ex = extract(POST, FakeLLM(answer(deadline=deadline)))
    assert any(warning in w for w in ex.warnings) and ex.needs_review


def test_naive_deadline_gets_berlin_tz():
    ex = extract(POST, FakeLLM(answer(deadline="2026-11-23T20:00:00")))
    assert ex.deadline.utcoffset().total_seconds() == 3600


def test_follow_without_account_warns():
    ex = extract(POST, FakeLLM(answer(tasks=[{"type": "follow"}])))
    assert ex.needs_review


def test_evaluate_example_testset():
    items = load_testset(TESTSET)
    assert len(items) == 3
    results = []
    for post, gold in items:
        g = {k: v for k, v in gold.items() if k != "prize_value_eur"}
        ex = Extraction(confidence=0.9, tasks=[{"type": t} for t in g.pop("tasks", [])], **g)
        results.append((post, ex, gold))
    # Preiswert fehlt bei Beispiel 1 -> genau ein Fehler, nicht markiert
    report = evaluate(results)
    assert report.errors_total == 1
    assert report.accuracy("tasks") == 1.0
    assert "beispiel-1" in report.render()
