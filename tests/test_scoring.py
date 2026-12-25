import pytest

from src.scoring import batting_points, bowling_points, fielding_points


def test_century_with_boundaries():
    # 100 runs + 48 (12 fours) + 6 (1 six) + 16 milestone
    assert batting_points("BAT", 100, 12, 1, True) == 170


@pytest.mark.parametrize("runs, expected", [
    (24, 24), (25, 29), (50, 58), (75, 87),
    (100, 116), (125, 145), (149, 169), (150, 174),
])
def test_milestone_edges(runs, expected):
    assert batting_points("BAT", runs, 0, 0, True) == expected


def test_duck_rules():
    assert batting_points("BAT", 0, 0, 0, True) == -4
    assert batting_points("BOWL", 0, 0, 0, True) == 0
    assert batting_points("AR", 0, 0, 0, False) == 0   # 0 not out


@pytest.mark.parametrize("wickets, expected", [
    (0, 0), (3, 60), (4, 84), (5, 108), (6, 132), (7, 152),
])
def test_haul_bonus(wickets, expected):
    assert bowling_points(wickets, 0) == expected


def test_five_wickets_two_bowled():
    assert bowling_points(5, 2) == 124


def test_fielding():
    assert fielding_points(1, 1, 1, 1) == 38


def test_impossible_data_is_rejected():
    with pytest.raises(ValueError):
        batting_points("BAT", 3, 1, 0, True)
    with pytest.raises(ValueError):
        bowling_points(1, 2)
    with pytest.raises(ValueError):
        batting_points("BATTER", 10, 0, 0, True)
