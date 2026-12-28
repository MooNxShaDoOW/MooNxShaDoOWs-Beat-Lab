"""Version 55: drums pressed and warmed like a break cut from a record.

Hip hop's drums came from records and samplers: compressed, driven a little, never clean single hits. Official instrumentals are heard as "sampled breakbeat" more than anything else;
clean kits read soft beside them. Measured on 24 beats, whole songs, kick and hats pressed each on their own and a little warmth over everything: closer to the genre by .024 +-.003, 5 of 24
heard as another genre before and none after, more energy, and the hats stick out 3 dB less.

The snare is never pressed: that makes it a long flat sound, and a short one that falls away is what backbeat.py is for.

press()   one gain over time for one drum: quiet moments come up, peaks round off, the level stays      warmth()   the same for the whole beat, a gain for all its parts at once"""
import numpy as np

SINCE = 55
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


def press(x, how, sr):
    """-> gain (n, 1), or None for silence."""
    r = _rms(x)
    if r < 1e-6:
        return None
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
