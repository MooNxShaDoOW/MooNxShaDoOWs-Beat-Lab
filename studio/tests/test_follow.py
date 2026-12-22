"""Beat like a song -> Follow it closely (19 Dec): the beat plays the linked song's chord loop and follows its layout,
never its melody. Checks the loop finder, the layout, the composer using both, and that the judges treat it as his choice."""
import random
import unittest

import _setup  # noqa: F401
import composer as C
import remix_composer as RC

LAYOUT = [("intro", 4), ("verse", 16), ("hook", 8), ("verse", 16), ("hook", 8), ("bridge", 4), ("hook", 8), ("outro", 4)]


class ChordLoop(unittest.TestCase):
    def test_finds_the_repeating_loop_at_any_phase(self):
        bars = [3] + [0, 5, 3, 4] * 6 + [2]
        self.assertEqual(RC.chord_loop(bars), ([0, 5, 3, 4], 1))

    def test_folds_slow_chord_changes(self):
        self.assertEqual(RC.chord_loop([0, 0, 5, 5] * 6), ([0, 5], 2))
        self.assertEqual(RC.chord_loop([4] * 16), ([4], 4))

    def test_no_loop_means_nothing_to_follow(self):
        self.assertEqual(RC.chord_loop([1, 2, 3, 4, 5, 6, 0, 1, 2, 6, 5, 4, 3, 2, 1, 0]), (None, 0))

    def test_layout_merges_tiny_pieces_and_mid_song_intros(self):
        runs = [("intro", 0, 4), ("verse1", 4, 16), ("hook1", 20, 8), ("intro", 28, 1), ("outro", 29, 4), ("verse2", 33, 8),
                ("hook2", 41, 8), ("outro", 49, 4)]
        self.assertEqual(RC.song_layout(runs), [("intro", 4), ("verse", 16), ("hook", 9), ("bridge", 4), ("verse", 8),
                                                ("hook", 8), ("outro", 4)])


class Composer(unittest.TestCase):
    def fw(self, bpm=92.0):
        return {"song_bpm": bpm, "minor": True, "prog": [0, 5, 2, 6], "per": 1, "layout": LAYOUT}

    def test_plays_the_songs_chords_and_layout(self):
        for g in ("trap", "boom bap", "r&b"):
            S = C.compose(g, 92.0, "Am", seed=5, duration=210, follow=self.fw())
            self.assertEqual(S.form, "song")
            self.assertEqual(S.prog, [0, 5, 2, 6])
            self.assertEqual(S.scale_name, "minor")
            self.assertEqual([n for n, _, _ in S.sections], ["intro", "verse1", "hook1", "verse2", "hook2", "bridge", "hook3", "outro"])
            self.assertAlmostEqual(S.hook1, 52, delta=3)                    # where the song's own hook comes in
            per_song_bar = S.bpm / 92.0                                         # trap plays 2 of its bars per song bar
            self.assertEqual([d for d, _ in S.chords[:int(4 * per_song_bar)]][::int(per_song_bar)], [0, 5, 2, 6])
            self.assertAlmostEqual(S.duration, S.n_bars * S.bar_s, places=3)

    def test_mixer_replay_lines_up(self):
        S = C.compose("trap", 92.0, "Am", seed=9, duration=210, follow=self.fw())
        rp = S.replay
        S2 = C.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"], None,
                       rp["felt_bpm"], rp["freedom"], None, prefs=rp["prefs"], recent=rp["recent"], alt=3,
                       form_hist=rp.get("form_hist"), follow=rp.get("follow"))
        self.assertEqual((S2.sections, S2.chords), (S.sections, S.chords))

    def test_judges_count_the_songs_layout_as_his_choice(self):
        S = C.compose("trap", 92.0, "Am", seed=5, duration=210, follow=dict(self.fw(), layout=[("verse", 4), ("hook", 8), ("verse", 8), ("hook", 8)]))
        self.assertEqual(S.form, "song")
        self.assertIn("length", C.user_choices(S))
        self.assertIn("intro_off", C.user_choices(S))
        self.assertTrue(all(ok for ok, rule in C.producer_review(S) if "Hook 1" in rule))

    def test_any_song_layout_keeps_two_or_three_hooks(self):
        for i in range(150):
            r = random.Random(i)
            lay = [(r.choice(["intro", "verse", "hook", "bridge", "outro"]), r.randint(1, 24)) for _ in range(r.randint(2, 14))]
            b = r.uniform(60, 170)
            S = C.compose(r.choice(list(C.GENRES)), b, "Am", seed=i, duration=r.choice([150, 210]),
                          follow={"song_bpm": b, "minor": True, "prog": [0, 3], "per": r.choice([1, 2]), "layout": lay})
            self.assertEqual(len(S.chords), S.n_bars)
            if S.form == "song":
                self.assertIn(sum(1 for n, _, _ in S.sections if n.startswith("hook")), (2, 3))

    def test_without_follow_nothing_changes(self):
        a = C.compose("trap", 140.0, "Am", seed=11, duration=210, recent=[], form_hist={"all1": [], "g3": [], "seen": []})
        b = C.compose("trap", 140.0, "Am", seed=11, duration=210, recent=[], form_hist={"all1": [], "g3": [], "seen": []}, follow=None)
        self.assertEqual((a.sections, a.chords, a.prog), (b.sections, b.chords, b.prog))
        self.assertNotEqual(a.form, "song")


if __name__ == "__main__":
    unittest.main()


class FollowHooksLiftV10(unittest.TestCase):
    """22 Dec: a beat following a song's layout keeps the song's hook places (his choice) and its hooks lift."""
    def test_follow_hooks_pass_the_check(self):
        import trackcheck as T
        r = {"hooks": [8, 40], "duration": 144.0, "fade_db": 10, "steadiness": 0.5, "bpm": 120, "kbps": 320, "name": "x.mp3",
             "dropouts": 0, "lufs": -11.0, "true_peak": -2.5, "bass_share": 0.55, "high_share": 0.03, "width": 0.25,
             "phase": 0.9, "vocal_lock": None, "hook_lift_db": 2.0, "clicks": 0}
        base = dict(r)
        self.assertIn("WARN", [l for l, t in T._verdicts(base) if "hooks at" in t])
        r["follow_hooks"] = True
        self.assertIn("PASS", [l for l, t in T._verdicts(r) if "hooks at" in t])
