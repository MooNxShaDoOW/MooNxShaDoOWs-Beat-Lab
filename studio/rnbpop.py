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
    #  version 49: the kinds of plain pop (KINDS below)
    "pop disco": (                                                            # octaves and fifths that walk between the kicks
        _run((0, 12, 0, 12, 0, 12, 0, 12)), _run((0, 0, 12, 0, 0, 7, 12, 0)), _run((0, 12, None, 12, 0, 12, 0, 7)), _run((0, 0, 12, 0, 7, 0, 12, None)),
        ((0, 0, 1.5, .9), (3, 0, .8, .72), (4, 12, 1.0, .78), (6, 0, 1.0, .74), (8, 0, 1.5, .88), (11, 0, .8, .72), (12, 12, 1.0, .78), (14, 7, 1.0, .74)),
        ((0, 0, 1.6, .9), (4, 12, 1.0, .76), (6, 0, .8, .74), (7, 0, .8, .7), (10, 7, 1.2, .78), (12, 12, 1.0, .76), (14, 0, 1.0, .74)),
        ((0, 0, 1.4, .9), (2, 12, .9, .74), (6, 0, 1.2, .8), (8, 0, 1.4, .88), (10, 12, .9, .74), (12, 7, 1.2, .78), (14, 0, 1.0, .74))),
    "pop electro": (                                                          # a synth that never stops, or one that answers the kick
        _run((0,) * 8, 1.5), _run((None, 0, None, 0, None, 0, None, 0), 1.5), _run((0, 0, 0, 0, 0, 0, 12, 0), 1.4), _run((None, 0, 0, 0, None, 0, 0, 0), 1.4),
        ((0, 0, 2.4, .9), (3, 0, 2.2, .82), (6, 0, 1.6, .84), (8, 0, 2.4, .88), (11, 0, 2.2, .82), (14, 0, 1.5, .8)),
        ((0, 0, 1.6, .9), (2, 0, 1.4, .76), (6, 0, 1.6, .82), (8, 0, 1.6, .88), (10, 0, 1.4, .76), (14, 12, 1.4, .8)),
        ((0, 0, 4.6, .9), (6, 0, 1.6, .8), (8, 0, 4.6, .88), (14, 7, 1.6, .8))),
    "pop band": (                                                             # straight eighths with a pick, or long notes with a push
        _run((0,) * 8, 1.6), _run((0, 0, 0, 0, 0, 0, 0, 7), 1.6), _run((0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 12), 1.6),
        ((0, 0, 5.0, .9), (6, 0, 1.6, .8), (8, 0, 5.0, .88), (14, 0, 1.6, .8)), ((0, 0, 3.4, .9), (4, 0, 1.6, .78), (6, 0, 1.7, .82), (8, 0, 3.4, .88), (12, 0, 1.6, .78), (14, 7, 1.6, .8)),
        ((0, 0, 6.6, .9), (8, 0, 1.6, .86), (10, 0, 1.6, .8), (12, 0, 1.6, .82), (14, 0, 1.6, .78))),
    "pop piano": (                                                            # long and simple
        ((0, 0, 12.5, .88),), ((0, 0, 6.6, .9), (8, 0, 6.2, .82)), ((0, 0, 8.4, .9), (10, 0, 4.8, .8)), ((0, 0, 6.4, .9), (8, 7, 6.0, .8)),
        ((0, 0, 6.8, .9), (8, 0, 4.8, .84), (14, 0, 1.4, .74)), ((0, 0, 12.0, .88), (16, 0, 6.4, .9), (24, 7, 6.0, .8)), ((0, 0, 9.6, .9), (12, 0, 3.2, .78))),
    "pop acoustic": (                                                         # the one and the three, with a step in between
        ((0, 0, 5.0, .9), (6, 0, 1.5, .76), (8, 0, 5.0, .86), (14, 7, 1.5, .76)), ((0, 0, 6.2, .9), (8, 7, 3.2, .82), (12, 0, 3.0, .8)), ((0, 0, 6.6, .9), (10, 0, 4.6, .82)),
        ((0, 0, 3.0, .9), (4, 0, 2.8, .76), (8, 0, 3.0, .86), (12, 7, 2.8, .78)), ((0, 0, 6.0, .9), (8, 0, 6.0, .84), (16, 0, 6.0, .9), (24, 7, 3.0, .82), (28, 12, 2.6, .76)),
        ((0, 0, 5.2, .9), (7, 0, .8, .7), (8, 0, 5.0, .86), (14, 12, 1.4, .74))),
    "pop tropical": (                                                         # three, three and two, short, with air after it
        ((0, 0, 2.6, .9), (6, 0, 2.4, .84), (12, 0, 2.2, .82)), ((0, 0, 2.4, .9), (6, 0, 1.8, .82), (10, 7, 1.4, .76), (14, 0, 1.2, .76)), ((0, 0, 1.5, .9), (3, 0, 1.4, .78), (6, 0, 2.6, .84), (12, 0, 1.8, .8)),
        ((0, 0, 2.6, .9), (6, 12, 1.4, .76), (12, 0, 2.2, .82)), ((0, 0, 2.6, .9), (6, 0, 2.4, .84), (12, 0, 2.2, .8), (16, 0, 2.6, .9), (22, 0, 1.6, .82), (26, 7, 1.6, .78), (30, 12, 1.2, .74)),
        ((0, 0, 4.4, .9), (6, 0, 1.6, .8), (8, 0, 2.4, .84), (14, 0, 1.4, .76))),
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
EARLY = {"synth-pop": ("arp", .8), "pop electro": ("arp", .5), "pop tropical": ("arp", .5)}
#  4. How many beats have the big snare whose room is shut off like a door, and for how long it is open (seconds)
GATE = {"synth-pop": (.65, .13, .21), "new jack swing": (.25, .10, .16)}
#  5. The backbeat: the snare and the clap, how many beats have the second sound, and in which sections ("hook" = the hooks only).
#     main, second: which sound and how strong. ghosts: the places a beat can choose its own from (16ths of a bar), how many it takes, and in how many bars they are played; every = 2: only every second bar.
#     Measured before: pop never had a snare on 2 and 4, r&b never a clap, and ghosts fell on other places in every bar.
#     Agreed by the sources: snare and clap together, the neo soul places, a hand that keeps its places. Our choice: the shares, and the places of the other styles
BACK = {
    "pop": dict(main=("snare", .9), second=("clap", .5), share=1.0),
    #  plain pop from version 49. verse: what may carry the backbeat alone under the voice (sound, strength, weight); the hook has both sounds
    "pop disco": dict(main=("snare", .9), second=("clap", .55), share=1.0, verse=(("snare", .84, 2), ("clap", .84, 1))),
    "pop electro": dict(main=("clap", .9), second=("snare", .6), share=1.0, verse=(("clap", .84, 1),)),
    "pop band": dict(main=("snare", .95), second=("clap", .4), share=1.0, verse=(("snare", .84, 1),)),
    "pop piano": dict(main=("snare", .88), second=("clap", .45), share=1.0, verse=(("snare", .8, 2), ("clap", .8, 1))),
    "pop acoustic": dict(main=("clap", .88), second=("snare", .6), share=1.0, verse=(("clap", .82, 2), ("snare", .8, 1))),
    "pop tropical": dict(main=("clap", .9), second=("snare", .5), share=1.0, verse=(("clap", .84, 1),)),
    "synth-pop": dict(main=("snare", .95), second=("clap", .5), share=.5),
    "dance pop": dict(main=("clap", .9), second=("snare", .5), share=1.0),
    "r&b": dict(main=("snare", 1.0), second=("clap", .42), share=.6, where="hook", ghosts=(7, 9, 11, 15), n=(1, 2), bars=(.82, .97)),
    "neo soul": dict(main=("snare", 1.0), second=("clap", .36), share=.2, where="hook", ghosts=(7, 9, 15), n=(1, 2), bars=(.82, .97)),
    "trap soul": dict(main=("snare", 1.0), second=("clap", .45), share=.6, ghosts=(7, 11, 15), n=(0, 1), bars=(.82, .97), every=2),
    "new jack swing": dict(main=("snare", 1.0), second=("clap", .55), share=.9, ghosts=(7, 11, 15), n=(0, 1, 2), bars=(.82, .97)),
}
#  6. What the hands do at the end of a verse phrase (grooves.fill)
FILL = {"r&b": ("drag", "snare2", "hole"), "neo soul": ("drag", "snare2", "hole"), "new jack swing": ("snare4", "snare2"), "pop": ("snare4", "hole", "snare2"),
        "synth-pop": ("snare4", "hole", "snare2"), "dance pop": ("snare4", "hole"),
        "pop disco": ("snare4", "snare2", "none"), "pop electro": ("snare4", "hole", "none"), "pop band": ("snare4", "snare2"), "pop piano": ("snare2", "hole", "none"),
        "pop acoustic": ("snare2", "hole", "none"), "pop tropical": ("hole", "snare2", "none")}
