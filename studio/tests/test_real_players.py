"""24 Dec: 'make sure every instrument we have plays like it was played by humans ... and used like it was used by a human' (variety 27)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C
import instrument_book as IB
import session_player as SP

ALL = set(IB.BOOK)


def beat(g, seed, words="", variety=27):
    return C.compose(g, None, None, seed, words, None, 130.0, ALL, prefs={}, recent=[], variety=variety)


class RealPlayers(unittest.TestCase):
    def test_one_note_players_never_get_the_chords(self):
        for w, x, job in (("flute", "flute", "lead"), ("trumpet", "trumpet", "lead"), ("oud", "oud", "lead"), ("saxophone", "alto_sax", "lead"),
                          ("piano", "piano", "chords"), ("choir", "choir", "chords"), ("strings", "strings", "chords")):
            for i in range(3):
                self.assertEqual(beat("hip hop", i * 7 + 2, "with " + w).inst[job], x, w)

    def test_the_order_of_the_words_does_not_matter(self):
        for w in ("with trumpet and piano", "with piano and trumpet"):
            S = beat("hip hop", 9, w)
            self.assertEqual((S.inst["chords"], S.inst["lead"]), ("piano", "trumpet"))

    def test_named_instruments_are_heard(self):
        for w, names in (("tuba", {"tuba"}), ("trumpet, trombone and tenor sax", {"trumpet", "trombone", "tenor_sax"}), ("oud and strings", {"oud", "strings"})):
            for i in range(4):
                S = beat("hip hop", i * 11 + 9, "with " + w)
                heard = {S.inst[p] for p, n in S.notes.items() if n and S.inst.get(p)}
                self.assertTrue(names <= heard, (w, i, S.inst))

    def test_a_bass_guitar_is_no_guitar(self):
        S = beat("pop", 5, "with bass guitar")
        self.assertEqual(S.inst["bass"], "bass_guitar")
        self.assertNotEqual(S.inst["chords"], "guitar")
        self.assertEqual(beat("pop", 5, "with a picked bass").inst["bass"], "bass_pick")

    def test_one_mouth_one_note_and_air(self):
        for i, w in enumerate(("flute", "pan flute", "trumpet", "clarinet", "ney", "duduk", "tenor sax", "trombone")):
            for g in ("hip hop", "r&b", "boom bap"):
                S = beat(g, i * 13 + 4, "with " + w)
                for p, x in S.inst.items():
                    e, ns = IB.entry(x), sorted(S.notes.get(p) or [])
                    if p == "bass" or not e or e["voices"] != 1 or x in C.SYNTH_LINES or not ns:
                        continue
                    start = end = ns[0][0]
                    for a, b in zip(ns, ns[1:]):
                        if b[0] - a[0] > 0.05:
                            self.assertLess(a[0] + a[2], b[0] + 0.06, (g, w, p, x))
                        end = max(end, a[0] + a[2])
                        if b[0] - end > 0.09:
                            start = b[0]
                        if SP.family(x) == "winds":
                            self.assertLess(end - start, 9.5, (g, w, p, x))

    def test_older_beats_keep_their_parts(self):
        self.assertEqual(beat("hip hop", 9, "with flute", 26).inst["chords"], "flute")


if __name__ == "__main__":
    unittest.main()
