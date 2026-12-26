"""Monte Carlo: how much could the chosen team score?"""
import random
import sys
from datetime import date

from src.optimise import load_inputs, optimise
from src.rates import HALF_LIFE_DAYS, K, all_scores, load_history, load_players

RUNS = 20000


def build_samplers(players, history, cutoff):
    """For each player: own past scores, their weights, and a category pool."""
    own, pools = {}, {}
    for p in players:
        records = history[p["cricsheet_name"]]
        scores = [points for _, points in records]
        weights = [0.5 ** ((cutoff - day).days / HALF_LIFE_DAYS) for day, _ in records]
        own[p["pool_name"]] = (scores, weights, p["category"])
        pool = pools.setdefault(p["category"], ([], []))
        pool[0].extend(scores)
        pool[1].extend(weights)
    return own, pools


def draw(name, own, pools, rng):
    """One possible match score for a player who plays."""
    scores, weights, category = own[name]
    n = sum(weights)
    if rng.random() >= n / (n + K):          # little history: use the category
        scores, weights = pools[category]
    return rng.choices(scores, weights)[0]


def team_points(team, playing, points):
    """Total for one simulated match, using Polygon's captaincy rules."""
    total = sum(points[p["name"]] for p in team["xi"] if p["name"] in playing)
    captain, vice = team["captain"]["name"], team["vice"]["name"]
    if captain in playing:
        total += points[captain]             # 2x in total
        if vice in playing:
            total += 0.5 * points[vice]      # 1.5x in total
    elif vice in playing:
        total += points[vice]                # vice-captain is promoted to 2x
    total += sum(25 for p in team["bench"] if p["name"] in playing)
    return total


def simulate(team, own, pools, runs=RUNS, seed=1):
    rng = random.Random(seed)
    everyone = team["xi"] + team["bench"]
    totals = []
    for _ in range(runs):
        playing = {p["name"] for p in everyone if rng.random() < p["p"]}
        points = {p["name"]: draw(p["name"], own, pools, rng) for p in team["xi"]}
        totals.append(team_points(team, playing, points))
    return sorted(totals)


def percentile(ordered, share):
    return ordered[int(share * (len(ordered) - 1))]


if __name__ == "__main__":
    cutoff = date.fromisoformat(sys.argv[2])
    players = load_players()
    own, pools = build_samplers(players, load_history(sys.argv[1], players, cutoff), cutoff)
    scores = all_scores(sys.argv[1], cutoff)
    pools = {c: (scores, [1] * len(scores)) for c in pools}
    team = optimise(load_inputs())

    totals = simulate(team, own, pools)
    print(f"Team total: mean {sum(totals) / len(totals):.0f}, "
          f"10% {percentile(totals, 0.1):.0f}, median {percentile(totals, 0.5):.0f}, "
          f"90% {percentile(totals, 0.9):.0f}")

    print(f"\n{'XI player (if he plays)':24s}{'low':>6s}{'mid':>6s}{'high':>6s}{'<25':>6s}{'100+':>6s}")
    rng = random.Random(2)
    for p in team["xi"]:
        s = sorted(draw(p["name"], own, pools, rng) for _ in range(RUNS))
        print(f"{p['name']:24s}{percentile(s, 0.1):6.0f}{percentile(s, 0.5):6.0f}"
              f"{percentile(s, 0.9):6.0f}{sum(v < 25 for v in s) / RUNS:6.0%}"
              f"{sum(v >= 100 for v in s) / RUNS:6.0%}")
