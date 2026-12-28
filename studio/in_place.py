"""Version 42 - every instrument in its place. One instrument that shouts spoils a beat, and the beat as a whole can still measure well: a score of ten did not
notice a snare 6 dB too loud. So each instrument is looked at by itself.

Drums: a small drum answers the backbeat, it never stands beside it. What would come out louder is held back before it is played (hold).
Melodic parts: each one's strongest moments against the whole beat (look). What stands further out than it does in any genre here is named, and costs points."""
import numpy as np

SR = 44100
#  how far under the backbeat (snare or clap, its loudest hit) the loudest hit of a small drum stays, dB
BEHIND = {"rim": 9.0, "perc": 9.0, "cowbell": 5.0, "scratch": 5.0, "chop": 4.0, "crash": 2.0}
HANDS = ("house", "deep house", "tech house", "afro house")                    # there the hand drums are part of the groove itself
#  the strongest moments of a part against the loudness of the whole beat (dB, K-weighted): the furthest out of 39 beats, one of every genre and style, and 3 dB more
MOST = {"lead": 3.5, "chords": 2.5, "counter": -4.0, "arp": -4.0, "double": -9.0, "pad": -6.5, "bass": 7.5, "drums": 10.5}
NAMES = {"rim": "rim", "perc": "hand drums", "cowbell": "cowbell", "scratch": "scratches", "chop": "vocal chops", "crash": "crash", "lead": "lead", "chords": "chords",
         "counter": "second melody", "arp": "moving figure", "double": "layer behind the chords", "pad": "pad", "bass": "bass", "drums": "drums"}


def strength(x, weigh) -> float:
    """How hard one hit lands: the hardest 50 ms of its first fifth of a second (summed over the whole fifth, a short sharp tap looked soft)."""
    x = np.asarray(x, np.float32)
    x = x.mean(axis=1) if x.ndim > 1 else x
    e = np.cumsum(np.concatenate([[0.0], np.asarray(weigh(x[: int(.2 * SR)]), float) ** 2]))
    w = min(len(e) - 1, int(.05 * SR))
    return float(np.sqrt((e[w:] - e[:-w]).max() / int(.05 * SR))) if w > 0 else 0.0


def hold(hits, sounds, gains, weigh, style="", free=(), set_by=None) -> dict:
    """{small drum: gain}: how far each is held back so it stays behind the backbeat. hits: (time, part, how hard). sounds: {part: [its recordings]}.
    free: sounds somebody brought along. set_by: {part: how much louder or quieter it was set by hand} - that comes on top, it is not evened out again."""
    hard = {}
    for _t, p, v in hits:
        hard[p] = max(hard.get(p, 0.0), float(v) / ((set_by or {}).get(p) or 1.0))
    of = lambda p: max([strength(x, weigh) for x in sounds.get(p) or [] if x is not None and len(x)] or [0.0]) * hard.get(p, 0.0) * gains.get(p, 0.0)
    back = max(of("snare"), of("clap"))
    out = {}
    if back <= 0:
        return out
    for p, under in BEHIND.items():
        if p not in hard or p in free or p == "rim" and hard[p] > .7 or p == "perc" and style in HANDS:   # (a hard rim is the backbeat itself)
            continue
        over = 20 * np.log10(max(of(p), 1e-9) / back) + under
        if over > .5:
            out[p] = float(10 ** (-over / 20))
    return out


def readings(parts, mix, weigh, melody=None) -> dict:
    """{part: how far its strongest moments stand over the loudness of the whole beat, dB}. parts: {part: its own sound}. melody: the finished melody - what the mix did
    to it from moment to moment (duck, hook level) is then done to each of its parts (2 dB up at most: what is left when the parts are quiet is the echo of all of them)."""
    w = int(.05 * SR)

    def frames(x):
        x = np.asarray(x, np.float32)
        y = np.asarray(weigh(x.T if x.ndim > 1 else x), float)                # (weighed through time, each side by itself)
        y = y ** 2 if y.ndim == 1 else (y ** 2).mean(axis=0)
        n = len(y) // w
        return np.sqrt(y[: n * w].reshape(n, w).mean(1)) + 1e-9 if n else np.zeros(1) + 1e-9
    whole, move = float(np.sqrt(np.mean(frames(mix) ** 2))), 1.0
    if melody is not None:
        mine = [x for p, x in parts.items() if p not in ("bass", "drums")]
        if mine:
            a, b = frames(sum(mine)), frames(melody)
            move = np.minimum(b / a, 1.25 * float(np.sqrt(np.mean(b ** 2) / np.mean(a ** 2))))
    out = {}
    for p, x in parts.items():
        if x is None or not len(x):
            continue
        f = frames(x) * (1.0 if p in ("bass", "drums") else move)
        f = f[f > .05 * f.max()]
        out[p] = round(float(20 * np.log10(float(np.percentile(f, 97)) / whole)), 1)
    return out


def limits(S) -> dict:
    """How far each part of this beat may stand out. Version 48: a second lead that takes turns with the first is a lead while it plays, a step under it."""
    d = getattr(S, "design", None) or {}
    if getattr(S, "gf", False) and d.get("second") and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 48:
        return {**MOST, "counter": MOST["lead"] - 1.0}
    return MOST


def look(read, free=(), most=MOST) -> list:
    """[(what, dB too strong)]: who stands out further than anything does in the genres here."""
    return sorted(((NAMES[p], round(v - most[p], 1)) for p, v in read.items() if p in most and p not in free and v - most[p] >= .5), key=lambda q: -q[1])


def less(read, most=MOST) -> dict:
    """{melodic part: gain}: how far each one that stands out is turned down (version 43)."""
    return {p: float(10 ** (-(v - most[p] + .3) / 20)) for p, v in read.items() if p in most and p not in ("bass", "drums") and v - most[p] >= .5}


def say(S) -> str:
    h = getattr(S, "held_back", None) or {}
    o = getattr(S, "stands_out", None)
    b = ["they could not be checked this time"] if getattr(S, "place_error", "") else []
    if h:
        b.append("held behind the backbeat: " + ", ".join(f"{NAMES[p]} {-20 * np.log10(g):.0f} dB" for p, g in h.items()))
    d_ = getattr(S, "turned_down", None) or {}
    if d_:
        b.append("turned down because it stood out: " + ", ".join(f"{NAMES[p]} {-20 * np.log10(g):.1f} dB" for p, g in d_.items()))
    if o:
        b.append("stands out too far: " + ", ".join(f"{p} by {d:g} dB" for p, d in o))
    elif o is not None:
        b.append("no instrument stands out")
    return "Every instrument by itself: " + "; ".join(b) if b else ""