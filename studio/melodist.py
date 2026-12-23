"""The Melodist (23 Dec 2026, variety 20): writes a TUNE, not a bar of random notes.

Measured over 264 beats before it: every hook melody was one bar of random rhythm with a random walk on top, copied four times and carried
up and down with every chord - no question and answer, no high point, no ending. The team kept hearing "flat and repetitive".

What makes a tune stay (sources: Jakubowski et al. 2016, "Dissecting an earworm", Psychology of Aesthetics, Creativity, and the Arts - common
overall shapes (one phrase rises, the next falls) with one unusual leap or repeated note; Splice "How to develop a melody"; Icon Collective
"How to write better melodies" - call and response, AABA / ABAC):
  - one small rhythm the ear can hold, that comes back
  - four statements that belong together: A, A again a little changed, something new, and an ending that comes home
  - steps, with one leap to remember (and the tune turns back after it)
  - one highest note, once
  - it stays the same tune over the chords; only a note that would rub against the chord moves

Nothing here is a stored melody: every tune is written from the beat's own seed, and of 24 ideas the one that sings best and is least like the
last beats is played. Units: 16ths of a FELT bar (16 per bar). Degrees: steps of the beat's scale, 0 = the key's root."""
import random

# rhythms for half a bar (8 sixteenths): onsets. The number of notes decides which fit a genre.
CELLS = {1: [(0,), (2,), (4,)],
         2: [(0, 3), (0, 4), (0, 6), (2, 4), (0, 2), (3, 6), (2, 6)],
         3: [(0, 3, 6), (0, 2, 4), (0, 2, 3), (0, 4, 6), (2, 4, 6), (0, 3, 4), (0, 2, 6), (0, 1, 4), (2, 3, 6)],
         4: [(0, 2, 4, 6), (0, 2, 3, 6), (0, 3, 4, 6), (0, 1, 2, 4), (0, 3, 5, 6), (0, 2, 3, 4), (0, 2, 5, 6)],
         5: [(0, 1, 2, 4, 6), (0, 2, 3, 4, 6), (0, 2, 4, 5, 6), (0, 1, 3, 4, 6)],
         6: [(0, 1, 2, 4, 5, 6), (0, 2, 3, 4, 6, 7), (0, 1, 3, 4, 6, 7)]}
LANDINGS = [(0,), (0,), (0, 2), (0, 3), (0, 4), (2,)]                         # how a statement can end
FORMS = [("A", "A2", "B", "C"), ("A", "B", "A", "C"), ("A", "A", "B", "C"), ("A", "A2", "A", "C"), ("A", "B", "A2", "C")]
SHAPES = ("arch", "fall", "climb", "leap", "repeat", "swing", "neighbour")
# what suits a genre: how often the five-note scale, which shapes it likes, how long notes ring (1 = into the next one)
TASTE = {
    "trap":     {"penta": 0.7, "like": ("repeat", "fall", "swing"), "ring": (0.6, 1.0)},
    "drill":    {"penta": 0.4, "like": ("fall", "neighbour", "leap"), "ring": (0.8, 1.0)},
    "phonk":    {"penta": 0.6, "like": ("repeat", "neighbour", "swing"), "ring": (0.4, 0.8)},
    "rage":     {"penta": 0.6, "like": ("climb", "repeat", "swing"), "ring": (0.6, 1.0)},
    "plugg":    {"penta": 0.5, "like": ("arch", "fall", "swing"), "ring": (0.7, 1.0)},
    "g-funk":   {"penta": 0.8, "like": ("arch", "leap", "repeat"), "ring": (0.9, 1.0)},
    "boom bap": {"penta": 0.7, "like": ("fall", "arch", "repeat"), "ring": (0.6, 1.0)},
    "lo-fi":    {"penta": 0.5, "like": ("arch", "fall", "neighbour"), "ring": (0.8, 1.0)},
    "hip hop":  {"penta": 0.7, "like": ("repeat", "fall", "arch"), "ring": (0.6, 1.0)},
    "r&b":      {"penta": 0.5, "like": ("arch", "leap", "neighbour"), "ring": (0.8, 1.0)},
    "pop":      {"penta": 0.5, "like": ("climb", "arch", "leap", "repeat"), "ring": (0.7, 1.0)},
}
PENTA_MINOR, PENTA_MAJOR = (0, 2, 3, 4, 6), (0, 1, 2, 4, 5)                   # degrees of a seven-note scale


def _snap(d, allowed):
    if not allowed:
        return d
    return min((o * 7 + a for o in (-2, -1, 0, 1, 2) for a in allowed), key=lambda x: (abs(x - d), x))


def _move(d, n, allowed):
    """n steps along the scale in use (the five-note one skips the notes it leaves out)."""
    if not allowed:
        return d + n
    lad = sorted(o * 7 + a for o in (-2, -1, 0, 1, 2) for a in allowed)
    i = lad.index(_snap(d, allowed))
    return lad[max(0, min(len(lad) - 1, i + n))]


