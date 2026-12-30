"""Every genre has drums of its own (tuning version 67).

Up to here a beat's drums were drawn to be as unlike the last beats' as possible, and nothing pulled them towards the genre: two beats of one genre were as far apart as two beats
of different ones (kick 5.9 against 6.0 dB, 356 beats). The drums varied, but no genre could be told by them.

drum_homes.json holds, for each genre and style, a small family of homes: how its kick, snare and hat differ from everybody else's (ten bands in five moments, drum_body.ear), measured
on instrumentals and averaged over several of them - numbers about a genre, never the sound of one record.

pick     the member of the family this beat leans on, not the one the last beats had, and a blend of its own of them all
aim      among many ideas the one that fits the genre AND is new wins (oneoff.design)
settle   the finished drum is moved by its genre's character: which bands ring and for how long. Moved, not pulled to one spot (that made every beat of a genre the same). As loud as before and hardly taller, so it is another sound and not a harder one"""
import json
import os
import random

import numpy as np

SR, SINCE = 44100, 67
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drum_homes.json")
PARTS = ("kick", "snare", "clap", "hat")
#        how much of the way, most up, most down (dB)
WAY = {"kick": (1.0, 6.0, 12.0), "snare": (1.0, 6.0, 12.0), "clap": (.9, 5.0, 10.0), "hat": (.8, 4.0, 10.0)}
#        how much of the genre is in it, how far each beat goes a way of its own (1: as far as records of one genre do)
HOME = {"kick": 1.1, "snare": 1.0, "clap": .9, "hat": 1.3}
#  version 71: the hat is made of what the drummer planned (oneoff.MADE_OF), the same ten things in every genre: its genre has to be heard in how it sounds (264 beats: 16% found their own genre, 26% like this)
HAT_71 = ((1.0, 7.0, 14.0), 2.0)
OWN = {"kick": .65, "snare": .6, "clap": .7, "hat": .4}
_D = {}


def data():
    if "d" not in _D:
        try:
            with open(FILE, encoding="utf-8") as fh:
                _D["d"] = json.load(fh)
        except Exception:
            _D["d"] = {}
    return _D["d"]


def on(S=None):
    import tuning
    if S is None:
        return tuning.now() >= SINCE and bool(data())
    R = getattr(S, "replay", None) or {}
    return int(R.get("variety") or 1) >= SINCE and bool(data()) and not getattr(S, "remix", False) and not (R.get("follow") or {}).get("like")


def family(part, genre, style=""):
    H = data().get("homes", {})
    p = "snare" if part == "clap" else part                                   # (records' backbeats are snares, claps or both: one family)
    for w in (style, genre):
        if w and (H.get(w) or {}).get(p):
            return H[w][p]
    return []


def pick(genre, style, seed, last=()):
    """{part: (which member, how much of every member)}: a blend of its own for this beat. last: what the last beats had, newest first."""
    r = random.Random(f"{seed or 1}:{genre}:{style}:drum-home")
    out = {}
    for p in PARTS:
        n = len(family(p, genre, style))
        if n:
            used = [((x or {}).get(p) or [None])[0] for x in list(last)[: n - 1]]
            k = r.choice([i for i in range(n) if i not in used] or list(range(n)))
            own = [round(max(-1.6, min(1.6, r.gauss(0, 1))), 2) for _ in data().get("ways", {}).get("snare" if p == "clap" else p, [])]
            out[p] = [k, [round(r.uniform(.7, 1.2) if i == k else r.uniform(-.35, .35), 2) for i in range(n)], own]
    if "snare" in out and "clap" in out:
        out["clap"] = out["snare"]                                            # they sound together
    return out


def character(part, genre, style, mine, version=0):
    """What makes this beat's drum its genre's: the genre's middle and, from there, this beat's own blend of the ways its records differ (dB, five moments by ten bands)."""
    F = family(part, genre, style)
    if not F or not mine:
        return None
    F = np.asarray(F, float)
    m = F.mean(0)
    w = np.resize(np.asarray(mine[1], float), len(F))
    c = (HAT_71[1] if part == "hat" and version >= 71 else HOME[part]) * m + (w[:, None] * (F - m)).sum(0)
    V = data().get("ways", {}).get("snare" if part == "clap" else part) or []
    if V and len(mine) > 2:                                                   # and what is this beat's alone
        c = c + OWN[part] * (np.resize(np.asarray(mine[2], float), len(V))[:, None] * np.asarray(V, float)).sum(0)
    return c


def aim(part, genre, style, mine):
    """Where among all drawn drums this beat's should be looked for."""
    import tuning
    c, mid = character(part, genre, style, mine, tuning.now()), data().get("middle", {}).get(part)
    return None if c is None or not mid else np.asarray(mid, float) + c