#  7. A sequencer plays every note alike: how much of a figure's accents is left
EVEN = {"synth-pop": .3, "pop electro": .5}
#  8. version 43: in how many of the beats that keep time on a hat the hand opens it between the kicks of a hook
OPENS = {"dance pop": .75, "pop disco": .9, "pop electro": .5}
OPENS_71 = {"pop band": .5, "pop tropical": .4}                             # version 71: a guide's chorus opens the hat between the beats; these never did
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
    alone = r.choices(B["verse"], [x[2] for x in B["verse"]])[0] if B.get("verse") else None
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
                if alone and kind != "hook":
                    new.append((t, alone[0], v * alone[1]))
                    continue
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
    if ((S.design or {}).get("timekeeper") or {}).get("kind") in ("shaker", "tamb") or random.Random(f"{seed or 1}:{style}:opens").random() >= {**OPENS, **(OPENS_71 if int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71 else {})}.get(style, 0):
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


# ---------------------------------------------------------------- version 49: plain pop (../RESEARCH_POP.md holds the sources)
# A pop beat came out as g-funk: 93 BPM, a funk guitar under a synth lead and a wurlitzer, twelve-bar sections. Pop isn't one sound: these six kinds are what its records of
# the last fifteen years are built like. A beat is one of them, and its tempo, drums, bass, chords and tune come from the same one. The shares are our choice.
SINCE = 49
#  weight, bpm, layers, chords / lead / counter / arp / double / pad / bass: {sound: weight}; how: {sound: ways to play its chords}, "" = the others;
#  kick and kick_verse (16ths of two bars), hats (48 a bar), stab (16ths), build: how the four bars before a hook rise
_FOOT = (0, 8, 16, 24)
_FLOOR = tuple(range(0, 32, 4))
KINDS = {
    "disco": dict(
        weight=18, bpm=(104, 120), dens=("medium", "full", "full"), says="four on the floor, a bass in octaves, strings on top",
        chords={"guitar": 4, "piano": 3, "grand_piano": 2, "analog_pad": 1.5, "epiano": 1}, lead={"pluck": 3, "piano": 2, "strings": 2, "grand_piano": 1, "square_lead": 1},
        counter={"strings_stac": 3, "strings": 2, "pluck": 1.5, "brass_stab": 1}, arp={"pluck": 3, "guitar": 2}, double={"strings": 4, "analog_pad": 1.5, "synth_pad": 1},
        pad={"synth_pad": 2, "strings": 2, "analog_pad": 1.5}, bass={"bass_guitar": 5, "moog_bass": 2.5, "bass_pick": 1.5, "fm_bass": 1},
        how={"guitar": ("stabs", "stabs", "pulse"), "": ("stabs", "pulse")}, kick=(_FLOOR,), kick_verse=(_FLOOR, _FLOOR, _FOOT),
        hats=((0, 6, 12, 18, 24, 30, 36, 42), (0, 6, 18, 24, 30, 42), (6, 18, 30, 42)), stab=((2, 6, 10, 14), (0, 6, 10), (2, 6, 14), (0, 3, 6, 10), (2, 5, 10, 14)),
        build={"climb": 4, "down": 2, "none": 1}, space=(.7, 1.0), notes=(4, 8)),
    "electro": dict(
        weight=17, bpm=(114, 128), dens=("medium", "full", "full"), says="chords that pulse on wide synths over a synth bass",
        chords={"supersaw_pad": 3, "synth_pad": 2.5, "pluck": 1.5, "piano": 1.5, "analog_pad": 1.5}, lead={"synth_lead": 2.5, "pluck": 2.5, "square_lead": 2, "supersaw_lead": 1.5, "piano": 1},
        counter={"pluck": 3, "strings": 1.5, "square_lead": 1}, arp={"pluck": 4, "piano": 1}, double={"glass_pad": 2, "strings": 2, "synth_pad": 1.5},
        pad={"glass_pad": 2, "synth_pad": 2, "supersaw_pad": 1.5, "analog_pad": 1}, bass={"moog_bass": 6, "fm_bass": 1.5, "808": 1},
        how={"supersaw_pad": ("pulse", "pulse", "stabs"), "synth_pad": ("pulse", "pulse", "held"), "analog_pad": ("pulse", "held"), "": ("pulse", "stabs")},
        kick=(_FLOOR, _FLOOR, _FOOT + (30,), (0, 8, 14, 16, 24, 30)), kick_verse=(_FLOOR, _FOOT), hats=((6, 18, 30, 42), (0, 6, 12, 18, 24, 30, 36, 42), (6, 18, 30, 36, 42)),
        stab=((0, 3, 6, 8, 11, 14), (0, 6, 12), (0, 6, 8, 14), (0, 3, 6, 10, 12)), build={"climb": 4, "down": 2, "none": 1}, space=(1.0, 1.0, .7), notes=(3.5, 8)),
    "band": dict(
        weight=17, bpm=(106, 126), dens=("medium", "full"), says="a band that drives in straight eighths, clean guitars",
        chords={"guitar": 5, "piano": 2, "guitar_acoustic": 1.5, "synth_pad": 1}, lead={"piano": 2.5, "guitar": 2, "pluck": 2, "strings": 1.5, "grand_piano": 1},
        counter={"strings": 3, "pluck": 1.5, "guitar_acoustic": 1.5}, arp={"guitar": 3, "pluck": 2, "guitar_acoustic": 1}, double={"strings": 3, "synth_pad": 2, "guitar_acoustic": 1},
        pad={"synth_pad": 3, "analog_pad": 2, "strings": 1.5}, bass={"bass_guitar": 5, "bass_pick": 4},
        how={"guitar": ("pulse", "broken", "held"), "guitar_acoustic": ("pulse", "broken"), "": ("pulse", "held")},
        kick=((0, 8, 10, 16, 24, 26), (0, 6, 8, 16, 22, 24), (0, 8, 14, 16, 24, 30), (0, 8, 10, 16, 24, 30), (0, 6, 8, 16, 24, 26), (0, 8, 10, 16, 22, 24)), kick_verse=(_FOOT, _FOOT + (30,)),
        hats=((0, 6, 12, 18, 24, 30, 36, 42), (0, 6, 12, 18, 24, 30, 36, 42), (0, 12, 24, 36)), stab=((0, 6, 8, 14), (0, 6, 12), (0, 6, 10)), build={"climb": 3, "down": 1.5, "none": 2}, space=(.7, 1.0), notes=(2.5, 8)),
    "piano": dict(
        weight=16, bpm=(70, 90), dens=("medium", "medium", "full"), says="a slow song on a piano: long chords in the verse, a pulse in the hook",
        chords={"piano": 5, "grand_piano": 4, "upright_piano": 1}, lead={"strings": 2.5, "guitar_acoustic": 2, "pluck": 2, "piano": 1.5, "flute": .7},
        counter={"strings": 2.5, "pluck": 2, "horn": 1}, arp={"pluck": 2, "guitar_acoustic": 2, "harp": 1}, double={"strings": 4, "synth_pad": 2}, pad={"synth_pad": 2.5, "strings": 2.5, "glass_pad": 1, "analog_pad": 1},
        bass={"bass_guitar": 6, "moog_bass": 2, "upright_bass": 1, "808": 1}, how={"": ("pulse", "pulse", "held")},
        kick=(_FOOT, (0, 8, 10, 16, 24, 26), (0, 10, 16, 26), (0, 7, 8, 16, 23, 24), (0, 10, 16, 24, 26), (0, 8, 14, 16, 24, 30)), kick_verse=(_FOOT, (0, 10, 16, 26), (0, 8, 16, 26)),
        hats=((0, 6, 12, 18, 24, 30, 36, 42), (0, 12, 24, 36), (0, 6, 12, 18, 24, 30, 36, 42)), stab=((0, 6, 12), (0, 8, 14)), build={"climb": 2, "none": 2, "down": 1}, space=(1.0, 1.3), notes=(1, 4)),
    "acoustic": dict(
        weight=16, bpm=(90, 112), dens=("medium", "full"), says="an acoustic guitar, claps and a shaker, room for the words",
        chords={"guitar_acoustic": 8, "guitar": 1.5, "piano": 1.5}, lead={"piano": 3, "pluck": 2, "strings": 1.5, "marimba": 1.5, "guitar_acoustic": 1, "flute": .7},
        counter={"strings": 2.5, "piano": 2, "guitar": 1.5}, arp={"pluck": 2, "guitar": 2, "marimba": 1}, double={"strings": 2.5, "piano": 2, "synth_pad": 1.5}, pad={"strings": 2, "synth_pad": 2, "organ_soft": 1},
        bass={"bass_guitar": 6, "upright_bass": 2, "bass_pick": 1}, how={"guitar_acoustic": ("broken", "pulse", "stabs"), "guitar": ("broken", "pulse"), "": ("pulse", "held")},
        kick=(_FOOT, (0, 8, 10, 16, 24, 26), (0, 6, 8, 16, 22, 24), (0, 10, 16, 24, 26), (0, 8, 14, 16, 24), _FLOOR), kick_verse=(_FOOT, (0, 10, 16, 26), (0, 8, 16, 26)),
        hats=((0, 6, 12, 18, 24, 30, 36, 42), (0, 6, 12, 18, 24, 30, 36, 42), (6, 18, 30, 42)), stab=((0, 6, 10, 14), (0, 4, 6, 10, 12, 14), (0, 6, 8, 14)), build={"climb": 2, "none": 2, "down": 1.5}, space=(.7, .7, 1.0), notes=(1.8, 4.5)),
    "tropical": dict(
        weight=16, bpm=(94, 110), dens=("medium", "medium", "full"), says="three, three and two in the kick, short plucks and mallets, a lot of air",
        chords={"pluck": 4, "piano": 3, "guitar_acoustic": 2, "guitar": 1}, lead={"marimba": 3, "pluck": 2.5, "kalimba": 2, "steel_drum": 1, "flute": 1},
        counter={"pluck": 2, "marimba": 2, "strings": 1.5}, arp={"marimba": 2, "pluck": 2, "kalimba": 1.5}, double={"synth_pad": 2, "strings": 1.5, "glass_pad": 1.5}, pad={"synth_pad": 3, "glass_pad": 2, "analog_pad": 1},
        bass={"moog_bass": 4, "bass_guitar": 3, "808": 1.5}, how={"": ("stabs", "stabs", "pulse")},
        kick=((0, 6, 12, 16, 22, 28), (0, 6, 16, 22, 28), (0, 6, 12, 16, 22, 26), (0, 6, 14, 16, 22, 30), (0, 6, 10, 16, 22, 26)), kick_verse=((0, 6, 12, 16, 22, 28), (0, 6, 16, 22), (0, 6, 16, 22, 28)),
        hats=((6, 18, 30, 42), (0, 6, 18, 24, 30, 42), (0, 6, 12, 18, 24, 30, 36, 42)), stab=((0, 3, 6, 10, 12), (0, 6, 12), (0, 3, 6, 8, 11, 14), (0, 6, 8, 14), (0, 3, 6, 12)), build={"climb": 2, "down": 3, "none": 1}, space=(.7, 1.0), notes=(2, 5)),
}
#  version 50: how often each kind comes. Of 15 well-known pop songs that were measured about ten are synth, club or funk pop, three a band, one tropical - and none is a slow
#  piano song or an acoustic one, which were a third of our beats. They still come, and always when somebody asks for them
OFTEN = {"disco": 24, "electro": 26, "band": 18, "piano": 9, "acoustic": 9, "tropical": 14}
#  words in a request that name one of them
ASKS = (("piano", r"ballads?|slow|sad|emotional|heartbreak|piano pop"), ("disco", r"disco|funky|70s"), ("tropical", r"tropical|summer|beach|island"), ("acoustic", r"acoustic|folk|campfire|unplugged"),
        ("electro", r"electro|electronic|edm|club|festival"), ("band", r"indie|pop rock|driving|band"))
