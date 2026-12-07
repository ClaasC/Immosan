from giveaway.schema import Extraction
from giveaway.scoring import daily_selection, score


def ex(**kw):
    return Extraction(is_giveaway=True, confidence=0.9, tasks=[{"type": "follow"}, {"type": "comment"}], **kw)


def test_choice_recommends_better_ratio():
    e = ex(participant_chooses_prize=True, prize_options=[
        {"name": "AirPods 4", "winners": 2, "value_eur": 149},
        {"name": "Tickets", "winners": 1, "value_eur": 180}])
    s = score(e, comments=1000)
    assert s.option.name == "AirPods 4"


def test_fewer_participants_better():
    e = ex(prize_options=[{"name": "X", "winners": 1, "value_eur": 100}])
    assert score(e, 50).expected_value_eur > score(e, 500).expected_value_eur


def test_daily_selection_respects_limits():
    e = ex(prize_options=[{"name": "X", "winners": 1, "value_eur": 100}])
    scored = [(f"g{i}", score(e, 10 * (i + 1))) for i in range(50)]
    top, today = daily_selection(scored)
    assert len(top) == 30 and len(today) <= 15
    assert sum(s.minutes for _, s in today) <= 15
    assert today[0][0] == "g0"
