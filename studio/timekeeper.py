"""The timekeeper (23 Dec, MooNxShaDoOW: "there is still something common with all of my beats something i hear in each and every single beat").

It was the closed hat. Measured on 11 beats in 11 genres: the hat's sound was 97% the same in all of them (one recorded hi-hat, one low-pass
near 6 kHz, one length - the cure for the clicking of 17 Dec), it played in every section of every beat and never stopped for more than two
seconds. Every other drum got a new character in every beat; the hat didn't.

Now each beat gets its own timekeeper: what it is (a stick tip, a shank, a foot, the kit's own hat, a soft noise, a brush, a shaker, a
tambourine, a finger), how dark, how long and how soft it starts - and WHERE it plays: it rests. His rules stay: quiet, soft, no clicks, no
metal clanging. The last beats' timekeepers are avoided. Same seed, same timekeeper."""
import random

import numpy as np

SR = 44100
SAYS = {"tip": "a stick-tip hat", "shank": "a hat played with the side of the stick", "loose": "a loose hat", "chick": "a foot-closed hat", "kit": "the kit's own hat",
        "paper": "a soft noise tick", "brush": "a brush", "shaker": "a shaker", "tamb": "a soft tambourine", "finger": "fingers on wood"}
RECORDED = {"tip": "real_tip", "shank": "real_shank", "loose": "real_loose", "chick": "real_chick"}
#            low-pass Hz      length s        soft start ms
SHAPE = {"tip": ((5200, 9500), (.022, .050), (1.5, 3.5)), "shank": ((4800, 8500), (.028, .060), (1.5, 4)), "loose": ((4200, 7500), (.040, .085), (2, 5)),
         "chick": ((3800, 7000), (.035, .080), (2.5, 6)), "kit": ((5200, 10000), (.020, .055), (1.5, 3.5)), "paper": ((5000, 10500), (.012, .045), (1.2, 4)),
         "brush": ((3600, 7000), (.050, .110), (8, 20)), "shaker": ((5000, 9500), (.030, .060), (14, 30)), "tamb": ((5500, 9000), (.040, .080), (3, 7)),
         "finger": ((2200, 4200), (.012, .030), (1.5, 3))}
FOR = {   # what keeps time in each genre (weights)
    "trap": dict(tip=3, kit=3, paper=3, shank=2, finger=1), "drill": dict(tip=3, kit=3, paper=3, shank=1), "rage": dict(kit=3, paper=3, tip=2),
    "plugg": dict(chick=2, shaker=2, paper=3, kit=2, finger=1), "phonk": dict(loose=2, kit=3, paper=2, shaker=2), "boom bap": dict(loose=3, kit=3, brush=1, tamb=1, shaker=1),
    "lo-fi": dict(brush=3, shaker=2, finger=2, chick=2, kit=2), "hip hop": dict(shank=2, kit=3, shaker=2, brush=1, tamb=1, paper=1), "g-funk": dict(shaker=3, tamb=2, loose=2, kit=2),
    "r&b": dict(shaker=3, finger=2, brush=2, chick=2, paper=1), "pop": dict(shaker=3, kit=2, tamb=2, paper=2),
    "pop disco": dict(kit=5, tamb=2, tip=1), "pop electro": dict(kit=4, paper=2, shaker=1), "pop band": dict(kit=4, tamb=2, loose=1), "pop piano": dict(kit=2, tamb=2, shaker=2, paper=1),
    "pop acoustic": dict(shaker=4, tamb=3, brush=1), "pop tropical": dict(shaker=4, paper=2, kit=1),   # the kinds of plain pop from version 49 (rnbpop.KINDS)
    # the styles (styles.py): each keeps time its own way
    "jersey club": dict(shaker=3, kit=2, tamb=2, tip=1), "jersey drill": dict(tip=3, kit=3, paper=2), "detroit": dict(paper=3, chick=2, kit=2, tip=1), "milwaukee": dict(kit=3, paper=2, tamb=1, tip=1),
    "chicago drill": dict(kit=3, tip=3, shank=2, loose=1), "jerk": dict(paper=3, tip=2, shaker=2, finger=1), "jerk drill": dict(tip=3, paper=3, chick=1), "memphis rap": dict(loose=3, kit=3, chick=2),
    "modern west coast": dict(shaker=3, finger=2, tamb=2, chick=1),
    "crunk": dict(kit=3, shank=2, tip=1), "uk drill": dict(tip=3, paper=2, kit=2), "ny drill": dict(tip=3, paper=2, finger=1), "drift phonk": dict(kit=3, shank=2, chick=1), "brazilian phonk": dict(shaker=3, kit=2, tamb=2),
    "pluggnb": dict(paper=3, finger=2, shaker=2, tip=1), "dark plugg": dict(paper=3, tip=2, chick=2), "jazz rap": dict(brush=3, loose=2, kit=2, tip=1), "jazzhop": dict(brush=4, loose=2, shaker=1),
    "new orleans bounce": dict(shaker=2, tamb=3, kit=2), "neo soul": dict(brush=2, tip=3, shaker=2, finger=1), "trap soul": dict(paper=3, tip=3, finger=1), "new jack swing": dict(kit=3, tamb=2, shank=2),
    "synth-pop": dict(kit=3, tamb=2, shaker=2), "dance pop": dict(shaker=3, kit=2, tamb=2),
    "house": dict(kit=3, tip=2, shaker=2, tamb=1), "deep house": dict(shaker=3, tip=2, brush=1, chick=1), "tech house": dict(kit=3, paper=2, shaker=2), "afro house": dict(shaker=5, tip=1)}
