"""24 Dec, variety 30: energy without loudness - parts read fuller, quiet hats can be heard, nothing gets louder."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import density as D  # noqa: E402

SR = 44100
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(np.asarray(x, float) ** 2)) + 1e-12)


def hits(db, n=16, dec=.03):
    x = np.zeros((SR * 8, 2), np.float32)
    h = (np.random.default_rng(1).normal(0, 1, SR // 5) * np.exp(-np.arange(SR // 5) / SR / dec)).astype(np.float32)
    for i in range(n):
        x[i * SR // 2: i * SR // 2 + len(h)] += h[:, None] * 10 ** (db / 20)
    return x


class Density(unittest.TestCase):
    def test_every_genre_has_a_way(self):
        self.assertFalse(set(C.GENRES) - set(D.WAY))
        self.assertGreater(D.WAY["lo-fi"][0], D.WAY["drill"][0])              # calm genres are touched least

    def test_fuller_not_louder(self):
        x = hits(-12)
        y = D.part(x, "drill", SR)
        self.assertLess(abs(rms(x) - rms(y)), 0.8)
        self.assertLess(np.abs(y).max(), np.abs(x).max())

    def test_silence_stays_silence(self):
        z = np.zeros((SR * 4, 2), np.float32)
        self.assertEqual(float(np.abs(D.part(z, "trap", SR)).max()), 0.0)
        self.assertEqual(D.hats(z, hits(-12), "drill", SR), (1.0, 0.0))

    def test_only_vanished_hats_come_up_and_stay_quiet(self):
        s = hits(-12)
        self.assertEqual(D.hats(hits(-31), s, "trap", SR)[1], 0.0)            # his quiet hats: as they are
        g, up = D.hats(hits(-50), s, "drill", SR)
        self.assertEqual(up, 3.0)                                             # more made them ticky
        self.assertLess(-50 + up, -12 - 24 + .1)                              # still far under the snare

    def test_a_snare_keeps_its_peak(self):
        h = hits(-6, 1)[: SR // 5, 0]
        self.assertAlmostEqual(float(np.abs(D.snare(h, "pop", SR)).max()), float(np.abs(h).max()), places=3)

    def test_his_own_or_old_beats_are_not_touched(self):
        S = C.compose("trap", None, None, 4, "", None, 120.0, None, prefs={}, recent=[], variety=29)
        self.assertFalse(S.v30)


if __name__ == "__main__":
    unittest.main()
