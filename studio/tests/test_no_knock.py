"""Version 59: no drum hit stands out like a hand on a box. Every hit is held against the whole music, also a snare a kick lands with; the crack and the thump stay."""
import os
import sys
import unittest
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy.signal import butter, sosfiltfilt
import backbeat as B

SR = 44100
SECS = 12
rng = np.random.default_rng(1)
st = lambda x: np.repeat(np.asarray(x, np.float32)[:, None], 2, 1)


def drum(freqs, ring, loud, n=SR // 2):
    t = np.arange(n) / SR
    return loud * sum(np.sin(2 * np.pi * f * t) for f in freqs) * np.exp(-t / ring)


def beat(v=59, **k):
    drums = [(i * .5, "kick", 1.0) for i in range(2 * SECS - 1)] + [(i + .5, "snare", 1.0) for i in range(SECS - 1)]
    return N(**dict(dict(replay={"variety": v}, genre="pop", design={}, seed=5, drums=drums), **k))


def laid(S, ring=.02, loud=.5):
    x = np.zeros(SECS * SR)
    for at, part, _ in S.drums:
        h = drum((50,), .1, .5) if part == "kick" else drum((330, 700, 1500), ring, loud) + drum((4000,), .01, .2)
        i = int(at * SR)
        x[i:i + len(h)] += h[:len(x) - i]
    return st(x)


def run(S, drums, tune=.1):
    music = st(tune * np.sin(2 * np.pi * 440 * np.arange(SECS * SR) / SR))
    files = {"drums": drums, "tune": music}

    def write(y, sr):
        files["new"] = y.astype(np.float32)
        return "new"

    def mix(lanes):
        files["mix"] = sum(files[p] for p in lanes)
        return "mix"
    got = B.stand_back(S, ["drums", "tune"], mix, lambda p: p, lambda p: (files[p], SR), write)
    return got, files["mix"] - music


def band(x, a, b):
    return float(np.sum(sosfiltfilt(butter(3, (a, b), "bandpass", fs=SR, output="sos"), x[:, 0].astype(np.float64)) ** 2))


class NoKnock(unittest.TestCase):
    def test_who(self):
        self.assertEqual(set(B.no_knock(beat())), {"kick", "back"})
        for S in (beat(58), beat(remix=True), beat(replay={"variety": 59, "follow": {"like": True}})):
            self.assertEqual(B.no_knock(S), {})
        self.assertEqual(set(B.no_knock(beat(own_drums={"snare": "x"}))), {"kick"})
        self.assertGreater(B.no_knock(beat(feel={"punch": "hard"}))["back"][0], B.no_knock(beat())["back"][0] + 2)
        self.assertEqual(B.no_knock(beat()), B.no_knock(beat()))

    def test_every_genre_has_its_numbers(self):
        for g in [*B.WAYS, *B.STYLES]:
            row = B.KNOCK.get(B.KNOCK_AS.get(g, g))
            if g not in ("neo soul", "jazz rap", "jazzhop", "drift phonk"):         # these go by their genre
                self.assertIsNotNone(row, g)
        for g, row in B.KNOCK.items():
            for mid, up in row:
                self.assertTrue(all(a <= b for a, b in zip(mid, up)), g)

    def test_a_kick_under_the_snare_doesnt_hide_it(self):
        S = beat()
        at = B.knocks(S)
        self.assertEqual(len(at["back"]), SECS - 1)
        self.assertFalse(set(at["kick"]) & set(at["back"]))
        got, _ = run(S, laid(S))
        first, now = np.array(got["back"][0]), np.array(got["back"][1])
        aim = np.array(B.no_knock(S)["back"])
        self.assertTrue((first > aim + 3).all())
        self.assertTrue((now < first - 3).all() and (now <= np.maximum(aim + 1.5, first - B.KNOCK_MOST + 1.5)).all())

    def test_the_crack_and_the_thump_stay(self):
        S = beat()
        d = laid(S)
        _, y = run(S, d)
        for a, b in ((35, 70), (3800, 9000)):
            self.assertAlmostEqual(10 * np.log10(band(y, a, b) / band(d, a, b)), 0, delta=.8)

    def test_soft_taps_stay_soft(self):
        taps = [(i + .75, "snare", .2) for i in range(1, SECS - 1)]
        S = beat(drums=beat().drums + taps)
        x = np.zeros(SECS * SR)
        for at, part, v in S.drums:                                           # squashed: the taps come out as loud as the hits
            h = drum((50,), .1, .5) if part == "kick" else drum((330, 700, 1500), .02, .3)
            i = int(at * SR)
            x[i:i + len(h)] += h[:len(x) - i]
        x = st(x)
        y, many, db = B.softer_taps(S, x, SR)
        self.assertEqual(many, len(taps))
        self.assertGreater(db, 10)
        top = lambda z, t: float(np.abs(z[int(t * SR):int((t + .05) * SR)]).max())
        self.assertLess(20 * np.log10(top(y, 3.75) / top(x, 3.75)), -9)
        self.assertAlmostEqual(top(y, 3.5) / top(x, 3.5), 1, delta=.02)
        self.assertIsNone(B.softer_taps(beat(58, drums=S.drums), x, SR))
        self.assertIsNone(B.softer_taps(beat(own_drums={"snare": "x"}, drums=S.drums), x, SR))
        again = B.softer_taps(S, y, SR)
        self.assertTrue(again is None or again[2] < 3)

    def test_a_long_ring_is_let_go(self):
        S = beat()
        got, _ = run(S, laid(S, ring=.15, loud=.02))
        self.assertGreater(got["back"][2], got["back"][3])

    def test_a_quiet_one_is_left_alone(self):
        S = beat()
        d = laid(S, loud=.002)
        got, y = run(S, d)
        self.assertIsNone(got)
        self.assertLess(float(np.abs(y - d).max()), 1e-5)


if __name__ == "__main__":
    unittest.main()
