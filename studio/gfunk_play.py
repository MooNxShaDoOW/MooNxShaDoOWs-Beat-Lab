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
    return bool(getattr(S, "gf", False)) and (S.inst or {}).get("lead") in PLACE


# ---------------------------------------------------------------- who plays
def lead(seed, recent, avail, weights=None):
    """The beat's lead: the whistle about every second time, the other two take turns. None: he turned them all off, or none is installed."""
    w_ = weights or {}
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
    for p in ("chords", "counter", "pad", "double", "arp"):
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


def riff(seed, kicks=(), recent=(), roots=()):
    """This beat's bass figure: {"bars": [bar, bar], "more": the hook's extra word}. A bar is [(place in 16ths, length in 16ths, note, strength)].
    kicks: the kick's lines, each its places in two bars (0-31); recent: the figures of the last beats; roots: the roots of the chords (0-11)."""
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


def figure(seed, inst, bass=None, recent=()):
    """This beat's figure: {"bars": [bar, bar], "turn": the second bar as it ends eight bars}. A stroke is [place, length, voice, strength]: voice 0-2 one note from low to high, 3 the upper two."""
    r = random.Random(f"{seed}:gfunk-figure")
    _, (l0, l1), two, (lo, hi) = HANDS[inst]
    low = [{x[0] for x in b} for b in (bass or {}).get("bars") or [(), ()]]
    recent, best = [x for x in recent or [] if x], None
    weigh = [1.0 if p % 4 == 2 else .9 if p % 2 else .45 if p in (4, 12) else .6 for p in range(16)]   # off the beat first; 2 and 4 are the snare's
    for _ in range(160):
        on = set()
        for _ in range(r.randint(lo, hi)):
            on.add(r.choices(range(16), weigh)[0])
        on = sorted(on)
        if len(on) < lo or max(b - a for a, b in zip(on, on[1:] + [on[0] + 16])) < 5 or any(x + 1 in on and x + 2 in on for x in on):
            continue
        say, v = [], r.choice((1, 2, 3))
        for p in on:
            v = 3 if r.random() < two else r.choice([x for x in (0, 1, 2) if x != v] + [1])
            say.append([p, round(r.uniform(l0, l1), 2), v, round((.92 if p % 4 == 2 else .78 if p % 4 == 0 else .66) + r.uniform(-.05, .05), 2)])
        b = [list(x) for x in say]
        if r.random() < .6:                                                   # the second bar answers: its last stroke goes somewhere else, or stays out
            free = [p for p in range(8, 16) if p not in on and p - 1 not in on and p + 1 not in on]
            last = b.pop()
            if free and r.random() < .7:
                b = sorted(b + [[r.choice(free), last[1], (last[2] + 1) % 3, last[3]]])
        if len(b) < 3:
            continue
        s = r.random() * .5 - 2.2 * max([_like({"bars": [say, b]}, q) for q in recent] or [0])
        s -= .8 * sum(abs(len({x[0] for x in q} & k) / len(q) - .35) for q, k in zip((say, b), low))   # beside the bass, not on top of it
        s -= .4 * (not any(p % 2 for p in on))
        if best is None or s > best[0]:
            best = (s, say, b)
    _, a, b = best
    turn = [list(x) for x in b[:-1]] if len(b) > 3 and r.random() < .5 else sorted([list(x) for x in b if x[0] < 13] + [[14, l0, 2, .6], [15, l0, 1, .5]])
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
    r, T, d = random.Random(f"{seed}:gfunk-hand"), S.bar_s, S.design
    d.pop("hand", None)
    hook = next((b * T for n, b, _ in S.sections if n.startswith("hook")), None)
    if hook is None or r.random() > .67 or ((getattr(S, "feel", None) or {}).get("groove") in ("off", "less")):
        return
    d["hand"] = kind = r.choices(list(HAND), list(HAND.values()))[0]
    early, out = r.uniform(.006, .012), [n for n in S.drums if n[1] != "perc"]
    for name, b0, nb in S.sections:
        if name.rstrip("0123456789") not in ("hook", "verse", "bridge") or b0 * T < hook - .01:
            continue
        soft = 1.0 if name.startswith("hook") else .8
        for b in range(b0, b0 + nb):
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
    from scipy.signal import lfilter
    lp = lambda y, fc: lfilter([1 - np.exp(-2 * np.pi * fc / sr)], [1, -np.exp(-2 * np.pi * fc / sr)], y, axis=0)
    return (x + .55 * (lp(x, 450.0) - lp(x, 110.0))).astype(np.float32)