_PARTS = ("chords", "lead", "counter", "arp", "double", "pad")
_SUM = sum(K["weight"] for K in KINDS.values())
FOREIGN = ("gfunk_whistle", "talkbox", "wurli", "clavinet", "wah_guitar", "cowbell808", "dist_lead", "dark_keys")   # these make it another music, unless he wants them


def _players(part):
    n = {}
    for K in KINDS.values():
        for x, w in K[part].items():
            n[x] = n.get(x, 0) + K["weight"] / _SUM * w / sum(K[part].values())
    return tuple(sorted(n, key=lambda x: -n[x]))


#  who plays in a new pop beat, the most frequent first: the Mixer's page (test_pop_49.py counts it on real beats)
PLAYERS = {p: _players(p) for p in _PARTS + ("bass",)}
TEMPO = (min(K["bpm"][0] for K in KINDS.values()), max(K["bpm"][1] for K in KINDS.values()))
CORE = {x: 1.0 for p in _PARTS for x in PLAYERS[p]}                           # how much each belongs (team_room.measure)
PF_STAB = ("supersaw_pad", "synth_pad", "analog_pad")                         # wide synths that may be struck: an electro chorus


def on(genre, version, plan=None, style="", follow=None):
    """Is this a new plain pop beat? Not a style, a remix or a beat after a song: there the style or the song decides."""
    return genre == "pop" and int(version or 1) >= SINCE and not plan and not style and not follow


