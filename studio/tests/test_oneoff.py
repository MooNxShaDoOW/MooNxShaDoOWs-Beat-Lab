"""24 Dec, variety 32: every beat's percussion is its own (oneoff.py)."""
import itertools
import json
import unittest

import _setup  # noqa: F401
import numpy as np
import composer as C
import oneoff as O


class OneOff(unittest.TestCase):
    def test_forty_beats_never_share_a_sound(self):
        seen, ds, g = {}, [], list(O.FOR)
        for i in range(33):
            d = O.design(g[i % len(g)], i + 1, seen)
            ds.append(d)
            for p, h in d["heard"].items():
                seen.setdefault(p, []).insert(0, h)
        for p, least in (("hat", 4.5), ("ohat", 3.0), ("rim", 3.0), ("snare", 2.5), ("clap", 2.0), ("kick", 1.2)):
            self.assertGreater(min(O.apart(a["heard"][p], b["heard"][p]) for a, b in itertools.combinations(ds, 2)), least, p)
        self.assertGreater(len({d["hat"]["kind"] for d in ds}), 9)

    def test_same_beat_same_sounds_and_it_can_be_saved(self):
        a, b = O.design("trap", 5), O.design("trap", 5)
        self.assertEqual(a, b)
        k = json.loads(json.dumps(a))
        np.testing.assert_array_equal(O.stroke(a["hat"], 3), O.stroke(k["hat"], 3))

    def test_strokes_are_soft_quiet_and_never_two_alike(self):
        base = np.random.default_rng(1).standard_normal(5292).astype(np.float32) * np.exp(-np.arange(5292) / 900).astype(np.float32) * .3
        for i in range(40):
            d = O.design("hip hop", i + 1)["hat"] if i < 6 else O.idea(__import__("random").Random(i), list(O.FOR)[i % 11])
            t = O.takes(d, base, 5)
            self.assertTrue(all(np.isfinite(x).all() and np.abs(x).max() <= 1.16 * np.abs(base).max() for x in t), d)
            self.assertLess(np.abs(np.diff(t[0][:3])).max(), .1)
            self.assertGreater(np.abs(t[0] / np.abs(t[0]).max() - t[1] / np.abs(t[1]).max()).max(), .02, d)

    def test_his_timekeeper_choice_wins(self):
        for his, kinds in O.HIS.items():
            for s in range(1, 5):
                self.assertIn(O.design("trap", s, None, his)["hat"]["kind"], kinds)

    def test_without_the_recordings_it_builds_its_own(self):
        keep, O.DIR = O.DIR, "/nowhere"
        O._CACHE.clear()
        try:
            for s in range(1, 9):
                d = O.design("boom bap", s)
                self.assertNotIn(d["hat"]["kind"], O.FAMILY)
                self.assertGreater(np.abs(O.stroke(d["hat"])).max(), .9)
        finally:
            O.DIR = keep
            O._CACHE.clear()

    def test_the_kit_comes_in_at_different_places(self):
        ways, last = [], []
        for s in range(1, 34):
            S = C.compose(list(O.FOR)[s % 11], None, None, s * 7, "", None, 60.0, None, prefs={}, recent=[{"design": {"enters": w}} for w in last])
            w = S.design.get("enters")
            if w:
                self.assertNotIn(w, last[:3])
                last.insert(0, w)
                ways.append(w)
            self.assertTrue(all(d[0] >= 0 for d in S.drums))
        self.assertGreater(len(set(ways)), 4)
        S = C.compose("trap", None, None, 7, "", None, 60.0, None, prefs={}, recent=[], variety=31)
        self.assertIsNone(S.design.get("enters"))



class NoFizz(unittest.TestCase):
    def test_a_made_clap_is_no_brighter_than_a_real_one(self):
        import numpy as np
        import oneoff as O
        r = np.random.default_rng(1)
        t = np.arange(8000) / 44100
        real = O._filt(r.standard_normal(8000), 900, 3000, 1) * np.exp(-t / .03)
        x = O._filt(r.standard_normal(8000), 1000, 9000, 1) * np.exp(-t / .06)
        y = O.tame(x, real)
        self.assertLessEqual(O._air(y), 1.1 * O._air(real))
        self.assertGreater(O._loud(y), .3 * O._loud(x))
        self.assertTrue(np.allclose(O.tame(real, real), real, atol=1e-6))


class BothEars(unittest.TestCase):
    """25 Dec (MooNxShaDoOW: "make sure sound support headsets so no left channel only sound")."""
    def test_a_note_that_leans(self):
        import numpy as np
        import composer as C
        t = np.arange(66150) / 44100
        w = np.sin(2 * np.pi * 440 * t) * np.exp(-2 * t)
        for a, b in ((1, .1), (.1, 1), (1, 0.4), (1, 0), (0, 1), (1, .01)):
            x = np.stack([a * w, b * w], 1).astype(np.float32)
            y = C.both_ears(x, 3.0)
            e, f = (x ** 2).sum(0), (y ** 2).sum(0)
            self.assertLessEqual(abs(10 * np.log10(f[0] / f[1])), 3.1)
            self.assertAlmostEqual(10 * np.log10(f.sum() / e.sum()), 0, delta=.7)    # about as loud as it was
        x = np.stack([w, .9 * w], 1).astype(np.float32)
        self.assertIs(C.both_ears(x, 3.0), x)                                 # nothing to do: not touched


if __name__ == "__main__":
    unittest.main()
