"""The drum maker (23 Dec, MooNxShaDoOW: "our drums, kicks should fit each genre and sub genre in the way they sound and be made for each beat").

Every beat used to borrow a kick, snare and clap from one of twelve kits and bend it a little. Now each beat BUILDS them, the way maker_808.py builds
its 808: a kind that suits the genre (or the style, styles.py), every setting moved around its middle, and never the kind the last beats had. The kit's
own recording stays inside as the real part of the sound - most of it in boom bap or lo-fi, a little of it in trap.
His own drums, a kit he picks in the Mixer and 'Drum variety: same' still win.

kick: lo, hi      where it settles (Hz)            drop     how far above it starts (semitones)      fall   how fast it falls (ms)
      len         seconds until it has faded       h2       warmth (what a phone hears)             drive, how   none / tape / clip
      click, ck   the attack and its level         top      its brightest frequency (Hz)            rec    share of the recorded kick
snare: tone (Hz), body, wire (its noise), band (lowest, highest Hz of the noise), len, rec      clap: hands, gap (ms), band, len, rec"""
import random

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
KICK = {
    "tight":  dict(lo=50, hi=62, drop=26, fall=14, len=.13, h2=.10, drive=.5, how="tape", click="beater", ck=.22, top=6000, rec=.25),
    "punch":  dict(lo=48, hi=60, drop=30, fall=20, len=.18, h2=.14, drive=.9, how="tape", click="beater", ck=.28, top=7000, rec=.25),
    "knock":  dict(lo=55, hi=70, drop=22, fall=24, len=.12, h2=.30, drive=1.6, how="tape", click="wood", ck=.30, top=5000, rec=.30),
    "deep":   dict(lo=40, hi=50, drop=24, fall=26, len=.26, h2=.08, drive=.3, how="tape", click="soft", ck=.12, top=3500, rec=.20),
    "boom":   dict(lo=41, hi=50, drop=20, fall=34, len=.42, h2=.12, drive=.6, how="tape", click="soft", ck=.16, top=4500, rec=.15),
    "clip":   dict(lo=48, hi=58, drop=28, fall=18, len=.20, h2=.18, drive=3.5, how="clip", click="beater", ck=.25, top=6500, rec=.20),
    "round":  dict(lo=44, hi=54, drop=16, fall=22, len=.20, h2=.06, drive=.1, how="none", click="soft", ck=.10, top=3000, rec=.25),
    "soft":   dict(lo=48, hi=60, drop=13, fall=20, len=.16, h2=.10, drive=.3, how="tape", click="none", ck=.0, top=2200, rec=.55),
    "dusty":  dict(lo=56, hi=74, drop=12, fall=18, len=.14, h2=.22, drive=1.4, how="tape", click="wood", ck=.14, top=3800, rec=.65),
    "thump":  dict(lo=60, hi=78, drop=10, fall=24, len=.17, h2=.18, drive=.8, how="tape", click="soft", ck=.16, top=4200, rec=.60),
    "box":    dict(lo=52, hi=64, drop=18, fall=30, len=.15, h2=.26, drive=2.0, how="clip", click="wood", ck=.20, top=3200, rec=.35),
    "clean":  dict(lo=48, hi=58, drop=28, fall=16, len=.19, h2=.10, drive=.4, how="tape", click="tick", ck=.16, top=8000, rec=.30),
    "eight":  dict(lo=46, hi=56, drop=9, fall=12, len=.34, h2=.05, drive=.2, how="tape", click="soft", ck=.14, top=3000, rec=.10),
}
SNARE = {
    "crack":  dict(tone=205, body=.55, wire=.8, band=(1100, 8500), len=.13, rec=.55),
    "tight":  dict(tone=235, body=.45, wire=.7, band=(1500, 9000), len=.08, rec=.55),
    "fat":    dict(tone=170, body=.80, wire=.7, band=(700, 7000), len=.17, rec=.55),
    "dry":    dict(tone=215, body=.65, wire=.5, band=(900, 6500), len=.09, rec=.65),
    "dusty":  dict(tone=185, body=.60, wire=.6, band=(700, 5200), len=.14, rec=.75),
    "bright": dict(tone=220, body=.40, wire=.9, band=(1800, 9500), len=.12, rec=.50),
    "soft":   dict(tone=190, body=.50, wire=.5, band=(700, 5000), len=.12, rec=.75),
    "high":   dict(tone=330, body=.55, wire=.6, band=(1600, 8500), len=.07, rec=.45),
    "noise":  dict(tone=190, body=.30, wire=1.0, band=(900, 8000), len=.16, rec=.40),
}
CLAP = {
    "snap":   dict(hands=2, gap=7, band=(900, 4800), len=.07, rec=.45),
    "crowd":  dict(hands=5, gap=11, band=(700, 4300), len=.16, rec=.45),
    "eight":  dict(hands=4, gap=10, band=(850, 3500), len=.12, rec=.40),
    "tight":  dict(hands=3, gap=8, band=(850, 5000), len=.08, rec=.50),
    "wide":   dict(hands=4, gap=13, band=(650, 4600), len=.20, rec=.45),
    "dusty":  dict(hands=3, gap=12, band=(650, 3700), len=.12, rec=.70),
}
SAYS = {"tight": "tight", "punch": "punchy", "knock": "knocking", "deep": "deep", "boom": "booming", "clip": "clipped and hard", "round": "round", "soft": "soft",
        "dusty": "dusty", "thump": "thumping", "box": "boxy", "clean": "clean", "eight": "808-style", "crack": "cracking", "fat": "fat", "dry": "dry", "bright": "bright",
        "high": "pitched up", "noise": "noisy", "snap": "snappy", "crowd": "crowd", "wide": "wide"}
