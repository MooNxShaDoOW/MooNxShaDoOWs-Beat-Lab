"""Version 63: parts are left out and the others carry the song. Strings alone began after 55 seconds of nothing, and the judges gave it 10/10."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import composer as C  # noqa: E402
import critic as CR  # noqa: E402
import judged_as as J  # noqa: E402
import left_out as L  # noqa: E402
import wishes  # noqa: E402

ALL, DRUMS = list(C.MIX_PARTS), ["kick", "snare", "hats", "perc", "crash"]
GENRES = (("drill", "uk drill"), ("plugg", "dark plugg"), ("g-funk", None), ("house", None), ("boom bap", None), ("r&b", "trap soul"), ("trap", None), ("phonk", None), ("lo-fi", None), ("pop", None))


def beat(g, st, off, seed=3, **k):
    return C.compose(g, seed=seed, prefs={"mute": sorted(off)}, style=st, **k)


class LeftOut(unittest.TestCase):
    def test_what_is_left_plays_the_whole_song(self):
        for i, (g, st) in enumerate(GENRES):
            for keep in (DRUMS, ["pad"], ["bass"], ["lead", "kick"], [p for p in ALL if p not in DRUMS]):
                S = beat(g, st, set(ALL) - set(keep), seed=3 + i)
                self.assertEqual(L.silent_bars(S), [], (g, st, keep))
                self.assertTrue(L.left(S))

    def test_the_chords_stay_the_songs_chords(self):
        S = beat("drill", "uk drill", set(ALL) - {"pad"})
        for n in S.notes["pad"]:
            deg, sc = S.chords[min(int((n[0] + .03) / S.bar_s), len(S.chords) - 1)]
            self.assertIn((n[1] - S.tonic) % 12, {x % 12 for x in sc} | {(x + 11) % 12 for x in sc}, n)

    def test_there_is_always_something_to_hear(self):
        for off in (ALL, [p for p in ALL if p != "double"]):
            S = beat("g-funk", None, off, seed=5)
            self.assertTrue(L.left(S))
            self.assertEqual(L.silent_bars(S), [])

    def test_a_whole_band_and_an_older_beat_stay_as_they_are(self):
        S = C.compose("drill", seed=3, prefs={}, style="uk drill")
        self.assertEqual((L.fill(S), L.heard(S)), (0, {}))
        old = beat("drill", "uk drill", set(ALL) - {"pad"}, variety=62)
        self.assertTrue(L.silent_bars(old))

    def test_the_judges_say_so(self):
        self.assertEqual(L.judge({}), [])
        self.assertEqual([t for t, _ in L.judge({"left": ["pad"], "silent": 55})], ["silent", "nearly_empty"])
        self.assertEqual([t for t, _ in L.judge({"left": ["pad", "bass"], "silent": 0})], ["bare"])
        self.assertEqual(L.judge({"left": ["pad", "bass", "chords"], "silent": 0}), [])
        self.assertEqual(CR.verdict_of(["silent"], "beat"), "BAD")
        self.assertEqual(CR.verdict_of(["nearly_empty"], "beat"), "BAD")
        self.assertEqual(CR.verdict_of(["bare"], "beat"), "WEAK")

    def test_the_bass_makes_room(self):
        S = beat("drill", "uk drill", DRUMS)
        t = np.arange(C.SR * 12) / C.SR
        low, tune = (np.stack([a * np.sin(2 * np.pi * f * t)] * 2, 1).astype(np.float32) for a, f in ((.6, 50), (.08, 440)))
        g = L.bass_room(S, np.zeros_like(low), low, tune, C._mix_read)
        self.assertLess(g, .5)
        self.assertGreater(g, .15)
        S.prefs["volume"] = {"bass": 3}                                       # (a level somebody set stays)
        self.assertEqual(L.bass_room(S, np.zeros_like(low), low, tune, C._mix_read), 1.0)

    def test_no_chords_means_their_double_too(self):
        self.assertEqual(wishes.read("make a trap beat, no chords")["prefs"]["mute"], ["chords", "double"])


class TwoEars(unittest.TestCase):
    def test_a_beat_without_a_singer_is_not_jazzhop(self):
        """Real records without their singer, asked for as a style of their own genre."""
        import styles
        ok = n = jazz = 0
        for st, v in styles.STYLES.items():
            if len(J._songs(st)) < J.FEW or v["parent"] not in J._records() or "house" in st or v["parent"] == "pop":
                continue
            for e in J._records()[v["parent"]]:
                h = J.heard(e, st)
                n, ok, jazz = n + 1, ok + (h["gap"] >= J.NEAR), jazz + (h["gap"] < J.NEAR and h["name"] == "jazzhop")
        self.assertGreater(ok / n, .75)
        self.assertLess(jazz / n, .05)

    def test_another_genre_is_still_heard(self):
        for st, others in (("uk drill", ("house", "g-funk", "lo-fi")), ("deep house", ("drill", "rage", "g-funk")), ("trap soul", ("house", "rage"))):
            for o in others:
                got = [J.heard(e, st)["gap"] < J.NEAR for e in J._records()[o]]
                self.assertGreaterEqual(sum(got) / len(got), .6, (st, o))


if __name__ == "__main__":
    unittest.main()
