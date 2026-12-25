"""R&B and pop with their styles (25 Dec 2026, version 41), from research and the measured songs.

What was wrong before, measured on 24 beats each:
  every r&b beat had one and the same hint of swing; its songs are either straight or clearly swung
  neo soul kicked almost four times a bar and leaned a little on everything; its songs kick two to three times and swing hard under straight hats
  trap soul knew one tempo; its songs live in two places, and the faster ones have one snare a bar
  synth-pop and dance pop had the bass lines of funk, and synth-pop never had an arpeggio in a hook
  in a third of all verse bars only one instrument played

The tables are data: a new possibility is one more line. Nothing here is one song's pattern.
Sources: https://www.ujam.com/tutorials/the-ultimate-guide-to-neo-soul/, https://www.guitarworld.com/artists/bassists/pino-palladino-dangelo-voodoo,
https://beatkey.pages.dev/how-to-make-synthwave-music, https://musicradar.com/tutorials/music-production-tutorials/how-to-write-a-dance-pop-hit,
https://www.kvraudio.com/forum/viewtopic.php?p=5201960"""
import random

#  1. The pocket: what a beat decides before its tempo. weight, tempo (None = the genre's own range), swing (0 = straight, .33 = 58 %, .64 = 66 %, a triplet)
#     and, where the drums differ too, the snare (48 a bar), kick lines (16ths of two bars) and hat movements that go with it
POCKETS = {
    "r&b": {"straight": dict(weight=3, swing=(0.0, .06)), "swung": dict(weight=2, swing=(.40, .60))},
    "neo soul": {"loose": dict(weight=1, swing=(.50, .65))},
    "new jack swing": {"triplet": dict(weight=1, swing=(.60, .67))},
    "trap soul": {
        "slow": dict(weight=1, bpm=(65, 80), swing=(0.0, 0.0)),
        "quick": dict(weight=1, bpm=(93, 104), swing=(0.0, 0.0), snare={"bar1": (24,), "bar2": (24,)}, ways={"eighths": 4, "gallop": 1.5, "offs": 1},
                      kick=[(0, 10, 16, 27), (0, 6, 16), (0, 3, 16, 26), (0, 11, 16, 22), (0, 10, 16, 26, 30), (0, 14, 16, 27), (0, 6, 11, 16), (0, 7, 16, 30), (0, 3, 10, 16, 19), (0, 10, 19, 26)])},
}

#  2. Bass figures of the styles that never played funk: (16th, steps over the root, length in 16ths, strength); 0-15 repeats every bar, 0-31 is a two-bar line
def _run(steps, ln=1.1):
    """(0, 12, 0, 7) -> even eighths, the first of every beat a little stronger."""
    return tuple((2 * i, iv, ln, .9 if i % 4 == 0 else .82 if i % 2 == 0 else .72) for i, iv in enumerate(steps) if iv is not None)


