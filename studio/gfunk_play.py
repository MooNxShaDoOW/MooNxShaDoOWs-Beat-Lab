"""How a g-funk beat is WRITTEN (25 Dec 2026, version 41). The numbers are gfunk.py's.

  1. the bass says one short figure of two bars, rests, and says it again: that figure is the beat. Measured before: four fixed patterns, in every beat
  2. the lead is a whistle, a talk box or a mono synth, and nobody else plays a sound like that beside it
  3. the tune lies where a whistle is sung, its notes lean into each other, and the last one is held - never into the singer's half
  5. the lead has a plan: why it comes in, where, for how long, and when its phrase returns
  4. under a voice there are three parts at most: bass and drums carry the verse, the lead answers in the gaps

Every figure is written from the beat's own seed; none is taken from a record. composer.py calls this only when S.gf is set, so older beats never get here."""
import random
import statistics

import gfunk as GF
import tuning as _TUNE
from bass_ways import like as _like

#         where the middle of its tune lies, no note outside this (under 70 the whistle has no sound of its own: instrument_book.py). The talk box is a sung voice, the mono synth sits just under the whistle
PLACE = {"gfunk_whistle": (GF.WHISTLE_MID, (max(70, GF.WHISTLE_RANGE[0]), GF.WHISTLE_RANGE[1])), "talkbox": ((60, 72), (55, 79)), "synth_lead": ((67, 79), (60, 86))}
KEYS = ("epiano", "epiano_soft", "wurli", "organ", "organ_soft")
FIGURE = ("clavinet", "wah_guitar", "guitar")                                   # who plays the small funk figure over the bed: one of them in a beat
WARM = {"chords": KEYS,                                                        # the bed: an electric piano that rings or an organ that holds. Strings are air on top, not the chords
        "counter": ("epiano", "epiano_soft", "organ", "strings"),
        "double": ("strings", "organ_soft", "synth_pad", "analog_pad", "epiano_soft", "organ"),
        "arp": FIGURE,
        "pad": ("strings", "synth_pad", "analog_pad", "organ_soft")}
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
JOIN = 0.12                                                                    # seconds: a smaller gap than this between two notes is closed
HOLD = 2.0                                                                     # beats: how long the last note of a phrase may ring


def mine(S):
    """Is this a g-funk beat led by one of its own leads?"""
    return bool(getattr(S, "gf", False)) and ((S.inst or {}).get("lead") in PLACE or GF.wider(S) and bool((getattr(S, "design", None) or {}).get("lead_role")))


# ---------------------------------------------------------------- who plays
def lead(seed, recent, avail, weights=None):
    """The beat's lead: the whistle about every second time, the other two take turns. None: he turned them all off, or none is installed."""
    w_ = weights or {}
    if _TUNE.now() >= GF.WIDER:
        return _lead48(seed, recent, avail, w_)
    can = [x for x in GF.LEADS if x in avail and w_.get(x, 1) > 0]
    if not can or any(v > 1 for x, v in w_.items() if x not in GF.LEADS):     # (he turned another one up: his choice)
        return None
    top = [x for x in can if w_.get(x, 1) >= 100]
    last = [(x.get("inst") or {}).get("lead") for x in recent or []]
    last = [x for x in last if x in GF.LEADS]
    p = {"gfunk_whistle": 0.5 if not last else 0.3 if last[0] == "gfunk_whistle" else 0.7}
    rest = [x for x in GF.LEADS if x not in p]
    was = next((x for x in last if x in rest), None)
    for x in rest:
        p[x] = (1 - p["gfunk_whistle"]) * (0.5 if was is None else 0.2 if x == was else 0.8)
    return random.Random(f"{seed}:gfunk-lead").choices(top or can, weights=[p[x] * max(0.01, w_.get(x, 1)) for x in top or can])[0]


def company(inst, seed, recent, avail, keep=(), weights=None):
    """The sounds around the lead: warm ones, each only once. keep: what he named; weights: {part: his Mixer weights}."""
    r = random.Random(f"{seed}:gfunk-company")
    late = {}
    for i, x in enumerate(list(recent or [])[:5]):
        for v in set((x.get("inst") or {}).values()):
            late[v] = late.get(v, 1.0) * (0.15, 0.35, 0.6, 0.75, 0.9)[i]
    out = dict(inst)
    if _TUNE.now() >= GF.WIDER:
        out["chords"] = _bed48(seed, out, recent, avail, keep, (weights or {}).get("chords") or {})
    for p in ("chords", "counter", "pad", "double", "arp")[_TUNE.now() >= GF.WIDER:]:
        w = (weights or {}).get(p) or {}
        x = out.get(p)
        others = {v for q, v in out.items() if q != p}
        if x in keep or w.get(x, 1) > 1 or x in WARM[p] and x not in others:
            continue
        can = [y for y in WARM[p] if y in avail and w.get(y, 1) > 0]
        can = [y for y in can if y not in others] or can
        if can:
            out[p] = r.choices(can, weights=[late.get(y, 1.0) * w.get(y, 1) * (2.0 if p == "chords" and "organ" not in y else 1.0) for y in can])[0]
    return out


# ---------------------------------------------------------------- 1. the bass figure
# how the figure starts (16ths of a bar): a run of 16ths, or a push ahead of the beat
RUNS = ((0, 2, 3, 4), (0, 3, 4, 5), (0, 4, 5, 6), (0, 5, 6, 7), (0, 2, 3, 6), (0, 6, 7, 8), (0, 1, 2, 6), (0, 3, 4, 6), (0, 4, 6, 7))
PUSH = ((0, 3, 6), (0, 3), (0, 6, 7), (0, 3, 7), (0, 7), (0, 5, 8), (0, 3, 8), (0, 6, 9), (0, 7, 10), (0, 2, 5), (0, 3, 5, 8))
TAILS = ((), (), (12,), (14,), (13, 14), (10, 11), (11, 14), (10, 13), (11,), (12, 14), (10,), (12, 13))
PICKUPS = ((14, 15), (15,), (14,))
# where it goes from a note. R root, 5 fifth, 8 octave, 7 seventh, l the seventh below the root; 2 3 4: steps on the way
NEXT = {"R": {"R": 3, "8": 3, "5": 2, "7": 1, "l": 1, "3": 1, "2": .5}, "5": {"7": 3, "R": 2, "8": 2, "4": 1, "5": 1}, "7": {"8": 4, "5": 2, "R": 1}, "8": {"7": 3, "5": 2, "R": 2, "8": 1},
        "l": {"R": 1}, "4": {"5": 3, "3": 1, "R": 1}, "3": {"4": 2, "R": 2, "5": 1}, "2": {"R": 2, "3": 1}}
CHORD = ("R", "5", "8", "7", "l")
STEP = {"R": 0, "2": 1, "3": 2, "4": 3, "5": 4, "7": 6, "l": -1, "8": 7}


LOW = 28                                                                       # a bass guitar's lowest string


def _talk(r, on, start=()):
    """Which notes the places say: [(place, note)]"""
    ks, end = list(start), on + (16,)
    for i in range(len(ks), len(on)):
        if i == 0:
            ks.append("R")
            continue
        w = dict(NEXT[ks[-1]])
        if end[i + 1] - on[i] > 2 or i == len(on) - 1:                        # what is held or stands alone is a note of the chord
            w = {k: v for k, v in w.items() if k in CHORD and (k != "l" or i == len(on) - 1 and on[i] >= 14)} or {"R": 1}
        ks.append(r.choices(list(w), weights=list(w.values()))[0])
    return ks


def _lengths(r, on, big=None):
    """Short notes, and one of the bar's a little longer."""
    end, out = on + (16,), []
    room = [end[i + 1] - on[i] for i in range(len(on))]
    if big is None:
        wide = [i for i, g in enumerate(room) if g >= 4]
        big = r.choice(wide) if wide else -1
    for i, g in enumerate(room):
        out.append(round(min(g - .8, r.uniform(2.8, 4.6)) if i == big else .85 if g <= 1 else min(g - .3, r.uniform(1.2, 2.2)), 2))
    return out


def _rest(bar):
    """The longest silence in a bar of [(place, length, note, strength)]."""
    ends = [0.0] + [x[0] + x[1] for x in bar]
    return max(a - b for a, b in zip([x[0] for x in bar] + [16], ends))


def _strength(i, st):
    return .9 if st == 0 else .76 if st % 4 == 0 else .68 if st % 2 == 0 else .6


def _idea(r):
    head = r.choice(RUNS if r.random() < .6 else PUSH)
    bars, k1 = [], None
    for b in (0, 1):
        tail = tuple(x for x in r.choice(TAILS) if x - head[-1] >= 4)
        if b and r.random() < .35:                                            # now and then it leans into the next time round
            tail = tuple(x for x in tail if x < 11 and x - head[-1] >= 4) + r.choice(PICKUPS)
        same = head if b == 0 or r.random() < .65 else head[:max(2, len(head) - 1)]   # bar two starts the same ...
        on = tuple(same) + tail
        ks = _talk(r, on, () if b == 0 else k1[:max(2, len(same) - 1)])
        k1 = ks if b == 0 else k1
        bars.append([(s, d, k, _strength(i, s)) for i, (s, d, k) in enumerate(zip(on, _lengths(r, on), ks))])
    for i in range(min(2, len(bars[0]) - 1, len(bars[1]) - 1)):                                                        # (the shared start is shared to the note's length)
        if bars[0][i + 1][0] == bars[1][i + 1][0]:
            bars[1][i] = bars[0][i]
    return bars


def _more(r, bars):
    """The hook's one extra word: a note or two in the rest of one bar, and still a breath left. -> (bar, notes)"""
    ways = []
    for b in (1, 0):
        have = [x[0] for x in bars[b]]
        for w in ((10,), (11,), (12,), (13,), (14,), (10, 11), (13, 14), (12, 13), (8,), (9,), (11, 12)):
            new = [(s, .85 if i + 1 < len(w) else 1.4) for i, s in enumerate(w)]
            if any(-1.7 < s - h < 2 for s in w for h in have) or len(have) + len(w) > 6 or any(x[0] < w[0] < x[0] + x[1] + .5 for x in bars[b]):
                continue
            ks = r.choice((("8",), ("5",), ("7",))) if len(w) == 1 else r.choice((("7", "8"), ("8", "7"), ("5", "7"), ("8", "5")))
            add = [(s, d, k, .66) for (s, d), k in zip(new, ks)]
            if _rest(sorted(bars[b] + add)) >= 3:
                ways.append((b, add))
    return r.choice(ways) if ways else None


def riff(seed, kicks=(), recent=(), roots=(), bass=None):
    """This beat's bass figure: {"bars": [bar, bar], "more": the hook's extra word}. A bar is [(place in 16ths, length in 16ths, note, strength)].
    kicks: the kick's lines, each its places in two bars (0-31); recent: the figures of the last beats; roots: the roots of the chords (0-11).
    bass: who plays it; from version 48 it has more than one way."""
    if bass and _TUNE.now() >= GF.WIDER:
        return _bass48(seed, kicks, recent, roots, bass)
    r = random.Random(f"{seed}:gfunk-riff")
    lines, best = [set(k) for k in kicks or () if k], None
    deep = not any(LOW + (x - LOW) % 12 < LOW + 2 for x in roots)             # is there a seventh below every root?
    recent = [x for x in recent or [] if x]
    for _ in range(240):
        bars = _idea(r)
        on = [16 * b + x[0] for b in (0, 1) for x in bars[b]]
        if not all(3 <= len(b) <= 5 and _rest(b) >= 4 for b in bars) or [x[:3:2] for x in bars[0]] == [x[:3:2] for x in bars[1]]:
            continue
        sound = sum(x[1] for b in bars for x in b) / 32
        words = [x[2] for b in bars for x in b]
        if "l" in words and not deep:
            continue
        s = r.random() * .5 - 4 * max(0, .38 - sound, sound - .54) - .5 * (len(set(words)) < 3) - .25 * max(0, sum(a != b and {a, b} == {"R", "8"} for a, b in zip(words, words[1:])) - 2)
        s -= .3 * (not any(b - a == 1 for a, b in zip(on, on[1:])) and not any(x % 2 for x in on))   # a run, or a push: else it walks like a tuba
        for K in lines:
            s -= 1.6 / len(lines) * max(0, abs(sum(x in K for x in on) / len(on) - .5) - .12)   # it answers the kick, it doesn't double every one
            s -= .5 / len(lines) * sum(x not in K and any(y in K and y not in on for y in (x - 1, x + 1)) for x in on)   # a 16th beside a kick that stands alone stumbles
        s -= 2.2 * max([_like({"bars": bars}, q) for q in recent] or [0])
        if best is None or s > best[0]:
            best = (s, bars)
    bars = best[1]
    more = _more(r, bars)
    return {"bars": [[list(x) for x in b] for b in bars], "more": [more[0], [list(x) for x in more[1]]] if more else None}


