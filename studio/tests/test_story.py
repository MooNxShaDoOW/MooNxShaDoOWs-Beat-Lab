"""24 Dec, variety 31: natural section lengths, a sound of the hook's own, verses that fill up, a different way into every hook, a real ending."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import story  # noqa: E402

AV = sorted(set(I.SPECS) | set(I.SYNTHS))


def beat(g, i, d=210.0, w="", **k):
    return C.compose(g, None, None, i, w, None, d, AV, **{"prefs": {}, "recent": [], **k})


class Story(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.B = [beat(g, i * 83 + 5) for g in C.GENRES for i in range(5)]

    def test_lengths_people_play(self):
        for S in self.B:
            pf = max(1, round(S.bpm / S.felt))
            hooks = [n for n, _, _ in S.sections if n.startswith("hook")]     # (pop's last hook may go on for eight bars)
            for n, _, nb in S.sections:
                k = n.rstrip("0123456789")
                self.assertIn(nb / pf, {"verse": (4, 8, 12, 16, 20), "hook": (8, 12, 16, 24) if S.design.get("pop") and n == hooks[-1] else (8, 12, 16), "bridge": (2, 4, 8), "outro": (2, 4, 8) if S.design.get("pop") else (2, 4), "intro": (2, 4, 6, 8)}[k], (S.genre, S.sections))
            self.assertLess(abs(S.duration - 210), 20, S.genre)
            if S.form == "hook first":                                        # version 49, trap and hip hop: on purpose (genre_ways.py)
                self.assertTrue(2 <= S.hook1 < 30, (S.genre, S.hook1))
            else:
                self.assertGreaterEqual(S.hook1, 30)
            self.assertGreaterEqual(S.hook2 - S.hook1, 39)

    def test_the_last_bar_is_played_out(self):
        for S in self.B:
            self.assertAlmostEqual(S.duration, S.n_bars * S.bar_s + story.TAIL, places=3)
            self.assertTrue(all(n[0] < S.duration for p in S.notes for n in S.notes[p]))
            self.assertTrue([n for n in S.notes["chords"] if n[0] >= S.n_bars * S.bar_s - .01], S.genre)

    def test_a_length_he_asks_for(self):
        for d in (120.0, 150.0, 180.0, 240.0):
            for i in range(6):
                S = beat(random.Random(i).choice(list(C.GENRES)), i + 3, d)
                self.assertLess(abs(S.duration - d), 20, (S.genre, d, S.duration))

    def test_the_hook_has_a_sound_of_its_own(self):
        own = 0
        for S in self.B:
            p = S.design.get("hook_sound")
            own += bool(p)
            if p:
                hooks = [(b * S.bar_s - .03, (b + n) * S.bar_s - .03) for k, b, n in S.sections if k.startswith("hook")]
                self.assertTrue(all(any(a <= n[0] < b for a, b in hooks) for n in S.notes[p]), (S.genre, p))
                self.assertTrue(S.notes[p])
        self.assertGreater(own / len(self.B), 0.7)

    def test_what_he_named_plays_all_the_way(self):
        for i in range(8):
            S = beat("trap", i, w="with flute and strings")
            p = S.design.get("hook_sound")
            self.assertFalse(p and str(S.inst[p]).rstrip("7") in ("flute", "strings"), S.inst)

    def test_every_hook_its_own_way_in_and_the_same_hook(self):
        for S in self.B:
            w = S.design.get("into") or []
            if len(w) >= 2:
                self.assertNotEqual(w[0], w[1], (S.genre, w))
            self.assertEqual(S.hooks_same, 1.0)

    def test_old_beats_keep_their_length(self):
        S = beat("trap", 7, variety=30)
        self.assertEqual(S.duration, 210.0)
        self.assertNotIn("into", S.design)

    def test_replay(self):
        S = self.B[3]
        T = C.compose(**S.replay)
        self.assertEqual((S.notes, S.drums, S.sections), (T.notes, T.drums, T.sections))


if __name__ == "__main__":
    unittest.main()
