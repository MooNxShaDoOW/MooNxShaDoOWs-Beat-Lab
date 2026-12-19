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


if __name__ == "__main__":
    unittest.main()
