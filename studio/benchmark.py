"""The studio's BENCHMARK (MooNxShaDoOW 16 Dec: 'build it').

Makes the same fixed set of beats + remixes every run (fixed seeds, so runs compare like for like), collects what
every judge said and what can be measured, and writes a scorecard that compares this run with the last one:
  logs/benchmark/run_<time>.json         everything, per item
  logs/benchmark/history.jsonl           one summary line per run (the trend)
  Desktop/beats/benchmark/<time>/        the audio + SCORECARD.txt + MY_SCORES.txt (rate with your ears -> calibrate)

Usage: run_benchmark.bat (full, ~35-45 min) or run_benchmark.bat quick (~10 min).
Close Bionic (or switch ai-music-studio off) while it runs - both would use the same studio files.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

MOON = "https://youtu.be/-xoa8kLfXsg"
STILL_DRE = "https://www.youtube.com/watch?v=_CL6n0FJZpk"
FULL = [
    ("beat", "make a trap beat"), ("beat", "make a drill beat"), ("beat", "make a phonk beat"),
    ("beat", "make a rage beat"), ("beat", "make a plugg beat"), ("beat", "make a g-funk beat"),
    ("beat", "make a boom bap beat"), ("beat", "make a lo-fi beat"), ("beat", "make an r&b beat"),
    ("2B", f"remix {MOON} g-funk"), ("2B", f"remix {MOON} boom bap"), ("2B", f"remix {MOON} phonk"),
    ("2A", f"swap the instruments of {MOON} with piano and strings"),
    ("2B", f"remix {STILL_DRE} trap"),
]
QUICK = [FULL[0], FULL[6], FULL[9], FULL[12]]


def _num(rx, text, cast=float):
    m = re.search(rx, text or "", re.M)
    try:
        return cast(m.group(1)) if m else None
    except Exception:
        return None


def _decode(path, ffmpeg):
    try:
        raw = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32)
    except Exception:
        return None


def measure(path, ffmpeg):
    """What the ear-free measurements say: sharp highs, drum punch (crest), loudness movement."""
    x = _decode(path, ffmpeg)
    if x is None or len(x) < 22050 * 10:
        return {}
    sr = 22050
    F = np.abs(np.fft.rfft(x[: sr * 90])) ** 2
    f = np.fft.rfftfreq(min(len(x), sr * 90), 1 / sr)
    w = int(0.1 * sr)
    env = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")) + 1e-9
    seg = [20 * np.log10(np.sqrt(np.mean(x[i:i + 10 * sr] ** 2)) + 1e-9) for i in range(0, len(x) - 10 * sr, 10 * sr)]
    return {"highs_pct": round(float(F[f > 4000].sum() / F.sum() * 100), 1),
            "crest_db": round(float(20 * np.log10(np.percentile(np.abs(x), 99.9) / np.percentile(env, 90))), 1),
            "movement_db": round(float(np.percentile(seg, 90) - np.percentile(seg, 10)), 1) if len(seg) > 3 else None}


def read_report(S, mp3):
    """Every judge's verdict from the session report the studio wrote for this file."""
    name = os.path.splitext(os.path.basename(mp3))[0]
    p = os.path.join(S.LOG_DIR, "sessions", name + ".txt")
    try:
        t = open(p, encoding="utf-8").read()
    except Exception:
        return {"report": None}
    roles = {}
    for m in re.finditer(r"(?m)^\s{2,3}([A-Za-z&/ ]+?) (\d+)/10(?: - |:)", t):
        roles.setdefault(m.group(1).strip(), int(m.group(2)))
    spec = re.findall(r"(?m)^\s+(OK|MISSED)\s+Instrument Specialist: (.+?) heard in (\d+)%", t)
    checks = re.findall(r"(?:^|; )(OK|FIX|MISSED) (genre DNA - [^;]+|no dead air|rich: [^;]+)", t)
    return {
        "report": p,
        "team": _num(r"TEAM VERDICT ([\d.]+)/10", t),
        "hoq": _num(r"Head of Quality: ([\d.]+)/10", t),
        "critic_verdict": (re.search(r"CRITIQUE (\w+) \(", t) or [None, None])[1] if re.search(r"CRITIQUE (\w+) \(", t) else None,
        "critic": _num(r"CRITIQUE \w+ \((\d+)/10\)", t),
        "roles": roles,
        "instruments_heard": {n.strip(): int(pc) for _, n, pc in spec},
        "dna_fails": [c for ok, c in checks if ok != "OK"],
        "lock": _num(r"lock ([\d.]+) vs", t),
        "same_song": _num(r"follow the original chords/melody ([\d.]+)", t),
        "arranger": _num(r"quiet and loud parts \(match ([\d.]+)", t),
        "lufs": _num(r"loudness (-?[\d.]+) LUFS", t),
        "true_peak": _num(r"(-?[\d.]+) dBTP", t),
    }


