"""Version 55: hip hop's own loop, basses and parts (genre_ways.py, keys.py), and a low end aimed at instrumentals (aims.bare)."""
import collections
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aims
import composer as C
import critic
import genre_ways as GW
import instruments as INS

ALL = set(INS.SPECS) | set(INS.SYNTHS)


def make(seed, variety, genre="hip hop", **more):
    return C.compose(genre, None, None, seed, more.pop("words", ""), None, 90.0, ALL, prefs=more.pop("prefs", {}), recent=[], variety=variety, **more)


class HipHop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new, cls.old = [make(700 + 31 * i, 55) for i in range(24)], [make(700 + 31 * i, 54) for i in range(24)]

    def held(self, L):
        return sum(S.design["chords"] == "held" for S in L)

    def test_the_loop_is_struck_not_held(self):
        self.assertGreater(self.held(self.old), 12)
        self.assertLess(self.held(self.new), 11)

    def test_every_way_still_comes(self):
        self.assertGreaterEqual(len({S.design["chords"] for S in self.new}), 3)

    def test_the_bass_is_rarely_a_moog(self):
        n = collections.Counter(S.inst["bass"] for S in self.new)
        self.assertLess(n["moog_bass"], 6)
        self.assertGreaterEqual(len(n), 3)

    def test_an_instrument_that_was_asked_for_wins(self):
        for S in (make(5 + i, 55, words="electric piano chords") for i in range(3)):
            self.assertTrue(any(str(v).startswith(("epiano", "wurli")) for v in S.inst.values()), S.inst)

    def test_the_mixer_wins(self):
        S = make(9, 55, prefs={"inst": {"bass": {"moog_bass": 100}}})
        self.assertEqual(S.inst["bass"], "moog_bass")

    def test_other_genres_and_styles_are_left_alone(self):
        self.assertEqual(GW.bed("", 55, "r&b"), {})
        self.assertEqual(GW.low("modern west coast", 55, "hip hop"), {})
        self.assertEqual(GW.bed("", 54, "hip hop"), {})
        self.assertEqual(GW.part("lead", "", 54, "hip hop", "piano"), 1.0)

    def test_the_drums_stand_in_front(self):
        self.assertAlmostEqual(GW.behind(self.new[0]), 10 ** (-GW.BACK_55["hip hop"] / 20))
        self.assertEqual(GW.behind(self.old[0]), 1.0)
        self.assertEqual(GW.behind(make(3, 55, "trap")), 1.0)

    def test_the_same_seed_plays_the_same_beat(self):
        a, b = make(77, 55), make(77, 55)
        self.assertEqual((a.inst, a.notes), (b.inst, b.notes))


class LowEnd(unittest.TestCase):
    def test_a_record_with_a_singer_is_moved_towards_the_instrumentals(self):
        for g in ("trap", "drill", "g-funk", "pop"):
            (a, b), _ = aims.BARE[g]
            self.assertGreater(aims.bare(g, a), a + .05, g)
        self.assertLess(aims.bare("hip hop", .87), .80)

    def test_the_order_of_the_records_stays(self):
        for g, ((a, b), _) in aims.BARE.items():
            v = [aims.bare(g, a + (b - a) * i / 6) for i in range(7)]
            self.assertEqual(v, sorted(v), g)
            self.assertTrue(all(.3 <= x <= .92 for x in v), (g, v))

    def test_a_genre_without_instrumentals_stays(self):
        for g in ("r&b", "lo-fi", "plugg", "house"):
            self.assertEqual(aims.bare(g, .5), .5)

    def test_the_judge_uses_the_same_low_end(self):
        old, new = critic.genre_mix_target("g-funk", 54), critic.genre_mix_target("g-funk", 55)
        if not old:
            self.skipTest("no measured songs here")
        self.assertAlmostEqual(new["bass"], aims.bare("g-funk", old["bass"]))
        self.assertEqual(old, critic.genre_mix_target("g-funk"))
        lo, hi = new["bass_ok"]
        said = lambda T, b: [x for x in critic._mix_notes(dict(new, bass=b), T, "")[0] if "low end" in x]
        self.assertFalse(said(new, lo) or said(new, hi))
        self.assertTrue(said(new, lo - .2) and said(dict(new, bass=.4, bass_ok=None), hi))


if __name__ == "__main__":
    unittest.main()
