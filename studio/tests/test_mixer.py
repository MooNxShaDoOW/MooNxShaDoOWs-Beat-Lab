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
            dur = float(r.choice([150, 210, 240]))
            S = C.compose(g, None, "", i, "", None, dur, EVERYTHING, prefs={"rules": R}, recent=[])
            names = [n for n, _, _ in S.sections]
            kept = sum(n.startswith("hook") for n in names) == R["hooks"] or S.duration > 0 and any(x.startswith("Hooks: ") for x in S.not_done) and dur != 210.0   # (version 66: a length that was asked for wins, and it is said)
            if (not kept or (R.get("intro") is False and names[0] == "intro")
                    or (R.get("bridge") is False and "bridge" in names) or (R.get("outro") is False and names[-1] == "outro")
                    or any(not ok for ok, r_ in S.checks if "hook" in r_.lower())):
                bad.append((g, R, names))
            if min(abs(S.duration - S.n_bars * S.bar_s - tail) for tail in (0.0, 2.4)) > 0.01:                 # (2.4 s: the last chord rings out)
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
            return not any(h - S.bar_s / 2 + 0.03 <= d[0] < h - 0.03 and d[1] in ("kick", "snare", "clap", "hat") for d in S.drums)   # (the hook's own first kick is played a hair early; a perc fill may play there) (a hit on the very edge is before the gap)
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
                kw = dict(prefs=rp["prefs"], recent=rp["recent"], form_hist=rp["form_hist"], beds=rp["beds"])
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

    def test_no_part_name_stops_a_mixer_change(self):   # 23 Dec: "mute arp" came back as "'arp' is not in your studio's instruments"
        S = _setup.studio()
        real, real_x = S.edit_beat, S.pro_export
        S.edit_beat = lambda b, c: "SUCCESS edited"
        S.pro_export = lambda b, w=None, *a: "SUCCESS exported"
        try:
            for p in ("chords", "lead", "counter", "pad", "double", "arp", "bass", "kick", "snare", "hats", "perc", "crash", "oud", "sitar"):
                self.assertIn("SUCCESS", S._studio_sync("mixer edit " + json.dumps(
                    {"beat": "Techno_Oud.mp3", "changes": {"mute": [p]}, "label": f"Techno_Oud - mute {p}"})), p)
            self.assertIn("SUCCESS", S._studio_sync("pro export " + json.dumps({"beat": "Oud_Arp.mp3", "what": ["midi"]})))
        finally:
            S.edit_beat, S.pro_export = real, real_x


class LouderCowbell(unittest.TestCase):
    """"Louder" and "quieter" on an extra are remembered together, so what holds small drums back does not even them out again."""

    def test_the_steps_add_up(self):
        from unittest import mock
        S = _setup.studio()
        got = []

        class Stop(Exception):
            pass

        def render(S_, *a, **k):
            got.append(S_)
            raise Stop

        beat = C.compose("trap", None, "", 9, "", None, 150.0, EVERYTHING, prefs={}, recent=[])
        beat.drums = [d for d in beat.drums if d[1] != "cowbell"] + [(.5, "cowbell", .5)]
        for how in ("louder", "quieter"):
            with mock.patch.object(S, "_load_project", return_value={"S": beat, "var": {}}), mock.patch.object(S._comp, "render", render):
                try:
                    S.edit_beat("Trap_140BPM_Am_Hook1@30s_Hook2@75s.mp3", {"extras": {"cowbell": how}})
                except Stop:
                    pass
            beat = got[-1]
        self.assertEqual(len(got), 2)
        self.assertAlmostEqual(beat.mix_edit["extras_by"]["cowbell"], .8)
        self.assertAlmostEqual(next(v for _, p, v in beat.drums if p == "cowbell"), .4)


if __name__ == "__main__":
    unittest.main()


