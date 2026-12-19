"""The remix grid sits on the song's own beats (19 Dec: a trap remix of a 91-100 BPM song is built at twice the tempo;
searched at that tempo, the grid locked on the hi-hats BETWEEN the beats - every new kick and snare landed on the 'and')."""
import unittest

import numpy as np

import _setup  # noqa: F401
import remix_producer as RP

SR = 22050


def groove(bpm=100.0, secs=40.0, hat_gain=1.6):
    """Kick on 1 and 3, snare on 2 and 4, LOUD hi-hats on every off-beat (the case that fooled the old grid)."""
    n = int(secs * SR)
    x = 0.002 * np.random.default_rng(7).standard_normal(n)   # a quiet bed, like any real recording
    beat = 60.0 / bpm
    t0 = 0.37
    rng = np.random.default_rng(1)
    k = 0
    while t0 + k * beat < secs - 1:
        a = int((t0 + k * beat) * SR)
        L = int(0.12 * SR)
        tt = np.arange(L) / SR
        if k % 2 == 0:   # kick
            x[a:a + L] += 0.9 * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 25)
        else:            # snare
            x[a:a + L] += 0.5 * rng.standard_normal(L) * np.exp(-tt * 30)
        h = int((t0 + (k + 0.5) * beat) * SR)   # the off-beat hat
        Lh = int(0.03 * SR)
        nz = rng.standard_normal(Lh + 2)
        hh = np.diff(np.diff(nz))   # a real hi-hat: bright noise, little body under 2.5 kHz
        x[h:h + Lh] += hat_gain * hh * np.exp(-np.arange(Lh) / SR * 120)
        k += 1
    return x.astype(np.float32), t0, beat


class RemixGrid(unittest.TestCase):
    def test_double_and_half_grids_start_on_song_beats(self):
        x, t0, beat = groove()
        song_beats = t0 + np.arange(200) * beat
        for k in (2.0, 0.5):
            b, d = RP.beat_grid(x, SR, 100.0 * k, song_bpm=100.0)
            bars = b[d::4][:8]
            off = [np.min(np.abs(song_beats - t)) for t in bars]
            self.assertLess(max(off), 0.02, f"x{k}: bars start {max(off) * 1000:.0f} ms away from a song beat")
            self.assertAlmostEqual(float(np.median(np.diff(bars))), 240.0 / (100.0 * k), delta=0.02)

    def test_plain_grid_unchanged(self):
        x, _, _ = groove()
        a = RP.beat_grid(x, SR, 100.0)
        b = RP.beat_grid(x, SR, 100.0, song_bpm=100.0)
        self.assertTrue(np.allclose(a[0], b[0]) and a[1] == b[1])


if __name__ == "__main__":
    unittest.main()