FIGURES = {
    "synth-pop": (                                                            # a sequencer: octaves in eighths, even as a clock
        _run((0, 12, 0, 12, 0, 12, 0, 12)), _run((0, 0, 12, 0, 0, 0, 12, 0)), _run((0, 0, 0, 12, 0, 0, 0, 12)), _run((0, 0, 12, 0, 7, 7, 12, 7)),
        _run((0, None, 12, 0, 0, None, 12, 0)), _run((0, 0, None, 12, 0, 0, None, 12)), _run((0, 12, 0, 12, 0, None, 0, 12, 0, 0, 12, 0, 0, None, 12, 12)),
        ((0, 0, 1.0, .9), (2, 12, .7, .72), (3, 12, .6, .62), (4, 0, 1.0, .84), (6, 12, .7, .72), (8, 0, 1.0, .88), (10, 12, .7, .72), (11, 12, .6, .62), (12, 0, 1.0, .84), (14, 12, .7, .72)),
        ((0, 0, 1.4, .9), (4, 0, 1.0, .8), (6, 12, .9, .74), (7, 0, .8, .7), (10, 0, 1.2, .82), (12, 12, 1.0, .74), (14, 0, 1.0, .78)),
        ((0, 0, 1.4, .9), (3, 0, .9, .74), (4, 12, .9, .76), (6, 0, .9, .74), (8, 0, 1.4, .88), (11, 0, .9, .74), (12, 12, .9, .76), (14, 0, .9, .74)),
        ((0, 0, 1.4, .9), (2, 12, .8, .7), (3, 0, .8, .74), (6, 0, 1, .8), (8, 0, 1.4, .88), (10, 12, .8, .7), (11, 0, .8, .74), (14, 12, 1, .76)),
        _run((0, 0, 0, 0, 12, 0, 0, 0, 0, 0, 0, 0, 12, 0, 7, 12))),
    "dance pop": (                                                            # its own rhythm against a foot that never changes
        ((2, 0, 1.5, .9), (6, 0, 1.5, .84), (10, 0, 1.5, .88), (14, 12, 1.2, .78)),
        ((2, 0, 1.4, .9), (6, 0, 1.4, .84), (10, 0, 1.4, .88), (13, 0, .8, .7), (14, 7, 1.2, .78)),
        _run((0, 12, 0, 12, 0, 12, 0, 12), 1.0), _run((0, 12, None, 12, 0, 12, None, 12), 1.0),
        ((0, 0, 2.2, .9), (3, 0, 1.2, .78), (6, 0, 1.6, .84), (10, 0, 1.4, .82), (14, 12, 1.2, .76), (16, 0, 2.2, .9), (19, 0, 1.2, .78), (22, 0, 1.6, .84), (26, 7, 1.4, .8)),
        ((0, 0, 1.6, .9), (6, 0, 1.0, .8), (7, 12, .8, .72), (10, 0, 1.6, .84), (16, 0, 1.6, .9), (22, 0, 1.0, .8), (23, 12, .8, .72), (26, 0, 1.0, .82), (28, 12, 1.0, .74), (30, 7, 1.2, .74)),
        ((0, 0, 2.6, .9), (6, 0, 2.4, .84), (11, 0, 1.4, .78), (14, 0, 1.4, .8)),
        ((0, 0, 1.2, .9), (3, 12, .9, .72), (6, 0, 1.2, .82), (8, 0, 1.2, .86), (11, 12, .9, .72), (14, 0, 1.2, .8)),
        ((0, 0, 3.0, .88), (10, 0, 1.2, .8), (12, 12, 1.0, .74), (14, 7, 1.2, .78), (16, 0, 3.0, .88), (24, 0, 1.4, .82), (27, 0, 1.0, .74), (30, 12, 1.2, .76))),
    "new jack swing": (                                                       # short and firm, pickups on the triplet, a rest before the snare
        ((0, 0, 1.6, .9), (3, 0, .8, .7), (7, 0, .9, .78), (8, 0, 1.4, .82), (16, 0, 1.6, .9), (23, 0, .9, .76), (24, 7, 1.2, .8), (26, 12, 1.0, .76)),
        ((0, 0, 2.0, .9), (6, 12, 1.0, .74), (7, 0, .8, .76), (10, 0, 1.4, .82), (16, 0, 2.0, .9), (22, 7, 1.0, .74), (23, 0, .8, .76), (26, 0, 1.4, .82), (31, 0, .7, .68)),
        ((0, 0, 1.2, .9), (2, 0, .8, .7), (7, 12, .8, .74), (10, 0, 1.4, .84), (16, 0, 1.2, .9), (18, 0, .8, .7), (23, 0, .8, .76), (26, 7, 1.2, .8)),
        ((0, 0, 1.6, .9), (7, 0, .8, .76), (8, 12, 1.0, .78), (11, 0, .8, .74), (16, 0, 1.6, .9), (19, 0, .8, .72), (24, 0, 1.2, .84), (27, 12, .8, .74)),
        ((0, 0, 2.4, .9), (8, 0, 1.2, .84), (10, 7, 1.0, .76), (11, 12, .8, .72), (16, 0, 2.4, .9), (26, 0, 1.2, .82), (27, 0, .8, .7), (31, 7, .7, .68)),
        ((0, 0, 1.4, .9), (3, 12, .8, .74), (6, 0, 1.0, .8), (10, 0, 1.4, .84), (15, 0, .7, .7), (16, 0, 1.4, .88), (22, 0, 1.0, .8), (23, 12, .8, .72), (26, 0, 1.2, .82)),
        ((0, 0, 1.6, .9), (6, 0, .9, .76), (8, 0, 1.4, .84), (16, 0, 1.6, .9), (19, 7, .8, .74), (22, 0, .9, .76), (24, 0, 1.4, .84), (27, 0, .8, .7), (30, 12, .9, .74)),
        ((0, 0, 1.2, .9), (3, 0, .8, .72), (8, 7, 1.0, .78), (10, 0, 1.4, .84), (16, 0, 1.2, .9), (19, 0, .8, .72), (23, 12, .8, .74), (24, 0, 1.4, .84), (31, 0, .7, .68))),
}
#  3. Which part of a full hook comes in earlier than usual, and in how many beats
EARLY = {"synth-pop": ("arp", .8)}
#  4. How many beats have the big snare whose room is shut off like a door, and for how long it is open (seconds)
GATE = {"synth-pop": (.65, .13, .21), "new jack swing": (.25, .10, .16)}
#  5. The backbeat: the snare and the clap, how many beats have the second sound, and in which sections ("hook" = the hooks only).
#     main, second: which sound and how strong. ghosts: the places a beat can choose its own from (16ths of a bar), how many it takes, and in how many bars they are played; every = 2: only every second bar.
#     Measured before: pop never had a snare on 2 and 4, r&b never a clap, and ghosts fell on other places in every bar.
#     Agreed by the sources: snare and clap together, the neo soul places, a hand that keeps its places. Our choice: the shares, and the places of the other styles
BACK = {
    "pop": dict(main=("snare", .9), second=("clap", .5), share=1.0),
    "synth-pop": dict(main=("snare", .95), second=("clap", .5), share=.5),
    "dance pop": dict(main=("clap", .9), second=("snare", .5), share=1.0),
    "r&b": dict(main=("snare", 1.0), second=("clap", .42), share=.6, where="hook", ghosts=(7, 9, 11, 15), n=(1, 2), bars=(.82, .97)),
    "neo soul": dict(main=("snare", 1.0), second=("clap", .36), share=.2, where="hook", ghosts=(7, 9, 15), n=(1, 2), bars=(.82, .97)),
    "trap soul": dict(main=("snare", 1.0), second=("clap", .45), share=.6, ghosts=(7, 11, 15), n=(0, 1), bars=(.82, .97), every=2),
    "new jack swing": dict(main=("snare", 1.0), second=("clap", .55), share=.9, ghosts=(7, 11, 15), n=(0, 1, 2), bars=(.82, .97)),
}
#  6. What the hands do at the end of a verse phrase (grooves.fill)
FILL = {"r&b": ("drag", "snare2", "hole"), "neo soul": ("drag", "snare2", "hole"), "new jack swing": ("snare4", "snare2"), "pop": ("snare4", "hole", "snare2"),
        "synth-pop": ("snare4", "hole", "snare2"), "dance pop": ("snare4", "hole")}