#  where it plays (share of beats): rests = out for the first bars of every phrase; late = comes in halfway through a verse; hooks = verses without it;
#  trade = verses keep only the beats; thin = one phrase in two
PLACES = {"trap": dict(rests=3, late=3, thin=2, trade=2), "drill": dict(rests=3, late=3, thin=2, trade=2), "rage": dict(rests=3, late=2, thin=2),
          "_": dict(rests=3, late=2, hooks=2, thin=2, trade=2)}
PLACE_SAYS = {"rests": "rests at the start of every phrase", "late": "comes in halfway through each verse", "hooks": "only plays in the hooks", "thin": "plays every other phrase of a verse",
              "trade": "keeps only the beats in the verses"}


HIS = {"hat": ("tip", "shank", "loose", "kit", "paper"), "shaker": ("shaker",), "brush": ("brush",), "tamb": ("tamb",), "finger": ("finger",)}   # his Mixer: Timekeeper


def design(genre, seed, last=(), his=None, variety=None) -> dict:
    """This beat's timekeeper. last: the kinds the genre's last beats used, newest first (each one makes a repeat less likely)."""
    r = random.Random(f"{seed or 1}:timekeeper")
    w = dict(FOR.get(genre) or FOR["hip hop"])
    for i, k in enumerate(list(last or ())[:5]):
        if k in w:
            w[k] *= (0.05, 0.25, 0.45, 0.65, 0.8)[i]
    if genre == "afro house" and __import__("tuning").now() >= 71:            # every guide names the shaker here; what differs from beat to beat is which one (oneoff.py) and its accents (house.shaker)
        w = {"shaker": 1.0}
    if his in HIS:                                                            # he chose what keeps the time: that, in this beat's own colour
        w = {k: w.get(k, 1.0) for k in HIS[his]}
    if variety == "same":                                                     # Drum variety: Same = the kit exactly as it is
        w = {"kit": 1.0} if his in (None, "hat") else w
    kind = r.choices(list(w), list(w.values()))[0]
    lp, ln, at = SHAPE[kind]
    if variety == "wide":                                                     # Wide = further apart
        lp, ln = (lp[0] * 0.8, lp[1] * 1.15), (ln[0] * 0.75, ln[1] * 1.4)
    elif variety == "same":
        lp, ln, at = (7000, 7000.1), (0.035, 0.0351), (2.0, 2.01)
    p = PLACES.get(genre) or PLACES["_"]
    return {"kind": kind, "lp": round(r.uniform(*lp)), "len": round(r.uniform(*ln), 4), "att": round(r.uniform(*at), 2), "pitch": round(r.uniform(-2.5, 2.5), 2),
            "center": round(r.uniform(3800, 8200)), "pan": round(r.choice((-1, 1)) * r.uniform(0.05, 0.32), 2), "level_db": round(r.uniform(-2.0, 0.5), 1),
            "place": r.choices(list(p), list(p.values()))[0]}


def say(d, places=None) -> str:
    return f"{SAYS.get(d['kind'], d['kind'])} ({'dark' if d['lp'] < 5200 else 'open' if d['lp'] > 7800 else 'soft'}, {d['len'] * 1000:.0f} ms) that {(places or PLACE_SAYS)[d['place']]}"


def _lp(x, fc, times=3):
    from scipy.signal import lfilter
    for k in range(times):
        a = float(np.exp(-2 * np.pi * min(fc * (1 + 0.2 * k), 18000) / SR))
        x = lfilter([1 - a], [1, -a], x)
    return x


