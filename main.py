# Undervisited Radar: rank under-visited games by recent momentum.
# Reads the snapshot JSON from /input/<id>.in and writes {"ranked": [...]} to /output/<id>.out.
# Signals: recent visit level, favorite rate, rising (today >= yesterday), sustained (last 3 days >= the 3 before).
import json
import math
import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"
VISIT_THRESHOLD = 25000


def write_output(case_id, ranked):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": ranked}) + "\n")


def game_score(game):
    dv = game["daily_visits"]
    v = game["visits"]
    level = sum(dv[-3:]) / 3.0
    favr = game["favorites"] / (v if v > 0 else 1)
    rising = 1.0 if dv[-1] >= dv[-2] else 0.0
    sustained = 1.0 if sum(dv[-3:]) >= sum(dv[-6:-3]) else 0.0
    return math.log(level + 1.0) + 3.0 * math.log(favr + 0.01) + rising + 2.0 * sustained


def main():
    names = sorted(name for name in os.listdir(INPUT_DIR) if name.endswith(".in"))
    if not names:
        return
    case_id = names[0][: -len(".in")]

    with open(os.path.join(INPUT_DIR, case_id + ".in"), "r", encoding="utf-8") as f:
        snapshot = json.load(f)
    games = snapshot["games"]

    # A. Platform trend gate: least-squares slope of ln(platform daily visits) over the established games.
    rows = [g["daily_visits"] for g in games if g["visits"] >= VISIT_THRESHOLD]
    plat = [sum(col) for col in zip(*rows)]
    n = len(plat)
    y = [math.log(max(1, p)) for p in plat]
    if n < 2:
        slope = 0.0
    else:
        dbar = (n - 1) / 2
        ybar = sum(y) / n
        slope = sum((d - dbar) * (y[d] - ybar) for d in range(n)) / sum((d - dbar) ** 2 for d in range(n))
    if slope < -0.008:
        write_output(case_id, [])
        return

    # B. Score every eligible game and rank by score descending, ties by id ascending.
    scored = []
    for g in games:
        if g["visits"] >= VISIT_THRESHOLD:
            continue
        scored.append((game_score(g), str(g["id"])))
    scored.sort(key=lambda t: (-t[0], t[1]))
    write_output(case_id, [t[1] for t in scored[:10]])


if __name__ == "__main__":
    main()