# what each genre and style is made of: (kicks, snares, claps)
FOR = {
    "trap":      (("tight", "punch", "clean", "knock", "clip", "deep"), ("crack", "tight", "bright", "noise"), ("tight", "eight", "snap", "wide")),
    "drill":     (("tight", "knock", "deep", "punch", "clip"), ("tight", "dry", "crack", "high"), ("tight", "snap", "eight")),
    "phonk":     (("clip", "box", "knock", "punch"), ("noise", "fat", "crack"), ("eight", "crowd", "wide")),
    "rage":      (("clip", "punch", "tight", "box"), ("bright", "crack", "noise"), ("tight", "wide", "eight")),
    "plugg":     (("round", "eight", "deep", "tight"), ("tight", "dry", "soft", "high"), ("snap", "eight", "tight")),
    "g-funk":    (("punch", "deep", "thump", "round"), ("fat", "crack", "dry"), ("crowd", "eight", "wide")),
    "boom bap":  (("dusty", "thump", "knock", "box"), ("dusty", "fat", "crack", "dry"), ("dusty", "crowd")),
    "lo-fi":     (("soft", "dusty", "thump"), ("soft", "dusty", "dry"), ("dusty", "snap")),
    "hip hop":   (("punch", "dusty", "knock", "thump", "deep"), ("crack", "fat", "dry", "dusty"), ("crowd", "tight", "dusty")),
    "r&b":       (("round", "soft", "deep", "eight"), ("soft", "dry", "tight"), ("snap", "wide", "eight")),
    "pop":       (("clean", "punch", "tight", "round"), ("bright", "crack", "fat"), ("wide", "crowd", "tight")),
    #  the kinds of plain pop from version 49 (rnbpop.KINDS)
    "pop disco":    (("clean", "punch", "tight"), ("bright", "crack", "tight"), ("crowd", "wide", "tight")),
    "pop electro":  (("punch", "clean", "clip"), ("bright", "crack", "noise"), ("wide", "crowd", "tight")),
    "pop band":     (("punch", "clean", "knock"), ("crack", "bright", "fat"), ("crowd", "wide", "tight")),
    "pop piano":    (("round", "clean", "deep"), ("fat", "crack", "bright"), ("wide", "crowd")),
    "pop acoustic": (("round", "thump", "clean"), ("tight", "crack", "dry"), ("crowd", "tight", "snap")),
    "pop tropical": (("round", "punch", "clean"), ("tight", "bright", "high"), ("snap", "tight", "eight")),
    # the styles (styles.py)
    "jersey club":  (("eight", "clip", "clean", "punch"), ("tight", "high"), ("tight", "snap", "eight")),
    "jersey drill": (("clip", "punch", "knock"), ("tight", "crack"), ("tight", "eight")),
    "detroit":      (("tight", "knock", "clean"), ("high", "tight", "dry"), ("snap", "tight")),
    "milwaukee":    (("boom", "eight", "clip"), ("tight", "high"), ("crowd", "tight", "eight")),
    "chicago drill": (("punch", "boom", "deep"), ("crack", "noise", "fat"), ("wide", "eight")),
    "jerk":         (("tight", "clean", "knock"), ("high", "tight", "bright"), ("snap", "tight")),
    "jerk drill":   (("tight", "knock", "clip"), ("high", "tight", "dry"), ("snap", "tight")),
    "memphis rap":  (("eight", "box", "boom"), ("noise", "fat", "tight"), ("eight", "dusty")),
    "modern west coast": (("eight", "deep", "punch"), ("tight", "dry"), ("crowd", "snap", "eight")),
    "crunk":        (("eight", "boom", "punch"), ("tight", "fat", "noise"), ("eight", "crowd", "snap")),
    "uk drill":     (("tight", "knock", "deep", "punch"), ("dry", "crack", "tight"), ("snap", "tight")),
    "ny drill":     (("punch", "clip", "tight", "knock"), ("tight", "crack", "high"), ("tight", "eight")),
    "drift phonk":  (("clip", "punch", "box"), ("noise", "crack", "tight"), ("eight", "crowd", "tight")),
    "brazilian phonk": (("clip", "knock", "box"), ("tight", "high", "noise"), ("snap", "tight", "crowd")),
    "pluggnb":      (("round", "eight", "deep"), ("tight", "dry", "soft"), ("snap", "eight")),
    "dark plugg":   (("deep", "tight", "clip", "eight"), ("tight", "high", "noise"), ("snap", "tight")),
    "jazz rap":     (("dusty", "thump", "soft"), ("dusty", "dry", "soft"), ("dusty", "snap")),
    "jazzhop":      (("soft", "dusty", "thump"), ("soft", "dry", "dusty"), ("dusty", "snap")),
    "new orleans bounce": (("punch", "eight", "knock", "clip"), ("tight", "crack", "high"), ("snap", "crowd", "eight")),
    "neo soul":     (("round", "soft", "thump"), ("dry", "soft", "dusty"), ("snap", "dusty")),
    "trap soul":    (("deep", "round", "tight"), ("tight", "dry", "soft"), ("snap", "wide", "eight")),
    "new jack swing": (("punch", "knock", "clean"), ("crack", "fat", "bright"), ("wide", "crowd", "tight")),
    "synth-pop":    (("punch", "clean", "tight"), ("fat", "bright", "noise"), ("wide", "crowd")),
    "dance pop":    (("clean", "punch", "tight"), ("bright", "crack"), ("wide", "tight", "crowd")),
    "house":        (("punch", "clean", "knock"), ("crack", "bright", "tight"), ("wide", "crowd", "eight")),
    "deep house":   (("round", "deep", "thump"), ("soft", "dry", "tight"), ("snap", "eight", "dusty")),
    "tech house":   (("punch", "clip", "tight"), ("tight", "crack"), ("tight", "snap", "wide")),
    "afro house":   (("deep", "round", "punch"), ("dry", "tight", "soft"), ("snap", "tight", "eight")),
}
#  the open hat: how long it rings (s) and how bright it is (Hz) - always soft on top
OPEN = {"trap": ((.07, .20), (5200, 8500)), "drill": ((.06, .16), (4800, 7500)), "phonk": ((.12, .30), (4500, 7500)), "rage": ((.08, .20), (5500, 9000)), "plugg": ((.06, .18), (5000, 8000)),
        "g-funk": ((.12, .28), (4800, 7500)), "boom bap": ((.14, .34), (4000, 6500)), "lo-fi": ((.12, .30), (3200, 5200)), "hip hop": ((.12, .30), (4300, 7000)), "r&b": ((.10, .24), (4200, 6800)),
        "pop": ((.10, .26), (5500, 9000)), "jersey club": ((.08, .18), (5200, 8000)), "detroit": ((.05, .12), (4500, 7000)), "memphis rap": ((.14, .30), (3600, 5800)), "jerk": ((.05, .14), (5000, 8000)),
        "house": ((.10, .20), (5000, 8000)), "deep house": ((.07, .14), (4200, 6500)), "tech house": ((.07, .15), (5000, 8000)), "afro house": ((.06, .13), (4200, 6800))}
