"""24 Dec, variety 32 - every beat has its own percussion (MooNxShaDoOW: what starts at 0:07 "and continued playing sound the same in most beat ... i don't
want it to be recognized as MooNxShaDoOW's beat lab sound ... anything similar should be treated the same", "each beat should be unique as it was made
by real people").

Measured on 88 beats: two beats with the same kind of timekeeper sounded 92-97% alike, and shaker, tambourine and brush were one sound (92-95%), because
everything went through one dark filter and one short length; the hats came in on the last bar of the intro in nearly all of them. Claps, open hats and
rims were as close. Picking another kit never helped: the kits' own claps and rims are 96% the same recording.

So a beat's small drums are now MADE for it, from very different beginnings - 36 real strokes (a drummer's hi-hat hit thirteen ways, shakers, a
tambourine), or built from nothing: beads in a gourd, wood, skin, cloth, breath, the old analog circuits - played in their own room, through their own
machine. Then the studio listens: of many ideas it keeps the one that sounds least like the last forty beats.
His rules stay: quiet, soft, no clicks, no clanging."""
import os
import random

import numpy as np
from scipy.signal import butter, lfilter, sosfilt

SR = 44100
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples", "studio_built", "strokes")
N = int(.30 * SR)
#  the families, and who uses them (weights)
#  (24 Dec, 75 hats played inside six finished beats, heard by the studio's own ear: short ones with a quick start sat best in every genre; sandpaper and
#  cloth, slow starts, double strokes and a very coarse sampler made the mix worse - so the first two are gone and the others are rare or shorter)
FAMILY = {"stick": ("hat_stick", "hat_tight", "hat_shank", "hat_tightshank"), "loose": ("hat_loose", "hat_looseshank", "hat_quarter", "hat_quartershank"),
          "foot": ("hat_foot",), "wire": ("hat_brush", "hat_tightbrush", "hat_loosebrush", "hat_quarterbrush"), 
          "gourd": ("shaker_double", "shaker_high", "shaker_low", "shaker_slap"), "jingle": ("tamb_hit", "tamb_shake")}
SAYS = {"stick": "a stick on a tight hi-hat", "loose": "a loose hi-hat", "foot": "a hi-hat closed by foot", "wire": "a wire brush on the hi-hat", 
        "gourd": "a real shaker", "jingle": "a real tambourine", "beads": "beads in a gourd", "wood": "a small wood block", "skin": "fingertips on skin", "cloth": "cloth being rubbed",
        "breath": "a breath, 'ts'", "analog": "an old drum machine's hat", "hiss": "a gate on tape hiss", "sand": "sandpaper", "snap": "a soft finger snap"}
FOR = {"trap": dict(stick=3, analog=3, hiss=2, breath=1, foot=1, beads=1), "drill": dict(stick=4, analog=2, hiss=2, wood=1, foot=1), "rage": dict(analog=4, hiss=3, stick=2),
       "plugg": dict(analog=3, foot=2, breath=2, hiss=2, beads=2, snap=1), "phonk": dict(loose=3, analog=3, stick=2, beads=1), "boom bap": dict(stick=3, loose=4, wire=1, jingle=1, foot=1),
       "lo-fi": dict(wire=3, skin=2, gourd=2, foot=2, wood=1, loose=1), "hip hop": dict(stick=3, loose=3, jingle=1, gourd=2, foot=1, analog=1),
       "g-funk": dict(gourd=3, jingle=2, analog=2, loose=2, beads=2), "r&b": dict(gourd=2, snap=2, wire=2, beads=2, breath=1, skin=1, stick=2),
       "pop": dict(gourd=2, analog=2, jingle=2, stick=2, beads=1, snap=1, loose=1)}
#  version 71: house made its hats with pop's list (it is written under pop): an afro house beat got a drum machine's hat or a tambourine where its shaker belongs
FOR_71 = {"afro house": dict(gourd=5, beads=3), "deep house": dict(gourd=3, beads=2, foot=1, wire=1), "house": dict(analog=3, loose=2, jingle=1, gourd=1, stick=1),
          "tech house": dict(analog=4, hiss=2, gourd=1, beads=1)}