def summary(items):
    ok = [i for i in items if i.get("file")]
    def avg(k, src=None):
        v = [(i.get(src) or {}).get(k) if src else i.get(k) for i in ok]
        v = [x for x in v if isinstance(x, (int, float))]
        return round(float(np.mean(v)), 2) if v else None
    gaps = [abs(i["team"] - i["hoq"]) for i in ok if isinstance(i.get("team"), (int, float)) and isinstance(i.get("hoq"), (int, float))]
    return {"made": len(ok), "of": len(items), "team": avg("team"), "hoq": avg("hoq"), "critic": avg("critic"),
            "judge_gap_team_vs_hoq": round(float(np.mean(gaps)), 2) if gaps else None,
            "highs_pct": avg("highs_pct", "measured"), "crest_db": avg("crest_db", "measured"),
            "movement_db": avg("movement_db", "measured"), "minutes": round(sum(i.get("seconds", 0) for i in items) / 60, 1),
            "dna_fails": sum(len(i.get("dna_fails") or []) for i in ok)}


def scorecard(run, prev):
    s, L = run["summary"], []
    L.append(f"STUDIO BENCHMARK - {run['time']}  ({run['kind']}, {s['made']}/{s['of']} made, {s['minutes']} min)")
    L.append("")
    def d(k):
        if not prev or prev.get(k) is None or s.get(k) is None:
            return ""
        x = s[k] - prev[k]
        return f"  ({'+' if x >= 0 else ''}{x:.2f} vs last run)"
    L.append("AVERAGES (higher is better unless noted)")
    for k, lab in (("team", "team rating /10"), ("hoq", "Head of Quality /10"), ("critic", "critic /10"),
                   ("judge_gap_team_vs_hoq", "judges disagree by (lower = better)"), ("highs_pct", "sharp highs % (lower; releases ~3-6)"),
                   ("crest_db", "drum punch / crest dB"), ("movement_db", "energy movement dB (releases ~4-8)"),
                   ("dna_fails", "genre DNA checks failed (lower)")):
        L.append(f"  {lab:40s} {s.get(k)}{d(k)}")
    L.append("")
    L.append("PER ITEM")
    for n, i in enumerate(run["items"], 1):
        if not i.get("file"):
            L.append(f"  {n:2d}. {i['request'][:60]:60s} FAILED: {i.get('error', '')[:80]}")
            continue
        m = i.get("measured") or {}
        miss = [f"{k} {v}%" for k, v in (i.get("instruments_heard") or {}).items() if v < 60]
        L.append(f"  {n:2d}. {os.path.basename(i['file'])}")
        L.append(f"      team {i.get('team')}  HoQ {i.get('hoq')}  critic {i.get('critic')} ({i.get('critic_verdict')})  | "
                 f"highs {m.get('highs_pct')}%  crest {m.get('crest_db')} dB  movement {m.get('movement_db')} dB"
                 + (f"  | lock {i['lock']}" if i.get("lock") is not None else "")
                 + (f"  same-song {i['same_song']}" if i.get("same_song") is not None else ""))
        if miss or i.get("dna_fails"):
            L.append("      " + "; ".join(([f"specialist barely hears: {', '.join(miss)}"] if miss else [])
                                          + ([f"DNA: {', '.join(i['dna_fails'])}"] if i.get("dna_fails") else [])))
    return "\n".join(L) + "\n"


