import json
import zipfile

from src.ingest import latest_match, match_points, parse_match


def ball(batter, runs, wicket=None, non_boundary=False):
    delivery = {"batter": batter, "bowler": "Bowler", "non_striker": "Partner",
                "runs": {"batter": runs, "non_boundary": non_boundary}}
    if wicket:
        delivery["wickets"] = [wicket]
    return delivery


# A made-up five-ball innings
MATCH = {
    "info": {"gender": "male", "teams": ["South Africa", "England"],
             "dates": ["2000-01-01"], "venue": "Test ground"},
    "innings": [{"overs": [{"deliveries": [
        ball("A", 4),
        ball("A", 4, non_boundary=True),
        ball("A", 6, {"kind": "caught", "player_out": "A",
                      "fielders": [{"name": "Keeper"}]}),
        ball("B", 0, {"kind": "bowled", "player_out": "B"}),
        ball("C", 0, {"kind": "run out", "player_out": "Partner",
                      "fielders": [{"name": "Thrower"}, {"name": "Keeper"}]}),
    ]}]}],
}


def test_parse_and_score():
    totals = match_points(parse_match(MATCH), {"Bowler": "BOWL"})
    assert totals["A"] == 14 + 4 + 6      # runs, one true four, one six
    assert totals["B"] == -4              # duck
    assert totals["C"] == 0               # 0 not out
    assert totals["Partner"] == -4        # run out without scoring
    assert totals["Bowler"] == 20 + 20 + 8
    assert totals["Keeper"] == 8
    assert totals["Thrower"] == 6


def test_latest_match(tmp_path):
    path = tmp_path / "tests.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("1.json", json.dumps(MATCH))
        archive.writestr("README.txt", "not a match")
    assert latest_match(path)["info"]["venue"] == "Test ground"
