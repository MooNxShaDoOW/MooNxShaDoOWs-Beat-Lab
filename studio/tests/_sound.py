"""Real sound for tests: a small stand-in for soundfile (WAV through scipy) and a synthetic beat. ffmpeg must be on this PC."""
import shutil
import types

import numpy as np
from scipy.io import wavfile

SR = 44100
FFMPEG = shutil.which("ffmpeg") or ""


def _read(path, dtype="float32", always_2d=False, **_):
    sr, x = wavfile.read(path)
    x = x.astype(np.float32) / (1 if x.dtype.kind == "f" else 2.0 ** (8 * x.dtype.itemsize - 1))
    return (x[:, None] if always_2d and x.ndim == 1 else x), sr


def _info(path):
    if str(path).lower().endswith(".wav"):
        sr, x = wavfile.read(path)
        return types.SimpleNamespace(samplerate=sr, frames=len(x), channels=1 if x.ndim == 1 else x.shape[1], duration=len(x) / sr)
    x = decode(path)
    return types.SimpleNamespace(samplerate=SR, frames=len(x), channels=2, duration=len(x) / SR)


soundfile = types.SimpleNamespace(read=_read, info=_info, write=lambda path, x, sr, **k: wavfile.write(path, sr, np.asarray(x, np.float32)))


def decode(path):
    import subprocess
    r = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2)


def parts(secs=24.0, bpm=120.0):
    """A few seconds of drums, bass and chords, a stem each (stereo, float)."""
    n, t = int(secs * SR), np.arange(int(secs * SR)) / SR
    rng = np.random.default_rng(4)
    kick, hat = np.zeros(n), np.zeros(n)
    for i in range(int(secs * bpm / 60)):
        a = int(i * 60 / bpm * SR)
        k = np.arange(min(n - a, SR // 4)) / SR
        kick[a:a + len(k)] += np.sin(2 * np.pi * (50 * k + 6 * (1 - np.exp(-k * 40)))) * np.exp(-k * 14) * 0.6
        h = min(n - a, SR // 20)
        hat[a:a + h] += rng.standard_normal(h) * np.exp(-np.arange(h) / 400) * 0.05
    bass = 0.2 * np.sin(2 * np.pi * 55 * t)
    side = 0.05 * np.sin(2 * np.pi * 660 * t)
    ch = sum(0.05 * np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6, 1800))
    two = lambda l, r=None: np.stack([l, l if r is None else r], 1).astype(np.float32)
    return {"kick": two(kick), "hats": two(hat), "bass": two(bass), "chords": two(ch + side, ch - side)}


def db(x):
    return 10 * np.log10(float(np.mean(np.square(x))) + 1e-20)


def band(x, lo, hi):
    """Level (dB) of a mono or stereo sound between two frequencies."""
    x = np.asarray(x, float).mean(1) if np.ndim(x) == 2 else np.asarray(x, float)
    p = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return 10 * np.log10(p[(f >= lo) & (f < hi)].sum() + 1e-20)
