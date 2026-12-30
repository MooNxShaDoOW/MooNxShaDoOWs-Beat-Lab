"""One feel for the whole band (version 71). The last look at the finished notes, before the beat is played.

Counted on 208 composed beats, 16 of each of 13 genres and styles:
  - house: bass, kick and hand drums swing, chords, arps and rims were written straight: on the sixteenths they share the stabs came 28 to 30 ms ahead of the bass.
    The same in swung neo soul, r&b, lo-fi, boom bap and hip hop wherever a later hand wrote on the plain grid: whole parts straight, 15 to 60 ms ahead of the drums
  - chord_ways.py writes the chords again after the players had them: 73 of 100 piano chords were struck in one instant, three of four with one strength for every key
  - a note of the old chord rang up to a quarter second into the new one, a semitone beside it (g-funk 13 of 100 changes, r&b 4)

swing()  a part that is straight where the drums swing goes along with them (g-funk's figures are written in their place: left alone)
hands()  a struck chord is rolled by a few ms, a guitar strummed, and the top note sings over the inner ones, with the numbers the players had (composer.humanize)
clear()  the clashing note lets go just after the new chord is there, as a pedal is changed; everything else rings on

Trap, drill and the others on the grid have no swing to follow; club stabs are one sampled sound and stay in one piece.
Sources: https://www.attackmagazine.com/technique/beat-dissected/90s-house/ (one swing for the drums and the chord), https://www.attackmagazine.com/technique/tutorials/going-off-grid-what-is-swing-and-how-to-add-it/
(the same shift for lead, chops and bass), https://hub.yamaha.com/music-educators/instruments/piano/piano-pedagogy-pedaling (the pedal changes a split second after the new notes)."""
import random
import statistics

SINCE = 71
PARTS = ("chords", "lead", "counter", "arp", "double", "pad", "bass")
LEAST = .012                                                                   # a smaller swing than this (seconds) is within what a hand wanders
LIFT = .05                                                                     # the pedal is changed this long after the new chord
RINGS = .08                                                                    # an overlap shorter than this is only a legato
WIDEST = .028                                                                  # a chord stays one strike (composer._chord_groups: 30 ms)


def mine(S):
    R = getattr(S, "replay", None) or {}
    return int(R.get("variety") or 1) >= SINCE and not getattr(S, "remix", False) and not (R.get("follow") or {}).get("like")


def _strikes(ns, near=.07):
    out = []
    for n in sorted(ns, key=lambda n: (n[0], n[1])):
        if out and n[0] - out[-1][0][0] < near:
            out[-1].append(n)
        else:
            out.append([n])
    return out


def _odd(t, s16):
    """(which sixteenth, seconds past it)"""
    k = round(t / s16 - .15)
    return k, t - k * s16


def lean(S):
    """How late this beat's off sixteenths are, in seconds; 0 = straight, or its drums don't do it."""
    s16, h = S.bar_s / 16, (getattr(S, "design", None) or {}).get("house")
    if h:
        sw = float(h.get("swing") or 0) * s16                                  # (house.py has swung its feet, hands and bass by this)
        return sw if sw >= LEAST else 0.0
    sw = float(getattr(S, "swing", 0) or 0) * .5 * s16
    if sw < LEAST or getattr(S, "gf", False):
        return 0.0
    off = [x for k, x in (_odd(t, s16) for t, p, _ in S.drums if p in ("kick", "snare", "clap", "perc")) if k % 2 and x < .5 * s16]
    return sw if len(off) >= 8 and statistics.median(off) >= .6 * sw else 0.0


def _straight(groups, S, sw, big):
    """Which strikes are on the plain grid though they should swing. groups: [time of a strike]. A slot of the bar counts as straight when a good part of it is, right on the line:
    one early stroke among swung ones is a hand that wanders."""
    s16 = S.bar_s / 16
    at = [_odd(t, s16) for t in groups]
    late = statistics.median([x for k, x in at if k % 2 == 0] or [0.0])
    slots = {}
    for i, (k, x) in enumerate(at):
        if k % 2:
            slots.setdefault(k % 16, []).append((i, x - late))
    out = set()
    for q in slots.values():
        low = [(i, x) for i, x in q if x < .5 * sw]
        if low and len(low) >= .3 * len(q) and statistics.median(x for _, x in low) < .25 * sw:
            out |= {i for i, _ in low}
    near = lambda t: any(abs(b - t) < .3 * sw for b in big)
    return {i for i in out if not near(groups[i]) or near(groups[i] + sw)}     # (it lands with a drum that is straight itself: together they stay)


def swing(S):
    """-> how many strikes went along."""
    sw, n = lean(S), 0
    if not sw:
        return 0
    house = bool((S.design or {}).get("house"))
    if house:                                                                  # rims and soft snares between the beats
        for p in ("rim", "snare", "clap"):
            ts = [i for i, d in enumerate(S.drums) if d[1] == p]
            go = _straight([S.drums[i][0] for i in ts], S, sw, ())
            for j in go:
                d = S.drums[ts[j]]
                S.drums[ts[j]] = (d[0] + sw,) + tuple(d[1:])
            n += len(go)
        S.drums = sorted(S.drums, key=lambda d: d[0])
    big = [t for t, p, _ in S.drums if p in ("kick", "snare", "clap")]
    for p in PARTS:
        G = _strikes(S.notes.get(p) or [])
        go = _straight([statistics.median(n[0] for n in g) for g in G], S, sw, big) if G else ()
        if not go:
            continue
        art, new, out = dict((getattr(S, "art", None) or {}).get(p) or {}), {}, []
        start = [g[0][0] + (sw if i in go else 0) for i, g in enumerate(G)]
        for i, g in enumerate(G):
            for x in g:
                t, d = x[0] + (sw if i in go else 0), x[2]
                a = art.get(round(x[0], 3))
                if a:
                    new[round(t, 3)] = a
                if i in go and i + 1 < len(G) and x[0] + d <= G[i + 1][0][0] + .02 < t + d:   # (it ended before the next one: it still does)
                    d = max(.06, start[i + 1] - t)
                out.append((t, x[1], d) + tuple(x[3:]))
        S.notes[p] = sorted(out, key=lambda n: n[0])
        if art:
            S.art = dict(S.art, **{p: new})
        n += len(go)
    return n


