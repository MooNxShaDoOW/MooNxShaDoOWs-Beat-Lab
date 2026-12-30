"""Tuning version 51: what a beat's kick, snare and clap are made of inside.

maker_drums.py moved every setting of a drum, but each one had the same inside: one curve for the falling pitch, one way to fade, one overtone. Kicks measured
one by one came out 92% alike, in every genre. Now the inside is drawn for each beat too:

kick   bend   how the pitch falls: snap (two speeds), glide (one slow fall), zap (very high, over at once), flat (hardly at all, a foot on a real drum)
       fade   how it dies: fall, hold (stays, then stops), two (a thud and a quiet tail), pad (a pillow inside it)
       skin   the overtones of a drumhead, which are not in tune with each other      air    the breath of the drum     knock  the wood of its shell
snare  drop, over   the head's own pitch fall and overtone      wire2  how long the wires ring against the head      shell  a tone of its body
clap   palm   how hollow the hands are
in     the recording inside: one of 32 real strokes (drums.npz, CC0), its own low end taken out so it never fights the tuned one

The level, the peak, the length limit and the tuning stay where maker_drums.py and oneoff.seat put them: another sound, not a louder one."""
import os
import random

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
SINCE = 51
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples", "studio_built", "strokes", "drums.npz")
MORE = os.path.join(os.path.dirname(FILE), "drums67.npz")                     # version 67: 48 of each (CC0), chosen to be as unlike each other as real drums get
_CACHE = {}
#  a drummer's sound, a machine's, or something of both - it decides which insides fit and how much of a real stroke is heard
PLAYED = {"boom bap", "lo-fi", "jazz rap", "jazzhop", "neo soul", "pop band", "pop acoustic", "pop piano"}
MIXED = {"hip hop", "g-funk", "r&b", "pop", "new jack swing", "trap soul", "pop disco", "modern west coast", "afro house", "deep house", "phonk", "dance pop"}
#            bend (weights)                      fade                                skin        air         knock       in (share)
WAYS = {"played":  (dict(flat=5, snap=2, glide=2),        dict(pad=4, two=3, fall=2),         (.10, .75), (.05, .40), (.00, .75), (.25, .70)),
        "mixed":   (dict(flat=2, snap=3, glide=3, zap=1), dict(pad=2, two=3, fall=3, hold=1), (.00, .55), (.00, .35), (.00, .75), (.10, .60)),
        "machine": (dict(snap=3, glide=3, zap=3),         dict(fall=3, hold=3, two=2, pad=1), (.00, .30), (.00, .30), (.00, .70), (.05, .45))}
#  an 808-style or a round kick is a sine and stays one; a clipped or boxy kick is never a soft foot
ONLY = {"eight": dict(bend=("snap", "glide"), fade=("fall", "hold"), most=.12), "round": dict(bend=("glide", "flat", "snap"), fade=("fall", "two", "hold"), most=.25),
        "clip": dict(bend=("snap", "zap", "glide")), "box": dict(bend=("snap", "glide", "zap"), fade=("hold", "pad", "two")), "boom": dict(fade=("fall", "two"))}


def on() -> bool:
    import tuning
    return tuning.now() >= SINCE


def hand(genre, style=""):
    w = style or genre
    return "played" if w in PLAYED else "mixed" if w in MIXED or (not style and genre in MIXED) else "machine"


def strokes(part):
    """{name: stroke} of the real kicks or snares; empty when the file isn't there (then the kit's own recording is used)."""
    if "" not in _CACHE:
        got = {}
        for file, mark in ((FILE, ""), (MORE, "b")):                          # (the newer ones are called kick_b00 ...: an older beat finds its own)
            try:
                with np.load(file) as z:
                    got.update({k.replace("_", "_" + mark): z[k].astype(np.float32) / 32768 for k in sorted(z.files)})
            except Exception:
                pass
        _CACHE[""] = got
    return {k: v for k, v in _CACHE[""].items() if k.startswith(part + "_")}


NAMES = {"kick": tuple(f"kick_{i:02}" for i in range(16)), "snare": tuple(f"snare_{i:02}" for i in range(16))}
NAMES_67 = {p: tuple(f"{p}_b{i:02}" for i in range(48)) for p in ("kick", "snare")}


