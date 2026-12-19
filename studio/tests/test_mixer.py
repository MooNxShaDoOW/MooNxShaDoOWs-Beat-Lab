"""The Mixer (v1.0): the user's own instruments, volumes and song rules per genre, and every beat re-playable
(volumes, mute, other instruments, a new melody for one part). Runs offline, without sample libraries."""
import json
import os
import random
import unittest

import _setup
import composer as C
import instruments as I

C.HISTORY_FILE = os.path.join(os.environ["BEATLAB_DATA"], "beat_history.json")
EVERYTHING = set(I.SPECS) | {"cowbell808", "gfunk_whistle", "dist_lead", "reese", "moog_bass"}


class Rules(unittest.TestCase):
    def test_hooks_and_sections_always_obey(self):
        bad = []
        for i in range(160):
            r = random.Random(i)
            g = r.choice(sorted(C.GENRES))
            R = {"hooks": r.randint(0, 4)}
            for k in ("intro", "outro", "bridge"):
                if r.random() < 0.5:
                    R[k] = r.random() < 0.5
            S = C.compose(g, None, "", i, "", None, float(r.choice([150, 210, 240])), EVERYTHING, prefs={"rules": R}, recent=[])
            names = [n for n, _, _ in S.sections]
            if (sum(n.startswith("hook") for n in names) != R["hooks"] or (R.get("intro") is False and names[0] == "intro")
                    or (R.get("bridge") is False and "bridge" in names) or (R.get("outro") is False and names[-1] == "outro")
                    or any(not ok for ok, r_ in S.checks if "hook" in r_.lower())):
                bad.append((g, R, names))
            if abs(S.duration - S.n_bars * S.bar_s) > 0.01:
                bad.append((g, R, "length", S.duration, S.n_bars * S.bar_s))
        self.assertEqual(bad[:5], [])

    def test_tempo_key_verse(self):
        S = C.compose("drill", None, "", 3, "", None, 210.0, EVERYTHING, prefs={"rules": {"bpm": [140, 140], "key": "Am"}}, recent=[])
        self.assertEqual((S.bpm, S.key), (140.0, "Am"))
        S = C.compose("drill", 138, "C#m", 3, "", None, 210.0, EVERYTHING, prefs={"rules": {"bpm": 120, "key": "Am"}}, recent=[])
        self.assertEqual((S.bpm, S.key), (138.0, "C#m"), "what he types wins over the saved rules")


class Instruments(unittest.TestCase):
    def test_never_always_and_additions(self):
        for sd in range(25):
            S = C.compose("drill", None, "", sd, "", None, 210.0, EVERYTHING,
                          prefs={"inst": {"lead": {"guitar": 100, "piano": 0}, "chords": {"piano": 0}, "bass": {"bass_guitar": 100}}}, recent=[])
            self.assertEqual(S.inst["lead"], "guitar")               # 'always', even though drill never uses a guitar
            self.assertNotEqual(S.inst["chords"], "piano")           # 'never'
            self.assertEqual(S.inst["bass"], "bass_guitar")

    def test_no_prefs_is_the_studio_default(self):
        a = C.compose("trap", None, "", 11, "", None, 210.0, EVERYTHING, prefs={}, recent=[])
        b = C.compose("trap", None, "", 11, "", None, 210.0, EVERYTHING, prefs={}, recent=[])
        self.assertEqual((a.inst, a.sections, a.notes), (b.inst, b.sections, b.notes))