def _line(r, shape, n, start, allowed):
    """n notes in one recognizable shape, from `start`."""
    d, out = _snap(start, allowed), []
    turn = max(1, n // 2)
    for i in range(n):
        if i == 0:
            pass
        elif shape == "arch":
            d = _move(d, 1 if i <= turn else -1, allowed)
        elif shape == "fall":
            d = _move(d, -1 if i > 1 or r.random() < 0.7 else 0, allowed)
        elif shape == "climb":
            d = _move(d, 1 if r.random() < 0.85 else 0, allowed)
        elif shape == "leap":                                                 # one leap to remember, then steps back into it
            d = _move(d, r.choice((3, 3, 4)) if i == 1 else -1, allowed)
        elif shape == "repeat":                                               # the same note, then it lets go
            d = d if i < max(2, n - turn) else _move(d, r.choice((-1, -1, 1)), allowed)
        elif shape == "swing":                                                # between two notes
            d = _move(out[0], 0 if i % 2 == 0 else r.choice((2, 2, -2)) if i == 1 else out[1] and _steps(out[0], out[1], allowed), allowed)
        elif shape == "neighbour":
            d = _move(out[0], (0, 1, 0, -1, 0, 1)[i % 6], allowed)
        out.append(d)
    return out


def _steps(a, b, allowed):
    lad = sorted(o * 7 + x for o in (-2, -1, 0, 1, 2) for x in (allowed or range(7)))
    return lad.index(_snap(b, allowed)) - lad.index(_snap(a, allowed)) if allowed else b - a


def _rhythm(r, n, span):
    """n onsets over `span` sixteenths: a cell and its answer (often the same cell again)."""
    if span <= 9:
        k = max(1, min(5, n))
        return tuple(x for x in r.choice(CELLS[k]) if x < span)
    n1 = max(1, min(6, (n + 1) // 2 if r.random() < 0.6 else n - 1 if n <= 4 else n // 2 + 1))
    n2 = max(1, n - n1)
    a = r.choice(CELLS[min(6, n1)])
    if n2 == n1 and r.random() < 0.7:
        b = a
    elif n2 <= 2:
        b = r.choice([c for c in LANDINGS if len(c) == n2] or [(0,)])
    else:
        b = r.choice(CELLS[min(6, n2)])
    out = a + tuple(8 + x for x in b)
    if span > 16 and r.random() < 0.6:                                        # room before it: a pick-up
        out = tuple(x + span - 16 for x in out)
        out = tuple(sorted({max(0, out[0] - x) for x in r.choice(((2,), (2, 4), (3,)))} | set(out)))
    return tuple(x for x in out if x < span)


def _idea(r, genre, n, span, minor, five):
    T = TASTE.get(genre) or TASTE["hip hop"]
    allowed = (PENTA_MINOR if minor else PENTA_MAJOR) if five else None
    form = r.choice(FORMS)
    like = list(T["like"])
    s1 = r.choice(like * 3 + list(SHAPES))
    s2 = r.choice([s for s in SHAPES if s != s1])
    ra = _rhythm(r, n, span)
    rb = ra if r.random() < 0.45 else _rhythm(r, max(2, n + r.choice((-1, 0, 0, 1))), span)
    start = r.choice((0, 2, 4, 4, 7))
    A = _line(r, s1, len(ra), start, allowed)
    A2 = list(A)                                                              # the same words, another ending
    A2[-1] = _move(A[-1], r.choice((-1, 1, 2, -2)), allowed)
    if len(A2) > 4 and r.random() < 0.5:
        A2[-2] = _move(A2[-1], r.choice((1, -1)), allowed)
    top = max(A)
    B = _line(r, s2, len(rb), start + r.choice((2, 2, 1, 3)), allowed)        # something new, and higher: the high point lives here
    for _ in range(4):
        if max(B) > top:
            break
        B = [_move(x, 1, allowed) for x in B]
    k = max(1, min(len(ra) - 1, round(len(ra) * 0.6))) if len(ra) > 1 else 1
    home = 0 if abs(A[k - 1]) <= 5 else 7                                     # the ending: starts like A, comes home and rests there
    rc = ra[:k]
    C = A[:k]
    end = min((x for x in (8, 10, 11, 12, 6) if x + max(0, span - 16) > rc[-1]), key=lambda x: abs(x - 8) + r.random() * 2, default=None)
    if end is not None:
        end += max(0, span - 16)
        if end < span:
            if end - rc[-1] >= 4 and r.random() < 0.6:                        # by step, not by a jump
                rc, C = rc + (end - 2,), C + [_move(home, 1 if C[-1] > home else -1, allowed)]
            rc, C = rc + (end,), C + [home]
    parts = {"A": (ra, A), "A2": (ra, A2), "B": (rb, B), "C": (rc, C)}
    ring = r.uniform(*T["ring"])
    out = []
    for nm in form:
        on, ds = parts[nm]
        st = []
        for i, (o, d) in enumerate(zip(on, ds)):
            nxt = on[i + 1] if i + 1 < len(on) else min(span, o + (8 if nm == "C" else 6))
            du = nxt - o
            st.append((o, max(1, du if i + 1 == len(on) else max(1, round(du * ring))), d))
        out.append(st)
    return {"form": form, "parts": out, "shape": (s1, s2), "five": bool(five), "span": span, "rhythm": ra}


def _all(tune):
    return [n[2] for p in tune["parts"] for n in p]


def marks(tune, want=None, recent=()):
    """How well it sings, 0-1 each: what the ear needs to keep a tune."""
    ps = _all(tune)
    iv = [b - a for p in tune["parts"] for a, b in zip([n[2] for n in p], [n[2] for n in p][1:])] or [0]
    rng = max(ps) - min(ps)
    m = {}
    m["range"] = 1.0 if 4 <= rng <= 8 else 0.6 if rng in (3, 9) else 0.2      # a sixth to a ninth: anyone can hum it
    big = [i for i in iv if abs(i) >= 3]
    m["steps"] = 1.0 - min(1.0, max(0.0, sum(abs(i) >= 3 for i in iv) / len(iv) - 0.25) * 2.5)
    m["leap"] = 1.0 if 1 <= len(big) and len({abs(b) for b in big}) <= 2 else 0.5 if big else 0.35
    m["moves"] = 1.0 - max(0.0, sum(i == 0 for i in iv) / len(iv) - 0.45) * 1.8
    tops = [i for i, p in enumerate(tune["parts"]) if p and max(n[2] for n in p) == max(ps)]
    m["peak"] = 1.0 if len(tops) == 1 and tops[0] in (1, 2) else 0.6 if len(tops) == 1 else 0.3
    ends = [p[-1][2] % 7 for p in tune["parts"] if p]
    m["home"] = 1.0 if ends and ends[-1] == 0 and ends[0] != 0 else 0.6 if ends and ends[-1] == 0 else 0.2
    k = [tuple(n[0] for n in p) for p in tune["parts"]]
    m["again"] = 1.0 if 2 <= sum(x == k[0] for x in k) <= 3 else 0.6
    r = tune["rhythm"]
    m["bounce"] = 1.0 if any(o % 4 for o in r) and any(o % 4 == 0 for o in r) else 0.45   # on the beat and off it
    sig = signature(tune)
    m["fresh"] = 1.0 - max([_like(sig, x) for x in recent if x] or [0.0])
    return m


WEIGHT = {"peak": 1.4, "home": 1.2, "again": 1.3, "fresh": 2.0, "leap": 0.9, "steps": 1.1, "range": 1.1, "moves": 1.0, "bounce": 1.0}


def signature(tune) -> dict:
    p = tune["parts"][0]
    return {"r": [n[0] for n in p], "i": [b[2] - a[2] for a, b in zip(p, p[1:])], "f": "-".join(tune["form"])}


def _like(a, b) -> float:
    try:
        ra, rb = set(a["r"]), set(b["r"])
        x = len(ra & rb) / max(1, len(ra | rb))
        n = max(1, len(a["i"]), len(b["i"]))
        y = sum(p == q for p, q in zip(a["i"], b["i"])) / n
        return 0.5 * x + 0.4 * y + 0.1 * (a.get("f") == b.get("f"))
    except Exception:
        return 0.0


def write(genre, seed, notes, span=16, minor=True, recent=(), ideas=24) -> dict:
    """A tune in four statements. notes: how many in a statement (lo, hi); span: how many sixteenths a statement may take."""
    r = random.Random(f"{seed}:tune")
    T = TASTE.get(genre) or TASTE["hip hop"]
    lo, hi = max(2, int(notes[0])), max(2, int(notes[1]))
    best = None
    for _ in range(ideas):
        t = _idea(r, genre, r.randint(lo, hi), int(span), minor, r.random() < T["penta"])
        m = marks(t, notes, recent)
        s = sum(WEIGHT[k] * v for k, v in m.items()) / sum(WEIGHT.values()) + r.random() * 0.04
        if best is None or s > best[0]:
            best = (s, t, m)
    t = best[1]
    t["marks"] = {k: round(v, 2) for k, v in best[2].items()}
    t["score"] = round(10 * min(1.0, best[0]), 1)
    return t


def verse(tune) -> list:
    """The verse's own words: the start of the hook's tune, quieter company for the voice - so the hook sounds like coming home."""
    out = []
    for i, p in enumerate(tune["parts"]):
        k = max(1, (len(p) + 1) // 2)
        out.append([(o, d, n) for o, d, n in p[:k]] if i % 2 == 0 else [(o, d, n) for o, d, n in p[-k:]])
    return out


def say(tune, way="") -> str:
    w = {"arch": "rises and falls", "fall": "falls", "climb": "climbs", "leap": "leaps and steps back", "repeat": "repeats a note, then lets go",
         "swing": "swings between two notes", "neighbour": "circles one note"}
    form = {"A": "the idea", "A2": "the idea with another ending", "B": "something new and higher", "C": "home"}
    return (f"Melodist: a tune in four lines - {', '.join(form[f] for f in tune['form'])}; it {w[tune['shape'][0]]}"
            f"{', on five notes' if tune['five'] else ''}; the best of 24 ideas")
