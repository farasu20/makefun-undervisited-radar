# Undervisited Radar - make.fun bounty entry.
# Reads the snapshot JSON from /input/<id>.in and writes {"ranked": [...]} (max 10 ids) to /output/<id>.out.
# Signals: platform-wide log trend gate, then recent daily-visit level, favorites per visit, rising, sustained, and spike jump.

import json
import math
import os


def game_score(game):
    """Score one game under 25k visits from its last 6 days of visits and its favorites per visit."""
    dv = game["daily_visits"]
    v = game["visits"]
    recent3 = sum(dv[-3:])                # visits of the last 3 days
    prior3 = sum(dv[-6:-3])               # visits of the 3 days before those
    level = recent3 / 3.0
    favr = game["favorites"] / (v if v > 0 else 1)
    rising = 1.0 if dv[-1] >= dv[-2] else 0.0                  # today did not fall below yesterday
    sustained = 1.0 if recent3 >= prior3 else 0.0              # last 3 days did not fall below the 3 before
    jump = math.log(recent3 + 1.0) - math.log(prior3 + 1.0)    # how strongly the last 3 days rose over the 3 before
    return math.log(level + 1.0) + 3.0 * math.log(favr + 0.01) + rising + 2.0 * sustained - jump


def main():
    os.makedirs("/output", exist_ok=True)
    case_id = next(name[:-3] for name in os.listdir("/input") if name.endswith(".in"))
    with open("/input/" + case_id + ".in", encoding="utf-8") as f:
        games = json.load(f)["games"]

    # A. Platform trend gate: least-squares slope of ln(platform-wide daily visits).
    rows = [g["daily_visits"] for g in games if g["visits"] >= 25000]
    plat = [sum(day) for day in zip(*rows)]
    n = len(plat)
    slope = 0.0
    if n >= 2:
        y = [math.log(max(1, p)) for p in plat]
        dbar = (n - 1) / 2.0
        ybar = sum(y) / n
        slope = sum((d - dbar) * (y[d] - ybar) for d in range(n)) / sum((d - dbar) ** 2 for d in range(n))

    if slope < -0.008:
        ranked = []
    else:
        # B. Score every game under 25k visits; rank by score desc, ties by id asc.
        scored = [(-game_score(g), g["id"]) for g in games if g["visits"] < 25000]
        scored.sort()
        ranked = [game_id for _, game_id in scored[:10]]

    with open("/output/" + case_id + ".out", "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": ranked}) + "\n")


if __name__ == "__main__":
    main()
