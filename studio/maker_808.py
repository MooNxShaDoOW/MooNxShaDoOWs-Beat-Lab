"""The 808 maker (23 Dec, MooNxShaDoOW: "can we do something with our 808 ... I'm getting sick of how they sound on each beat its
the same"). The studio owned five 808 recordings and every beat reused one. Now each beat BUILDS its own: one of 16 characters,
with its own pitch drop, attack, harmonics, drive, tone, movement and length - so two beats never share an 808. It is played
note by note in code (true glides, no stretched recordings). His own 808s and what he picks in the Mixer still win.

character: base settings, each varied around its middle per beat
  drop, drop_ms   how far (semitones) and how fast the pitch falls into the note - the 'knock'
  h2, h3          even / odd harmonics (warm / hollow), what makes it heard on a phone
  top             a glassy ping that fades fast
  drive, kind     how it is overdriven: tape (soft, warm), hard (clipped), fold (metallic growl), none
  fm              a growl that fades with the note;   det   a second, slightly detuned layer (slow beating)
  fc, fc_env      its brightness, and how much brighter each note starts
  col             how loud that colour is against the clean low note (dB): what a phone or laptop hears of the bass
  decay           seconds until it has faded;   click   the attack: none / soft / tick / thump;   wob   slow movement"""
import functools
import random
import numpy as np
from scipy.signal import lfilter

SR = 44100
KINDS = {
    "round":   dict(drop=3, drop_ms=18, h2=0.10, h3=0.00, drive=0.0, kind="tape", fm=0.0, det=0.0, fc=700, col=-24, fc_env=0.5, decay=1.4, click="none", wob=0.0),
    "deep":    dict(drop=2, drop_ms=30, h2=0.16, h3=0.05, drive=0.3, kind="tape", fm=0.0, det=0.0, fc=450, col=-19, fc_env=0.3, decay=2.2, click="none", wob=0.0),
    "punch":   dict(drop=19, drop_ms=16, h2=0.16, h3=0.10, drive=0.8, kind="tape", fm=0.0, det=0.0, fc=1400, col=-15, fc_env=2.0, decay=0.9, click="thump", wob=0.0, top=0.05),
    "knock":   dict(drop=28, drop_ms=9, h2=0.12, h3=0.16, drive=1.2, kind="hard", fm=0.0, det=0.0, fc=2400, col=-8, fc_env=2.5, decay=0.45, click="tick", wob=0.0, top=0.12),
    "boom":    dict(drop=9, drop_ms=55, h2=0.24, h3=0.04, drive=0.9, kind="tape", fm=0.0, det=0.0, fc=900, col=-17, fc_env=1.0, decay=2.4, click="soft", wob=0.0),
    "tape":    dict(drop=6, drop_ms=22, h2=0.28, h3=0.05, drive=1.8, kind="tape", fm=0.0, det=0.0, fc=1500, col=-10, fc_env=1.0, decay=1.3, click="soft", wob=0.12),
    "fuzz":    dict(drop=10, drop_ms=14, h2=0.08, h3=0.22, drive=5.0, kind="hard", fm=0.0, det=0.0, fc=3200, col=-3, fc_env=0.8, decay=1.8, click="soft", wob=0.0),
    "crunch":  dict(drop=14, drop_ms=12, h2=0.20, h3=0.18, drive=3.2, kind="fold", fm=0.0, det=0.0, fc=2600, col=-4, fc_env=1.2, decay=1.2, click="tick", wob=0.0, top=0.10),
    "growl":   dict(drop=5, drop_ms=20, h2=0.10, h3=0.05, drive=1.6, kind="tape", fm=2.6, det=0.0, fc=2600, col=-4, fc_env=1.5, decay=1.6, click="soft", wob=0.0),
    "buzz":    dict(drop=4, drop_ms=16, h2=0.45, h3=0.34, drive=1.2, kind="hard", fm=0.0, det=0.0, fc=1800, col=-5, fc_env=2.5, decay=1.5, click="none", wob=0.0),
    "hollow":  dict(drop=5, drop_ms=18, h2=0.00, h3=0.42, drive=0.6, kind="tape", fm=0.0, det=0.0, fc=1100, col=-7, fc_env=1.2, decay=1.3, click="soft", wob=0.0),
    "rubber":  dict(drop=7, drop_ms=26, h2=0.34, h3=0.20, drive=0.8, kind="tape", fm=0.8, det=0.0, fc=600, col=-7, fc_env=6.0, decay=0.8, click="none", wob=0.0),
    "zap":     dict(drop=36, drop_ms=26, h2=0.10, h3=0.22, drive=1.0, kind="tape", fm=0.0, det=0.0, fc=2600, col=-12, fc_env=1.5, decay=1.0, click="none", wob=0.0, top=0.15),
    "swarm":   dict(drop=2, drop_ms=20, h2=0.36, h3=0.24, drive=1.4, kind="tape", fm=0.0, det=0.6, fc=1300, col=-4, fc_env=0.8, decay=2.2, click="none", wob=0.15),
    "glass":   dict(drop=8, drop_ms=12, h2=0.10, h3=0.05, drive=0.2, kind="none", fm=1.2, det=0.0, fc=5200, col=-12, fc_env=1.0, decay=1.2, click="tick", wob=0.0, top=0.55),
    "dusty":   dict(drop=12, drop_ms=20, h2=0.18, h3=0.10, drive=2.2, kind="tape", fm=0.0, det=0.0, fc=800, col=-9, fc_env=1.0, decay=0.6, click="thump", wob=0.25),
}
SAYS = {"round": "round and clean", "deep": "deep and dark", "punch": "punchy", "knock": "short and knocking", "boom": "long and booming",
        "tape": "warm tape", "fuzz": "fuzzy", "crunch": "crunchy", "growl": "growling", "buzz": "buzzing", "hollow": "hollow", "rubber": "rubbery",
        "zap": "zapping (a big pitch drop)", "swarm": "thick and beating", "glass": "clean with a glassy top", "dusty": "dusty and short"}
