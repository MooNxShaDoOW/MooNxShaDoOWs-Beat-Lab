"""23 Dec (MooNxShaDoOW: "drums must be played logically like humans would, a well structured rhythm according to genre and subgenre")."""
import random
import statistics as st
import unittest

import _setup  # noqa: F401
import composer as C
import grooves as GV
import styles as ST

ALL = [(g, "") for g in C.GENRES] + [(s["parent"], n) for n, s in ST.STYLES.items()]


def beat(g, style="", seed=77, **k):
    return C.compose(g, None, None, seed, "", None, 170.0, {"piano", "bass_guitar", "flute", "strings"}, recent=[], style=style, **dict(dict(prefs={}), **k))


def per_bar(S, parts, b):
    return [n for n in S.drums if n[1] in parts and b * S.bar_s - .04 <= n[0] < (b + 1) * S.bar_s - .04]


class Rhythm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.B = {(g, s, sd): beat(g, s, sd) for g, s in ALL for sd in (7, 189)}

    def test_two_hands(self):
        for k, S in self.B.items():
            D = sorted(S.drums)
            for i, (t, _, _) in enumerate(D):
                P = {("snare" if p == "clap" else p) for x, p, _ in D[i:i + 8] if x - t < .015} & {"snare", "hat", "ohat", "rim", "perc", "crash"}
                self.assertLessEqual(len(P), 2, (k, t, P))

    def test_the_kick_carries_the_verse(self):
        for (g, s, sd), S in self.B.items():
            if g == "plugg":
                continue
            n = [len(per_bar(S, ("kick",), b)) for k, b0, nb in S.sections if k.startswith("verse") for b in range(b0, b0 + nb)]
            self.assertGreaterEqual(st.mean(n), 1.5 if (g, s) == ("pop", "") else 1.7, (g, s, sd))   # (some kinds of pop: one and three, no more)
            self.assertLess(sum(x <= 1 for x in n) / len(n), .36 if s.startswith("jerk") or (g, s) == ("pop", "") else .25, (g, s, sd))   # (a pop verse may start without its kick; jerk: the snares lead, few kicks)

    def test_every_section_ends_with_a_turn(self):
        for key, S in self.B.items():
            s = S.bar_s / 32
            see = lambda b: {(p, round((t - b * S.bar_s) / s)) for t, p, _ in per_bar(S, ("kick", "snare", "clap", "hat", "ohat", "rim", "perc"), b)}
            for k, b0, nb in S.sections:
                if k.startswith(("verse", "hook")) and nb >= 4:
                    self.assertNotEqual(see(b0 + nb - 1), see(b0 + nb - 3), (key, k))

    def test_bass_and_kick_do_not_stumble(self):
        near = all_ = 0
        for key, S in self.B.items():
            if "house" in str(key):                                           # there the bass plays around the kick on purpose (house.py)
                continue
            B = [n[0] for n in S.notes["bass"]]
            for t, p, _ in S.drums:
                if p == "kick" and B:
                    d = min(abs(t - x) for x in B)
                    all_ += 1
                    near += .05 < d < S.bar_s / 16 * 1.3
        self.assertLess(near / all_, .06)

    def test_a_sentence_of_four_bars(self):
        for g in GV.LINE:
            sn = (8, 24) if g in GV.HALF else (4, 12, 20, 28)
            seen, last = set(), []
            for i in range(80):
                G = GV.sentence(g, i * 31 + 1, sn, last)
                last = ([{"groove": {"kick": list(G["kick"])}}] + last)[:8]
                seen.add(G["kick"])
                for k in (G["kick"], G["kick_turn"]):
                    self.assertFalse(g != "pop" and set(k) & set(sn))
                    self.assertFalse([x for x in k if (x + 1) % 32 in k and (x + 2) % 32 in k], (g, k))
                    self.assertTrue(any(x < 16 for x in k) and any(x > 15 for x in k))
                v, t = GV.ease(g, random.Random(i), G)
                self.assertTrue(set(v) <= set(G["kick"]) and 0 in v)
            self.assertGreater(len(seen), 35, g)

    def test_hooks_are_still_the_same(self):
        for key, S in self.B.items():
            H = [(b0, nb) for k, b0, nb in S.sections if k.startswith("hook")]
            see = lambda b0, nb: [sorted((round((t - b * S.bar_s) / S.bar_s * 32)) for t, _, _ in per_bar(S, ("kick",), b)) for b in range(b0, b0 + min(nb, 4))]
            for h in H[1:]:
                self.assertEqual(see(*H[0]), see(*h), key)

    def test_his_mixer_still_decides(self):
        for a in ({"feel": {"drums": "strict"}},):
            S = beat("trap", seed=5, prefs=a)
            self.assertFalse(getattr(S, "turned_ends", 0))
        S = beat("boom bap", seed=5, prefs={"mute": ["kick"]})
        self.assertTrue(S.drums)

    def test_old_beats_do_not_know_about_it(self):
        S = beat("boom bap", seed=5, variety=23)
        self.assertNotIn("kick_turn", S.design["groove"])


if __name__ == "__main__":
    unittest.main()
