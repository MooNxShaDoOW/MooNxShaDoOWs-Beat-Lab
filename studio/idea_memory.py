"""The long memory: what the last beats of a genre were made of, so that a new one brings another idea.

beat_history.json keeps the last beats' choices, and the composer steers clear of the newest few while it writes. This file keeps the IDEAS of many
more (KEEP per genre): the tune and the bass line of the first hook, the chords, the kick, the sounds, the form. The team (team_room.py) writes many
drafts of a beat; here each one is held against all of them, and among drafts that are about as good, the one that is least like any earlier beat wins.

It never changes a draft and never bends a genre rule: it only helps to choose. A draft that is clearly weaker (more than NEAR below the best) can't
win by being different. Nothing here is a recording or a song of somebody else, only this studio's own beats, on this PC."""
import json
import os

KEEP = 120                                                  # beats per genre
NEAR = 0.6                                                  # so much weaker on paper is still "about as good"
COST = 1.0                                                  # what a draft loses for being like one earlier beat all over
# What a listener notices as "that one again", and what each costs. Tried on 200 beats in a row with every draft logged: a general likeness alone hardly helped,
# counting real repeats did - at the same marks for the music.
AGAIN = {"sounds": 0.7, "chords": 0.6, "rhythm": 0.4, "tune": 1.0, "bass": 0.4, "kick": 0.2}
MOST = COST + 3.5                                           # more than any draft can lose
PARTS = {"tune": 0.34, "bass": 0.16, "chords": 0.14, "sounds": 0.2, "kick": 0.1, "form": 0.06}
SOUNDS = {"lead": 3, "chords": 2, "counter": 1, "pad": 1}   # not the bass: an 808 IS trap and drill. When it counted, their beats lost it just to be different (4 in 5 became 3 in 5)
WORDS = {"tune": "melody", "bass": "bass line", "chords": "chords", "sounds": "sounds", "kick": "kick pattern", "form": "form"}
_NOTES = {"C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4, "F": 5, "F#": 6, "GB": 6, "G": 7, "G#": 8, "AB": 8, "A": 9, "A#": 10, "BB": 10, "B": 11}


def _file():
    import composer as C
    return os.path.join(os.path.dirname(C.HISTORY_FILE), "beat_ideas.json")


def _tonic(key):
    k = str(key or "").strip()
    return _NOTES.get((k[:-1] if k.endswith("m") else k).upper(), 0)


def _line(notes, start, bar, bars, tonic, most):
    """The first notes of a part from `start`: [16th inside the phrase, pitch over the key's root]. Octaves don't make it another line."""
    out = []
    for n in sorted(notes or (), key=lambda n: (n[0], -n[1])):
        at = round((n[0] - start) / bar * 16)
        if at < 0 or out and at == out[-1][0]:                                 # (of a chord, its top note)
            continue
        if at >= bars * 16 or len(out) >= most:
            break
        out.append([at, int(n[1] - tonic) % 12])
    return out


def idea(S):
    """What this beat is made of, small enough to keep."""
    bar, ton = float(S.bar_s), _tonic(S.key)
    secs = list(S.sections)
    lead = S.notes.get("lead") or []
    at = 0.0
    for kind in ("hook", ""):                                                  # the first hook; a beat without one: where its lead comes in
        for s in secs:
            a, b = s[1] * bar, (s[1] + s[2]) * bar
            if str(s[0]).startswith(kind) and any(a - 0.1 <= n[0] < b for n in lead):
                at = a
                break
        else:
            continue
        break
    d = getattr(S, "design", None) or {}
    g = d.get("groove") or {}
    return {"tune": _line(lead, at, bar, 4, ton, 20), "bass": _line(S.notes.get("bass"), at, bar, 2, ton, 12),
            "chords": [int(x) if isinstance(x, (int, float)) else str(x) for x in getattr(S, "prog", None) or ()] + [str(d.get("loop") or "")],
            "kick": [int(x) for x in g.get("kick") or ()], "form": [f"{str(s[0]).rstrip('0123456789')}{s[2]}" for s in secs],
            "sounds": {k: S.inst.get(k) for k in SOUNDS if S.inst.get(k) and S.notes.get(k)}, "bpm": round(float(S.bpm))}


def _lines(a, b):
    """0-1: two lines, as rhythm and as notes. The same notes at the same places = 1; the same rhythm with other notes = a third."""
    if not a or not b:
        return 0.0
    n = len(a) + len(b)
    A, B = {tuple(x) for x in a}, {tuple(x) for x in b}
    both, when = 2 * len(A & B) / n, 2 * len({x[0] for x in a} & {x[0] for x in b}) / n
    pa, pb = [x[1] for x in a], [x[1] for x in b]                              # the same tune a little shifted in time
    run = 0
    for i in range(len(pa)):
        for j in range(len(pb)):
            k = 0
            while i + k < len(pa) and j + k < len(pb) and pa[i + k] == pb[j + k]:
                k += 1
            run = max(run, k)
    row = run / max(1, min(len(pa), len(pb))) if run >= 4 else 0.0
    return min(1.0, max(0.67 * both + 0.33 * when, 0.85 * row))


def _sets(a, b):
    a, b = set(a or ()), set(b or ())
    return len(a & b) / len(a | b) if a and b else 0.0


def alike(a, b):
    """How alike two beats are: (0-1, {part: 0-1}). A part one of them doesn't have says nothing."""
    p = {"tune": _lines(a.get("tune"), b.get("tune")), "bass": _lines(a.get("bass"), b.get("bass")),
         "chords": float(bool(a.get("chords")) and a.get("chords") == b.get("chords")), "kick": _sets(a.get("kick"), b.get("kick")),
         "form": float(bool(a.get("form")) and a.get("form") == b.get("form"))}
    sa, sb = a.get("sounds") or {}, b.get("sounds") or {}
    p["sounds"] = sum(w for k, w in SOUNDS.items() if sa.get(k) and sa.get(k) == sb.get(k)) / max(1, sum(w for k, w in SOUNDS.items() if sa.get(k) or sb.get(k)))
    have = {k: w for k, w in PARTS.items() if a.get(k) and b.get(k)}
    return (sum(w * p[k] for k, w in have.items()) / sum(have.values()) if have else 0.0), p


def nearest(x, past):
    """The earlier beat this one is most like: (0-1, {part: 0-1}). `past` = newest first; an old one counts a little less."""
    best = (0.0, {})
    for i, y in enumerate(past):
        try:
            v, p = alike(x, y)
        except Exception:                                                      # a damaged line in the list: that beat is left out
            continue
        v *= 1.0 - 0.2 * i / max(1, KEEP)
        if v > best[0]:
            best = (v, p)
    return best


def _marks(x):
    """The things that must not come back: {what: a value that is equal when it does}."""
    s, t, b = x.get("sounds") or {}, x.get("tune") or [], x.get("bass") or []
    out = {"sounds": tuple(s.get(k) for k in ("lead", "chords")), "chords": (str(x.get("chords")), s.get("lead"))}
    if len(t) >= 8:
        out["rhythm"] = tuple(n[0] for n in t[:8])
    if len(t) >= 6:
        out["tune"] = tuple(map(tuple, t[:6]))
    if len(b) >= 6:
        out["bass"] = tuple(map(tuple, b[:6]))
    if x.get("kick"):
        out["kick"] = tuple(x["kick"])
    return out


def again(x, past):
    """(what a draft loses for things that were there before, [which]). More often = more, long ago = less."""
    old = []
    for y in past:
        try:
            old.append(_marks(y))
        except Exception:
            old.append({})
    cost, which = 0.0, []
    for k, v in _marks(x).items():
        n = sum(1.0 - 0.5 * i / max(1, KEEP) for i, m in enumerate(old) if m.get(k) == v)
        if n:
            which.append(k)
            cost += AGAIN[k] * min(1.0, n ** 0.5)
    return cost, which


def past(genre):
    """The remembered ideas of a genre, newest first."""
    try:
        import safe_files as SF
        d = SF.read(_file(), {})
        return [x for x in d.get(genre) or () if isinstance(x, dict)][::-1][:KEEP]
    except Exception:
        return []


def remember(S):
    """A finished beat goes into the memory (once per beat, after the team picked the take)."""
    try:
        import safe_files as SF
        with SF.changing(_file()):
            d = SF.read(_file(), {}, strict=True)
            d[S.genre] = [x for x in d.get(S.genre) or () if isinstance(x, dict)][-(KEEP - 1):] + [idea(S)]
            SF.write(_file(), d)
    except Exception:
        pass


def fair(rows):
    """[(kind of bass, cost)] -> the costs, so that no kind of bass is dearer than another: an 808 holds simple lines, they come back sooner, and its
    genres would slowly lose it. Which kind plays stays the composer's business; inside each kind the newest idea wins."""
    if not rows:
        return []
    mean = lambda v: sum(v) / len(v)
    all_, of = mean([c for _, c in rows]), {b: mean([c for x, c in rows if x == b]) for b, _ in rows}
    return [c - of[b] + all_ for b, c in rows]


def weigh(pool, genre):
    """The team's drafts [(S, seed, verdict)]: how like an earlier beat each is, and what that costs it. The verdicts are changed in place."""
    old = past(genre)
    if not old or not pool:
        return 0
    top, seen = max(v["total"] for _, _, v in pool), []
    for S, _, v in pool:
        try:
            x = idea(S)
            near, parts = nearest(x, old)
            cost, same = again(x, old)
        except Exception:
            continue
        v["alike"], v["alike_parts"], v["alike_of"], v["again"] = round(near, 3), {k: round(p, 2) for k, p in parts.items()}, len(old), same
        v.setdefault("paper", v["total"])                                      # its mark as music, without this
        seen.append((v, S.inst.get("bass"), COST * near + cost, v["total"] >= top - NEAR))
    for (v, _, _, good), c in zip(seen, fair([(b, c) for _, b, c, good in seen])):
        v["total"] = round(v["total"] - (c if good else 2 * MOST), 3)          # (a weak one pays the most there is: it stays behind)
    return len(old)


def says(v):
    """One line for the report."""
    if "alike" not in v:
        return ""
    k = max(v["alike_parts"], key=lambda k: v["alike_parts"][k] * PARTS[k], default="")
    n = v["alike_of"]
    return (f"compared with the last {n} beat{'s' * (n != 1)} of this genre: the closest one is {round(100 * v['alike'])}% alike"
            + (f", most in its {WORDS[k]}" if k and v["alike_parts"][k] >= 0.5 else ""))
