"""The players turn the corner together (version 61).

Heard on finished beats, then counted over many: a chord that comes ahead of its bar while the bass, the strings and the arp still hold the old one rubs at every bar line;
a stab a sixteenth beside the bass, in a beat that is straight, sounds like a stumble; a riff that says the same note again and again over a chord that hasn't got it hangs in the air.

corner()    what sounds under an early chord goes along with it
stumble()   a lone stab right beside the bass moves onto it (not where the hands are meant to answer the bass: house, soul, jazz)
tune()      a held note of the tune that would rub now goes along as well
hammer()    a note said three times or more in a bar, on the beat, belongs to the chord
check()     the same three things, counted: what the producer's list says about them

Only straight, quick or hard styles lose their stumbles; a lazy hand is part of the others. What the notes are for the rest of the bar stays as it was written."""
SINCE = 61
LOOSE = {"house", "deep house", "tech house", "afro house", "neo soul", "r&b", "trap soul", "jazz rap", "jazzhop", "lo-fi", "boom bap", "hip hop", "pluggnb", "new jack swing", "g-funk", "modern west coast"}
RIFFS = {"drift phonk", "dance pop"}
BEDS = ("bass", "pad", "double", "arp", "counter")


def _who(S):
    R = getattr(S, "replay", None) or {}
    return R.get("style") or getattr(S, "genre", "") or ""


def _pcs(S, b, steps):
    deg, sc = S.chords[max(0, min(b, len(S.chords) - 1))]
    return {(S.tonic + sc[(int(deg) + q) % 7]) % 12 for q in steps}


def _root(S, b):
    deg, sc = S.chords[b]
    return (S.tonic + sc[int(deg) % 7]) % 12


def early(S):
    """The chords that come ahead of their bar: [(seconds, bar they belong to)]."""
    T, out = S.bar_s, []
    at = {}
    for n in S.notes.get("chords") or []:
        at.setdefault(round(n[0], 3), set()).add(n[1] % 12)
    for t, pc in sorted(at.items()):
        b = int((t + .02) / T)
        if t - b * T < .7 * T or b + 1 >= len(S.chords) or len(pc) < 2 or _root(S, b) == _root(S, b + 1):
            continue
        if not pc <= _pcs(S, b, (0, 2, 4, 6)) and pc <= _pcs(S, b + 1, (0, 2, 4, 6, 1)):
            out.append((t, b + 1))
    return out


def _rubs(m, pcs):
    return m % 12 not in pcs and any((m - q) % 12 in (1, 11) for q in pcs)


def _near(m, pcs):
    return min((m + k for k in (-1, 1, -2, 2, -3, 3, -4, 4, -5, 5, 6) if (m + k) % 12 in pcs), key=lambda z: abs(z - m), default=m)


def corner(S):
    T, n = S.bar_s, 0
    for t, b in early(S):
        end, new, old = b * T, _pcs(S, b, (0, 2, 4)), _pcs(S, b - 1, (0, 2, 4))
        for p in BEDS:
            out = []
            for x in S.notes.get(p) or []:
                if t - .03 <= x[0] < end - .03 and x[1] % 12 not in new:       # struck after the change: the new chord's note (the bass: where its root was, the new root)
                    m = _near(x[1], {_root(S, b)} if p == "bass" and x[1] % 12 == _root(S, b - 1) else new)
                    n += m != x[1]
                    x = (x[0], m) + tuple(x[2:])
                elif x[0] < t - .03 and x[0] + x[2] > t + .04 and (x[1] % 12 in old or p == "bass") and x[1] % 12 not in new and (p == "bass" or _rubs(x[1], new)):
                    n += 1                                                     # held over it: it lets go
                    x = (x[0], x[1], max(.06, t - x[0] - .01)) + tuple(x[3:])
                out.append(x)
            if out:
                S.notes[p] = out
    return n


def _over(S, x):
    """What sounds under a note: the chords' and the pad's notes."""
    return {y[1] % 12 for p in ("chords", "pad") for y in S.notes.get(p) or [] if y[0] <= x[0] + .1 and y[0] + y[2] > x[0] + .05}


def _counts(S, p, x):
    """Quick notes pass; not in a riff, which says them in every bar."""
    return x[2] > .3 * S.bar_s / 4 or p == "lead" and bool(S.design.get("riff"))