def _kinds(recent):
    return [((((x or {}).get("design") or {}).get("pop")) or {}).get("kind") for x in list(recent or ())]


def _draw(r, w):
    w = {k: v for k, v in w.items() if v > 0}
    return r.choices(list(w), list(w.values()))[0] if w else None


def kind(seed, recent=(), bpm=None, words="", wanted=(), his="", version=49):
    """Which kind this beat is. wanted: the sounds he named or turned up; his: the kind chosen in the Mixer. A tempo he asked for and a word that names a kind come first, else the kinds take turns."""
    import re
    r, late = random.Random(f"{seed}:pop-kind"), _kinds(recent)
    said = [k for k, x in ASKS if re.search(rf"\b(?:{x})\b", str(words or "").lower())]
    if his in KINDS and not said:                                             # (a word in this one request goes first)
        return his
    w = {k: (OFTEN[k] if version >= 50 else K["weight"]) * (0 if late[:1] == [k] else .35 if k in late[1:2] else .75 if k in late[2:3] else 1) for k, K in KINDS.items()}
    if bpm:
        far = {k: max(K["bpm"][0] - float(bpm), float(bpm) - K["bpm"][1], 0) for k, K in KINDS.items()}
        near = min(far.values())
        w = {k: max(v, .5) for k, v in w.items() if far[k] <= near + .01}
        said = [k for k in said if k in w]
    if said:
        return said[0]
    for x in wanted or ():
        fit = {k for k in w if any(x in KINDS[k][p] for p in ("chords", "lead", "bass"))}
        w = {k: v * (4 if k in fit else 1) for k, v in w.items()}
    return _draw(r, w) or r.choice(list(KINDS))


def settle(D, A, name):
    """The beat's own DNA and style tables for this kind (both are copies)."""
    K = KINDS[name]
    D["bpm"] = K["bpm"]
    for p in ("chords", "lead", "double", "arp"):
        D[p + "_pref"] = list(K[p])
    A["dens"] = K["dens"]
    return D, A


def tempo(name, seed, recent=()):
    """Inside the kind's range, the middle a little more often, and not a tempo of the last beats."""
    r, (lo, hi) = random.Random(f"{seed}:pop-tempo"), KINDS[name]["bpm"]
    last = [float((x or {}).get("bpm") or 0) for x in list(recent or ())[:4]]
    ts = range(lo, hi + 1)
    return float(r.choices(ts, [(.6 + 1 - abs(2 * (t - lo) / (hi - lo) - 1)) * min([1.0] + [.1 for b in last if abs(t - b) < 2.6]) for t in ts])[0])


