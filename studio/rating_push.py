"""A light push from the user's ratings (version 49): of the team's drafts that are as good, the one more like what he rates high.

Only clear marks count, per genre and style: LIKE and up is a yes, DISLIKE and down a no. With fewer than ENOUGH of them it does nothing, and one beat
alone never speaks for a sound. It never changes a draft: it only helps to choose, after the genre's checks and the long memory (idea_memory.py) had
their say. A draft that costs more there, or misses more of its genre, than the one in front can't gain anything here.

The ratings are logs/benchmark/my_scores.jsonl; studio_app.rate() puts beside each one what the beat was made of. Settings: learn, learn_since."""
import json
import os

FROM = 49
LIKE, DISLIKE, ENOUGH, VOTES = 8, 4, 5, 2
MOST = 0.3                                                                    # of 10 marks: about the difference the team calls "as good as each other"
WORDS = {"lead": "{} as lead", "chords": "{} for the chords", "bass": "{} as bass", "density": "{} arrangement", "form": "the {} form"}


def made(S):
    """What a beat was made of, to put beside its rating; {} for a remix."""
    if S is None or getattr(S, "remix", False):
        return {}
    inst = getattr(S, "inst", None) or {}
    out = {"lead": inst.get("lead"), "chords": inst.get("chords"), "bass": inst.get("bass"), "density": getattr(S, "density", None), "form": getattr(S, "form", None)}
    return {"genre": _page(S), **{k: str(v) for k, v in out.items() if v}}


def _page(S):
    return (getattr(S, "design", None) or {}).get("style") or getattr(S, "genre", "")


def _cfg():
    import studio_paths as sp
    return sp.CFG


def _rows():
    import studio_paths as sp
    try:
        with open(os.path.join(sp.LOG_DIR, "benchmark", "my_scores.jsonl"), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return []
    out = []
    for x in lines:
        try:
            r = json.loads(x)
            out += [r] if isinstance(r, dict) else []
        except ValueError:
            pass
    return out


def taste(page, rows, since=0.0):
    """{(what, which): -1 to 1} for one genre or style, {} while there are too few clear ratings."""
    clear = []
    for r in rows:
        m, x = r.get("made") or {}, r.get("mine")
        if m.get("genre") == page and isinstance(x, (int, float)) and (r.get("t") or 0) >= since and (x >= LIKE or x <= DISLIKE):
            clear.append((1 if x >= LIKE else -1, m))
    if len(clear) < ENOUGH:
        return {}
    votes = {}
    for v, m in clear:
        for k in WORDS:
            if m.get(k):
                votes.setdefault((k, m[k]), []).append(v)
    return {k: sum(v) / len(v) for k, v in votes.items() if len(v) >= VOTES and sum(v)}


def push(pool):
    """The team's drafts [(S, seed, verdict)] after the long memory: up to MOST more for those he would like better."""
    pool = [t for t in pool if ((getattr(t[0], "replay", None) or {}).get("variety") or 1) >= FROM]
    if not pool or _cfg().get("learn") == "off":
        return
    likes = taste(_page(pool[0][0]), _rows(), float(_cfg().get("learn_since") or 0))
    if not likes:
        return
    import idea_memory as IM
    lost = lambda v: v.get("paper", v["total"]) - v["total"]                  # what the genre's check and the long memory took off
    top = max(pool, key=lambda t: t[2]["total"])[2]
    near = [t for t in pool if t[2]["total"] >= top["total"] - IM.NEAR and lost(t[2]) <= lost(top) + 1e-6 and len(t[2]["broken"]) <= len(top["broken"])]
    why = [[(likes[x], x) for x in made(S).items() if x in likes] for S, _, _ in near]
    marks = [max(-1.0, min(1.0, sum(a for a, _ in w))) for w in why]
    for (_, _, v), w, m in zip(near, why, marks):                             # nobody loses: the least liked one stays where it is
        gain = round(MOST * (m - min(marks)) / 2, 3)
        if gain > 0:
            v.setdefault("paper", v["total"])
            v["total"], v["liked"] = round(v["total"] + gain, 3), [x for a, x in sorted(w, key=lambda y: -y[0]) if a > 0]


def says(v):
    """One line for the report."""
    if "liked" not in v:
        return ""
    what = ", ".join(WORDS[k].format(x.replace("_", " ")) for k, x in v["liked"][:2])
    return "a light push from your ratings, between drafts that were as good" + (f": you rated beats with {what} high" if what else ": away from what you rated low")
