"""Version 58: a bass with only its deepest part gets its octave, the notes that have a body stay as they are, and it gets no louder."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import aims as A

SR = 44100


def beat(v=58, **k):
    return N(**dict(dict(replay={"variety": v}, genre="hip hop", feel={}, design={}), **k))


def tone(f, s=2.0):
    t = np.arange(int(s * SR)) / SR
    return np.repeat((np.sin(2 * np.pi * f * t) * .5 * np.minimum(1, np.minimum(t, s - t) / .05))[:, None], 2, 1).astype(np.float32)


class Body(unittest.TestCase):
    def test_who(self):
        self.assertEqual(A.body(beat()), (-5.8, -4.9))
        self.assertEqual(A.body(beat(genre="pop", design={"style": "dance pop"}))[0], -2.0)
        for S in (beat(57), beat(remix=True), beat(feel={"drive": "clean"}), beat(genre="polka"), beat(replay={"variety": 58, "follow": {"like": True}})):
            self.assertIsNone(A.body(S))

    def test_never_past_the_middle_of_the_real_ones(self):
        for low, mid in A.BODY.values():
            self.assertLessEqual(low, mid)
            self.assertLessEqual(min((low + mid) / 2, low + 1.5), mid)

    def test_a_deep_note_gets_its_octave_and_no_louder(self):
        y = tone(45)
        z = A.fuller(y, *A.octave(y, SR), .5)
        self.assertGreater(A.body_db(z, SR), A.body_db(y, SR) + 15)
        self.assertAlmostEqual(float(np.sqrt(np.mean(z ** 2) / np.mean(y ** 2))), 1.0, 1)
        P = np.abs(np.fft.rfft(z[:, 0]))
        fr = np.fft.rfftfreq(len(z), 1 / SR)
        self.assertAlmostEqual(float(fr[70 + np.argmax(P[(fr >= 35) & (fr < 500)][70:])] + 35), 90, delta=1.5)

    def test_a_note_with_a_body_stays(self):
        y = tone(98)
        self.assertLess(float(np.abs(A.fuller(y, *A.octave(y, SR), .7) - y).max()), .03)

    def test_it_never_cancels_the_octave_that_is_there(self):
        for turn in (0, 1.5, 3.1):
            t = np.arange(2 * SR) / SR
            y = np.repeat((np.sin(2 * np.pi * 45 * t) * .5 + np.sin(2 * np.pi * 90 * t + turn) * .1)[:, None], 2, 1).astype(np.float32)
            self.assertGreater(A.body_db(A.fuller(y, *A.octave(y, SR), .3), SR), A.body_db(y, SR) + 5)


if __name__ == "__main__":
    unittest.main()