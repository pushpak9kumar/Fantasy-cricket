
"""Read one Cricsheet Test match and score every player."""
import json
import sys
import zipfile
from collections import defaultdict

from src.scoring import batting_points, bowling_points, fielding_points

BOWLER_KINDS = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
BONUS_KINDS = {"bowled", "lbw", "hit wicket"}
NOT_DISMISSALS = {"retired hurt", "retired not out"}


def empty_stats():
    return {"batted": False, "runs": 0, "fours": 0, "sixes": 0, "dismissed": False,
            "wickets": 0, "bowled_lbw": 0, "catches": 0, "stumpings": 0,
            "direct": 0, "assisted": 0}


def parse_match(match):
    """Return {(innings_number, player_name): stats}."""
    stats = defaultdict(empty_stats)

    for number, innings in enumerate(match["innings"], start=1):
        for over in innings.get("overs", []):
            for ball in over["deliveries"]:
                batter, bowler = ball["batter"], ball["bowler"]
                stats[number, batter]["batted"] = True
                stats[number, ball["non_striker"]]["batted"] = True

                runs = ball["runs"]["batter"]
                stats[number, batter]["runs"] += runs
                if not ball["runs"].get("non_boundary", False):
                    if runs == 4:
                        stats[number, batter]["fours"] += 1
                    elif runs == 6:
                        stats[number, batter]["sixes"] += 1

                for wicket in ball.get("wickets", []):
                    add_wicket(stats, number, bowler, wicket)
    return stats


def add_wicket(stats, number, bowler, wicket):
    kind = wicket["kind"]
    if kind not in NOT_DISMISSALS:
        stats[number, wicket["player_out"]]["dismissed"] = True
    if kind in BOWLER_KINDS:
        stats[number, bowler]["wickets"] += 1
    if kind in BONUS_KINDS:
        stats[number, bowler]["bowled_lbw"] += 1
    if kind == "caught and bowled":
        stats[number, bowler]["catches"] += 1

    fielders = wicket.get("fielders", [])
    if not fielders or fielders[0].get("substitute") or "name" not in fielders[0]:
        return
    first = stats[number, fielders[0]["name"]]
    if kind == "caught":
        first["catches"] += 1
    elif kind == "stumped":
        first["stumpings"] += 1
    elif kind == "run out":
        first["direct" if len(fielders) == 1 else "assisted"] += 1


def match_points(stats, categories=None):
    """Total points per player. Unknown categories are assumed to be BAT."""
    categories = categories or {}
    totals = defaultdict(int)
    for (_, name), s in stats.items():
        category = categories.get(name, "BAT")
        points = bowling_points(s["wickets"], s["bowled_lbw"])
        points += fielding_points(s["catches"], s["stumpings"], s["direct"], s["assisted"])
        if s["batted"]:
            points += batting_points(category, s["runs"], s["fours"],
                                     s["sixes"], s["dismissed"])
        totals[name] += points
    return dict(totals)


def latest_match(zip_path, teams=("South Africa", "England")):
    """Most recent men's Test between the two teams inside the zip."""
    best = None
    with zipfile.ZipFile(zip_path) as archive:
        for filename in archive.namelist():
            if not filename.endswith(".json"):
                continue
            match = json.loads(archive.read(filename))
            info = match["info"]
            if info["gender"] != "male" or set(info["teams"]) != set(teams):
                continue
            if best is None or info["dates"][0] > best["info"]["dates"][0]:
                best = match
    return best


if __name__ == "__main__":
    match = latest_match(sys.argv[1])
    if match is None:
        sys.exit("No matching Test found in this zip")
    print(match["info"]["venue"], match["info"]["dates"][0])
    totals = match_points(parse_match(match))
    for name, points in sorted(totals.items(), key=lambda item: -item[1]):
        print(f"{name:25s}{points:5d}")