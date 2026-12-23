"""24 Dec: 'what was that sound at the start of the hook?' - one made-up crash on every section of every beat. Variety 27: recorded
cymbals, picked per beat, only where a drummer would hit one, softer, and the same in every hook."""
import collections
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C


class Crash(unittest.TestCase):
    def test_few_soft_and_the_same_in_every_hook(self):
        for g, most in (("r&b", 8), ("hip hop", 8), ("trap", 14), ("boom bap", 8)):
            modes, sounds = collections.Counter(), set()
            for i in range(14):
                S = C.compose(g, None, None, i * 17 + 3, "", None, 130.0, None, prefs={}, recent=[], variety=27)
                gr = S.design["groove"]
                cr = [(t, v) for t, p, v in S.drums if p == "crash"]
                modes[gr["crash"]] += 1
                sounds.add(gr["crash_sound"])
                self.assertLessEqual(len(cr), most, (g, i, gr["crash"]))
                self.assertTrue(all(v <= 0.6 for _, v in cr))
                if gr["crash"] == "none":
                    self.assertFalse(cr)
                hooks = [[round(v, 2) for t, v in cr if abs(t - b0 * S.bar_s) < 0.02] for n, b0, _ in S.sections if n.startswith("hook")]
                self.assertEqual(len({tuple(h) for h in hooks}), 1, (g, i, hooks))
            self.assertGreaterEqual(len(modes), 2, g)
            self.assertGreaterEqual(len(sounds), 3, g)

    def test_older_beats_keep_their_crash(self):
        S = C.compose("r&b", None, None, 5, "", None, 130.0, None, prefs={}, recent=[], variety=26)
        self.assertNotIn("crash_sound", S.design["groove"])

    def test_the_recorded_cymbals_are_shipped(self):
        d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "samples", "studio_built", "cymbals")
        for c in C.CRASHES:
            self.assertTrue(os.path.exists(os.path.join(d, f"crash_{c}.wav")), c)


if __name__ == "__main__":
    unittest.main()
