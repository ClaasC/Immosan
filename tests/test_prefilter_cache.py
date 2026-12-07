import json

from giveaway.cache import ExtractionCache
from giveaway.extract import extract
from giveaway.prefilter import is_candidate, needs_images
from giveaway.schema import Post


def test_prefilter():
    assert is_candidate("🎄 GEWINNSPIEL 🎄 Folgt uns und liked den Beitrag")
    assert not is_candidate("Neue Winterkollektion, 20 % mit Code WINTER20")
    assert not is_candidate("Wir haben einen Preis gewonnen!")  # keine Teilnahmeaufgabe


def test_needs_images():
    assert needs_images("Gewinnspiel! Bedingungen siehe Bild ➡️ und folgen")
    assert not needs_images("Gewinnspiel: Folgt uns, liked den Beitrag und markiert zwei Freunde. Ende 12.12.")


class CountingLLM:
    calls = 0

    def complete_json(self, s, u, images=None):
        self.calls += 1
        return json.dumps({"is_giveaway": True, "tasks": [{"type": "like"}],
                           "deadline": "2026-12-20T20:00:00+01:00", "confidence": 0.9})


def test_cache_avoids_second_call(tmp_path):
    post = Post(post_id="x/1", host="h", posted_at="2026-12-06T12:00:00+01:00", caption="Gewinnspiel, like")
    llm, cache = CountingLLM(), ExtractionCache(tmp_path)
    extract(post, llm, cache=cache)
    extract(post, llm, cache=cache)
    assert llm.calls == 1
