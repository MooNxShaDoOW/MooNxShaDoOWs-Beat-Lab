"""pressed.py: hip hop's kick and hats like a break from a record, its snare left alone (version 55)."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import pressed as P

HOW, SR = P.HOW["hip hop"], 44100


def beat(**more):
    return N(genre=more.pop("genre", "hip hop"), remix=more.pop("remix", False), replay=dict({"variety": 55, "style": "", "follow": None}, **more))


def hits(n=8, fall=.05):
    t = np.arange(SR // 2) / SR
    one = np.sin(2 * np.pi * 90 * t) * np.exp(-t / fall)
    return np.repeat(np.tile(one, n)[:, None], 2, 1).astype(np.float32) * .5


def crest(x):
    return 20 * np.log10(np.abs(x).max() / np.sqrt(np.mean(x ** 2)))


class Who(unittest.TestCase):
    def test_new_hip_hop_only(self):
        self.assertTrue(P.on(beat()))
        for S in (beat(variety=54), beat(genre="trap"), beat(style="modern west coast"), beat(remix=True), beat(follow={"like": True}), N(genre="hip hop")):
            self.assertIsNone(P.on(S))


class Press(unittest.TestCase):
    def test_fuller_at_the_same_level(self):
        x = hits()
        y = x * P.press(x, HOW, SR)
        self.assertAlmostEqual(float(np.sqrt(np.mean(y ** 2)) / np.sqrt(np.mean(x ** 2))), 1.0, 2)
        self.assertLess(crest(y), crest(x) - 1)

    def test_silence_stays_silence(self):
        z = np.zeros((SR, 2), np.float32)
        self.assertIsNone(P.press(z, HOW, SR))
        self.assertIsNone(P.warmth(z, HOW))

    def test_the_gain_is_finite_and_has_no_holes(self):
        x = np.concatenate([hits(4), np.zeros((SR, 2), np.float32), hits(4)])
        g = P.press(x, HOW, SR)
        self.assertEqual(g.shape, (len(x), 1))
        self.assertTrue(np.isfinite(g).all() and (g > 0).all() and g.max() < 8)


class Warmth(unittest.TestCase):
    def test_the_parts_still_add_up(self):
        a, b = hits(), hits(fall=.2)[::-1].copy()
        g = P.warmth(a + b, HOW)
        self.assertLess(float(np.abs(a * g + b * g - (a + b) * g).max()), 1e-5)
        self.assertLess(crest((a + b) * g), crest(a + b))


class Snare(unittest.TestCase):
    def test_it_falls_faster_and_keeps_its_crack(self):
        import backbeat as B
        x = (np.random.default_rng(3).normal(size=SR // 3) * .2).astype(np.float32)
        a, b = B.shape(x, "hip hop", seed=4), B.shape(x, "hip hop", seed=4, tight=HOW["tight"])
        e = lambda y, s, t: 20 * np.log10(np.sqrt(np.mean(y[int(s * SR):int(t * SR)] ** 2)) + 1e-9)
        self.assertLess(abs(e(a, 0, .02) - e(b, 0, .02)), 1.5)
        self.assertLess(e(b, .08, .14), e(a, .08, .14) - 1.5)


if __name__ == "__main__":
    unittest.main()
