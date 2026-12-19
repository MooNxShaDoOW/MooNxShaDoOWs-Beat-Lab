"""Remix structure + sound (19 Dec, MooNxShaDoOW's Shook Ones / Electric Relaxation / Gin and Juice remixes):
the hooks sit on the song's real choruses (its synced lyrics), and a g-funk remix keeps its whistle under the rapper."""
import unittest

import numpy as np

import _setup  # noqa: F401
import composer as C
import remix_composer as RC

SR = 44100


class LyricHooks(unittest.TestCase):
    def test_chorus_spans_become_hook_bars(self):
        bars = [i * 2.5 for i in range(61)]                                   # 60 bars of 2.5 s
        m = RC.lyric_hook_mask(bars, [(50.0, 70.0), (110.0, 130.0)])
        self.assertEqual([i for i, x in enumerate(m) if x], list(range(20, 28)) + list(range(44, 52)))

    def test_one_chorus_is_not_enough(self):
        self.assertIsNone(RC.lyric_hook_mask([i * 2.5 for i in range(61)], [(50.0, 70.0)]))
        self.assertIsNone(RC.lyric_hook_mask([i * 2.5 for i in range(61)], [(50.0, 70.0), (400.0, 420.0)]))

    def test_sections_follow_the_lyrics_not_the_loop(self):
        bars = [i * 2.5 for i in range(61)]
        rng = np.random.default_rng(3)
        vox = (0.05 * rng.standard_normal(int(152 * SR))).astype(np.float32)   # a rapper on every bar, no loud part
        info = {}
        runs, _ = RC.song_sections(vox, bars, info=info, hooks_hint=[(50.0, 70.0), (110.0, 130.0)])
        hooks = [(b0, nb) for name, b0, nb in runs if name.startswith("hook")]
        self.assertEqual(hooks, [(20, 8), (44, 8)])
        self.assertEqual(info.get("how"), "lyrics")


class SignatureLead(unittest.TestCase):
    def test_gfunk_whistle_plays_in_every_sung_verse_phrase(self):
        n = 48
        plan = {"bpm": 96.0, "key": "Cm", "sections": [("intro", 0, 4), ("verse1", 4, 16), ("hook1", 20, 8), ("verse2", 28, 16), ("outro", 44, 4)],
                "chords": [0, 5, 3, 4] * 12, "vocal": [4 <= b < 44 for b in range(n)], "dur": n * 2.5 + 0.5, "melody": None}
        S = C.compose("g-funk", 96.0, "Cm", seed=4, freedom=0, plan=plan)
        self.assertTrue(C.sig_lead(S, C.GD.dna("g-funk")), S.inst["lead"])
        lead_bars = {int(t // S.bar_s) for t, *_ in S.notes["lead"]}
        verse_phrases = [range(b, b + 4) for b in list(range(4, 20, 4)) + list(range(28, 44, 4))]
        quiet = [p.start for p in verse_phrases if not any(b in lead_bars for b in p)]
        self.assertEqual(quiet, [], f"verse phrases without the whistle: {quiet}")


if __name__ == "__main__":
    unittest.main()
