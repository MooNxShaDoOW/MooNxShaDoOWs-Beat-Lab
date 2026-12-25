"""Version 43: a note speaks on time, a slur has no attack of its own, a held note is held - and a sequencer stays a sequencer."""
import os
import random
import unittest

import _setup  # noqa: F401
import numpy as np
import composer as C
import instruments as I
import session_player as SP

SR = 44100


def _player(files, kind="sustain", name="strings"):
    """An instrument made of given recordings: [(midi, dyn, audio)]"""
    i = I.Instrument.__new__(I.Instrument)
    i.name, i.root, i.ffmpeg, i.kind, i.release, i.gain_db = name, "", "", kind, 0.15, 0
    i.zones = [{"file": f"f{k}", "midi": m, "dyn": d} for k, (m, d, _) in enumerate(files)]
    i.cache = {f"f{k}": np.repeat(x[:, None], 2, 1).astype(np.float32) for k, (_, _, x) in enumerate(files)}
    return i


def _tone(seconds, rise, hz=220.0):
    t = np.arange(int(seconds * SR)) / SR
    return 0.1 * np.sin(2 * np.pi * hz * t) * np.minimum(1.0, t / rise)


def _half(y):
    e = np.abs(y).max(axis=1)
    e = e[: len(e) // 220 * 220].reshape(-1, 220).max(axis=1)
    return np.argmax(e >= 0.5 * e.max()) * 220 / SR


class Played(unittest.TestCase):
    def test_a_slow_sound_starts_early(self):
        i = _player([(57, 0.6, _tone(3, 0.16))])
        late = _half(i.render(57, 0.6, 1.0, random.Random(1)))
        y, early, _ = i.perform(57, 0.6, 1.0, random.Random(1))
        self.assertGreater(late, 0.06)
        self.assertLess(abs(_half(y) - early), 0.015)
        self.assertGreater(len(y) / SR - early, 1.0)                           # and still ends when it should
        self.assertEqual(i.perform(57, 0.6, 1.0, random.Random(1), ahead=False)[1], 0.0)

    def test_a_held_note_is_held(self):
        i = _player([(57, 0.6, _tone(2, 0.02))])
        self.assertLess(len(i.render(57, 0.6, 7.0, random.Random(1))) / SR, 2.1)
        y = i.perform(57, 0.6, 7.0, random.Random(1))[0]
        e = np.sqrt((y[: int(7 * SR) // 2205 * 2205, 0] ** 2).reshape(-1, 2205).mean(axis=1))[4:]
        self.assertGreater(e.min(), 0.75 * e.max())                            # no hole and no bump where the sound comes round
        self.assertLess(np.abs(np.diff(y[:, 0])).max(), 1.2 * np.abs(np.diff(y[4410:44100, 0])).max())   # no click

    def test_a_slur_has_no_attack(self):
        i = _player([(57, 0.6, _tone(3, 0.16))])
        y, early, _ = i.perform(57, 0.6, 0.5, random.Random(1), slur=True)
        self.assertLess(_half(y), 0.03)
        self.assertLess(early, 0.02)

    def test_never_the_same_take_twice(self):
        i = _player([(57, 0.6, _tone(1, 0.01)), (57, 0.6, _tone(1, 0.01, 221))], "decay", "guitar")
        r, last = random.Random(3), None
        for _ in range(12):
            _, _, f = i.perform(57, 0.6, 0.2, r, last)
            self.assertNotEqual(f, last)
            last = f

    def test_a_line_is_slurred_like_a_player_does(self):
        ns = [(k * 0.25, 60 + (k * 2) % 7, 0.26, 0.5) for k in range(40)] + [(10.0 + k * 0.25, 60, 0.26, 0.5) for k in range(8)]
        art = {}
        SP.slurs(ns, art, random.Random(2))
        on = [a.get("slur") for a in (art.get(round(n[0], 3), {}) for n in ns)]
        self.assertTrue(10 < sum(map(bool, on)) < 32)
        self.assertFalse(any(on[41:]))                                         # a repeated note is tongued
        self.assertFalse(any(a and b and c for a, b, c in zip(on, on[1:], on[2:])))

    def test_machines_stay_machines(self):
        self.assertLess(SP.by_hand("pluck", "pop"), 0.5)
        self.assertLess(SP.by_hand("cowbell808", "phonk"), 0.5)
        for x, g in (("tenor_sax", "r&b"), ("pluck", "lo-fi"), ("gfunk_whistle", "g-funk"), ("piano", "drill"), ("brass_stac", "trap")):
            self.assertEqual(SP.by_hand(x, g), 1.0)

    def test_older_beats_keep_their_player(self):
        def arts(v):
            S = C.compose("r&b", None, None, 21, "tenor sax lead", None, 60.0, None, prefs={}, recent=[], variety=v)
            return S, [a for p in S.art.values() for a in p.values() if a.get("slur")]
        S, old = arts(42)
        self.assertFalse(old or S.v43)
        S, new = arts(43)
        self.assertTrue(S.v43)
        if S.inst.get("lead") == "tenor_sax":
            self.assertTrue(new)


if __name__ == "__main__":
    unittest.main()
