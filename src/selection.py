"""Starting chances of playing, measured from past Test lineups."""
import csv
import json
import sys
import zipfile
from pathlib import Path

from src.rates import load_players

RULED_OUT = {"Lungi Ngidi"}
OUTPUT = Path("data/manual/availability.csv")


def load_lineups(zip_path):
    """{team: [(date, set_of_names), ...]} for men's Tests, oldest first."""
    lineups = {}
    with zipfile.ZipFile(zip_path) as archive:
        for filename in archive.namelist():
            if not filename.endswith(".json"):
                continue
            info = json.loads(archive.read(filename))["info"]
            if info["gender"] != "male" or info["dates"][0] < "2015":
                continue
            for team, names in info["players"].items():
                lineups.setdefault(team, []).append((info["dates"][0], set(names)))
    for matches in lineups.values():
        matches.sort(key=lambda item: item[0])
    return lineups


def base_rates(lineups):
    """Chance of playing next Test: (if in the last XI, if only in the two before)."""
    stay = [0, 0]      # [played again, total]
    come_in = [0, 0]
    for matches in lineups.values():
        for i in range(3, len(matches)):
            now = matches[i][1]
            last = matches[i - 1][1]
            recent = matches[i - 2][1] | matches[i - 3][1]
            for name in last:
                stay[0] += name in now
                stay[1] += 1
            for name in recent - last:
                come_in[0] += name in now
                come_in[1] += 1
    return stay[0] / stay[1], come_in[0] / come_in[1]


if __name__ == "__main__":
    if OUTPUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUTPUT} already exists. Use --force to overwrite your edits.")

    lineups = load_lineups(sys.argv[1])
    stay, come_in = base_rates(lineups)
    print(f"Kept after playing: {stay:.2f}   Brought in: {come_in:.2f}")

    with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["player", "p_play", "played_test2", "note"])
        for p in load_players():
            day, last_xi = lineups[p["team"]][-1]
            played = p["cricsheet_name"] in last_xi
            chance = stay if played else come_in
            note = f"base rate from XI of {day}"
            if p["pool_name"] in RULED_OUT:
                chance, note = 0.0, "ruled out of series"
            writer.writerow([p["pool_name"], round(chance, 2), int(played), note])
    print(f"Saved {OUTPUT}")