def far(a, b):
    """How unlike two drums are (dB): the level left out, what is louder counts more."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = np.maximum(np.maximum(a, b), -40) + 45.0
    d = a - b
    d = d - np.average(d, weights=w)
    return float(np.average(np.abs(d), weights=w))


def _curve(gain, n):
    """Five moments -> one smooth line over the drum's samples."""
    from drum_body import SLICES
    at = [int((a + b) / 2 * SR) for a, b in SLICES]
    return np.interp(np.arange(n), at, gain)


def moves(x, part, genre, style, mine, version=0):
    """The gains (dB; five moments by ten bands) that give this drum its genre's character. It is moved, not pulled to one spot: whatever made it different from the other beats' stays."""
    from drum_body import ear
    c = character(part, genre, style, mine, version)
    if c is None:
        return None
    way, up, down = HAT_71[0] if part == "hat" and version >= 71 else WAY[part]
    now = np.asarray(ear(x), float)
    w = np.maximum(now, -40) + 45.0
    d = c - np.average(c, weights=w)
    d = np.where((now <= -44) & (d > 0), 0.0, d)                              # nothing there: nothing to lift
    return np.clip(way * d, -down, up).reshape(5, 10)


def shaped(x, G):
    """The drum with these gains. Below 150 Hz only its length changes (one clean tone, never filtered apart); above, band by band."""
    from scipy.signal import butter, sosfiltfilt, stft, istft
    from drum_body import EDGES
    y = np.asarray(x, np.float64)
    if y.ndim > 1 or len(y) < 1200 or G is None:
        return x
    n, pad = len(y), 2048
    z = np.pad(y, (pad, pad))
    low = sosfiltfilt(butter(2, 150, "lp", fs=SR, output="sos"), z)
    mid = np.sqrt(EDGES[:-1] * EDGES[1:])
    lows = mid < 150
    gl = np.pad(_curve(G[:, lows].mean(1), n), (pad, pad), mode="edge")
    f, t, F = stft(z - low, SR, nperseg=512, noverlap=448)
    at = [(a + b) / 2 for a, b in __import__("drum_body").SLICES]
    lf = np.log(np.maximum(f, 40.0))
    B = np.array([np.interp(lf, np.log(mid), g) for g in G])                  # moments x frequencies
    T = np.clip(t - pad / SR, at[0], at[-1])
    g = np.array([np.interp(T, at, B[:, i]) for i in range(len(f))])
    hi = istft(F * 10 ** (g / 20), SR, nperseg=512, noverlap=448)[1]
    hi = np.pad(hi, (0, max(0, len(z) - len(hi))))[: len(z)]
    out = (hi + low * 10 ** (gl / 20))[pad: pad + n]
    k = int(.15 * SR)
    loud = lambda v: float(np.sqrt(np.mean(v[:k] ** 2))) + 1e-9
    out *= loud(y) / loud(out)
    top = 1.06 * float(np.abs(y).max())                                       # never a taller spike than it was: turned down, not squashed
    out *= min(1.0, top / (float(np.abs(out).max()) + 1e-9))
    a = int(np.argmax(np.abs(y) > .02 * np.abs(y).max()))
    if a > 8:
        out[:a] = y[:a]                                                       # (what came before the hit stays: no pre-echo)
    out[-min(300, n):] *= np.linspace(1, 0, min(300, n))
    return out.astype(np.float32)


def settle(S, parts, hats, own=(), extra=None, home=None, old_hats=None):
    """parts: this beat's finished drums, hats: every stroke of its hat, extra: other takes of the snare (without its clap). -> (parts, hats, extra)"""
    D = getattr(S, "design", None) or {}
    H, st, extra, hats = home or {}, D.get("style") or "", dict(extra or {}), hats or []
    if not on(S) or not H:
        return parts, hats or old_hats, extra
    for p in ("kick", "snare", "clap"):
        if parts.get(p) is None or p in own or np.ndim(parts[p]) > 1:
            continue
        G = moves(parts[p], p, S.genre, st, H.get(p))
        parts[p] = shaped(parts[p], G)
        if p == "snare":
            extra = {k: (shaped(v, G) if v is not None and np.ndim(v) == 1 else v) for k, v in extra.items()}
    if hats and "hat" not in own and np.ndim(hats[0]) == 1:
        G = moves(hats[0], "hat", S.genre, st, H.get("hat"), int((getattr(S, "replay", None) or {}).get("variety") or 1))
        hats = [shaped(h, G) for h in hats]
    return parts, hats or old_hats, extra
