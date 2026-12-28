"""Version 58: the kick and the bass share the low end like real songs; too much goes from both, so the bass is never left under the kick."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import aims as A
import composer as C

SR = 44100
t = np.arange(8 * SR) / SR
kick = np.repeat((np.sin(2 * np.pi * 50 * t) * np.exp(-(t % .5) / .12) + .1 * np.sin(2 * np.pi * 900 * t) * np.exp(-(t % .5) / .02))[:, None], 2, 1).astype(np.float32)
bass = np.repeat((.12 * np.sin(2 * np.pi * 70 * t) + .05 * np.sin(2 * np.pi * 420 * t))[:, None], 2, 1).astype(np.float32)
tune = np.repeat((.25 * np.sin(2 * np.pi * 660 * t))[:, None], 2, 1).astype(np.float32)
low = lambda x: C._onepole(C._onepole(x, 120.0, "lp"), 120.0, "lp")
apart = lambda b, d: 10 * np.log10(np.mean(low(b) ** 2) / np.mean(low(d) ** 2))
share = lambda b, d: C._mix_read(d, b, tune, "bass")["bass"]


def beat(v=58, **k):
    return N(**dict(dict(replay={"variety": v}, genre="g-funk", design={}, seed=5), **k))


class Softer(unittest.TestCase):
    def test_from_58_on_and_not_when_hard_drums_were_asked_for(self):
        import backbeat as B
        self.assertEqual([B.no_box(beat(v)).get("softer") for v in (56, 57, 58)], [None, None, B.SOFTER])
        self.assertNotIn("softer", B.no_box(beat(feel={"punch": "hard"})))
        x = (np.sin(2 * np.pi * 50 * t[:SR // 2]) * np.exp(-t[:SR // 2] / .15) + .6 * np.sin(2 * np.pi * 350 * t[:SR // 2]) * np.exp(-t[:SR // 2] / .03)).astype(np.float32)
        self.assertAlmostEqual(B.box(B.unbox(x, "pop", 3, 24.0)) - B.box(B.unbox(x, "pop", 3, 24.0, 2.0)), 2.0, delta=.3)


class Balance(unittest.TestCase):
    def test_who(self):
        lo, hi = A.LOW["g-funk"]
        got = {A.low_balance(beat(seed=i)) for i in range(20)}
        self.assertTrue(all(lo <= x <= hi for x in got) and len(got) > 5)
        self.assertEqual(A.low_balance(beat()), A.low_balance(beat()))
        for S in (beat(57), beat(remix=True), beat(genre="polka"), beat(replay={"variety": 58, "follow": {"like": True}})):
            self.assertIsNone(A.low_balance(S))
        self.assertTrue(all(a < b <= 6 for a, b in A.LOW.values()))

    def test_the_bass_comes_up_to_its_place(self):
        b, d, did = C._share_low(bass, kick, -2.0, share, .72)
        self.assertGreater(apart(b, d), apart(bass, kick) + 3)
        self.assertAlmostEqual(apart(b, d), -2.0, delta=1.5)
        self.assertAlmostEqual(share(b, d), .72, delta=.05)
        self.assertGreaterEqual(did["kick"], -6.1)

    def test_read_where_the_bass_plays(self):
        half = bass.copy()
        half[len(half) // 2:] = 0
        self.assertAlmostEqual(A.apart(half, kick, SR), A.apart(bass, kick, SR), delta=1.0)
        self.assertAlmostEqual(A.apart(bass * 2, kick, SR) - A.apart(bass, kick, SR), 6.0, 1)
        self.assertIsNone(A.apart(bass * 0, kick, SR))

    def test_too_much_goes_from_both(self):
        b, d, did = C._share_low(bass * 3, kick * 1.5, -30.0, share, .75)
        self.assertLess(did["kick"], -.5)
        self.assertAlmostEqual(did["kick"], did["bass"], delta=.3)

    def test_the_hit_of_the_kick_stays(self):
        _, d, _ = C._share_low(bass, kick, -2.0, share, .6)
        P = lambda x: np.abs(np.fft.rfft(x[:, 0]))[int(800 * 8):int(1000 * 8)].sum()
        self.assertAlmostEqual(float(P(d) / P(kick)), 1.0, delta=.03)


if __name__ == "__main__":
    unittest.main()