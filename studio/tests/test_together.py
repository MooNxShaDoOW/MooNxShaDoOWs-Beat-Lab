"""The players turn the corner together, and the drift phonk riff has a real one's notes (version 61)."""
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import composer as C  # noqa: E402
import together as TG  # noqa: E402

AV = sorted(set(C.INS.SPECS) | set(C.INS.SYNTHS) | {"cowbell808"})
MIN = [0, 2, 3, 5, 7, 8, 10]


def small(style="dance pop", **notes):
    """Two bars of two seconds: C minor, then its seventh (B flat)."""
    S = types.SimpleNamespace(bar_s=2.0, n_bars=2, tonic=0, chords=[(0, MIN), (6, MIN)], notes=dict(notes), swing=0.0, genre="pop", replay={"style": style},
                              design={"keys": {"way": "stabs"}})
    return S


EARLY = [(1.75, m, .3, .8) for m in (58, 62, 65)]                              # B flat, an eighth before its bar


class Together(unittest.TestCase):
    def test_the_bass_and_the_strings_go_with_an_early_chord(self):
        S = small(chords=EARLY, bass=[(0.0, 36, .4, .9), (1.75, 48, .2, .8)], pad=[(0.0, 63, 1.98, .5)])
        self.assertFalse(TG.check(S)[0])
        TG.play(S)
        self.assertEqual(S.notes["bass"][1][1] % 12, 10)
        self.assertEqual(S.notes["bass"][0], (0.0, 36, .4, .9))
        self.assertLessEqual(sum(S.notes["pad"][0][:1]) + S.notes["pad"][0][2], 1.75)
        self.assertTrue(TG.check(S)[0])

    def test_the_tune_does_not_rub_against_what_moved(self):
        S = small(chords=EARLY, pad=[(1.75, 63, .24, .5)], lead=[(1.75, 75, .24, .9)])   # E flat over a pad that goes to D
        TG.play(S)
        self.assertIn(S.notes["pad"][0][1] % 12, (2, 5, 10))
        self.assertFalse(TG.rubbing(S))

    def test_a_chord_that_comes_on_the_bar_changes_nothing(self):
        on = [(2.0, m, .3, .8) for m in (58, 62, 65)]
        S = small(chords=on, bass=[(1.75, 48, .2, .8)], pad=[(0.0, 63, 1.98, .5)])
        was = {k: list(v) for k, v in S.notes.items()}
        TG.play(S)
        self.assertEqual(S.notes, was)

    def test_a_lone_stab_beside_the_bass_moves_onto_it(self):
        st = 2.0 / 16
        S = small(chords=[(7 * st, m, .2, .8) for m in (60, 63, 67)], bass=[(6 * st, 36, .2, .9)])
        TG.play(S)
        self.assertEqual({n[0] for n in S.notes["chords"]}, {6 * st})
        S = small("neo soul", chords=[(7 * st, m, .2, .8) for m in (60, 63, 67)], bass=[(6 * st, 36, .2, .9)])   # a lazy hand is part of it there
        TG.play(S)
        self.assertEqual({n[0] for n in S.notes["chords"]}, {7 * st})

    def test_a_steady_pulse_is_left_alone(self):
        st = 2.0 / 16
        S = small(chords=[(k * st, m, .1, .8) for k in range(0, 16, 2) for m in (60, 63, 67)], bass=[(k * st, 36, .2, .9) for k in (0, 3, 6, 11, 14)])
        S.design["keys"]["way"] = "pulse"
        TG.play(S)
        self.assertEqual(sorted({round(n[0] / st) for n in S.notes["chords"]}), list(range(0, 16, 2)))

    def test_no_two_stabs_in_one_place(self):
        st = 2.0 / 16
        S = small(chords=[(k * st, m, .1, .8) for k in (10, 11) for m in (60, 63, 67)], bass=[(k * st, 36, .2, .9) for k in (10, 12)])
        TG.play(S)
        self.assertEqual(sorted({round(n[0] / st) for n in S.notes["chords"]}), [10, 12])

    def test_a_hammered_note_belongs_to_the_chord(self):
        S = small("drift phonk", lead=[(t, 74, .1, .9) for t in (0.0, .5, 1.0)])
        TG.play(S)
        self.assertTrue(all(n[1] % 12 in (0, 3, 7) for n in S.notes["lead"]))
        self.assertEqual(len({n[1] for n in S.notes["lead"]}), 1)

    def test_whole_beats(self):
        for g, s, seeds in (("phonk", "drift phonk", (1, 2, 4)), ("pop", "dance pop", (1, 3, 5)), ("r&b", "neo soul", (2,)), ("pop", "house", (2,))):
            for i in seeds:
                S = C.compose(g, seed=i, style=s, variety=61, available=AV)
                self.assertTrue(TG.check(S)[0], (s, i, TG.check(S)))
                if s == "drift phonk":
                    self.assertLess(len(TG.rubbing(S)), .1 * S.n_bars, i)
                    self.assertEqual((S.inst["lead"], S.inst["bass"]), ("cowbell808", "808"), i)
                    b0, nb = next((b, n) for k, b, n in S.sections if k.startswith("hook"))
                    k = sum(b0 * S.bar_s - .03 <= n[0] < (b0 + nb) * S.bar_s - .03 for n in S.notes["lead"]) / nb
                    self.assertTrue(4.5 <= k <= 8.5, (i, k))

    def test_dance_pop_has_a_club_band_and_a_bass_that_loops(self):
        band = {"guitar_acoustic", "nylon_guitar", "epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli"}
        seen = set()
        for i in range(1, 13):
            S = C.compose("pop", seed=i * 7919, style="dance pop", variety=62, available=AV)
            self.assertFalse({x.rstrip("7") for p, x in S.inst.items() if S.notes.get(p)} & band, i)
            seen.add(S.inst["bass"])
            self.assertFalse(getattr(S, "bass_ghosts", 0), i)
        self.assertGreater(len(seen), 1)
        self.assertIn("wurli", C.compose("pop", seed=5, style="dance pop", variety=62, available=AV, prefs={"inst": {"chords": {"wurli": 100}}}).inst.values())   # what somebody set stays

    def test_older_beats_never_meet_it(self):
        self.assertNotIn("together", C.compose("pop", seed=3, style="dance pop", variety=60, available=AV).design)

    def test_what_somebody_set_for_the_voice_stays(self):
        S = C.compose("pop", seed=3, style="dance pop", variety=61, available=AV, prefs={"feel": {"voice": "more"}})
        self.assertEqual(S.feel.get("voice"), "more")


if __name__ == "__main__":
    unittest.main()
