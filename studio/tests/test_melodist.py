"""23 Dec: the melody is a tune - four lines that belong together, one high point, an ending that comes home."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import melodist as M  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, **k):
    return C.compose(g, None, None, seed, "", None, 200.0, AV, prefs=k.pop("prefs", {}), recent=k.pop("recent", []), **k)


class Tune(unittest.TestCase):
    def test_every_tune_is_playable_and_comes_home(self):
        for g in C.GENRES:
            for span in (6, 10, 12, 16, 22):
                for s in range(25):
                    t = M.write(g, s, (2, 8), span)
                    self.assertEqual(len(t["parts"]), 4)
                    self.assertTrue(all(t["parts"]))
                    for p in t["parts"]:
                        on = [n[0] for n in p]
                        self.assertEqual(on, sorted(set(on)))
                        self.assertTrue(all(0 <= n[0] < span and n[1] >= 1 for n in p), (g, span, s, p))
                    ds = [n[2] for p in t["parts"] for n in p]
                    self.assertLessEqual(max(ds) - min(ds), 14)

    def test_most_end_on_the_home_note_and_have_one_high_point(self):
        ts = [M.write(g, s, (3, 6), 16) for g in C.GENRES for s in range(30)]
        self.assertGreater(sum(t["parts"][-1][-1][2] % 7 == 0 for t in ts) / len(ts), 0.9)
        self.assertGreater(sum(t["marks"]["peak"] >= 0.6 for t in ts) / len(ts), 0.8)

    def test_beats_get_different_tunes(self):
        for g in C.GENRES:
            seen, last = set(), []
            for s in range(40):
                t = M.write(g, s * 7919, (3, 6), 16, recent=last[-6:])
                last.append(M.signature(t))
                seen.add(str(last[-1]))
            self.assertGreater(len(seen), 36, g)

    def test_same_seed_same_tune(self):
        self.assertEqual(M.write("trap", 5, (3, 5))["parts"], M.write("trap", 5, (3, 5))["parts"])

    def test_the_beat_plays_it_and_old_beats_keep_theirs(self):
        for g in ("trap", "lo-fi", "pop", "g-funk"):
            for s in range(4):
                S = beat(g, 100 + s)
                self.assertTrue(S.tune and S.notes["lead"], (g, s))
                self.assertIn("tune", S.design)
                self.assertFalse(hasattr(beat(g, 100 + s, variety=19), "tune"))

    def test_mixer_melody_counts(self):
        r = random.Random(3)
        seeds = [r.randint(1, 10 ** 6) for _ in range(12)]
        n = {m: sum(len(beat("trap", s, prefs={"feel": {"melody": m}} if m else {}).notes["lead"]) for s in seeds) for m in ("sparse", "", "busy")}
        self.assertLess(n["sparse"], n[""])
        self.assertLess(n[""], n["busy"])


if __name__ == "__main__":
    unittest.main()
