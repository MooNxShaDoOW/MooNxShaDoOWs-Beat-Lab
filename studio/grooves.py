"""The groove writer (23 Dec, MooNxShaDoOW: "check common sound ... don't hard code it in a fixed way that ruins variety we aim for").

Measured on 30 beats per genre: the hat rhythm of the hook, the place of the open hat, the crash and the snare roll at the end of every phrase were
the SAME in 96-100% of a genre's beats, the kick had 2-4 patterns, every intro came in the same way. New sounds on the same rhythm still sound
like the same beat. Here every beat writes its own: from the genre's grammar (where its kicks may fall, how its hats move), never from a list of
finished loops, and away from what the last beats did. The backbeat, the genre's hat feel and its number of hits stay - that IS the genre.
His Mixer decides over all of it: drums strict = plain and steady, wild = more turns; hat rolls off = none; on = in any genre."""
import random

HALF = ("trap", "drill", "phonk", "rage", "plugg")
#  how likely a kick falls on each 16th (two bars). The snare's places are left out later.
K_HALF = {3: .35, 4: .1, 6: .45, 7: .3, 10: .6, 11: .35, 12: .12, 13: .25, 14: .35, 16: .75, 19: .3, 20: .1, 22: .5, 23: .25, 26: .6, 27: .3, 29: .35, 30: .35}
K_FULL = {2: .2, 3: .25, 6: .35, 7: .55, 9: .3, 10: .7, 11: .3, 13: .25, 14: .35, 15: .25, 16: .9, 18: .2, 19: .25, 22: .4, 23: .5, 25: .3, 26: .65, 27: .3, 29: .25, 30: .35, 31: .2}
KICKS = {"trap": (3, 5), "drill": (3, 5), "phonk": (3, 6), "rage": (3, 6), "plugg": (2, 4), "g-funk": (4, 6), "boom bap": (4, 6), "hip hop": (4, 6), "lo-fi": (3, 5), "r&b": (3, 5), "pop": (4, 6)}
#  how the time hand moves (steps of 48 a bar), and which ways each genre knows
WAYS = {"eighths": tuple(range(0, 48, 6)), "sixteenths": tuple(range(0, 48, 3)), "quarters": (0, 12, 24, 36), "offs": (6, 18, 30, 42),
        "gallop": (0, 6, 9, 12, 18, 21, 24, 30, 33, 36, 42, 45), "triplets": tuple(range(0, 48, 4)), "tresillo": (0, 9, 18, 24, 33, 42), "lope": (0, 9, 12, 21, 24, 33, 36, 45),
        "lean": (0, 6, 12, 18, 21, 24, 30, 36, 42), "push": (0, 6, 12, 18, 21, 24, 30, 36, 42, 45)}   # eighths with one light 16th that leads into the three, and into the one too
HATS = {"trap": dict(eighths=5, gallop=1, sixteenths=1.5, triplets=.7), "phonk": dict(eighths=4, gallop=1, offs=.7, sixteenths=1, tresillo=.7),
        "rage": dict(sixteenths=4, gallop=2, triplets=1), "plugg": dict(quarters=4, offs=3, lope=.3), "g-funk": dict(sixteenths=4, gallop=1.5, lope=1, eighths=1),
        "boom bap": dict(eighths=5, lope=1, quarters=1, gallop=.7), "hip hop": dict(eighths=5, lope=1, gallop=1, quarters=.8), "lo-fi": dict(eighths=4, quarters=1.5, lope=1, offs=.8),
        "r&b": dict(eighths=3, offs=2, quarters=1, lope=.8), "pop": dict(eighths=3, offs=1.5, sixteenths=1, gallop=.5)}
#  version 42: in the measured boom bap songs every eighth is played, the ones between the beats too; a hat on the beats alone is the exception
HATS42 = {"boom bap": dict(eighths=6, lope=1, gallop=.5, quarters=.25)}
OPEN = ((42, 1), (42, 3), (30, 1), (18, 1), (6, 0), (18, 0), (42, 0), None, None)          # (step, which bar of four it falls in: 1 = every 2nd bar, 3 = the 4th)
FILLS = ("snare4", "snare2", "trip", "hole", "kicks", "none", "hats", "drag")
INTROS = {"both": 3, "chords": 2, "build": 3, "drums": 2, "bass": 2, "melody": 2}
CRASH = ("hook", "hook", "phrases", "half", "none")


