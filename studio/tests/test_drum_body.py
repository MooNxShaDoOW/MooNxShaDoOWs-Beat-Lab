"""Version 51: every beat's kick, snare and clap have an inside of their own, at the level and length they always had."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import drum_body as B  # noqa: E402
import maker_drums as MD  # noqa: E402
import oneoff as O  # noqa: E402
import tuning as T  # noqa: E402

SR = B.SR


def kit():
    t = np.arange(int(.3 * SR)) / SR
    return (.9 * np.sin(2 * np.pi * 55 * t) * np.exp(-t / .09)).astype(np.float32)


class Body(unittest.TestCase):
    def test_before_51_nothing_new(self):
        with T.as_of(50):
            d = MD.design("trap", 5)
        self.assertNotIn("body", d["kick"])
        for p in ("kick", "snare", "clap"):
            self.assertFalse({"body2", "palm", "in"} & set(d[p]))

    def test_the_rest_of_the_drum_keeps_its_dice(self):
        with T.as_of(50):
            a = MD.design("trap", 5)
        with T.as_of(51):
            b = MD.design("trap", 5)
        for p in a:
            self.assertEqual(a[p], {k: b[p][k] for k in a[p]})

    def test_same_beat_same_drum(self):
        with T.as_of(51):
            a, b = MD.design("g-funk", 9), MD.design("g-funk", 9)
        self.assertEqual(a, b)
        np.testing.assert_array_equal(MD.kick(a["kick"], kit()), MD.kick(b["kick"], kit()))

    def test_every_real_stroke_is_there_and_starts_at_once(self):
        for p in ("kick", "snare"):
            S = B.strokes(p)
            self.assertEqual(set(S), set(B.NAMES[p] + B.NAMES_67[p]))            # (the older 16 for older beats, 48 more from version 67)
            for n, x in S.items():
                self.assertLess(int(np.argmax(np.abs(x) > .3 * np.abs(x).max())), .015 * SR, n)

    def test_level_and_peak_stay(self):
        real = kit()
        with T.as_of(51):
            for g, st in (("trap", ""), ("boom bap", ""), ("r&b", "neo soul"), ("house", "house"), ("pop", "")):
                for s in range(6):
                    for p in ("kick", "snare", "clap"):
                        x = getattr(MD, p)(MD.design(g, s, 2, (), st)[p], real)
                        self.assertTrue(np.isfinite(x).all())
                        self.assertLessEqual(np.abs(x).max(), 1.16 * np.abs(real).max())
                        if p == "kick":
                            self.assertLess(abs(20 * np.log10(MD._rms(x) / MD._rms(real))), 2.6, (g, st, s))

    def test_without_the_file_the_kit_plays(self):
        old, B._CACHE = B._CACHE, {"": {}}
        try:
            with T.as_of(51):
                d = MD.design("hip hop", 3)["kick"]
            self.assertGreater(np.abs(MD.kick(d, kit())).max(), .1)
        finally:
            B._CACHE = old

    def test_an_808_kick_stays_a_sine(self):
        with T.as_of(51):
            for s in range(60):
                k = MD.design("plugg", s)["kick"]
                if k["name"] == "eight":
                    self.assertLessEqual(max(k["body"][x] for x in ("skin", "air", "knock")), .13)
                    self.assertIn(k["body"]["bend"], ("snap", "glide"))

    def test_the_next_kick_is_another_one(self):
        def nearest(v):
            H, out = [], []
            with T.as_of(v):
                for i in range(5):
                    d = O.design("g-funk", 300 + i, {"kick": list(H)}, None, "", i)
                    H.insert(0, d["heard"]["kick"])
                    out.append(B.ear(MD.kick(d["kick"], kit())))
            return np.median([min(O.apart(a, b) for j, b in enumerate(out) if j != i) for i, a in enumerate(out)])
        self.assertGreater(nearest(51), 1.1 * nearest(50))

    def test_it_can_be_turned_per_genre(self):
        old = T._data.copy()
        try:
            with T.as_of(51):
                a = MD.design("trap", 5)["kick"]
                T.data()
                T._data["d"] = dict(T._data["d"], changes=T._data["d"]["changes"] + [{"key": "drum.real", "who": "trap", "since": 51, "value": 0, "why": ""},
                                                                                     {"key": "drum.body", "who": "trap", "since": 51, "value": 0, "why": ""}])
                b, c = MD.design("trap", 5)["kick"], MD.design("drill", 5)["kick"]
            self.assertGreater(a["in"]["share"], 0)
            self.assertEqual((b["in"]["share"], b["body"]["skin"], b["body"]["knock"]), (0, 0, 0))
            self.assertGreater(c["in"]["share"], 0)
        finally:
            T._data.clear()
            T._data.update(old)


class BehindTheSnare(unittest.TestCase):
    """Version 52: a long clap and a chord right behind the snare made one sound, and it was in nearly every g-funk beat."""
    def test_no_stroke_is_glued_to_the_snare(self):
        import gfunk_play as G
        near = 0
        with T.as_of(52):
            for s in range(60):
                f = G.figure(s, ("clavinet", "wah_guitar", "guitar")[s % 3])
                on = {x[0] for b in f["bars"] for x in b}
                self.assertFalse(on & {5, 13}, s)
                near += bool(on & {6, 14})
        self.assertLess(near, 30)

    def test_the_clap_is_crisp(self):
        with T.as_of(52):
            for g, most in (("g-funk", .085), ("trap", .14), ("pop", .14)):
                for s in range(3):
                    d = O.design(g, s)
                    self.assertLessEqual(d["clap"]["len"], most)
            self.assertLessEqual(O.design("g-funk", 4)["snare"]["len"], .13)


if __name__ == "__main__":
    unittest.main()
