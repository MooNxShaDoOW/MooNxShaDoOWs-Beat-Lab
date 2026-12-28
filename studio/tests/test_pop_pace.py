"""24 Dec, variety 34 (MooNxShaDoOW on a pop beat at 124: "dosent sound natural at all almost glitched"): a fast beat's tune is written in eighths, and pop's
foot is steady."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import instruments as I  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(seed, **k):
    return C.compose("pop", None, None, seed, "", None, 150.0, AV, prefs={}, recent=[], **k)


class Pace(unittest.TestCase):
    def test_a_tune_people_could_sing(self):
        for s in range(14):
            S = beat(s * 31 + 2)
            for a, n in [(b, n) for k, b, n in S.sections if k.startswith("hook")]:
                t = sorted({round(x[0], 3) for x in S.notes["lead"] if a * S.bar_s - .02 <= x[0] < (a + n) * S.bar_s - .02})
                quick = [y - x < .14 for x, y in zip(t, t[1:])]
                self.assertFalse(any(p and q for p, q in zip(quick, quick[1:])), (s, S.bpm))

    def test_the_foot_is_steady(self):
        for s in range(14):
            S = beat(s * 31 + 2, variety=48)                                  # (from version 49 each kind of pop has its own foot: test_pop_49.py)
            for k in ("kick", "kick_verse"):
                line = set(S.design["groove"][k])
                self.assertTrue({0, 8, 16, 24} <= line, (s, k, line))
            self.assertTrue(all(x % 6 == 0 for x in S.design["groove"]["hats"]))
            ks = sorted(x[0] for x in S.drums if x[1] == "kick")
            self.assertLess(sum(b - a < .15 for a, b in zip(ks, ks[1:])), .02 * len(ks) + 1)

    def test_one_drummer_not_two(self):
        import oneoff as O
        for s in range(10):
            S = beat(s * 31 + 2)
            odd = [x for x in S.drums if x[1] == "hat" and round((x[0] % S.bar_s) / S.bar_s * 16) % 2]
            self.assertLess(len(odd), .1 * sum(x[1] == "hat" for x in S.drums) + 2, s)
        for g in C.GENRES:
            for s in range(4):
                c = O.design(g, s * 7 + 1)["clap"]
                self.assertLessEqual((c["hands"] - 1) * c["gap"], 30.1, (g, c))

    def test_a_beat_made_before_is_the_same(self):
        a, b = beat(33, variety=33), beat(33, variety=33)
        self.assertEqual(a.notes, b.notes)
        self.assertEqual(getattr(a, "tune_bars", 1), 1)


if __name__ == "__main__":
    unittest.main()