#  the drummer plans one thing (timekeeper.py) and plays it that way; what it is made of was drawn apart from that: a planned shaker came out as a drum machine's hat in most genres
TSS = ("stick", "analog", "hiss")                                             # hats that tick when they are too short
MADE_OF = {"tip": ("stick",), "shank": ("stick",), "loose": ("loose",), "chick": ("foot",), "kit": ("stick", "loose", "analog"), "paper": ("analog", "hiss", "breath"),
           "brush": ("wire",), "shaker": ("gourd", "beads"), "tamb": ("jingle",), "finger": ("skin", "snap")}
HIS = {"hat": ("stick", "loose", "foot", "analog"), "shaker": ("gourd", "beads"), "brush": ("wire",), "tamb": ("jingle",), "finger": ("skin", "snap")}   # his Mixer: Timekeeper
#            brightest Hz          darkest side Hz     length s          soft start ms
SHAPE = {"stick": ((4500, 12000), (400, 4500), (.014, .070), (.8, 4)), "loose": ((3800, 9500), (300, 3000), (.035, .11), (.8, 4)), "foot": ((3000, 8500), (250, 2500), (.02, .08), (1, 5)),
         "wire": ((3000, 9000), (300, 2500), (.025, .11), (2.5, 10)), "gourd": ((3500, 11000), (500, 4000), (.02, .08), (3, 13)),
         "jingle": ((4500, 9500), (900, 4000), (.025, .095), (1.5, 8)), "beads": ((3500, 11000), (600, 4000), (.022, .085), (3, 14)), "wood": ((1500, 4500), (250, 900), (.012, .06), (.8, 3)),
         "skin": ((900, 3500), (120, 500), (.015, .07), (1, 5)), "cloth": ((1800, 5500), (250, 1200), (.04, .17), (8, 26)), "breath": ((4500, 11000), (1200, 4500), (.018, .08), (1.5, 9)),
         "analog": ((5000, 11500), (1500, 6500), (.012, .075), (.8, 3)), "hiss": ((4000, 12000), (900, 6500), (.010, .07), (1, 6)), "sand": ((2500, 7500), (500, 2500), (.05, .18), (8, 28)),
         "snap": ((1800, 5000), (500, 1400), (.015, .06), (.8, 3))}
_CACHE = {}


def _strokes(name):
    """Every take of one real stroke (all of them live in one small file)."""
    if "" not in _CACHE:
        try:
            with np.load(os.path.join(DIR, "strokes.npz")) as z:
                _CACHE[""] = {k: z[k].astype(float) / 32768 for k in z.files}
        except Exception:
            _CACHE[""] = {}
    if name not in _CACHE:
        _CACHE[name] = [x for k, x in sorted(_CACHE[""].items()) if k.rsplit("_", 1)[0] == name and len(x) > 1000 and np.abs(x).max() > .05]
    return _CACHE[name]


def _filt(x, lo=None, hi=None, n=2):
    if hi and hi < SR * .45:
        x = sosfilt(butter(n, hi, "lp", fs=SR, output="sos"), x)
    if lo and lo > 20:
        x = sosfilt(butter(n, lo, "hp", fs=SR, output="sos"), x)
    return x


def _reson(x, f, q):
    w, r = 2 * np.pi * f / SR, np.exp(-np.pi * f / q / SR)
    return lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], x)


# ---------------------------------------------------------------- one idea, and one stroke of it
def idea(r, genre, kinds=None, light=0.0, own=None):
    """light 0..1: how much air this beat needs (from the real record it aims at): a dark brush alone left a drill beat without any top (24 Dec)"""
    import tuning
    w = own or FOR.get(genre) or FOR["hip hop"]
    if kinds:
        w = {k: w.get(k, 1) for k in kinds}
    least = 3500 + 4000 * light if light > .3 else 0
    w = {k: v for k, v in w.items() if SHAPE[k][0][1] > 1.15 * least} or w
    k = r.choices(list(w), list(w.values()))[0]
    hi, lo, ln, at = SHAPE[k]
    if tuning.now() >= 71 and k in TSS:                                       # five of six ticky beats (87 heard) had a hat of 14 to 21 ms: a click, not a 'tss'
        ln = (max(ln[0], .030), ln[1])
    lg = lambda a, b: float(np.exp(r.uniform(np.log(a), np.log(b))))
    d = {"kind": k, "hi": round(lg(max(hi[0], min(least, .8 * hi[1])), hi[1])), "lo": round(lg(*lo)), "len": round(lg(*ln), 4), "att": round(lg(*at), 2), "pitch": round(r.uniform(-7, 6), 2), "seed": r.randint(1, 10 ** 6),
         "form": round(lg(1200, 7500)), "q": round(r.uniform(1.2, 9), 2), "ring": round(r.choice((0, 0, .25, .5, .8)) * r.uniform(.6, 1), 2),    # a colour of its own
         "two": round(r.choice((0,) * 9 + (r.uniform(9, 26),)), 1),              # a double stroke: ms to the second one
         "tail": round(r.choice((0, 0, r.uniform(.05, .3))), 2),              # a second, longer decay
         "room": round(r.choice((0, 0, r.uniform(.08, .4))), 2), "size": round(r.uniform(6, 60), 1),   # how much of the room, how far its walls are (ms)
         "rate": r.choice((0,) * 9 + ((26000, 30000) if light > .6 else (16000, 22050, 26000))), "bits": r.choice((0, 0, 0, 7, 8, 10)),   # an old sampler
         "drive": round(r.choice((0, 0, r.uniform(.3, 1.6))), 2)}
    if k in FAMILY:
        d["name"] = r.choice(FAMILY[k])
        if not _strokes(d["name"]):                                           # the strokes aren't on this PC: the nearest thing it can build
            d["kind"] = {"gourd": "beads", "jingle": "beads", "wire": "sand"}.get(k, "analog")
    if d["lo"] > d["hi"] * .6:
        d["lo"] = round(d["hi"] * .45)
    return d


