"""24 Dec: 'intro was dope but beat changed after producer tag' - the first verse goes on with the intro's loop (variety 28, carry.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C
import carry as K
import instrument_book as IB

ALL = set(IB.BOOK)


def beat(g, seed, variety=28, **kw):
    return C.compose(g, None, None, seed, kw.pop("words", ""), None, 130.0, ALL, prefs=kw.pop("prefs", {}), recent=[], variety=variety, **kw)


def has(S, p, b0, nb):
    return [n for n in S.notes.get(p) or [] if b0 * S.bar_s - 0.03 <= n[0] < (b0 + nb) * S.bar_s - 0.03]


def shape(S, b0, nb):
    out = []
    for b in range(b0, b0 + nb):
        s = frozenset(round((n[0] / S.bar_s - b) * 16) for n in has(S, "chords", b, 1))
        if s:
            out.append(s)
    return out


class Carry(unittest.TestCase):
    def test_the_loop_goes_on(self):
        ways, same, bed, beds = {"carry": 0, "switch": 0}, 0, 0, 0
        for j, g in enumerate(("boom bap", "r&b", "trap", "drill", "lo-fi", "plugg", "phonk")):
            for i in range(10):
                S = beat(g, i * 41 + 3 + j * 1009)
                a, v = K.first(S)
                if not a or not S.design.get("carry"):
                    continue
                ways[S.design["carry"]["way"]] += 1
                if S.design["carry"]["way"] == "switch":
                    continue
                A, B = shape(S, a[1] + a[2] // 2, a[2] - a[2] // 2), shape(S, v[1], min(4, v[2]))
                if A and B:
                    same += max(len(x & y) / len(x | y) for x in A for y in B) >= 0.6
                if has(S, "pad", a[1], a[2]):
                    beds += 1
                    bed += bool(has(S, "pad", v[1], v[2]))
        self.assertGreater(ways["switch"], 0)
        self.assertGreater(ways["carry"], 4 * ways["switch"])
        self.assertGreater(same, 0.9 * ways["carry"])
        self.assertGreater(bed, 0.9 * beds)

    def test_the_voice_keeps_its_place(self):
        for g in ("boom bap", "drill", "g-funk", "r&b"):
            for i in range(6):
                S = beat(g, i * 29 + 7)
                way, a, b = C._voice_window(S.feel, S.replay["seed"])
                pf = max(1, int(round(S.bpm / S.felt)))
                ph = 2 * pf * S.bar_s
                for name, b0, nb in S.sections:
                    if name.startswith("verse"):
                        for n in has(S, "lead", b0, nb):
                            x = ((n[0] - b0 * S.bar_s + 0.05) % ph) / ph
                            self.assertTrue(a - 0.03 <= x <= b + 0.03, (g, i, name, x, way))

    def test_an_answer_is_quieter_than_the_hook(self):
        import numpy as np
        for i in range(8):
            S = beat("boom bap", i * 23 + 1)
            v = [n[3] for nm, b0, nb in S.sections if nm.startswith("verse") for n in has(S, "lead", b0, nb)]
            h = [n[3] for nm, b0, nb in S.sections if nm.startswith("hook") for n in has(S, "lead", b0, nb)]
            if v and h:
                self.assertLess(np.mean(v), np.mean(h) + 0.02)

    def test_older_beats_do_not_know_it(self):
        self.assertNotIn("carry", beat("boom bap", 5, 27).design)

    def test_the_reason_is_written_down(self):
        self.assertIn("goes on", K.say(next(S for S in (beat("r&b", i) for i in range(1, 20)) if (S.design.get("carry") or {}).get("way") == "carry")))


if __name__ == "__main__":
    unittest.main()
