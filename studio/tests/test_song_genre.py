"""A linked song's genre: real records are the ear, and house counts as an answer for a beat (never for a remix)."""
import os
import sys
import unittest
from unittest import mock

import numpy as np

import _setup  # noqa: F401
import judged_as as J

try:
    import studio_mcp as S
except Exception:
    S = None


@unittest.skipIf(S is None, "studio not importable here")
class SongGenre(unittest.TestCase):
    def ask(self, title, emb, web=((), ""), said="", club=True):
        S._CLUB_SAID.clear()
        S._CLUB_SAID[title] = said
        cr = mock.Mock(embed_audio=lambda *a: emb, genre_scores=lambda e: {"plugg": .3, "drill": .2, "trap": .1})
        with mock.patch.object(S, "_cr", cr), mock.patch.object(S, "_web_genres", lambda *a: (list(web[0]), web[1])):
            return S._detect_genre(title, __file__, backing=True, club=club)

    def test_records_name_themselves(self):
        rec = J._records()
        for g in ("house", "boom bap", "phonk"):
            hits = 0
            for i, e in enumerate(rec[g]):
                left = dict(rec, **{g: [x for j, x in enumerate(rec[g]) if j != i]})
                with mock.patch.dict(J._MAIN, left):
                    hits += self.ask("Somebody - Song", e)[0] == g
            self.assertGreaterEqual(hits, len(rec[g]) * .75, g)

    def test_house(self):
        h = J._records()["house"][0]
        self.assertEqual(self.ask("Somebody - Song", h)[0], "house")
        self.assertEqual(self.ask("Somebody - Song (Afro House Mix)", h)[0], "afro house")
        self.assertEqual(self.ask("Somebody - Song", h, said="deep house")[0], "deep house")
        self.assertNotEqual(self.ask("Somebody - Song", h, club=False)[0], "house")                 # a remix can't be house
        self.assertEqual(self.ask("Somebody - Song", J._records()["g-funk"][0], (["g-funk"], "MusicBrainz"), "house")[0], "g-funk")   # one odd tag changes nothing

    def test_a_kick_on_every_beat(self):
        import tempfile
        import trackcheck as T
        sr = 22050
        t = np.arange(int(sr * .18)) / sr
        kick = np.sin(2 * np.pi * (50 * t + 4 * np.exp(-t * 30))) * np.exp(-t * 18)
        def beat(bpm, at):
            y, b = np.zeros(sr * 70), 60 / bpm
            for bar in range(int(68 / (4 * b))):
                for x in at:
                    i = int((bar * 4 + x) * b * sr)
                    y[i:i + len(kick)] += kick[:len(y) - i]
            return y
        with mock.patch.object(T, "_decode_mono", lambda y, *a: beat(122, (0, 1, 2, 3)) if isinstance(y, str) else y):
            self.assertGreater(T.steady_kick(beat(122, (0, 1, 2, 3))), T.STEADY)
            for bpm, at in ((92, (0, 1.5, 2.25)), (140, (0, 2.75)), (124, (0, 1.75, 2.5)), (88, (0, 1, 2, 3))):
                self.assertLess(T.steady_kick(beat(bpm, at)), T.STEADY, (bpm, at))
            S._CLUB_SAID.clear()
            e = J._records()["g-funk"][0]
            cr = mock.Mock(embed_audio=lambda *a: e, genre_scores=lambda e: {"plugg": .3, "drill": .2})
            with mock.patch.object(S, "_cr", cr), mock.patch.object(S, "_web_genres", lambda *a: ([], "")):
                for club, want in ((True, ("house", "dance pop", "phonk")), (False, ("g-funk",))):
                    self.assertIn(S._detect_genre("A - B", __file__, backing=True, club=club, drums="drums.wav")[0], want)

    def test_words(self):
        for text, want in (("Afro House", "afro house"), ("deep-house", "deep house"), ("House", "house"), ("Warehouse", ""), ("House of Balloons", ""),
                           ("tech house 2024", "tech house"), ("Rap/Hip Hop", "")):
            self.assertEqual(S._club_in(text), want, text)

    def test_a_sound_like_none_of_them_is_left_to_the_words(self):
        e = np.zeros(len(J._records()["house"][0]))
        e[0] = 1.0
        self.assertEqual(self.ask("Somebody - Song", e)[0], "plugg")


if __name__ == "__main__":
    unittest.main()