SPREAD = {"drop": .3, "fall": .3, "len": .25, "h2": .4, "drive": .35, "ck": .4, "top": .25, "rec": .2, "tone": .12, "body": .25, "wire": .25, "gap": .25}


def design(genre, seed, tonic=0, last=(), style="") -> dict:
    """This beat's kick, snare and clap. last: the 'drumkit' of the genre's last beats."""
    r = random.Random(f"{seed or 1}:drum-maker")
    pools = FOR.get(style) or FOR.get(genre) or FOR["hip hop"]
    import tuning
    if genre == "g-funk" and not style and tuning.now() >= 40:                # 25 Dec, 90s West Coast: a low thump with a snap on top, a fat snare under a clap (two producers' breakdowns)
        pools = (("punch", "thump", "deep", "knock"), ("fat", "crack"), ("crowd", "eight", "wide"))
        if tuning.now() >= 52:                                                # a tight, crisp snare with a crisp clap, never a big hall of hands: long ones sang "daah" behind every kick
            pools = (pools[0], ("crack", "tight", "dry", "fat"), ("tight", "eight", "snap", "dusty"))
    out = {}
    for part, kinds, pool in (("kick", KICK, pools[0]), ("snare", SNARE, pools[1]), ("clap", CLAP, pools[2])):
        used = [((x or {}).get(part) or {}).get("name") for x in list(last)[: max(1, len(pool) - 1)]]
        name = r.choice([k for k in pool if k not in used] or list(pool))
        d = {k: (round(v * r.uniform(1 - SPREAD[k], 1 + SPREAD[k]), 4) if k in SPREAD else v) for k, v in kinds[name].items()}
        if part == "kick":                                                    # tuned to the beat: its root or its fifth, where this kind sits
            near = [440.0 * 2 ** ((m - 69) / 12) for m in range(24, 44) if m % 12 in (tonic % 12, (tonic + 7) % 12)]
            mid = r.uniform(d["lo"], d["hi"])
            f = min(near, key=lambda x: abs(np.log(x / mid)))
            d["hz"] = round(f if d["lo"] * .94 <= f <= d["hi"] * 1.06 else mid, 2)
        else:
            d["band"] = [round(x * r.uniform(.85, 1.15)) for x in d["band"]]
        d["rec"] = min(.85, d["rec"])
        d["name"], d["seed"] = name, r.randint(1, 10 ** 6)
        out[part] = d
    if True:                                                                  # a line of many kicks needs a short one: a half-second boom five times a bar was mud (23 Dec)
        import styles
        out["kick"]["len"] = min(out["kick"]["len"], styles.at(style, genre).get("kick_len") or 9)
    ln, lp = OPEN.get(style) or OPEN.get(genre) or OPEN["hip hop"]
    out["ohat"] = {"len": round(r.uniform(*ln), 3), "lp": round(r.uniform(*lp)), "pitch": round(r.uniform(-3, 2), 2), "att": round(r.uniform(.5, 3), 2)}
    import drum_body as BODY
    if BODY.on():                                                             # version 51: an inside of its own as well (drum_body.py)
        BODY.give(out, genre, style, seed)
    return out


