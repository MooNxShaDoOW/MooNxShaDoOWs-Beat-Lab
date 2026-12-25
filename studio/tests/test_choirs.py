"""Version 43: the choir plays where a genre needs it, behind the others, with a breath - and nowhere else by itself."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402

import choirs as CH  # noqa: E402
import composer as C  # noqa: E402
import styles as SY  # noqa: E402

AV = set(C.INS.SPECS)
V = set(CH.VOICES)
MEL = ("chords", "lead", "counter", "pad", "double", "arp")


def beat(g, st, seed, words="", prefs=None, recent=(), variety=43):
    return C.compose(g, None, None, seed, words, None, 150.0, AV, prefs=prefs or {}, recent=list(recent), style=st, variety=variety)


def of(who):
    return (SY.STYLES[who]["parent"], who) if who in SY.STYLES else (who, "")


def with_one(who, n=1):
    g, st = of(who)
    return [beat(g, st, s) for s in range(1, 300) if CH.sings(g, st, s)[0]][:n] if n > 1 else [beat(g, st, next(s for s in range(1, 300) if CH.sings(g, st, s)[0]))]


class Choirs(unittest.TestCase):
    def test_where_it_belongs(self):
        for who, (share, where) in CH.WHERE.items():
            self.assertTrue(who in C.GENRES or who in SY.STYLES, who)
            self.assertLessEqual(share, .3)                                   # never every second beat
            self.assertIn(where, CH.LOUDER)
            got = sum(bool(CH.sings(*of(who), s)[0]) for s in range(1, 1001)) / 1000
            self.assertAlmostEqual(got, share, delta=.05, msg=who)

    def test_nowhere_else(self):
        for g, st in (("g-funk", ""), ("boom bap", ""), ("lo-fi", ""), ("r&b", ""), ("pop", "house"), ("phonk", "brazilian phonk"), ("trap", "crunk")):
            for s in range(1, 9):
                self.assertFalse(V & set(beat(g, st, s).inst.values()), (g, st, s))

    def test_only_the_background_sings_and_it_is_heard(self):
        for who in CH.WHERE:
            S = with_one(who)[0]
            self.assertEqual([p for p in MEL if S.inst.get(p) in V], ["pad"], who)
            self.assertTrue(S.notes["pad"], who)

    def test_hook_choirs_wait_for_the_hook(self):
        S = with_one("trap")[0]
        for name, a, long in S.sections:
            n = [x for x in S.notes["pad"] if a * S.bar_s - .05 <= x[0] < (a + long) * S.bar_s - .05]
            others = sum(any(a * S.bar_s - .05 <= x[0] < (a + long) * S.bar_s - .05 for x in S.notes.get(p) or ()) for p in MEL if p != "pad")
            if not name.startswith("hook") and others >= 2:
                self.assertFalse(n, name)

    def test_it_breathes(self):
        from types import SimpleNamespace as NS
        S = NS(choir="bed", inst={"pad": "choir"}, bar_s=2.0, sections=[("hook1", 0, 4)], notes={"pad": [(0.0, 60, 4.0, .4), (4.0, 62, 4.0, .4)]})
        CH.settle(S)
        a, b = S.notes["pad"]
        self.assertAlmostEqual(b[0] - (a[0] + a[2]), CH.BREATH, places=6)

    def test_not_two_in_a_row(self):
        for s in range(1, 200):
            self.assertEqual(CH.sings("drill", "", s, [{"inst": {"pad": "choir"}}]), ("", ""))

    def test_the_mixer_wins(self):
        s = next(s for s in range(1, 300) if CH.sings("drill", "", s)[0])
        self.assertFalse(CH.sings("drill", "", s, (), {"choir": 0, "choir_aah": 0})[0])
        self.assertFalse(CH.sings("drill", "", s, (), {"synth_pad": 100})[0])
        self.assertIn("choir", beat("g-funk", "", 3, prefs={"inst": {"pad": {"choir": 100}}}).inst.values())
        self.assertIn("choir", beat("boom bap", "", 3, words="boom bap with a choir").inst.values())

    def test_old_beats_stay_as_they_were(self):
        s = next(s for s in range(1, 300) if CH.sings("drill", "", s)[0])
        self.assertFalse(V & set(beat("drill", "", s, variety=42).inst.values()))


if __name__ == "__main__":
    unittest.main()
