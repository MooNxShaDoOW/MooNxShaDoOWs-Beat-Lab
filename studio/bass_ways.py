"""25 Dec, variety 41 - how a played bass moves (everywhere but in g-funk and house, which have bass books of their own).

Measured before: an upright, a bass guitar or a synth bass had four patterns of two or three short notes on the root and the fifth, for every genre. Jazz rap had 7 different
hook lines in 24 beats, lo-fi 10. No bass could sing, hold a note or walk, and the styles on an 808 had one or two notes a beat.

What the sources agree on:
  boom bap            the root first, on chosen kicks, a gap around the snare; the fifth, the octave, the seventh; one step into the next chord
  jazz rap, jazzhop   the upright is a main voice: a short phrase that is repeated, a walking bar now and then (jazzhop softer and more joined)
  lo-fi               soft roots with small moves to the fifth and the octave, or a second quiet melody
  modern west coast   three or four different notes, the same short riff all through, with a clear hole
  bounce              the 808 kick is the bass, or a bouncing line, or a brass band's tuba line
How many ways there are, and how long each note is, are the studio's own choice.

A figure is two bars. A note is [place in 16ths, length in 16ths, scale steps over the chord's root, strength], so it is right on every chord. Each beat writes its own:
it tries many ideas and keeps the one that meets this beat's kicks best and is least like the last beats' figures."""
import random