def bass_bar(fig, bar_i, hook, scale, deg, root):
    """One bar of the figure over a chord: [(place, length, midi, strength)]. Every note is a step of the scale the chord comes from, so it is right on any chord."""
    low = LOW + (root - LOW) % 12                                             # E1 to D#2
    here = [tuple(x) for x in fig["bars"][bar_i % 2]]
    if hook and fig.get("more") and fig["more"][0] == bar_i % 2:
        here = sorted(here + [tuple(x) for x in fig["more"][1]])
    up = lambda k: scale[(deg + k) % 7] + 12 * ((deg + k) // 7) - scale[deg % 7] - 12 * (deg // 7)
    out = []
    for i, (st, ln, k, v) in enumerate(here):
        n = STEP[k]
        if k == "2" and up(1) == 1:                                           # (a semitone over the root is a wrong note down there)
            n = 2
        if i + 1 < len(here):
            ln = min(ln, here[i + 1][0] - st - .1)
        out.append((st, ln, low + up(n), v))
    return out


# ---------------------------------------------------------------- 2. the funk figure and the bed under it
# (Yamaha and MusicRadar on clavinet and funk keys, Guitar World on 70s funk guitar: a tiny figure with holes in it, the same every time; three notes at most, the root is the bass's)
#         where its two or three notes lie, how long a stroke is (16ths), chance that a stroke is two notes, strokes a bar
HANDS = {"clavinet": ((55, 70), (.55, .9), .45, (4, 6)), "wah_guitar": ((57, 72), (.6, 1.1), .7, (3, 5)), "guitar": ((58, 74), (.45, .75), .12, (3, 6))}
FIGURE_DB = 6.0                                                                # how far the figure steps out of the background: quieter than the keys, but heard
PUSHES = (None, 6, 7, 10, 11)                                                  # where an electric piano touches its chord once more, softly


def own_way(S, seed, named=()):
    """Each instrument of the band is played its own way, not one that was drawn for it: keys ring or hold, in their own octave, and nothing dulls the pick."""
    r, d, x = random.Random(f"{seed}:gfunk-hands"), S.design, S.inst.get("chords")
    if x in KEYS and x not in named:
        d["chords"], d["oct"]["chords"] = "held", 0
        d["tone"]["chords"] = r.choice(("warm", "soft", "soft"))
        d["push"] = r.choice(PUSHES) if "organ" not in x else None
    d["space"] = round(r.uniform(.7, .9), 2)                                   # a small room: drums and bass stand in front, dry
    if S.inst.get("arp") in FIGURE:
        d["tone"]["arp"] = r.choice(("soft", "open"))
    if GF.wider(S):
        _own48(S, r, named)


def _gap(on):
    """The longest hole between the strokes of a bar that goes round (16ths)."""
    return max(b - a for a, b in zip(on, on[1:] + [on[0] + 16]))


def figure(seed, inst, bass=None, recent=()):
    """This beat's figure: {"bars": [bar, bar], "turn": the second bar as it ends eight bars}. A stroke is [place, length, voice, strength]: voice 0-2 one note from low to high, 3 the upper two."""
    r = random.Random(f"{seed}:gfunk-figure")
    _, (l0, l1), two, (lo, hi) = HANDS[inst]
    low = [{x[0] for x in b} for b in (bass or {}).get("bars") or [(), ()]]
    recent, best = [x for x in recent or [] if isinstance(x, dict)], None
    weigh = [1.0 if p % 4 == 2 else .9 if p % 2 else .45 if p in (4, 12) else .6 for p in range(16)]   # off the beat first; 2 and 4 are the snare's
    shy = _TUNE.now() >= 52                                                   # 25 of 30 beats had a stroke right behind the snare: with the clap's tail it was one sound, "daah", and everybody knew it
    away = set() if not shy else {5, 13} if random.Random(f"{seed}:gfunk-answer").random() < .3 else {5, 6, 13, 14}   # three beats in ten answer the snare, on the "and", as funk keys do
    for _ in range(900 if shy else 160):
        on = set()
        for _ in range(r.randint(lo, hi)):
            on.add(r.choices(range(16), weigh)[0])
        on = sorted(on)
        if away & set(on):
            continue
        if len(on) < lo or max(b - a for a, b in zip(on, on[1:] + [on[0] + 16])) < 5 or any(x + 1 in on and x + 2 in on for x in on):
            continue
        say, v = [], r.choice((1, 2, 3))
        for p in on:
            v = 3 if r.random() < two else r.choice([x for x in (0, 1, 2) if x != v] + [1])
            say.append([p, round(r.uniform(l0, l1), 2), v, round((.92 if p % 4 == 2 else .78 if p % 4 == 0 else .66) + r.uniform(-.05, .05), 2)])
        b = [list(x) for x in say]
        if r.random() < .6:                                                   # the second bar answers: its last stroke goes somewhere else, or stays out
            free = [p for p in range(8, 16) if p not in away and p not in on and p - 1 not in on and p + 1 not in on]
            last = b.pop()
            if free and r.random() < .7:
                b = sorted(b + [[r.choice(free), last[1], (last[2] + 1) % 3, last[3]]])
        if len(b) < 3 or _TUNE.now() >= GF.WIDER and _gap([x[0] for x in b]) < 5:
            continue
        s = r.random() * .5 - 2.2 * max([_like({"bars": [say, b]}, q) for q in recent] or [0])
        s -= .8 * sum(abs(len({x[0] for x in q} & k) / len(q) - .35) for q, k in zip((say, b), low))   # beside the bass, not on top of it
        s -= .4 * (not any(p % 2 for p in on))
        if best is None or s > best[0]:
            best = (s, say, b)
    _, a, b = best
    turn = [list(x) for x in b[:-1]] if len(b) > 3 and r.random() < .5 else sorted([list(x) for x in b if x[0] < 13] + [[14, l0, 2, .6], [15, l0, 1, .5]])
    if _TUNE.now() >= GF.WIDER:                                               # (its ending needs a breath too)
        turn = turn if len(turn) <= 7 and _gap([x[0] for x in turn]) >= 5 else [list(x) for x in b]
    return {"bars": [a, b], "turn": turn}


def _voicing(S, bar, inst):
    """Two or three notes of the chord for the hand, without the root when there are others, close to the middle of its place."""
    import composer as C
    deg, sc = S.chords[min(bar, S.n_bars - 1)]
    pcs, root = C.chord_notes(sc, S.tonic, deg, 7)[:2]
    up = [p % 12 for p in pcs if p % 12 != root % 12][:3] or [root % 12]
    lo, hi = HANDS[inst][0]
    ms = sorted(next(m for m in range(lo, lo + 12) if m % 12 == p) for p in up)
    while len(ms) < 3:
        ms.append(ms[0] + 12)
    return [m if m <= hi else m - 12 for m in ms]


def _strokes(S, only=("hook", "verse")):
    """The figure's notes. The first verse gets it after two or four bars (at once when only one other part is there); every eighth bar ends its own way."""
    f, inst, T, out = S.design["figure"], S.inst["arp"], S.bar_s, []
    v1 = next((b * T for n, b, _ in S.sections if n == "verse1"), 0.0)
    alone = sum(any(v1 - .03 <= n[0] < v1 + 2 * T - .03 for n in S.notes.get(p) or []) for p in ("chords", "pad", "double", "counter")) < 2
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        if kind not in only:
            continue
        for i in range(min(4, nb // 4 // 2 * 2) if name == "verse1" and not alone else 0, nb):
            v = _voicing(S, b0 + i, inst)
            for p, ln, k, st in f["turn"] if i % 8 == 7 else f["bars"][i % 2]:
                for m in (v[1:] if k == 3 else v[k:k + 1]):
                    out.append(((b0 + i) * T + p * T / 16, m, ln * T / 16, st * (.52 if kind == "hook" else .44)))
    return out


#                 wave, lower voice, filter at rest and at its peak (Hz), how fast it shuts (s), ring of the filter, drive
MOOGS = {"round": ("saw", .45, 270, 1100, .17, .0, 1.2), "rubber": ("saw", .40, 340, 2000, .10, .5, 1.6), "growl": ("saw", .35, 520, 1500, .30, .25, 2.5),
         "hollow": ("square", .25, 430, 1300, .20, .15, 1.4), "fat": ("two", .40, 380, 1700, .24, .1, 1.8)}


def bass_patch(seed, recent=()):
    """How this beat's synth bass is set: one of five characters, the knobs never twice the same, and not a character of the last beats."""
    r = random.Random(f"{seed}:gfunk-bass-patch")
    last = [(x or {}).get("name") for x in list(recent or ())[:3]]
    name = r.choice([x for x in MOOGS if x not in last])
    wave, sub, rest, peak, shut, ring, drive = MOOGS[name]
    k = lambda v, n=0: round(v * r.uniform(.86, 1.16), n)
    return {"name": name, "wave": wave, "sub": k(sub, 2), "rest": k(rest), "peak": k(peak), "shut": k(shut, 3), "ring": k(ring, 2), "drive": k(drive, 2), "glide": round(r.uniform(.03, .05), 3)}


HAND = {"tambourine": .55, "shaker": .45}                                      # a small hand instrument that stays to the end once it is there, in two beats of three


def hand(S, seed):
    """A soft tambourine with the clap (a hair early), or a quiet shaker in eighths, from the first hook on. It takes the place of the odd answering hits."""
    r, T, d, new = random.Random(f"{seed}:gfunk-hand"), S.bar_s, S.design, GF.wider(S)
    d.pop("hand", None)
    hook = next((b * T for n, b, _ in S.sections if n.startswith("hook")), None)
    if hook is None or r.random() > (.75 if new else .67) or ((getattr(S, "feel", None) or {}).get("groove") in ("off", "less")):
        return
    d["hand"] = kind = r.choices(list(HAND), list(HAND.values()))[0] if not new else _draw(r, {k: w * (.35 if k in [x.get("hand") for x in _late((S.replay or {}).get("recent"))[:1]] else 1) for k, w in HAND48.items()})
    skin = r.sample(CONGAS, 2) if kind == "conga" else ()                     # a hand drum: soft, off the beat, two bars that answer each other
    early, out = r.uniform(.006, .012), [n for n in S.drums if n[1] != "perc"]
    for name, b0, nb in S.sections:
        if name.rstrip("0123456789") not in ("hook", "verse", "bridge") or b0 * T < hook - .01:
            continue
        soft = 1.0 if name.startswith("hook") else .8
        for b in range(b0, b0 + nb):
            if skin:
                out += [(b * T + p * T / 16 + r.gauss(.003, .003), "perc", .22 * k * soft * r.uniform(.88, 1.08)) for p, k in skin[(b - b0) % 2]]
                continue
            for p in (4, 12) if kind == "tambourine" else range(0, 16, 2):
                v = .30 if kind == "tambourine" else .17 if p % 4 else .24
                out.append((b * T + p * T / 16 - (early if kind == "tambourine" else 0) + r.gauss(0, .002), "perc", v * soft * r.uniform(.9, 1.1)))
    S.drums = sorted(out)
    import grooves
    grooves.hands(S)                                                           # one drummer: where stick, snare and this would fall together, the stick rests


MOVES = ("epiano", "epiano_soft", "wurli", "clavinet", "wah_guitar", "strings", "synth_pad", "analog_pad")   # what went through a chorus pedal (an organ has its own turning speaker)


def moving(x, name, seed, sr):
    """A slow chorus: two copies a few milliseconds late that drift up and down, quietly under the straight sound."""
    import numpy as np
    if name not in MOVES or not len(x):
        return x
    r = random.Random(f"{seed}:{name}:chorus")
    rate, much, n = r.uniform(.25, .5), r.uniform(.20, .32), len(x)
    t, out = np.arange(n), x.astype(np.float32).copy()
    for k in (0, 1):
        late = sr * (.012 + .004 * k + .0022 * np.sin(2 * np.pi * (rate * (1 + .13 * k) * t / sr + .5 * k)))
        at = np.maximum(0.0, t - late)
        i = at.astype(np.int64)
        f = (at - i).astype(np.float32)[:, None]
        out += much * .7 * ((1 - f) * x[i] + f * x[np.minimum(i + 1, n - 1)])
    return out * float(np.sqrt((x ** 2).mean() / max(1e-12, (out ** 2).mean())))


def warm(x, sr):
    """The keys carry the warmth of this music: a wide, gentle lift around 160 to 450 Hz on them alone."""
    import numpy as np
    from hush import lfilter
    lp = lambda y, fc: lfilter([1 - np.exp(-2 * np.pi * fc / sr)], [1, -np.exp(-2 * np.pi * fc / sr)], y, axis=0)
    return (x + .55 * (lp(x, 450.0) - lp(x, 110.0))).astype(np.float32)


def band(S, seed, bass=None, recent=(), named=()):
    """The figure into the hooks and the verses (the first verse gets it halfway in), and the bed's one soft push."""
    T, inst, d = S.bar_s, S.inst.get("arp"), S.design
    s16 = T / 16
    if GF.wider(S) and _band48(S, seed, bass, recent, named):
        pass
    elif inst in FIGURE and inst not in named:
        d["figure"] = figure(seed, inst, bass, recent)
        S.notes["arp"] = sorted(_strokes(S))
    push = d.get("push")
    if push and S.inst.get("chords") in KEYS:
        out = []
        for n in S.notes.get("chords") or []:
            b = int((n[0] + .04) / T)
            at = b * T + push * s16
            if n[2] < .8 * T or n[0] > b * T + s16:
                out.append(n)
                continue
            out.append((n[0], n[1], at - n[0] - .02, n[3]) + tuple(n[4:]))
            out.append((at, n[1], n[0] + n[2] - at, n[3] * .62) + tuple(n[4:]))
        S.notes["chords"] = sorted(out)


# ---------------------------------------------------------------- 3. where the tune lies
def _shift(ms, inst, at=None):
    """How far (in octaves) a tune moves so that its middle note lies in its place and as few notes as possible stick out."""
    (m0, m1), (lo, hi) = at or PLACE[inst]
    med = statistics.median(ms)
    ways = [12 * k for k in range(-5, 6) if m0 <= med + 12 * k <= m1] or [min((12 * k for k in range(-5, 6)), key=lambda x: abs(med + x - (m0 + m1) / 2))]
    return min(ways, key=lambda x: (sum(not lo <= m + x <= hi for m in ms), abs(med + x - (m0 + m1) / 2)))


def place(S):
    """The whole tune into its place, by octaves only: its shape is the tune."""
    ns = S.notes.get("lead") or []
    if mine(S) and ns:
        x = _shift([n[1] for n in ns], S.inst["lead"], _where(S, S.inst["lead"]))
        S.notes["lead"] = [(n[0], n[1] + x) + tuple(n[2:]) for n in ns]


def _chord_at(S, t):
    """The notes of the chord at that moment, as it is really played (else as it is written)."""
    import composer as C
    pcs = {n[1] % 12 for p in ("chords", "pad") for n in S.notes.get(p) or [] if n[0] <= t + .03 < n[0] + n[2]}
    if pcs:
        return pcs
    deg, sc = S.chords[min(int((t + .03) / S.bar_s), S.n_bars - 1)]
    return set(C.chord_notes(sc, S.tonic, deg, 7)[0])


def keep_place(S):
    """After everybody has touched the notes: the tune still lies in its place. A note that sticks out goes to the nearest note of the chord, not an octave away."""
    if not mine(S) or not S.notes.get("lead"):
        return 0
    (m0, m1), (lo, hi) = _where(S, S.inst["lead"])
    moved = 0
    for _ in range(3):
        ns = S.notes["lead"]
        if not m0 <= statistics.median([n[1] for n in ns]) <= m1:
            place(S)
            ns = S.notes["lead"]
        out = []
        for n in ns:
            if not lo <= n[1] <= hi:
                pcs = _chord_at(S, n[0])
                m = min((x for x in range(lo, hi + 1) if x % 12 in pcs), key=lambda x: abs(x - n[1]), default=max(lo, min(hi, n[1])))
                n, moved = (n[0], m) + tuple(n[2:]), moved + 1
            out.append(n)
        S.notes["lead"] = out
        if m0 <= statistics.median([n[1] for n in out]) <= m1:
            break
    _glides(S)
    return moved


def _glides(S):
    """A slide starts from the note that is really there before it (a note may have moved since the slide was written down)."""
    art = ((getattr(S, "art", None) or {}).get("lead")) or {}
    ns = sorted(S.notes.get("lead") or [], key=lambda n: n[0])
    for i, n in enumerate(ns):
        a = art.get(round(n[0], 3))
        if not a or not isinstance(a.get("glide"), (tuple, list)):
            continue
        p = ns[i - 1] if i else None
        if p is None or p[0] + p[2] < n[0] - .03 or p[1] == n[1] or abs(p[1] - n[1]) > 12:
            a.pop("glide")
        else:
            a["glide"] = (p[1] - n[1],) + tuple(a["glide"][1:])


def sing(S, window):
    """The notes of the lead lean into each other, and the last one of a phrase is held while nobody else is there. window: (way, from, to) - the part of every
    phrase that is the melody's; the rest is the singer's and stays empty."""
    if not mine(S) or not S.notes.get("lead"):
        return
    import composer as C
    way, _, b = window
    beat, ph = S.bar_s / 4, 2 * max(1, int(round(S.bpm / S.felt)), getattr(S, "tune_bars", 0) or 0) * S.bar_s
    ns = sorted(S.notes["lead"], key=lambda n: n[0])
    held, out = 0, []
    for i, n in enumerate(ns):
        t, m, d = n[0], n[1], n[2]
        name, t0, t1 = next(((k, b0 * S.bar_s, (b0 + nb) * S.bar_s) for k, b0, nb in S.sections if b0 * S.bar_s - .03 <= t < (b0 + nb) * S.bar_s - .03),
                            ("", 0.0, S.n_bars * S.bar_s))
        stop = t1
        if way != "off" and name.startswith(("hook", "verse")):
            stop = min(t1, t0 + (int((t - t0 + .03) / ph) + b) * ph)
        stop -= .03
        nx = ns[i + 1][0] if i + 1 < len(ns) else None
        if GF.wider(S) and _owner(S, t) in GF.GUESTS + ("organ_soft", "epiano_soft"):   # keys and a guitar say it short and lift the finger
            out.append((t, m, max(.08, min(d * .92, beat, stop - t, nx - t - .03 if nx is not None else 9e9))) + tuple(n[3:]))
            continue
        if nx is not None and nx <= stop + .09:
            gap = nx - (t + d)
            if gap < JOIN:                                                    # into the next one (and never on top of it)
                d = nx - t + .01
            elif gap > .9 * beat:
                d, held = max(d, min(HOLD * beat, nx - t - .5 * beat)), held + 1
        else:
            e = min(stop, t + max(HOLD * beat, d))
            nb_ = (int((t + .03) / S.bar_s) + 1) * S.bar_s
            if e > nb_ + .1 and any((m - q) % 12 in (1, 11) for q in _chord_at(S, nb_ + .05)) and m % 12 not in _chord_at(S, nb_ + .05):
                e = nb_                                                       # (the next chord would rub against it)
            d, held = max(min(d, max(.1, stop - t)), e - t), held + 1
        out.append((t, m, max(.08, d)) + tuple(n[3:]))
    S.notes["lead"] = out
    S.held = held
    C._no_rub(S)
    keep_place(S)


# ---------------------------------------------------------------- 4. room
def _drop(S, p, t0, t1):
    """A part steps out: nothing starts in t0..t1, and nothing rings into it."""
    out = []
    for n in S.notes.get(p) or []:
        if t0 - .03 <= n[0] < t1 - .03:
            continue
        if n[0] < t0 - .03 and n[0] + n[2] > t0:
            n = (n[0], n[1], max(.08, t0 - n[0])) + tuple(n[3:])
        out.append(n)
    S.notes[p] = out


def space(S, seed, window, named=()):
    """Under a voice: three parts at most, few chord strikes, and the lead only answers - in the second half of every four bars. The hook has one part more."""
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    on = lambda p, t0, t1: any(t0 - .03 <= n[0] < t1 - .03 for n in S.notes.get(p) or [])
    hooks = [(b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("hook")]
    most = GF.VERSE_PARTS
    if hooks and not (GF.wider(S) and (_stabs(S) or (S.design or {}).get("figure") == "none")):   # (those need their pad under the voice)
        most = min(most, max(2, sum(on(p, *hooks[0]) for p in MEL) - 1))
    r = random.Random(f"{seed}:gfunk-space")
    if GF.wider(S):
        _touch48(S, seed)
        _beds48(S, seed, named)
    if _fig(S) and S.inst.get("arp") in FIGURE:        # the players before took it out of the verses: the bounce goes on under the voice, each stroke by hand
        vs = [(b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("verse")]
        S.notes["arp"] = sorted([n for n in S.notes.get("arp") or [] if not any(a - .03 <= n[0] < z - .03 for a, z in vs)]
                                + [(max(0.0, n[0] + min(.012, max(-.006, r.gauss(.003, .003)))), n[1], n[2], n[3] * r.uniform(.93, 1.07)) for n in _strokes(S, ("verse",))])
    back, bed, k_ = r.choice((6, 7, 8, 10)), ((S.design or {}).get("carry") or {}).get("bed"), 0
    for name, b0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        for a in range(b0, b0 + nb, 4 * pf):
            t0, t1 = a * T, min(b0 + nb, a + 4 * pf) * T
            if hooks and window[0] != "off" and not (S.design or {}).get("lead_plan"):                                  # (no hook at all, or he wants it played all the way: the tune lives here)
                _drop(S, "lead", t0, min(t1, t0 + 2 * pf * T))
            here = [p for p in MEL if on(p, t0, t1)]
            soft = [p for p in ("double", "pad", "counter", "arp") if p in here]
            k_ += 1
            soft = soft[k_ // 2 % max(1, len(soft)):] + soft[:k_ // 2 % max(1, len(soft))]   # who stays takes turns, every eight bars
            soft.sort(key=lambda p: (S.inst.get(p) not in named, not (p == "arp" and _fig(S)) and not (p == "pad" and _stabs(S)), not (p == bed and name == "verse1")))   # (the figure is the bounce: it stays)
            room = max(0, most - len([p for p in here if p in ("chords", "lead")]))
            for p in soft[room:] + [p for p in ("double", "pad", "counter", "arp") if p not in here]:   # (what isn't here doesn't ring into it either)
                _drop(S, p, t0, t1)
        if not _stabs(S):
            S.notes["chords"] = _few(S.notes.get("chords") or [], b0, nb, T, back)
    if GF.wider(S) and (S.design or {}).get("figure") == "none" and S.inst.get("pad") not in named:   # no figure to ride on: a quiet pad carries the verses
        vs = [(b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("verse")]
        for p in ("double", "counter"):
            S.notes[p] = [n for n in S.notes.get(p) or [] if not any(a - .03 <= n[0] < z - .03 for a, z in vs)]
        rest = [n for n in S.notes.get("pad") or [] if not any(a - .03 <= n[0] < z - .03 for a, z in vs)]
        _lie(S, "pad", only=("verse",))
        S.notes["pad"] = sorted(rest + S.notes["pad"])
        _pad_early(S.design)
    return most


# ---- voices that answer in the hook, a lick that ends eight bars, long verses that grow
VOICES = {"talkbox": 3.0, "organ_soft": 2.0, "organ": 1.0}                    # who stands in for the backing singers (a choir isn't this music)
SUNG = {"long": ((0, 1.0),), "pickup": ((0, .16), (.25, .75)), "two": ((0, .45), (.5, .5))}   # an answer: (from, how long), as shares of the room it has
LICKS = ((8, 10, 11), (9, 10, 12, 14), (10, 11, 12), (8, 11, 14), (10, 12, 13, 14), (8, 9, 11, 14), (10, 13, 14))   # 16ths of the bar that ends eight


def _rests(S, a, z, least):
    """Where the lead is silent between a and z, for at least that long: [(from, to)]"""
    out, at = [], a
    for t, d in sorted((n[0], n[2]) for n in S.notes.get("lead") or [] if n[0] < z and n[0] + n[2] > a):
        if t - at >= least:
            out.append((at, t))
        at = max(at, t + d)
    return out + ([(at, z)] if z - at >= least else [])


def _near(pcs, mid, k):
    """k notes of a chord, close together around mid, low to high."""
    all_ = sorted((m for m in range(mid - 9, mid + 10) if m % 12 in pcs), key=lambda m: abs(m - mid))
    return sorted(all_[:k])


def voices_plan(S, seed, avail, recent=(), named=(), weights=None):
    """Are there background voices in this beat, whose sound, and how do they sing? Drawn once for the beat, so every take of it has the same band.
    A part he set himself is left alone."""
    x = S.inst.get("counter")
    if not x or x in named or any(v > 1 for v in (weights or {}).values()):
        return None
    r, late = random.Random(f"{seed}:gfunk-voices"), [(q or {}).get("who") for q in list(recent or [])[:2]]
    can = {k: v * (.5 if k in late else 1) for k, v in VOICES.items() if k in avail and k not in [i for p, i in S.inst.items() if p != "counter"] and (weights or {}).get(k, 1) > 0}
    if (S.design or {}).get("lead_role") == "guest":                          # (the keys or the guitar lead: only the talk box may be the other voice)
        can = {k: v for k, v in can.items() if k in GF.SIGNATURE}
    if GF.wider(S):
        can = {k: v * _rested(S, k) for k, v in can.items()}
    if not can or r.random() > .6:
        return None
    S.inst["counter"] = r.choices(list(can), weights=list(can.values()))[0]
    return {"who": S.inst["counter"], "way": r.choice(list(SUNG)), "notes": min(r.choice((2, 2, 3)), 2 if S.inst["counter"] == "talkbox" else 3),   # (a talk box says one note: sung twice, never a chord)
            "mid": r.choice((62, 64, 65))}


def voices(S):
    """Background voices, as this music has them: two or three notes held together where the lead rests in the hook, never over it. Every hook the same way. -> how many answers"""
    d, T = (S.design or {}).get("voices"), S.bar_s
    hook = next(((b, n) for k, b, n in S.sections if k.startswith("hook")), None)
    if not d:
        return 0
    before, out, last = [] if d["who"] in GF.GLIDERS else S.notes.get("counter") or [], [], -9   # (a lead that never rests: the organ may still play under the tune, a second sliding voice may not)
    S.notes["counter"] = before
    if not hook or not S.notes.get("lead"):
        return 0
    for a, z in _rests(S, hook[0] * T, sum(hook) * T, T * 5 / 16):
        t0 = -(-(a + .07) // (T / 8)) * (T / 8)                               # it comes in on an eighth, after the lead has let go
        t1 = min(z - .09, t0 + T)
        if t1 - t0 < T / 4 or t0 < last + 1.5 * T:
            continue
        for go, ln in SUNG[d["way"] if t1 - t0 > .45 * T else "long"]:
            at = t0 + round(go * (t1 - t0) / (T / 16)) * T / 16
            pcs = {m % 12 for m in _chord_at(S, at + .02)}
            out += [(at, m, max(.12, ln * (t1 - t0) - .02), .5 if go else .44) for m in _near(pcs, d["mid"], d["notes"])]
        last = t0
    many = len({round(n[0], 2) for n in out})
    if many < 2:
        if S.design.get("figure") == "none":                                  # no answers after all: then the figure plays
            S.design["figure"] = figure((S.seed or 0) * 10 + int(getattr(S, "alt", 0) or 0), S.inst["arp"], S.design.get("bass_riff"))
            S.notes["arp"] = sorted(_strokes(S))
        return 0
    d["on"], S.notes["counter"] = True, sorted(out)
    return many


VOICES_DB = -7.0                                                              # how far the voices stand behind the lead


def behind(S, mel, sr, his=None):
    """The voices as they sound: slow to speak, soft on top (nothing bright from 3 kHz up), and a step behind the lead. his: his own volumes, which stay on top of that."""
    import numpy as np
    from scipy.signal import butter, sosfilt
    if GF.wider(S):
        return _levels(S, mel, sr, his or {})
    x, lead, his = mel.get("counter"), mel.get("lead"), his or {}
    if x is None or lead is None or not S.notes.get("counter") or not S.design["voices"].get("on"):
        return
    y = sosfilt(butter(2, 3000, "lp", fs=sr, output="sos"), x, axis=0).astype(np.float32)
    env, n = np.zeros(len(y), np.float32), int(.07 * sr)
    for t, d in {(round(q[0], 3), round(q[2], 3)) for q in S.notes["counter"]}:
        a, z = max(0, int(t * sr) - 200), min(len(y), int((t + d + .6) * sr))
        env[a:z] = np.maximum(env[a:z], np.minimum(1.0, np.arange(z - a, dtype=np.float32) / n))
    y *= env[:, None] if y.ndim > 1 else env

    def level(z, notes):                                                      # while it plays, not over the silence between
        on = np.zeros(len(z), bool)
        for q in notes:
            on[int(q[0] * sr):int((q[0] + q[2]) * sr)] = True
        return float(np.sqrt(np.mean(np.square(z[on])))) if on.any() else 0.0
    a, b = level(y, S.notes["counter"]) / max(1e-6, his.get("counter", 1.0)), level(lead, S.notes["lead"]) / max(1e-6, his.get("lead", 1.0))
    if a > 1e-7 and b > 1e-7:
        y *= min(4.0, b * 10 ** (VOICES_DB / 20) / a)
    mel["counter"] = y


def licks(S, seed, recent=(), named=()):
    """The electric piano or organ and the funk figure take turns ending eight bars of a verse: three or four soft notes, this beat's own, and never where the lead speaks. -> how many"""
    if S.inst.get("chords") not in KEYS or not S.notes.get("chords") or not (S.design or {}).get("figure"):
        return 0
    r, T, j, many = random.Random(f"{seed}:gfunk-lick"), S.bar_s, 0, 0
    late = [tuple((q or {}).get("at") or ()) for q in list(recent or [])[:4]]
    at = r.choice([x for x in LICKS if x not in late])
    steps, vel = [r.choice((-1, -1, 1, -2, 2)) for _ in at], statistics.mean(n[3] for n in S.notes["chords"])
    sung = {n[1] % 12 for p in MEL for n in S.notes.get(p) or []}
    for name, b0, nb in S.sections:
        for b in range(b0 + 7, b0 + nb, 8) if name.startswith("verse") else ():
            j += 1
            t0 = b * T
            if j % 2 or any(n[0] < t0 + T and n[0] + n[2] > t0 + T / 2 for n in S.notes.get("lead") or []):
                continue                                                      # (the figure's own turn, or the lead is speaking)
            chord = {m % 12 for m in _chord_at(S, t0 + T / 2)}
            line = [m for m in range(67, 82) if m % 12 in chord or m % 12 in sung and all((m - c) % 12 not in (1, 11) for c in chord)]
            i = min(range(len(line)), key=lambda q: (line[q] % 12 not in chord, abs(line[q] - 74)))
            new = []
            for q, (p, st) in enumerate(zip(at, steps)):
                i = max(0, min(len(line) - 1, i + (st if q else 0)))
                if q == len(at) - 1:                                          # it comes to rest on the chord
                    i = min(range(len(line)), key=lambda x: (line[x] % 12 not in chord, abs(x - i)))
                end = at[q + 1] if q + 1 < len(at) else p + 2
                new.append((t0 + p * T / 16, line[i], (end - p) * T / 16 * .85, vel * (.95 if q else .85)))
            S.notes["chords"] = sorted(S.notes["chords"] + new)
            S.notes["arp"] = [n for n in S.notes.get("arp") or [] if not t0 + T / 2 - .03 <= n[0] < t0 + T - .03]
            many += 1
    if many:
        S.design["lick"] = {"at": list(at), "steps": steps}
    return many


def grow(S, seed, most, named=()):
    """A verse of twelve bars and more that stays the same from end to end gets one soft part from its middle on. -> how many verses"""
    T, many = S.bar_s, 0
    on = lambda p, b: any(b * T - .03 <= n[0] < (b + 1) * T - .03 or n[0] < b * T and n[0] + n[2] > b * T + .1 for n in S.notes.get(p) or [])
    can = [p for p in ("pad", "double") if S.notes.get(p) and p != (S.design or {}).get("hook_sound")]   # (what belongs to the hook stays there)
    for i, (name, b0, nb) in enumerate(S.sections):
        if not name.startswith("verse") or nb < 12:
            continue
        parts = [{p for p in MEL if p != "lead" and sum(on(p, b) for b in range(a, min(b0 + nb, a + 4))) >= 2} for a in range(b0, b0 + nb, 4)]
        there = {p for p in MEL if any(on(p, b) for b in range(b0 + nb // 8 * 4, b0 + nb))}
        if any(x != parts[0] for x in parts) or len(there) >= most:
            continue
        p = next((x for x in can[i % len(can):] + can if x not in there), None) if can else None
        if not p:                                                             # nobody is free to join: the funk figure comes in four bars later
            if "arp" in parts[0] and len(parts[0]) > 1 and S.inst.get("arp") not in named:
                S.notes["arp"] = [n for n in S.notes["arp"] if not b0 * T - .03 <= n[0] < (b0 + 4) * T - .03]
                many += 1
            continue
        have = {}
        for b in range(S.n_bars):
            g = [n for n in S.notes[p] if b * T - .03 <= n[0] < (b + 1) * T - .03]
            if g:
                have.setdefault(str(S.chords[b]), (b, g))
        new = []
        for b in range(b0 + nb // 8 * 4, b0 + nb):
            src = have.get(str(S.chords[b]))
            for n in src[1] if src else ():
                t = n[0] + (b - src[0]) * T
                new.append((t, n[1], min(n[2], (b0 + nb) * T - t - .05), n[3] * .8) + tuple(n[4:]))
        if new:
            S.notes[p] = sorted(S.notes[p] + new)
            many += 1
    return many


def _few(ns, b0, nb, T, back):
    """Two strikes of the chords in a verse bar: the first, and the one nearest to `back` (16ths). A chord rolled note by note is one strike."""
    out, bars = [], {}
    for n in sorted(ns, key=lambda n: n[0]):
        b = int((n[0] + .04) / T)
        (bars.setdefault(b, []) if b0 <= b < b0 + nb else out).append(n)
    for b, g in bars.items():
        hits = []
        for n in g:
            if hits and n[0] - hits[-1][0][0] < .05:
                hits[-1].append(n)
            else:
                hits.append([n])
        if len(hits) > 2 and not (max(len(h) for h in hits) == 1 and len({n[1] for n in g}) == len(g) and len(g) <= 5):
            second = min(hits[1:], key=lambda h: abs((h[0][0] - b * T) / T * 16 - back))
            hits = [hits[0], second]
        out += [n for h in hits for n in h]
    return sorted(out, key=lambda n: n[0])


# ---------------------------------------------------------------- 5. the lead's plan: why it comes in, where, for how long, when it returns
# What several guides agree on: the intro (4-8 bars) presents the theme on the lead; the lead is the hook, it doesn't run all the way through; in a verse it answers
# the voice with a short figure that returns. What none of them answers is OUR CHOICE:
SHARE = (.20, .45)                                                             # how much of the intro, the verses and the hooks it sounds (half of every hook is the singer's)
ANSWER_EVERY = (4, 8)                                                          # bars from one answer to the next in a verse; an answer is one bar
FREE = 8                                                                       # bars: one stretch of a verse at least this long has no lead at all
OPENS = (2, 4)                                                                 # bars the theme takes in the intro
FLICK = .25                                                                    # how many beats flick a held note against the next key, once (one guide: a player's hand trick)
ROLES = {"signature": 3, "hook": 3, "answer": 4, "saved": 2}
WHY = {"opens": "it presents the theme", "theme": "it is the hook's melody", "answer": "it answers the singer", "bridge": "it takes the bridge alone", "closes": "it says goodbye"}
NAMES = {"gfunk_whistle": "whistle", "talkbox": "talk box", "synth_lead": "synth lead"}


def _entrances(S, p, window, u, wide):
    """The plan as places: [[section, first bar, bars, why, the tune's lines]]. u: bars in a line; wide: a line needs two of them where nobody sings."""
    out, seen, own = [], 0, 2 if wide else 1
    verses = sum(k.startswith("verse") for k, _, _ in S.sections)
    for i, (name, b0, nb) in enumerate(S.sections):
        kind, n = name.rstrip("0123456789"), nb // u
        to_hook = i + 1 < len(S.sections) and S.sections[i + 1][0].startswith("hook")
        add = lambda at, lines, why, step=own: out.append([name, b0 + at * u, len(lines) * step * u, why, list(lines)])
        if kind == "intro" and p["opens"]:
            if p["opens"] == 4 and n >= 4 * own:
                add(0, (0, 1, 0, 3), "opens")
            elif n >= 2 * own:
                add(n - 2 * own if p["late"] else 0, (0, 1), "opens")         # the first bars, or the last ones before the voice
                if n >= 6 * own and not p["late"]:
                    add(4 * own, (0, 3), "opens")
        elif kind == "hook":
            for at in range(0, n - 1, 2):
                add(at, (at // 2 % 4,), "theme", 2)
        elif kind == "verse":
            seen += 1
            e = p["every"]
            if not e or seen < min(p["since"], verses):
                continue
            last, spots = n - 2, []
            for at in range(e - 2, n - 1, e):
                if at == last and to_hook and window[2] > .5:                 # the way into the hook is made there: an answer would be cut in half
                    at -= 4
                if at >= 2 and at not in spots:
                    spots.append(at)
            for at in spots:
                add(at, (p["words"],), "answer", 2)
        elif kind == "bridge" and p["bridge"] and n >= 4 * own:
            add(0, (1, 3) if n < 6 * own or p["opens"] != 4 else (1, 0, 1, 3), "bridge")
        elif kind == "outro" and p["closes"] and n >= 2 * own:
            add(0, (0, 3), "closes")
    return out


def _plan_like(a, b):
    ks = ("role", "opens", "late", "every", "since", "words", "bridge", "closes")
    return sum(a.get(k) == b.get(k) for k in ks) / len(ks)


def lead_plan(S, seed, recent=(), window=("answer", .5, 1.0), u=1, wide=False, more=False):
    """This beat's plan for its lead, drawn once and unlike the last beats' plans (recent: theirs)."""
    r = random.Random(f"{seed}:gfunk-lead-plan")
    recent, best = [x for x in recent or [] if x], None
    sung = any(k.startswith("hook") for k, _, _ in S.sections)
    secs = [(k, b, n) for k, b, n in S.sections if k.startswith(("intro", "verse", "hook"))]
    who = _second(S, seed, (getattr(S, "replay", None) or {}).get("recent")) if GF.wider(S) else None   # version 48: somebody takes turns with it
    alone = any(k == "bridge" and n // u >= (8 if wide else 4) for k, _, n in S.sections)
    guest = who and S.design.get("lead_role") == "guest"
    for _ in range(60):
        role = r.choices(list(ROLES), weights=list(ROLES.values()))[0]
        p = {"role": role, "opens": 0 if role == "saved" else 4 if role == "signature" and r.random() < .7 else r.choice(OPENS), "late": role != "signature" and r.random() < .35,
             "every": r.choice(ANSWER_EVERY) if role == "answer" else 8 if role == "saved" and r.random() < .5 else 0, "since": 2 if role == "saved" or r.random() < .5 else 1,
             "words": r.choice((0, 1)), "bridge": r.random() < .5, "closes": role == "signature" or r.random() < .55}
        if not sung:                                                          # no hook at all: the tune lives in the verses
            p.update(role="answer", every=4, since=1)
        if who:                                                               # there is something to take turns with
            p.update(bridge=p["bridge"] or alone, every=p["every"] or (8 if guest or not alone else 0), closes=p["closes"] or bool(guest))
        if more:                                                              # version 72: a lead that carries the song: it opens, answers, takes the bridge and closes
            p.update(role="hook" if role == "saved" else role, opens=p["opens"] or 4, bridge=True, closes=True, every=p["every"] or r.choice(ANSWER_EVERY))
        at = _entrances(S, p, window, u, wide)
        line = 2 * (window[2] - window[1])
        part = sum((x[2] if x[3] == "opens" else line * len(x[4]) * u) * .75 for x in at if x[3] in ("opens", "theme", "answer")) / max(1, sum(n for _, _, n in secs))
        free = 0
        for k, b, n in secs:
            if k.startswith("verse"):
                on = [b - 1] + [int(x[1]) for x in at if x[0] == k] + [b + n]
                free = max(free, max(y - x - (2 * u if x >= b else 1) for x, y in zip(on, on[1:])))
        s = r.random() * .3 - 4 * max(0, SHARE[0] - part, part - (.65 if more else SHARE[1])) - (1.0 if free < FREE and sung else 0)
        s -= sum(w * _plan_like(p, q) for w, q in zip((1.2, .8, .6, .4, .3, .2), recent)) + 1.5 * any(_plan_like(p, q) == 1 for q in recent) + .6 * (bool(recent) and recent[0].get("role") == role)
        if best is None or s > best[0]:
            best = (s, dict(p, at=at))
    if who:
        jobs = _jobs(S, best[1], seed, who)
        S.design["second"] = {"who": who, "jobs": jobs} if jobs else None
        S.inst["counter"] = who if jobs else S.inst["counter"]
    if GF.wider(S) and S.design.get("lead_role") == "guest" and not S.design.get("second"):
        _signature(S)
    return dict(best[1], flick=random.Random(f"{seed}:gfunk-hand").random() < FLICK)


def perform(S, plan, seed, tune, scale, up, window, first, u, ext):
    """The lead's notes, written from its plan. first: the 16th of a phrase where the melody's part begins; up: the octave the tune was laid in."""
    import composer as C
    r = random.Random(f"{seed}:gfunk-perform")
    st16, out = S.bar_s / 16, []
    swing = lambda st: (S.swing * st16 * .5) if st % 2 == 1 else 0.0
    answers = [x for x in plan["at"] if x[3] == "answer"]
    vel = {"opens": .56, "theme": .6, "answer": .5, "bridge": .52, "closes": .54}
    for x in plan["at"]:
        name, b0, bars, why, lines = x
        step = bars // len(lines)
        off = first if why in ("theme", "answer") else 0
        got = []
        for j, ln in enumerate(lines):
            part = tune["parts"][ln]
            if why == "answer":                                               # a short figure: the line's last words, always the same ones ...
                part = part[-3:]
                k = answers.index(x)
                if k and (k % 3 == 2 or k == len(answers) - 1) and tune["parts"][3]:   # ... and now and then it comes home at the end
                    h = min((tune["parts"][3][-1][2] % 7 + 7 * q for q in range(-2, 4)), key=lambda q: abs(q - part[-1][2]))
                    part = part[:-1] + [(part[-1][0], part[-1][1], h)]
            for i, (o, d, n__) in enumerate(part):
                st = (off + o) * u
                b = b0 + j * step + st // 16
                if b >= S.n_bars:
                    break
                deg, sc = S.chords[b]
                cp, _ = C.chord_notes(sc, S.tonic, deg, ext)
                n = S.tonic + sc[n__ % 7] + 12 * (n__ // 7) + up
                if (d >= 3 or o % 4 == 0) and n % 12 not in cp and (d >= 6 or any((n - q) % 12 in (1, 11) for q in cp)):   # only what would rub, or a long goodbye off the chord
                    n = min((n + q for q in (1, -1, 2, -2, 3, -3) if (n + q) % 12 in cp), key=lambda z: abs(z - n), default=n)
                hard = 1.06 if i == 0 or n__ == max(q[2] for q in part) else .96
                got.append(((b0 + j * step) * S.bar_s + st * st16 + swing(st % 16), n, max(st16, d * u * st16 * .96), vel[why] * hard * r.uniform(.95, 1.03)))
        out += got
    S.notes["lead"] = sorted(out, key=lambda n: n[0])


def _mine_at(S, x):
    t0, t1 = x[1] * S.bar_s - .05, (x[1] + x[2]) * S.bar_s - .05
    return [n for n in S.notes.get("lead") or [] if t0 <= n[0] < t1]


def only_planned(S, count=False):
    """Nobody else writes for the lead. count: remember how long every entrance is, before anybody can cut it."""
    p = (S.design or {}).get("lead_plan")
    if not p:
        return
    keep = [n for x in p["at"] for n in _mine_at(S, x)]
    S.notes["lead"] = sorted(set(keep), key=lambda n: n[0])
    if count:
        S.said = [(len(g), g[-1][0], g[-1][2]) if g else (0, 0, 0) for g in (_mine_at(S, x) for x in p["at"])]
    if (S.design.get("carry") or {}).get("answered"):
        S.design["carry"]["answered"] = 0


def whole_or_gone(S):
    """An entrance somebody cut into isn't played at all: no stumps, no lonely note."""
    p = (S.design or {}).get("lead_plan")
    if not p:
        return
    for x, (n, t, d) in zip(p["at"], getattr(S, "said", ())):
        g = sorted(_mine_at(S, x))
        if g and (len(g) < max(2, n) or g[-1][0] < t - .1 or g[-1][2] < .6 * d):
            gone = set(g)
            S.notes["lead"] = [q for q in S.notes["lead"] if q not in gone]


# ---------------------------------------------------------------- version 72: the band of today's g-funk
# Seven modern instrumentals, measured (general numbers, nobody's notes): keys and pads lie an octave over the bass's place (their middle note 67-78, ours 53-64), the bass's notes
# run into each other (39-79 % of them, ours 1-57 %), and in some the keys rest for whole blocks while the figure and the bass carry on. A keys guide says the same of the height
KEYS_LOW, PAD_LOW = 64, 62
FLOWS = (.6, .9)                                                              # how many of the places where the bass may run on do
MOST_BASS = .68                                                              # how much of the time it may sound
KEYS_REST = .7                                                                # beats whose keys rest for a block


LONG_LEAD = .7                                                                # beats whose lead plays on through most of every phrase of the hook (the verses keep their room)
KEYS_NOTES, PAD_NOTES = 3, 2                                                  # one strike of the keys; the pad beside them


def long_lead(seed):
    return random.Random(f"{seed}:gfunk-long-lead").random() < LONG_LEAD


def modern(S):
    """Is this the g-funk of today (aims.MODERN), not the 90s one and nothing older?"""
    return bool(getattr(S, "gf", False)) and bool((getattr(S, "own_aim", None) or {}).get("modern"))


def _up(ms, low, root=None):
    """A chord lifted off the bass's place: note by note an octave up, the root left to the bass, no two notes that rub."""
    ms = sorted(set(ms))
    if root is not None and len({m % 12 for m in ms}) >= 4:
        ms = [m for m in ms if m % 12 != root]
    out = []
    for m in ms:
        while m < low:
            m += 12
        out.append(m)
    out = sorted(set(out))
    for i in range(len(out) - 1):
        if out[i + 1] - out[i] == 1:                                          # a ninth beside its third: the lower one goes over the top
            out[i] += 12
    return sorted(set(out))


def higher(S, named=()):
    """The keys and the pad in the place they have today. What somebody chose himself stays where it was."""
    import composer as C
    did = 0
    for part, low in (("chords", KEYS_LOW), ("pad", PAD_LOW)):
        ns = sorted(S.notes.get(part) or [])
        if not ns or S.inst.get(part) in named or C.his_pick(S, part, S.inst.get(part)):
            continue
        out, i = [], 0
        while i < len(ns):
            g = [n for n in ns[i:i + 8] if n[0] - ns[i][0] < .05]             # one strike
            i += len(g)
            deg, sc = S.chords[min(int((g[0][0] + .04) / S.bar_s), S.n_bars - 1)]
            root = C.chord_notes(sc, S.tonic, deg, 7)[1] % 12
            new = _up([n[1] for n in g], low, root)
            most = PAD_NOTES if part == "pad" and S.notes.get("chords") else KEYS_NOTES
            for out_ in (7, 0):                                               # fewer notes at once: the fifth goes first, then the root (the bass has it)
                if len(new) > most:
                    new = [m for m in new if (m - root) % 12 != out_] or new
            g = sorted(g, key=lambda n: n[1])
            for j, m in enumerate(new):
                n = g[min(j, len(g) - 1)]
                out.append((n[0], m) + tuple(n[2:]))
        S.notes[part] = sorted(out)
        did += 1
    return did


def flows(S, seed):
    """The bass's notes run into each other at the same places every two bars; the longest rest stays a rest. Not in front of a slide, and an 808 follows the kick."""
    ns, T = sorted(S.notes.get("bass") or []), S.bar_s
    if len(ns) < 8 or S.inst.get("bass") == "808" or ((S.design or {}).get("bass_riff") or {}).get("way") == "long":
        return 0
    s16, art = T / 16, (getattr(S, "art", None) or {}).get("bass") or {}
    ends = [round((b + n) * T, 3) for _, b, n in S.sections]
    key = lambda n: (int((n[0] + .03) / T) % 2, round(((n[0] + .03) % T - .03) / s16) % 16)
    gaps = {}
    for a, b in zip(ns, ns[1:]):
        gaps.setdefault(key(a), []).append(b[0] - a[0] - a[2])
    mid = {k: statistics.median(v) for k, v in gaps.items() if len(v) >= 3}
    if len(mid) < 3:
        return 0
    rest = max(mid, key=lambda k: (mid[k], k))
    can = sorted(k for k in mid if k != rest and mid[k] <= 5 * s16)
    r = random.Random(f"{seed}:gfunk-flows")
    go = set(r.sample(can, min(len(can), max(1, round(len(can) * r.uniform(*FLOWS))))))
    on = [i for i, (a, b) in enumerate(zip(ns, ns[1:])) if key(a) in go and b[1] != a[1] and .02 < b[0] - a[0] - a[2] <= 5 * s16
          and not (art.get(round(b[0], 3)) or {}).get("glide") and not any(a[0] < e - .02 <= b[0] for e in ends)]
    import together as TG
    early = [(t, TG._pcs(S, b, (0, 2, 4, 6))) for t, b in TG.early(S)]
    on = [i for i in on if not any(ns[i][1] % 12 not in new and ns[i][0] <= t + .05 < ns[i + 1][0] - .05 for t, new in early)]   # it doesn't ring into a chord that comes early
    span = T * len({int((n[0] + .03) / T) for n in ns})
    while go and sum(n[2] for n in ns) + sum(ns[i + 1][0] - ns[i][0] - ns[i][2] for i in on) > MOST_BASS * span:   # it still has to breathe
        go.discard(max(go, key=lambda k: (mid[k], k)))
        on = [i for i in on if key(ns[i]) in go]
    out = list(ns)
    for i in on:
        a = ns[i]
        out[i] = (a[0], a[1], ns[i + 1][0] - a[0] - .01) + tuple(a[3:])
        at = round(a[0], 3)
        if (art.get(at) or {}).get("cut"):
            art[at] = {k: v for k, v in art[at].items() if k != "cut"}
    many = len(on)
    S.notes["bass"] = out
    return many


def keys_rest(S, seed, named=()):
    """In some beats the keys let go for the last four bars of a verse: the figure and the bass carry it, and the hook brings them back."""
    import composer as C
    r, T, pf = random.Random(f"{seed}:gfunk-keys-rest"), S.bar_s, max(1, int(round(S.bpm / S.felt)))
    if r.random() >= KEYS_REST or not _fig(S) or S.inst.get("chords") in named or C.his_pick(S, "chords", S.inst.get("chords")):
        return None
    n = 4 * pf
    vs = [(b, nb) for i, (k, b, nb) in enumerate(S.sections) if k.startswith("verse") and nb >= 2 * n and i + 1 < len(S.sections) and S.sections[i + 1][0].startswith("hook")]
    for b, nb in vs[1:] + vs[:1]:
        a, z = (b + nb - n) * T, (b + nb) * T
        if all(any(t * T - .03 <= x[0] < (t + 1) * T - .03 for x in S.notes.get("arp") or []) for t in range(b + nb - n, b + nb)):
            S.notes["chords"] = [(x[0], x[1], min(x[2], a - x[0] + .35)) + tuple(x[3:]) if x[0] < a < x[0] + x[2] else x for x in S.notes.get("chords") or [] if not a - .03 <= x[0] < z - .03]
            return [b + nb - n, n]
    return None


def today(S, seed, named=()):
    """The last look at a beat of today's g-funk. S.design["today"] says what was done."""
    if modern(S):
        S.design["today"] = {"rest": keys_rest(S, seed, named), "higher": higher(S, named), "flows": 0 if S.inst.get("bass") in named else flows(S, seed)}


def settle(S, seed):
    """After the hooks are copies of each other: the plan says what is really played, and a held note may be flicked once."""
    p = (S.design or {}).get("lead_plan")
    if not p:
        return
    p["at"] = [x for x in p["at"] if x[3] == "theme" or len(_mine_at(S, x)) >= 2]
    h = next(((b, n) for k, b, n in S.sections if k.startswith("hook")), None)
    first = [x for x in p["at"] if x[3] == "theme" and h and h[0] <= x[1] < sum(h)]
    p["at"] = [x for x in p["at"] if x[3] != "theme"]
    for k, b, n in S.sections:                                                # every hook is hook 1, round again when it is longer
        if k.startswith("hook") and h:
            p["at"] += [[k, b + go + x[1] - h[0]] + x[2:] for go in range(0, n, h[1]) for x in first if go + x[1] - h[0] < n]
    p["at"] = sorted((x for x in p["at"] if len(_mine_at(S, x)) >= 2), key=lambda x: x[1])
    ok = {n for x in p["at"] for n in _mine_at(S, x)}
    S.notes["lead"] = [n for n in S.notes["lead"] if n in ok]
    if p["flick"] and GF.wider(S) and (S.inst.get("lead") in GF.GUESTS or (S.design.get("second") or {}).get("who") in GF.GUESTS + GF.WINDS + ("organ_soft",)):
        p["flick"] = False                                                    # (a trick of a synth player's hand)
    if p["flick"]:
        p["flick"] = _flick(S, [x for x in p["at"] if x[3] not in ("theme", "opens")] or [x for x in p["at"] if x[3] == "opens"], seed)
    sung = [(b * S.bar_s, (b + n) * S.bar_s) for k, b, n in S.sections if k.startswith(("intro", "verse", "hook"))]
    p["share"] = round(sum(n[2] for n in S.notes["lead"] if any(a - .05 <= n[0] < b - .05 for a, b in sung)) / max(1e-6, sum(b - a for a, b in sung)), 3)
    words = {}
    for x in p["at"]:
        for ln in ([("answer", x[4][0])] if x[3] == "answer" else [("line", q) for q in x[4]]):
            words[ln] = words.get(ln, 0) + 1
    p["returns"] = max(words.values(), default=1) - 1
    if GF.wider(S):
        _hand_over(S)
        _tidy48(S)


def _flick(S, at, seed):
    """One held note, once in the beat: the hand taps the next key two or three times while the note is held."""
    r = random.Random(f"{seed}:gfunk-flick")
    lo, hi = (_where(S, S.inst["lead"]) if mine(S) else ((0, 0), (0, 127)))[1]
    can = [n for x in at for n in _mine_at(S, x)[-1:] if n[2] >= 1.2 * S.bar_s / 4 and n[0] + max(.4 * n[2], .25) + .5 < (x[1] + x[2]) * S.bar_s]
    if not can:
        return False
    t, m, d, v = r.choice(can)[:4]
    n = next(n for n in S.notes["lead"] if n[0] == t and n[1] == m)
    deg, sc = S.chords[min(int((t + .03) / S.bar_s), S.n_bars - 1)]
    top = next((m + k for k in (2, 1) if (m + k - S.tonic) % 12 in {q % 12 for q in sc} and m + k <= hi), None)
    if top is None:
        return False
    s, k = .085, r.choice((2, 3))
    t0, new = t + max(.4 * d, .25), []
    new.append((t, m, t0 - t + .005, v) + tuple(n[4:]))
    for i in range(k):
        new += [(t0 + 2 * i * s, top, s + .005, v * .8) + tuple(n[4:]), (t0 + (2 * i + 1) * s, m, (s + .005) if i + 1 < k else t + d - t0 - (2 * i + 1) * s, v * .86) + tuple(n[4:])]
    S.notes["lead"] = sorted([q for q in S.notes["lead"] if q is not n] + new, key=lambda q: q[0])
    art = ((getattr(S, "art", None) or {}).get("lead"))
    old = next((a["glide"] for a in (art or {}).values() if isinstance(a.get("glide"), (tuple, list))), None)
    if old:                                                                   # (the same slide as everywhere, quick enough for the hand)
        for a, b in zip(new, new[1:]):
            art[round(b[0], 3)] = {"glide": (a[1] - b[1], min(old[1], 40)) + tuple(old[2:])}
    return True


def _say_plan(S):
    p = (S.design or {}).get("lead_plan")
    if not p or not p["at"]:
        return ""
    who, of = NAMES.get(S.inst.get("lead"), "lead") if not GF.wider(S) else GF.SOUNDS.get(S.inst.get("lead"), str(S.inst.get("lead")).replace("_", " ")), lambda w: [x for x in p["at"] if x[3] == w]
    b = []
    if of("opens"):
        b.append(f"opens the beat for {sum(x[2] for x in of('opens'))} bars")
    if of("theme"):
        b.append(("comes in with the first hook: " if not of("opens") else "") + "is the hook's melody, two bars at a time, " + ("a third" if (getattr(S, "feel", None) or {}).get("voice") == "less" else "half") + " of them left to the voice")
    if of("answer"):
        n = len(of("answer"))
        b.append(f"answers the singer {n} time{'s' if n > 1 else ''} in the verses, a bar each")
    else:
        b.append("stays out of the verses")
    if of("bridge"):
        b.append(f"takes {of('bridge')[0][2]} bars of the bridge")
    if of("closes"):
        b.append("says goodbye in the outro")
    return f"the {who} " + "; ".join(b) + f"; its phrase returns {p['returns']} times, it sounds {round(100 * p['share'])}% of the intro, verses and hooks" + (", and one held note is flicked by hand" if p["flick"] else "")


def say(S):
    """For the team's report, in plain words."""
    if not getattr(S, "gf", False):
        return ""
    f = (S.design or {}).get("bass_riff")
    b = []
    if f and not f.get("way"):
        b.append(f"the bass says one figure of two bars ({len(f['bars'][0])} and {len(f['bars'][1])} notes) and rests after it" + (", with one more word in the hooks" if f.get("more") else ""))
    if GF.wider(S):
        b += _say48(S)
    if (S.design or {}).get("figure"):
        if S.inst.get("bass") == "moog_bass" and S.design.get("bass_patch"):
            b.append(f"a {S.design['bass_patch']['name']} synth bass")
        if _fig(S):
            b.append(f"the {str(S.inst.get('arp')).replace('_', ' ')} plays one small figure with a hole in it, over the {str(S.inst.get('chords')).replace('_', ' ')}")
    if mine(S) and getattr(S, "held", 0):
        b.append("the lead's notes lean into each other and the last one of a phrase is held")
    if _say_plan(S):
        b.append(_say_plan(S))
    d = S.design or {}
    if (d.get("voices") or {}).get("on"):
        b.append(f"where the lead rests in the hook, {d['voices']['notes']} soft voices answer ({d['voices']['who'].replace('_', ' ')})")
    if d.get("lick") and (_fig(S) or not GF.wider(S)):
        b.append(f"the {str(S.inst.get('chords')).replace('_', ' ')} and the {str(S.inst.get('arp')).replace('_', ' ')} take turns ending eight bars")
    b.append(f"at most {GF.VERSE_PARTS} parts under the voice")
    if d.get("today"):
        b.append(_say_today(S))
    return ("90s g-funk: " if (S.replay or {}).get("era") else "g-funk: ") + "; ".join(b)


def _say_today(S):
    """What makes this one g-funk of today, as far as it was really done."""
    t, b = S.design["today"], []
    if (getattr(S, "feel", None) or {}).get("voice") == "less":
        b.append("the lead carries the hooks and leaves about a third of every line to a voice")
    if t.get("higher"):
        b.append("the keys sit higher and play few notes at once")
    if t.get("flows"):
        b.append("the bass's notes run into each other")
    if t.get("rest"):
        b.append("the keys rest before a hook")
    return "the clean sound of today" + (": " + ", ".join(b) if b else "")

# ---------------------------------------------------------------- 6. version 48: more of the forms this music really has (RESEARCH_V48_GFUNK_HOUSE.md, part A)
# Two leads that take turns, five kinds of lead, four kinds of bed, six ways for the bass. What is drawn is written into S.design; gfunk.check reads it there.
# Shares without a source are the studio's own choice, for the ear to judge.
_LOW, _KEYS_HI, _GUITAR = ((63, 74), (60, 79)), ((66, 77), (60, 83)), ((63, 74), (57, 79))
PLACE48 = {"square_lead": _LOW, "synth_lead": _LOW, "epiano": _KEYS_HI, "epiano_soft": _KEYS_HI, "wurli": _KEYS_HI, "organ": _KEYS_HI, "organ_soft": _KEYS_HI, "guitar": _GUITAR,
           "flute": ((72, 83), (67, 88)), "alto_sax": ((60, 70), (55, 77))}
#            weight, its sounds. As no kind follows itself, these come out near 35 / 25 / 15 / 15 / 10 in a hundred beats
LEADS48 = {"whistle": (35, ("gfunk_whistle",)), "talk box": (30, ("talkbox",)), "low synth": (22, ("square_lead", "square_lead", "synth_lead")), "keys": (12, ("organ", "wurli", "epiano")),
           "guitar": (8, ("guitar",))}
# who takes turns with it. The wind players are rare guests; no plucked sound at all
SECONDS = {"whistle": {"talkbox": 38, "wurli": 14, "epiano": 14, "organ": 14, "guitar": 12, "flute": 2, "alto_sax": 2},
           "talk box": {"square_lead": 20, "wurli": 16, "epiano": 16, "organ": 16, "guitar": 14, "gfunk_whistle": 10, "flute": 2, "alto_sax": 2},
           "low synth": {"talkbox": 45, "wurli": 13, "epiano": 13, "organ": 13, "guitar": 10, "flute": 2, "alto_sax": 2},
           "guest": {"talkbox": 50, "square_lead": 22, "synth_lead": 8, "gfunk_whistle": 20}}
BEDS = {"keys": (55, ("epiano", "epiano_soft", "wurli")), "organ": (15, ("organ", "organ_soft")), "pad": (20, GF.SOFT_BEDS), "stabs": (10, (GF.STABS,))}
KEY_STABS = ((0, 6), (0, 10), (0, 7), (0, 6, 10), (0, 3))                      # an electric piano that touches and lets go (16ths)
WAYS_BASS = {"figure": 35, "octave": 20, "eighths": 15, "slide": 18, "passing": 8, "long": 4}
BASS_SAYS = {"figure": "one short figure of two bars that rests", "octave": "the root and its octave, bouncing, short", "eighths": "round eighths on the root with a hole in every bar",
             "slide": "a short figure that slides up into its root now and then", "passing": "a short figure with a passing note towards the next chord", "long": "one long low root a bar"}
TEMPOS = (((91, 98), 75), ((86, 90), 15), ((99, 102), 10))                     # beats a minute, share
COLOURS = {7: 50, 9: 40, 11: 10}                                               # how far the chords are built up
STAYS = .2                                                                     # how many beats keep their verses on the home chord
OPENS8 = .3                                                                    # how many beats open for eight bars, where there is time
NO_FIGURE = .3                                                                 # of the beats that could go without a funk figure
HAND48 = {"tambourine": .40, "shaker": .33, "conga": .27}                      # in three beats of four
CONGAS = (((3, .7), (6, 1), (11, .6), (14, 1)), ((2, .6), (7, 1), (10, .8)), ((6, 1), (7, .6), (14, .9)), ((3, .8), (10, 1), (11, .6)), ((1, .5), (6, 1), (9, .6), (14, .9)))   # where, how strong; the snare's places stay free
SECOND_DB = -1.0                                                               # the second lead beside the first one


def _late(recent):
    """The designs of the last beats, newest first."""
    return [(x or {}).get("design") or {} for x in recent or []]


def _kind(x):
    return next((k for k, (_, xs) in LEADS48.items() if x in xs), None)


def _draw(r, w):
    w = {k: v for k, v in w.items() if v > 0}
    return r.choices(list(w), weights=list(w.values()))[0] if w else None


def _where(S, x):
    """Where a voice sings: (its middle, its limits)."""
    return PLACE48[x] if GF.wider(S) and x in PLACE48 else PLACE[x]


def tempo(seed, recent):
    """Most beats where most of the songs are, some a little slower or quicker, and not the last beats' tempo again."""
    r = random.Random(f"{seed}:gfunk-tempo")
    last = [float((x or {}).get("bpm") or 0) for x in list(recent or [])[:4]]
    (lo, hi), _ = r.choices(TEMPOS, weights=[w * (.4 if last and a <= last[0] <= b and w < 50 else 1) for (a, b), w in TEMPOS])[0]
    ts = range(lo, hi + 1)
    return float(r.choices(ts, weights=[min([1.0] + [(.05, .3)[abs(t - b) > .5] if abs(t - b) < 1.6 else 1.0 for b in last]) for t in ts])[0])


def _lead48(seed, recent, avail, w_):
    """Five kinds of lead at their shares. A whistle never follows a beat that had one, nor an old beat's high synth; no kind comes twice in a row."""
    if any(v > 1 for x, v in w_.items() if x not in GF.LEADS):                # (he turned another one up: his choice)
        return None
    top = [x for x in GF.LEADS if x in avail and w_.get(x, 1) >= 100]
    late, r = list(recent or [])[:6], random.Random(f"{seed}:gfunk-lead")
    was = [((x.get("inst") or {}).get("lead"), set((x.get("inst") or {}).values()), (x.get("design") or {}).get("lead_role")) for x in late]
    high = bool(was) and ("gfunk_whistle" in was[0][1] or was[0][0] == "synth_lead" and not was[0][2])
    w, no = {}, set()
    for k, (share, xs) in LEADS48.items():
        can = [x for x in xs if x in avail and w_.get(x, 1) > 0 and (not top or x in top)]
        n = [i for i, (x, _, _) in enumerate(was) if _kind(x) == k]
        if can:
            w[k] = share * max(w_.get(x, 1) for x in can) * (.7 if 1 in n else 1.0) * (1.9 if k == "whistle" else .4 if k == "low synth" and high else 1.0)   # (1.9: it sits out after itself, so it comes more often when it may)
            if 0 in n or k == "whistle" and high:
                no.add(k)
    k = _draw(r, {x: v for x, v in w.items() if x not in no} or w)
    if k is None:
        return None
    last = next((x for x, _, _ in was if _kind(x) == k), None)
    can = [x for x in LEADS48[k][1] if x in avail and w_.get(x, 1) > 0 and (not top or x in top)]
    return r.choice([x for x in can if x != last] or can)


def _bed48(seed, inst, recent, avail, keep, w):
    """What the chords are played on. A sound he named or turned up stays."""
    x, r = inst.get("chords"), random.Random(f"{seed}:gfunk-bed")
    if x in keep or w.get(x, 1) > 1:
        return x
    late = [((q.get("inst") or {}).get("chords")) for q in list(recent or [])[:4]]
    kind = lambda y: next((k for k, (_, xs) in BEDS.items() if y in xs), None)
    ws = {k: share * (.45 if late and kind(late[0]) == k and k != "keys" else 1) for k, (share, xs) in BEDS.items() if any(y in avail and w.get(y, 1) > 0 and y != inst.get("lead") for y in xs)}
    if inst.get("lead") in KEYS and "pad" in ws:                              # keys on top: something else lies under them
        ws["pad"] *= 2
    k = _draw(r, ws)
    if k is None:
        return x
    can = {y: w.get(y, 1) * (.15 if y in late[:1] else .5 if y in late[1:3] else 1) for y in BEDS[k][1] if y in avail and w.get(y, 1) > 0 and y != inst.get("lead")}
    return _draw(r, can) or x


def _stabs(S):
    """Is the bed the clavinet's short strokes? (Then they are the figure, and a quiet pad lies under them.)"""
    return GF.wider(S) and S.inst.get("chords") == GF.STABS and bool((S.design or {}).get("clav"))


def _fig(S):
    """The figure the third player keeps going, if this beat has one."""
    f = (S.design or {}).get("figure")
    return f if isinstance(f, dict) and not _stabs(S) else None


def _his48(S, part):
    """(his Mixer weights for a part, may the studio still choose it?)"""
    import composer as C
    w = {x: C._wnum(v) for x, v in (((S.prefs or {}).get("inst") or {}).get(part) or {}).items()}
    return w, C.mix_gains(S).get(part, 1.0) > 0 and not any(v > 1 for v in w.values())


def _own48(S, r, named):
    """The rest of own_way: who leads in which role, and how a new bed is played."""
    d, x, lead_ = S.design, S.inst.get("chords"), S.inst.get("lead")
    w, free = _his48(S, "lead")
    role = None if lead_ in named or w.get(lead_, 1) > 1 else "guest" if lead_ in GF.GUESTS else "low" if lead_ in GF.LOW_SYNTH else "lead" if lead_ in PLACE else None
    open_ = S.inst.get("counter") not in named and _his48(S, "counter")[1] and ((S.prefs or {}).get("feel") or {}).get("voice") != "off"
    if role:
        d["lead_role"] = role
    if role == "guest" and not open_:
        _signature(S)
        role = d["lead_role"]
    S.turns_free = bool(open_ and role)
    if role in ("low", "guest"):
        d["tone"]["lead"] = "warm" if S.inst["lead"] == "synth_lead" else r.choice(("soft", "warm"))
    if x in named:
        return
    if x in GF.SOFT_BEDS:
        d["chords"], d["oct"]["chords"], d["tone"]["chords"] = "held", 0, r.choice(("dark", "warm"))
    elif x == GF.STABS:
        d["chords"], d["oct"]["chords"], d["tone"]["chords"], d["clav"] = "held", 0, r.choice(("soft", "open")), True
    elif x in KEYS and "organ" not in x and r.random() < .25:
        d["push"], d["stabs"] = None, list(r.choice(KEY_STABS))


def _rested(S, x):
    """A second voice that was in the last beats, in any part, waits a little: no sound is in every beat."""
    late = [set((q.get("inst") or {}).values()) for q in list((S.replay or {}).get("recent") or [])[:3]]
    return .15 if x in set().union(*late[:1]) else .5 if x in set().union(*late[1:3]) else 1


def _signature(S):
    """The keys or the guitar would lead, but nobody can take turns with them: one of the signature sounds leads after all."""
    avail, w = set((S.replay or {}).get("available") or ()) or set(GF.LEADS), _his48(S, "lead")[0]
    late = [(q.get("inst") or {}).get("lead") for q in ((S.replay or {}).get("recent") or [])[:1]]
    can = [y for y in ("talkbox", "square_lead", "gfunk_whistle") if y in avail and w.get(y, 1) > 0]
    can = [y for y in can if y not in late] or can
    if can:
        S.inst["lead"], S.design["lead_role"] = can[0], "low" if can[0] in GF.LOW_SYNTH else "lead"


def _second(S, seed, recent):
    """The second lead: the voices that answer in the hook have a sound already, else one is drawn. None: nobody."""
    if not getattr(S, "turns_free", False):
        return None
    d, r = S.design, random.Random(f"{seed}:gfunk-second")
    role, v = d.get("lead_role"), d.get("voices")
    if v and (role != "guest" or v["who"] in GF.SIGNATURE):
        return v["who"]
    avail, w = set((S.replay or {}).get("available") or ()), _his48(S, "counter")[0]
    taken = {i for p, i in S.inst.items() if p != "counter"}
    late = [(q.get("second") or {}).get("who") for q in _late(recent)[:3]]
    had = "gfunk_whistle" in set(((list(recent or []) or [{}])[0].get("inst") or {}).values())
    can = {k: n * w.get(k, 1) * (.3 if k in late else 1) * _rested(S, k) for k, n in SECONDS["guest" if role == "guest" else _kind(S.inst["lead"]) or "whistle"].items()
           if k in avail and k not in taken and not (k == "gfunk_whistle" and had)}
    return _draw(r, can)


def _jobs(S, p, seed, who):
    """Which of the lead's entrances the second one takes. The hook is never one of them."""
    r, there = random.Random(f"{seed}:gfunk-jobs"), {x[3] for x in p["at"]}
    if (S.design or {}).get("lead_role") == "guest":
        ways = [["bridge", "answer", "closes"], ["bridge", "answer", "closes", "opens"]] if "theme" in there else [["bridge", "closes"], ["bridge"]]   # (no hook in this song: it keeps the verses)
    else:
        ways = [["bridge"], ["bridge"], ["answer"], ["bridge", "answer"]] if {"bridge", "answer"} <= there else [["bridge"], ["answer"]]
    ways = [[j for j in x if j in there] for x in ways]
    ways = [x for x in ways if x]
    return r.choice(ways) if ways else []


def _owner(S, t):
    """Who plays the lead's line at this moment."""
    sec, p = (S.design or {}).get("second"), (S.design or {}).get("lead_plan")
    if sec and p and any(x[3] in sec["jobs"] and x[1] * S.bar_s - .05 <= t < (x[1] + x[2]) * S.bar_s - .05 for x in p["at"]):
        return sec["who"]
    return S.inst["lead"]


def _hand_over(S):
    """The second lead gets its entrances, in its own place. Everything before this treats the two as one line, so they can't meet."""
    d = S.design
    sec, p = d.get("second"), d.get("lead_plan")
    if not sec or not p:
        return
    at = [x for x in p["at"] if x[3] in sec["jobs"]]
    mine_ = [n for x in at for n in _mine_at(S, x)]
    keep = (S.notes.get("counter") or []) if (d.get("voices") or {}).get("on") else []
    S.notes["counter"] = keep
    if len(mine_) < 3:
        d["second"] = None
        if d.get("lead_role") == "guest":                                     # its turns were cut away: then the signature sound leads
            S.inst["lead"], d["lead_role"] = sec["who"], "low" if sec["who"] in GF.LOW_SYNTH else "lead"
            S.inst["counter"] = next((x for x in WARM["counter"] if x not in S.inst.values()), S.inst["counter"]) if not keep else S.inst["counter"]
        return
    who, gone = sec["who"], set(mine_)
    (_, (lo, hi)), up, art, out = _where(S, who), _shift([n[1] for n in mine_], who, _where(S, who)), ((getattr(S, "art", None) or {}).get("lead")) or {}, []
    S.art = dict(getattr(S, "art", None) or {})
    theirs = S.art["counter"] = dict(S.art.get("counter") or {}) if keep else {}
    for t, m, ln, v, *more in sorted(mine_):
        m += up
        if not lo <= m <= hi:
            pcs = _chord_at(S, t)
            m = min((x for x in range(lo, hi + 1) if x % 12 in pcs), key=lambda x: abs(x - m), default=max(lo, min(hi, m)))
        art.pop(round(t, 3), None)                                            # (a slide written for the other instrument)
        if who in GF.WINDS and ln >= .8:
            theirs[round(t, 3)] = {"vib": {"after": .5 * ln, "depth": .06 if who == "flute" else .14, "rate": 5.1}}
        out.append((t, m, ln * (.94 if who in GF.WINDS else 1), v) + tuple(more))
    S.notes["lead"] = [n for n in S.notes["lead"] if n not in gone]
    S.notes["counter"] = sorted(keep + out)
    d["oct"]["counter"] = 0
    if d.get("hook_sound") == "counter":                                      # (it is heard outside the hooks now)
        d.pop("hook_sound")
    sec["at"] = [[round(x[1] * S.bar_s, 3), round((x[1] + x[2]) * S.bar_s, 3)] for x in at]


# ---- the bass: one way in a beat
OCTAVES = (((0, "R"), (6, "8"), (8, "R"), (14, "5")), ((0, "R"), (7, "8"), (10, "R"), (11, "8")), ((0, "R"), (3, "8"), (8, "R"), (11, "8")), ((0, "R"), (6, "8"), (7, "8"), (14, "5")), ((0, "R"), (2, "8"), (8, "R"), (14, "8")),
           ((0, "R"), (6, "8"), (10, "5")), ((0, "R"), (7, "8"), (8, "R"), (14, "5")), ((0, "R"), (4, "R"), (10, "8"), (14, "5")), ((0, "R"), (10, "8"), (14, "5")), ((0, "R"), (3, "R"), (10, "8")))


def _bounce(r):
    a, b = r.sample(OCTAVES, 2)
    b = a[:2] + tuple(x for x in b if x[0] > a[1][0] + 1)[-2:]                 # bar two starts the same and ends another way
    bars = []
    for bar in (a, b):
        end = [x[0] for x in bar[1:]] + [16]
        bars.append([(p, round(min(e - p - .4, r.uniform(2.2, 3.4) if k == "R" else r.uniform(1.0, 1.5) if k == "8" else r.uniform(1.4, 2.0)), 2), k, _strength(i, p)) for i, ((p, k), e) in enumerate(zip(bar, end))])
    return bars


def _round(r):
    long_, out = r.uniform(1.0, 1.2), []
    a = set(r.sample((4, 6, 10, 12, 14), r.choice((1, 2))))
    for gone in (a, a if r.random() < .3 else (a - {max(a)}) | {r.choice((10, 12, 14))}):
        on = [p for p in range(0, 16, 2) if p not in gone]
        out.append([(p, round(long_ * (1.15 if p == 0 else 1), 2), "R", .88 if p == 0 else .74 if p % 4 == 0 else .64) for p in on])
    p, ln, _, v = out[1][-1]
    out[1][-1] = (p, ln, r.choice(("R", "5", "7", "8")), v)
    return out


def _bass48(seed, kicks, recent, roots, bass):
    """The figure and its way: drawn from the shares, never the last beat's way; a slide needs the synth."""
    r = random.Random(f"{seed}:gfunk-bass-way")
    last = [(x or {}).get("way", "figure") for x in list(recent or [])[:6] if x]
    way = _draw(r, {k: 0 if k == "slide" and bass != "moog_bass" or k == "long" and k in last else w * (0 if last[:1] == [k] else .6 if last[1:2] == [k] else 1) for k, w in WAYS_BASS.items()})
    if way in ("figure", "slide", "passing"):
        f = riff(seed, kicks, recent, roots)
        if way == "slide":
            f["slide"] = [sorted(r.sample(range(4), r.choice((1, 2)))), -r.choice((2, 3, 4, 5)), round(r.uniform(40, 90))]
        return dict(f, way=way)
    if way == "long":
        ln = round(r.uniform(11.4, 12.4), 2)
        return {"bars": [[[0, ln, "R", .84]], [[0, ln, "R", .8]]], "more": None, "way": way}
    lines, best = [set(k) for k in kicks or () if k], None
    for _ in range(60):
        bars = (_bounce if way == "octave" else _round)(r)
        sound = sum(x[1] for b in bars for x in b) / 32
        if not all(_rest(b) >= 2.4 for b in bars) or not .33 <= sound <= .56:
            continue
        on = [16 * b + x[0] for b in (0, 1) for x in bars[b]]
        s = r.random() * .5 - 2.2 * max([_like({"bars": bars}, q) for q in recent or [] if q] or [0])
        for K in lines:                                                       # a 16th beside a kick that stands alone stumbles
            s -= .5 / len(lines) * sum(x not in K and any(y in K and y not in on for y in (x - 1, x + 1)) for x in on)
        if best is None or s > best[0]:
            best = (s, bars)
    if best is None:
        return dict(riff(seed, kicks, recent, roots), way="figure")
    return {"bars": [[list(x) for x in b] for b in best[1]], "more": None, "way": way}


def _touch48(S, seed):
    """The bass by hand, after the other players: its slides, the note on the way to the next chord, a quiet dead stroke on a bass guitar, and a fourth bar that isn't the same again."""
    import composer as C
    f, T = (S.design or {}).get("bass_riff"), S.bar_s
    if not f or not f.get("way") or not S.notes.get("bass"):
        return
    r, s16, way = random.Random(f"{seed}:gfunk-bass-touch"), T / 16, f["way"]
    S.art = dict(getattr(S, "art", None) or {})
    art = S.art["bass"] = {k: {a: b for a, b in v.items() if a != "glide"} for k, v in (S.art.get("bass") or {}).items()}
    moog, bars, many = S.inst.get("bass") == "moog_bass", {}, {"slides": 0, "passing": 0, "ghosts": 0}
    for n in sorted(S.notes["bass"]):
        bars.setdefault(int((n[0] + .03) / T), []).append(n)
    at = lambda n, b: round((n[0] - b * T) / s16)
    every = 4 if way == "passing" else 8 if way in ("figure", "octave", "eighths", "slide") and r.random() < .4 else 0
    side, two = r.choice((-1, -1, 1)), r.random() < .4
    thin = way in ("figure", "slide", "octave", "eighths") and r.random() < .6   # the fourth bar lets its last note go
    spots = [x[0] for x in f["bars"][1][1:] if x[0] - 1 not in [y[0] for y in f["bars"][1]] and x[0] > 2]
    ghost = r.choice(spots) if spots and not moog and way in ("figure", "passing", "octave") and r.random() < .7 else None
    for name, b0, nb in S.sections:
        for i in range(nb):
            b, g = b0 + i, bars.get(b0 + i)
            if not g:
                continue
            g = [n[:3] + (max(.08, min(1.0, n[3] * r.uniform(.89, .99))),) + tuple(n[4:]) for n in g]
            done = False
            if every and i % every == every - 1 and b + 1 < S.n_bars and bars.get(b + 1):
                (d0, sc0), (d1, sc1) = S.chords[b], S.chords[b + 1]
                here, goal = C.chord_notes(sc0, S.tonic, d0, 7)[1] % 12, C.chord_notes(sc1, S.tonic, d1, 7)[1] % 12
                low = LOW + (goal - LOW) % 12
                steps = [m for m in range(max(LOW, low - 5), low + 6) if m != low and (m - S.tonic) % 12 in {q % 12 for q in sc0}]
                line = sorted([m for m in steps if (m - low) * side > 0] or steps, key=lambda m: abs(m - low))[:2]
                if here != goal and line:
                    g = [n for n in g if at(n, b) < 13]
                    if g and g[-1][0] + g[-1][2] > b * T + 13.6 * s16:
                        g[-1] = (g[-1][0], g[-1][1], b * T + 13.6 * s16 - g[-1][0]) + tuple(g[-1][3:])
                    new = [(14, line[1]), (15, line[0])] if two and len(line) > 1 else [(14, line[0])]
                    g += [(b * T + p * s16, m, (.85 if len(new) > 1 else 1.5) * s16, .6, None) for p, m in new]
                    many["passing"], done = many["passing"] + 1, True
            if thin and not done and i % 4 == 3 and len(g) > 3:
                g = g[:-1]
            if ghost and i % 2 and any(at(n, b) == ghost for n in g):
                n = next(n for n in g if at(n, b) == ghost)
                before = max((q[0] + q[2] for q in g if q[0] < n[0]), default=b * T)
                if before < n[0] - s16:
                    g.append((n[0] - s16, n[1], .3 * s16, .24, None))
                    many["ghosts"] += 1
            if way == "slide" and moog and i % 4 in f["slide"][0] and at(g[0], b) == 0 and g[0][2] >= 1.1 * s16:
                art[round(g[0][0], 3)] = {**(art.get(round(g[0][0], 3)) or {}), "glide": (f["slide"][1], f["slide"][2])}
                many["slides"] += 1
                last = bars.get(b - 1)
                if last and last[-1][0] + last[-1][2] > g[0][0] - .07:        # the note before it has let go: one slide, not two
                    last[-1] = (last[-1][0], last[-1][1], max(.06, g[0][0] - .07 - last[-1][0])) + tuple(last[-1][3:])
            bars[b] = sorted(g)
    S.notes["bass"] = sorted(n for g in bars.values() for n in g)
    S.design["bass_riff"] = dict(f, did=many)


# ---- the beds
def _lie(S, part, lo=52, hi=70, loud=.36, only=("",)):
    """A quiet chord that lies under the band: three notes, struck again when the chord changes, or after two bars."""
    import composer as C
    out, prev, T = [], None, S.bar_s
    for name, b0, nb in S.sections:
        i = 0 if name.startswith(tuple(only)) else nb
        while i < nb:
            deg, sc = S.chords[b0 + i]
            n = 2 if i % 2 == 0 and i + 1 < nb and S.chords[b0 + i + 1] == S.chords[b0 + i] else 1
            pcs, root = C.chord_notes(sc, S.tonic, deg, 7)
            prev = C.voice([p for p in pcs if p != root] or pcs, prev, lo, hi)
            out += [((b0 + i) * T, m, n * T - .04, loud) for m in prev]
            i += n
    S.notes[part] = sorted(out)


def _pad_early(d):
    """The pad is needed in the verses: then it isn't the sound that waits for the hook."""
    d["hook_grows"] = [x for x in d.get("hook_grows") or [] if not x.startswith("the pad waits")]
    if d.get("hook_sound") == "pad":
        d.pop("hook_sound")


def _beds48(S, seed, named):
    """The new beds as they are played, written after everybody else: strokes over a pad, or chords that lie for two bars."""
    d, T = S.design, S.bar_s
    if _stabs(S) and isinstance(d.get("figure"), dict):
        r, f, out = random.Random(f"{seed}:gfunk-strokes"), d["figure"], []
        for name, b0, nb in S.sections:
            kind = name.rstrip("0123456789")
            for i in range(nb):
                v = _voicing(S, b0 + i, GF.STABS)
                for p, ln, k, st in f["turn"] if i % 8 == 7 else f["bars"][i % 2]:
                    t = (b0 + i) * T + p * T / 16 + (r.gauss(.002, .003) if p else 0)
                    out += [(max(0.0, t), m, ln * T / 16, st * {"hook": .54, "verse": .5}.get(kind, .42) * r.uniform(.94, 1.05)) for m in (v if k in (1, 3) else v[1:])]
        S.notes["chords"] = sorted(out)
        if S.inst.get("pad") not in named:
            _lie(S, "pad")
            _pad_early(d)
    elif S.inst.get("chords") in GF.SOFT_BEDS and S.inst["chords"] not in named:
        by = {}
        for n in sorted(S.notes.get("chords") or []):
            by.setdefault(int((n[0] + .04) / T), []).append(n)
        for name, b0, nb in S.sections:
            for b in range(b0, b0 + nb - 1, 2):
                a, z = by.get(b), by.get(b + 1)
                if a and z and sorted(n[1] for n in a) == sorted(n[1] for n in z) and len({n[1] for n in a}) == len(a):   # the same chord again: it goes on lying
                    till = max(n[0] + n[2] for n in z)
                    by[b], by[b + 1] = [(n[0], n[1], till - n[0]) + tuple(n[3:]) for n in a], []
        S.notes["chords"] = sorted(n for g in by.values() for n in g)


def _band48(S, seed, bass, recent, named):
    """Before the players: a beat without a figure, the clavinet's strokes, an electric piano that lets go. -> is the figure's part taken care of?"""
    d, T, x = S.design, S.bar_s, S.inst.get("chords")
    if d.get("second") and not d.get("voices"):                               # two leads are enough: no third line in the hook
        S.notes["counter"] = []
    if d.get("stabs") and x in KEYS and x not in named:
        out, at = [], d["stabs"]
        for n in S.notes.get("chords") or []:
            b = int((n[0] + .04) / T)
            if n[2] < .8 * T or n[0] > b * T + T / 16:
                out.append(n)
                continue
            for i, p in enumerate(at):
                end = (at + [16])[i + 1] - p
                out.append((n[0] + p * T / 16, n[1], min(end - .6, 3.2 if i == 0 else 2.2) * T / 16, n[3] * (1 if i == 0 else .8)) + tuple(n[4:]))
        S.notes["chords"] = sorted(out)
    if S.inst.get("arp") in named:
        return False
    if _stabs(S):
        d["figure"], S.notes["arp"] = figure(seed, GF.STABS, bass, recent), []
        return True
    r = random.Random(f"{seed}:gfunk-no-figure")
    if d.get("voices") and x in KEYS and d.get("lead_role") != "guest" and "none" not in list(recent or [])[:3] and r.random() < NO_FIGURE:
        d["figure"], S.notes["arp"] = "none", []                              # the answers in the hook carry it (voices)
        return True
    return False


# ---- chords, form
def colour(S, seed, ext):
    """How far this beat's chords are built up: to the 7th, the 9th or the 11th. His own choice in the Mixer stays."""
    if ((S.prefs or {}).get("feel") or {}).get("chords"):
        return ext
    last = [x.get("colour") for x in _late((S.replay or {}).get("recent"))[:1]]
    c = S.design["colour"] = _draw(random.Random(f"{seed}:gfunk-colour"), {k: w * (.6 if k in last else 1) for k, w in COLOURS.items()})
    return {9: 90}.get(c, c)


def stay(S, seed):
    """One beat in five keeps its verses on the home chord, and the loop starts to turn in the hook."""
    loop = (S.design.get("loop") or "").split()
    if len(set(loop)) < 2 or not any(k.startswith("hook") for k, _, _ in S.sections) or any(x.get("stay") for x in _late((S.replay or {}).get("recent"))[:2]) or random.Random(f"{seed}:gfunk-stay").random() > STAYS * 1.5:
        return
    import composer as C
    S.design["stay"] = True
    for k, b, n in S.sections:
        if k.startswith("verse"):
            S.chords[b:b + n] = [(0, C.SCALES[S.scale_name])] * n


def opens8(S, secs, fb, duration, seed):
    """Eight bars to open, where the song has the time. secs: [(name, bars)]"""
    hook = next((i for i, (k, _) in enumerate(secs) if k.startswith("hook")), None)
    if getattr(S, "rules", None) or hook is None or secs[0][0] != "intro" or not 4 <= secs[0][1] < 8 or 8 * fb > GF.INTRO48[1] or random.Random(f"{seed}:gfunk-opens").random() > OPENS8:
        return secs
    new = [("intro", 8)] + list(secs[1:])
    return new if sum(n for _, n in new[:hook]) * fb <= 66 and sum(n for _, n in new) * fb <= 1.1 * duration else secs


def marks(S, X):
    """The team's ranges for this beat's way of playing the bass (team_room.judge)."""
    way = ((S.design or {}).get("bass_riff") or {}).get("way") if GF.wider(S) and GF.counts(S) else None
    return dict(X, bass={"eighths": (5, 7.5), "long": (.9, 2.5)}[way]) if way in ("eighths", "long") else X


def _levels(S, mel, sr, his):
    """Both jobs of the counter part as they sound: the second lead as loud as the first, the soft voices behind it."""
    import numpy as np
    from scipy.signal import butter, sosfilt
    x, lead_ = mel.get("counter"), mel.get("lead")
    ns, sec = S.notes.get("counter"), S.design.get("second") or {}
    if x is None or lead_ is None or not ns or not S.notes.get("lead"):
        return
    solo = [n for n in ns if any(a - .06 <= n[0] < b for a, b in sec.get("at") or ())]
    back = [n for n in ns if n not in solo] if (S.design.get("voices") or {}).get("on") else []

    def level(z, notes):
        on = np.zeros(len(z), bool)
        for q in notes:
            on[int(q[0] * sr):int((q[0] + q[2]) * sr)] = True
        return float(np.sqrt(np.mean(np.square(z[on])))) if on.any() else 0.0
    ref, out = level(lead_, S.notes["lead"]) / max(1e-6, his.get("lead", 1.0)), np.zeros_like(x)
    for notes, db, slow in ((solo, SECOND_DB, .004), (back, VOICES_DB, .07)):
        if not notes:
            continue
        y = sosfilt(butter(2, 3000, "lp", fs=sr, output="sos"), x, axis=0).astype(np.float32) if notes is back else x
        env, n = np.zeros(len(x), np.float32), int(slow * sr)
        for t, d in {(round(q[0], 3), round(q[2], 3)) for q in notes}:
            a = max(0, int(t * sr) - 200)
            z = min([len(x), int((t + d + .6) * sr)])
            env[a:z] = np.maximum(env[a:z], np.minimum(1.0, np.arange(z - a, dtype=np.float32) / n))
        y = y * (env[:, None] if y.ndim > 1 else env)
        mine_ = level(y, notes) / max(1e-6, his.get("counter", 1.0))
        out += y * (min(6.0, ref * 10 ** (db / 20) / mine_) if mine_ > 1e-7 and ref > 1e-7 else 1.0)
    mel["counter"] = out


def _tidy48(S):
    """The last look: a foot that plays more than this music has loses its weakest places, all through the beat; a verse bar with one part alone gets a quiet pad."""
    T, bars, feel = S.bar_s, [b0 + i for k, b0, nb in S.sections if k.startswith(("hook", "verse")) for i in range(nb)], getattr(S, "feel", None) or {}
    spot = lambda t: (int((t + .03) / T), round(((t + .03) % T - .03) / T * 16) % 16)
    for _ in range(4):
        if feel.get("drums") == "wild" or not bars:
            break
        ks = [(spot(t), v) for t, p, v in S.drums if p == "kick" and spot(t)[0] in set(bars)]
        play = len({b for (b, _), _ in ks})
        if not ks or len({x for x, _ in ks}) / play <= GF.KICKS_BAR[1] - .1:
            break
        by = {}
        for (_, q), v in ks:
            by.setdefault(q, []).append(v)
        can = [q for q in by if q not in (0, 8)]
        if not can:
            break
        weak = min(can, key=lambda q: (sum(by[q]) / len(by[q]) - .1 * (q % 2 == 0), len(by[q])))
        S.drums = [d for d in S.drums if not (d[1] == "kick" and spot(d[0])[1] == weak)]
    if S.inst.get("pad") and not _his48(S, "pad")[0] and feel.get("density", "normal") == "normal":
        on = lambda p, b: any(n[0] < (b + 1) * T - .05 and n[0] + n[2] > b * T + .05 for n in S.notes.get(p) or [])
        bare = [b0 + i for k, b0, nb in S.sections if k.startswith("verse") for i in range(nb) if sum(on(p, b0 + i) for p in MEL) < 2 and not on("pad", b0 + i)]
        if bare:
            had = list(S.notes.get("pad") or [])
            _lie(S, "pad", only=("verse",))
            cut, new = [b for b in bare], []
            for n in S.notes["pad"]:
                a, z = int((n[0] + .03) / T), int((n[0] + n[2] - .05) / T)
                here = [b for b in range(a, z + 1) if b in cut]
                if here:
                    new.append((here[0] * T, n[1], (here[-1] + 1 - here[0]) * T - .04, n[3]))
            S.notes["pad"] = sorted(had + new)
            _pad_early(S.design)


def _say48(S):
    """What is new in this beat, for the report."""
    d, b = S.design or {}, []
    n = lambda x: {"gfunk_whistle": "whistle", "talkbox": "talk box", "square_lead": "hollow synth", "synth_lead": "low synth", "epiano": "electric piano", "alto_sax": "sax"}.get(x, str(x).replace("_", " "))
    if (d.get("bass_riff") or {}).get("way"):
        b.append("the bass plays " + BASS_SAYS[d["bass_riff"]["way"]])
    if d.get("second"):
        where = {"bridge": "the bridge", "answer": "the answers in the verses", "closes": "the goodbye", "opens": "the opening"}
        b.append(f"two leads take turns: the {n(S.inst.get('lead'))} has the hook, the {n(d['second']['who'])} has " + " and ".join(where[j] for j in d["second"]["jobs"]))
    if d.get("figure") == "none":
        b.append("no funk figure in this one: the answers in the hook have the room")
    elif _stabs(S):
        b.append("the clavinet's short strokes are the figure, a quiet pad lies under them")
    if d.get("stay"):
        b.append("the verses stay on the home chord, the hook turns the loop")
    if d.get("colour") in (9, 11):
        b.append(f"the chords go up to the {d['colour']}th")
    return b
