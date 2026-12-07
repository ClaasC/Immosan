import json

from giveaway.comment import check_comment, requirements_of, suggest_comment
from giveaway.schema import CommentRequirement, Extraction


class FakeLLM:
    def __init__(self, *c):
        self.c = list(c)

    def complete_json(self, s, u):
        return json.dumps({"comment": self.c.pop(0)})


def test_required_word_case_insensitive_whole_word():
    r = CommentRequirement(required_words=["Advent"])
    assert check_comment("Schönen ADVENT euch!", r) == []
    assert check_comment("Adventskalender ist toll", r)  # Wortteil zählt nicht


def test_tags_and_choice():
    r = CommentRequirement(choose_from=["AirPods 4", "Tickets"], tag_count=2)
    assert len(check_comment("AirPods 4 bitte @anna", r)) == 1
    assert check_comment("AirPods 4 mit @anna @ben", r) == []


def _ex():
    return Extraction(is_giveaway=True, confidence=0.9, prize="AirPods", tasks=[
        {"type": "comment", "comment": {"required_words": ["Advent"], "required_emojis": ["🎄"]}},
        {"type": "tag_friends", "count": 1}])


def test_requirements_merge_tag_count():
    assert requirements_of(_ex()).tag_count == 1


def test_suggest_retries_then_succeeds():
    out = suggest_comment(_ex(), FakeLLM("Toll!", "Frohen Advent 🎄 @anna"), friends=["anna"])
    assert out == "Frohen Advent 🎄 @anna"


def test_suggest_fallback_appends_missing():
    out = suggest_comment(_ex(), FakeLLM("a", "b", "c"), friends=["anna"])
    assert check_comment(out, requirements_of(_ex())) == []