def _band(x, lo=None, hi=None, n=2):
    if hi and hi < SR * .45:
        x = sosfilt(butter(n, hi, "lp", fs=SR, output="sos"), x)
    if lo:
        x = sosfilt(butter(n, lo, "hp", fs=SR, output="sos"), x)
    return x


def _rms(x, s=.15):
    x = x[: int(s * SR)]
    return float(np.sqrt(np.mean(x ** 2))) + 1e-9


def _with(made, real, share, inside=None, peak=1.15):
    """The recorded drum inside the made one, both starting together, at the level the recorded one had. inside: another recording than the kit's (version 51)"""
    real = np.asarray(real, np.float32)
    if real.ndim > 1:
        real = real.mean(axis=1)
    k = int(np.argmax(np.abs(real) > .1 * (np.abs(real).max() + 1e-9)))
    a = real[max(0, k - 30):] if inside is None else inside
    n = max(len(a), len(made))
    y = np.zeros(n)
    y[: len(made)] += (1 - share) * made / _rms(made)
    y[: len(a)] += share * a / _rms(a)
    y *= _rms(real) / _rms(y)
    pk, top = float(np.abs(y).max()), float(np.abs(real).max())
    most = 1.15 if inside is None else peak                                    # (a real stroke's attack made kicks 3 dB taller at the same loudness)
    if pk > most * top:                                                       # never a taller spike than the drum it replaces
        for _ in range(1 if inside is None else 3):                           # (as loud as before under the lower ceiling)
            y = np.tanh(y * (1 if inside is None else _rms(real) / _rms(y)) / (most * top)) * most * top
    return y.astype(np.float32)