def _hp(x, fc):
    return x - _lp(x, fc, 1)


def _loud(x):
    """How loud a short hit feels: its energy without the lows."""
    y = _hp(np.asarray(x, float), 1500.0)
    return float(np.sqrt(np.sum(y ** 2))) + 1e-9


def sound(d, base, source=None):
    """The finished hit (mono). base = the hat this beat would have had (sets the loudness: never louder than it); source = a recording to shape."""
    base = np.asarray(base, np.float32)
    n = int(0.22 * SR)
    r = np.random.default_rng(int(d["center"]) * 7 + int(d["lp"]))
    k = d["kind"]
    if source is not None and len(source):
        pos = np.arange(0, min(len(source) - 1, int(n * 2 ** (d["pitch"] / 12)) + 1), 2 ** (d["pitch"] / 12))[:n]
        x = np.interp(pos, np.arange(len(source)), np.asarray(source, float))
    elif k == "finger":
        t = np.arange(n) / SR
        f = 900 + (d["center"] - 3800) * 0.12
        x = 0.7 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + 0.5 * np.sin(2 * np.pi * f * 1.83 * t) * np.exp(-t / 0.003) + 0.35 * _hp(r.standard_normal(n), 1200) * np.exp(-t / 0.008)
    else:                                                                     # soft noise around its own centre
        x = r.standard_normal(n)
        x = _hp(_hp(_lp(x, d["center"] * 1.5, 2), d["center"] * 0.65), d["center"] * 0.65)
    x = np.pad(np.asarray(x, float), (0, max(0, n - len(x))))[:n]
    x = _lp(x, d["lp"])
    t, a = np.arange(n) / SR, max(8, int(d["att"] / 1000 * SR))
    env = np.exp(-np.maximum(0, t - a / SR) / d["len"])
    env[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    x = x * env
    x[-400:] *= np.linspace(1, 0, 400)
    x *= _loud(base) / _loud(x) * 10 ** (d["level_db"] / 20)
    pk = float(np.abs(base).max()) * 1.15 + 1e-9                              # softer hits have less peak: never a sharper tick than before
    m = float(np.abs(x).max())
    return (x * min(1.0, pk / (m + 1e-9))).astype(np.float32)


def place(S, d) -> dict:
    """Takes the timekeeper out where it rests. Fills and rolls into a new section stay; so does what the genre is known by."""
    pf = max(1, int(round(S.bpm / S.felt)))
    bar, ph = S.bar_s, 4 * pf
    hat = lambda p: p in ("hat", "ohat")
    out = set()                                                               # bars without it
    thin = set()                                                              # bars that keep only the beats
    for name, b0, nb in S.sections:
        k = name.rstrip("0123456789")
        bars = range(b0, b0 + nb)
        if k in ("intro", "outro"):
            out |= {b for b in bars if (b - b0) < nb - pf} if k == "intro" else {b for b in bars if (b - b0) >= nb // 2}
        elif k == "bridge":
            out |= {b for b in bars if (b - b0) < nb - pf}
        elif k == "verse":
            if d["place"] == "rests":
                out |= {b for b in bars if (b - b0) % (2 * ph) < pf * 2}
            elif d["place"] == "late":
                out |= {b for b in bars if (b - b0) < nb // 2}
            elif d["place"] == "hooks":
                out |= {b for b in bars if (b - b0) % (2 * ph) < 2 * ph - pf}
            elif d["place"] == "thin":
                out |= {b for b in bars if ((b - b0) // ph) % 2 == 0 and (b - b0) % ph < ph - pf}
            elif d["place"] == "trade":
                out |= {b for b in bars if (b - b0) < ph}
                thin |= {b for b in bars if (b - b0) >= ph}
        elif k == "hook" and nb >= 2 * ph:                                    # one breath in the hook too: the turn into its second half
            out |= {b0 + nb // 2 - 1}
    keep, before = [], sum(hat(p) for _, p, _ in S.drums)
    for t, p, v in S.drums:
        b = int(t / bar + 0.02)
        if hat(p) and (b in out or (b in thin and abs(((t - b * bar) / (bar / 4)) - round((t - b * bar) / (bar / 4))) > 0.12)):
            continue
        keep.append((t, p, v))
    S.drums = keep
    n = max(1, S.n_bars)
    left = {int(t / bar + 0.02) for t, p, _ in keep if hat(p)}
    return {"hits": [before, sum(hat(p) for _, p, _ in keep)], "bars": round(len(left) / n, 2)}
