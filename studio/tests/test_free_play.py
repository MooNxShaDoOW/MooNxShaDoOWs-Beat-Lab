"""Version 57: instruments rise and fall by themselves; only the rare peak is caught, and nobody hears it."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import composer as C

S = N(seed=7, bar_s=2.0, sections=[("verse1", 0, 8), ("hook1", 8, 8), ("verse2", 16, 8), ("hook2", 24, 8)])


class Breath(unittest.TestCase):
    def test_hooks_breathe_alike_and_notes_do_not(self):
        self.assertEqual(C._breath(S, "lead", 17.0, 64, 1.5), C._breath(S, "lead", 49.0, 64, 1.5))
        self.assertGreater(len({C._breath(S, "lead", 16.0 + i, 60 + i, 1.0) for i in range(8)}), 6)

    def test_a_held_note_grows_and_eases_off_without_a_jump(self):
        y = np.ones((C.SR, 2), np.float32)
        z = C._articulate(y, {"swell": (-4.0, .4, -5.0)})[:, 0]
        self.assertAlmostEqual(float(z.max()), 1.0, 2)
        self.assertLess(float(z[0]), .68)
        self.assertLess(float(z[-1]), .6)
        self.assertLess(float(np.abs(np.diff(z)).max()), 1e-3)


class Line(unittest.TestCase):
    def test_strong_notes_stand_out_and_hooks_are_alike(self):
        self.assertEqual(C._line(.6, .6, 17.0, 64, S), C._line(.6, .6, 49.0, 64, S))
        mean = lambda v: np.mean([C._line(v, .6, 16.0 + i / 2, 64, S) for i in range(12)])
        self.assertGreater(mean(.75), 1.25 * mean(.5))
        self.assertLessEqual(max(C._line(1.0, .3, i / 2, 60, S) for i in range(30)), 1.25)


class Free(unittest.TestCase):
    def test_a_normal_line_is_left_alone_and_a_rare_peak_is_caught(self):
        t = np.arange(20 * C.SR) / C.SR
        x = np.repeat((np.sin(2 * np.pi * 300 * t) * (.4 + .25 * np.sin(2 * np.pi * .3 * t)))[:, None], 2, 1).astype(np.float32)
        x[5 * C.SR:5 * C.SR + 9000] *= 3
        old, new = (np.asarray(C._glue(x, *w, gain_only=True)).reshape(-1) for w in ((75, 3.0, .006, .12), (96, 2.5, .012, .16)))
        self.assertGreater(float(np.mean(old < .95)), 5 * float(np.mean(new < .95)))
        self.assertLess(float(np.mean(new < .95)), .04)
        self.assertLess(float(new[5 * C.SR + 6000]), .8)


class Room(unittest.TestCase):
    def test_who_gets_room(self):
        import density as D
        self.assertEqual([D.room("pop", "lead", 56), D.room("pop", "lead", 57), D.room("pop", "chords", 57), D.room("phonk", "chords", 57)], [0.0, 6.0, 3.0, 0.0])

    def test_a_held_note_is_not_pushed_against_a_ceiling(self):
        import density as D
        t = np.arange(8 * C.SR) / C.SR
        x = np.repeat((.3 * np.sin(2 * np.pi * 300 * t) * (.6 + .4 * np.sin(2 * np.pi * .5 * t)))[:, None], 2, 1).astype(np.float32)
        bent = lambda more: float(np.abs(D.fuller(x, D.way("pop")[0] + more, C.SR) - x).max())
        self.assertLess(bent(6.0), .45 * bent(0.0))


if __name__ == "__main__":
    unittest.main()
