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

Nothing here is a stored melody: every tune is written from the beat's own seed, and of many ideas (72, heard over the beat's own chords) the one that sings best and is least like the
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
    # styles that write another way than their genre (version 43)
    "jazzhop":  {"penta": 0.4, "like": ("arch", "fall", "leap"), "ring": (0.7, 1.0)},
    "modern west coast": {"penta": 0.7, "like": ("repeat", "neighbour", "swing"), "ring": (0.4, 0.8)},
}
# 24 Dec, variety 29 (MooNxShaDoOW: "they sound similar something missing"): the WAY a melody is built, per genre. Measured before: range, steps and
# repeats came out the same in all 11 genres - every genre sang the same kind of four-line song. Used only where several guides agree:
#   drill      one or two bars that come round without variation                     phonk    a short riff, again and again
#   rage       a loop of two or three notes, short                                   trap     one clear short hook that comes back
#   plugg      a light, simple bell line                                             g-funk   a whistling line of long notes, call and answer
#   boom bap / hip hop   a riff cut from a record: the same bar again, one turn      lo-fi    one modest line that goes round, long notes
#   r&b        flowing, mostly by step                                               pop      the most melody: lines that return and lift
#  forms   the four statements      notes   added to the genre's count        same   the second half is the first half's rhythm again
#  sizes   the range that suits it (scale steps)   again   how many statements share the rhythm   pitches   at most this many different notes
#  len     how long notes ring      leaps   how welcome a leap is             grid   3+3+2 instead of straight
WAY = {
    "drill":    dict(forms=[("A", "A", "A", "A"), ("A", "A", "A", "A2"), ("A", "B", "A", "B")], notes=(0, 0), same=.3, sizes=(3, 6), again=(3, 4), pitches=4, len=(.7, 1.0), grid=.6),
    "phonk":    dict(forms=[("A", "A", "A", "A"), ("A", "A", "A", "A2"), ("A", "A2", "A", "A2")], notes=(0, 0), same=.8, sizes=(2, 5), again=(3, 4), pitches=4, len=(.3, .6), grid=.3),
    "rage":     dict(forms=[("A", "A", "A", "A"), ("A", "A", "A2", "A2"), ("A", "A2", "A", "A2")], notes=(0, 0), same=.9, sizes=(2, 5), again=(3, 4), pitches=3, len=(.35, .7), grid=.2),
    "trap":     dict(forms=[("A", "A", "A", "A2"), ("A", "A2", "A", "A2"), ("A", "A", "B", "A2")], notes=(0, 0), same=.35, sizes=(3, 7), again=(3, 4), pitches=5, len=(.5, .9), grid=.4),
    "plugg":    dict(forms=[("A", "A2", "A", "C"), ("A", "A", "B", "A2"), ("A", "A2", "A", "A2")], notes=(0, 0), same=.4, sizes=(4, 8), again=(2, 4), pitches=6, len=(.7, 1.0), grid=.2),
    "g-funk":   dict(forms=[("A", "B", "A", "C"), ("A", "B", "A2", "B"), ("A", "B", "A", "B")], notes=(-1, -1), same=.1, sizes=(4, 9), again=(2, 2), pitches=7, len=(.95, 1.0), grid=.1, answer=True),
    "boom bap": dict(forms=[("A", "A", "A", "A2"), ("A", "A", "A", "C"), ("A", "A2", "A", "A2")], notes=(0, 1), same=.2, sizes=(3, 7), again=(3, 4), pitches=5, len=(.5, .85), grid=.1),
    "hip hop":  dict(forms=[("A", "A", "A", "A2"), ("A", "A", "B", "A"), ("A", "A2", "A", "C")], notes=(0, 0), same=.4, sizes=(3, 7), again=(3, 4), pitches=5, len=(.5, .9), grid=.2),
    "lo-fi":    dict(forms=[("A", "A2", "A", "A2"), ("A", "A", "A2", "C"), ("A", "A", "A", "C")], notes=(-1, 0), same=.15, sizes=(3, 7), again=(3, 4), pitches=6, len=(.9, 1.0), grid=0),
    "r&b":      dict(forms=[("A", "B", "A2", "C"), ("A", "A2", "B", "C"), ("A", "B", "A", "C")], notes=(0, 1), same=.1, sizes=(4, 8), again=(1, 3), pitches=8, len=(.85, 1.0), grid=.1, steps=True),
    "pop":      dict(forms=[("A", "A2", "B", "C"), ("A", "A", "B", "C"), ("A", "B", "A", "C")], notes=(0, 0), same=.5, sizes=(5, 9), again=(2, 3), pitches=8, len=(.7, 1.0), grid=.15),
    # version 43: a short played phrase and its answer, more of the scale than lo-fi's one line / a riff of three to five notes that comes back unchanged
    "jazzhop":  dict(forms=[("A", "B", "A", "C"), ("A", "A2", "B", "C"), ("A", "B", "A2", "C")], notes=(0, 0), same=.1, sizes=(4, 8), again=(2, 3), pitches=7, len=(.6, .95), grid=.05),
    "modern west coast": dict(forms=[("A", "A", "A", "A"), ("A", "A", "A", "A2"), ("A", "A2", "A", "A2")], notes=(0, 0), same=.5, sizes=(2, 5), again=(3, 4), pitches=4, len=(.5, .9), grid=.3),
}
THREES = {2: [(0, 6), (0, 3), (3, 6)], 3: [(0, 3, 6)], 4: [(0, 3, 6, 11), (0, 3, 6, 8), (0, 6, 8, 11)], 5: [(0, 3, 6, 8, 11), (0, 3, 6, 9, 12), (0, 3, 8, 11, 14)],
          6: [(0, 3, 6, 8, 11, 14), (0, 3, 6, 9, 12, 14)]}                    # over a whole bar (16)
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