#  7. A sequencer plays every note alike: how much of a figure's accents is left
EVEN = {"synth-pop": .3}
#  8. version 43: in how many of the beats that keep time on a hat the hand opens it between the kicks of a hook
OPENS = {"dance pop": .75}
STYLES = ("neo soul", "trap soul", "new jack swing", "synth-pop", "dance pop")


def mine(genre, style=""):
    return style in STYLES or not style and genre in ("r&b", "pop")


def _last(recent, key):
    """What the last beats of the genre had, newest first (it is kept with their groove)."""
    return [(((x or {}).get("design") or {}).get("groove") or {}).get(key) for x in list(recent or ())]


def pocket(D, A, genre, style, seed, recent=(), bpm=None):
    """(the beat's DNA, its style, the pocket's name): D and A are the beat's own copies. A tempo that was asked for picks the pocket it belongs to; a tempo range or a swing set by hand (tuning.py) stays."""
    import tuning
    who = style or genre
    P = POCKETS.get(who)
    r = random.Random(f"{seed or 1}:{who}:pocket")
    D["not_inst"] = list(dict.fromkeys(list(D.get("not_inst") or []) + ["choir", "choir_aah"]))   # voices only when they are named
    if style == "synth-pop" and not tuning.changed("dna.arp_rate", style):    # sixteenths or eighths, as a sequencer runs
        D["arp_rate"] = r.choice((.125, .125, .0625))
    if not P:
        return D, A, ""
    lo, hi = D["bpm"]
    of = {k: (max(lo, p["bpm"][0]), min(hi, p["bpm"][1])) if p.get("bpm") else (lo, hi) for k, p in P.items()}
    can = {k: v for k, v in of.items() if v[0] <= v[1]}
    if not can:                                                               # a range between the pockets: it is meant
        return D, A, ""
    if bpm:
        off = {k: max(v[0] - float(bpm), float(bpm) - v[1], 0) for k, v in can.items()}
        can = {k: v for k, v in can.items() if off[k] == min(off.values())}
    old = [x for x in _last(recent, "pocket") if x]
    w = {k: P[k]["weight"] * ((.25 if P[k].get("bpm") else .7) if old and old[0] == k else 1) for k in can}   # two beats in a row seldom share one
    name = r.choices(list(w), list(w.values()))[0]
    p = P[name]
    D["bpm"] = can[name]
    if not tuning.changed("dna.swing", style, genre):
        D["swing"] = round(r.uniform(*p["swing"]), 3)
    if p.get("snare") and not A.get("snares"):
        D["snare"] = {k: list(v) for k, v in p["snare"].items()}
    for k in ("kick", "ways"):
        if p.get(k) and not tuning.changed("style." + k, style, genre):
            A[k] = p[k]
    return D, A, name


