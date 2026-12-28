"""Version 57: a beat the mix made narrower gets its width back from the instruments only; the judge calls hats and calm beats what real instrumentals allow."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import aims as A
import critic as C

SR = 44100


def beat(v=57, **k):
    R = dict(variety=v, **k.pop("replay", {}))
    return N(**dict(dict(replay=R, own_aim={"width": .22}, feel={}, genre="g-funk"), **k))


class Back(unittest.TestCase):
    def test_who(self):
        self.assertEqual(A.wide_back(beat()), .22)
        self.assertEqual(A.wide_back(beat(own_aim={"width": .5})), .3)
        for S in (beat(56), beat(feel={"width": "narrow"}), beat(mix_used={"lead": 1}), beat(remix=True), beat(own_aim=None), beat(replay={"follow": {"like": True}})):
            self.assertEqual(A.wide_back(S), 0.0)

    def test_the_sides_come_up_and_one_speaker_hears_the_same(self):
        t = np.arange(SR) / SR
        y = np.stack([np.sin(2 * np.pi * 440 * t) * .3, np.sin(2 * np.pi * 440 * t + .5) * .3], 1).astype(np.float32)
        z = A.wider(y, 1.5, SR)
        side = lambda q: np.sqrt(np.mean((q[2000:-2000, 0] - q[2000:-2000, 1]) ** 2))
        self.assertAlmostEqual(float(side(z) / side(y)), 1.5, 1)
        self.assertLess(float(np.abs(z.mean(1) - y.mean(1)).max()), 1e-6)

    def test_the_low_end_stays_in_the_middle(self):
        t = np.arange(SR) / SR
        y = np.stack([np.sin(2 * np.pi * 50 * t), np.sin(2 * np.pi * 50 * t + .5)], 1).astype(np.float32) * .3
        self.assertLess(float(np.abs(A.wider(y, 1.7, SR) - y)[4000:-4000].max()), .02)


class Judge(unittest.TestCase):
    def test_hats_no_louder_than_real_ones_are_not_ticky(self):
        self.assertFalse(C._ticky({"rate": 6.2, "spike_db": 12.9, "out_db": -22.0}))
        self.assertTrue(C._ticky({"rate": 6.5, "spike_db": 12.5, "out_db": -13.0}))

    def test_as_calm_as_the_real_ones_is_not_soft(self):
        self.assertEqual(C.soft_under("hip hop", .63), .38)
        self.assertAlmostEqual(C.soft_under("drill", .79), .64)


if __name__ == "__main__":
    unittest.main()