def company(inst, name, seed, recent, avail, keep=(), weights=None):
    """The kind's own sounds, each once. keep: what he named; weights: {part: his Mixer weights}: "more" stays, "less" is less, "never" is never."""
    r, K, out, late = random.Random(f"{seed}:pop-company"), KINDS[name], dict(inst), {}
    for i, x in enumerate(list(recent or ())[:5]):
        for v in set((x.get("inst") or {}).values()):
            late[v] = late.get(v, 1.0) * (.3, .5, .7, .85, .95)[i]
    his = {p: x for p, x in out.items() if p in _PARTS and x and (x in keep or (weights or {}).get(p, {}).get(x, 1) > 1)}
    first = {v for w in (weights or {}).values() for v, n in w.items() if n >= 100}   # (Always in another part: kept free for it)
    got = set(his.values())
    for p in _PARTS:
        if p in his:
            continue
        w = (weights or {}).get(p) or {}
        can = {x: n * w.get(x, 1) * late.get(x, 1.0) for x, n in K[p].items() if x in avail and x not in got and x not in first and w.get(x, 1) > 0}
        if p == "lead" and out.get("chords") == "guitar":                     # a synth line over a funk guitar is the west coast
            can = {x: n for x, n in can.items() if x not in ("synth_lead", "square_lead")} or can
        x = _draw(r, can) or _draw(r, {x: w.get(x, 1) for x in PLAYERS[p] if x in avail and x not in got and w.get(x, 1) > 0})
        out[p] = x or out.get(p)
        got.add(out[p])
    return out


def own_way(S, name, seed, recent=()):
    """How the kind is played: its chords, open colours, a wide picture. What he set in the Mixer is laid on top afterwards."""
    r, K, d, x = random.Random(f"{seed}:pop-hands"), KINDS[name], S.design, S.inst.get("chords")
    late = [((q or {}).get("design") or {}).get("chords") for q in list(recent or ())[:1]]
    ways = K["how"].get(x) or K["how"][""]
    import composer as C
    if C._held(x) and x not in PF_STAB:
        ways = ("held",)
    how = r.choice([w for w in ways if w not in late] or ways)
    d["pop"] = {"kind": name, "build": _draw(r, K["build"]), "grow": name == "piano" and how == "pulse"}
    d["chords"], d["space"], d["width"] = how, r.choice(K["space"]), r.choice((1.0, 1.5, 1.5))
    d["oct"] = dict(d.get("oct") or {}, chords=0, lead=0, counter=0)
    soft = ("soft", "open")
    d["tone"] = {"chords": r.choice(soft + ("open",)), "lead": "open", "counter": r.choice(soft), "pad": r.choice(soft), "double": r.choice(soft), "arp": r.choice(soft + ("open",))}


def basses(name):
    return dict(KINDS[name]["bass"])


VARIED = .77                                                                  # of 100 pop songs, those whose drums differ between verse and chorus (mto.24.30.2)


def groove(G, name, seed, F=None, recent=(), fixed=False):
    """The kind's foot and hats, away from the last beats' where there is a choice. fixed: a kick line was set by hand (tuning.py)."""
    r, K, F = random.Random(f"{seed or 1}:pop-groove"), KINDS[name], F or {}
    old = [tuple(x or ()) for x in _last(recent, "kick")[:4]]
    new = lambda xs, used: r.choice([x for x in xs if tuple(x) not in used] or list(xs))
    if not fixed:
        import tuning
        now71 = tuning.now() >= 71                                            # version 71: a hook's foot does more than the one and the three, and more than its verse
        k = tuple(sorted(new([x for x in K["kick"] if x != _FOOT] if now71 else K["kick"], old)))
        v = tuple(sorted(r.choice([x for x in K["kick_verse"] if set(x) <= set(k)] or [k])))
        if now71 and v == k and r.random() < VARIED:
            v = r.choice([x for x in K["kick_verse"] + (_FOOT,) if set(x) < set(k)] or [tuple(x for x in k if x != max(y for y in k if y % 16))])
        t = next((x for x in (30, 26, 14) if not {x - 1, x, x + 1} & set(k)), None)
        turn = lambda q: tuple(sorted(set(q) | ({t} if t is not None else set())))
        G.update(kick=k, kick_verse=v, kick_turn=turn(k), verse_turn=turn(v) if t is not None and r.random() < .6 else v)
    if F.get("drums") == "strict":
        G["kick_verse"] = G["kick"]
        G.pop("kick_turn", None)
        G.pop("verse_turn", None)
    h = new(K["hats"], [tuple(x or ()) for x in _last(recent, "hats")[:1]])
    G.update(hats=tuple(h), way="eighths" if len(h) > 5 else "quarters" if h[0] == 0 else "offs", acc="off" if name in ("disco", "electro", "tropical") else "beat", stab=new(K["stab"], [tuple(x or ()) for x in _last(recent, "stab")[:3]]))
    G["open"] = None if name == "disco" else G.get("open") if G.get("open") and G["open"][0] in (18, 42) else r.choice(((42, 1), (42, 3), None))
    return G


def _fit(secs, fb, duration, twice=False):
    """twice: the last hook goes on for eight bars more. (cost, seconds off, sections) of the best lengths for this row of sections, or None."""
    from itertools import product
    kinds = [n.rstrip("0123456789") for n, _ in secs]
    first, gap, top = (30.0, 40.0, 62.0) if duration >= 150 else (24.0, 28.0, 50.0)
    can = {"verse": [x for x in (8, 12, 16) if x * fb <= 48.0] or [8], "bridge": [x for x in (4, 8) if x * fb <= 28.0] or [4], "intro": [x for x in (4, 8) if x * fb <= 11.5] or [2], "outro": [x for x in (4, 8) if x * fb <= 17.0] or [2]}
    best = None
    for h in (8, 16):
        if not 14.0 <= h * fb <= 42.0:
            continue
        end = max(i for i, k in enumerate(kinds) if k == "hook")
        for c in product(*[[h + 8 * (twice and i == end)] if k == "hook" else can.get(k, [n]) for i, ((_, n), k) in enumerate(zip(secs, kinds))]):
            at = [sum(c[:i]) * fb for i, k in enumerate(kinds) if k == "hook"]
            if at[0] < first or any(b - a < gap for a, b in zip(at, at[1:])):
                continue
            off, sung = abs(sum(c) * fb - duration), (h * len(at) + 8 * twice) * fb / duration
            cost = max(0.0, off - .05 * duration) * 2 + .25 * off + 2 * max(0.0, at[0] - top) + 80 * max(0.0, .24 - sung) + 1.5 * sum(k == "verse" and n == 12 for n, k in zip(c, kinds)) + .3 * sum(abs(a - n) for a, (_, n) in zip(c, secs))
            if best is None or cost < best[0]:
                best = (cost, off, [(n, x) for (n, _), x in zip(secs, c)])
    return best


