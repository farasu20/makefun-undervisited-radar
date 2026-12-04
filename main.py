# Undervisited Radar: make.fun bounty entry (ranks under-visited games worth a look).
# Reads the snapshot JSON from /input/<id>.in and writes {"ranked": [...]} to /output/<id>.out.
# Signals: recent daily-visit level, favorites per visit, and day-over-day rising, gated by platform trend.
import json
import math
import os


def platform_slope(games):
    rows = [g["daily_visits"] for g in games if g["visits"] >= 25000]
    plat = [sum(day) for day in zip(*rows)]
    n = len(plat)
    if n < 2:
        return 0.0
    y = [math.log(max(1, p)) for p in plat]
    dbar = (n - 1) / 2
    ybar = sum(y) / n
    num = sum((d - dbar) * (y[d] - ybar) for d in range(n))
    den = sum((d - dbar) ** 2 for d in range(n))
    return num / den


def game_score(game):
    dv = game["daily_visits"]
    v = game["visits"]
    level = sum(dv[-3:]) / 3.0
    favr = game["favorites"] / (v if v > 0 else 1)
    rising = 1.0 if dv[-1] >= dv[-2] else 0.0
    return math.log(level + 1.0) + 3.0 * math.log(favr + 0.01) + rising


def main():
    in_name = sorted(f for f in os.listdir("/input") if f.endswith(".in"))[0]
    case_id = in_name.removesuffix(".in")
    with open(os.path.join("/input", in_name), encoding="utf-8") as fh:
        games = json.load(fh)["games"]

    if platform_slope(games) < -0.008:
        ranked = []
    else:
        scored = [(game_score(g), g["id"]) for g in games if g["visits"] < 25000]
        scored.sort(key=lambda t: (-t[0], t[1]))
        ranked = [gid for _, gid in scored[:10]]

    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", case_id + ".out"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": ranked}) + "\n")


if __name__ == "__main__":
    main()
