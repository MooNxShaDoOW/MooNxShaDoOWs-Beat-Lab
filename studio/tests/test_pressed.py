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

    def test_a_soft_hit_stays_soft(self):
        one = hits(1)
        x = np.concatenate([one * (1.0 if i % 2 else .7) for i in range(12)])
        at = np.arange(12) * len(one)
        far = lambda y: 20 * np.log10(np.abs(y[at[1]:at[1] + len(one)]).max() / np.abs(y[at[2]:at[2] + len(one)]).max())
        y = x * P.press(x, HOW, SR, at)
        self.assertLess(far(x * P.press(x, HOW, SR)), 2.0)                    # as it was: squeezed together
        self.assertAlmostEqual(far(y), far(x), 1)                             # each against its own strength: as it was played
        self.assertAlmostEqual(float(np.sqrt(np.mean(y ** 2)) / np.sqrt(np.mean(x ** 2))), 1.0, 2)
        self.assertLess(crest(y), crest(x) - .7)
        S = N(genre="hip hop", replay={"variety": 68}, drums=[(0.0, "kick", 1.0)])
        self.assertIsNone(P.hits(S, ("kick",), SR))                           # an older beat keeps what it had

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


class Warm(unittest.TestCase):
    """Version 72. The bass had a sharp notch wherever the beat crossed zero; after the sampler changed the other tracks it was heard."""

    def tracks(self):
        t = np.arange(SR * 4) / SR
        two = lambda x: np.repeat(np.asarray(x, np.float32)[:, None], 2, 1)
        h, one = t % .5, t % 1.0
        kick = np.sin(2 * np.pi * (52 * h + 9 * (1 - np.exp(-h * 40)))) * np.exp(-h * 14) * .9
        top = np.random.default_rng(5).normal(size=len(t)) * np.exp(-(t % .25) * 60) * .35
        return two(kick + top), two(.6 * np.sin(2 * np.pi * 52 * one) * np.exp(-one * 2) * np.minimum(1, (1 - one) * 50)), two(.25 * np.sin(2 * np.pi * 311 * t))

    def test_the_same_beat_without_the_notches(self):
        d, b, m = self.tracks()
        g = P.warmth(d + b + m, HOW)
        new = P.warm((d, b, m), HOW, SR)
        self.assertLess(float(np.abs(sum(new) - (d + b + m) * g).max()), 2e-6, "the sum is the same sound")
        jump = lambda x: float(np.abs(np.diff(x[:, 0])).max() / np.abs(x).max())
        self.assertGreater(jump(b * g), 8 * jump(b), "the notches")
        self.assertLess(jump(new[1]), 3 * jump(b))
        far = [20 * np.log10(np.sqrt(np.mean(x ** 2)) / np.sqrt(np.mean((y * g) ** 2))) for x, y in zip(new, (d, b, m))]
        self.assertLess(max(far) - min(far), .3, "the balance of the tracks")
        self.assertLess(max(abs(v) for v in far), .8)

    def test_silence_and_a_silent_track(self):
        d, b, m = self.tracks()
        z = np.zeros_like(d)
        self.assertEqual([float(np.abs(x).max()) for x in P.warm((z, z, z), HOW, SR)], [0.0] * 3)
        out = P.warm((d, z, m), HOW, SR)
        self.assertTrue(all(np.isfinite(x).all() for x in out))
        self.assertLess(float(np.abs(out[1]).max()), 1e-3)

    def test_older_beats_keep_theirs(self):
        with open(os.path.join(os.path.dirname(P.__file__), "composer.py"), encoding="utf-8") as fh:
            s = fh.read()
        self.assertEqual(P.SMOOTH, 72)
        self.assertIn('warmed_ = bool(press_) and int((S.replay or {}).get("variety") or 1) >= PRESS_.SMOOTH', s)
        self.assertIn("    elif press_:\n        g_ = PRESS_.warmth(drums + bass + melody, press_)", s)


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
