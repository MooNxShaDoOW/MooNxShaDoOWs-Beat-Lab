"""Boom bap, hip hop, lo-fi and their styles, 25 Dec (tuning version 41): basses that play more than four patterns, loops that move, and sounds of their own."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bass_ways as BW
import composer as C
import instruments as I
import movement as MO
import styles as SY
import tuning as T

AV = set(I.SPECS) | set(I.SYNTHS)
ALL = (("boom bap", ""), ("boom bap", "jazz rap"), ("hip hop", ""), ("hip hop", "modern west coast"), ("hip hop", "new orleans bounce"), ("lo-fi", ""), ("lo-fi", "jazzhop"))
METAL = {"bell", "glock", "xylo", "celesta", "music_box", "hand_chimes", "tubular_bells", "toy_piano", "epiano_bell"}
_made = {}


def beats(genre, style="", n=8, variety=41):
    k = (genre, style, n, variety)
    if k not in _made:
        out, rec = [], []
        for sd in range(5101, 5101 + n):
            S = C.compose(genre, None, None, sd, "", None, 160.0, AV, prefs={}, recent=rec, variety=variety, **({"style": style} if style else {}))
            rec = ([{"design": dict(S.design), "inst": dict(S.inst), "bpm": S.bpm, "key": S.key, "bass": S.inst.get("bass"), "prog": list(S.prog)}] + rec)[:6]
            out.append(S)
        _made[k] = out
    return _made[k]


def bar_notes(S, p, b):
    return [n for n in S.notes.get(p) or [] if b * S.bar_s - .03 <= n[0] < (b + 1) * S.bar_s - .03]


class Bass(unittest.TestCase):
    def test_a_figure_is_playable_on_every_chord(self):
        for way, W in BW.WAYS.items():
            if not W:
                continue
            home = next(((g, "") if g in C.GENRES else (SY.STYLES[g]["parent"], g) for g, h in {**BW.HOME, **BW.HOME_808}.items() if way in h), ("hip hop", "new orleans bounce"))
            for sd in range(40):
                f = BW.pick(*home, "808" if way == "riff" else "tuba" if way == "tuba" else "bass_guitar", sd, [(0, 6, 10, 16, 22, 26)])
                if f["way"] != way:
                    continue
                deep = way == "riff"
                for deg in range(7):
                    sc = [0, 2, 3, 5, 7, 8, 10]
                    tones, root = C.chord_notes(sc, 0, deg, 7)
                    for i in range(8):
                        got = BW.bar(f, i, 8, i > 3, (deg, sc), {p % 12 for p in tones}, root, ((deg + 1) % 7, sc), ((deg + 3) % 7, sc, C.chord_notes(sc, 0, (deg + 3) % 7, False)[1]), deep)
                        self.assertEqual(got[0][0], 0)                        # a new chord: the bass says it
                        self.assertEqual(got[0][2] % 12, root % 12)
                        for a, b in zip(got, got[1:]):
                            self.assertLess(a[0] + a[1], b[0])               # one string
                        for p, ln, m, v, _ in got:
                            self.assertTrue((24 if deep else 28) <= m <= (40 if deep else 50), (way, m))
                            self.assertGreater(ln, .3)
                            self.assertTrue(m % 12 in {x % 12 for x in tones} or ln <= 1.4, (way, p, ln, m))

    def test_beats_have_their_own_lines(self):
        for g, s in ALL + (("r&b", ""), ("pop", "")):
            B = [S for S in beats(g, s) if (S.design.get("bass_way") or {}).get("bars")]
            self.assertGreaterEqual(len({str(S.design["bass_way"]["bars"]) for S in B}), len(B), (g, s))
            self.assertLess(max([BW.like(a.design["bass_way"], b.design["bass_way"]) for a, b in zip(B, B[1:])] or [0]), .8)

    def test_the_styles_are_not_each_other(self):
        for S in beats("hip hop", "modern west coast"):
            self.assertEqual((S.inst["bass"], S.design["bass_way"]["way"]), ("808", "riff"))
            self.assertIn(len({x[2] % 7 for b in S.design["bass_way"]["bars"] for x in b}), (3, 4))
        self.assertTrue({S.design["bass_way"]["way"] for S in beats("hip hop", "new orleans bounce", 16)} >= {"kick", "jump"})
        self.assertTrue(all(S.inst["bass"] == "upright_bass" and S.design["bass_way"]["way"] in ("phrase", "sing", "walk") for S in beats("boom bap", "jazz rap")))

    def test_no_book_where_the_bass_has_its_own(self):
        self.assertIsNone(BW.pick("g-funk", "", "moog_bass", 1))
        self.assertIsNone(BW.pick("pop", "tech house", "fm_bass", 1))
        self.assertIsNone(BW.pick("trap", "", "reese", 1))
        self.assertIsNone(BW.pick("hip hop", "", "808", 1))                   # (it follows the kick)


class Movement(unittest.TestCase):
    def test_no_verse_is_left_with_one_part(self):
        for g, s in ALL:
            for S in beats(g, s):
                for name, b0, nb in S.sections:
                    if name.startswith("verse"):
                        T_ = S.bar_s
                        thin = sum(sum(any(n[0] < (b + 1) * T_ - .05 and n[0] + n[2] > b * T_ + .05 for n in S.notes.get(p) or []) for p in MO.MEL) < 2 for b in range(b0, b0 + nb))
                        self.assertLessEqual(thin / nb, .25, (g, s, S.seed, name))

    def test_verses_stay_under_the_genres_most(self):
        import carry
        for g, s in ALL:
            for S in beats(g, s):
                n = [sum(any(a * S.bar_s <= x[0] < (a + 4) * S.bar_s for x in S.notes.get(p) or []) for p in MO.MEL) for k, b0, nb in S.sections if k.startswith("verse") for a in range(b0, b0 + nb, 4)]
                self.assertLessEqual(sum(n) / len(n), carry._most(S) + .4, (g, s, S.seed))

    def test_something_changes_every_eight_bars(self):
        for g, s in ALL:
            for S in beats(g, s):
                who = lambda a: {p for p in S.notes if any(bar_notes(S, p, b) for b in range(a, a + 4))} | {d[1] for d in S.drums if a * S.bar_s <= d[0] < (a + 4) * S.bar_s}
                for name, b0, nb in S.sections:
                    if name.startswith("verse"):
                        W = [who(a) for a in range(b0, b0 + nb - 3, 4)]
                        self.assertFalse(any(x == y == z == q for x, y, z, q in zip(W, W[1:], W[2:], W[3:])), (g, s, S.seed, name))

    def test_the_drums_leave_and_come_back(self):
        got = [S for g, s in ALL for S in beats(g, s) if S.design.get("drums_out")]
        self.assertTrue(got)
        for S in got:
            for b in S.design["drums_out"]:
                self.assertTrue(any(k.startswith("verse") and b0 < b < b0 + nb - 1 for k, b0, nb in S.sections))
                self.assertTrue(bar_notes(S, "bass", b) or bar_notes(S, "chords", b))
                self.assertTrue(any((b + 1) * S.bar_s - .05 <= d[0] < (b + 2) * S.bar_s for d in S.drums))
        quiet = C.compose("hip hop", None, None, 5101, "", None, 160.0, AV, prefs={"feel": {"drums": "strict"}}, recent=[], variety=41)
        self.assertNotIn("drums_out", quiet.design)

    def test_hooks_are_one_hook(self):
        for g, s in ALL:
            for S in beats(g, s):
                H = [(b0, nb) for k, b0, nb in S.sections if k.startswith("hook")]
                for p in S.notes:
                    look = lambda b: [(round(n[0] - b * S.bar_s, 2), n[1]) for q in range(min(nb for _, nb in H)) for n in bar_notes(S, p, b + q)]
                    self.assertTrue(all(look(b) == look(H[0][0]) for b, _ in H[1:]), (g, s, S.seed, p))


class Sounds(unittest.TestCase):
    def test_nothing_rings_and_no_choir(self):
        for g, s in ALL:
            for S in beats(g, s):
                self.assertFalse((METAL | {"choir", "choir_aah"}) & {S.inst.get(p) for p in S.notes if S.notes[p]}, (g, s, S.seed))

    def test_west_coast_is_not_g_funk(self):
        for S in beats("hip hop", "modern west coast"):
            self.assertFalse({"gfunk_whistle", "talkbox", "wah_guitar", "clavinet", "epiano", "epiano_trem", "wurli", "epiano_soft"} & set(S.inst.values()))

    def test_a_named_sound_still_wins(self):
        S = C.compose("lo-fi", None, None, 5, "glockenspiel melody", None, 160.0, AV, prefs={}, recent=[], variety=41)
        self.assertIn("glock", S.inst.values())
        S = C.compose("hip hop", None, None, 5, "", None, 160.0, AV, prefs={"inst": {"lead": {"bell": 100}}}, recent=[], variety=41)
        self.assertEqual(S.inst["lead"], "bell")

    def test_tempo_and_swing(self):
        for (g, s), (lo, hi) in {("boom bap", "jazz rap"): (88, 102), ("lo-fi", "jazzhop"): (82, 98), ("hip hop", ""): (80, 100)}.items():
            self.assertTrue(all(lo <= S.bpm <= hi for S in beats(g, s)))
        self.assertGreater(len({S.swing for S in beats("boom bap")}), 4)
        self.assertTrue(all(S.swing == 0 for S in beats("hip hop", "modern west coast")))
        S = C.compose("boom bap", None, None, 5, "", None, 160.0, AV, prefs={"feel": {"swing": "none"}}, recent=[], variety=41)
        self.assertEqual(S.swing, 0)


class Drums(unittest.TestCase):
    soft = staticmethod(lambda S, b: {round((t / S.bar_s - b) * 16) for t, p, v in S.drums if p == "snare" and v < .3 and b * S.bar_s - .03 <= t < (b + 1) * S.bar_s - .03})

    def test_a_ghost_has_its_place(self):
        for g, s in ALL:
            for S in beats(g, s):
                W = S.design["drum_ways"]
                self.assertLessEqual(len(W["places"]), 2)
                got = {q for b in range(S.n_bars) for q in self.soft(S, b)}
                self.assertLessEqual(got, {p // 3 for p in W["places"]} | {12}, (g, s, S.seed))   # (12: the first stroke of bounce's roll back in)

    def test_west_coast_is_clean_and_clapped(self):
        for S in beats("hip hop", "modern west coast"):
            self.assertEqual(S.design["drum_ways"]["places"], [])
            main = [t for t, p, v in S.drums if p == "snare" and v > .6]
            claps = [t for t, p, _ in S.drums if p == "clap"]
            self.assertGreater(sum(any(abs(t - c) < .01 for c in claps) for t in main), .9 * len(main))

    def test_bounce_claps_in_its_hooks(self):
        for S in beats("hip hop", "new orleans bounce"):
            for k, b0, nb in S.sections:
                n = sum(p == "clap" and b0 * S.bar_s <= t < (b0 + nb) * S.bar_s for t, p, _ in S.drums)
                self.assertTrue(n >= 1.5 * nb if k.startswith("hook") else n <= 6, (S.seed, k, n))

    def test_no_foreign_fills(self):
        for g, s in ALL:
            for S in beats(g, s):
                self.assertFalse([m for m in S.moves if any(w in m for w in ("perc", "stutter", "half-time", "flip"))], (g, s))
                x = sorted(t for t, p, _ in S.drums if p == "snare")
                self.assertFalse([a for a, b, c in zip(x, x[1:], x[2:]) if c - a < .15], (g, s, S.seed))      # no 32nds

    def test_strict_drums_stay_strict(self):
        import drum_ways as DW
        for g, s in ALL:
            W = DW.pick(g, s, 3, {"drums": "strict"})
            self.assertEqual((W["places"], W["fill"], W["hands"]), ([], "none", None))
        self.assertIsNone(DW.pick("trap", "", 3))
        self.assertIsNone(DW.pick("g-funk", "", 3))

    def test_jazz_basses_sing(self):
        for S in beats("boom bap", "jazz rap") + beats("lo-fi", "jazzhop"):
            F = S.design["bass_way"]
            self.assertTrue({x[2] for b in F["bars"] for x in b} & {2, 5, 6, -1})
            self.assertTrue({"step", "walk"} & set(F["turns"]))               # both end one step beside where they go next


class Before(unittest.TestCase):
    def test_older_beats_know_nothing_of_it(self):
        for g, s in ALL:
            S = beats(g, s, 1, 40)[0]
            self.assertFalse({"bass_way", "drums_out", "drum_ways"} & set(S.design))
        with T.as_of(40):
            self.assertEqual(tuple(SY.dna("lo-fi", "jazzhop")["bpm"]), (86, 96))


class ReviewOf43(unittest.TestCase):
    def test_the_bass_comes_back_after_a_stop(self):
        for g, st in (("boom bap", ""), ("hip hop", ""), ("hip hop", "new orleans bounce")):
            for s in range(900, 912):
                S = C.compose(g, None, None, s, "", None, 100.0, style=st, prefs={}, recent=[], variety=43)
                self.assertTrue(all(n[2] > 0 for n in S.notes["bass"]), (g, st, s))
                has, gap, worst = {int((n[0] + .03) / S.bar_s) for n in S.notes["bass"]}, 0, 0
                for name, a, long in S.sections:
                    for b in range(a, a + long):
                        gap = 0 if b in has or not name.startswith(("verse", "hook")) else gap + 1
                        worst = max(worst, gap)
                self.assertLessEqual(worst, 4 * max(1, int(round(S.bpm / S.felt))), (g, st, s))

    def test_no_minor_ninth_at_the_bottom_of_a_chord(self):
        import keys as K
        import tuning
        from types import SimpleNamespace as NS
        me = NS(par=None, root_out=False, who="r&b", way="held", x="strings", down=False)
        cls = next(c for c in vars(K).values() if isinstance(c, type) and hasattr(c, "grip"))
        far = lambda v: {b - a for a in v for b in v}
        chord = [52, 55, 59, 72]                                              # C major seventh, the C on top
        self.assertNotIn(13, far(cls.grip(me, chord, 48, False)))
        self.assertEqual({m % 12 for m in cls.grip(me, chord, 48, False)}, {m % 12 for m in chord})   # (still the same chord)
        with tuning.as_of(42):
            self.assertEqual(cls.grip(me, chord, 48, False), chord)           # (an older beat keeps its hands)
        self.assertNotIn(13, far(K.no_sting([54, 67, 71], (4, 7, 11, 6), 4)))
        self.assertIn(13, far(K.no_sting([52, 65, 68], (4, 8, 11, 5), 4)))    # over its own root it is meant


if __name__ == "__main__":
    unittest.main()