def figure(style, seed, recent=()):
    """[the verse's figure, the hook's], never what the last beats played."""
    n = len(FIGURES.get(style) or ())
    if not n:
        return None
    r = random.Random(f"{seed or 1}:{style}:figure")
    old = [x for x in _last(recent, "figure") if x][:2]
    used = {i for x in old for i in x}
    v = r.choice([i for i in range(n) if i not in used] or list(range(n)))
    h = r.choice([i for i in range(n) if i != v and i not in used] or [i for i in range(n) if i != v])
    return [v, h]


def bass_bar(style, fig, seed, bar_i, hook, root):
    """One bar of it: [(16th, pitch, length in 16ths, strength)]. The low note of a whole beat lives in one octave; the last bar of a four leaves its end open."""
    line = FIGURES[style][fig[1 if hook else 0]]
    r = random.Random(f"{seed or 1}:{style}:{'hook' if hook else 'verse'}:touch")
    ln = r.uniform(.8, 1.15)
    two = max(x[0] for x in line) >= 16
    here = [(s - 16 * (bar_i % 2), iv, d, v) for s, iv, d, v in line if s // 16 == bar_i % 2] if two else list(line)
    if bar_i % 4 == 3 and len(here) > 3 and r.random() < .7:
        here = here[:-2] if len(here) > 6 and r.random() < .5 else here[:-1]
    low = 28 + (root - 28) % 12                                               # E1 up to D#2, its octave still inside the instrument
    k = EVEN.get(style, 1)
    return [(s, low + iv, d * ln, .82 + (v - .82) * k) for s, iv, d, v in here]


def fill(who, seed, now, recent=()):
    """This beat's fill, not the one of the last beat. No fill stays no fill."""
    can = FILL.get(who)
    if now == "none" or not can:
        return now
    old = _last(recent, "fill")[:1]
    return random.Random(f"{seed or 1}:{who}:fill").choice([x for x in can if x not in old])


def places(who, seed, recent=()):
    """This beat's snare line: where its ghosts sit, not the places of the last beats."""
    from itertools import combinations
    B = BACK[who]
    can = [c for n in B["n"] for c in combinations(B["ghosts"], n)]
    old = [(((x or {}).get("design") or {}).get("snares") or {}).get("name") for x in list(recent or ())[:3]]
    name = lambda c: "ghosts " + " ".join(map(str, c)) if c else "plain"
    c = random.Random(f"{seed or 1}:{who}:ghosts").choice([c for c in can if name(c) not in old] or can)
    return {"name": name(c), "adds": {}, "ghosts": list(c)}


def backbeat(S, who, seed, strict=False):
    """Works on the finished drums: the second sound of the backbeat, and soft ghosts of the left hand on places that stay the same all beat long. Fills are left alone."""
    B = BACK.get(who)
    if not B:
        return 0
    import grooves as GV
    r, T = random.Random(f"{seed or 1}:{who}:backbeat"), S.bar_s
    s16 = T / 16
    two = r.random() < B["share"]
    at = [] if strict else ((S.design or {}).get("snares") or {}).get("ghosts") or []
    much, soft = r.uniform(*B.get("bars", (0, 0))), r.uniform(.14, .2)
    main, n = {}, 0
    for d in S.drums:                                                         # the strong hits on a beat, bar by bar
        b = int(d[0] / T + .03)
        q = (d[0] - b * T) / s16 % 4
        if d[1] in ("snare", "clap") and d[2] >= .76 and min(q, 4 - q) < .2:
            main.setdefault(b, []).append(d)
    gone, new = set(), []
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        for b in range(b0, b0 + nb):
            for t, v in sorted({d[0]: d[2] for d in main.get(b, ())}.items()):
                gone.update(d for d in main[b] if d[0] == t)
                new.append((t, B["main"][0], v * B["main"][1]))
                if two and (kind == "hook" or B.get("where") != "hook"):
                    new.append((t, B["second"][0], v * B["second"][1]))
            if at and main.get(b) and kind in ("verse", "hook") and (b - b0) % B.get("every", 1) == B.get("every", 1) - 1:
                q = random.Random(f"{seed or 1}:ghost:{kind if kind == 'hook' else name}:{b - b0}")
                if q.random() >= much:
                    continue
                for st in at:
                    t = b * T + st * s16 + (S.swing * .5 * s16 if st % 2 else 0)
                    if not any(d[1] in ("snare", "clap") and abs(d[0] - t) < .8 * s16 for d in S.drums):
                        new.append((t, "snare", soft * q.uniform(.9, 1.1)))
                        n += 1
    S.drums = sorted([d for d in S.drums if d not in gone] + new, key=lambda d: d[0])
    S.ghosts = getattr(S, "ghosts", 0) + n
    GV.hands(S)
    return n


def opens(S, style, seed):
    """The closed hats between the kicks of a hook become open ones, no louder: the same hand, no new strokes. A shaker or a tambourine has nothing to open."""
    if ((S.design or {}).get("timekeeper") or {}).get("kind") in ("shaker", "tamb") or random.Random(f"{seed or 1}:{style}:opens").random() >= OPENS.get(style, 0):
        return
    hook = [(b0 * S.bar_s, (b0 + nb) * S.bar_s) for n, b0, nb in S.sections if n.startswith("hook")]
    between = lambda t: round(t % S.bar_s / S.bar_s * 16) % 4 == 2
    S.drums = [(t, "ohat", v * .9) if p == "hat" and between(t) and any(a - .03 <= t < b - .03 for a, b in hook) else (t, p, v) for t, p, v in S.drums]


def order(style, seed, parts):
    """The order the parts of a hook come in: a style's own sound isn't the last one to be asked."""
    p, share = EARLY.get(style, ("", 0))
    if p not in parts or random.Random(f"{seed or 1}:{style}:order").random() >= share:
        return parts
    out = [x for x in parts if x != p]
    return out[:2] + [p] + out[2:]


def bed(S, seed):
    """A voice needs room, not an empty studio: where only one instrument was left in a verse, a soft one lies under it. Two of them take turns every eight bars, the bar
    that leads into a hook stays as it is, and the sound that is kept for the hooks stays there. -> bars that got one"""
    import composer as C
    T, pf, de = S.bar_s, max(1, int(round(S.bpm / S.felt))), S.design or {}
    can = [p for p in ("pad", "double", "arp") if S.inst.get(p) and "choir" not in S.inst[p] and p != de.get("hook_sound") and S.inst[p] != S.inst.get("chords")]
    if not can:
        return 0
    r = random.Random(f"{seed or 1}:bed")
    r.shuffle(can)
    parts = ("lead", "counter", "arp", "chords", "double", "pad")
    sounds = lambda p, b: any(n[0] < (b + 1) * T - .05 and n[0] + n[2] > b * T + .05 for n in S.notes.get(p) or [])
    starts = lambda p, b: [n for n in S.notes.get(p) or [] if b * T - .03 <= n[0] < (b + 1) * T - .03]
    have = {p: {} for p in can}                                               # one bar of every part for every chord of the song
    for p in can:
        for b in range(S.n_bars):
            g = starts(p, b)
            if g:
                have[p].setdefault(str(S.chords[b]), (b, g))
    reg = C.GENRES[S.genre]["chord_reg"]

    def lay(p, gone, a, e, low=1.0):
        """part p under the bars `gone` of a stretch a..e: what it plays elsewhere on the same chord, else the chord itself, soft."""
        new = []
        for b in gone:
            src = have[p].get(str(S.chords[b]))
            if p == "arp":
                new += [(n[0] + (b - src[0]) * T, n[1], n[2], n[3] * .75 * low) + tuple(n[4:]) for n in src[1]] if src else []
                continue
            if b - 1 in gone and S.chords[b] == S.chords[b - 1] and (b - a) % (2 * pf):
                continue                                                      # it still rings
            stop = next((x for x in range(b + 1, e) if x not in gone or S.chords[x] != S.chords[b] or (x - a) % (2 * pf) == 0), e)
            ring = (stop - b) * T - .04
            if src:
                new += [(n[0] + (b - src[0]) * T, n[1], min(n[2], ring) if n[2] < .9 * T else ring, n[3] * .8 * low) + tuple(n[4:]) for n in src[1]]
            else:
                pcs, _ = C.chord_notes(S.chords[b][1], S.tonic, S.chords[b][0], False)
                up = -5 if p == "pad" else 7
                new += [(b * T, m, ring, .28 * low) for m in C.voice(pcs, None, reg[0] + up, reg[1] + up)[:3]]
        S.notes[p] = sorted((S.notes.get(p) or []) + new, key=lambda n: n[0])
        return new

    laid = []                                                                 # (part, first and last bar, its notes)
    for i, (name, b0, nb) in enumerate(S.sections):
        if not name.startswith("verse"):
            continue
        end = b0 + nb - (pf if i + 1 < len(S.sections) and S.sections[i + 1][0].startswith("hook") else 0)
        for k, a in enumerate(range(b0, end, 4 * pf)):
            e = min(end, a + 4 * pf)
            if sum(sum(sounds(p, b) for p in parts) < 2 for b in range(a, e)) * 2 < e - a:
                continue
            half = [p for p in can if have[p] and 0 < sum(sounds(p, b) for b in range(a, e)) < e - a]   # it is there every other bar already: it stays on
            free = half[:1] or [p for p in can if not any(sounds(p, b) for b in range(a, e)) and (p != "arp" or have[p])]
            if free:
                p = free[(k // 2) % len(free)]
                new = lay(p, [b for b in range(a, e) if not sounds(p, b)], a, e)
                if new:
                    laid.append((p, a, e, new))
    import team_room as TR
    M, hooks = TR.measure(S), [(b0, b0 + nb) for n, b0, nb in S.sections if n.startswith("hook")]
    if laid and hooks and M["verse"] > M["hook"] - .5:                        # a small hook still has to step up: it gets one part more, quietly
        free = [p for p in can if p != "arp" and not any(sounds(p, b) for b in range(*hooks[0]))]
        for a, e in hooks if free else ():
            lay(free[0], list(range(a, e)), a, e, .9)
        M = TR.measure(S)
    laid.sort(key=lambda x: sum(sounds(q, b) for q in parts for b in range(x[1], x[2])))
    while laid and hooks and M["verse"] > M["hook"] - .1:                     # ... and where there is none, the fullest places of the verses give theirs back
        p, _a, _e, new = laid.pop()
        S.notes[p] = [n for n in S.notes[p] if n not in new]
        M = TR.measure(S)
    return sum(e - a for _p, a, e, _n in laid)


def gate(style, seed):
    """How long the room behind this beat's snare stays open (seconds), 0 = no such room."""
    share, a, b = GATE.get(style, (0, 0, 0))
    r = random.Random(f"{seed or 1}:{style}:gate")
    return round(r.uniform(a, b), 3) if r.random() < share else 0


def shut_room(x, open_s, seed, sr=44100):
    """The snare in a big room that is cut off: broad and dark behind the hit, never brighter and never a taller spike than the hit itself."""
    import numpy as np
    from scipy.signal import butter, sosfilt
    x = np.asarray(x, np.float32)
    n, rng = int((open_s + .02) * sr), np.random.default_rng(int(seed or 1) % 2 ** 31)
    room = sosfilt(butter(2, (250, 5000), "bp", fs=sr, output="sos"), rng.standard_normal(n))
    t = np.arange(n) / sr
    room *= np.minimum(1, t / .012) * np.exp(-t / .35) * np.clip((open_s + .02 - t) / .02, 0, 1)
    k = int(.06 * sr)
    level = float(np.sqrt(np.mean(x[:k] ** 2))) * .34 / (float(np.sqrt(np.mean(room ** 2))) + 1e-9)
    y = np.zeros(max(len(x), n), np.float32)
    y[: len(x)] = x
    y[: n] += (room * level).astype(np.float32)
    return y * min(1.0, float(np.abs(x).max()) / (float(np.abs(y).max()) + 1e-9))


def say(S):
    G, b = (S.design or {}).get("groove") or {}, []
    if G.get("pocket"):
        b.append({"straight": "straight sixteenths", "swung": "a clear swing, the 90s way", "loose": "swung kicks and bass under straight hats", "triplet": "a triplet swing on every sixteenth",
                  "slow": "the slow pocket, snare on 2 and 4", "quick": "the quick pocket, one snare a bar"}[G["pocket"]])
    if G.get("figure"):
        b.append("a bass figure of its own, another one in the hooks")
    if (S.design or {}).get("gate"):
        b.append("a big snare with its room cut off")
    return "pocket: " + "; ".join(b) if b else ""