def give(out, genre, style, seed):
    """Draws the inside of this beat's kick, snare and clap (its own dice: nothing else in the beat moves)."""
    import tuning
    r = random.Random(f"{seed or 1}:{genre}:{style}:drum-body")
    much = float(tuning.get("drum.body", style, genre))
    bend, fade, skin, air, knock, share = WAYS[hand(genre, style)]
    k = out["kick"]
    lim = ONLY.get(k["name"], {})
    pick = lambda w, only: (lambda q: r.choices(list(q), list(q.values()))[0])({x: v for x, v in w.items() if not only or x in only} or {x: 1 for x in only})
    top = lambda ab: round(min(r.uniform(*ab), lim.get("most", 9)) * much, 3)
    k["body"] = {"bend": pick(bend, lim.get("bend")), "fade": pick(fade, lim.get("fade")), "skin": top(skin), "air": top(air), "knock": top(knock),
                 "knock_hz": round(float(np.exp(r.uniform(np.log(170), np.log(620))))), "air_hz": round(float(np.exp(r.uniform(np.log(500), np.log(2600))))),
                 "tap": round(float(np.exp(r.uniform(np.log(.5), np.log(1.9)))), 3), "warm": round(r.uniform(0, 6.28), 2), "odd": round(r.uniform(.1, 1.4), 2)}
    s = out["snare"]
    s["body2"] = {"drop": round(r.uniform(1, 12), 2), "fall": round(r.uniform(4, 26), 1), "over": r.choice((1.42, 1.50, 1.59, 1.72, 1.84, 2.0, 2.14)), "over_db": round(r.uniform(.15, .95), 2),
                  "ring": round(r.uniform(.22, .58), 3), "wire2": round(r.uniform(.30, .62), 3), "shell": round(r.choice((0, r.uniform(.1, .5))), 2),
                  "shell_hz": round(float(np.exp(r.uniform(np.log(380), np.log(1100))))), "lag": round(r.choice((0, 0, r.uniform(1, 5))), 1)}
    out["clap"]["palm"] = [round(float(np.exp(r.uniform(np.log(750), np.log(2300))))), round(r.uniform(1.2, 5), 1), round(r.uniform(.1, .7), 2)]
    for p in ("kick", "snare"):
        out[p]["in"] = {"name": r.choice((NAMES_67 if tuning.now() >= 67 else NAMES)[p]), "share": round(min(.85, r.uniform(*share) * float(tuning.get("drum.real", style, genre))), 3), "pitch": round(r.uniform(-3.5, 3.5), 2),
                        "peak": float(tuning.get("drum.peak", style, genre))}


#  what the ear gets of a whole drum: ten bands from the bottom up, in five moments (oneoff.ear starts at 180 Hz, above most of a kick)
EDGES = np.geomspace(38, 13000, 11)
SLICES = ((0, .012), (.012, .035), (.035, .08), (.08, .18), (.18, .35))


def ear(x):
    x = np.asarray(x, float)
    x = np.pad(x, (0, max(0, int(.36 * SR) - len(x))))
    f = np.fft.rfftfreq(16384, 1 / SR)
    out = []
    for a, b in SLICES:
        s = x[int(a * SR): int(b * SR)]
        F = np.abs(np.fft.rfft(s * np.hanning(len(s)), 16384)) ** 2 / len(s)
        out += [F[(f >= p) & (f < q)].sum() for p, q in zip(EDGES, EDGES[1:])]
    out = 10 * np.log10(np.array(out) + 1e-12)
    return [int(round(v)) for v in np.clip(out - out.max(), -45, 0)]


def whole(MD, p, d):
    """The finished drum with its real stroke, before a kit gives it its level."""
    quiet = np.zeros(int(.05 * SR))
    quiet[0] = 1.0
    return getattr(MD, p)(d, quiet)


def _band(x, lo=None, hi=None, n=2):
    if hi and hi < SR * .45:
        x = sosfilt(butter(n, hi, "lp", fs=SR, output="sos"), x)
    if lo:
        x = sosfilt(butter(n, lo, "hp", fs=SR, output="sos"), x)
    return x


def inside(d, part, low):
    """The real stroke of this drum, tuned, without its own low end. None: use the kit's."""
    q = d.get("in")
    x = strokes(part).get(q["name"]) if q else None
    if x is None:
        return None
    x = np.interp(np.arange(0, len(x) - 1, 2 ** (q["pitch"] / 12)), np.arange(len(x)), x)
    x = _band(x, low) * np.exp(-np.arange(len(x)) / SR / (.03 + 1.1 * min(d["len"], .3)))   # no longer than the drum it sits in
    x[-400:] *= np.linspace(1, 0, 400)
    return x


