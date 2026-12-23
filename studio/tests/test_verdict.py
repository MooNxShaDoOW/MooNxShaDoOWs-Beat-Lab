"""The verdict follows how serious the problems are (checked against MooNxShaDoOW's own ratings)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import critic as C
except Exception:   # the critic needs numpy etc.; skip on a bare checkout
    C = None


@unittest.skipIf(C is None or not hasattr(C, "verdict_of"), "critic not importable here")
class Verdict(unittest.TestCase):
    def test_clean_is_good(self):
        self.assertEqual(C.verdict_of([], "beat"), "GOOD")

    def test_one_small_note_is_still_good(self):
        self.assertEqual(C.verdict_of(["narrow"], "beat"), "GOOD")

    def test_wrong_genre_alone_is_weak(self):
        self.assertEqual(C.verdict_of(["vibe"], "beat"), "WEAK")

    def test_wrong_genre_plus_more_is_bad(self):
        self.assertEqual(C.verdict_of(["vibe", "narrow"], "beat"), "BAD")

    def test_many_small_notes_add_up(self):
        self.assertEqual(C.verdict_of(["narrow", "energy", "mix_ref", "groove", "mix", "loose"], "beat"), "BAD")

    def test_clicks_count_full(self):
        self.assertEqual(C.verdict_of(["clicky"], "beat"), "WEAK")

    def test_clarity_drums_info_only_for_composed_beats(self):
        self.assertIn("clarity", C.INFO_ONLY["beat"])
        self.assertIn("drums", C.INFO_ONLY["beat"])
        self.assertNotIn("restyle", C.INFO_ONLY)   # remixes: real separation smear still counts


@unittest.skipIf(C is None or not hasattr(C, "verdict_of"), "critic not importable here")
class TeamRespectsMixer(unittest.TestCase):
    def test_his_choices_are_not_marked_down(self):
        ev = {"problems": [], "works": [], "lines": [], "verdict": "GOOD", "mix": {"movement_db": 1.2, "mid_verse": 0.8},
              "aspects": {"energy": 0.5}}
        r = {"hook_lift_db": 1.0, "intro_sec": 0, "duration": 250, "hooks": [90, 150], "ticks": {"rate": 6, "spike_db": 30},
             "fade_db": 0, "phase": 0.1, "lufs": -11, "true_peak": -2}
        name = "Trap_178BPM_Am_Hook1@90s_Hook2@150s.mp3"
        C._STATE.pop("user_choices", None)
        before = {t[0]: t[1] for t in C._panel(ev, r, "beat", name)}
        C._STATE["user_choices"] = {k: "x" for k in ("flat_hooks", "clicky", "busy", "tempo", "verse_len", "length",
                                                     "intro_off", "outro_off", "phase", "energy")}
        try:
            after = {t[0]: t[1] for t in C._panel(ev, r, "beat", name)}
            remix = {t[0]: t[1] for t in C._panel(ev, r, "restyle", name)}
        finally:
            C._STATE.pop("user_choices", None)
        for role in before:
            self.assertGreaterEqual(after[role], before[role], role)
        self.assertGreater(sum(after.values()), sum(before.values()) + 10)
        self.assertLessEqual(remix["Engineer"], before["Engineer"])   # remixes: Mixer choices never apply


class OurOwnChoicesAreNotFaults(unittest.TestCase):
    """23 Dec: the first v1.4 beat on his PC got 6.5 for 'too quiet' (-14 is the level we chose) and 'the drums drift' (two
    planned half-time switches, every hit written on one tempo)."""
    R = {"name": "BoomBap_95BPM_Dm.mp3", "kbps": 320, "duration": 210.0, "lufs": -13.9, "true_peak": -2.5, "dropouts": 0,
         "steadiness": 0.29, "bpm": 95.0, "drums_stem": True, "fade_db": 10.0, "lra": 6.0, "width": 0.2, "bass_share": 0.45, "high_share": 0.02}

    def test_the_final_check(self):
        import trackcheck as T
        old = [t for l, t in T._verdicts(dict(self.R)) if l == "WARN"]
        new = [t for l, t in T._verdicts(dict(self.R, composed=True, level_lo=-15.5)) if l == "WARN"]
        self.assertTrue(any("too quiet" in t for t in old) and any("unsteady" in t for t in old), old)
        self.assertFalse(any("too quiet" in t or "unsteady" in t for t in new), new)
        self.assertTrue(any("too quiet" in t for l, t in T._verdicts(dict(self.R, composed=True, level_lo=-15.5, lufs=-17.0)) if l == "WARN"))
        self.assertTrue(any("unsteady" in t for l, t in T._verdicts(dict(self.R, composed=True, steadiness=0.1)) if l == "WARN"))

    @unittest.skipIf(C is None or not hasattr(C, "_clicky"), "critic not importable here")
    def test_ticks_nobody_hears(self):
        self.assertFalse(C._clicky({"rate": 4.4, "spike_db": 44.4, "out_db": -29.7}))   # soft hats over a dark bridge (g-funk, 98 BPM)
        self.assertFalse(C._clicky({"rate": 5.2, "spike_db": 35.7, "out_db": -22.1}))   # plain drums over a choir (phonk, 132 BPM)
        self.assertFalse(C._clicky({"rate": 5.0, "spike_db": 30.4, "out_db": -19.5}))   # plain drums over dark keys (drill, 138 BPM)
        self.assertTrue(C._clicky({"rate": 4.4, "spike_db": 30.0, "out_db": -14.0}))
        self.assertTrue(C._clicky({"rate": 1.0, "spike_db": 5.0, "out_db": -6.0}))

    @unittest.skipIf(C is None or not hasattr(C, "_panel"), "critic not importable here")
    def test_the_team(self):
        ev = {"problems": [], "works": [], "mix": {}, "aspects": {}}
        text = lambda r: str(C._panel(ev, r, "beat", self.R["name"]))
        self.assertIn("off target", text(dict(self.R)))
        new = text(dict(self.R, composed=True, level_lo=-15.5))
        self.assertNotIn("off target", new)
        self.assertNotIn("drift", new)


if __name__ == "__main__":
    unittest.main()