def form(secs, fb, duration):
    """Whole phrases of eight: hooks of 8 or 16 bars, verses of 8, of 12 (eight and a rise of four) or of 16, as near to the length as before. The last hook ends the song:
    what came after it goes before it, and where the song gets short that way the last hook goes on for eight bars more. How many hooks there are was drawn before and stays. secs: [(name, bars)]"""
    kinds = [n.rstrip("0123456789") for n, _ in secs]
    if "hook" not in kinds or len(secs) > 11:
        return secs
    end = max(i for i, k in enumerate(kinds) if k == "hook")
    row = secs
    if kinds.count("hook") > 1 and set(kinds[end + 1:]) - {"outro"}:
        row = secs[:end] + ([] if kinds[end - 1] == "bridge" else [("bridge", 8)]) + [secs[end]] + [x for x in secs[end + 1:] if x[0].startswith("outro")]
    fits = [x for x in [_fit(row, fb, duration)] + ([_fit(row, fb, duration, True)] if kinds.count("hook") > 1 else []) if x]
    near = [x for x in fits if x[1] <= .08 * duration]
    if not fits and row is not secs:
        fits = [x for x in [_fit(secs, fb, duration)] if x]
    return near[0][2] if near else min(fits, key=lambda x: x[1])[2] if fits else secs


# ---- the way up: four bars that rise, and a hook that is wider than its verse (more players, not a louder one)
def _there(S, p, a, z):
    T = S.bar_s
    return any(n[0] < z * T - .05 and n[0] + n[2] > a * T + .05 for n in S.notes.get(p) or [])


def _lay(S, p, a, z, vel):
    """Long soft chords for a part in bars a..z, struck where the chord changes or after two bars."""
    import composer as C
    import instrument_book as IB
    T, reg, e, out, prev, b = S.bar_s, C.GENRES["pop"]["chord_reg"], IB.entry(S.inst.get(p)) or {}, [], None, a
    up = -5 if p == "pad" else 7
    while b < z:
        n = 2 if b + 1 < z and S.chords[b + 1] == S.chords[b] else 1
        deg, sc = S.chords[b]
        prev = C.voice(C.chord_notes(sc, S.tonic, deg, 0)[0], prev, max(reg[0] + up, e.get("lo", 0)), min(reg[1] + up, e.get("hi", 127)))
        out += [(b * T, m, n * T - .04, vel) for m in prev[:3]]
        b += n
    S.notes[p] = sorted((S.notes.get(p) or []) + out)
    return out


def _spare(S, a, z, hook=False):
    """A soft part with a sound of its own that rests there (the sound that is kept for the hooks is no help before them)."""
    d = S.design or {}
    return [p for p in ("pad", "double", "counter") if S.inst.get(p) and (hook or p != d.get("hook_sound")) and not _there(S, p, a, z) and S.inst[p] not in [x for q, x in S.inst.items() if q != p]
            and (p != "counter" or str(S.inst[p]) == "strings")]


def rise(S, seed, strict=False):
    """The last four bars of a verse lead up: the kick on every beat and more hands, or the floor falls away first. The very last bar belongs to story.lead_in."""
    r, d, T = random.Random(f"{seed or 1}:pop-rise"), S.design["pop"], S.bar_s
    F, s16 = getattr(S, "feel", None) or {}, T / 16
    way, done = "none" if strict or F.get("drums") == "strict" else d.get("build") or "none", 0
    layers = F.get("density", "normal") == "normal"
    for (name, b0, nb), nxt in zip(S.sections, list(S.sections[1:]) + [("", 0, 0)]):
        if not name.startswith("verse") or not nxt[0].startswith("hook") or nb < 8:
            continue
        a, z = b0 + nb - 4, b0 + nb - 1
        here = lambda x, lo, hi: lo * T - .03 <= x[0] < hi * T - .03
        if way == "climb":
            kicks = [x[0] for x in S.drums if x[1] == "kick" and here(x, a, z)]
            if kicks:
                S.drums += [(t, "kick", .8) for b in range(a, z) for q in range(4) for t in [b * T + q * T / 4] if not any(abs(t - k) < 1.4 * s16 for k in kicks)]
                S.drums += [(b * T + q * T / 4 + r.gauss(0, .002), "snare", .34 + .09 * i + .03 * (b - a)) for b in range(z - 1, z) for i, q in enumerate((0, 1.5, 2, 2.5, 3.5))
                            if not any(x[1] in ("snare", "clap") and abs(x[0] - b * T - q * T / 4) < .8 * s16 for x in S.drums)]
        elif way == "down":
            S.drums = [x for x in S.drums if not (x[1] in ("kick", "hat", "ohat") and here(x, a, a + 2))]
            ns = [n for n in S.notes.get("bass") or [] if here(n, a, a + 2)]
            low = [min((n for n in ns if here(n, b, b + 1)), key=lambda n: n[0], default=None) for b in (a, a + 1)]
            S.notes["bass"] = sorted([n for n in S.notes.get("bass") or [] if not here(n, a, a + 2)] + [(n[0], n[1], .9 * T - (n[0] - int(n[0] / T + .03) * T), n[3]) + tuple(n[4:]) for n in low if n])
        if layers and way != "down":
            can = _spare(S, a, b0 + nb)
            if can:
                _lay(S, can[0], a, z, .3)
        done += way != "none"
    S.drums.sort(key=lambda x: x[0])
    d["rises"] = done
    if layers:
        _wider(S)
    import grooves
    grooves.hands(S)
    return done


