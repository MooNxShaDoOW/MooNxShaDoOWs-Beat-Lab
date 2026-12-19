"""Teaches the team YOUR ears (MooNxShaDoOW 16 Dec).

Reads the latest benchmark run and the MY_SCORES.txt you filled in (your score 1-10 per file), then measures how well
each judge agrees with you - every team member, Head of Quality, the critic - and gives each team member a weight
by how well they predict your scores. From then on the TEAM VERDICT is the weighted average (members who hear like you
count more). Saved in logs/calibration.json; the studio loads it at start. Run it again after every benchmark you rate:
it uses ALL your ratings so far (logs/benchmark/my_scores.jsonl), so it gets steadier over time.
"""
import json
import os
import re
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or a.std() < 1e-6 or b.std() < 1e-6:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def main():
    import studio_paths as P
    bdir = os.path.join(P.LOG_DIR, "benchmark")
    try:
        run_p, out_dir = [l.strip() for l in open(os.path.join(bdir, "latest.txt"), encoding="utf-8")][:2]
        run = json.load(open(run_p, encoding="utf-8"))
    except Exception:
        print("No benchmark run found - double-click run_benchmark.bat first.")
        return 1
    mine = {}
    try:
        for line in open(os.path.join(out_dir, "MY_SCORES.txt"), encoding="utf-8"):
            m = re.match(r"\s*(.+?\.mp3)\s*=\s*(\d+(?:\.\d+)?)\s*$", line)
            if m:
                mine[m.group(1)] = max(1.0, min(10.0, float(m.group(2))))
    except Exception:
        pass
    if not mine:
        print("MY_SCORES.txt has no scores yet. Open it (in the benchmark folder on your Desktop), write a score after each '=', save, run again.")
        print("  ", os.path.join(out_dir, "MY_SCORES.txt"))
        return 1
    # keep every rating ever given (the calibration grows with each rated benchmark)
    allp = os.path.join(bdir, "my_scores.jsonl")
    seen = set()
    if os.path.exists(allp):
        for l in open(allp, encoding="utf-8"):
            try:
                seen.add(json.loads(l)["file"])
            except Exception:
                pass
    with open(allp, "a", encoding="utf-8") as fh:
        for it in run["items"]:
            f = os.path.basename(it.get("file") or "")
            if f in mine and f not in seen:
                fh.write(json.dumps({"file": f, "mine": mine[f], "team": it.get("team"), "hoq": it.get("hoq"),
                                     "critic": it.get("critic"), "roles": it.get("roles") or {}, "kind": it.get("kind")}) + "\n")
    rows = [json.loads(l) for l in open(allp, encoding="utf-8") if l.strip()]
    y = [r["mine"] for r in rows]
    print(f"Your ratings so far: {len(rows)} tracks (average {np.mean(y):.1f}/10)\n")
    print("HOW WELL EACH JUDGE AGREES WITH YOUR EARS (1.0 = perfectly, 0 = not at all, below 0 = the opposite)")
    rep = {}
    for k, lab in (("team", "Team verdict"), ("hoq", "Head of Quality"), ("critic", "Critic")):
        pairs = [(r[k], r["mine"]) for r in rows if isinstance(r.get(k), (int, float))]
        c = corr([a for a, _ in pairs], [b for _, b in pairs]) if pairs else None
        rep[k] = c
        print(f"  {lab:18s} {'-' if c is None else f'{c:+.2f}'}")
    roles = sorted({k for r in rows for k in (r.get("roles") or {})})
    weights, rc = {}, {}
    for role in roles:
        pairs = [(r["roles"][role], r["mine"]) for r in rows if role in (r.get("roles") or {})]
        c = corr([a for a, _ in pairs], [b for _, b in pairs])
        rc[role] = c
        # weight: how well this member predicts you, shrunk toward equal while there are few ratings
        trust = min(1.0, len(pairs) / 30.0)
        w = (1 - trust) * 1.0 + trust * max(0.0, (c or 0.0)) * 2.0
        weights[role] = round(max(0.15, w), 2)
        print(f"  {role:18s} {'-' if c is None else f'{c:+.2f}'}   -> weight {weights[role]}")
    cal = {"time": time.strftime("%Y-%m-%d %H:%M"), "ratings": len(rows), "role_weights": weights,
           "agreement": {"judges": rep, "roles": rc}}
    with open(os.path.join(P.LOG_DIR, "calibration.json"), "w", encoding="utf-8") as fh:
        json.dump(cal, fh, indent=1)
    print("\nSaved. From the next beat on, the team verdict weighs each member by how well they hear like you.")
    if len(rows) < 15:
        print(f"(Only {len(rows)} ratings yet - the weights stay close to equal until there are ~30.)")
    print("Restart ai-music-studio in Bionic to load it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
