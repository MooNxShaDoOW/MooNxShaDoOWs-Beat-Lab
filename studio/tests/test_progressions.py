"""24 Dec, variety 33: the chords come from the genre's own book, and the tune is written for them (progressions.py, melodist.write(over=))."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import progressions as P  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, recent=(), **k):
    return C.compose(g, None, k.pop("key", None), seed, "", None, 150.0, AV, prefs=k.pop("prefs", {}), recent=list(recent), **k)


class Book(unittest.TestCase):
    def test_every_name_is_the_chord_it_says(self):
        import styles as ST
        self.assertEqual(set(P.STYLE_BOOK), set(ST.STYLES) - set(ST.OLD))   # (a genre's earlier sound has its genre's chords)
        for g, book in list(P.BOOK.items()) + list(P.STYLE_BOOK.items()):
            self.assertTrue(g in C.GENRES or g in ST.STYLES)
            for sc, loops in book.items():
                self.assertEqual(len(loops), len(set(loops)))
                for x in loops:
                    self.assertEqual(len(x.split()), 4, x)
                    for n, d, up in zip(x.split(), P.degrees(x), P.raised(x, sc == "minor")):
                        s = P.RAISED if up else C.SCALES[sc]
                        third, fifth = (s[(d + 2) % 7] - s[d]) % 12, (s[(d + 4) % 7] - s[d]) % 12
                        self.assertEqual(third == 4, n.lstrip("b").isupper(), (g, sc, x, n))
                        if not (sc == "minor" and n == "ii"):                 # (jazz's half-diminished ii, on purpose)
                            self.assertEqual(fifth, 7, (g, sc, x, n))

    def test_a_genre_does_not_repeat_itself(self):
        for g in C.GENRES:
            last = []
            for s in range(30):
                x, _ = P.pick(g, C.GENRES[g]["scales"][s % len(C.GENRES[g]["scales"])], s, last[:6])
                self.assertFalse(any(P.like(x, y) == 1.0 for y in last[:2]), (g, x, last[:2]))
                last.insert(0, x)
            self.assertGreaterEqual(len(set(last)), 9, g)

    def test_a_style_has_its_own_chords(self):
        for st, g in (("pluggnb", "plugg"), ("detroit", "trap"), ("jazz rap", "boom bap"), ("trap soul", "r&b")):
            seen = set()
            for s in range(12):
                S = beat(g, s * 3 + 1, style=st)
                self.assertIn(S.design["loop"], P.STYLE_BOOK[st][S.scale_name], (st, S.scale_name))
                self.assertEqual(S.key.endswith("m"), S.scale_name != "major", (st, S.key, S.scale_name))
                seen.add(S.design["loop"])
            self.assertGreaterEqual(len(seen), 4, st)

    def test_his_scale_and_key_win(self):
        for s in range(12):
            self.assertEqual(beat("drill", s, prefs={"feel": {"scale": "minor"}}).scale_name, "minor")
            self.assertEqual(beat("plugg", s, key="Cm").key, "Cm")


class Together(unittest.TestCase):
    def test_the_tune_that_won_is_the_tune_you_hear(self):
        for g in C.GENRES:
            moved = n = 0
            for s in range(6):
                S = beat(g, s * 31 + 2)
                b0 = next(b for k, b, _ in S.sections if k.startswith("hook"))
                pf = max(1, round(S.bpm / S.felt))
                way, a, _ = C._voice_window({}, s * 31 + 2)
                self.assertNotEqual(way, "off")
                va = -int(-(a * 32 - 0.01) // 1)
                for i, p in enumerate(S.tune["parts"]):
                    for o, d, k in p:
                        cd, sc = S.chords[min(b0 + i * 2 * pf + (va + o) * pf // 16, S.n_bars - 1)]
                        cp, _ = C.chord_notes(sc, S.tonic, cd, 0)
                        x = (S.tonic + sc[k % 7]) % 12
                        n += 1
                        moved += d >= 6 and x not in cp and any((x - q) % 12 in (1, 11) for q in cp)
            self.assertLess(moved / n, .12, g)

    def test_every_hook_has_the_same_chords_and_the_bass_agrees(self):
        for g in C.GENRES:
            S = beat(g, 77)
            hooks = [[S.chords[b][0] for b in range(b0, b0 + n)] for k, b0, n in S.sections if k.startswith("hook")]
            m = min(map(len, hooks))
            self.assertTrue(all(h[:m] == hooks[0][:m] for h in hooks), g)
            for t, n, *_ in S.notes["bass"]:
                b = int((t + .03) / S.bar_s)
                if b < S.n_bars and (t + .03) % S.bar_s < .05 and not (getattr(S, "under", None) or (0, 0))[0] <= b < (getattr(S, "under", None) or (0, 0))[1]:   # (once in a beat the bass goes a third under the root on purpose: theme.py)
                    cp, _ = C.chord_notes(S.chords[b][1], S.tonic, S.chords[b][0], 7)
                    self.assertIn(n % 12, cp, (g, t))

    def test_a_beat_made_before_keeps_its_chords(self):
        S = beat("phonk", 5, variety=32)
        self.assertNotIn("loop", S.design)
        self.assertIn(list(S.prog), C.GENRES["phonk"]["prog"])


if __name__ == "__main__":
    unittest.main()
