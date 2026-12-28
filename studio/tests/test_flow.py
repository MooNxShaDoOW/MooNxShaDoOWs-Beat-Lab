"""flow.py: verses of one length, and a groove that isn't stopped again and again (version 53)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import chord_ways as W
import composer as C
import flow as F
import instruments as I
import tuning as T

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, v=53):
    return C.compose(g, None, None, seed, "", None, 210.0, AV, prefs={}, recent=[], variety=v, form_hist={"all1": [], "g3": [], "seen": []})


class Form(unittest.TestCase):
    def test_verses_are_as_long_as_each_other(self):
        secs = [("intro", 4), ("verse1", 8), ("hook1", 8), ("verse2", 12), ("hook2", 8), ("verse3", 16), ("bridge", 8), ("hook3", 8), ("outro", 4)]
        out = F.even(secs, 2.76, 210, 1)
        self.assertEqual(len({n for k, n in out if k.startswith("verse")}), 1)
        self.assertEqual([x for x in out if not x[0].startswith("verse")], [x for x in secs if not x[0].startswith("verse")])
        self.assertGreaterEqual(sum(n for _, n in out[:2]) * 2.76, 30)

    def test_what_is_even_stays(self):
        secs = [("intro", 4), ("verse1", 16), ("hook1", 8), ("verse2", 16), ("hook2", 8), ("outro", 4)]
        self.assertEqual(F.even(secs, 2.7, 200, 1), secs)


class Groove(unittest.TestCase):
    def test_no_verse_stops_twice_and_no_beat_all_the_time(self):
        for g in ("boom bap", "hip hop", "g-funk", "trap", "phonk"):
            for s in (3, 14, 27):
                S = beat(g, s)
                mid = [h for h in F.holes(S) if not h[2]]
                self.assertLessEqual(len(mid), 2 if g in F.SHOW else 1, (g, s, mid))

    def test_hooks_are_not_touched(self):
        for s in (3, 14):
            S = beat("boom bap", s)
            h = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
            if len(h) > 1 and h[0][1] == h[1][1]:
                a, b = (sorted((round(x[0] - q[0] * S.bar_s, 2), x[1]) for x in S.drums if q[0] * S.bar_s - .03 <= x[0] < (q[0] + q[1]) * S.bar_s - .03) for q in h[:2])
                self.assertEqual(a, b)


class Guitar(unittest.TestCase):
    def test_a_plain_guitar_goes_through_no_swirl(self):
        with T.as_of(53):
            seen = {W.choose(s, "boom bap", "guitar_acoustic")["look"] for s in range(80)}
        self.assertLessEqual(seen, {"clean", "dusty", "filter"})


if __name__ == "__main__":
    unittest.main()