# what suits each genre's identity (trap stays trap); anything else gets every kind
FOR = {
    "trap":  ("punch", "boom", "tape", "knock", "deep", "growl", "hollow", "zap", "crunch", "round", "rubber", "buzz", "glass", "fuzz"),
    "drill": ("deep", "punch", "tape", "growl", "boom", "hollow", "zap", "round", "swarm", "crunch"),
    "phonk": ("fuzz", "crunch", "buzz", "growl", "swarm", "tape", "knock", "dusty", "boom"),
    "rage":  ("fuzz", "crunch", "growl", "buzz", "zap", "swarm", "knock", "punch", "hollow"),
    "plugg": ("round", "rubber", "glass", "tape", "deep", "knock", "hollow", "punch", "dusty", "zap"),
    "r&b":   ("round", "deep", "rubber", "tape", "glass", "hollow"),
    "hip hop": ("dusty", "tape", "punch", "knock", "round", "boom", "rubber", "hollow"),
}


KNOCK, LATE = -5.0, 15                                                        # version 71: dB the attack's middle may reach against the thump, ms until the thump is there


def attack(d, midi=31):
    """How a note of this 808 begins: (its middle, 150-900 Hz, against its thump, dB; ms until the thump is there)."""
    from scipy.signal import butter, sosfiltfilt
    w = SR // 200
    x = np.concatenate([np.zeros(20 * w), _note(d, midi, 0.4, 0.85, None).astype(np.float64), np.zeros(20 * w)])
    mid, low = (10 * np.log10((sosfiltfilt(butter(3, hz, "bandpass", fs=SR, output="sos"), x)[:len(x) // w * w].reshape(-1, w) ** 2).mean(1) + 1e-12) for hz in ((150, 900), (30, 120)))
    low = low[19:80]
    return float(mid[19:32].max() - low.max()), int(np.argmax(low > low.max() - 3)) * 5 - 5


def settled(d):
    """No 808 says 'tock' before it says 'boom': a fall of three octaves in 26 ms put a hand on a box on every bass note (finished beats: 15 dB over the music, the thump 40-80 ms late).
    The fall gets smaller and quicker until the thump leads. An 808 that knocks by its colour and not by its fall stays as it is."""
    for _ in range(10):
        mid, late = attack(d)
        if mid <= KNOCK and late <= LATE:
            break
        new = dict(d, drop=round(d["drop"] * .85, 4), drop_ms=round(d["drop_ms"] * .88, 4))
        if late <= LATE and attack(new)[0] > mid - .2:
            break
        d = new
    return d


def design(genre, seed, used=()):
    """This beat's 808: a kind the last beats didn't use, every setting moved around its middle."""
    rng = random.Random(((seed or 0) * 48271 + 808) & 0xFFFFFFFF)
    pool = [k for k in FOR.get(genre, tuple(KINDS)) if k not in used] or list(FOR.get(genre, tuple(KINDS)))
    kind = rng.choice(pool)
    d = dict(KINDS[kind])
    for k, spread in (("drop", 0.4), ("drop_ms", 0.35), ("h2", 0.45), ("h3", 0.45), ("drive", 0.35), ("fm", 0.35), ("det", 0.4), ("fc", 0.3),
                      ("fc_env", 0.4), ("decay", 0.3), ("wob", 0.4)):
        d[k] = round(d[k] * rng.uniform(1 - spread, 1 + spread), 4)
    d["h2"], d["h3"] = round(d["h2"] + rng.uniform(0, 0.04), 4), round(d["h3"] + rng.uniform(0, 0.03), 4)
    d["col"] = round(d["col"] + rng.uniform(-2.5, 2.5), 2)
    d["phase"] = round(rng.uniform(0, 1), 3)
    d["name"] = kind
    import tuning
    return settled(d) if tuning.now() >= 71 else d


def driven(d, how):
    """The Mixer's 808 drive on a built 808: more or less of its own colour. (Squashing the finished note took overtones away: dirty was the cleaner one.)"""
    more = {"clean": -5.0, "dirty": 5.0}.get(how)
    if not more:
        return d
    return dict(d, col=round(min(0.0, d["col"] + more), 2), drive=round(d["drive"] * 0.5 if more < 0 else d["drive"] * 1.4 + 0.8, 4))


def _lp1(x, fc, kind="lp", n=2):
    a = float(np.exp(-2 * np.pi * min(fc, 0.45 * SR) / SR))
    for _ in range(n):
        y = lfilter([1 - a], [1, -a], x)
        x = y if kind == "lp" else x - y
    return x


@functools.lru_cache(maxsize=512)
def _cached(key, midi, dur, vel, slide):
    return _note(dict(key), midi, dur, vel, slide)


def note(d, midi, dur, vel=0.9, slide=None, hold=None):
    """One note (mono float32, peak about 0.9): midi 24-47, dur seconds, slide = the note it glides into; hold = (how long it slides, how long it stays there)."""
    if slide is not None and hold:                                            # (version 41: it arrives while it can still be heard)
        return _note(dict(d, decay=max(d["decay"], 1.5 * float(dur))), int(midi), float(dur), float(vel), slide, hold)
    return _cached(tuple(sorted(d.items())), int(midi), round(float(dur), 2), round(float(vel) * 25) / 25, slide).copy()


def _note(d, midi, dur, vel, slide, hold=None):
    n = max(256, int(min(dur + 0.03, 5.0) * SR))
    t = np.arange(n) / SR
    v = min(1.0, max(0.1, float(vel)))
    f0 = 440.0 * 2 ** ((midi - 69) / 12.0)
    semi = d["drop"] * (0.6 + 0.4 * v) * np.exp(-t / (d["drop_ms"] / 1000.0))
    if slide is not None:
        g = min(0.18, dur * 0.4)
        semi = semi + (slide - midi) * (np.clip((t - (n / SR - g)) / g, 0.0, 1.0) if not hold else np.clip((t - (dur - hold[1] - hold[0])) / hold[0], 0.0, 1.0))
    if d["wob"]:
        semi = semi + d["wob"] * np.sin(2 * np.pi * 2.2 * t + 6.28 * d["phase"])
    ph = 2 * np.pi * np.cumsum(f0 * 2 ** (semi / 12.0)) / SR
    env = np.exp(-t / (0.62 * d["decay"]))
    growl = d["fm"] * (0.4 + 0.6 * v) * np.exp(-t / (0.35 * d["decay"]))
    x = np.sin(ph + (growl * np.sin(2 * ph) if d["fm"] else 0.0)) + d["h2"] * np.sin(2 * ph + 0.5) + d["h3"] * np.sin(3 * ph) \
        + d.get("top", 0.0) * np.exp(-t / 0.18) * (np.sin(7 * ph) + 0.6 * np.sin(11 * ph)) + 0.45 * d["h3"] * np.sin(5 * ph) + 0.4 * d["h2"] * np.sin(4 * ph)
    if d["det"]:
        for c in (-1, 1):
            p2 = ph * 2 * (1 + c * d["det"] * 0.012)
            x = x + 0.22 * (np.sin(p2) + 0.5 * np.sin(2 * p2) + 0.33 * np.sin(3 * p2))
    x = x * env
    dr = d["drive"] * (0.55 + 0.45 * v)
    if d["kind"] == "tape" and dr > 0:
        x = np.tanh((1 + dr) * x + 0.18 * dr / (1 + dr)) - np.tanh(0.18 * dr / (1 + dr))
    elif d["kind"] == "hard" and dr > 0:
        x = np.clip((1 + dr) * x, -1.0, 1.0) * 0.6 + np.tanh((1 + dr) * x) * 0.4
    elif d["kind"] == "fold" and dr > 0:
        x = np.sin((1 + 0.55 * dr) * x * 1.2)
    fc, op = d["fc"] * (0.6 + 0.6 * v), np.exp(-t / 0.09)
    x = _lp1(x, fc) * (1 - op) + _lp1(x, fc * (1 + d["fc_env"])) * op           # each note starts brighter, then closes
    body = np.sin(ph) * env                                                    # the clean low note always stays under the colour
    x = _lp1(x, 1.6 * f0, "hp")                                                # the colour: only what is above it
    m = min(n, int(0.4 * SR))
    x *= 10 ** (d["col"] / 20) * float(np.sqrt(np.mean(body[:m] ** 2))) / (float(np.sqrt(np.mean(x[:m] ** 2))) + 1e-9)
    x = body + x
    if d["click"] != "none":
        k = min(n, int(0.02 * SR))
        tk = t[:k]
        c = {"soft": np.sin(2 * np.pi * 160 * tk) * np.exp(-tk / 0.006) * 0.25,
             "tick": np.sin(2 * np.pi * (1500 + 700 * d["phase"]) * tk) * np.exp(-tk / 0.0022) * 0.28,
             "thump": np.sin(2 * np.pi * (95 + 40 * d["phase"]) * tk) * np.exp(-tk / 0.011) * 0.45}[d["click"]]
        x[:k] += c * v
    x = x - np.mean(x[-min(n, 2048):]) * np.linspace(0, 1, n)
    x *= 0.9 / (float(np.abs(x[: min(n, int(0.35 * SR))]).max()) + 1e-9)
    a, f = min(n, 88), min(n, int(0.05 * SR))
    x[:a] *= np.linspace(0, 1, a)
    x[-f:] *= np.linspace(1, 0, f)
    return x.astype(np.float32)