def band(S, seed, bass=None, recent=(), named=()):
    """The figure into the hooks and the verses (the first verse gets it halfway in), and the bed's one soft push."""
    T, inst, d = S.bar_s, S.inst.get("arp"), S.design
    s16 = T / 16
    if inst in FIGURE and inst not in named:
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
def _shift(ms, inst):
    """How far (in octaves) a tune moves so that its middle note lies in its place and as few notes as possible stick out."""
    (m0, m1), (lo, hi) = PLACE[inst]
    med = statistics.median(ms)
    ways = [12 * k for k in range(-5, 6) if m0 <= med + 12 * k <= m1] or [min((12 * k for k in range(-5, 6)), key=lambda x: abs(med + x - (m0 + m1) / 2))]
    return min(ways, key=lambda x: (sum(not lo <= m + x <= hi for m in ms), abs(med + x - (m0 + m1) / 2)))


def place(S):
    """The whole tune into its place, by octaves only: its shape is the tune."""
    ns = S.notes.get("lead") or []
    if mine(S) and ns:
        x = _shift([n[1] for n in ns], S.inst["lead"])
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
    (m0, m1), (lo, hi) = PLACE[S.inst["lead"]]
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
    if hooks:
        most = min(most, max(2, sum(on(p, *hooks[0]) for p in MEL) - 1))
    r = random.Random(f"{seed}:gfunk-space")
    if (S.design or {}).get("figure") and S.inst.get("arp") in FIGURE:        # the players before took it out of the verses: the bounce goes on under the voice, each stroke by hand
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
            soft.sort(key=lambda p: (S.inst.get(p) not in named, not (p == "arp" and (S.design or {}).get("figure")), not (p == bed and name == "verse1")))   # (the figure is the bounce: it stays)
            room = max(0, most - len([p for p in here if p in ("chords", "lead")]))
            for p in soft[room:] + [p for p in ("double", "pad", "counter", "arp") if p not in here]:   # (what isn't here doesn't ring into it either)
                _drop(S, p, t0, t1)
        S.notes["chords"] = _few(S.notes.get("chords") or [], b0, nb, T, back)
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
        return 0
    d["on"], S.notes["counter"] = True, sorted(out)
    return many


VOICES_DB = -7.0                                                              # how far the voices stand behind the lead


def behind(S, mel, sr, his=None):
    """The voices as they sound: slow to speak, soft on top (nothing bright from 3 kHz up), and a step behind the lead. his: his own volumes, which stay on top of that."""
    import numpy as np
    from scipy.signal import butter, sosfilt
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