def _kick(r, g, snare):
    """A two-bar kick line: the one, then hits drawn from where the genre puts them; often bar two answers bar one instead of being new."""
    if g == "pop" and r.random() < 0.3:
        k = {0, 8, 16, 24} | ({4, 12, 20, 28} if r.random() < 0.4 else set())
        return tuple(sorted(k | ({r.choice((11, 14, 27, 30))} if r.random() < 0.6 else set())))
    w = dict(K_HALF if g in HALF else K_FULL)
    for s in snare:
        for x in (s - 1, s, s + 1) if g not in HALF else (s,):
            w.pop(x, None)
    lo, hi = KICKS.get(g, (4, 6))
    n, k = r.randint(lo, hi), {0}
    if 16 in w and r.random() < w.pop(16):
        k.add(16)
    if r.random() < 0.4:                                                      # call and answer: bar two is bar one with its end changed
        one = {0}
        while len(one) < max(2, n // 2) and any(x < 16 for x in w):
            x = r.choices([x for x in w if x < 16], [w[x] for x in w if x < 16])[0]
            one.add(x)
            w.pop(x)
        k |= one | {x + 16 for x in one if x + 16 not in snare}
        tail = [x for x in w if x >= 22]
        if tail and len(k) < hi:
            k.add(r.choices(tail, [w[x] for x in tail])[0])
    while len(k) < n and w:
        x = r.choices(list(w), list(w.values()))[0]
        w.pop(x)
        if x - 1 in k and x - 2 in k or x + 1 in k and x + 2 in k or (x - 1 in k or x + 1 in k) and r.random() < 0.6:
            continue
        k.add(x)
    return tuple(sorted(k))


# ---- variety 24 (23 Dec, MooNxShaDoOW: "drums must be played logically like humans would ... a well structured rhythm according to genre and subgenre").
# Measured on all 35 genres and styles: in 35-50% of the verse bars of trap, drill, boom bap, lo-fi and r&b the kick played ONCE or not at all (1.6-1.7 hits a bar).
# Producers' guides give 2-4 kicks a bar for boom bap (steps 1, 8, 11 is the textbook bar) and three for a half-time trap bar (1, 7, 11) - audio.com/blog/drum-patterns,
# native-instruments.com what-is-boom-bap, beatstorapon.com how-to-make-a-boom-bap-beat. So: a line is a sentence of four bars - say it, answer it, say it, turn it -
# with enough hits to carry the genre; the verse plays the same sentence with its smallest words left out, never bare.
#  how much each 16th of ONE bar wants a kick (0 is the one, always there)
BEAT = {"full": {2: .25, 3: .3, 6: .45, 7: .85, 8: .5, 9: .3, 10: 1.0, 11: .25, 14: .45, 15: .35},          # snare on 2 and 4
        "half": {2: .15, 3: .5, 4: .12, 6: .95, 7: .35, 10: 1.0, 11: .5, 12: .2, 13: .3, 14: .6},             # snare on 3
        "drill": {3: .55, 4: .1, 6: .7, 7: .35, 10: .75, 11: .5, 13: .4, 14: .6}, "soft": {3: .25, 6: .4, 7: .75, 8: .35, 10: 1.0, 14: .35, 15: .25}}
#  genre: (its grid, hits in two bars of the hook, of the verse)
LINE = {"trap": ("half", (5, 7), (4, 5)), "rage": ("half", (5, 8), (4, 6)), "phonk": ("half", (5, 7), (4, 6)), "drill": ("drill", (4, 6), (4, 5)), "plugg": ("half", (4, 5), (3, 4)),
        "boom bap": ("full", (5, 7), (4, 6)), "hip hop": ("full", (5, 7), (4, 6)), "g-funk": ("full", (5, 7), (4, 6)), "lo-fi": ("soft", (4, 6), (4, 5)),
        "r&b": ("soft", (4, 6), (4, 5)), "pop": ("full", (5, 7), (4, 6))}
LINE41 = {"g-funk": ("full", (7, 9), (5, 7))}                                  # version 41: 7 of its 9 real songs have 3 to 4.5 kicks a bar, ours had 2.2 (gfunk.py)
LINE43 = {"g-funk": ("full", (7, 9), (6, 7)), "jazzhop": ("full", (6, 8), (5, 6))}                                # version 43: jazzhop stands on boom bap drums, its songs have 3.5 to 4 kicks a bar; lo-fi's line was too thin. A g-funk verse eases off, but keeps the three kicks a bar its songs have
SAYS = {"answer": 5, "echo": 2, "own": 2}                                     # bar two: the same start with another end / the same bar, a word more or less / new


def size(genre, style=""):
    """A genre's grid and how many kicks its two bars have, as this version of the studio knows it (a few styles have their own)."""
    import tuning
    if tuning.now() >= 43 and (style or genre) in LINE43:
        return LINE43[style or genre]
    return (LINE41.get(genre) if tuning.now() >= 41 else None) or LINE.get(genre) or LINE["hip hop"]


def _bar_line(r, w, n, start=(0,)):
    """n kicks in one bar: the genre's strong places first, no three in a row, two next to each other only now and then (a foot can, but it is a statement)."""
    k, w = set(start), {x: v for x, v in w.items() if x not in start}
    if len(k) < n and r.random() < .75:                                       # the push every head nods to: one of the two strongest places
        top = sorted(w, key=w.get)[-2:]
        k.add(r.choices(top, [w[x] for x in top])[0])
    for _ in range(40):
        left = [x for x in w if x not in k]
        if len(k) >= n or not left:
            break
        x = r.choices(left, [w[y] for y in left])[0]
        side = [y for y in (x - 1, x + 1) if y in k]
        if side and (len(side) == 2 or any(y + d in k for y in side for d in (-1, 1) if y + d != x) or any((y, y + 1) in zip(sorted(k), sorted(k)[1:]) for y in k) or r.random() > .3):
            continue
        k.add(x)
    return k


# 24 Dec, variety 34: pop had the kick lines of rap (the one, a hole, two late hits) at twice rap's speed - it stumbled. Pop's foot is steady: every beat, or
# the one and the three with at most a push into the next.
FLOOR = tuple(range(0, 32, 4))
STEADY = ((0, 8, 16, 24), (0, 8, 10, 16, 24, 26), (0, 8, 14, 16, 24, 30), (0, 8, 16, 24, 30), (0, 8, 10, 16, 24), (0, 6, 8, 16, 22, 24), (0, 8, 11, 16, 24, 27), (0, 8, 14, 16, 24))


CALM = ((0, 8, 16, 24), (0, 8, 16, 24), (0, 8, 16, 24, 26), (0, 8, 16, 24, 30), (0, 8, 16, 22, 24))   # variety 35: at most one push in two bars


def _steady(r, fast, calm=False):
    import tuning
    k = FLOOR if r.random() < tuning.get("kick.floor_fast" if fast else "kick.floor_slow", "pop") else r.choice(CALM if calm else STEADY)
    t = [x for x in (30, 27, 22, 14) if x not in k and x - 1 not in k and x + 1 not in k]
    return {"kick": k, "kick_turn": tuple(sorted(set(k) | set(t[:1]))) if t else k}


def sentence(genre, seed, snare=(8, 24), last=(), steady=None, style=""):
    """The kick line of this beat, away from the ones the last beats of the genre had."""
    old = [set(((x or {}).get("groove") or {}).get("kick") or ()) for x in list(last or ())[:8]]
    best = None
    for i in range(6 if old else 1):
        r_ = random.Random(f"{seed or 1}:{genre}:sentence{i}")
        G = _steady(r_, steady.startswith("fast"), steady.endswith("calm")) if steady else _sentence(genre, r_, snare, style)
        k = set(G["kick"])
        near = max([len(k & o) / max(1, len(k | o)) * .93 ** j for j, o in enumerate(old) if o] or [0.0])
        if best is None or near < best[0] - 1e-9:
            best = (near, G)
    return best[1]


def _sentence(genre, r, snare, style=""):
    """-> {"kick", "kick_turn"}: two bars, and the same two bars with the end turned (every fourth bar)."""
    if genre == "pop" and r.random() < .3:
        k = tuple(sorted({0, 8, 16, 24} | ({4, 12, 20, 28} if r.random() < .5 else set())))
        t = r.choice((14, 15, 11)) + 16
        return {"kick": k, "kick_turn": tuple(sorted(set(k) | {t}))}
    grid, (lo, hi), _v = size(genre, style)
    import tuning
    want = tuning.over("style", style if tuning.now() >= 43 and style in LINE43 else genre, {}).get("beat")                        # what real songs of the genre say (tuning.py), else the guides' table
    want = {int(x): float(v) for x, v in want.items()} if want else BEAT[grid]
    of = lambda b: {x: v for x, v in want.items() if x + 16 * b not in snare}
    n = r.randint(lo, hi)
    a = _bar_line(r, of(0), (n + r.randint(0, 1)) // 2)
    how = r.choices(list(SAYS), list(SAYS.values()))[0]
    nb = max(2, n - len(a))
    if how == "answer":
        b = _bar_line(r, {x: v for x, v in of(1).items() if x > 8 or x in a}, nb, tuple(x for x in a if x < 8 and (x + 16) not in snare))
        if b == a:
            b = _bar_line(r, {x: v for x, v in of(1).items() if x > 8 and x not in a}, len(b), tuple(x for x in a if x < 8))
    elif how == "echo":
        b = {x for x in a if x + 16 not in snare}
        tail = [x for x in of(1) if x > 8 and x not in b and x - 1 not in b and x + 1 not in b]
        if tail:
            b.add(r.choice(tail))
    else:
        b = _bar_line(r, of(1), nb)
        if grid in ("drill", "soft") and len(b) >= 3 and r.random() < .3:     # the one left out in the second bar: the bass has it
            b.discard(0)
    turn = set(b)
    pick = [x for x in (14, 15, 13, 11) if x not in turn and x + 16 not in snare and x - 1 not in turn and x + 1 not in turn]
    late = [x for x in turn if x > 8]
    if pick and (not late or r.random() < .7):
        turn.add(pick[0] if r.random() < .6 else r.choice(pick))              # a pickup into the next line
    elif late:
        turn.discard(r.choice(late))
    def two(x):
        k = a | {y + 16 for y in x}
        for y in sorted(k):                                                   # never three in a row, over the bar line either (the line loops)
            if y in k and (y + 1) % 32 in k and (y + 2) % 32 in k:
                k.discard((y + 1) % 32 if (y + 1) % 16 else y)
        return tuple(sorted(k))
    return {"kick": two(b), "kick_turn": two(turn)}


def ease(genre, r, G, style=""):
    """The verse's version of G's line: its least important hits left out until it is the verse's size, both bars keep a beat of their own (plugg may have one with a single hit)."""
    import tuning
    grid, _h, (lo, hi) = size(genre, style)
    k, w = set(G["kick"]), BEAT[grid]
    if tuning.now() >= 43 and style in LINE43:
        w = {int(x): float(v) for x, v in (tuning.over("style", style, {}).get("beat") or w).items()}
    elif genre in LINE41:
        if tuning.now() >= 41:                                                # what its songs say counts here too
            w = {int(x): float(v) for x, v in (tuning.over("style", genre, {}).get("beat") or w).items()}
    least = 1 if genre == "plugg" else 2
    goal = r.randint(lo, hi) if len(k) <= 8 else len(k) - 2                    # a style with a full line of its own only eases off
    while len(k) > max(goal, len(G["kick"]) - 2):
        can = [x for x in k if x % 16 and sum(y // 16 == x // 16 for y in k) > least]
        if not can:
            break
        k.discard(min(can, key=lambda x: w.get(x % 16, .2) * r.uniform(.6, 1.4)))
    out = set(G["kick"]) - k
    turn = set(G.get("kick_turn") or G["kick"])
    t = {x for x in turn if x not in out}
    return tuple(sorted(k)), tuple(sorted(t if sum(x >= 16 for x in t) >= least else turn))


def lock(S):
    """A bass player and a kick are one hand and one foot of the same idea. Measured 23 Dec: in r&b, neo soul, g-funk and synth-pop the bass hit a 16th BESIDE
    15-30% of the kicks - together they stumbled ("parts sound like they don't belong together"). A bass note that close to a kick now lands on it; notes on
    the one, notes of its own places and little runs (another bass note is already on that kick) stay. -> how many moved"""
    if S.inst.get("bass") == "808" or not S.notes.get("bass"):
        return 0
    K, s16, bar, n_ = sorted(t for t, p, _ in S.drums if p == "kick"), S.bar_s / 16, S.bar_s, 0
    B = sorted(S.notes["bass"], key=lambda n: n[0])
    on = [n[0] for n in B]
    art = dict((getattr(S, "art", None) or {}).get("bass") or {})
    for i, n in enumerate(B):
        t = n[0]
        near = min(K, key=lambda k: abs(k - t), default=None)
        if near is None or not .012 < abs(near - t) < 1.35 * s16 or (t + .02) % bar < .05:
            continue
        if any(j != i and abs(x - near) < .6 * s16 for j, x in enumerate(on)):
            continue
        if near > t and i + 1 < len(B) and on[i + 1] - near < .9 * s16 or near < t and i and near - on[i - 1] < .9 * s16:
            continue
        if int((t + .01) / bar) != int((near + .01) / bar):                   # its chord belongs to its own bar
            continue
        end = t + n[2]
        B[i] = (near, n[1], max(.08, end - near)) + tuple(n[3:])
        if near < t and i and B[i - 1][0] + B[i - 1][2] > near:               # one string: the note before it lets go in time
            p = B[i - 1]
            B[i - 1] = (p[0], p[1], max(.06, near - p[0] - .01)) + tuple(p[3:])
        a = art.pop(round(t, 3), None)                                        # its slide / finger goes with it
        if a:
            art[round(near, 3)] = a
        on[i] = near
        n_ += abs(near - t) > .03
    S.notes["bass"] = B
    if getattr(S, "art", None) and "bass" in S.art:
        S.art = dict(S.art, bass=art)
    return n_


def hands(S):
    """Nobody has three hands: where a stick, a snare and a small drum fall together, the stick rests (or the small drum, when it's the third layer)."""
    D, out, i, n_ = sorted(S.drums), [], 0, 0
    while i < len(D):
        j = i
        while j < len(D) and D[j][0] - D[i][0] < .022:
            j += 1
        g = D[i:j]
        P = {("snare" if p == "clap" else p) for _, p, _ in g} & {"snare", "hat", "ohat", "rim", "perc", "crash"}
        while len(P) > 2:
            x = next(p for p in ("hat", "ohat", "rim", "perc", "crash") if p in P)
            P.discard(x)
            g = [n for n in g if n[1] != x]
            n_ += 1
        out += g
        i = j
    S.drums = out
    return n_


def ends(S, seed):
    """A section never just stops: when its last bar is only the loop again, the hands turn it - the open hat lifts, or two soft snares lead over. Every hook the same way."""
    r0, bar = seed or 1, S.bar_s
    s = bar / 48
    n_ = 0
    has = {p for _, p, _ in S.drums}
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        if kind not in ("verse", "hook") or nb < 4:
            continue
        see = lambda b: frozenset((p, round((t - b * bar) / s / 1.5)) for t, p, _ in S.drums if p not in ("cowbell", "scratch", "chop") and b * bar - .03 <= t < (b + 1) * bar - .03)
        b = b0 + nb - 1
        if see(b) != see(b - 2) or not see(b):
            continue
        r = random.Random(f"{r0}:end:{kind if kind == 'hook' else name}")
        way = r.choice(((getattr(S, "design", None) or {}).get("drum_ways") or {}).get("end") or ("lift", "lead", "lead", "drag"))
        cut = lambda a, *ps: [n for n in S.drums if not (n[1] in ps and b * bar + a * s - .02 <= n[0] < (b + 1) * bar - .03)]
        at = lambda st: b * bar + st * s
        if way == "lift" and "hat" in has:
            S.drums = cut(42, "hat", "ohat") + [(at(42), "ohat", .5)]
        elif way == "drag":
            S.drums = cut(40, "hat", "ohat") + [(at(42), "snare", .3), (at(45), "snare", .55)]
        else:
            S.drums = cut(38, "hat", "ohat") + [(at(39), "snare", .36), (at(45), "snare", .58)]
        n_ += 1
    S.drums.sort(key=lambda n: n[0])
    return n_


# the snare around the backbeat (23 Dec, MooNxShaDoOW: "drum pattern snares too"): {bar of four: [(step of 48, strength)]}. The backbeat itself is the genre.
SN_HALF = {"plain": {}, "late two": {1: [(42, .5)]}, "pull": {3: [(36, .55), (42, .45)]}, "double": {1: [(27, .38)], 3: [(27, .38)]}, "lead in": {3: [(18, .34), (21, .44)]},
           "answer": {1: [(45, .42)], 3: [(39, .38), (45, .5)]}, "skip": {3: [(33, .5)]}, "triplet": {3: [(40, .38), (44, .48)]}, "early": {1: [(15, .36)], 3: [(15, .36), (42, .44)]},
           "call": {0: [(42, .34)], 2: [(42, .34)], 3: [(36, .5)]}}
SN_FULL = {"plain": {}, "ghosts": {0: [(21, .26)], 1: [(21, .26), (45, .28)], 2: [(21, .26)], 3: [(33, .26), (45, .3)]}, "push": {1: [(33, .4)], 3: [(33, .4)]}, "turn": {3: [(42, .42), (45, .5)]},
           "drag": {1: [(9, .24)], 3: [(9, .24), (33, .28)]}, "early": {3: [(30, .44)]}, "late": {1: [(42, .34)], 3: [(42, .34)]}, "shuffle": {0: [(9, .24)], 1: [(27, .26)], 2: [(9, .24)], 3: [(27, .26), (45, .34)]}}
SN_LIKES = {"trap": ("late two", "pull", "double", "lead in", "answer", "triplet", "plain"), "drill": ("double", "answer", "early", "plain", "lead in", "triplet"),
            "phonk": ("plain", "late two", "pull", "call", "skip"), "rage": ("plain", "late two", "pull", "answer", "triplet"), "plugg": ("double", "early", "call", "answer", "skip", "late two"),
            "boom bap": ("ghosts", "push", "drag", "shuffle", "early", "late"), "hip hop": ("ghosts", "push", "turn", "early", "late", "plain"), "g-funk": ("ghosts", "plain", "late", "shuffle", "turn"),
            "lo-fi": ("ghosts", "drag", "plain", "shuffle", "late"), "r&b": ("plain", "ghosts", "late", "drag"), "pop": ("plain", "turn", "push", "late")}

#  version 43: uk drill's counter-snares, quieter than the backbeat and never on beat 3 of the second bar (its late snare would be lost)
SN43 = {"uk drill": {"counter 6": {0: [(18, .42)], 2: [(18, .42)]}, "counter 14": {0: [(42, .42)], 2: [(42, .42)]}, "counter 22": {1: [(18, .42)], 3: [(18, .42)]},
                     "counter 6 22": {0: [(18, .38)], 1: [(18, .42)], 2: [(18, .38)], 3: [(18, .42)]}, "counter 14 22": {0: [(42, .38)], 1: [(18, .42)], 2: [(42, .38)], 3: [(18, .42)]},
                     "counter 6 30": {0: [(18, .42)], 1: [(42, .36)], 2: [(18, .42)], 3: [(42, .36)]}, "counter 14 end": {0: [(42, .42)], 2: [(42, .42)], 3: [(42, .36), (45, .46)]}}}


# drill's hats: 3+3+2 is the genre, but not one fixed bar - (bar 1, bar 2) lines, most hits on the 3+3+2 grid
#  version 71: ny drill had no soft counter-snare in every fifth beat. Guides: quiet ghosts between the two main hits; never on beat three of the second bar
SN71 = {"ny drill": {"ghost 5": {1: [(15, .38)], 3: [(15, .38)]}, "ghost 5 14": {1: [(15, .34), (42, .32)], 3: [(15, .34), (42, .32)]}, "ghost 14": {1: [(42, .38)], 3: [(42, .38)]},
                     "ghost 2 14": {0: [(42, .36)], 1: [(6, .34)], 2: [(42, .36)], 3: [(6, .34)]}, "ghost 6": {0: [(42, .36)], 1: [(18, .38)], 3: [(18, .38)]},
                     "ghost 5 6": {1: [(15, .3), (18, .38)], 3: [(15, .3), (18, .38)]}}}
DRILL = {"classic": ((0, 9, 18, 24, 33, 42), (0, 9, 18, 24, 33, 42)), "rolling": ((0, 9, 18, 24, 33, 42), (0, 9, 18, 27, 36, 42)), "held": ((0, 9, 18, 24, 33), (0, 9, 18, 24, 42)),
         "skip": ((0, 9, 24, 33, 42), (0, 9, 18, 33, 42)), "push": ((0, 9, 18, 24, 30, 42), (0, 9, 18, 24, 33, 42)), "lean": ((0, 9, 18, 24, 33, 39), (0, 9, 18, 24, 33, 42)),
         "ghost": ((0, 6, 9, 18, 24, 33, 42), (0, 9, 18, 24, 33, 42, 45)), "answer": ((0, 9, 18, 24, 33, 42), (0, 9, 18, 24)), "late": ((9, 18, 24, 33, 42), (0, 9, 18, 24, 33, 42))}


EIGHTHS43 = ("modern west coast",)                                            # version 43: a straight, simple hat; no sixteenths between


def few_hats(G, seed, last=(), style=""):
    """A genre with few hats (plugg, Detroit, West Coast) had three lines in all: now one or two quiet strokes of this beat's own beside them."""
    if len(G["hats"]) > 4:
        return G
    r = random.Random(f"{seed or 1}:few-hats")
    used = [tuple(((x or {}).get("groove") or {}).get("hats") or ()) for x in list(last or ())[:6]]
    base, more = tuple(G["hats"]), (3, 9, 15, 21, 27, 33, 39, 45)
    import tuning
    if tuning.now() >= 43 and style in EIGHTHS43:
        more = tuple(x for x in range(0, 48, 6) if x not in base)
    for _ in range(12):
        s = set(base) | set(r.sample(more, r.choice((0, 1, 1, 2))))
        if len(base) == 4 and r.random() < .3:
            s.discard(r.choice(base[1:]))
        if tuple(sorted(s)) not in used:
            break
    G["hats"] = tuple(sorted(s))
    return G


def steady_band(G, seed):
    """Pop's hats play eighths (a single sixteenth at 120 is a stumble, not a groove) and its verse keeps the foot: the same line, or the one and the three."""
    r = random.Random(f"{seed or 1}:steady")
    h = [x for x in G["hats"] if x % 6 == 0]
    G["hats"] = tuple(h if len(h) >= 4 else (6, 18, 30, 42))
    k = set(G["kick"])
    G["kick_verse"] = tuple(sorted(k)) if r.random() < .5 or not {0, 8, 16, 24} <= k else (0, 8, 16, 24)
    G["verse_turn"] = tuple(sorted(set(G["kick_verse"]) | (set(G.get("kick_turn") or k) - k)))
    G["rolls"] = []
    return G


def drill_hats(seed, last=()):
    r = random.Random(f"{seed or 1}:drill-hats")
    used = [((x or {}).get("groove") or {}).get("drill", {}).get("name") for x in list(last or ())[:5]]
    name = r.choice([k for k in DRILL if k not in used] or list(DRILL))
    return {"name": name, "bars": [list(x) for x in DRILL[name]], "acc": r.choice(("pairs", "pairs", "first", "level")), "into": round(r.uniform(.15, .55), 2), "roll": r.choice((2, 1.5, 3, 2, 4))}


def snares(genre, seed, main, feel=None, last=(), style="", kick=()):
    """This beat's snare line: the backbeat of the genre (main) and its own hits around it, not the way the last beats did it."""
    F, r = feel or {}, random.Random(f"{seed or 1}:snares")
    half = max(len(main[0]), len(main[1])) == 1
    import tuning
    pool = SN_HALF if half else SN_FULL
    own = {**SN43, **(SN71 if tuning.now() >= 71 else {})}
    if half and style in own and tuning.now() >= 43:                         # a pickup under a kick is lost: only the places this beat's kick leaves free
        free = {k: {b: [x for x in h if x[0] // 3 + 16 * (b % 2) not in kick] for b, h in bars.items()} for k, bars in own[style].items()}
        pool = {k: bars for k, bars in free.items() if (bars.get(3) if style in SN71 else any(bars.values()))} or {"plain": {}}   # (a verse only plays the fourth bar's)
    likes = [k for k in SN_LIKES.get(genre, tuple(pool)) if k in pool] or list(pool)
    if F.get("drums") == "strict" or max(len(main[0]), len(main[1])) == 3:    # three snares a bar ARE the pattern (bounce, jerk): more on top was clutter
        return {"name": "plain", "adds": {}}
    used = [((x or {}).get("snares") or {}).get("name") for x in list(last or ())[:max(1, len(likes) - 2)]]
    name = r.choice([k for k in likes if k not in used and not (k == "plain" and F.get("drums") == "wild")] or likes)
    adds = {}
    for b, hits in pool[name].items():
        keep = [(s, round(v * r.uniform(.88, 1.1), 2)) for s, v in hits if all(abs(s - m) > 2 for m in main[b % 2])]
        if keep:
            adds[b] = keep
    if F.get("drums") == "wild":
        adds.setdefault(3, []).append((r.choice((30, 39, 45)) if half else r.choice((27, 42, 45)), .45))
    return {"name": name, "adds": adds}


def _simpler(r, k):
    """The verse's version of the hook's kick: one or two hits less or moved - a drummer keeps his pattern and eases off."""
    k = list(k)
    for _ in range(r.choice((1, 1, 2))):
        inner = [x for x in k if x not in (0, 16)]
        if len(k) > 3 and inner:
            k.remove(r.choice(inner))
    return tuple(k)


def _way(r, g, strict, wild):
    import tuning
    steady = HATS42.get(g) if tuning.now() >= 42 else None
    w = steady or HATS.get(g) or HATS["hip hop"]
    name = r.choices(list(w), list(w.values()))[0]
    s = list(WAYS[name])
    n_out = 0 if strict or len(s) < 6 else r.choice(((0, 0, 1, 1, 1) if steady else (0, 1, 1, 2, 2)) if len(s) < 12 else (1, 2, 3, 4))
    for _ in range(n_out):                                                    # a stroke left out, the same one all the way: that's its hook
        s.remove(r.choice([x for x in s if x % 24]))
    if not strict and name in ("eighths", "quarters", "offs", "lope") and g != "plugg":
        for x in r.sample((3, 9, 15, 21, 27, 33, 39, 45), r.choice((0, 1, 1, 2)) + wild):
            s.append(x)
    return name, tuple(sorted(set(s)))


def write(genre, seed, snare=(8, 24), feel=None, last=()):
    """This beat's groove. snare: its places (16ths of two bars). last: the design of the genre's last beats, newest first."""
    F, r = feel or {}, random.Random(f"{seed or 1}:groove")
    strict, wild = F.get("drums") == "strict", F.get("drums") == "wild"
    fam = genre in HALF or genre == "hip hop"
    rolls_on = {"on": True, "off": False}.get(F.get("hat_rolls"), fam and not strict)
    best = None
    for _ in range(8):                                                        # a few ideas; the one least like the last beats is kept
        name, hats = _way(r, genre, strict, wild)
        n_r = 0 if not rolls_on else r.choice((2, 2, 3)) + wild if genre == "trap" else r.choice((1, 1, 2)) + wild
        G = {"kick": _kick(r, genre, snare), "way": name, "hats": hats, "acc": r.choice(("beat", "beat", "beat", "off", "level")), "open": r.choice(OPEN),
             "rolls": [[r.choice((1, 3, 3)), r.choice((18, 30, 36, 42, 42)), r.choice((2, 2, 1.5, 3, 4) if genre != "plugg" else (4, 3, 2))] for _ in range(n_r)],
             "fill": "none" if strict else r.choice(FILLS), "fill_every": r.choice((1, 2, 2, 4)) if wild else r.choice((2, 2, 4)),
             "light": r.choice(((0, 12, 24, 36), (0, 24), (6, 18, 30, 42), (12, 36))), "intro": r.choices(list(INTROS), list(INTROS.values()))[0],
             "crash": r.choice(CRASH), "stab": r.choice(((0, 6, 12), (0, 6), (0, 3, 6, 12), (0, 10), (2, 10), (0, 6, 10), (4, 12), (0, 7, 14), (6, 14), (0, 3, 8, 11)))}
        near = 0.0
        for i, o in enumerate([x for x in (last or ()) if (x or {}).get("groove")][:6]):
            p, k = o["groove"], 0.75 ** i
            a, b = set(G["kick"]), set(p.get("kick") or ())
            near += k * (2.0 * len(a & b) / max(1, len(a | b)) + (set(G["hats"]) == set(p.get("hats") or ())) + 0.4 * (G["way"] == p.get("way")) + 0.6 * (G["fill"] == p.get("fill"))
                         + 0.6 * (G["intro"] == p.get("intro")) + 0.5 * (list(G["open"] or ()) == list(p.get("open") or ())) + 0.3 * (G["crash"] == p.get("crash")) + 0.3 * (list(G["stab"]) == list(p.get("stab") or ())))
        if best is None or near < best[0]:
            best = (near, G)
    G = best[1]
    G["kick_verse"] = G["kick"] if strict else _simpler(r, G["kick"])
    return G


def bar(G, section, bar_i, last, rng, density=2, hat16=False, role="normal"):
    """The time hand's part of one bar: [(part, step, vel)], and whether this phrase ends in a fill."""
    hook = section.startswith("hook")
    if density == 1:
        return [("hat", h, 0.4) for h in G["light"]], False
    s = list(G["hats"])
    if hat16 and G["way"] == "eighths":                                       # slow tempo: 8ths would drag
        s = sorted(set(s) | {x for x in range(3, 48, 6) if (x * 7 + len(G["hats"])) % 5})
    if not hook and role in ("light", "soft8"):
        s = [x for x in s if x % (12 if role == "light" else 6) == 0] or s
    elif not hook and len(s) > 12:                                            # the 16ths are for the hooks
        s = [x for x in s if x % 6 == 0 or (x * 5 + len(s)) % 7 == 0]
    H = []
    for x in s:
        on, eighth = x % 12 == 0, x % 6 == 0
        v = {"beat": 0.78 if on else 0.52 if eighth else 0.32, "off": 0.5 if on else 0.72 if eighth else 0.32, "level": 0.6 if eighth else 0.42}[G["acc"]]
        H.append(("hat", x, v * (1.0 if hook else 0.82)))
    pos = bar_i % 4
    for k, at, rate in G["rolls"]:
        if pos == k and (hook or k == 3) or (last and k == 3):
            end = min(48, at + (12 if at < 36 else 48))
            H = [h for h in H if not at <= h[1] < end]
            x, n = float(at), 0
            while x < end - 0.4:
                H.append(("hat", x, min(0.75, 0.34 + 0.4 * (x - at) / max(6, end - at)) * (1.0 if n % 2 == 0 else 0.8)))
                x, n = x + rate, n + 1
    if hook and G["open"]:
        st, when = G["open"]
        if (when == 0 and bar_i % 2 == 0) or (when == 1 and bar_i % 2 == 1) or (when == 3 and pos == 3):
            H.append(("ohat", st, 0.45))
    return H, bool(last and not hook and ((bar_i + 1) // 4) % max(1, G["fill_every"]) == 0)


def fill(kind, H):
    """The end of a phrase, this beat's way."""
    cut = lambda at, *ps: [h for h in H if h[1] < at or (ps and h[0] not in ps)]
    if kind == "snare4":
        return cut(36) + [("snare", s, 0.45 + 0.12 * i) for i, s in enumerate((36, 39, 42, 45))]
    if kind == "snare2":
        return cut(39) + [("snare", 39, 0.5), ("snare", 45, 0.72)]
    if kind == "trip":
        return cut(36) + [("snare", s, 0.42 + 0.14 * i) for i, s in enumerate((36, 40, 44))]
    if kind == "drag":
        return cut(40, "hat", "kick", "ohat") + [("snare", 42, 0.3), ("snare", 43.5, 0.36), ("snare", 45, 0.6)]
    if kind == "hole":                                                        # everybody stops for a beat
        return cut(36)
    if kind == "kicks":
        return cut(36, "hat", "ohat", "snare", "clap") + [("kick", 36, 0.8), ("kick", 42, 0.7), ("kick", 45, 0.85)]
    if kind == "hats":
        return cut(36, "kick", "snare", "clap") + [("hat", 36 + i * 1.5, 0.3 + 0.05 * i) for i in range(8)]
    return H


def intro(S, way):
    """Who opens the beat. Works on the finished notes: nothing new is made up, parts come in at other moments."""
    name, b0, nb = S.sections[0]
    if not name.startswith("intro") or nb < 4:
        return "both"
    T, e = S.bar_s, 0.03
    end = (b0 + nb) * T
    half = (b0 + nb // 2) * T
    here = lambda n: n[0] < end - e
    has = [p for p in ("lead", "counter", "arp", "double", "pad", "chords") if any(here(n) for n in S.notes.get(p) or [])]
    drop = lambda p, until: S.notes.__setitem__(p, [n for n in S.notes[p] if not n[0] < until - e])
    bed = [p for p in ("chords", "pad", "double") if p in has]
    if way == "chords" and bed and "lead" in has:
        drop("lead", end)
    elif way == "melody" and "lead" in has and bed:
        L = sorted(n for n in S.notes["lead"] if here(n))
        if len(L) >= 4 and L[0][0] < T and max((b[0] - a[0] - a[2] for a, b in zip(L, L[1:]) if a[0] < half), default=9) < 0.9 * T:
            for p in bed:
                drop(p, half)
        else:
            way = "both"
    elif way == "build" and len(has) >= 2:
        order = (["chords"] if "chords" in has else []) + [p for p in ("lead", "pad", "arp", "double", "counter") if p in has]
        for i, p in enumerate(order[1:], start=1):
            drop(p, (b0 + (nb * i) // len(order)) * T)
    elif way == "drums":
        v = next((b for n, b, m in S.sections if n.startswith("verse") and m >= nb // 2), None)
        if v is None:
            return "both"
        S.drums = [d for d in S.drums if not half - e <= d[0] < end - e] + [(t - (v - b0 - nb // 2) * T, p, q * 0.85) for t, p, q in S.drums
                                                                           if v * T - e <= t < (v + nb - nb // 2) * T - e and p != "crash" and p != "kick"]
        S.drums.sort(key=lambda d: d[0])
    elif way == "bass":
        h = next((b for n, b, m in S.sections if n.startswith("hook") and m >= nb), None)
        if h is None or not S.notes.get("bass"):
            return "both"
        a = nb // 2
        S.notes["bass"] = sorted(S.notes["bass"] + [(n[0] - (h - b0) * T, n[1], min(n[2], end - (n[0] - (h - b0) * T)), n[3] * 0.8) + tuple(n[4:]) for n in S.notes["bass"]
                                                    if (h + a) * T - e <= n[0] < (h + nb) * T - e], key=lambda n: n[0])
    else:
        return "both"
    return way


# x . . . x . . . x . . . x . . .     no treasure here, only a kick drum.
