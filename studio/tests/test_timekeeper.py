"""23 Dec (MooNxShaDoOW: "there is still something common with all of my beats something i hear in each and every single beat"): the hat."""
import collections
import unittest

import numpy as np

import _setup  # noqa: F401
import maker_808  # noqa: F401  (loads scipy before the studio puts a stand-in torch in place)
import composer as C
import instruments as I
import timekeeper as TK

try:
    import studio_mcp as S
except Exception:
    S = None
AV = set(I.SPECS) | set(I.SYNTHS)


class Timekeeper(unittest.TestCase):
    def test_every_genre_has_its_own_choice_and_they_change(self):
        for g in C.GENRES:
            self.assertIn(g, TK.FOR)
            last, runs = [], 0
            for sd in range(1, 41):
                k = TK.design(g, sd, last)["kind"]
                runs += bool(last) and last[0] == k
                last = [k] + last
            self.assertGreaterEqual(len(set(last)), 3, g)
            self.assertLessEqual(runs, 5, g)

    def test_same_seed_same_sound(self):
        d = TK.design("trap", 9)
        self.assertEqual(d, TK.design("trap", 9))
        base = np.random.default_rng(1).standard_normal(4000) * np.exp(-np.arange(4000) / 1000)
        self.assertTrue(np.array_equal(TK.sound(d, base), TK.sound(d, base)))

    def test_never_louder_or_sharper_than_the_old_hat(self):
        base = (np.random.default_rng(1).standard_normal(5000) * np.exp(-np.arange(5000) / 1200) * 0.3).astype(np.float32)
        colours = []
        for sd in range(1, 60):
            for g in ("trap", "r&b"):
                d = TK.design(g, sd)
                x = TK.sound(d, base, base if d["kind"] in TK.RECORDED else None)
                self.assertTrue(np.isfinite(x).all())
                self.assertLessEqual(TK._loud(x), TK._loud(base) * 1.07)
                self.assertLessEqual(np.abs(x).max(), np.abs(base).max() * 1.16)
                self.assertLess(abs(x[0]), 1e-3)                               # a soft start: no click
                F = np.abs(np.fft.rfft(x)) ** 2
                colours.append(float((F * np.fft.rfftfreq(len(x), 1 / 44100)).sum() / F.sum()))
        self.assertGreater(np.percentile(colours, 90) / np.percentile(colours, 10), 1.5)

    def test_it_rests_and_the_genre_stays(self):
        kinds = collections.Counter()
        for g in C.GENRES:
            for sd in range(1, 9):
                s = C.compose(g, None, None, sd, "", None, 200.0, AV, prefs={}, recent=[])
                self.assertTrue(0.25 <= s.tk_stat["bars"] <= 0.85, (g, sd, s.tk_stat, s.design["timekeeper"]["place"]))
                self.assertFalse([t for ok, t in s.checks if not ok], (g, sd))
                kinds[s.design["hat_kind"]] += 1
        self.assertGreaterEqual(len(kinds), 8)

    @unittest.skipIf(S is None, "studio not importable here")
    def test_the_dj_touches_change_too(self):
        got = {tuple(sorted(S._fx_pick(sd))) for sd in range(1, 60)}
        self.assertIn((), got)
        self.assertGreaterEqual(len(got), 5)
        self.assertLessEqual(max(map(len, got)), 2)
        S._ADAPT["calm"] = True
        self.addCleanup(S._ADAPT.clear)
        self.assertEqual(S._punchy_target("trap"), -14.0)


class Meeting(unittest.TestCase):
    def test_one_bad_draft_does_not_end_the_meeting(self):
        """His rage / plugg / g-funk job: one draft couldn't be written and all sixteen were thrown away."""
        import team_room as T
        n = iter(range(1, 999))

        def make(sd):
            if sd % 3 == 0:
                raise UnboundLocalError("cannot access local variable 'x'")
            return C.compose("trap", None, None, sd, "", None, 180.0, AV, prefs={}, recent=[])
        self.assertTrue(T.meeting(make, drafts=6, new_seed=lambda: next(n))[0][0].notes)
        with self.assertRaises(UnboundLocalError):
            T.meeting(lambda sd: make(3), drafts=3)


if __name__ == "__main__":
    unittest.main()
