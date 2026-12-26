"""First estimate of points per match for every player in the pool."""
import csv
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

from src.backtest import load_matches

from src.ingest import match_points, parse_match

HALF_LIFE_DAYS = 1460  # placeholder: a 2-year-old match counts half
K = 10                 # placeholder: prior is worth 10 matches


def load_players(path="data/manual/players.csv"):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_history(zip_path, players, cutoff):
    """{cricsheet_name: [(date, points), ...]} from men's Tests before cutoff."""
    history = {p["cricsheet_name"]: [] for p in players}
    categories = {p["cricsheet_name"]: p["category"] for p in players}
    teams = {p["cricsheet_name"]: p["team"] for p in players}

    with zipfile.ZipFile(zip_path) as archive:
        for filename in archive.namelist():
            if not filename.endswith(".json"):
                continue
            match = json.loads(archive.read(filename))
            info = match["info"]
            day = date.fromisoformat(info["dates"][0])
            if info["gender"] != "male" or day >= cutoff:
                continue
            picked = [name
                      for team, names in info["players"].items()
                      for name in names
                      if teams.get(name) == team]
            if not picked:
                continue
            points = match_points(parse_match(match), categories)
            for name in picked:
                history[name].append((day, points.get(name, 0)))
    return history

def all_scores(zip_path, cutoff):
    """Every player's points in every men's Test finished before cutoff."""
    return [points for _, end, scored in load_matches(zip_path) if end < cutoff
            for points in scored.values()]

def weighted(records, cutoff):
    """Return (effective number of matches, recency-weighted total)."""
    weights = [0.5 ** ((cutoff - day).days / HALF_LIFE_DAYS) for day, _ in records]
    total = sum(w * points for w, (_, points) in zip(weights, records))
    return sum(weights), total


def estimate(players, history, cutoff, prior=None):
    sums = {}
    for p in players:
        n, total = weighted(history[p["cricsheet_name"]], cutoff)
        group = sums.setdefault(p["category"], [0.0, 0.0])
        group[0] += n
        group[1] += total
    priors = {c: (t / n if n else 0.0) for c, (n, t) in sums.items()}

    if prior is not None:
        priors = {c: prior for c in priors}

    rows = []
    for p in players:
        records = history[p["cricsheet_name"]]
        n, total = weighted(records, cutoff)
        value = (total + K * priors[p["category"]]) / (n + K)
        rows.append({"player": p["pool_name"], "team": p["team"],
                     "category": p["category"], "matches": len(records),
                     "estimate": round(value, 1)})
    return sorted(rows, key=lambda row: -row["estimate"])


if __name__ == "__main__":
    cutoff = date.fromisoformat(sys.argv[2])
    players = load_players()
    scores = all_scores(sys.argv[1], cutoff)
    prior = sum(scores) / len(scores)
    print(f"Prior for little-known players: {prior:.1f}")
    rows = estimate(players, load_history(sys.argv[1], players, cutoff), cutoff, prior)

    for row in rows:
        print(f"{row['player']:24s}{row['category']:6s}"
              f"{row['matches']:4d}{row['estimate']:8.1f}")

    output = Path("data/processed/estimates.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
