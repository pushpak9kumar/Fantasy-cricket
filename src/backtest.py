"""Do our estimates beat simple averages? Uses only information from the past."""
import json
import sys
import zipfile
from datetime import date
from math import inf, sqrt

from src.ingest import match_points, parse_match

TUNE_FROM, TEST_FROM = date(2019, 1, 1), date(2024, 1, 1)


def load_matches(zip_path):
    """[(start, end, {player_id: points}), ...] for men's Tests, oldest first."""
    matches = []
    with zipfile.ZipFile(zip_path) as archive:
        for filename in archive.namelist():
            if not filename.endswith(".json"):
                continue
            match = json.loads(archive.read(filename))
            info = match["info"]
            if info["gender"] != "male":
                continue
            points = match_points(parse_match(match))
            ids = info.get("registry", {}).get("people", {})
            scored = {ids.get(name, name): points.get(name, 0)
                      for names in info["players"].values() for name in names}
            matches.append((date.fromisoformat(info["dates"][0]),
                            date.fromisoformat(info["dates"][-1]), scored))
    return sorted(matches, key=lambda match: match[0])


def shrunk(records, today, prior, half_life, k):
    weights = [0.5 ** ((today - day).days / half_life) for day, _ in records]
    total = sum(w * pts for w, (_, pts) in zip(weights, records))
    return (total + k * prior) / (sum(weights) + k)


def predictions(matches):
    """Yield (day, past_records, prior, actual) without looking ahead."""
    history, waiting = {}, list(matches)
    total = count = 0
    for start, _, scored in matches:
        # learn only from matches that had finished before this one began
        finished = [m for m in waiting if m[1] < start]
        waiting = [m for m in waiting if m[1] >= start]
        for _, end, past in finished:
            for player, pts in past.items():
                history.setdefault(player, []).append((end, pts))
                total += pts
                count += 1
        if start >= TUNE_FROM and count:
            for player, actual in scored.items():
                yield start, list(history.get(player, [])), total / count, actual


def rmse(rows, method):
    errors = [(method(day, past, prior) - actual) ** 2
              for day, past, prior, actual in rows]
    return sqrt(sum(errors) / len(errors))


def mean(records, prior):
    return sum(p for _, p in records) / len(records) if records else prior


if __name__ == "__main__":
    rows = list(predictions(load_matches(sys.argv[1])))
    tune = [r for r in rows if r[0] < TEST_FROM]
    test = [r for r in rows if r[0] >= TEST_FROM]

    grid = [(h, k) for h in (365, 730, 1460, inf) for k in (2, 5, 10, 20)]
    best_h, best_k = min(grid, key=lambda g: rmse(
        tune, lambda d, past, prior: shrunk(past, d, prior, *g)))
    print(f"Best on tuning years: half-life {best_h} days, K {best_k}")

    methods = {
        "Same value for everyone": lambda d, past, prior: prior,
        "Career average": lambda d, past, prior: mean(past, prior),
        "Last 5 matches": lambda d, past, prior: mean(past[-5:], prior),
        "Our estimate": lambda d, past, prior: shrunk(past, d, prior, best_h, best_k),
    }
    print(f"Error on {len(test)} unseen player-matches (lower is better):")
    for name, method in methods.items():
        print(f"  {name:26s}{rmse(test, method):7.2f}")