def hands(S, seed):
    """-> how many chords got their hand back."""
    import chord_ways as CW
    import composer as C
    import keys as K
    import session_player as SP
    x, d = S.inst.get("chords"), getattr(S, "design", None) or {}
    who = (getattr(S, "replay", None) or {}).get("style") or S.genre
    fam, way = SP.family(x), (d.get("keys") or {}).get("way")
    if fam not in ("keys", "mallets", "guitar") or C._held(x) or (d.get("keys") or {}).get("parallel") or who in CW.CLUB and way in ("stabs", "pulse"):
        return 0
    mode = {"tight": .6, "loose": 1.3}.get(getattr(S, "player_mode", ""), 1.0)
    lo, hi = SP.technique(x).get("roll_ms") or (2, 6)
    quick = S.bpm / max(1, int(round(S.bpm / S.felt))) >= 86
    art, out, n = dict((getattr(S, "art", None) or {}).get("chords") or {}), [], 0
    for g in _strikes(S.notes.get("chords") or [], .03):
        g = sorted(g, key=lambda q: q[1])
        if len(g) < 2 or max(q[0] for q in g) - min(q[0] for q in g) > .0005:  # (already played by a hand)
            out += g
            continue
        t0, r = g[0][0], random.Random(f"{seed or 1}:hands:{K._place(S, g[0][0])}")   # (every hook the same)
        if fam == "guitar":
            down = int(round(t0 / (S.bar_s / 16) - .15)) % 2 == 0              # down on the beat, up between
            step, order = (r.uniform(.006, .014) if quick else r.uniform(.010, .020)) * mode, g if down else g[::-1]
        else:
            step, order = r.uniform(lo, hi) / 1000 * mode, g
        step = min(step, WIDEST / (len(g) - 1))
        flat = len({round(q[3], 3) for q in g}) == 1 and len(g) > 2
        a = art.get(round(t0, 3))
        for i, q in enumerate(order):
            v = q[3]
            if flat and fam == "guitar":
                v *= 1 - .03 * i
            elif flat and fam == "keys":
                v *= 1 + (.06 if q is g[-1] else 0 if q is g[0] else -.12) * mode
            t = t0 + i * step
            if a:
                art.setdefault(round(t, 3), a)
            out.append((t, q[1], max(.05, q[2] - i * step), min(1.0, v)) + tuple(q[4:]))
        n += 1
    S.notes["chords"] = sorted(out, key=lambda q: q[0])
    if art:
        S.art = dict(getattr(S, "art", None) or {}, chords=art)
    return n


def _chord_of(S, g):
    """The chord a strike belongs to; one ahead of its bar belongs to the next."""
    T, last = S.bar_s, len(S.chords) - 1
    pcs = lambda b: {(S.tonic + S.chords[b][1][(int(S.chords[b][0]) + q) % len(S.chords[b][1])]) % 12 for q in (0, 2, 4, 6)}
    b = max(0, min(last, int((g[0][0] + .06) / T)))
    ms = {n[1] % 12 for n in g}
    if b < last and g[0][0] - b * T > .7 * T and not ms <= pcs(b) and ms <= pcs(b + 1):
        b += 1
    return S.chords[b]


def clear(S):
    """-> how many notes let go."""
    ns = S.notes.get("chords") or []
    if not ns or not getattr(S, "chords", None):
        return 0
    art = (getattr(S, "art", None) or {}).get("chords") or {}
    ln = (((getattr(S, "design", None) or {}).get("shape") or {}).get("chords") or {}).get("len", 1.0) or 1.0
    end = lambda x: x[0] + min(x[2] * ln, (art.get(round(x[0], 3)) or {}).get("cut", 9e9))
    G, n = _strikes(ns), 0
    for i in range(1, len(G)):
        if _chord_of(S, G[i]) == _chord_of(S, G[i - 1]):
            continue
        t, new = G[i][0][0], {x[1] % 12 for x in G[i]}
        for j in range(max(0, i - 24), i):
            for k, x in enumerate(G[j]):
                if end(x) > t + RINGS and x[1] % 12 not in new and any((x[1] - q) % 12 in (1, 11) for q in new):
                    G[j][k] = (x[0], x[1], max(.06, (t + LIFT - x[0]) / ln)) + tuple(x[3:])
                    n += 1
    if n:
        S.notes["chords"] = sorted((x for g in G for x in g), key=lambda x: x[0])
    return n


def play(S, seed):
    """-> what was done, in words ("" = nothing was needed)."""
    if not mine(S):
        return ""
    a, b, c = swing(S), hands(S, seed), clear(S)
    S.design["one_feel"] = [a, b, c]
    say = ([f"everybody swings with the drums ({a} strikes moved)"] if a else []) + (["the chords are played by a hand, not by a switch"] if b else []) \
        + ([f"{c} old notes let go when the chord changes"] if c else [])
    return "; ".join(say)