def _share(d, part, low):
    """(how much of a real stroke, which one) - a drum from before version 51, or one asked for without a recording (rec 0), keeps the kit's."""
    if not d.get("in") or not d["rec"] or not d["in"]["share"]:
        return d["rec"], None
    import drum_body as BODY
    x = BODY.inside(d, part, low)
    return (d["rec"], None) if x is None else (max(d["in"]["share"], d["rec"]), x, d["in"]["peak"])


def kick(d, real):
    if d.get("body") and isinstance(d["body"], dict):
        import drum_body as BODY
        return _with(BODY.kick(d), real, *_share(d, "kick", 1.7 * d["hz"]))
    r = np.random.default_rng(d["seed"])
    n = int(min(.9, 3.2 * d["len"] + .05) * SR)
    t = np.arange(n) / SR
    semi = d["drop"] * (.7 * np.exp(-t / (d["fall"] / 1000)) + .3 * np.exp(-t / (d["fall"] / 250)))
    ph = 2 * np.pi * np.cumsum(d["hz"] * 2 ** (semi / 12)) / SR
    x = (np.sin(ph) + d["h2"] * np.sin(2 * ph + .4) + .35 * d["h2"] * np.sin(3 * ph)) * np.exp(-t / (.55 * d["len"]))
    if d["how"] == "tape":
        x = np.tanh((1 + d["drive"]) * x) / np.tanh(1 + d["drive"])
    elif d["how"] == "clip":
        x = .7 * np.clip((1 + d["drive"]) * x, -.9, .9) + .3 * np.tanh((1 + d["drive"]) * x)
    if d["click"] != "none":
        k = int(.03 * SR)
        tk = t[:k]
        ns = _band(r.standard_normal(k), 900, min(d["top"], 5500))
        x[:k] += d["ck"] * {"beater": .8 * np.sin(2 * np.pi * 1700 * tk) * np.exp(-tk / .0022) + .5 * ns * np.exp(-tk / .003),
                            "wood": np.sin(2 * np.pi * 620 * tk) * np.exp(-tk / .005) + .3 * ns * np.exp(-tk / .003),
                            "soft": np.sin(2 * np.pi * 300 * tk) * np.exp(-tk / .006),
                            "tick": np.sin(2 * np.pi * 2600 * tk) * np.exp(-tk / .0016)}[d["click"]]
    x = _band(x, 28, d["top"])
    x[:44] *= np.linspace(0, 1, 44)
    x[-800:] *= np.linspace(1, 0, 800)
    return _with(x, real, d["rec"])