def _raw(d, take, N=N):
    k, r = d["kind"], np.random.default_rng(d["seed"] * 31 + take)
    t = np.arange(N) / SR
    j = 1 + .02 * r.standard_normal()                                         # no two strokes alike
    if k in FAMILY:
        S = _strokes(d["name"])
        a = S[take % len(S)]
        pos = np.arange(0, len(a) - 1, 2 ** (d["pitch"] / 12) * j)
        x = np.interp(pos, np.arange(len(a)), a)
        return np.pad(x, (0, max(0, N - len(x))))[:N]
    if k == "beads":                                                          # seeds hitting the wall of a gourd, fewer and softer as the hand stops
        n = 1 + int(20 + d["q"] * 34)
        at = np.sort(np.abs(r.normal(0, .5 * d["len"] + .008, n)))
        x = np.zeros(N)
        for a in at[at < .27]:
            i = int(a * SR)
            m = min(N - i, 220)
            x[i:i + m] += r.uniform(.3, 1) * r.standard_normal(m) * np.exp(-np.arange(m) / r.uniform(14, 60))
        return x + 1.5 * _reson(x, d["form"], 3 + d["q"])
    if k in ("wood", "skin", "snap"):
        f = {"wood": 420 + d["form"] * .22, "skin": 130 + d["form"] * .06, "snap": 900 + d["form"] * .18}[k] * 2 ** (d["pitch"] / 24) * j
        dec = {"wood": .008, "skin": .016, "snap": .0045}[k] * (1 + d["q"] / 9)
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / dec) + .5 * np.sin(2 * np.pi * f * (1.5 + d["ring"]) * t + 1) * np.exp(-t / (dec * .5))
        return x + (.7 if k == "snap" else .3) * _filt(r.standard_normal(N), 700, d["hi"]) * np.exp(-t / (dec * 1.2))
    if k == "analog":                                                         # six squares that don't agree, high-passed
        base = 220 + d["form"] * .05
        x = sum(np.sign(np.sin(2 * np.pi * base * m * j * t + i)) for i, m in enumerate((1, 1.342, 1.2312, 1.6532, 1.9523, 2.1523))) / 6
        return _filt(x, max(3000, d["lo"]), None, 3) + d["ring"] * .5 * _filt(r.standard_normal(N), 4000)
    x = r.standard_normal(N)
    if k == "breath":                                                         # the mouth closes behind it: its tone moves
        a, b = _reson(x, d["form"], d["q"] + 2), _reson(x, min(9500, d["form"] * 1.5), d["q"] + 2)
        m = np.clip(t / .06, 0, 1)
        return a / (a.std() + 1e-9) * (1 - m) + b / (b.std() + 1e-9) * m + .4 * x
    if k in ("cloth", "sand"):                                                # grains, not a hiss
        g = np.repeat(np.abs(r.standard_normal(N // 90 + 1)) ** (2 if k == "cloth" else 1.2), 90)[:N]
        x = x * _filt(g, None, 900)
    return x


def stroke(d, take=0, N=N):
    """One finished stroke (mono, .3 s, peak 1)."""
    x = _raw(d, take, N)
    if d["ring"]:
        y = _reson(x, d["form"], d["q"])
        x = x / (x.std() + 1e-9) + 1.4 * d["ring"] * y / (y.std() + 1e-9)
    x = _filt(x, d["lo"], d["hi"])
    x = _filt(x, None, min(12500, d["hi"] * 1.25), 1)
    t, a = np.arange(N) / SR, max(20, int(d["att"] / 1000 * SR))
    u = np.maximum(0, t - a / SR)
    e = (1 - d["tail"]) * np.exp(-u / d["len"]) + d["tail"] * np.exp(-u / (3 * d["len"]))
    e[:a] *= .5 - .5 * np.cos(np.pi * np.arange(a) / a)
    x = x * e
    if d["two"]:
        k = int(d["two"] / 1000 * SR)
        x[k:] = .55 * x[: N - k] + x[k:]
    if d["drive"]:
        x = np.tanh(x / (np.abs(x).max() + 1e-9) * (1 + 2 * d["drive"]))
    if d["rate"]:                                                             # an old sampler: fewer steps, and what folds back is rounded off
        s = max(1, int(round(SR / d["rate"])))
        x = np.repeat(x[::s], s)[:N]
        x = _filt(x, None, d["rate"] * .55)
    if d["bits"]:
        q = 2 ** (d["bits"] - 1)
        x = np.round(x / (np.abs(x).max() + 1e-9) * q) / q
        x = _filt(x, None, 10500)
    if d["room"]:
        rr = np.random.default_rng(d["seed"])
        y = np.zeros(N)
        for i in range(7):                                                    # the first walls
            k = int((d["size"] * (.35 + .4 * i) * rr.uniform(.8, 1.2)) / 1000 * SR)
            if k < N:
                y[k:] += rr.choice((-1, 1)) * .75 ** i * x[: N - k]
        x = x + d["room"] * _filt(y, 300, 5000, 1)
    x[-500:] *= np.linspace(1, 0, 500)
    k = max(30, int(.7 * a))                                                  # whatever machine it went through: it never starts with a click
    x[:k] *= .5 - .5 * np.cos(np.pi * np.arange(k) / k)
    x = _filt(x, None, 13000, 1)
    return x / (np.abs(x).max() + 1e-9)


# ---------------------------------------------------------------- what the studio hears
EDGES = np.geomspace(180, 13000, 10)
SLICES = ((0, .012), (.012, .035), (.035, .08), (.08, .2))


def ear(x):
    """A sound in 36 numbers (dB): nine bands in four moments."""
    x = np.asarray(x, float)
    x = np.pad(x, (0, max(0, int(.22 * SR) - len(x))))
    out = []
    for a, b in SLICES:
        s = x[int(a * SR): int(b * SR)]
        F = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8192)) ** 2
        f = np.fft.rfftfreq(8192, 1 / SR)
        out += [F[(f >= p) & (f < q)].sum() for p, q in zip(EDGES, EDGES[1:])]
    out = 10 * np.log10(np.array(out) + 1e-12)
    return [int(round(v)) for v in np.clip(out - out.max(), -45, 0)]


def apart(a, b):
    """How far two sounds are from each other (dB, average over what is audible)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.sqrt(np.mean((a - b) ** 2)))


def farthest(make, hear, heard, tries, r, aim=None):
    """Of many ideas the one least like anything heard lately (the newest count most). aim: and nearest to this sound (version 67)."""
    best = None
    for i in range(tries):
        d = make()
        h = hear(d)
        s = min([apart(h, x) * (1 + .012 * j) for j, x in enumerate(heard) if x and len(x) == len(h)] or [20.0])
        s = min(s, 14.0) + r.uniform(0, 1.5) - (0.0 if aim is None else .25 * __import__("drum_home").far(h, aim))                                  # far enough is far enough: the genre's own favourites keep their chance
        if best is None or s > best[0]:
            best = (s, d, h)
    return best[1], best[2]


def shape(x):
    """(when its loudest part comes, how long it rings) in ms"""
    e = np.convolve(np.abs(np.asarray(x, float)), np.ones(88) / 88, "same")[::22]   # every half millisecond
    e = e / (e.max() + 1e-9)
    top = int(np.argmax(e >= .8))
    r_ = np.nonzero(e > .1)[0]
    return top / 2, (r_[-1] - r_[0]) / 2 if len(r_) else 0.0


def design(genre, seed, heard=None, his=None, style="", tonic=0, high=0.0, homes=(), kind=None):
    """Everything small that keeps coming back in a beat. heard: {part: [what the last beats' sounds were, newest first]}"""
    import maker_drums as MD
    import tuning
    r = random.Random(f"{seed or 1}:{genre}:one-off")
    H = heard or {}
    out, ears = {}, {}
    light = min(1.0, float(high or 0) / .022)
    out["hat"], ears["hat"] = farthest(lambda: idea(r, genre, HIS.get(his) or (MADE_OF.get(kind) if tuning.now() >= 71 else None), light, FOR_71.get(style) if tuning.now() >= 71 else None), lambda d: ear(stroke(d)), H.get("hat") or [], 26, r)
    #  24 Dec (Detail Check): some closed hats rang 200 ms and more - in lo-fi, jazzhop and g-funk nearly every one of these is an open hat to a listener
    ring = float(tuning.get("hat.ring_ms", style, genre))
    if ring < 9000:
        for _ in range(16):
            if shape(stroke(out["hat"]))[1] <= ring:
                break
            q = out["hat"] = dict(out["hat"])
            q["len"], q["tail"], q["room"] = round(q["len"] * .8, 4), round(q["tail"] * .7, 2), round(q["room"] * .7, 2)
        ears["hat"] = ear(stroke(out["hat"]))
    import styles
    limit = styles.at(style, genre).get("kick_len") or .6

    def drums():
        k = MD.design(genre, r.randint(1, 10 ** 9), tonic, (), style)
        w = lambda x, lo, hi: round(float(x) * r.uniform(lo, hi), 4)
        for p in ("snare", "clap"):                                           # wider than one maker's hand
            q = k[p] = dict(k[p])
            q["rec"], q["len"] = w(q["rec"], .05, .4), w(q["len"], .5, 1.7)
            lo, hi = q["band"][0] * r.uniform(.5, 1.7), min(11000, q["band"][1] * r.uniform(.5, 1.35))
            hi = max(hi, (3300 + 3400 * light) * (1 if p == "snare" else .8))     # the air of the record it aims at
            q["band"] = [round(min(lo, .4 * hi)), round(hi)]
        k["snare"].update(tone=w(k["snare"]["tone"], .78, 1.4), body=w(k["snare"]["body"], .5, 1.7), wire=w(k["snare"]["wire"], .55, 1.25))
        k["clap"].update(hands=max(2, min(7, int(k["clap"]["hands"]) + r.randint(-1, 2))), gap=w(k["clap"]["gap"], .6, 1.7))
        #  24 Dec (MooNxShaDoOW: "double drums not realistic"): six hands 20 ms apart were six claps, and the loud one came 100 ms late. A clap is one sound: 30 ms from first to last
        q = k["clap"]
        q["hands"] = min(tuning.count(tuning.get("clap.hands", style, genre), r), q["hands"])
        q["gap"] = round(min(q["gap"], float(tuning.get("clap.spread_ms", style, genre)) / max(1, q["hands"] - 1)), 4)
        q = k["kick"] = dict(k["kick"])
        q.update(rec=w(q["rec"], .15, .6), drop=w(q["drop"], .6, 1.5), fall=w(q["fall"], .5, 1.9), h2=w(q["h2"], .3, 2.2), ck=w(q["ck"], .4, 1.6), top=min(8000, w(q["top"], .6, 1.5)),
                 len=min(limit, w(q["len"], .65, 1.45)))
        if new:
            q["len"] = round(q["len"] * float(tuning.get("kick.long", style, genre)), 4)
        if new:                                                               # the ear for whole drums likes long ones best: a snare stays as short as it was
            k["snare"]["len"] = min(k["snare"]["len"], .17, float(tuning.get("snare.most_s", style, genre)))
            k["clap"]["len"] = min(k["clap"]["len"], float(tuning.get("clap.most_s", style, genre)) * r.uniform(.7, 1) if tuning.now() >= 52 else 9)
        if q["click"] != "none":                                              # a soft kick stays soft
            q["click"] = r.choice(("beater", "wood", "soft", "tick") if q["ck"] > .15 else ("wood", "soft"))
        return k
    import drum_body as BODY
    new = BODY.on()                                                           # version 51: more ideas, and the whole drum is heard, its low end and its real stroke too
    pool = [drums() for _ in range(int(tuning.get("drum.ideas", style, genre)) if new else 12)]
    import drum_home as HOME
    if HOME.on():                                                             # version 67: drums of the genre's own family, and still new ones (drum_home.py)
        out["home"] = HOME.pick(genre, style, seed, homes)
    for p in ("kick", "snare", "clap"):
        it = iter(pool)
        aim = HOME.aim(p, genre, style, out["home"].get(p)) if out.get("home") else None
        out[p], ears[p] = farthest(lambda: next(it)[p], lambda d, p=p: BODY.ear(BODY.whole(MD, p, d)) if new else ear(base_sound(MD, p, d)), H.get(p) or [], len(pool), r, aim)
    out["ohat"], ears["ohat"] = farthest(lambda: open_idea(r, genre, light), lambda d: ear(open_hat(d)), H.get("ohat") or [], 12, r)
    out["rim"], ears["rim"] = farthest(lambda: idea(r, genre, ("wood", "skin", "snap")), lambda d: ear(stroke(d)), H.get("rim") or [], 12, r)
    out["perc"] = {"pitch": round(r.uniform(-5, 5), 2), "hi": round(np.exp(r.uniform(np.log(2500), np.log(9000)))), "len": round(r.uniform(.05, .35), 3)}
    out["crash"] = {"pitch": round(r.uniform(-4, 4), 2), "hi": round(np.exp(r.uniform(np.log(4500), np.log(11000)))), "len": round(r.uniform(.5, 1.8), 2)}
    out["dust"] = {"at": round(r.random(), 4), "pitch": round(r.uniform(-5, 5), 2), "hi": round(np.exp(r.uniform(np.log(2800), np.log(9000)))), "lo": round(r.uniform(60, 700)),
                   "crackle": round(r.uniform(.35, 1.3), 2), "hiss": round(r.uniform(.2, 1.4), 2)}
    out["sub"] = {"hz": round(r.uniform(30, 48), 1), "from": round(r.uniform(45, 130)), "fall": round(r.uniform(1.4, 4.5), 2), "len": round(r.uniform(2.6, 8.5), 2)}
    out["room"] = round(r.uniform(.25, 1.7), 2)
    out["heard"] = ears
    return out


def base_sound(MD, p, d):
    """The made drum without a kit inside it."""
    n = int(.05 * SR)
    quiet = np.zeros(n)
    quiet[0] = 1.0
    return getattr(MD, p)(dict(d, rec=0.0), quiet)


def open_idea(r, genre, light=0.0):
    d = idea(r, genre, [k for k in ("loose", "analog", "wire", "hiss", "jingle") if k in FOR.get(genre, {}) or k in ("loose", "analog")], light)
    d["len"] = round(r.uniform(.07, .30), 3)
    d["att"] = round(r.uniform(1.5, 9), 2)
    d["two"] = 0
    d["hi"] = min(d["hi"], 9000)
    return d


def open_hat(d, take=0):
    return stroke(d, take, int(.7 * SR))


def _loud(x):
    y = _filt(np.asarray(x, float), 1000.0, None, 1)
    return float(np.sqrt(np.sum(y ** 2))) + 1e-9


def _air(x):
    y = _filt(np.asarray(x, float), 5000.0, None, 2)
    return float(np.sqrt(np.sum(y ** 2))) + 1e-9


def tame(x, real, up_db=0.5):
    """24 Dec, variety 33: the claps made here had 5.6-6.8 dB more above 5 kHz than the kits' real ones (a pop beat ticked with them on every backbeat). Only that
    fizz comes down, to `up_db` over the recording; the hands and the body stay."""
    y, real = np.asarray(x, float), np.asarray(real, float)
    real = real.mean(axis=1) if real.ndim > 1 else real
    most = _air(real) * 10 ** (up_db / 20)
    for _ in range(6):
        a = _air(y)
        if a <= most * 1.03:
            break
        y = y - (1 - max(.3, most / a)) * _filt(y, 4000.0, None, 1)
    return y.astype(np.float32)


#  how far a made drum may stand over the recording it is built on (dB), band by band
BANDS = ((110, 250), (250, 1000), (1000, 2500), (2500, 5000))
SEAT = {"kick": (5, 4, 4, 4), "snare": (4, 3, 3, 3), "clap": (3, 3, 3, 3)}


def _in_bands(x):
    F, f = np.abs(np.fft.rfft(x, max(32768, len(x)))) ** 2 * (32768 / max(32768, len(x))), np.fft.rfftfreq(max(32768, len(x)), 1 / SR)
    return [10 * np.log10(F[(f >= a) & (f < b)].sum() + 1e-12) for a, b in ((30, 110), *BANDS)]


def seat(x, real, part):
    """Version 42. Every beat's drums are drawn as far from the last beats' as possible and were matched to the recording by their overall level alone. A snare tuned
    high with a loud shell came out up to 14 dB over a real one between 250 and 1000 Hz, a kick up to 16: it shouted over the whole beat (312 of each, all genres).
    A made drum keeps its colour and its pitch, but no band stands further over the real one than a player could make it. It is only ever turned down."""
    y = np.asarray(x, float)
    r = np.asarray(real, float)
    r = r.mean(axis=1) if r.ndim > 1 else r
    if part not in SEAT or y.ndim > 1 or len(y) < 64 or not np.abs(r).max() > 0:
        return x
    kit = _in_bands(r)
    top = max(kit)
    most = [max(k + c, top - 16) for k, c in zip(kit[1:], SEAT[part])]        # (a band the recording hardly has may still be heard a little)
    n = max(32768, 2 * len(y))
    f = np.log2(np.maximum(np.fft.rfftfreq(n, 1 / SR), 20.0))
    at = [np.log2((a * b) ** .5) for a, b in BANDS]
    cut = np.zeros(len(BANDS))
    for _ in range(8):
        over = np.array(_in_bands(y)[1:]) - most
        if over.max() < .3:
            break
        step = -np.clip(over, 0, 12)
        cut += step
        gain = 10 ** (np.interp(f, [at[0] - 1, *at, at[-1] + 1.2], [0, *step, 0]) / 20)
        y = np.fft.irfft(np.fft.rfft(y, n) * gain, n)[: len(y)]
    if cut.min() > -.3:
        return x
    y[:20] *= np.linspace(0, 1, 20)
    y[-min(300, len(y)):] *= np.linspace(1, 0, min(300, len(y)))
    return y.astype(np.float32)


def takes(d, base, n=6, level_db=0.0, maker=stroke):
    """n strokes by the same hand, as loud as `base` felt and never a taller spike: [mono float32]"""
    import tuning
    whole = tuning.now() >= 42                                                # matched above 1 kHz only, a tap on skin (nearly all of it below) came out up to 10 dB too loud
    base = np.asarray(base, np.float32)
    full = lambda y: float(np.sqrt(np.sum(_filt(np.asarray(y, float), 120.0) ** 2))) + 1e-9
    out, r = [], np.random.default_rng(d["seed"] + 5)
    for i in range(n):
        x = maker(d, i)
        x = x * min(_loud(base) / _loud(x), 1.25 * _air(base) / _air(x)) * 10 ** ((level_db + r.uniform(-1.2, .6)) / 20)
        if whole:
            x = x * min(1.0, 1.15 * 10 ** (level_db / 20) * full(base) / full(x))
        pk = float(np.abs(base).max()) * 1.15 + 1e-9
        out.append((x * min(1.0, pk / (float(np.abs(x).max()) + 1e-9))).astype(np.float32))
    return out


def recolour(x, d):
    """A recording that would come back the same (crash, hand drums): another size, another light, another length."""
    x = np.asarray(x, float)
    mono = x.ndim == 1
    x = x[:, None] if mono else x
    pos = np.arange(0, len(x) - 1, 2 ** (d["pitch"] / 12))
    y = np.stack([_filt(np.interp(pos, np.arange(len(x)), x[:, c]), None, d["hi"], 1) for c in range(x.shape[1])], 1)
    y *= np.exp(-np.arange(len(y)) / SR / d["len"])[:, None]
    k = min(len(y), 400)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    y *= min(1.6, float(np.sqrt((x ** 2).sum()) / (np.sqrt((y ** 2).sum()) + 1e-9)))
    pk = float(np.abs(x).max())
    y *= min(1.0, 1.1 * pk / (float(np.abs(y).max()) + 1e-9))
    return (y[:, 0] if mono else y).astype(np.float32)


def dust(loop, d, crackle=True):
    """Another record, another needle: the same loop from another place, at another speed, in another light."""
    y = np.roll(np.asarray(loop, float), int(d["at"] * len(loop)), axis=0)
    pos = np.linspace(0, len(y) - 1, int(len(y) / 2 ** (d["pitch"] / 12)))
    y = np.stack([_filt(np.interp(pos, np.arange(len(y)), y[:, c]), d["lo"], d["hi"], 1) for c in range(y.shape[1])], 1)
    return (y * d["crackle" if crackle else "hiss"]).astype(np.float32)


# ---------------------------------------------------------------- when the kit comes in
COMES = {"last": 2, "one": 3, "half": 2, "late": 1.5, "beat": 2, "pickup": 2, "top": 1}
ENTERS = {"last": "the hats lead into the verse", "one": "the whole kit lands on the first beat of the verse", "half": "the hats come in halfway through the intro",
          "late": "the hats wait until the verse is under way", "beat": "the kick and snare start before the hats", "pickup": "a pickup on the drums opens the verse", "top": "the hats are there from the first bar"}


def enter(S, seed, last=()):
    """The hats came in on the last bar of the intro in nearly every beat. Now each beat opens its own way (works on the finished notes)."""
    if len(S.sections) < 2 or not S.sections[0][0].startswith("intro") or not S.sections[1][0].startswith("verse"):
        return None
    r = random.Random(f"{seed or 1}:{S.genre}:enter")
    w = {k: v for k, v in COMES.items() if k not in list(last)[:3]}
    way = r.choices(list(w), list(w.values()))[0]
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    end, a0, nb = S.sections[1][1] * T, S.sections[0][1] * T, S.sections[0][2]
    v1 = end + S.sections[1][2] * T
    small = ("hat", "ohat", "rim", "perc")
    e = .03
    hats = [d for d in S.drums if end - e <= d[0] < v1 - e and d[1] in ("hat",)]
    bar = lambda k: [d for d in hats if end + k * T - e <= d[0] < end + (k + 1) * T - e]
    src = next((k for k in range(S.sections[1][2]) if len(bar(k)) >= 2 and len(bar(k + 1)) >= 2), None)   # two bars of its own line
    intro = lambda t: a0 - e <= t < end - e
    if way in ("half", "top") and src is None:
        way = "one"
    if way == "one":
        S.drums = [d for d in S.drums if not intro(d[0])]
    elif way in ("half", "top"):
        S.drums = [d for d in S.drums if not (intro(d[0]) and d[1] in small)]
        first = a0 if way == "top" else end - max(pf, nb // 2) * T
        n = int(round((end - first) / T))
        new = [(d[0] - end - (src + k % 2) * T + first + k * T, d[1], round(d[2] * (.55 + .35 * k / max(1, n)), 3)) for k in range(n) for d in bar(src + k % 2)]
        S.drums += [d for d in new if d[0] >= 0]
    elif way == "late":
        four = min(4 * pf, S.sections[1][2] // 2) * T
        S.drums = [d for d in S.drums if not (intro(d[0]) or end - e <= d[0] < end + four - e and d[1] in ("hat", "ohat"))]
    elif way == "beat":
        S.drums = [d for d in S.drums if not intro(d[0])]
        k0 = [d for d in S.drums if end - e <= d[0] < end + pf * T - e and d[1] in ("kick", "snare", "clap")]
        S.drums += [(d[0] - pf * T, d[1], round(d[2] * .85, 3)) for d in k0 if d[0] - pf * T >= 0]
    elif way == "pickup":
        S.drums = [d for d in S.drums if not intro(d[0])]
        b = 60.0 / S.felt / 4                                                 # the last beat you count: a few soft hits up to the one
        S.drums += [(end - b * q, p, v) for q, p, v in r.choice((((3, "snare", .3), (2, "snare", .42), (1, "snare", .6)), ((4, "kick", .7), (2, "snare", .5), (1, "snare", .6)),
                                                                 ((3, "kick", .6), (1.5, "kick", .7)), ((4, "snare", .55), (1, "kick", .6)))) if end - b * q >= 0]
    S.drums.sort(key=lambda d: d[0])
    S.design["enters"] = way
    return way


def say(d, S=None):
    h = d["hat"]
    rm = "dry" if not h["room"] else "in a small room" if h["size"] < 25 else "in a bigger room"
    t = f"made for this beat only: {SAYS[h['kind']]} ({'dark' if h['hi'] < 4800 else 'bright' if h['hi'] > 8000 else 'soft'}, {h['len'] * 1000:.0f} ms, {rm}{', through an old sampler' if h['rate'] or h['bits'] else ''})"
    w = (getattr(S, "design", None) or {}).get("enters")
    return t + (f"; {ENTERS[w]}" if w else "")
