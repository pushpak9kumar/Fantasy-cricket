from src.optimise import LIMITS, leader_bonus, optimise
from src.rates import load_players


def made_up_players():
    return [{"name": p["pool_name"], "team": p["team"], "category": p["category"],
             "mu": 40 + i, "p": 0.3 + (i % 7) / 10, "played_test2": i % 2 == 0}
            for i, p in enumerate(load_players())]


def test_team_obeys_every_rule():
    team = optimise(made_up_players())
    xi, bench = team["xi"], team["bench"]
    assert len(xi) == 11 and len(bench) == 5
    assert not {p["name"] for p in xi} & {p["name"] for p in bench}
    assert not any(p["played_test2"] for p in bench)
    for category, (low, high) in LIMITS.items():
        assert low <= sum(p["category"] == category for p in xi) <= high
    for country in ("England", "South Africa"):
        assert sum(p["team"] == country for p in xi) <= 7
        assert sum(p["team"] == country for p in bench) <= 3
    assert team["captain"] in xi and team["vice"] in xi


def test_higher_points_should_captain():
    a, b = {"p": 0.5, "mu": 120}, {"p": 1.0, "mu": 100}
    assert leader_bonus(a, b) > leader_bonus(b, a)