"""Choose XI, bench, captain and vice-captain with an integer program."""
import csv

import pulp

LIMITS = {"WK": (1, 4), "BAT": (3, 6), "AR": (1, 4), "BOWL": (3, 6)}


def leader_bonus(captain, vice):
    """Expected extra points from a captain and vice-captain pair."""
    return (captain["p"] * captain["mu"]
            + (1 - 0.5 * captain["p"]) * vice["p"] * vice["mu"])


def optimise(players):
    ids = range(len(players))
    pairs = [(i, j) for i in ids for j in ids if i != j]
    model = pulp.LpProblem("team", pulp.LpMaximize)
    x = pulp.LpVariable.dicts("xi", ids, cat="Binary")
    b = pulp.LpVariable.dicts("bench", ids, cat="Binary")
    z = pulp.LpVariable.dicts("lead", pairs, cat="Binary")

    model += (
        pulp.lpSum(players[i]["p"] * players[i]["mu"] * x[i] for i in ids)
        + pulp.lpSum(leader_bonus(players[i], players[j]) * z[i, j] for i, j in pairs)
        + pulp.lpSum(25 * players[i]["p"] * b[i] for i in ids)
    )

    model += pulp.lpSum(x[i] for i in ids) == 11
    model += pulp.lpSum(b[i] for i in ids) == 5
    model += pulp.lpSum(z[pair] for pair in pairs) == 1

    for i in ids:
        model += x[i] + b[i] <= 1
        if players[i]["played_test2"]:
            model += b[i] == 0
    for i, j in pairs:
        model += z[i, j] <= x[i]
        model += z[i, j] <= x[j]

    for category, (low, high) in LIMITS.items():
        count = pulp.lpSum(x[i] for i in ids if players[i]["category"] == category)
        model += count >= low
        model += count <= high
    for team in {p["team"] for p in players}:
        model += pulp.lpSum(x[i] for i in ids if players[i]["team"] == team) <= 7
        model += pulp.lpSum(b[i] for i in ids if players[i]["team"] == team) <= 3

    model.solve(pulp.PULP_CBC_CMD(msg=False))
    if pulp.LpStatus[model.status] != "Optimal":
        raise RuntimeError("No valid team found")

    captain, vice = next(pair for pair in pairs if z[pair].value() > 0.5)
    return {
        "xi": [players[i] for i in ids if x[i].value() > 0.5],
        "bench": [players[i] for i in ids if b[i].value() > 0.5],
        "captain": players[captain],
        "vice": players[vice],
        "expected": pulp.value(model.objective),
    }


def load_inputs():
    with open("data/manual/availability.csv", newline="", encoding="utf-8-sig") as file:
        chances = {row["player"]: row for row in csv.DictReader(file)}
    with open("data/processed/estimates.csv", newline="", encoding="utf-8") as file:
        return [{"name": r["player"], "team": r["team"], "category": r["category"],
                 "mu": float(r["estimate"]),
                 "p": float(chances[r["player"]]["p_play"]),
                 "played_test2": chances[r["player"]]["played_test2"] == "1"}
                for r in csv.DictReader(file)]


if __name__ == "__main__":
    team = optimise(load_inputs())
    for title in ("xi", "bench"):
        print(f"\n{title.upper()}")
        for p in team[title]:
            print(f"  {p['name']:24s}{p['category']:6s}{p['team']:14s}"
                  f"p={p['p']:.2f}  points={p['mu']:.1f}")
    print(f"\nCaptain: {team['captain']['name']}")
    print(f"Vice-captain: {team['vice']['name']}")
    print(f"Expected total: {team['expected']:.0f}")