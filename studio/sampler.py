"""Version 70: hip hop's loop comes out of a sampler.

The genre is built on sampling: its producers played records and instruments into a 12-bit machine (SP-1200: 12 bits, 26 kHz) and drove the input. Our loop was clean instruments, and the
listening model said so: next to 12 official instrumentals 34 of our beats were more "chamber music", "lounge" and "MIDI", and less raw, gritty and punchy. Eight beats, one change at a
time, against the genre's records: volumes, width and fewer layers moved nothing (.006 at most); the loop through the machine came .067 nearer, but the beat lost clarity. A quarter of it
beside the clean loop keeps two thirds of that (.041, 8 of 8) and all of the clarity. A 40 kHz machine (MPC60) took more clarity for less.

Everything here is measured against the sound's OWN strength at that moment: a soft note gets the same colour as a hard one and stays as much softer as it was played.

machine()   this beat's settings      dirt()   drive that keeps the playing      loop()   the melody with the machine beside it      drums()   the kit with a driven copy beside it"""
import random

import numpy as np

#  Dear digger: you have reached the part of the lecture where we spend pages of mathematics on making a clean sound worse.
#  Exam question 1: a polite piano walks into a dusty 12-bit box and comes out as hip hop. Explain. (Show your working. "It just slaps" gets full marks.)
#  Exam question 2: our first version scored brilliantly while playing the wrong part of the song. What did we learn? (Test the box before you believe the box.)
SINCE = 70
RATE, BITS = 26040, 12
WHO = {"hip hop": {"share": (.25, .40), "drive": (1.2, 1.7), "beside": (.35, .55), "back": 1.0}}   # how much of the loop comes out of the machine, how far its input is driven,
#                                                                               how much of the driven copy lies beside the drums, how many dB the loop stands back for them


def machine(S):
    """{"share", "drive", "beside", "back"} for this beat, or None: not this genre, a style of its own, a remix, a beat like a song, or a drive set to clean in the Mixer."""
    R, F = getattr(S, "replay", None) or {}, getattr(S, "feel", None) or {}
    w = WHO.get(getattr(S, "genre", ""))
    if not w or (R.get("variety") or 1) < SINCE or getattr(S, "remix", False) or R.get("style") or (R.get("follow") or {}).get("like") or F.get("drive") == "clean":
        return None
    r = random.Random(f"{getattr(S, 'seed', 0)}:sampler")
    return {k: round(r.uniform(*v), 2) if isinstance(v, tuple) else v for k, v in w.items()}


def _rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)) + 1e-18))


def _strength(x, sr, hold=.03):
    """How strong the sound is at every moment (n, 1): the highest point near by, smoothed."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    w = max(3, int(hold * sr))
    top = maximum_filter1d(np.abs(x).max(axis=1), 2 * w + 1)
    return np.maximum(uniform_filter1d(top, w), 1e-5)[:, None].astype(np.float32)


def dirt(x, much, sr):
    """Drive by the sound's own strength: overtones, and no note held down."""
    e = _strength(x, sr)
    y = np.tanh(x / e * much) * e
    return (y * (_rms(x) / _rms(y))).astype(np.float32)


def loop(x, how, sr):
    """The melody with itself out of the machine beside it: driven at the input, filtered (without that high notes would ring back as other notes), read at the machine's speed, rounded."""
    if _rms(x) < 1e-6:
        return x
    from composer import _onepole
    y = dirt(x, how["drive"], sr)
    y = _onepole(_onepole(y, 9000.0, "lp"), 9000.0, "lp").astype(np.float32)
    i = np.minimum((np.floor(np.arange(len(y), dtype=np.float64) * RATE / sr) * sr / RATE).astype(np.int64), len(y) - 1)
    top, q = float(np.percentile(np.abs(y).max(axis=1)[::7], 99.5)) * 1.3 + 1e-9, 2 ** (BITS - 1)
    y = (np.round(y[i] / top * q) / q * top).astype(np.float32)
    y = x * (1 - how["share"]) + y * (how["share"] * _rms(x) / _rms(y))
    return (y * (_rms(x) / _rms(y) * 10 ** (-how["back"] / 20))).astype(np.float32)


def drums(x, how, sr):
    """The kit with a driven copy of itself beside it: thicker, every hit as strong as it was played."""
    if _rms(x) < 1e-6:
        return x
    y = x + dirt(x, 4.0, sr) * how["beside"]
    return (y * (_rms(x) / _rms(y))).astype(np.float32)