HOUSE = ("house", "deep house", "tech house", "afro house")
# steps over the root:  0 root  2 third  3 fourth  4 fifth  5 sixth  6 seventh  7 octave  -1 the seventh below  -3 the fifth below
#  n: notes in the first / the second bar   at: places it likes (else off the beat first)   len: lengths of the notes after the first   one: length of the first
#  say: how often each step   kick: which share of its notes should be on a kick   walk: may it walk a bar   second: the second bar - same / answer / less
WAYS = {
    "lock":   dict(n=((2, 3), (2, 4)), one=(2, 3.8), len=(1.4, 3), say={0: 5, 4: 3, 7: 1.5, 6: 1, -1: 1.5}, kick=.8, second=("answer", "same")),
    "answer": dict(n=((1, 2), (3, 4)), one=(3, 5.5), len=(1.4, 2.8), say={0: 3, 4: 3, 7: 2, 6: 1.5, 2: 1, -1: 1.5}, kick=.6, second=("answer",)),
    "hold":   dict(n=((2, 2), (2, 3)), one=(5, 7.5), len=(1.4, 3), say={0: 4, 4: 3, 7: 1, -1: 2, -3: 1}, kick=.6, second=("answer", "same")),
    "sing":   dict(n=((3, 4), (2, 4)), one=(2, 3.6), len=(1.6, 3.2), say={2: 3, 4: 3, 6: 2, 7: 1.5, 5: 1, 0: 1.5, -1: 1}, kick=.45, second=("answer",), walk=True),
    "phrase": dict(n=((3, 4), (3, 4)), one=(2, 3.4), len=(1.5, 3), say={2: 3, 4: 3, 5: 1.2, 6: 2, 7: 2, 3: 1, 0: 1}, kick=.45, second=("same", "answer"), walk=True),
    "walk":   dict(n=((2, 3), (4, 4)), one=(2.5, 3.6), len=(2.6, 3.5), say={2: 3, 4: 3, 6: 2, 0: 1, 7: 1}, kick=.4, second=("walk",), walk=True),
    "long":   dict(n=((1, 2), (1, 2)), one=(7, 11), len=(2, 4), say={4: 4, 7: 2, 0: 2, -3: 2, -1: 1}, at={8: 2, 10: 4, 11: 2, 12: 2, 13: 1, 14: 2}, kick=.5, second=("answer", "same")),
    "soft":   dict(n=((2, 3), (2, 3)), one=(4, 6.5), len=(2.4, 4.4), say={4: 4, 2: 2.5, 7: 2, 0: 2, 6: 1, -1: 1}, at={6: 3, 7: 1.5, 8: 2, 10: 4, 11: 1, 12: 2, 14: 1.5}, kick=.45, second=("answer", "same")),
    "tune":   dict(n=((2, 4), (2, 3)), one=(3, 5), len=(2, 3.6), say={2: 3, 4: 3, 6: 2, 7: 2, 5: 1}, kick=.35, second=("answer",)),
    "funk":   dict(n=((3, 4), (3, 4)), one=(1.8, 3.4), len=(1, 2.7), say={0: 3, 7: 3, 6: 1.5, 4: 2.5, -1: 2}, kick=.55, second=("answer", "same")),
    "glue":   dict(n=((2, 3), (2, 3)), one=(4, 7), len=(2.4, 5), say={0: 3, 4: 3, 7: 1.5, 2: 1.5, -1: 1.5}, kick=.75, second=("answer", "same")),
    "pulse":  dict(n=((4, 4), (3, 4)), one=(1.6, 2.8), len=(1.6, 2.8), say={0: 6, 7: 2, 4: 2}, at={2: 2, 4: 2, 6: 4, 8: 4, 10: 3, 12: 2, 14: 3}, kick=.45, second=("same", "answer")),
    "riff":   dict(n=((2, 4), (2, 4)), one=(1.6, 3.2), len=(1.2, 2.8), say={2: 3, 4: 2, -1: 3, 0: 1.5, 3: 1, 6: 1}, at={3: 2, 4: 1, 6: 4, 7: 2, 8: 2, 9: 1, 10: 3, 11: 1.5, 12: 1}, kick=.6, second=("same", "same", "answer")),
    "jump":   dict(n=((3, 4), (3, 4)), one=(1.2, 2.2), len=(1, 1.9), say={7: 4, 0: 2.5, 4: 2, -1: 1.5, 6: 1}, kick=.7, second=("answer", "same")),
    "tuba":   dict(n=((3, 4), (3, 4)), one=(1.5, 2.2), len=(1, 1.9), say={4: 3, -3: 3, 0: 3, 2: 1.5, 7: 1}, at={4: 2, 6: 3, 8: 4, 10: 2, 11: 1.5, 12: 2.5, 14: 2}, kick=.5, second=("answer", "same")),
    "kick":   None,                                                           # the 808 kick itself is the bass (composer.bass_bar)
}
HOME = {
    "boom bap": {"lock": 3, "answer": 3, "hold": 2, "sing": 1.5, "phrase": 1},
    "jazz rap": {"phrase": 4, "sing": 3, "walk": 2},
    "lo-fi": {"long": 3, "soft": 3, "tune": 2, "hold": 1},
    "jazzhop": {"tune": 3, "sing": 2, "soft": 2, "walk": 2},
    "new orleans bounce": {"jump": 1},
    "hip hop": {"lock": 3, "hold": 2, "answer": 2, "glue": 2, "funk": 1},
    "r&b": {"glue": 3, "hold": 2, "funk": 2, "soft": 2}, "neo soul": {"funk": 2, "sing": 3, "glue": 2, "tune": 2}, "new jack swing": {"funk": 4, "jump": 1.5, "answer": 1.5},
    "pop": {"pulse": 3, "glue": 3, "lock": 2, "hold": 1}, "synth-pop": {"pulse": 4, "glue": 2, "jump": 1},
}
HOME_808 = {"modern west coast": {"riff": 1}, "new orleans bounce": {"kick": 1, "jump": 1.2}}   # styles whose 808 plays a figure (others follow the kick)
ON_THE = {"tuba": {"tuba": 3, "jump": 1}}                                      # what an instrument does best comes before the genre
WALKS = ("jazz rap", "jazzhop")
OFF = [0, 0, .5, 1, .6, .7, 1.3, 1.1, .9, .7, 1.4, 1.1, .5, .8, 1, .7]          # off the beat first; 2 and 4 are the snare's


def _bar(r, W, k, walk=False):
    """One bar of an idea."""
    if walk:
        say = [0] + r.choice(([2, 4, 6], [2, 4, 5], [4, 2, 4], [2, 3, 4], [4, 6, 4], [7, 6, 4]))
        return [[p, round(r.uniform(2.9, 3.5), 2), x, .84 if not p else .68] for p, x in zip((0, 4, 8, 12), say)]
    n, at = r.randint(*W["n"][k]), [0]
    w = [W["at"].get(p, 0) for p in range(16)] if W.get("at") else list(OFF)
    while len(at) < n:
        free = [p for p in range(2, 16) if w[p] and all(abs(p - q) >= 2 for q in at) or w[p] and p - 1 in at and p - 1 and r.random() < .06]
        if not free:
            break
        at.append(r.choices(free, [w[p] for p in free])[0])
    at.sort()
    out, last = [], 0
    for i, p in enumerate(at):
        x = 0 if not i else r.choices(list(W["say"]), [v * (.35 if s == last else 1) * (.5 if abs(s - last) > 7 else 1) for s, v in W["say"].items()])[0]
        last = x
        room = (at[i + 1] if i + 1 < len(at) else 16) - p
        out.append([p, round(min(r.uniform(*(W["len"] if i else W["one"])), max(.8, room - .25)), 2), x, round((.88 if not i else .66 if p % 2 else .72) + r.uniform(-.04, .04), 2)])
    return out