class Feel(unittest.TestCase):
    def mk(self, g, feel, seed=3):
        return C.compose(g, None, "", seed, "", None, 210.0, EVERYTHING, prefs={"feel": feel}, recent=[])

    def test_every_setting_does_what_it_says(self):
        self.assertEqual(self.mk("trap", {"scale": "major"}).scale_name, "major")
        self.assertEqual(self.mk("drill", {"scale": "dorian"}).scale_name, "dorian")
        self.assertEqual(self.mk("boom bap", {"swing": "none"}).swing, 0.0)
        self.assertGreater(self.mk("trap", {"swing": "heavy"}).swing, 0.2)
        self.assertEqual(self.mk("trap", {"drums": "strict"}).moves, [])
        self.assertEqual(self.mk("lo-fi", {"vinyl": "off"}).texture, 0.0)
        self.assertEqual(self.mk("trap", {"vinyl": "heavy"}).texture, 1.0)
        self.assertTrue(all(v == "dark" for v in self.mk("pop", {"tone": "dark"}).design["tone"].values()))
        self.assertEqual(self.mk("r&b", {"space": "dry"}).design["space"], 0.6)
        self.assertEqual(self.mk("trap", {"width": "wide"}).design["width"], 1.5)
        sp = sum(len(self.mk("trap", {"melody": "sparse"}, sd).notes["lead"]) for sd in range(6))
        bz = sum(len(self.mk("trap", {"melody": "busy"}, sd).notes["lead"]) for sd in range(6))
        self.assertGreater(bz, sp)
        sl0 = sum(1 for sd in range(4) for n in self.mk("drill", {"slides": "none"}, sd).notes["bass"] if n[4] is not None)
        sl3 = sum(1 for sd in range(4) for n in self.mk("drill", {"slides": "many"}, sd).notes["bass"] if n[4] is not None)
        self.assertEqual(sl0, 0)
        self.assertGreater(sl3, 0)

    def test_hook_drop_and_skips(self):
        def gap(S):   # the drums go silent right before hook 2
            h = next(b0 for n, b0, _ in S.sections if n == "hook2") * S.bar_s
            return not any(h - S.bar_s / 2 <= d[0] < h for d in S.drums)
        self.assertTrue(gap(self.mk("trap", {})))
        self.assertFalse(gap(self.mk("trap", {"hook_drop": "off"})))
        self.assertTrue(gap(self.mk("r&b", {"hook_drop": "on"})))
        self.assertGreater(sum(getattr(self.mk("trap", {"skips": "on"}, sd), "skips", 0) for sd in range(5)), 0)
        self.assertEqual(sum(getattr(self.mk("plugg", {"skips": "off"}, sd), "skips", 0) for sd in range(5)), 0)

    def test_defaults_and_bad_values(self):
        for g in C.GENRES:
            d = C.feel_defaults(g)
            self.assertEqual(set(d), set(C.FEEL_OPTS), g)
        self.assertEqual(C.clean_feel({"swing": "huge", "tone": "dark", "x": 1, "chords": 9}), {"tone": "dark"})
        S = self.mk("trap", {"swing": "huge", "scale": "klingon"})   # never crashes, falls back to the genre
        self.assertIn(S.scale_name, C.GENRES["trap"]["scales"])

    def test_replay_with_feel(self):
        feel = {"melody": "busy", "swing": "light", "slides": "many", "chords": "9ths", "scale": "dorian"}
        a = self.mk("drill", feel, 21)
        rp = a.replay
        b = C.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"],
                      set(rp["available"]), rp["felt_bpm"], rp["freedom"], None, prefs=rp["prefs"], recent=rp["recent"],
                      form_hist=rp["form_hist"], alt=4)
        self.assertEqual((a.sections, a.chords, a.inst, a.scale_name), (b.sections, b.chords, b.inst, b.scale_name))


class Replay(unittest.TestCase):
    def test_new_take_keeps_the_beat(self):
        for g in ("trap", "drill", "boom bap", "r&b"):
            a = C.compose(g, None, "", 5, "", None, 210.0, EVERYTHING, prefs={}, recent=[])
            b = C.compose(g, None, "", 5, "", None, 210.0, EVERYTHING, prefs={}, recent=[], alt=3)
            self.assertEqual((a.sections, a.chords, a.inst, a.bpm, a.key), (b.sections, b.chords, b.inst, b.bpm, b.key), g)
            self.assertNotEqual(a.notes["lead"], b.notes["lead"], g)

    def test_replay_survives_later_beats(self):
        import tempfile
        old = C.HISTORY_FILE
        C.HISTORY_FILE = os.path.join(tempfile.mkdtemp(), "h.json")
        try:
            made = []
            for i in range(30):
                S = C.compose(random.Random(i).choice(sorted(C.GENRES)), None, "", 500 + i, "", None, 210.0, EVERYTHING, prefs={})
                C.remember(S)
                made.append(S)
            for S in made:                                            # every later beat changed the history
                rp = S.replay
                args = (rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"],
                        set(rp["available"]), rp["felt_bpm"], rp["freedom"], None)
                kw = dict(prefs=rp["prefs"], recent=rp["recent"], form_hist=rp["form_hist"])
                again = C.compose(*args, **kw)
                self.assertEqual((again.sections, again.notes, again.drums), (S.sections, S.notes, S.drums))
                take = C.compose(*args, alt=9, **kw)
                self.assertEqual((take.sections, take.chords, take.inst), (S.sections, S.chords, S.inst))
        finally:
            C.HISTORY_FILE = old

    def test_gains(self):
        S = C.compose("trap", None, "", 1, "", None, 120.0, EVERYTHING, prefs={"volume": {"bass": 6, "lead": -40}, "mute": ["hats"]}, recent=[])
        U = C.mix_gains(S)
        self.assertAlmostEqual(U["bass"], 10 ** (6 / 20), 3)
        self.assertAlmostEqual(U["lead"], 10 ** (-30 / 20), 4)       # never below -30 dB (that's what mute is for)
        self.assertEqual(U["hats"], 0.0)
        S.mix_edit = {"volume": {"bass": 0}, "mute": []}
        U = C.mix_gains(S)
        self.assertEqual((U["bass"], U["hats"]), (1.0, 1.0))         # the beat's own edit wins over the genre setting


