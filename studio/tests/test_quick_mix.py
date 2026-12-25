"""A beat that is mixed twice is played once, and silence costs nothing: quicker, and every sample is the same."""
import copy
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

import composer as C  # noqa: E402
import hush  # noqa: E402
import in_place as P  # noqa: E402
import instruments as I  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Hush(unittest.TestCase):
    def sound(self):
        x = np.zeros((60000, 2), np.float32)
        x[:3000] = np.random.default_rng(2).standard_normal((3000, 2)) * .1
        x[40000:40100] = 1e-41                                                # (the quietest samples a file can hold)
        x[50000:51000, 0] = .2
        return x

    def test_every_sample_is_the_same(self):
        from scipy.signal import lfilter
        x = self.sound()
        for fc in (25.0, 300.0, 3000.0, 9000.0):
            k = float(np.exp(-2 * np.pi * fc / 44100))
            a, b = (f([1 - k], [1, -k], x, axis=0).astype(np.float32) for f in (lfilter, hush.lfilter))
            self.assertTrue(np.array_equal(a, b), fc)
        w = 2 * np.pi * 300 / 44100
        al, c = np.sin(w) / 1.4142, np.cos(w)
        two = [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
        a, b = (f(np.array(two[0]) / two[1][0], np.array(two[1]) / two[1][0], x, axis=0).astype(np.float32) for f in (lfilter, hush.lfilter))
        self.assertTrue(np.array_equal(a, b))

    def test_the_program_counts_as_before_afterwards(self):
        tiny = np.full(4, 1e-310)
        hush.lfilter([.5], [1, -.5], self.sound(), axis=0)
        self.assertTrue((tiny * .5 > 0).all())
        with self.assertRaises(Exception):
            hush.lfilter([.5], [], self.sound(), axis=0)
        self.assertTrue((tiny * .5 > 0).all())


class PlayedOnce(unittest.TestCase):
    def test_a_part_turned_down_twice(self):
        av = set(I.SPECS) | set(I.SYNTHS)
        song = C.compose("g-funk", None, None, 5, "", None, 40.0, av, prefs={}, recent=[], variety=47)
        part = next(k for k in ("arp", "lead", "chords") if song.notes.get(k))
        got = []
        for keep in (0.0, C.KEEP_PLAYED_S):
            S, played = copy.deepcopy(song), []
            less = mock.Mock(side_effect=[{part: .8}, {part: .9}, {}])
            real = C._producer_part
            with mock.patch.object(C, "KEEP_PLAYED_S", keep), mock.patch.object(P, "less", less), \
                    mock.patch.object(C, "_producer_part", side_effect=lambda S_, p, *a: (played.append(p), real(S_, p, *a))[1]):
                out = C.render(S, os.path.join(HERE, "samples"))
            got.append((out, S, played))
        (a, Sa, pa), (b, Sb, pb) = got
        if not pa:
            self.skipTest("no instruments here")
        self.assertEqual(S.place_error, "")
        self.assertEqual(Sb.turns, 2)
        self.assertAlmostEqual(Sb.turned_down[part], .72)
        self.assertEqual(len(pa), 3 * len(pb))
        for k in ("mix", "drums", "bass", "melody"):
            self.assertTrue(np.array_equal(a[k], b[k]), k)
        self.assertEqual(a["used"], b["used"])
        self.assertEqual(Sa.producer_mix, Sb.producer_mix)


if __name__ == "__main__":
    unittest.main()