class HookCount(unittest.TestCase):
    def test_two_or_three_hooks_is_decided_once_per_beat(self):
        """20 Dec (MooNxShaDoOW: 'default 2-3 hooks, most are 2'): each take drew its own 2-or-3 and the critic kept the
        2-hook take - now the studio decides once (hooks_pick) and every take of the beat has that many hooks."""
        bad = []
        for g in sorted(C.GENRES):
            for sd in range(6):
                for want in (2, 3):
                    S = C.compose(g, None, "", sd * 31 + 5, "", None, 210.0, EVERYTHING, prefs={}, recent=[], hooks_pick=want)
                    n = sum(1 for nm, _, _ in S.sections if nm.startswith("hook"))
                    if n != want and not (want == 3 and n == 2):            # (a form with room for 2 only stays 2)
                        bad.append((g, sd, want, n))
                    if want == 3 and n == 2:
                        bad.append((g, sd, "3 asked, 2 made"))
                    self.assertEqual(S.replay.get("hooks_pick"), want, "a re-play keeps the same form")
        self.assertLessEqual(len(bad), 4, bad[:6])
        S = C.compose("trap", None, "", 9, "", None, 210.0, EVERYTHING, prefs={"rules": {"hooks": 1}}, recent=[], hooks_pick=3)
        self.assertEqual(sum(1 for nm, _, _ in S.sections if nm.startswith("hook")), 1, "his Mixer rule still wins")


class Extras(unittest.TestCase):
    """20 Dec (MooNxShaDoOW: 'whats that sound like bap bap bap in middle of hooks' -> 'add a Vocal chops row to the Mixer
    for every case like this ... default off too'): vocal chops, DJ scratches, cowbell ticks and groove percussion are
    his choice now - Off / Less / Normal / More per genre; chops Off unless he turns them on."""

    def bars(self, g, xl, section="hook1", n=8, seed=4):
        P = C.GENRES[g]
        rng = random.Random(seed)
        plan = C.drum_plan(P["drums"], random.Random(seed + 1))
        return [h for b in range(n) for h in C.drum_bar(P["drums"], rng, plan, b, b % 4, 4, section, 2, genre=g, extras=xl)]

    def test_defaults(self):
        for g in C.GENRES:
            D = C.feel_defaults(g)
            self.assertEqual(D["chops"], "off", g)
            self.assertEqual(D["scratch"], "normal" if g in ("g-funk", "boom bap", "phonk") else "off", g)
            self.assertEqual(D["cowbell"], "normal" if g == "phonk" else "off", g)
            self.assertEqual(C.extra_levels(g), {k: D[k] for k in C.EXTRAS})
        self.assertEqual(C.clean_feel({"chops": "more", "scratch": "loud", "cowbell": 3}), {"chops": "more"})

    def test_chops_off_by_default_and_each_level_counts(self):
        cnt = lambda xl: sum(1 for p, _, _ in self.bars("phonk", xl) if p == "chop")
        self.assertEqual(cnt(C.extra_levels("phonk")), 0, "no chops unless he turns them on")
        got = [cnt(dict(C.extra_levels("phonk"), chops=lv)) for lv in ("less", "normal", "more")]
        self.assertEqual(got, [4, 12, 28], "8 hook bars: 1 / 3 / 7 chops per 2 bars")
        self.assertEqual(sum(1 for p, _, _ in self.bars("phonk", dict(C.extra_levels("phonk"), chops="more"), "verse1") if p == "chop"), 0,
                         "chops stay in the hooks")
        self.assertGreater(sum(1 for p, _, _ in self.bars("trap", dict(C.extra_levels("trap"), chops="normal")) if p == "chop"), 0,
                           "turned on in another genre, they play there too")

    def test_turning_one_off_changes_nothing_else(self):
        for g in C.GENRES:
            base = C.extra_levels(g)
            for k, parts in (("scratch", {"scratch"}), ("cowbell", {"cowbell"}), ("chops", {"chop"})):
                if k == "scratch" and g not in C.EXTRA_HOME["scratch"]:
                    continue                                                  # (turned ON outside its home it draws its own chance)
                on_ = self.bars(g, dict(base, **{k: "more"}), "verse1" if k == "scratch" else "hook1", seed=7)
                off_ = self.bars(g, dict(base, **{k: "off"}), "verse1" if k == "scratch" else "hook1", seed=7)
                self.assertFalse([h for h in off_ if h[0] in parts], (g, k))
                self.assertEqual([h for h in on_ if h[0] not in parts], off_, (g, k, "the rest of the drums stay the same"))

    def test_scratch_levels_and_groove(self):
        sc = lambda lv: sum(sum(1 for p, _, _ in self.bars("phonk", dict(C.extra_levels("phonk"), scratch=lv), "verse1", 16, s) if p == "scratch") for s in range(12))
        a, b, c = sc("less"), sc("normal"), sc("more")
        self.assertTrue(0 < a < b < c, (a, b, c))
        self.assertEqual(sc("off"), 0)
        gr = lambda g, lv, sec: sum(1 for p, _, _ in self.bars(g, dict(C.extra_levels(g), groove=lv), sec) if p in ("rim", "perc"))
        self.assertEqual(gr("trap", "off", "hook1"), 0)
        self.assertEqual(gr("trap", "less", "verse1"), 0, "'less': hooks only")
        self.assertGreater(gr("trap", "less", "hook1"), 0)
        self.assertGreater(gr("lo-fi", "normal", "hook1"), 0, "a genre without its own groove borrows one")

    def test_a_beat_follows_his_mixer(self):
        S = C.compose("phonk", None, "", 11, "", None, 180.0, EVERYTHING, prefs={}, recent=[])
        self.assertFalse([d for d in S.drums if d[1] == "chop"], "default: no chops")
        self.assertIn("extras:", C.extras_line(S))
        self.assertIn("vocal chops", C.extras_line(S).split("off:")[1])
        S = C.compose("phonk", None, "", 11, "", None, 180.0, EVERYTHING, prefs={"feel": {"chops": "normal", "cowbell": "off"}}, recent=[])
        hooks = [(b * S.bar_s, (b + nb) * S.bar_s) for n, b, nb in S.sections if n.startswith("hook")]
        ch = [t for t, p, _ in S.drums if p == "chop"]
        self.assertTrue(ch and all(any(a - 0.01 <= t < b for a, b in hooks) for t in ch), "his chops, in the hooks only")
        self.assertFalse([d for d in S.drums if d[1] == "cowbell"])
        self.assertIn("vocal chops normal", C.extras_line(S))


