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


@unittest.skipIf(C is None or not hasattr(C, "normal_of"), "critic not importable here")
class TheTeamStaysWithinReason(unittest.TestCase):
    """Every member asks for what is normal in the genre, not for the most of it."""
    NAME = "GFunk_94BPM_Am_Hook1@46s.mp3"

    def hear(self, verse=0.39, hook=0.45, genre="g-funk", name=None, **k):
        ev = {"problems": [], "works": [], "lines": [], "verdict": "GOOD", "mix": {"mid_verse": verse, "mid_hook": hook, "movement_db": k.pop("move", 2.5), "high": 0.03}, "aspects": {}}
        r = dict({"composed": True, "level_lo": -15.5, "drums_stem": True, "steadiness": 0.3, "hook_lift_db": 1.2, "intro_sec": 5, "duration": 160, "hooks": [46, 108], "ticks": {}, "fade_db": 6,
                  "phase": 0.5, "lufs": -14, "true_peak": -2.2, "lra": 5, "dna": {"genre": genre}}, **k)
        return {t[0]: t for t in C._panel(ev, r, "beat", name or self.NAME)}

    def test_room_for_vocals_has_two_sides(self):
        good, busy, bare = self.hear(), self.hear(verse=0.9, hook=0.9), self.hear(verse=0.10, hook=0.45)
        for who in ("Singer", "Rapper"):
            self.assertGreater(good[who][1], busy[who][1], who)
            self.assertGreater(good[who][1], bare[who][1], who)
            self.assertFalse([t for k, t in good[who][3] if k == "-"], who)

    def test_emptier_is_not_better(self):
        self.assertLessEqual(self.hear(verse=0.2, hook=0.3)["Singer"][1], self.hear()["Singer"][1])

    def test_a_fuller_hook_is_enough(self):
        level, loud = self.hear(), self.hear(hook_lift_db=7.0)
        for who in ("Producer", "Listener", "DJ"):
            self.assertFalse([t for k, t in level[who][3] if k == "-"], who)
            self.assertGreaterEqual(level[who][1], loud[who][1], who)

    def test_a_genre_keeps_its_own_tempo_and_kick(self):
        fast = self.hear(genre="drill", name="Drill_144BPM_Am.mp3")
        self.assertFalse([t for k, t in fast["Singer"][3] if k == "-" and "BPM" in t])
        self.assertFalse([t for k, t in self.hear(genre="pop", kick_pattern="every beat", name="Pop_120BPM_C.mp3")["Rapper"][3] if k == "-" and "kick" in t])

    def test_the_numbers_stay_sane(self):
        for g in ("", "g-funk", "boom bap", "trap", "plugg", "pop", "no such genre"):
            n = C.normal_of(g)
            self.assertTrue(0.62 <= n["busy"] <= 0.82 and 0.8 <= n["still"] <= 2.0 and n["jumpy"] >= 9 and 0.06 <= n["harsh"] <= 0.10, (g, n))

    def test_real_faults_still_count(self):
        clean, bad = self.hear(), self.hear(clicks=2, phase=0.0, true_peak=0.5)
        self.assertGreater(clean["Engineer"][1], bad["Engineer"][1] + 3)
        self.assertLess(self.hear(ticks={"rate": 5, "spike_db": 30, "out_db": -10})["Listener"][1], clean["Listener"][1])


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

    def test_mud_is_more_than_the_genres_own_songs_have(self):
        import trackcheck as TC
        self.assertGreater(C.low_of("rage"), .9)                               # (its songs have 77 to 95% under 120 Hz)
        self.assertEqual((C.low_of("lo-fi"), C.low_of("nothing like it"), C.low_of("")), (.85, .85, .85))
        src = open(TC.__file__, encoding="utf-8").read()
        self.assertIn('judge.low_of(', src)                                    # both judges hold it to the same limit

    def test_ticks_of_a_breakdown_are_not_the_beat(self):
        import ast
        import numpy as np
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        f = ast.parse(open(os.path.join(here, "studio_parts", "05_team_listening.py"), encoding="utf-8").read())
        want = {"_ticks", "_ticks_at", "_is_clicky", "_is_ticky", "CLICKY"}
        ns = {"np": np, "FFMPEG": "", "subprocess": None}
        exec(compile(ast.Module([n for n in f.body if getattr(n, "name", "") in want or isinstance(n, ast.Assign) and n.targets[0].id in want], []), "ticks", "exec"), ns)
        bad, good = {"rate": 4.1, "spike_db": 35.2, "out_db": -15.9}, {"rate": 5.9, "spike_db": 7.5, "out_db": -25.3}

        class Run:
            stdout = np.zeros(44100 * 200, np.float32).tobytes()
        ns["subprocess"] = type("S", (), {"run": staticmethod(lambda *a, **k: Run)})
        for at, out in (({.3: bad, .5: good, .7: good}, good), ({.3: bad, .5: bad, .7: good}, bad), ({.3: bad, .5: bad, .7: bad}, bad), ({.3: good, .5: bad, .7: bad}, good)):
            ns["_ticks_at"] = lambda x, s, at=at: at[s]
            self.assertEqual(ns["_ticks"]("a.mp3"), out)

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