def snare(d, real):
    if d.get("body2"):
        import drum_body as BODY
        return _with(BODY.snare(d), real, *_share(d, "snare", 240))
    r = np.random.default_rng(d["seed"])
    n = int(min(.6, 4 * d["len"] + .05) * SR)
    t = np.arange(n) / SR
    f = d["tone"] * 2 ** (5 * np.exp(-t / .008) / 12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = d["body"] * (np.sin(ph) + .5 * np.sin(1.59 * ph)) * np.exp(-t / (.45 * d["len"]))
    w = _band(r.standard_normal(n), *d["band"])
    x = x + d["wire"] * w / (np.abs(w).max() + 1e-9) * 1.6 * np.exp(-t / (.55 * d["len"]))
    x = np.tanh(1.4 * x)
    x[:30] *= np.linspace(0, 1, 30)
    x[-600:] *= np.linspace(1, 0, 600)
    return _with(_band(x, 120, d["band"][1]), real, d["rec"])


def clap(d, real):
    r = np.random.default_rng(d["seed"])
    n = int(min(.7, 4 * d["len"] + .08) * SR)
    t = np.arange(n) / SR
    e = np.zeros(n)
    at = 0.0
    for i in range(int(d["hands"])):                                          # hands never meet at the same moment
        k = int(at * SR)
        last = i == int(d["hands"]) - 1
        e[k:] += (1.0 if last else r.uniform(.55, .9)) * np.exp(-(t[: n - k]) / (.5 * d["len"] if last else .0035))
        at += d["gap"] / 1000 * r.uniform(.7, 1.3)
    x = _band(r.standard_normal(n), *d["band"])
    if d.get("palm"):
        import drum_body as BODY
        x = BODY.palms(x, d["palm"])
    x = np.tanh(1.5 * x / (np.abs(x).max() + 1e-9) * 2.2 * e)
    x[:20] *= np.linspace(0, 1, 20)
    x[-600:] *= np.linspace(1, 0, 600)
    return _with(x, real, d["rec"])


def ohat(d, real):
    """The kit's own open hat, tuned, opened or closed and darkened for this beat."""
    x = np.asarray(real, np.float32)
    x = x.mean(axis=1) if x.ndim > 1 else x
    pos = np.arange(0, len(x) - 1, 2 ** (d["pitch"] / 12))
    y = np.interp(pos, np.arange(len(x)), x)
    t, a = np.arange(len(y)) / SR, max(8, int(d["att"] / 1000 * SR))
    y = _band(y, 400, d["lp"]) * np.exp(-t / d["len"])
    y[:a] *= np.linspace(0, 1, a)
    k = min(len(y), int(3.5 * d["len"] * SR))
    y = y[:k]
    y[-min(k, 400):] *= np.linspace(1, 0, min(k, 400))
    y *= min(_rms(x, .1) / _rms(y, .1), 1.1 * float(np.abs(x).max()) / (float(np.abs(y).max()) + 1e-9))   # as loud as it was, no sharper
    return y.astype(np.float32)


def say(d) -> str:
    k = d["kick"]
    return (f"drums built for this beat: a {SAYS[k['name']]} kick tuned to {k['hz']:.0f} Hz, a {SAYS[d['snare']['name']]} snare, a {SAYS[d['clap']['name']]} clap, {'an open hat of its own' if not d.get('ohat') else ('a short' if d['ohat']['len'] < .12 else 'a long' if d['ohat']['len'] > .2 else 'a medium') + ' open hat'}"
            " - the kit's own recordings inside them")