def lead_plan(S, seed, recent=(), window=("answer", .5, 1.0), u=1, wide=False):
    """This beat's plan for its lead, drawn once and unlike the last beats' plans (recent: theirs)."""
    r = random.Random(f"{seed}:gfunk-lead-plan")
    recent, best = [x for x in recent or [] if x], None
    sung = any(k.startswith("hook") for k, _, _ in S.sections)
    secs = [(k, b, n) for k, b, n in S.sections if k.startswith(("intro", "verse", "hook"))]
    for _ in range(60):
        role = r.choices(list(ROLES), weights=list(ROLES.values()))[0]
        p = {"role": role, "opens": 0 if role == "saved" else 4 if role == "signature" and r.random() < .7 else r.choice(OPENS), "late": role != "signature" and r.random() < .35,
             "every": r.choice(ANSWER_EVERY) if role == "answer" else 8 if role == "saved" and r.random() < .5 else 0, "since": 2 if role == "saved" or r.random() < .5 else 1,
             "words": r.choice((0, 1)), "bridge": r.random() < .5, "closes": role == "signature" or r.random() < .55}
        if not sung:                                                          # no hook at all: the tune lives in the verses
            p.update(role="answer", every=4, since=1)
        at = _entrances(S, p, window, u, wide)
        line = 2 * (window[2] - window[1])
        part = sum((x[2] if x[3] == "opens" else line * len(x[4]) * u) * .75 for x in at if x[3] in ("opens", "theme", "answer")) / max(1, sum(n for _, _, n in secs))
        free = 0
        for k, b, n in secs:
            if k.startswith("verse"):
                on = [b - 1] + [int(x[1]) for x in at if x[0] == k] + [b + n]
                free = max(free, max(y - x - (2 * u if x >= b else 1) for x, y in zip(on, on[1:])))
        s = r.random() * .3 - 4 * max(0, SHARE[0] - part, part - SHARE[1]) - (1.0 if free < FREE and sung else 0)
        s -= sum(w * _plan_like(p, q) for w, q in zip((1.2, .8, .6, .4, .3, .2), recent)) + 1.5 * any(_plan_like(p, q) == 1 for q in recent) + .6 * (bool(recent) and recent[0].get("role") == role)
        if best is None or s > best[0]:
            best = (s, dict(p, at=at))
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
    if p["flick"]:
        p["flick"] = _flick(S, [x for x in p["at"] if x[3] not in ("theme", "opens")] or [x for x in p["at"] if x[3] == "opens"], seed)
    sung = [(b * S.bar_s, (b + n) * S.bar_s) for k, b, n in S.sections if k.startswith(("intro", "verse", "hook"))]
    p["share"] = round(sum(n[2] for n in S.notes["lead"] if any(a - .05 <= n[0] < b - .05 for a, b in sung)) / max(1e-6, sum(b - a for a, b in sung)), 3)
    words = {}
    for x in p["at"]:
        for ln in ([("answer", x[4][0])] if x[3] == "answer" else [("line", q) for q in x[4]]):
            words[ln] = words.get(ln, 0) + 1
    p["returns"] = max(words.values(), default=1) - 1


def _flick(S, at, seed):
    """One held note, once in the beat: the hand taps the next key two or three times while the note is held."""
    r = random.Random(f"{seed}:gfunk-flick")
    lo, hi = PLACE.get(S.inst.get("lead"), ((0, 0), (0, 127)))[1]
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
    who, of = NAMES.get(S.inst.get("lead"), "lead"), lambda w: [x for x in p["at"] if x[3] == w]
    b = []
    if of("opens"):
        b.append(f"opens the beat for {sum(x[2] for x in of('opens'))} bars")
    if of("theme"):
        b.append(("comes in with the first hook: " if not of("opens") else "") + "is the hook's melody, two bars at a time, half of them left to the voice")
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
    if f:
        b.append(f"the bass says one figure of two bars ({len(f['bars'][0])} and {len(f['bars'][1])} notes) and rests after it" + (", with one more word in the hooks" if f.get("more") else ""))
    if (S.design or {}).get("figure"):
        if S.inst.get("bass") == "moog_bass" and S.design.get("bass_patch"):
            b.append(f"a {S.design['bass_patch']['name']} synth bass")
        b.append(f"the {str(S.inst.get('arp')).replace('_', ' ')} plays one small figure with a hole in it, over the {str(S.inst.get('chords')).replace('_', ' ')}")
    if mine(S) and getattr(S, "held", 0):
        b.append("the lead's notes lean into each other and the last one of a phrase is held")
    if _say_plan(S):
        b.append(_say_plan(S))
    d = S.design or {}
    if (d.get("voices") or {}).get("on"):
        b.append(f"where the lead rests in the hook, {d['voices']['notes']} soft voices answer ({d['voices']['who'].replace('_', ' ')})")
    if d.get("lick"):
        b.append(f"the {str(S.inst.get('chords')).replace('_', ' ')} and the {str(S.inst.get('arp')).replace('_', ' ')} take turns ending eight bars")
    b.append(f"at most {GF.VERSE_PARTS} parts under the voice")
    return "g-funk: " + "; ".join(b)
