"""24 Dec, variety 30 - energy without loudness (MooNxShaDoOW: hooks fuller, not louder; hats quiet and soft; every tone move on one instrument).

Measured with the studio's own listening model on six of his beats, every part on its own, all at one loudness: "flat" was the balance, not the notes.
  the kick and the bass took nearly all of the level           without them energy went from .19 to .39 - what is exciting sat far below
  the instruments' peaks                                       rounding them off so each part reads fuller: +.07, and the groove stayed
  hats nobody could hear                                       a hit 34-36 dB under the snare in drill and r&b, 18-20 in trap and pop (those stay as they are)
All of it together, on single instruments: drill .23 -> .50, trap .29 -> .51, r&b .13 -> .24, g-funk .09 -> .19."""
import numpy as np

#          round off a part's peaks this far over its own loud moments (dB; less = fuller), snare / clap crack (dB), presence of the parts (dB), hats under the snare at most (dB)
WAY = {"trap": (4.0, 1.0, 0.5, 24), "drill": (3.0, 1.5, 1.0, 24), "rage": (2.5, 1.5, 1.0, 22), "phonk": (3.5, 1.0, 0.7, 24), "plugg": (4.0, 1.0, 0.7, 26),
       "pop": (2.5, 1.5, 1.0, 24), "hip hop": (3.5, 1.0, 0.7, 25), "g-funk": (3.5, 1.0, 0.7, 25), "boom bap": (4.0, 1.0, 0.5, 26), "r&b": (4.0, 0.7, 0.7, 28), "lo-fi": (5.5, 0.0, 0.0, 30)}
#  (24 Dec: twice as strong gave a little more energy and cost groove in trap and g-funk: the gentle setting keeps most of the gain)


def way(genre):
    return WAY.get(genre) or WAY["hip hop"]


def _loud(x, sr):
    """The part's own loud moments (RMS over 100 ms, only where it plays)."""
    m = (x ** 2).mean(1) if x.ndim > 1 else x ** 2
    w = max(1, int(.05 * sr))
    n = len(m) // w
    if n < 4:
        return 0.0
    e = np.sqrt(m[: n * w].reshape(n, w).mean(1))
    e = np.sqrt((e[1:] ** 2 + e[:-1] ** 2) / 2)
    on = e[e > e.max() * 0.03]
    return float(np.percentile(on, 90)) if len(on) else 0.0


def _shelf(x, lo, hi, db, sr):
    """A broad, soft lift from `lo` up, easing off above `hi` (linear phase)."""
    from scipy.signal import firwin2, oaconvolve
    if abs(db) < 0.1 or len(x) < 256:
        return x
    n = 1025 if len(x) > 4000 else 255
    h = firwin2(n, [0, lo * .5, lo, hi, min(hi * 2, sr * .45), sr / 2], [10 ** (g / 20) for g in (0, 0, db, db, db * .5, 0)], fs=sr).astype(np.float32)
    y = x if x.ndim > 1 else x[:, None]
    y = np.stack([oaconvolve(y[:, c], h, mode="full")[n // 2: n // 2 + len(y)] for c in range(y.shape[1])], 1).astype(np.float32)
    return y if x.ndim > 1 else y[:, 0]


def fuller(x, over, sr):
    """Peaks rounded off `over` dB above the loud moments; the part keeps its loudness."""
    ref = _loud(x, sr)
    if ref <= 1e-7:
        return x
    c = ref * 10 ** (over / 20)
    y = c * np.tanh(x / c)
    g = float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) / (np.sqrt(np.mean(np.asarray(y, np.float64) ** 2)) + 1e-12))
    return (y * min(g, 1.6)).astype(np.float32)


def room(genre, name, version):
    """dB more a part may rise before it is rounded off. Version 57: at 2.5-4 dB over its loud moments every loud note of a held sound was pushed against a ceiling, and one heard it.
    3 dB more cost no energy; the voice in front gets twice that. Phonk and rage are squashed on their records: there only the voice in front."""
    if version < 57:
        return 0.0
    return 6.0 if name in ("lead", "counter") else 0.0 if genre in ("phonk", "rage") else 3.0


def part(x, genre, sr, more=0.0):
    over, _, pres, _ = way(genre)
    over += more
    return fuller(_shelf(x, 2500.0, 7000.0, pres, sr), over, sr)


def snare(x, genre, sr):
    """One hit: its crack (2.5-6 kHz) forward, same peak."""
    crack = way(genre)[1]
    if x is None or crack <= 0 or not len(x):
        return x
    x = np.asarray(x, np.float32)
    y = _shelf(x, 2500.0, 6000.0, crack, sr)
    p = float(np.abs(x).max()) + 1e-9
    c = p * 0.8
    y = c * np.tanh(y / c)                                                    # its body comes up under the same peak
    return (y * (p / (float(np.abs(y).max()) + 1e-9))).astype(np.float32)


def _hits(x, sr):
    m = x.mean(1)
    w = max(1, int(.02 * sr))
    n = len(m) // w
    if n < 4:
        return None
    e = np.sqrt((m[: n * w].reshape(n, w) ** 2).mean(1))
    if e.max() < 1e-6:
        return None
    pk = e[1:-1][(e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:]) & (e[1:-1] > e.max() * .05)]
    return float(20 * np.log10(np.median(pk) + 1e-9)) if len(pk) else None


def hats(bus, rest, genre, sr, most=3.0):
    """(gain, dB): how far hats nobody can hear come up. Quiet stays quiet (3 dB at most: with 10 a drill beat
    came back "ticky", its ticks at -17 dB of the mix; he heard clicking at -12, his beats sit at -22 to -27): only what sits further under the drums' hits than the genre's own line moves."""
    h, s = _hits(bus, sr), _hits(rest, sr)
    if h is None or s is None:
        return 1.0, 0.0
    up = min(most, max(0.0, (s - way(genre)[3]) - h))
    return (10 ** (up / 20), round(up, 1)) if up >= 0.5 else (1.0, 0.0)


def say(S):
    d = getattr(S, "dense", None) or {}
    b = ["each instrument reads fuller at the same loudness"] if d.get("parts") else []
    if d.get("hats"):
        b.append(f"the hats came up {d['hats']:g} dB - they couldn't be heard")
    if d.get("kick"):
        b.append(f"the kick's deep end stepped back {d['kick']:g} dB so the rest comes forward")
    return "Energy: " + "; ".join(b) if b else ""