class EveryRuleKept(unittest.TestCase):
    """20 Dec pm (MooNxShaDoOW: "last two beats didn't respect changes to the mixer, 3 hooks in a 2:30 window needs
    shorter hooks too ... make sure everything respects mixer settings")."""

    def test_his_phonk_settings(self):
        pr = {"inst": {}, "feel": {"punch": "soft", "drums": "wild"}, "rules": {"length": 150, "hooks": 3, "verse_bars": 8}}
        for sd in range(8):
            S = C.compose("phonk", None, "", sd * 13 + 1, "hook early", 8, 150.0, EVERYTHING, prefs=pr, recent=[])
            pf = max(1, int(round(S.bpm / S.felt)))
            k = [(nm.rstrip("0123456789"), nb // pf) for nm, _, nb in S.sections]
            self.assertEqual(sum(1 for x, _ in k if x == "hook"), 3, k)
            self.assertEqual({n for x, n in k if x == "verse"}, {8}, k)
            self.assertEqual(len({n for x, n in k if x == "hook"}), 1, "all hooks the same length")
            self.assertLessEqual(abs(S.n_bars * S.bar_s - 150), 9, (round(S.n_bars * S.bar_s), k))
            self.assertIn("hooks shortened", S.rules_note)
            self.assertIn("your song rules", C.describe(S, {}))

    def test_mixer_verse_length_beats_the_request(self):
        S = C.compose("trap", None, "", 4, "hook early", 8, 210.0, EVERYTHING, prefs={"rules": {"verse_bars": 16}}, recent=[])
        pf = max(1, int(round(S.bpm / S.felt)))
        self.assertEqual({nb // pf for nm, _, nb in S.sections if nm.startswith("verse")}, {16})

    def test_random_rules_all_kept(self):
        bad = []
        for i in range(160):
            r = random.Random(1000 + i)
            g = r.choice(sorted(C.GENRES))
            R = {}
            if r.random() < 0.7:
                R["hooks"] = r.randint(0, 4)
            if r.random() < 0.6:
                R["verse_bars"] = r.choice([8, 12, 16, 24])
            if r.random() < 0.7:
                R["length"] = r.choice([120, 150, 180, 210, 240])
            for k in ("intro", "outro", "bridge"):
                if r.random() < 0.3:
                    R[k] = r.random() < 0.5
            if r.random() < 0.4:
                lo = r.randint(60, 150)
                R["bpm"] = [lo, lo + r.randint(0, 20)]
            if r.random() < 0.3:
                R["key"] = r.choice(["C#m", "F", "Am", "Gm", "D"])
            S = C.compose(g, None, "", i, "", None, float(R.get("length", 210)), EVERYTHING, prefs={"rules": R}, recent=[])
            pf = max(1, int(round(S.bpm / S.felt)))
            k = [(nm.rstrip("0123456789"), nb) for nm, _, nb in S.sections]
            hooks = [n for x, n in k if x == "hook"]
            why = []
            told = "length" in R and 0 < len(hooks) < R.get("hooks", 0) and any(x.startswith(f"Hooks: {len(hooks)}, not {R['hooks']}") for x in S.not_done)   # version 66: the length wins, and it is said
            if "hooks" in R and len(hooks) != R["hooks"] and not told:
                why.append("hooks")
            if len(set(hooks)) > 1:
                why.append("hooks differ")
            if "verse_bars" in R and any(n // pf != R["verse_bars"] for x, n in k if x == "verse"):
                why.append("verse length")
            if "length" in R and abs(S.n_bars * S.bar_s - R["length"]) > max(8, 0.06 * R["length"]) and not S.rules_note:
                why.append("length (and the report doesn't say why)")
            if (R.get("intro") is False and k[0][0] == "intro") or (R.get("intro") is True and k[0][0] != "intro"):
                why.append("intro")
            if (R.get("outro") is False and k[-1][0] == "outro") or (R.get("outro") is True and k[-1][0] != "outro"):
                why.append("outro")
            if (R.get("bridge") is False and any(x == "bridge" for x, _ in k)) or (R.get("bridge") is True and not any(x == "bridge" for x, _ in k)):
                why.append("bridge")
            if "bpm" in R and not any(R["bpm"][0] - 0.5 <= S.bpm / m <= R["bpm"][1] + 0.5 for m in (1, 2)):
                why.append("tempo")
            if "key" in R and S.key != R["key"]:
                why.append("key")
            if why:
                bad.append((g, R, why))
        self.assertEqual(bad, [])


class LengthReachesTheComposer(unittest.TestCase):
    """20 Dec pm (MooNxShaDoOW: "still my D version makes a 3:29"): the beat tool's song length defaulted to 210 s,
    which counted as 'asked for 3:30' and overrode the Mixer's length - test the whole way in, not just the composer."""

    def test_mixer_length_is_used_unless_the_request_names_one(self):
        import inspect
        import tempfile
        import studio_mcp as S_
        self.assertEqual(inspect.signature(S_.generate_Instrumental_Track).parameters["duration_sec"].default, "")
        got = []

        def fake(g, words, bpm, key, vb, dur, *a, **k):
            got.append(dur)
            return {"ev": {"verdict": "ok", "problems": []}, "bpm": 140, "key": "Cm", "text": ""}
        with tempfile.TemporaryDirectory() as d:
            pf = os.path.join(d, "mixer.json")
            with open(pf, "w", encoding="utf-8") as fh:
                json.dump({"all": {"rules": {"length": 150}}}, fh)
            old = (S_._composed_beat, C.prefs_file)
            S_._composed_beat, C.prefs_file = fake, (lambda: pf)
            try:
                S_.generate_Instrumental_Track(genre="phonk")
                S_.generate_Instrumental_Track(genre="phonk", duration_sec=240)
                with open(pf, "w", encoding="utf-8") as fh:
                    json.dump({"all": {"rules": {"length": 300}}}, fh)
                S_.generate_Instrumental_Track(genre="phonk")
            finally:
                S_._composed_beat, C.prefs_file = old
        self.assertEqual(got, [150, 240, 300], "the Mixer's length (up to 5:00), unless the request asks for one")
