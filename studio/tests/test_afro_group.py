"""Version 60: afro house is drummed by a group (toms between the kicks, a second hand drum answers); hip hop's chords are struck, not held."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C
import genre_ways as GW
import house as H
import instruments as I

AV = set(I.SPECS) | set(I.SYNTHS)
make = lambda g, i, v=60, style=None: C.compose("pop" if g in H.STYLES else g, None, None, 700 + 37 * i, "", None, 100.0, AV, prefs={}, recent=[], variety=v, style=g if g in H.STYLES else None)


class Group(unittest.TestCase):
    def test_toms_lie_between_the_kicks_and_off_the_clap(self):
        for toms in H.TOMS:
            self.assertFalse([s for s, _, _ in toms if s % 4 == 0])
        for i in range(30):
            g = H.group(i, ((3, .7), (6, .5)), "conga")
            self.assertFalse(set(g["toms"]) & set(g["answer"]))
            self.assertNotEqual(g["second"], "conga")
        self.assertEqual(H.group(4, (), "conga"), H.group(4, (), "conga"))
        self.assertGreater(len({str(H.group(i, (), "conga")["toms"]) for i in range(20)}), 3)

    def test_who_struck(self):
        S = N(bar_s=2.0, design={"group": {"toms": {"7": (.7, "low"), "26": (.5, "mid")}, "answer": {"21": .5}}})
        at = lambda s, sw=0: s * .125 + sw * .125
        self.assertEqual([H.who(S, at(7, .1)), H.who(S, at(26)), H.who(S, at(21)), H.who(S, at(3)), H.who(S, at(7 + 32, .12))], ["low", "mid", "second", None, "low"])
        self.assertIsNone(H.who(N(bar_s=2.0, design={}), 0))

    def test_only_afro_house_from_60_on(self):
        S = make("afro house", 1)
        self.assertTrue(S.design.get("group"))
        self.assertTrue({"low", "second"} & {H.who(S, t) for t, p, _ in S.drums if p == "perc"})
        self.assertFalse(make("afro house", 1, 59).design.get("group"))
        self.assertFalse(make("deep house", 1).design.get("group"))


class Struck(unittest.TestCase):
    def test_nothing_that_is_held_plays_hip_hops_chords(self):
        held = {"strings", "organ", "organ_soft", "synth_pad", "analog_pad", "glass_pad"}
        self.assertFalse([S.inst["chords"] for S in (make("hip hop", i) for i in range(10)) if S.inst["chords"] in held])
        self.assertNotIn("organ", GW.bed("", 59, "hip hop"))


if __name__ == "__main__":
    unittest.main()