def _own_rhythm(r, W, n, span):
    if span >= 14 and r.random() < W["grid"] and n in THREES:                 # 3+3+2, the pulse of drill and trap melodies
        k = tuple(x for x in r.choice(THREES[n]) if x < span)
        return tuple(x + span - 16 for x in k) if span > 16 and r.random() < 0.5 else k
    if span > 9 and r.random() < W["same"]:                                   # half a bar, twice: the loop inside the loop
        a = r.choice(CELLS[max(1, min(4, (n + 1) // 2))])
        return tuple(x for x in a + tuple(8 + x for x in a) if x < span)
    return _rhythm(r, n, span)


def _own_idea(r, genre, n, span, minor, five):
    """An idea built the way this genre builds them (WAY)."""
    W, T = WAY.get(genre) or WAY["hip hop"], TASTE.get(genre) or TASTE["hip hop"]
    allowed = (PENTA_MINOR if minor else PENTA_MAJOR) if five else None
    n = max(2, n + r.randint(*W["notes"]))
    form = r.choice(W["forms"])
    shapes = [s for s in SHAPES if not (W.get("steps") and s in ("leap", "swing"))]
    s1 = r.choice(list(T["like"]) * 3 + shapes) if not W.get("steps") else r.choice([s for s in T["like"] if s in shapes] * 3 + shapes)
    s2 = r.choice([s for s in shapes if s != s1])
    ra = _own_rhythm(r, W, n, span)
    start = r.choice((0, 2, 4, 4, 7))
    A = _line(r, s1, len(ra), start, allowed)
    if len(ra) % 2 == 0 and len(ra) >= 4 and ra[len(ra) // 2:] == tuple(8 + x for x in ra[:len(ra) // 2]) and r.random() < 0.6:
        h = len(A) // 2                                                       # the loop inside the loop says the same thing twice, the last note turns
        A = A[:h] + A[:h - 1] + [_move(A[h - 1], r.choice((0, 1, -1, 2)), allowed)]
    A2 = list(A)
    A2[-1] = _move(A[-1], r.choice((-1, 1, 2, -2)), allowed)
    if W.get("answer"):                                                       # the call is held, the answer talks
        rb = _rhythm(r, n + r.choice((1, 2)), span)
        B = _line(r, s2, len(rb), start + r.choice((-2, -1, 2, 3)), allowed)
    else:
        rb = ra if r.random() < 0.5 else _own_rhythm(r, W, max(2, n + r.choice((-1, 0, 1))), span)
        B = _line(r, s2, len(rb), start + r.choice((2, 1, 3, -2)), allowed)
    k = max(1, min(len(ra) - 1, round(len(ra) * 0.6))) if len(ra) > 1 else 1
    home = 0 if abs(A[k - 1]) <= 5 else 7
    rc, C = tuple(ra[:k]), A[:k]
    end = next((x for x in (r.choice((8, 10)), 12, 6) if rc[-1] < x < span), None)
    if end is not None:
        rc, C = rc + (end,), C + [home]
    parts, ring, out = {"A": (ra, A), "A2": (ra, A2), "B": (rb, B), "C": (rc, C)}, r.uniform(*W["len"]), []
    for nm in form:
        on, ds = parts[nm]
        st = []
        for i, (o, d) in enumerate(zip(on, ds)):
            du = (on[i + 1] if i + 1 < len(on) else min(span, o + (8 if nm == "C" or ring > .85 else 4 if ring > .6 else 2))) - o
            st.append((o, max(1, round(du * ring)), d))
        out.append(st)
    return {"form": form, "parts": out, "shape": (s1, s2), "five": bool(five), "span": span, "rhythm": ra, "own": genre}


def _own_marks(tune, W, m):
    """What a good tune is, is not the same everywhere: a rage loop has no bridge and no farewell."""
    ps = _all(tune)
    lo, hi = W["sizes"]
    rng = max(ps) - min(ps)
    m["range"] = 1.0 if lo <= rng <= hi else max(0.15, 1.0 - 0.35 * (lo - rng if rng < lo else rng - hi))
    k = [tuple(n[0] for n in p) for p in tune["parts"]]
    m["again"] = 1.0 if W["again"][0] <= sum(x == k[0] for x in k) <= W["again"][1] else 0.5
    m["few"] = 1.0 if 2 <= len(set(ps)) <= W["pitches"] else 0.3 if len(set(ps)) < 2 else max(0.2, 1.0 - 0.3 * (len(set(ps)) - W["pitches"]))
    if W["again"][1] == 4:                                                    # a loop: it need not come home or peak once, it must start over well
        m["peak"] = max(m["peak"], 0.8)
        m["home"] = 1.0 if any(n[2] % 7 == 0 for n in tune["parts"][0]) else 0.55
    if W.get("steps"):
        iv = [abs(b[2] - a[2]) for p in tune["parts"] for a, b in zip(p, p[1:])] or [0]
        m["steps"] = sum(1 <= i <= 2 for i in iv) / len(iv)
    return m


WEIGHT = {"few": 1.3, "peak": 1.4, "home": 1.2, "again": 1.3, "fresh": 2.0, "leap": 0.9, "steps": 1.1, "range": 1.1, "moves": 1.0, "bounce": 1.0}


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


def write(genre, seed, notes, span=16, minor=True, recent=(), ideas=24, own=False, over=None, slots=0) -> dict:
    """A tune in four statements. notes: how many in a statement (lo, hi); span: how many sixteenths a statement may take.
    over(line, onset, length, note) -> (it would have to move, it is in the chord): the chords the tune is played over. 24 Dec: the ideas used to be judged
    without them, and up to a third of the chosen tune was then bent to fit - what he heard wasn't the tune that had won."""
    r = random.Random(f"{seed}:tune")
    T = TASTE.get(genre) or TASTE["hip hop"]
    lo, hi = max(2, int(notes[0])), max(2, int(notes[1]))
    best = None
    for _ in range(ideas * 3 if over else ideas):
        t = (_own_idea if own else _idea)(r, genre, r.randint(lo, hi), int(span), minor, r.random() < T["penta"])
        if slots:                                                             # version 49: a hook with room for two or three lines is judged as it will be heard
            import genre_ways as GW
            t = GW.lines_for(t, slots)
        m = marks(t, notes, recent)
        if own:
            m = _own_marks(t, WAY.get(genre) or WAY["hip hop"], m)
        s = sum(WEIGHT[k] * v for k, v in m.items()) / sum(v for k, v in WEIGHT.items() if own or k != "few") + r.random() * 0.04
        if over:
            fit = [over(i, *n) for i, p in enumerate(t["parts"]) for n in p]
            m["fits"] = 1.0 - sum(a for a, _ in fit) / len(fit)               # nothing to move
            tone = sum(b for _, b in fit) / len(fit)                          # ... but not only the chord's own notes either: that is an arpeggio, not a tune
            s += .6 * (m["fits"] - 1.0) - .25 * abs(min(tone, .85) - tone) - .25 * max(0.0, .6 - tone)
        if best is None or s > best[0]:
            best = (s, t, m)
    t = best[1]
    t["marks"] = {k: round(v, 2) for k, v in best[2].items()}
    if over:
        t["ideas"] = ideas * 3
    t["score"] = round(10 * min(1.0, best[0]), 1)
    return t


def verse(tune) -> list:
    """The verse's own words: the start of the hook's tune, quieter company for the voice - so the hook sounds like coming home."""
    out = []
    for i, p in enumerate(tune["parts"]):
        k = max(1, (len(p) + 1) // 2)
        out.append([(o, d, n) for o, d, n in p[:k]] if i % 2 == 0 else [(o, d, n) for o, d, n in p[-k:]])
    return out


SAYS = {"drill": "a short dark phrase that comes round and round", "phonk": "a short riff, again and again", "rage": "a loop of two or three notes, short and insistent",
        "trap": "one short hook that keeps coming back", "plugg": "a light, simple line", "g-funk": "a long-held call and its answer", "boom bap": "a riff like a cut from a record",
        "hip hop": "one riff with small turns", "lo-fi": "one modest line that goes round", "r&b": "a flowing line that moves by steps", "pop": "lines that return and lift",
        "jazzhop": "a short played phrase and its answer", "modern west coast": "a riff of a few notes that hardly changes"}


def say(tune, way="") -> str:
    w = {"arch": "rises and falls", "fall": "falls", "climb": "climbs", "leap": "leaps and steps back", "repeat": "repeats a note, then lets go",
         "swing": "swings between two notes", "neighbour": "circles one note"}
    form = {"A": "the idea", "A2": "the idea with another ending", "B": "something new and higher", "C": "home"}
    if tune.get("own") in SAYS:
        return f"Melodist: {SAYS[tune['own']]} ({' - '.join(form[f] for f in tune['form'])}); it {w[tune['shape'][0]]}{', on five notes' if tune['five'] else ''}; the best of {tune.get('ideas', 24)} ideas"
    return (f"Melodist: a tune in four lines - {', '.join(form[f] for f in tune['form'])}; it {w[tune['shape'][0]]}"
            f"{', on five notes' if tune['five'] else ''}; the best of {tune.get('ideas', 24)} ideas")
