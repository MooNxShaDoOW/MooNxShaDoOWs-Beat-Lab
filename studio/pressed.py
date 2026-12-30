"""Version 55: drums pressed and warmed like a break cut from a record.

Hip hop's drums came from records and samplers: compressed, driven a little, never clean single hits. Official instrumentals are heard as "sampled breakbeat" more than anything else;
clean kits read soft beside them. Measured on 24 beats, whole songs, kick and hats pressed each on their own and a little warmth over everything: closer to the genre by .024 +-.003, 5 of 24
heard as another genre before and none after, more energy, and the hats stick out 3 dB less.

The snare is never pressed: that makes it a long flat sound, and a short one that falls away is what backbeat.py is for.

press()   one gain over time for one drum: quiet moments come up, peaks round off, the level stays      warmth()   the same for the whole beat, a gain for all its parts at once
warm()   version 72: the same sound, shared out over the tracks without notches"""
import numpy as np

SINCE, OWN = 55, 69
HOW = {"hip hop": {"press": .7, "round": .5, "warm": .4, "tight": 1.7}}


def on(S):
    """This beat's numbers, or None. Not for a style of the genre, a remix or a beat like a song."""
    R = getattr(S, "replay", None) or {}
    if (R.get("variety") or 1) < SINCE or getattr(S, "remix", False) or R.get("style") or (R.get("follow") or {}).get("like"):
        return None
    return HOW.get(getattr(S, "genre", ""))


def _rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))


def _round(r):
    """tanh as the gain it is at each moment."""
    a = np.abs(r)
    return np.where(a > 1e-4, np.tanh(a) / np.maximum(a, 1e-4), 1.0)


def hits(S, parts, n):
    """Version 69: where these drums hit, so that each is pressed against its own strength; None for an older beat."""
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) < OWN:
        return None
    import drums_free as FREE_
    return FREE_.times(S, parts, n)


def _each(x, at, sr):
    """How strong each hit is next to the hardest ones, over time (n, 1). Pressed as it was, kicks played 2.6 dB apart came out 0.4 dB apart; on the records it is 3."""
    import drums_free as FREE_
    top = np.abs(x).max(1)
    high = np.maximum(FREE_.heights(top, at), 1e-6)
    own = high / np.percentile(high, 85)
    a = np.maximum(at - 60, 0)                                                # (just before the hit)
    curve = np.concatenate([np.full(a[0], own[0]), np.repeat(own, np.diff(np.append(a, len(x))))])
    return np.maximum(FREE_._smooth(curve, max(1, int(.001 * sr))), 1e-4)[:len(x), None].astype(np.float32)


def press(x, how, sr, at=None):
    """-> gain (n, 1), or None for silence. at: where the hits are: every one is pressed the same then, and a soft one stays soft."""
    r = _rms(x)
    if r < 1e-6:
        return None
    if at is not None and len(at) > 3:
        g = press(x / _each(x, at, sr), how, sr)
        return g * np.float32(r / max(1e-9, _rms(x * g)))
    w = max(1, int(.02 * sr))
    c = np.cumsum(np.concatenate([np.zeros(w), np.mean(np.square(x, dtype=np.float64), axis=1)]))
    env = np.sqrt(np.maximum(c[w:] - c[:-w], 0) / w + 1e-12)                  # (it looks back: a hit is never turned down before it comes)
    up = 1 + how["press"] * np.minimum(6.0, 2 * r / env) ** .6
    g = up * _round(np.abs(x).max(1) * up / r * how["round"])
    return (g * (r / max(1e-9, _rms(x * g[:, None]))))[:, None].astype(np.float32)


def warmth(mix, how):
    """-> gain (n, 2): the beat's parts times it add up to the warmed beat."""
    r = _rms(mix)
    if r < 1e-6:
        return None
    g = _round(mix / r * how["warm"])
    return (g * (r / max(1e-9, _rms(mix * g)))).astype(np.float32)


SMOOTH = 72


def warm(tracks, how, sr):
    """Version 72: the tracks of the warmed beat. Their sum is what warmth() gives, to the last sample. But its gain jumps wherever the beat crosses zero: every track had a sharp notch there.
    They only cancelled each other as long as nothing was done to one track alone (the sampler, the master), and a stem has nobody to cancel it. So: a gain that moves slowly, and the
    overtones go to the tracks by how strong each is at that moment in that range: the deep ones to who plays deep, the bright ones to who plays bright."""
    g = warmth(sum(tracks), how)
    if g is None:
        return list(tracks)
    n, step, side = len(g), 20 * sr, sr                                       # (in pieces: ten minutes at once took 5 GB; a second on each side, so no seam)
    done = [np.empty_like(g) for _ in tracks]
    for a in range(0, n, step):
        b, a0 = min(n, a + step), max(0, a - side)
        b1 = min(n, b + side)
        for d, x in zip(done, _share([x[a0:b1] for x in tracks], g[a0:b1], sr)):
            d[a:b] = x[a - a0:b - a0]
    return done


def _share(tracks, g, sr):
    from scipy.ndimage import uniform_filter1d
    from scipy.signal import butter, sosfiltfilt
    mix, w = sum(tracks), int(.025 * sr)
    slow = lambda x: np.maximum(uniform_filter1d(uniform_filter1d(np.sum(x, axis=1, dtype=np.float64), w), w), 0)[:, None]
    out = mix * g
    h = ((slow(out * mix) + 1e-12) / (slow(mix * mix) + 1e-12)).astype(np.float32)
    more = out - mix * h
    new, rest = [x * h for x in tracks], more
    for top in (250, 2000, None):
        band = (lambda x: sosfiltfilt(butter(2, top, "lp", fs=sr, output="sos"), x, axis=0).astype(np.float32)) if top else lambda x: x
        part = band(rest)
        mine = [band(x) for x in tracks]
        strong = [slow(np.square(x)) + 1e-14 for x in mine]
        whole = sum(strong)
        for i, s in enumerate(strong):
            new[i] = new[i] + part * (s / whole).astype(np.float32)
        rest, tracks = rest - part, [x - y for x, y in zip(tracks, mine)]
    return [x.astype(np.float32) for x in new]