class Settings(unittest.TestCase):
    def test_file_roundtrip_and_restore(self):
        S = _setup.studio()
        S.mixer_settings(reset="all")
        S.mixer_settings(update={"genre": "drill", "inst": {"lead": {"flute": 0}}, "volume": {"bass": 3}, "rules": {"hooks": 2}})
        S.mixer_settings(update={"genre": "all", "volume": {"hats": -4}})
        P = C.user_prefs("drill")
        self.assertEqual(P["volume"], {"hats": -4.0, "bass": 3.0})
        self.assertEqual(P["inst"]["lead"]["flute"], 0.0)
        self.assertEqual(P["rules"]["hooks"], 2)
        self.assertEqual(C.user_prefs("trap")["volume"], {"hats": -4.0})
        S.mixer_settings(reset="drill")
        self.assertNotIn("bass", C.user_prefs("drill").get("volume", {}))
        S.mixer_settings(reset="all")
        self.assertEqual(C.user_prefs("drill"), {})
        d = S.mixer_defaults("drill")
        self.assertTrue(d["inst"]["lead"] and d["rules"]["bpm"])

    def test_a_broken_settings_file_never_breaks_a_beat(self):
        os.makedirs(os.path.dirname(C.prefs_file()), exist_ok=True)
        with open(C.prefs_file(), "w", encoding="utf-8") as fh:
            json.dump({"all": {"volume": {"bass": "loud", "lead": 3}, "mute": "hats", "inst": {"lead": ["piano"], "chords": {"piano": "x"}},
                               "rules": {"hooks": "many", "bpm": ["a", 120], "key": "H#", "length": 99999, "intro": "no", "verse_bars": 16}},
                       "genres": {"trap": "oops", "drill": {"rules": {"bpm": [150, 140]}}}}, fh)
        P = C.user_prefs("trap")
        self.assertEqual(P["volume"], {"lead": 3.0})
        self.assertEqual(P["rules"], {"verse_bars": 16})
        self.assertEqual(C.user_prefs("drill")["rules"]["bpm"], [140, 150])
        for g in ("trap", "drill", "r&b"):
            C.compose(g, None, "", 1, "", None, 210.0, EVERYTHING, recent=[])    # reads that file - must not crash
        with open(C.prefs_file(), "w", encoding="utf-8") as fh:
            fh.write("{not json")
        self.assertEqual(C.user_prefs("trap"), {})
        os.remove(C.prefs_file())

    def test_project_roundtrip_and_old_beats(self):
        S = _setup.studio()
        song = C.compose("trap", None, "", 9, "", None, 150.0, EVERYTHING, prefs={}, recent=[])
        S._save_project("Trap_140BPM_Am_Hook1@30s_Hook2@75s", song, {"kit": "x", "808": "warm"})
        pj = S._load_project("Trap_140BPM_Am_Hook1@30s_Hook2@75s.mp3")
        self.assertEqual(pj["S"].notes, song.notes)
        self.assertIn("ERROR", S.edit_beat("Made_Before_The_Mixer.mp3", {"volume": {"bass": 3}}))
        self.assertIn("nothing to change", S.edit_beat("Trap_140BPM_Am_Hook1@30s_Hook2@75s.mp3", {}))

    def test_one_hook_is_lifted_once(self):
        S = _setup.studio()
        secs, _ = S._hook_sections(30, 30, 140, 200)
        self.assertEqual(len(secs), 1)
        self.assertEqual(len(S._hook_sections(30, 75, 140, 200)[0]), 2)

    def test_the_app_request_reaches_the_mixer(self):
        S = _setup.studio()
        seen = {}
        real = S.edit_beat
        S.edit_beat = lambda b, c: seen.update(b=b, c=c) or "SUCCESS"
        try:
            S._studio_run("mixer edit " + json.dumps({"beat": "X.mp3", "changes": {"volume": {"lead": 2}}, "label": "x"}))
        finally:
            S.edit_beat = real
        self.assertEqual(seen, {"b": "X.mp3", "c": {"volume": {"lead": 2}}})


if __name__ == "__main__":
    unittest.main()
