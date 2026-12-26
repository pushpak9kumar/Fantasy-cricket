from datetime import date, timedelta

from src.rates import HALF_LIFE_DAYS, estimate, load_players, weighted


def test_recency_weight():
    cutoff = date(2027, 1, 1)
    old = cutoff - timedelta(days=HALF_LIFE_DAYS)
    n, total = weighted([(old, 100)], cutoff)
    assert n == 0.5
    assert total == 50


def test_debutant_gets_category_average():
    players = [
        {"pool_name": "Old", "cricsheet_name": "Old", "team": "England", "category": "BAT"},
        {"pool_name": "New", "cricsheet_name": "New", "team": "England", "category": "BAT"},
    ]
    history = {"Old": [(date(2027, 1, 1), 60)], "New": []}
    values = {r["player"]: r["estimate"] for r in estimate(players, history, date(2027, 1, 1))}
    assert values == {"Old": 60.0, "New": 60.0}


def test_player_file():
    players = load_players()
    assert len(players) == 30
    assert len({p["cricsheet_name"] for p in players}) == 30
