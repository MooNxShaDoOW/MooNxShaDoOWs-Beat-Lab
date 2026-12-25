"""The song length is a mark to land near, and a beat longer than five minutes is background music without hooks."""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
import composer as C
import story as ST
import wishes as WI
from test_story import AV


def beat(genre, length, seed=3, variety=47, **rules):
    return C.compose(genre, None, None, seed, "", None, float(length), AV, prefs={"rules": dict(rules, length=length)}, recent=[],
                     form_hist={"all1": [], "g3": [], "seen": []}, variety=variety)


def bars(S):
    f = max(1, int(round(S.bpm / S.felt)))
    return [(k.rstrip("0123456789"), n / f) for k, _, n in S.sections]


class Length(unittest.TestCase):
    def test_it_lands_near_and_no_section_is_stretched(self):
        for g in ("phonk", "trap", "g-funk", "pop", "lo-fi", "r&b"):
            for want in (120, 150, 210, 300):
                S = beat(g, want, seed=want + 1, hooks=2)
                self.assertLess(abs(S.duration - want), max(18, .12 * want), (g, want, S.duration, S.sections))
                for k, n in bars(S):
                    self.assertIn(n, (2, 4, 6, 8, 12, 16, 20, 24), (g, want, k, n))

    def test_a_bridge_that_was_asked_for_stays(self):
        for g in ("trap", "phonk", "pop", "g-funk"):
            for sd in (1, 2, 3):
                self.assertIn("bridge", [k for k, _ in bars(beat(g, 120, seed=sd, bridge=True))], g)

    def test_hooks_stay_alike(self):
        for g in ("phonk", "trap", "crunk"):
            S = beat(g, 120, seed=1)
            self.assertEqual(len({n for k, n in bars(S) if k == "hook"}), 1, (g, S.sections))

    def test_past_five_minutes_there_are_no_hooks(self):
        for g in ("g-funk", "trap", "lo-fi", "pop"):
            at, over = beat(g, ST.HOOKS_UNTIL, hooks=3), beat(g, ST.HOOKS_UNTIL + 15, hooks=3)
            self.assertIn("hook", [k for k, _ in bars(at)], g)
            self.assertNotIn("hook", [k for k, _ in bars(over)], g)
            long_ = beat(g, ST.LONGEST, hooks=3)
            self.assertLess(abs(long_.duration - ST.LONGEST), 30, g)

    def test_a_long_beat_keeps_moving(self):
        for g in ("g-funk", "lo-fi", "r&b"):
            S = beat(g, 600, seed=7)
            sets = [tuple(p for p in ST.MEL if ST._on(S, p, b * S.bar_s, (b + n) * S.bar_s)) for k, b, n in S.sections if k.startswith("verse")]
            self.assertTrue(all(sets), g)
            self.assertFalse(any(a == b for a, b in zip(sets, sets[1:])), (g, sets))

    def test_older_beats_keep_their_hooks_and_length(self):
        S = beat("trap", 360, variety=46, hooks=2)
        self.assertIn("hook", [k for k, _ in bars(S)])
        self.assertIsNone((S.design or {}).get("drift"))

    def test_a_long_beat_fits_the_memory(self):
        import speed
        self.assertEqual(speed.fits(210, 2.0), 210)                           # (a normal beat is never touched)
        self.assertEqual(speed.fits(600, 12.0), 600)
        self.assertTrue(ST.HOOKS_UNTIL < speed.fits(600, 5.0) < 600)
        self.assertEqual(speed.fits(600, 1.0), 315)

    def test_every_place_knows_the_same_limits(self):
        ui = open(os.path.join(os.path.dirname(HERE), "app", "ui", "mixer.js"), encoding="utf-8").read()
        self.assertEqual(float(re.search(r"MX_HOOKS_UNTIL = (\d+)", ui).group(1)), ST.HOOKS_UNTIL)
        self.assertIn(f'max="{int(ST.LONGEST)}" step="15"', ui)
        self.assertEqual(WI.MAX_LEN, ST.LONGEST)
        self.assertEqual(C.clean_rules({"length": ST.LONGEST})["length"], ST.LONGEST)
        says = re.search(r'MX_LONG_SAYS = "([^"]+)"', ui).group(1)
        tr = open(os.path.join(os.path.dirname(HERE), "app", "ui", "i18n.js"), encoding="utf-8").read()
        self.assertIn(f'"{says}": [', tr)


class Judge(unittest.TestCase):
    def test_a_style_written_with_a_steady_kick_is_not_blamed_for_it(self):
        import critic
        import styles
        for st, x in styles.STYLES.items():
            steady = 0
            for sd in range(1, 9):
                S = C.compose(x["parent"], None, None, sd, "", None, 120.0, AV, prefs={}, recent=[], style=st)
                if not 110 <= S.bpm <= 135:
                    continue
                b, n = S.bar_s / 4, max(1, S.n_bars)
                hits = [round((t % S.bar_s) / b * 2) / 2 % 4 for t, p, *_ in S.drums if p == "kick"]
                steady += all(hits.count(q) >= .6 * n for q in range(4))
            if steady >= 2:
                self.assertIn(st, critic.FLOOR_STYLES)


if __name__ == "__main__":
    unittest.main()
