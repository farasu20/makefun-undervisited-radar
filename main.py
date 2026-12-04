# Undervisited Radar: make.fun bounty entry.
# Reads the snapshot JSON from /input/<id>.in and writes {"ranked": [...]} to /output/<id>.out.
# Signals: recent-vs-early daily visit growth and favorites per visit, gated by the platform trend.
import json
import math
import os

VISITS_CUTOFF = 25000
WINDOW = 4
SLOPE_GATE = -0.008
MAX_RESULTS = 10


def mean(values):
    return sum(values) / len(values) if values else 0.0


def platform_slope(games):
    rows = [g["daily_visits"] for g in games if g["visits"] >= VISITS_CUTOFF]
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
    mid = len(dv) // 2
    early = dv[max(0, mid - WINDOW):mid]
    recent = dv[-WINDOW:]
    growth = (mean(recent) + 1.0) / (mean(early) + 1.0)
    favr = game["favorites"] / (game["visits"] if game["visits"] > 0 else 1)
    return math.log(growth) + 3.0 * math.log(favr + 0.01)


def main():
    in_name = sorted(f for f in os.listdir("/input") if f.endswith(".in"))[0]
    case_id = in_name.removesuffix(".in")
    with open(os.path.join("/input", in_name), encoding="utf-8") as fh:
        games = json.load(fh).get("games") or []

    slope = platform_slope(games)
    if slope < SLOPE_GATE:
        ranked = []
    else:
        scored = []
        for g in games:
            if g["visits"] >= VISITS_CUTOFF:
                continue
            scored.append((-game_score(g), g["id"]))
        scored.sort()
        ranked = [gid for _, gid in scored[:MAX_RESULTS]]

    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", case_id + ".out"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"ranked": ranked}) + "\n")


if __name__ == "__main__":
    main()
