"""Version 49: the mix is read faster. One reading alone is the very number the full reading gives, and the easy length stays close."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import composer as C  # noqa: E402


def mix(seconds, seed):
    r = np.random.default_rng(seed)
    n = int(seconds * C.SR)
    t = np.arange(n) / C.SR
    d = np.repeat((r.normal(0, .2, n) * np.exp(-(t % .5) / .05))[:, None], 2, 1)
    b = np.repeat((.3 * np.sin(2 * np.pi * 55 * t) * (t % 2 < 1.4))[:, None], 2, 1)
    m = np.stack([.1 * np.sin(2 * np.pi * 440 * t), .1 * np.sin(2 * np.pi * 554 * t + 1)], 1)
    return [x.astype(np.float32) for x in (d, b, m)]


class Quick(unittest.TestCase):
    def test_one_reading_alone_is_the_same_number(self):
        for seconds, seed in ((3.01, 1), (41.3, 2), (9.77, 3)):
            x = mix(seconds, seed)
            full = C._mix_read(*x)
            self.assertEqual(sorted(full), ["bass", "punch_db", "width"])
            for k in full:
                self.assertEqual(C._mix_read(*x, k), {k: full[k]}, (seconds, k))

    def test_the_easy_length(self):
        for n in (1, 2, 7, 1000, 44101, 5548955):
            k = C._easy_length(n)
            self.assertTrue(.9 * n <= k <= n or n < 10, (n, k))
            for p in (2, 3, 5):
                while k % p == 0:
                    k //= p
            self.assertEqual(k, 1)
        x = mix(47.77, 4)
        self.assertAlmostEqual(C._mix_read(*x, easy=True)["bass"], C._mix_read(*x)["bass"], delta=.005)

    def test_nothing_to_read_does_not_stop_a_beat(self):
        z = [np.zeros((C.SR, 2), np.float32)] * 3
        self.assertEqual(C._mix_read(*z, "bass"), {"bass": 0.0})


if __name__ == "__main__":
    unittest.main()
