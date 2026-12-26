import pytest

from src.simulate import percentile, team_points

A, B, C = {"name": "A"}, {"name": "B"}, {"name": "C"}
TEAM = {"xi": [A, B], "bench": [C], "captain": A, "vice": B}
POINTS = {"A": 100, "B": 40}


@pytest.mark.parametrize("playing, expected", [
    ({"A", "B", "C"}, 200 + 60 + 25),
    ({"A"}, 200),
    ({"B"}, 80),
    (set(), 0),
])
def test_captaincy_and_bench(playing, expected):
    assert team_points(TEAM, playing, POINTS) == expected


def test_percentile():
    assert percentile([1, 2, 3, 4, 5], 0.5) == 3