def finish(folder=None):
    """'finish': build the scorecard from tracks ALREADY in a benchmark folder (e.g. the window was closed before the
    end) - reads each track's session report and measures it; makes nothing new. Keeps an existing MY_SCORES.txt."""
    import types
    import studio_paths as P
    S = types.SimpleNamespace(LOG_DIR=P.LOG_DIR, FFMPEG=P.FFMPEG, BEATS_DIR=P.BEATS_DIR)
    root = os.path.join(S.BEATS_DIR, "benchmark")
    if not folder:
        subs = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)))
        if not subs:
            print("No benchmark folder found.")
            return 1
        folder = os.path.join(root, subs[-1])
    stamp = os.path.basename(folder.rstrip("\\/"))
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(".mp3") and re.match(r"\d\d_", f))
    items = []
    for f in files:
        n = int(f[:2])
        kind, req = FULL[n - 1] if 1 <= n <= len(FULL) else ("?", f)
        it = {"kind": kind, "request": req, "file": os.path.join(folder, f), "seconds": 0}
        it.update(read_report(S, f[3:]))
        it["measured"] = measure(it["file"], S.FFMPEG)
        items.append(it)
        print(f"  read {f}: team {it.get('team')}  HoQ {it.get('hoq')}  critic {it.get('critic')}")
    bdir = os.path.join(S.LOG_DIR, "benchmark")
    os.makedirs(bdir, exist_ok=True)
    kind = "full" if len(items) >= len(FULL) - 1 else "quick"
    prev = None
    hist = os.path.join(bdir, "history.jsonl")
    if os.path.exists(hist):
        try:
            same = [json.loads(l) for l in open(hist, encoding="utf-8") if l.strip()]
            same = [l for l in same if l.get("kind") == kind and l.get("time") != stamp]
            prev = same[-1]["summary"] if same else None
        except Exception:
            prev = None
    run = {"time": stamp, "kind": kind, "items": items, "summary": summary(items)}
    with open(os.path.join(bdir, f"run_{stamp}.json"), "w", encoding="utf-8") as fh:
        json.dump(run, fh, indent=1, default=str)
    with open(hist, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": stamp, "kind": kind, "summary": run["summary"]}) + "\n")
    card = scorecard(run, prev)
    with open(os.path.join(folder, "SCORECARD.txt"), "w", encoding="utf-8") as fh:
        fh.write(card)
    ms = os.path.join(folder, "MY_SCORES.txt")
    if not os.path.exists(ms):
        with open(ms, "w", encoding="utf-8") as fh:
            fh.write("Your score 1-10 after each '=' (empty = not rated). Then double-click calibrate_team.bat.\n\n")
            for it in items:
                fh.write(f"{os.path.basename(it['file'])} = \n")
    with open(os.path.join(bdir, "latest.txt"), "w", encoding="utf-8") as fh:
        fh.write(os.path.join(bdir, f"run_{stamp}.json") + "\n" + folder + "\n")
    print()
    print(card)
    print("Scorecard + your scores file are in:", folder)
    return 0


def main():
    if any(a.lower() == "finish" for a in sys.argv[1:]):
        return finish()
    quick = any(a.lower() == "quick" for a in sys.argv[1:])
    import studio_mcp as S   # the studio itself (its MCP server only starts when run directly)
    items_def = QUICK if quick else FULL
    stamp = time.strftime("%Y%m%d_%H%M")
    bdir = os.path.join(S.LOG_DIR, "benchmark")
    os.makedirs(bdir, exist_ok=True)
    out_dir = os.path.join(S.BEATS_DIR, "benchmark", stamp)
    os.makedirs(out_dir, exist_ok=True)
    items = []
    for n, (kind, req) in enumerate(items_def, 1):
        print(f"[{n}/{len(items_def)}] {req}", flush=True)
        random.seed(1000 + n)            # fixed seeds: the same request makes the same music every run
        np.random.seed(1000 + n)
        it = {"kind": kind, "request": req}
        t0 = time.time()
        try:
            txt = S._studio_run(req)
            it["seconds"] = round(time.time() - t0, 1)
            m = re.search(r"(?m)^file: (.+\.mp3)\s*$", txt)
            if not m:
                it["error"] = (txt or "")[:300]
            else:
                f = m.group(1).strip()
                dst = os.path.join(out_dir, f"{n:02d}_{os.path.basename(f)}")
                shutil.copyfile(f, dst)
                it["file"] = dst
                it.update(read_report(S, f))
                for k_, rx_ in (("hoq", r"Head of Quality: ([\d.]+)/10"), ("team", r"TEAM VERDICT ([\d.]+)/10")):
                    if it.get(k_) is None:   # beats carry these on the card, not always in the saved report
                        it[k_] = _num(rx_, txt)
                it["measured"] = measure(f, S.FFMPEG)
        except Exception as e:
            it["seconds"] = round(time.time() - t0, 1)
            it["error"] = f"{e} {traceback.format_exc()[-300:]}"
        items.append(it)
        print("   ->", os.path.basename(it.get("file", "")) or ("FAILED " + it.get("error", "")[:120]), flush=True)
    prev = None
    hist = os.path.join(bdir, "history.jsonl")
    if os.path.exists(hist):
        try:
            lines = [json.loads(l) for l in open(hist, encoding="utf-8") if l.strip()]
            same = [l for l in lines if l.get("kind") == ("quick" if quick else "full")]
            prev = same[-1]["summary"] if same else None
        except Exception:
            prev = None
    run = {"time": stamp, "kind": "quick" if quick else "full", "items": items, "summary": summary(items)}
    with open(os.path.join(bdir, f"run_{stamp}.json"), "w", encoding="utf-8") as fh:
        json.dump(run, fh, indent=1, default=str)
    with open(hist, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": stamp, "kind": run["kind"], "summary": run["summary"]}) + "\n")
    card = scorecard(run, prev)
    with open(os.path.join(out_dir, "SCORECARD.txt"), "w", encoding="utf-8") as fh:
        fh.write(card)
    with open(os.path.join(out_dir, "MY_SCORES.txt"), "w", encoding="utf-8") as fh:
        fh.write("Listen to each file in this folder and give it YOUR score from 1 to 10 after the '='.\n"
                 "Leave it empty if you didn't listen. Then double-click calibrate_team.bat - the team learns your ears.\n\n")
        for n, it in enumerate(items, 1):
            if it.get("file"):
                fh.write(f"{os.path.basename(it['file'])} = \n")
    with open(os.path.join(bdir, "latest.txt"), "w", encoding="utf-8") as fh:
        fh.write(os.path.join(bdir, f"run_{stamp}.json") + "\n" + out_dir + "\n")
    print()
    print(card)
    print("Everything is in:", out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