def kick(d):
    b, r = d["body"], np.random.default_rng(d["seed"])
    ln, fall = d["len"], d["fall"] / 1000
    n = int(min(.9, 3.2 * ln + .05) * SR)
    t = np.arange(n) / SR
    if b["bend"] == "snap":
        semi = d["drop"] * (.7 * np.exp(-t / fall) + .3 * np.exp(-t / (4 * fall)))
    elif b["bend"] == "glide":
        semi = .75 * d["drop"] * np.exp(-t / (2.2 * fall))
    elif b["bend"] == "zap":
        semi = min(48, 1.7 * d["drop"]) * np.exp(-t / (.35 * fall)) + 3 * np.exp(-t / (3 * fall))
    else:
        semi = min(5, .22 * d["drop"]) * np.exp(-t / (1.5 * fall))
    f = d["hz"] * 2 ** (semi / 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if b["fade"] == "fall":
        e = np.exp(-t / (.55 * ln))
    elif b["fade"] == "hold":
        e = 1 / (1 + (t / (.85 * ln)) ** 5)
    elif b["fade"] == "two":
        e = .72 * np.exp(-t / (.26 * ln)) + .28 * np.exp(-t / (1.0 * ln))
    else:
        e = np.exp(-(t / (.75 * ln)) ** 1.8)
    x = np.sin(ph) + d["h2"] * np.sin(2 * ph + b["warm"]) + .35 * b["odd"] * d["h2"] * np.sin(3 * ph)
    x = x * e
    for i, m in enumerate((1.59, 2.14, 2.65, 3.16)):                          # a drumhead's overtones die sooner the higher they are
        x += b["skin"] * (.8, .6, .4, .25)[i] * np.sin(m * ph + 1.3 * i) * np.exp(-t / ((.30, .20, .14, .10)[i] * ln + .006))
    if d["how"] == "tape":
        x = np.tanh((1 + d["drive"]) * x) / np.tanh(1 + d["drive"])
    elif d["how"] == "clip":
        x = .7 * np.clip((1 + d["drive"]) * x, -.9, .9) + .3 * np.tanh((1 + d["drive"]) * x)
    if b["knock"]:
        x += .8 * b["knock"] * np.sin(2 * np.pi * b["knock_hz"] * t) * np.exp(-t / .011)
    if b["air"]:
        ns = _band(r.standard_normal(n), 120, b["air_hz"])
        x += b["air"] * ns / (ns.std() + 1e-9) * .5 * np.exp(-t / (.25 * ln + .008))
    if d["click"] != "none":
        k = int(.03 * SR)
        tk, a = t[:k], b["tap"]
        ns = _band(r.standard_normal(k), 900, min(d["top"], 5500))
        x[:k] += d["ck"] * {"beater": .8 * np.sin(2 * np.pi * min(3400, 1700 * a) * tk) * np.exp(-tk / .0022) + .5 * ns * np.exp(-tk / .003),
                            "wood": np.sin(2 * np.pi * 620 * a * tk) * np.exp(-tk / .005) + .3 * ns * np.exp(-tk / .003),
                            "soft": np.sin(2 * np.pi * 300 * a * tk) * np.exp(-tk / .006),
                            "tick": np.sin(2 * np.pi * min(3600, 2600 * a) * tk) * np.exp(-tk / .0016)}[d["click"]]
    x = _band(x, 28, d["top"])
    x[:44] *= np.linspace(0, 1, 44)
    x[-800:] *= np.linspace(1, 0, 800)
    return x


def snare(d):
    b, r = d["body2"], np.random.default_rng(d["seed"])
    ln = d["len"]
    n = int(min(.6, 4 * ln + .05) * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(d["tone"] * 2 ** (b["drop"] * np.exp(-t / (b["fall"] / 1000)) / 12)) / SR
    x = .7 * d["body"] * (np.sin(ph) + b["over_db"] * np.sin(b["over"] * ph + .7)) * np.exp(-t / (b["ring"] * ln))
    if b["shell"]:
        x += .7 * d["body"] * b["shell"] * np.sin(2 * np.pi * b["shell_hz"] * t) * np.exp(-t / .012)
    w = _band(r.standard_normal(n), *d["band"])
    e = np.exp(-t / (b["wire2"] * ln))
    k = int(b["lag"] / 1000 * SR)
    if k:                                                                     # loose wires answer the head a moment later
        e[:k] *= np.linspace(.35, 1, k)
    x = np.tanh(1.4 * (x + d["wire"] * w / (np.abs(w).max() + 1e-9) * 1.6 * e))
    x[:30] *= np.linspace(0, 1, 30)
    x[-600:] *= np.linspace(1, 0, 600)
    return _band(x, 120, d["band"][1])


def palms(x, palm):
    """Cupped hands: one broad, soft peak in the noise of a clap."""
    from scipy.signal import lfilter
    f, q, much = palm
    w, p = 2 * np.pi * f / SR, np.exp(-np.pi * f / q / SR)
    y = lfilter([1 - p], [1, -2 * p * np.cos(w), p * p], x)
    return x / (x.std() + 1e-9) + much * y / (y.std() + 1e-9)