def _hole(bar):
    end, h = 0, 0
    for p, ln, *_ in bar:
        h, end = max(h, p - end), max(end, p + ln)
    return max(h, 16 - end)


def _idea(r, W):
    a, how = _bar(r, W, 0), r.choice(W["second"])
    if how == "walk":
        return [a, _bar(r, W, 1, True)]
    if how == "answer":
        return [a, _bar(r, W, 1)]
    b = [list(x) for x in a]                                                  # the same again, its last note goes somewhere else (or stays out)
    if len(b) > 2 and r.random() < .3:
        b.pop()
    elif len(b) > 1:
        b[-1][2] = r.choice([x for x in W["say"] if x != b[-1][2]])
    return [a, b]


def like(a, b):
    """How much two figures are the same one (0-1)."""
    try:
        A, B = ({(i, x[0], x[2]) for i, q in enumerate(z["bars"]) for x in q} for z in (a, b))
        n, m = {x[:2] for x in A}, {x[:2] for x in B}
        return .5 * len(A & B) / max(1, len(A | B)) + .5 * len(n & m) / max(1, len(n | m))
    except Exception:
        return 0.0


def _more(r, bars, W):
    """The hook's one extra note, in a hole of one bar. -> [bar, note] or None"""
    ways = []
    for b, bar in enumerate(bars):
        for p in range(5, 15):
            if all(abs(p - x[0]) >= 2 for x in bar) and not any(x[0] < p < x[0] + x[1] - .4 for x in bar) and len(bar) < 5:
                ways.append((b, p))
    if not ways:
        return None
    b, p = r.choices(ways, [OFF[p] for _, p in ways])[0]
    nx = min([x[0] for x in bars[b] if x[0] > p] + [16])
    return [b, [p, round(min(r.uniform(1.2, 2.2), nx - p - .2), 2), r.choice([x for x in (4, 7, 6, 2) if x in W["say"]] or [0]), .68]]


def pick(genre, style, inst, seed, kicks=(), recent=()):
    """This beat's figure: {"way", "bars", "more", "turns"}, or None where the bass has its own book. recent: the last beats' figures, newest first."""
    if style in HOUSE or genre == "g-funk":
        return None
    home = HOME_808.get(style) if inst == "808" else ON_THE.get(inst) or HOME.get(style) or HOME.get(genre)
    if not home:
        return None
    r, recent = random.Random(f"{seed}:bass-way"), [x for x in recent or [] if x]
    lately = [x.get("way") for x in recent[:2]]
    way = r.choices(list(home), [v * (.3 if k in lately else 1) for k, v in home.items()])[0]
    W = WAYS[way]
    if not W:
        return {"way": way}
    lines, best = [set(k) for k in kicks or () if k], None
    for _ in range(160):
        bars = _idea(r, W)
        on = [16 * b + x[0] for b in (0, 1) for x in bars[b]]
        said = {x[2] % 7 for b in bars for x in b}
        s = r.random() * .6 - .6 * (len(said) < 2)
        if way == "riff":                                                     # three or four different notes, near each other, and a clear hole
            s -= 1.2 * (not 3 <= len(said) <= 4) + .8 * sum(_hole(b) < 4 for b in bars)
        elif way not in ("walk", "long", "soft"):
            s -= .5 * sum(_hole(b) < 2.6 for b in bars)                       # it breathes in every bar
        for b in bars:
            s -= .12 * sum(x[0] < q < x[0] + x[1] - .5 for x in b for q in (4, 12)) * (way in ("lock", "answer", "phrase", "funk", "riff", "jump"))   # a gap around the snare
            s -= .5 * sum(abs(x[2] - y[2]) > 7 for x, y in zip(b, b[1:]))
        for K in lines:
            s -= 1.4 / len(lines) * max(0, abs(sum(x in K for x in on) / len(on) - W["kick"]) - .1)
            s -= .5 / len(lines) * sum(x not in K and any(y in K and y not in on for y in (x - 1, x + 1)) for x in on)   # a 16th beside a kick that stands alone stumbles
        if style in WALKS:                                                    # a tune, not only roots and fifths: a third, a sixth or a seventh in it, four notes or more in two bars
            s -= 1.5 * (not {2, 5, 6} & said) + .7 * (sum(map(len, bars)) < 4)
        s -= 2.4 * max([like({"bars": bars}, q) * (1 - .1 * i) for i, q in enumerate(recent[:6])] or [0])
        if best is None or s > best[0]:
            best = (s, bars)
    bars = best[1]
    pool = ["rest", "octave", "none"] if way in ("riff", "jump") else ["step", "five", "octave", "rest", "none"]
    turns = r.sample(pool, 2)
    if style in WALKS and "step" not in turns:                                # (and it leads into the next bar)
        turns[0] = "step"
    if style in WALKS and W.get("walk") and way != "walk" and r.random() < .65:
        turns[1] = "walk"
    walk = _bar(r, W, 1, True) if "walk" in turns else None
    return {"way": way, "bars": bars, "more": _more(r, bars, W), "turns": turns, "walk": walk}