def tune(S, was):
    """A held note of the tune that rubs only now, because what lies under it went along: it goes along too. was: the notes that rubbed before."""
    n = 0
    for p in ("lead", "counter"):
        for i, x in enumerate(S.notes.get(p) or []):
            under = _over(S, x)
            if _counts(S, p, x) and _rubs(x[1], under) and (p, x[0], x[1]) not in was:
                S.notes[p][i] = (x[0], _near(x[1], under)) + tuple(x[2:])
                n += 1
    return n


def rubbing(S):
    return {(p, x[0], x[1]) for p in ("lead", "counter") for x in S.notes.get(p) or [] if _counts(S, p, x) and _rubs(x[1], _over(S, x))}


def _beside(S):
    """The lone stabs a sixteenth beside a bass note: {seconds: seconds of the bass note, or None where another stab stands there already}."""
    st = S.bar_s / 16
    ba = sorted({n[0] for n in S.notes.get("bass") or []})
    le = [n[0] for n in S.notes.get("lead") or []]
    ch = sorted({n[0] for n in S.notes.get("chords") or []})
    near = lambda t, q, d: next((x for x in q if abs(x - t) <= d), None)
    out = {}
    for t in ch:
        if near(t, ba, .4 * st) is not None or near(t, le, .4 * st) is not None or abs(t / (4 * st) - round(t / (4 * st))) < .1:
            continue
        to = [x for x in (near(t - st, ba, .4 * st), near(t + st, ba, .4 * st)) if x is not None]
        if to:
            out[t] = next((x for x in to if near(x, [c for c in ch if c != t], .5 * st) is None), None)
    return out


def _stabs(S):
    """Is this a beat whose stabs should land with the bass? (A steady pulse keeps its own eighths, whatever the bass does.)"""
    d = S.design
    return _who(S) not in LOOSE and getattr(S, "swing", 0) <= .2 and (d.get("keys") or {}).get("way") == "stabs" and (d.get("chord_way") or {}).get("when") not in ("late", "split")


def stumble(S):
    go = _beside(S) if _stabs(S) else {}
    if go:
        S.notes["chords"] = sorted([(go.get(n[0], n[0]),) + tuple(n[1:]) for n in S.notes["chords"] if go.get(n[0], n[0]) is not None], key=lambda n: (n[0], n[1]))
    return len(go)


def _hammered(S):
    """Which notes of the tune say one note three times or more in a bar whose chord hasn't got it, once at least on a beat."""
    T, bars, out = S.bar_s, {}, []
    for i, n in enumerate(S.notes.get("lead") or []):
        bars.setdefault((int((n[0] + .06) / T), n[1]), []).append(i)
    for (b, m), at in bars.items():
        on = [i for i in at if abs((S.notes["lead"][i][0] / T * 4) % 1 - .5) > .4]
        if len(at) >= 3 and on and b < len(S.chords) and m % 12 not in _pcs(S, b, (0, 2, 4)):
            out.append((b, m, at))
    return out


def hammer(S):
    if _who(S) not in RIFFS:
        return 0
    n = 0
    for b, m, at in _hammered(S):
        for i in at:
            x = S.notes["lead"][i]
            S.notes["lead"][i] = (x[0], _near(m, _pcs(S, b, (0, 2, 4)))) + tuple(x[2:])
            n += 1
    return n


def play(S):
    was = set() if S.design.get("riff") else rubbing(S)
    a = (corner(S), stumble(S), hammer(S))
    if any(a) or S.design.get("riff"):
        tune(S, was)
    S.design["together"] = list(a)
    return a


def check(S):
    """-> (ok, what the producer says)."""
    T, left = S.bar_s, 0
    for t, b in early(S):
        new = _pcs(S, b, (0, 2, 4, 6))
        left += any(x[1] % 12 not in new and x[0] <= t + .05 < x[0] + x[2] - .05 for x in S.notes.get("bass") or [])
    who = _who(S)
    beside = len(_beside(S)) if _stabs(S) else 0
    stuck = len(_hammered(S)) if who in RIFFS else 0
    ok = left <= .05 * S.n_bars and beside <= .05 * S.n_bars and stuck <= .05 * S.n_bars
    bad = [w for k, w in ((left, "the bass stays behind when a chord comes early"), (beside, "chords are struck right beside the bass"), (stuck, "the riff hangs on a note outside the chord")) if k > .05 * S.n_bars]
    return ok, "chords, bass and tune turn the corner together" if ok else bad[0]
