from datetime import date

from src.backtest import predictions, shrunk


def test_no_future_information():
    matches = [(date(2020, 1, 1), date(2020, 1, 5), {"A": 10}),
               (date(2020, 2, 1), date(2020, 2, 5), {"A": 90})]
    rows = list(predictions(matches))
    assert len(rows) == 1                 # nothing is known before match 1
    _, past, prior, actual = rows[0]
    assert past == [(date(2020, 1, 5), 10)]
    assert prior == 10 and actual == 90


def test_shrinkage_with_no_history():
    assert shrunk([], date(2020, 1, 1), 50, 730, 5) == 50