def low_string(S):
    """A step on the way to the next root that went under the bass's lowest string comes up an octave (the 808's slides may go there)."""
    import instrument_book as IB
    lo = (IB.entry(S.inst.get("bass")) or {}).get("lo") if S.inst.get("bass") != "808" else None
    if lo:
        S.notes["bass"] = [(n[0], n[1] + 12) + tuple(n[2:]) if n[1] < lo else n for n in S.notes.get("bass") or []]


def in_reach(S):
    """The tune stays where its instrument plays: four bars that climb past its highest note come down an octave together, four that go too low come up
    (single notes, when the others don't fit).
    Counted from each section's start, so every hook stays the same."""
    import instrument_book as IB
    e = IB.entry(S.inst.get("lead"))
    if not e or not S.notes.get("lead"):
        return
    ns, part = list(S.notes["lead"]), {}
    for i, n in enumerate(ns):
        bar = (n[0] + S.bar_s / 32) / S.bar_s                                 # (a player is early by a hair)
        k = max([j for j, s in enumerate(S.sections) if s[1] <= bar] or [0])
        part.setdefault((k, int(bar - S.sections[k][1]) // 4), []).append(i)
    for at in part.values():
        for d, out in ((-12, lambda m: m > e["hi"]), (12, lambda m: m < e["lo"])):
            if any(out(ns[i][1]) for i in at):
                whole = all(e["lo"] <= ns[i][1] + d <= e["hi"] for i in at)
                for i in at:
                    if whole or out(ns[i][1]):
                        ns[i] = (ns[i][0], ns[i][1] + d) + tuple(ns[i][2:])
    S.notes["lead"] = ns


def _count(S, a, z):
    """How many melodic parts sound in bars a..z, four bars at a time."""
    at = [sum(_there(S, p, b, min(z, b + 4)) for p in _PARTS) for b in range(a, z, 4)]
    return sum(at) / max(1, len(at))


def _sizes(S):
    n = {k: [_count(S, b0, b0 + nb) for name, b0, nb in S.sections if name.startswith(k)] for k in ("hook", "verse")}
    return n["hook"][0] if n["hook"] else 0, sum(n["verse"]) / max(1, len(n["verse"]))


def _wider(S):
    """The hook has more players than its verses, all the way through."""
    hooks = [(b0, nb) for name, b0, nb in S.sections if name.startswith("hook")]
    for _ in range(2):
        h, v = _sizes(S)
        if not hooks or not v or h >= v + .75:
            return
        can = _spare(S, *(hooks[0][0], sum(hooks[0])), hook=True)
        if not can:
            break
        for b0, nb in hooks:
            _lay(S, can[0], b0, b0 + nb, .34)
    T = S.bar_s
    for name, b0, nb in S.sections if hooks else ():                          # nobody left to add: the verse opens up
        h, v = _sizes(S)
        if not name.startswith("verse") or h >= v + .75:
            continue
        for p in ("double", "counter", "arp", "pad"):
            on_ = [q for q in _PARTS if _there(S, q, b0, b0 + nb // 2)]
            if p in on_ and len(on_) > 2 and p not in getattr(S, "his_parts", ()):
                S.notes[p] = [n for n in S.notes[p] if not b0 * T - .03 <= n[0] < (b0 + nb // 2) * T - .03]
                break


# ---- the check: every new pop beat against what pop is, on its notes, before anybody hears it (as gfunk.check)
SAYS = "Pop check: "
NAMES = {"tempo": "tempo", "backbeat": "the backbeat on 2 and 4", "kicks": "a steady kick", "hats": "hats that don't tick", "bass": "the bass of its kind", "sounds": "pop's own sounds", "lift": "a hook wider than its verses",
         "bright": "open colours", "hook": "hooks of whole phrases", "voice": "room for a voice"}


def counts(S):
    R, d = getattr(S, "replay", None) or {}, getattr(S, "design", None) or {}
    return on(getattr(S, "genre", ""), R.get("variety"), getattr(S, "remix", False), d.get("style") or R.get("style") or "", R.get("follow")) and (d.get("pop") or {}).get("kind") in KINDS


def check(S):
    """[(ok, key, plain words)]. What he set himself is left out."""
    if not counts(S):
        return []
    import gfunk as GF
    d, F, R = S.design, getattr(S, "feel", None) or {}, getattr(S, "replay", None) or {}
    name, inst, out = d["pop"]["kind"], S.inst, []
    K, (bars, fb), (mine_, muted) = KINDS[name], GF._bars(S), GF._his(S)
    if not bars:
        return []
    say_ = lambda ok, key, words: out.append((bool(ok), key, words))
    word = lambda x: str(x or "nothing").replace("_", " ")
    drums = sorted(S.drums)
    at = lambda parts, least=0.0: [[(t - a) / fb for t, p, v in drums if p in parts and v > least and a - .03 <= t < a + fb - .03] for a, _ in bars]
    starts = [b0 * S.bar_s for n, b0, _ in S.sections if n.startswith("hook")]
    lead_in = {i for i, (a, _) in enumerate(bars) if any(abs(a + fb - h) < .05 for h in starts)}   # the last bar before a hook goes its own way
    rules = (getattr(S, "prefs", None) or {}).get("rules") or {}

    if not (R.get("bpm") or R.get("felt_bpm") or rules.get("bpm")):
        lo, hi = K["bpm"]
        say_(lo - .05 <= S.bpm <= hi + .05, "tempo", f"{S.bpm:g} BPM" + ("" if lo - .05 <= S.bpm <= hi + .05 else f": this kind of pop lives at {lo} to {hi}"))
    if not muted("snare") and F.get("drums") != "wild":
        hit = [all(any(abs(x - y) < .03 for x in b) for y in (.25, .75)) for i, b in enumerate(at(("snare", "clap"), .3)) if i not in lead_in]
        n = sum(hit) / max(1, len(hit))
        say_(n >= .85, "backbeat", f"snare or clap on 2 and 4 in {100 * n:.0f}% of the bars" + ("" if n >= .85 else ": it should be nearly all of them"))
    if not muted("kick") and F.get("drums") != "wild":
        B = [b for b in at(("kick",)) if b]
        avg, one = sum(map(len, B)) / max(1, len(B)), sum(min(b) < .03 for b in B) / max(1, len(B))
        t = [x[0] for x in drums if x[1] == "kick"]
        close = sum(b - a < min(.15, S.bar_s / 16.5) for a, b in zip(t, t[1:])) / max(1, len(t))
        ok = 1.8 <= avg <= 4.7 and one >= .85 and close <= .03 and len(B) >= .7 * len(bars)
        say_(ok, "kicks", f"{avg:.1f} kicks a bar, on the one in {100 * one:.0f}% of them" + ("" if ok else ": a pop kick is steady, 2 to 4 a bar, and the one is always there"))
    if not muted("hats") and F.get("hats") in (None, "normal") and F.get("hat_rolls") != "on" and F.get("drums") != "wild":
        H = [b for b in at(("hat", "ohat")) if b]
        n = sum(len({round(x * 16) for x in b}) for b in H) / max(1, len(H))
        odd = sum(round(x * 16) % 2 for b in H for x in b) / max(1, sum(map(len, H)))
        say_(n <= 8.5 and odd <= .12, "hats", f"{n:.1f} hats a bar" + ("" if n <= 8.5 and odd <= .12 else ": pop's hand plays plain eighths or less, no running sixteenths"))
    if not mine_("bass") and not muted("bass") and inst.get("bass") != "808":
        ns = [x for x in S.notes.get("bass") or [] if x[3] > .45]             # (its muted ghost notes are no line)
        n = len(ns) / max(1, len({int(x[0] / S.bar_s + .03) for x in ns}))
        lo, hi = K["notes"][0] - .9, K["notes"][1] + 1
        say_(S.notes.get("bass") and lo <= n <= hi, "bass", f"{n:.1f} bass notes a bar" + ("" if S.notes.get("bass") and lo <= n <= hi else f": this kind has {K['notes'][0]:g} to {K['notes'][1]:g}"))
    play = [p for p in _PARTS if S.notes.get(p) and not muted(p) and inst.get(p)]
    odd = [inst[p] for p in play if inst[p] in FOREIGN and not mine_(p)]
    west = {"lead", "chords"} <= set(play) and inst["chords"] == "guitar" and inst["lead"] == "synth_lead" and not mine_("lead") and not mine_("chords")
    say_(not odd and not west, "sounds", f"the {word(odd[0])} belongs to another music" if odd else "a synth lead over a funk guitar is g-funk, not pop" if west else "every sound belongs to pop")
    if starts and F.get("density", "normal") == "normal" and any(k == "verse" for _, k in bars) and not any(muted(p) for p in ("chords", "lead", "pad", "double", "arp", "counter", "melody")):
        h, v = _sizes(S)
        say_(h >= v + .4, "lift", f"{h:.1f} melodic parts in the hook, {v:.1f} in the verses" + ("" if h >= v + .4 else ": the hook has to open up"))
    if not F.get("tone"):
        dull = [p for p in ("chords", "lead") if p in play and not F.get("tone_" + p) and (d.get("tone") or {}).get(p) in ("dark", "warm")]
        say_(not dull, "bright", f"the {dull[0]} sounds dull: pop is open on top" if dull else "open, clear colours")
    nb = [x for n, _, x in S.sections if n.startswith("hook")]
    if d["pop"].get("form") and nb:
        ok = nb[0] in (8, 16) and len(set(nb[:-1])) <= 1 and nb[-1] in (nb[0], nb[0] + 8)   # (the last one may go on for eight bars)
        say_(ok, "hook", f"hooks of {nb[0]} bars" + ("" if ok else ": they should all have 8 or 16"))
    if F.get("voice") not in ("off", "less") and F.get("melody") != "busy":
        L = [(x[0], x[0] + x[2]) for x in S.notes.get("lead") or []]
        full = sum(GF._union([y for y in L if y[1] > a and y[0] < a + fb], a, a + fb)[0] for a, _ in bars) / (fb * len(bars))
        say_(full <= .65, "voice", f"the lead leaves {100 * (1 - full):.0f}% of the hooks and verses to a voice" + ("" if full <= .65 else ": it should be a third or more"))
    return out


def report(S):
    """The check for the team report, as gfunk.report: [(ok, words)]."""
    F = check(S)
    good, bad = [w for ok, _, w in F if ok], [w for ok, _, w in F if not ok]
    head = "genre DNA - " + SAYS
    return ([(True, head + ("" if bad else "passed - ") + "; ".join(good))] if good else []) + [(False, head + w) for w in bad]


def knows(lines):
    """What the team knows about pop since version 49."""
    return ("a steady kick, the backbeat on 2 and 4, eighth hats, four bars that rise into a hook with more players", "a short tune in small steps that leaves the singer room, chords from held in the verse to pulsing in the hook",
            "six kinds of pop, each with its own tempo, drums, bass and sounds; a slow funk with a gliding lead isn't one")


def _of_kind(K):
    lo, hi = K["notes"]
    per = [len(x) / 2 for x in K["kick"] + K["kick_verse"]]
    return dict(bass=(max(.8, lo - .6), hi + .4), rest=(0.0, 1.0), kicks=(min(1.7, min(per) - .2), 4.6), hats=(3, 8.4))


def marks(S, X):
    """The team's ranges for this kind (team_room.judge)."""
    return dict(X, **_of_kind(KINDS[S.design["pop"]["kind"]]), low=(min(3, X["low"][0]), X["low"][1]))


def ranges():
    """The ranges of all kinds together (details.py measures many beats at once)."""
    each = [_of_kind(K) for K in KINDS.values()]
    return {k: (min(e[k][0] for e in each), max(e[k][1] for e in each)) for k in each[0]}


def way(S):
    """How it is played, for the report."""
    d = S.design["pop"]
    b = [KINDS[d["kind"]]["says"]]
    if d.get("grow"):
        b.append("the chords ring in the verses and pulse in the hooks")
    if d.get("rises"):
        b.append({"climb": "four bars climb into every hook, the kick on every beat", "down": "the kick falls away before the hooks and comes back"}[d["build"]])
    return b
