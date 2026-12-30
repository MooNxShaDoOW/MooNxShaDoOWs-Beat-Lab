"""chord_ways.py: every beat holds, strikes and colours its chords in a way of its own, whatever the genre - and every hook, replay and voice keeps its right."""
import collections
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import chord_ways as W
import composer as C
import instruments as I
import tuning as T

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, beds=(), **kw):
    return C.compose(g, None, None, seed, "", None, 150.0, AV, prefs=kw.pop("prefs", {}), recent=[], variety=52, beds=list(beds), **kw)


class Choice(unittest.TestCase):
    def test_twelve_beats_in_a_row_go_their_own_ways(self):
        with T.as_of(52):
            last, near = [], []
            for i, g in enumerate(("g-funk", "hip hop", "pop", "boom bap", "r&b", "trap") * 2):
                w = W.choose(i * 7 + 1, g, "wurli", last)
                near += [W.like(w, q) for q in last[:3]]
                last = [{**{k: w[k] for k in W.OLD}, "on": "wurli"}] + last
        self.assertLess(float(np.mean(near)), .25)
        self.assertLess(max(near), .7)

    def test_a_sound_used_lately_steps_aside_and_nothing_else_does(self):
        last = W.seen([{"inst": {"chords": "wurli"}}, {"inst": {"chords": "strings"}}])
        self.assertLess(W.tired("wurli", last), .5)
        self.assertLess(W.tired("epiano", last), 1)
        self.assertEqual(W.tired("guitar", last), 1)

    def test_only_what_the_genre_knows(self):
        with T.as_of(52):
            looks = collections.Counter(W.choose(s, "trap", "piano")["look"] for s in range(60))
            self.assertNotIn("chip", looks)
            self.assertNotIn("phaser", looks)
            self.assertTrue(all(W.choose(s, "trap", "synth_pad")["centre"] < 68 for s in range(40)))


class Fits(unittest.TestCase):
    A = {"tune": 72, "busy": 8, "low": {}, "snare": {4, 12}, "felt": 92, "pf": 1, "lies": {}}

    def test_right_behind_the_snare_is_the_worst_place(self):
        w = {"grip": "open", "centre": 57, "when": "split", "len": 1.0, "look": "clean", "at": 5}
        self.assertGreater(W.misfit(w, self.A), W.misfit(dict(w, at=6), self.A) + .5)

    def test_the_chords_leave_the_tune_its_place(self):
        with T.as_of(52):
            near = sum(abs(W.choose(s, "pop", "piano", (), dict(self.A, tune=66))["centre"] + 4 - 66) < 3 for s in range(25))
        self.assertLess(near, 6)

    def test_a_dark_beat_gets_no_closed_filter(self):
        with T.as_of(52):
            shut = lambda n: sum(W.choose(s, "hip hop", "piano", (), dict(self.A, dark=n))["look"] == "filter" for s in range(60))
            self.assertLess(shut(3), max(2, shut(0) / 2))

    def test_every_style_named_here_is_one_and_says_words_that_exist(self):
        import styles
        words = set(W.GRIPS + W.WHENS + W.LOOKS)
        for who, q in W.LEANS.items():
            self.assertTrue(who in C.GENRES or who in styles.STYLES, who)
            self.assertLessEqual(set(q), words, who)
        self.assertEqual({s for s in styles.STYLES if s not in W.LEANS and s not in styles.OLD}, set())


class Hands(unittest.TestCase):
    def test_a_grip_keeps_the_chord(self):
        for root in range(12):
            for shape in ((0, 3, 7), (0, 4, 7), (0, 3, 7, 10), (0, 4, 7, 11), (0, 3, 7, 10, 14)):
                ms = [48 + root + q for q in shape]
                for how in W.GRIPS:
                    for c in W.CENTRES:
                        v = W.grip(ms, how, c, root, 40, W.TOP)
                        self.assertLessEqual({m % 12 for m in v}, {m % 12 for m in ms})
                        self.assertGreaterEqual(len({m % 12 for m in v}), 2)
                        self.assertTrue(40 <= min(v) and max(v) <= W.TOP, (how, c, v))
                        self.assertFalse(any(b - a < 5 and a < 46 for a, b in zip(v, v[1:])), (how, c, v))


class InTheBeat(unittest.TestCase):
    def test_hooks_stay_equal_and_a_replay_is_the_same_beat(self):
        for g, s in (("g-funk", 5), ("hip hop", 6), ("r&b", 7), ("pop", 8)):
            S = beat(g, s)
            self.assertIn("chord_way", S.design, g)
            hooks = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
            if len(hooks) > 1:
                n = min(x[1] for x in hooks[:2])
                a, b = (sorted((round(q[0] - h[0] * S.bar_s, 2), q[1]) for q in S.notes["chords"] if h[0] * S.bar_s + .1 <= q[0] < (h[0] + n) * S.bar_s - .3) for h in hooks[:2])
                self.assertEqual(a, b, g)
            again = C.compose(**{**S.replay})
            self.assertEqual(S.notes["chords"], again.notes["chords"], g)

    def test_a_beat_from_before_has_no_such_way(self):
        S = C.compose("hip hop", None, None, 6, "", None, 120.0, AV, prefs={}, recent=[], variety=51)
        self.assertNotIn("chord_way", S.design)
        self.assertNotIn("beds", S.replay)


class Sound(unittest.TestCase):
    def test_every_look_keeps_its_level_and_changes_the_sound(self):
        sr = 44100
        t = np.arange(sr * 3) / sr
        x = np.stack([sum(np.sin(2 * np.pi * f * k * t + k) / k for f in (220, 262, 330) for k in range(1, 9)) * .05] * 2, 1).astype(np.float32)
        S = type("S", (), {"bar_s": 2.4})()
        with T.as_of(52):
            seen = set()
            for s in range(200):
                w = W.choose(s, "r&b", "epiano")
                if w["look"] in seen:
                    continue
                seen.add(w["look"])
                S.design = {"chord_way": w}
                y = W.sound(S, x, sr, C._onepole)
                self.assertTrue(np.all(np.isfinite(y)), w)
                self.assertLess(abs(20 * np.log10(np.std(y) / np.std(x))), 1.0, w)
                self.assertLess(np.abs(y).max(), 2.2 * np.abs(x).max(), w)
                if w["look"] not in ("clean", "chip"):
                    self.assertGreater(np.std(y - x) / np.std(x), .03, w)
        self.assertGreaterEqual(len(seen), 5)

    def test_turned_is_the_same_note(self):
        sr, n = 44100, 4
        y = np.sin(2 * np.pi * 220 * 2 ** (n / 12) * np.arange(sr) / sr)[:, None].astype(np.float32)
        z = W.turned(y, n)[:, 0]
        f = np.fft.rfftfreq(len(z), 1 / sr)[np.argmax(np.abs(np.fft.rfft(z * np.hanning(len(z)))))]
        self.assertAlmostEqual(f, 220, delta=1.5)


if __name__ == "__main__":
    unittest.main()