def _step(sc, deg, k):
    return sc[(deg + k) % 7] + 12 * ((deg + k) // 7) - sc[deg % 7] - 12 * (deg // 7)


def bar(fig, i, nb, hook, chord, tones, root, before=None, after=None, deep=False, slide=0):
    """One bar of the figure: [(place, length, midi, strength, slide to)]. i: this bar of the section, nb: how many it has; chord / before / after: (degree, scale) of this bar and
    its neighbours; tones: the notes of the chord (0-11); after also carries its root: (degree, scale, root). deep: an 808's place. slide: every so many bars one slides on (0 = none)."""
    deg, sc = chord
    lo, hi = (24, 40) if deep else (28, 50)
    low = lo + (root - lo) % 12
    here, turn = [list(x) for x in fig["bars"][i % 2]], None
    if i % 4 == 3:
        turn = fig["turns"][i // 4 % 2]
        if i == nb - 1 and turn in ("step", "walk"):                          # (the bar before the next section may hold a silence)
            turn = "rest"
    if turn == "walk":
        here = [list(x) for x in fig["walk"]]
    if hook and fig.get("more") and fig["more"][0] == i % 2 and turn != "walk":
        here = sorted(here + [list(fig["more"][1])])
    if turn == "octave" and len(here) > 1 and here[-1][0] >= 6:
        here[-1][1:3] = [min(here[-1][1], 1.6), 7]
    elif turn == "rest" and len(here) > 2 and here[-1][0] >= 8:
        here.pop()
    elif turn == "five" and all(abs(x[0] - 14) > 1 for x in here):
        here.append([14, 1.5, 4, .62])
    if here[0][0] and (before is None or tuple(before[:1]) != (deg,)):        # the bass says the new chord
        here[0][0], here[0][2] = 0, 0
    put = lambda m: m + 12 if m < lo else m - 12 if m > hi else m
    out = []
    for j, (p, ln, k, v) in enumerate(here):
        m = put(low + _step(sc, deg, k))
        if m % 12 not in tones:
            ln = min(ln, 1.3)                                                 # a note between the chord's notes only passes by
        out.append([p, ln, m, v, None])
    if turn in ("step", "walk") and after:                                    # one step into where it goes next
        to = lo + (after[2] - lo) % 12
        side = 1 if out[-1][2] > to else -1
        m = to + _step(after[1], after[0], side)
        if m < lo:
            m = to + _step(after[1], after[0], 1)
        out = [x for x in out if x[0] < 13] + [[14, 1.4, m, .62, None]]
    if slide and i % slide == slide - 1 and after and out[-1][0] >= 6 and out[-1][2] % 12 in tones:        # rare: the last note slides into the next bar
        to = lo + (after[2] - lo) % 12
        out[-1][1], out[-1][4] = 16 - out[-1][0], to if to != out[-1][2] else to + 12
    for x, y in zip(out, out[1:]):
        x[1] = min(x[1], y[0] - x[0] - .1)
    return [tuple(x) for x in out]


def play(S, b, in_sec, nb, kind, swing, ext, slides=0):
    """This beat's figure in bar b, as notes in seconds."""
    import composer as C
    deg, sc = S.chords[b]
    tones, root = C.chord_notes(sc, S.tonic, deg, ext)
    last = min(b + 1, S.n_bars - 1)
    nd, ns = S.chords[last]
    s16 = S.bar_s / 16
    every = {0: 0, 1: 8, 2: 4}.get(int(slides), 2) if S.inst.get("bass") == "808" else 0
    got = bar(S.design["bass_way"], in_sec, nb, kind == "hook", (deg, sc), {p % 12 for p in tones}, root, S.chords[b - 1] if b else None,
              (nd, ns, C.chord_notes(ns, S.tonic, nd, False)[1]), S.inst.get("bass") == "808", every)
    return [(b * S.bar_s + p * s16 + swing(p), m, ln * s16, v, sl) for p, ln, m, v, sl in got]


SAYS = {"lock": "locks with the kick", "answer": "says little, then answers", "hold": "holds its root and picks up", "sing": "sings under the chords", "phrase": "repeats a short phrase of its own",
        "walk": "walks every second bar", "long": "rests on long soft roots", "soft": "joins its notes softly", "tune": "plays a second quiet tune", "funk": "jumps short and dry", "glue": "sits long on the kick",
        "pulse": "pulses in eighths", "riff": "repeats one small riff", "jump": "bounces in octaves", "tuba": "walks like a brass band's tuba", "kick": "is the kick itself"}


def say(S):
    w = ((getattr(S, "design", None) or {}).get("bass_way") or {}).get("way")
    return f"the bass {SAYS[w]}" if w in SAYS else ""


def turn_notes(S, seed) -> str:
    """Version 42: a bass that only ever plays the roots of a short loop stands still. Where a genre wants more, the last word of a phrase moves:
    the fifth (or third) of its chord, or a short step into the next root. As few of them as the genre asks for; the notes on the one stay."""
    import team_room as TR
    B = sorted(S.notes.get("bass") or [])
    if not B:
        return ""
    least = TR.expert(S.genre, (S.design or {}).get("style") or "").get("low", (0, 12))[0]
    need, have = TR.low_from(S, least), {x[1] % 12 for x in B}
    if len(have) >= need:
        return ""
    T, pf, beat = S.bar_s, max(1, int(round(S.bpm / S.felt))), 60.0 / S.felt
    ends_ = {b0 + i for _, b0, nb in S.sections for i in range(nb) if (i // pf) % 4 == 3 and i % pf == pf - 1}
    ways = random.Random(f"{seed or 1}:turn-notes").sample(("fifth", "step"), 2)
    out, moved = list(B), 0
    for i, x in enumerate(B):
        b = int((x[0] + .03) / T)
        if b not in ends_ or b >= S.n_bars or i + 1 < len(B) and int((B[i + 1][0] + .03) / T) == b:
            continue                                                          # only the last bass note of a phrase
        d, sc = S.chords[b]
        way = ways[(b // (4 * pf)) % 2] if need - len(have) > 1 else ways[0]
        root = (S.tonic + sc[d % 7]) % 12
        if way == "step" and b + 1 < S.n_bars:
            d2, sc2 = S.chords[b + 1]
            pc = (S.tonic + sc2[(d2 - 1) % 7]) % 12
        else:
            pc = (root + 7) % 12 if (sc[(d + 4) % 7] - sc[d % 7]) % 12 == 7 else (S.tonic + sc[(d + 2) % 7]) % 12
        m = min((x[1] + k for k in range(-6, 7) if (x[1] + k) % 12 == pc), key=lambda q: (q < 28, abs(q - x[1])))
        at = max(x[0] + .5 * beat, (b + 1) * T - (.5 if way == "step" else 1.0) * beat)
        if x[0] % T > .3 * T and x[2] <= 1.05 * beat:                         # a short note of its own: it is the one that moves
            out[i] = (x[0], m, min(x[2], .34 * beat) if way == "step" else x[2], x[3], None)
        elif x[0] + x[2] > at + .1 * beat or (b + 1) * T - (x[0] + x[2]) > .6 * beat:   # a held note lets go for it, a gap is filled
            out[i] = (x[0], x[1], min(x[2], at - x[0]), x[3], None)
            out.append((at, m, (.34 if way == "step" else .8) * beat, .9 * x[3], None))
        else:
            continue
        moved += 1
    if moved:
        S.notes["bass"] = sorted(out)
        return f"the bass turns the end of {moved} phrases with a note of its own"
    return ""
