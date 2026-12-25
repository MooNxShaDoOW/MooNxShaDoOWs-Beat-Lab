"""The composer, for every genre: no empty part, no instrument the genre bans, all its own checks pass, and the
forms vary from seed to seed. Works without sample libraries (it plans; it doesn't render audio)."""
import collections
import os
import unittest

import _setup
import composer as C
import maker_808  # noqa: F401  (loads scipy before another test puts a stand-in torch in place)
import genre_dna as GD
import instruments as I
import session_player as SP

C.HISTORY_FILE = os.path.join(os.environ["BEATLAB_DATA"], "beat_history.json")   # never the real history
GENRES = ["trap", "drill", "rage", "plugg", "phonk", "boom bap", "hip hop", "g-funk", "lo-fi", "r&b"]
BPM = {"trap": 140, "drill": 142, "rage": 150, "plugg": 145, "phonk": 130, "boom bap": 90, "hip hop": 92,
       "g-funk": 94, "lo-fi": 80, "r&b": 72}
EVERYTHING = set(I.SPECS) | {"cowbell808", "gfunk_whistle", "dist_lead", "reese", "moog_bass"}   # a fully set-up PC


class Composer(unittest.TestCase):
    def test_every_genre(self):
        problems = []
        for g in GENRES:
            forms = set()
            for sd in range(12):
                S = C.compose(g, BPM[g] if sd % 2 else None, "Am" if sd % 3 else "", seed=sd, available=EVERYTHING)
                for part, inst in S.inst.items():
                    if not inst:
                        problems.append((g, sd, "empty", part))
                    if inst in (GD.dna(g).get("not_inst") or []):
                        problems.append((g, sd, "banned", part, inst))
                problems += [(g, sd, r) for ok, r in S.checks if not ok]
                forms.add(tuple((n.rstrip("0123456789"), nb) for n, _, nb in S.sections))
            if len(forms) < 3:
                problems.append((g, "forms barely vary", len(forms)))
        self.assertEqual(problems[:10], [])



class TeamDensityV11(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "break that rule in each mode its redundant make the team play with each beat")."""
    def test_density_varies_and_old_beats_keep_theirs(self):
        seen = set()
        for sd in range(1, 40):
            S = C.compose("trap", 140, "Am", sd, "", None, 150.0)
            seen.add(S.density)
        self.assertGreaterEqual(len(seen), 4)
        S10 = C.compose("trap", 140, "Am", 5, "", None, 150.0, variety=10)
        self.assertFalse(getattr(S10, "density", None))
        S11 = C.compose("trap", 140, "Am", 5, "", None, 150.0)
        rv_ = C.producer_review(S11)
        self.assertTrue(any("the team" in t and ok for ok, t in rv_), rv_)


class BassBreathesV12(unittest.TestCase):
    """23 Dec (MooNxShaDoOW: "whats that sound that keep playing constantly" / "i hear this sound ... alot in our beats in all
    genres im getting bored of it" / "it dosent fit every genre also its always constant")."""
    def make(self, g, sd, **k):
        import instruments as I
        return C.compose(g, None, None, sd, "", None, 180.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=k.pop("recent", []), **k)

    def full_bars(self, S):
        c = {}
        for n in S.notes["bass"]:
            b = int(n[0] / S.bar_s + 1e-6)
            c[b] = c.get(b, 0) + n[2]
        return sum(v > 0.95 * S.bar_s for v in c.values()) / max(1, len(c))

    def test_never_a_constant_hum(self):
        for g in ("trap", "phonk", "rage", "plugg", "hip hop", "r&b", "drill"):
            for sd in range(1, 9):
                self.assertLess(self.full_bars(self.make(g, sd)), 0.45, (g, sd))
        self.assertGreater(self.full_bars(self.make("trap", 3, variety=11)), 0.8)   # (an old beat re-plays as it was)

    def test_hooks_play_another_line_and_it_listens(self):
        for sd in range(1, 12):
            S = self.make("trap", sd)
            self.assertNotEqual(S.design["bass_line"], S.design["bass_line_hook"])
            self.assertEqual(len(S.design["bass_listens"]), 2)
            self.assertGreater(len({round(n[3], 2) for n in S.notes["bass"]}), 2)

    def test_every_player_listens_and_shapes(self):
        tot = {"stepped_back": 0, "answered": 0, "phrases": 0, "breaths": 0}
        for g in ("trap", "r&b", "lo-fi", "g-funk", "pop"):
            for sd in range(1, 5):
                S, T = self.make(g, sd), self.make(g, sd)
                self.assertEqual(S.notes, T.notes)                             # the same seed plays the same
                self.assertFalse(getattr(self.make(g, sd, variety=11), "band", None))
                self.assertTrue(all(n[2] > 0 and 0 < n[3] <= 1 for ns in S.notes.values() for n in ns))
                for k in tot:
                    tot[k] += S.band[k]
        self.assertGreater(min(tot.values()), 5, tot)

    def test_every_player_on_his_own_floor(self):
        import numpy as np, session_player as SP
        near = {11: 0, 12: 0}
        for g in ("trap", "r&b", "lo-fi", "pop", "plugg"):
            for sd in range(1, 9):
                for v in near:
                    S = self.make(g, sd, variety=v)
                    md = {p: np.median([n[1] for n in S.notes[p]]) for p in ("lead", "arp") if S.notes.get(p)}
                    near[v] += len(md) == 2 and abs(md["lead"] - md["arp"]) <= 3
                for p, x in S.inst.items():
                    if p != "bass" and x in SP.ONE_NOTE and p not in ("lead",):
                        self.assertTrue(all(len(g_) == 1 for g_ in C._chord_groups(S.notes.get(p) or []).values()), (g, sd, p, x))
        self.assertLess(near[12], 0.6 * near[11], near)

    def test_808_and_instruments_share_the_space(self):
        import numpy as np
        t = np.arange(C.SR * 4) / C.SR
        two = lambda x: np.repeat(x[:, None], 2, 1).astype(np.float32)
        on = (t < 2).astype(float)
        bass, mel = two(np.sin(2 * np.pi * 50 * t) * on), two(0.3 * np.sin(2 * np.pi * 80 * t))
        b, m, tm = C._make_room(bass, mel, {"pad": mel.copy()})
        rms = lambda x, a, z: float(np.sqrt(np.mean(x[int(a * C.SR):int(z * C.SR)] ** 2)))
        self.assertLess(rms(m, 0.5, 1.5), 0.75 * rms(m, 2.5, 3.5))            # room for the 808 only while it plays
        self.assertTrue(np.allclose(tm["pad"], m, atol=1e-4))                 # the exported parts still add up

    def test_the_next_beat_gets_another_line(self):
        for sd in range(1, 20):
            a = self.make("trap", sd, recent=[{"design": {"bass_line": "bounce"}}, {"design": {"bass_line": "stab"}}])
            self.assertNotIn(a.design["bass_line"], ("bounce", "stab"))

    def test_the_808_stays_where_it_belongs(self):
        n = {g: sum(self.make(g, sd).inst["bass"] == "808" for sd in range(1, 31)) for g in ("trap", "drill", "phonk", "r&b", "hip hop")}
        for g in ("trap", "drill", "phonk"):                                   # its home - but never in every beat (variety 13)
            self.assertTrue(14 <= n[g] <= 28, (g, n[g]))
        self.assertLess(max(n["r&b"], n["hip hop"]), 18)
        self.assertGreater(min(n["r&b"], n["hip hop"]), 1)


class InstrumentBookV13(unittest.TestCase):
    """23 Dec (MooNxShaDoOW: "make sure we researched every instrument we have and their use cases and how we should play them
    and when")."""
    def make(self, g, sd, words="", **k):
        import instruments as I
        return C.compose(g, None, None, sd, words, None, 150.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[], **k)

    def test_every_instrument_has_a_page(self):
        import instruments as I, genre_instruments as G, instrument_book as B
        for x in (set(I.SPECS) | set(I.SYNTHS) | set(G.NAMES) | {"808"}):
            if not x.endswith("_hammer"):
                self.assertIsNotNone(B.entry(x), x)
        for x, e in B.BOOK.items():
            self.assertEqual(len(e), 9, x)
            self.assertLess(e[0], e[1], x)
            self.assertIn(e[3], ("held", "ring", "dry", "short"), x)
            self.assertIn(e[4], ("hand", "flat"), x)
            self.assertFalse(set(e[8].split()) - set(B.SOURCES), x)

    def test_nobody_plays_more_notes_than_he_can(self):
        import instrument_book as B
        for g in ("trap", "r&b", "lo-fi", "g-funk", "hip hop"):
            for sd in range(1, 6):
                S = self.make(g, sd)
                for p, x in S.inst.items():
                    e = B.entry(x)
                    if p == "bass" or not S.notes.get(p) or p in getattr(S, "extras", []):
                        continue
                    big = max(len(v) for v in C._chord_groups(S.notes[p]).values())
                    self.assertLessEqual(big, e["voices"] + 1, (g, sd, p, x))     # (+1: two quick notes can fall within 30 ms)

    def test_named_ones_are_played_their_way(self):
        S = self.make("lo-fi", 4, words="marimba")
        self.assertIn("marimba", S.inst.values())
        S = self.make("g-funk", 4, words="clavinet")
        p = next(p for p, x in S.inst.items() if x == "clavinet")
        self.assertLess(max(n[2] for n in S.notes[p]), 1.6 * S.bar_s / 4)
        S = self.make("g-funk", 5, words="organ")
        p = next(p for p, x in S.inst.items() if x == "organ")
        v = [n[3] for n in S.notes[p]]
        self.assertLess(max(v) - min(v), 0.15)

    def test_his_no_metal_rule_stays(self):
        for g in ("trap", "drill", "hip hop", "lo-fi", "boom bap"):
            for sd in range(1, 12):
                self.assertFalse(set(self.make(g, sd).inst.values()) & set(C.NOT_AUTO), (g, sd))

    def test_the_written_book_is_current(self):
        import instrument_book as B, tempfile, os
        with tempfile.TemporaryDirectory() as d:
            B.write_doc(os.path.join(d, "x.md"))
            with open(os.path.join(d, "x.md"), encoding="utf-8") as a, open(os.path.join(os.path.dirname(B.__file__), "docs", "INSTRUMENTS.md"), encoding="utf-8") as b:
                self.assertEqual(a.read(), b.read())


class NothingMandatoryV13(unittest.TestCase):
    """23 Dec (MooNxShaDoOW: "I'm getting sick of how they sound on each beat its the same its like its mandatory" / "i don't want
    that with other semi mandatory instruments i want variety in each beat")."""
    ALL = None

    def chain(self, g, n=24, **k):
        import instruments as I, collections
        h, sounds, kinds, bass = [], collections.Counter(), [], collections.Counter()
        for sd in range(200, 200 + n):
            S = C.compose(g, None, None, sd, "", None, 120.0, set(I.SPECS) | set(I.SYNTHS), prefs=k.get("prefs") or {}, recent=h[:6])
            inst = {r: x for r, x in S.inst.items() if r != "bass" and S.notes.get(r)}
            sounds.update(set(inst.values()))
            bass[S.inst["bass"]] += 1
            kinds.append(S.design.get("bass_kind"))
            h.insert(0, {"inst": inst, "bass": S.inst["bass"], "design": {"bass_kind": kinds[-1], "bass_line": S.design.get("bass_line")}})
        return sounds, kinds, bass

    def test_no_sound_is_in_every_beat(self):
        for g in ("trap", "drill", "phonk", "rage", "plugg", "g-funk", "boom bap", "lo-fi", "pop"):
            sounds, kinds, bass = self.chain(g)
            self.assertLess(sounds.most_common(1)[0][1], 20, (g, sounds.most_common(3)))
            self.assertGreaterEqual(len(bass), 2, (g, bass))
            for a, b in zip(kinds, kinds[1:]):
                self.assertFalse(a and a == b, (g, kinds))

    def test_every_808_is_its_own(self):
        import maker_808 as M, numpy as np
        a = [M.design("trap", s) for s in range(30)]
        self.assertGreater(len({d["name"] for d in a}), 9)
        x, y = M.note(M.design("trap", 1), 31, 0.6), M.note(M.design("trap", 1), 31, 0.6)
        self.assertTrue(np.array_equal(x, y))                                  # the same beat re-plays the same 808
        for k in M.KINDS:
            z = M.note({**M.KINDS[k], "phase": 0.3, "name": k}, 31, 0.8)
            self.assertTrue(np.isfinite(z).all(), k)
            self.assertLessEqual(float(np.abs(z).max()), 1.0, k)
            self.assertLess(abs(float(z[-1])), 0.01, k)
            X = np.abs(np.fft.rfft(z[4410:] * np.hanning(len(z) - 4410)))
            f = np.fft.rfftfreq(len(z) - 4410, 1 / M.SR)
            self.assertLess(abs(f[X.argmax()] - 49.0), 2.5, k)                 # in tune: G1

    def test_his_808_and_his_words_win(self):
        import instruments as I
        av = set(I.SPECS) | set(I.SYNTHS)
        for sd in range(1, 15):
            self.assertEqual(C.compose("trap", None, None, sd, "trap with a hard 808", None, 120.0, av, prefs={}, recent=[]).inst["bass"], "808")
            S = C.compose("trap", None, None, sd, "", None, 120.0, av, prefs={"inst": {"bass": {"808": 100}, "808": {"dirty": 100}}}, recent=[])
            self.assertEqual(S.inst["bass"], "808")
            self.assertIsNone(C.made_808(S))                                   # the 808 he set in the Mixer, not a built one

if __name__ == "__main__":
    unittest.main()


class InstrumentVariety(unittest.TestCase):
    """22 Dec: beats in one genre sounded alike - each role drew from only its first 2-4 sounds and only the last
    beat's sounds stepped aside. Now: the genre's whole palette, the last 3 beats step aside, identity kept."""

    AV = set(n for n in I.SPECS if not n.startswith("my_")) | set(I.SYNTHS) | {"wah_guitar"}
    FH = {"all1": [], "g3": [], "seen": []}

    def row(self, g, n=12, prefs=None, words="", variety=2):
        recent, out = [], []
        for i in range(n):
            S = C.compose(g, seed=1000 + i * 17, words=words, duration=150.0, available=self.AV, prefs=prefs or {},
                          recent=list(recent), form_hist=self.FH, variety=variety)
            out.append(S)
            recent.insert(0, {"genre": g, "inst": {k: v for k, v in S.inst.items() if k != "bass"}, "design": {}})
            recent = recent[:3]
        return out

    def test_more_sounds_per_genre_and_no_repeats(self):
        for g in ("trap", "drill", "phonk", "plugg", "boom bap", "hip hop"):
            old, new = self.row(g, variety=1), self.row(g)
            ch_o, ch_n = {S.inst["chords"] for S in old}, {S.inst["chords"] for S in new}
            self.assertGreater(len(ch_n), len(ch_o), g)
            seq = [S.inst["chords"] for S in new]
            self.assertFalse(any(a == b for a, b in zip(seq, seq[1:])), "%s: the same chord sound twice in a row" % g)

    def test_genre_identity_stays(self):
        for g in ("trap", "drill", "rage", "phonk", "g-funk"):
            own = set(C.genre_own(g))
            D = GD.dna(g)
            for S in self.row(g):
                for role in ("chords", "lead", "counter", "pad"):
                    self.assertIn(S.inst[role], own | {"dist_lead", "cowbell808"}, "%s %s: %s" % (g, role, S.inst[role]))
                    self.assertNotIn(S.inst[role], D.get("not_inst") or (), "%s %s" % (g, role))
        self.assertEqual({S.inst["lead"] for S in self.row("rage")}, {"supersaw_lead"}, "rage keeps its supersaw lead")
        wh = sum(S.inst["lead"] == "gfunk_whistle" for S in self.row("g-funk"))
        self.assertGreaterEqual(wh, 3, "g-funk's whistle stays its most common lead")

    def test_his_mixer_and_his_words_still_win(self):
        always = {"inst": {"chords": {"wurli": 100}}}
        self.assertEqual({S.inst["chords"] for S in self.row("trap", 5, prefs=always)}, {"wurli"})
        never = {"inst": {"chords": {"piano": 0, "grand_piano": 0}}}
        self.assertFalse({"piano", "grand_piano"} & {S.inst["chords"] for S in self.row("trap", 8, prefs=never)})
        self.assertEqual({S.inst["chords"] for S in self.row("trap", 4, words="trap beat with harp")}, {"harp"})

    def test_old_beats_replay_exactly(self):
        """A beat saved before this change has no 'variety' in its recipe -> 1: its Mixer re-roll picks the same way."""
        S = C.compose("trap", seed=5, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH)
        self.assertEqual(S.replay["variety"], C.TUNE_.latest())
        src = open(os.path.join(os.path.dirname(C.__file__), "studio_parts", "07_beats.py"), encoding="utf-8").read()
        self.assertIn('variety=rp.get("variety", 1)', src)
        a = C.compose("drill", seed=9, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH, variety=1)
        b = C.compose("drill", seed=9, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH, variety=1)
        self.assertEqual((a.inst, a.sections), (b.inst, b.sections))
        self.assertNotIn("shape", a.design, "old beats keep their old sound")

    def test_reroll_keeps_the_sounds(self):
        kw = dict(seed=21, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH)
        a, b = C.compose("plugg", alt=0, **kw), C.compose("plugg", alt=777, **kw)
        self.assertEqual(a.inst, b.inst)
        self.assertEqual(a.design.get("shape"), b.design.get("shape"))


class PartSound(unittest.TestCase):
    """22 Dec: the Mixer's per-instrument sound (tone / touch / note length) - in 'Sound & feel' and per beat."""
    AV = InstrumentVariety.AV
    FH = InstrumentVariety.FH

    def test_his_part_sound_wins_over_the_beats_own(self):
        pf = {"feel": {"tone_lead": "dark", "touch_lead": "soft", "notes_chords": "short", "tone": "bright"}}
        for sd in (3, 4, 5):
            S = C.compose("trap", seed=sd, duration=150.0, available=self.AV, prefs=pf, recent=[], form_hist=self.FH)
            self.assertEqual(S.design["tone"]["lead"], "dark", "more specific than the global tone")
            self.assertEqual(S.design["tone"]["chords"], "open", "the global tone for the rest")
            self.assertEqual(S.design["shape"]["lead"]["att"], C.SOUND_TOUCH["soft"])
            self.assertEqual(S.design["shape"]["chords"]["len"], C.SOUND_NOTES["short"])
        self.assertEqual(C.clean_feel({"tone_lead": "dark", "touch_pad": "nope", "notes_x": "short"}), {"tone_lead": "dark"})
        self.assertEqual(C.feel_defaults("trap")["tone_lead"], "varies")

    def test_old_beats_get_it_too_and_the_draw_is_unchanged(self):
        kw = dict(seed=8, duration=150.0, available=self.AV, recent=[], form_hist=self.FH, variety=1)
        a = C.compose("drill", prefs={}, **kw)
        b = C.compose("drill", prefs={"feel": {"notes_lead": "long"}}, **kw)
        self.assertEqual((a.inst, a.sections, a.notes), (b.inst, b.sections, b.notes), "only the sound changes")
        self.assertEqual(b.design["shape"]["lead"]["len"], C.SOUND_NOTES["long"])

    def test_render_uses_the_shape(self):
        src = open(os.path.join(os.path.dirname(C.__file__), "composer.py"), encoding="utf-8").read()
        self.assertIn('d * sh_["len"]', src)
        self.assertIn('sh_["att"] > 0', src)
        be = open(os.path.join(os.path.dirname(C.__file__), "studio_parts", "07_beats.py"), encoding="utf-8").read()
        self.assertIn('ch.get("sound")', be)
        self.assertIn('"own": {r_:', be)


class DrummerTouch(unittest.TestCase):
    """22 Dec, composer quality: ghost snares in the genres that use them, hats a hair off the grid; old beats unchanged."""
    AV = InstrumentVariety.AV
    FH = InstrumentVariety.FH

    def ghosts(self, S):
        return [d for d in S.drums if d[1] == "snare" and d[2] < 0.3]

    def test_ghosts_where_they_belong(self):
        kw = dict(seed=12, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH)
        g = lambda S: getattr(S, "ghosts", 0)
        self.assertGreater(g(C.compose("boom bap", **kw)), 5)
        self.assertEqual(g(C.compose("drill", **kw)), 0, "drill keeps its own drums")
        self.assertEqual(g(C.compose("boom bap", variety=1, **kw)), 0, "old beats unchanged")
        self.assertEqual(g(C.compose("boom bap", **dict(kw, prefs={"feel": {"drums": "strict"}}))), 0, "Drum moments: Strict = none")

    def test_hooks_stay_identical(self):
        S = C.compose("hip hop", seed=4, duration=180.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH)
        hooks = [(a * S.bar_s, (a + n) * S.bar_s) for nm, a, n in S.sections if nm.startswith("hook")]
        if len(hooks) >= 2:
            pat = lambda a, e: sorted((round(t - a, 2), p) for t, p, v in S.drums if a <= t < e and p in ("snare", "kick"))
            self.assertEqual(pat(*hooks[0])[:20], pat(*hooks[1])[:20])


class PlayedLikeAHuman(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "make our instruments sound believable and natural as if a human played them as intended";
    Drill Bm: tremolo strings chopped into stabs buzzed through the whole beat; Drill D#m: a harpsichord lead and a
    choir singing 0.2 s counter notes). Variety 3 = new beats; variety 2 beats (made earlier) re-play exactly."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def beats(self, variety=3, n=10):
        out = []
        for g in ("drill", "trap", "phonk", "plugg", "boom bap", "hip hop", "g-funk", "lo-fi", "r&b", "pop"):
            for i in range(n):
                out.append(C.compose(g, seed=300 + i * 31, duration=150.0, available=self.AV, prefs={}, recent=[],
                                     form_hist=self.FH, variety=variety))
        return out

    def test_variety_2_beats_replay_exactly(self):
        import importlib.util
        ref = os.environ.get("COMPOSER_V2_REF", "/tmp/oldc/composer_v2ref.py")
        if not os.path.exists(ref):
            self.skipTest("no reference composer")
        spec = importlib.util.spec_from_file_location("composer_v2ref", ref)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.HISTORY_FILE = C.HISTORY_FILE
        for g in ("drill", "trap", "pop"):
            for sd in (5, 77):
                a = C.compose(g, seed=sd, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH, variety=2)
                b = old.compose(g, seed=sd, duration=150.0, available=self.AV, prefs={}, recent=[], form_hist=old_fh(), variety=2)
                self.assertEqual(a.inst, b.inst)
                self.assertEqual({k: v for k, v in a.notes.items()}, {k: v for k, v in b.notes.items()})

    def test_never_picked_by_the_studio(self):
        for S in self.beats():
            for r, x in S.inst.items():
                self.assertNotIn(x, C.NOT_AUTO, (S.genre, r))
                if r in ("lead", "counter"):
                    self.assertTrue(C.role_fits(x, r) or x == "dist_lead", (S.genre, r, x))

    def test_held_sounds_are_held(self):
        seen = 0
        for S in self.beats():
            if C._held(S.inst.get("chords")):
                self.assertNotIn(S.design["chords"], ("stabs", "pulse"), S.inst["chords"])
            for p in ("lead", "counter", "arp"):
                if C._held(S.inst.get(p)) and S.notes.get(p):
                    seen += 1
                    ns = sorted(S.notes[p])
                    # one note runs into the next: no tiny chops inside a phrase
                    short = [a for a, b in zip(ns, ns[1:]) if b[0] - a[0] <= S.bar_s / 2 and a[0] + a[2] < b[0] - 0.01
                             and not (SP.family(S.inst[p]) == "winds" and b[0] - (a[0] + a[2]) <= 0.2)]   # (a wind player's breath)
                    self.assertEqual(short, [], (S.genre, p, S.inst[p]))
        self.assertGreater(seen, 5)

    def test_guitar_chords_are_strummed(self):
        S = C.compose("r&b", seed=9, words="r&b beat with guitar", duration=120.0, available=self.AV, prefs={}, recent=[],
                      form_hist=self.FH, variety=3)
        if S.inst["chords"] not in C.GUITARS:
            self.skipTest("guitar not on chords")
        ns = sorted(S.notes["chords"])
        onsets = [b[0] - a[0] for a, b in zip(ns, ns[1:]) if 0 < b[0] - a[0] < 0.05]
        self.assertTrue(onsets and all(0.008 < d < 0.04 for d in onsets[:20]))


def old_fh():
    return {"all1": [], "g3": [], "seen": []}


class SessionPlayerGuitar(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "guitar melodies picked like a guitarist would and use cleaner guitar samples")."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def guitar_beat(self, inst="guitar_hollow", seed=4):
        return C.compose("r&b", seed=seed, words=f"r&b beat with {I.SPECS and inst.replace('_', ' ')}", duration=120.0,
                         available=self.AV, prefs={"inst": {"lead": {inst: 100}}}, recent=[], form_hist=self.FH, variety=3)

    def test_lines_are_fretted_slurred_and_picked(self):
        S = self.guitar_beat()
        self.assertEqual(S.inst["lead"], "guitar_hollow")
        art = S.art.get("lead") or {}
        ns = sorted(S.notes["lead"])
        self.assertTrue(art, "no articulation on a guitar lead")
        cuts = [a["cut"] for a in art.values() if "cut" in a]
        self.assertTrue(cuts and all(c >= 0.06 for c in cuts))
        # never more than two slurs in a row
        run = best = 0
        for n in ns:
            run = run + 1 if (art.get(round(n[0], 3)) or {}).get("h") else 0
            best = max(best, run)
        self.assertLessEqual(best, 2)
        self.assertTrue(any("Session Player" in c[1] for c in S.checks))

    def test_articulate_shapes_the_note(self):
        import numpy as np
        y = np.ones((C.SR, 2), np.float32)
        z = C._articulate(y, {"h": True, "cut": 0.2})
        self.assertLess(z[0, 0], 0.3)
        self.assertEqual(len(z), int(0.235 * C.SR))
        self.assertAlmostEqual(float(z[-1, 0]), 0.0, places=3)
        v = C._articulate(np.sin(np.arange(C.SR) * 0.05)[:, None].repeat(2, 1).astype(np.float32), {"vib": True})
        self.assertTrue(np.isfinite(v).all() and len(v) == C.SR)

    def test_the_studio_picks_the_recorded_guitar(self):
        for sd in range(40):
            S = C.compose("r&b", seed=sd, duration=90.0, available=self.AV, prefs={}, recent=[], form_hist=self.FH, variety=3)
            self.assertNotIn("nylon_guitar", S.inst.values())
        S = C.compose("r&b", seed=1, words="r&b beat with nylon guitar", duration=90.0, available=self.AV, prefs={}, recent=[],
                      form_hist=self.FH, variety=3)
        self.assertIn("nylon_guitar", S.inst.values())      # named: his choice plays

    def test_the_hammer_is_not_an_instrument(self):
        self.assertIn("guitar_hollow_hammer", I.ARTICULATIONS)


class SessionPlayerKnowledge(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "act like real artists would - knowledge and references ... true to each genre")."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def beat(self, g, seed=3, **kw):
        return C.compose(g, seed=seed, duration=120.0, available=self.AV, recent=[], form_hist=self.FH, variety=3,
                         prefs=kw.pop("prefs", {}), **kw)

    def lateness(self, g):
        d = []
        for sd in (3, 4, 5, 6):
            S = self.beat(g, seed=sd)
            step = S.bar_s / 16
            for t in sorted(C._chord_groups(S.notes["chords"])):           # each chord's first note
                k = t / step
                d.append((k - round(k)) * step)
        return sum(d) / len(d) * 1000.0

    def test_genres_place_their_notes(self):
        tight = self.lateness("drill")                               # drill sits on the grid (the composer's own few-ms spread)
        self.assertLess(abs(tight), 9.0)
        self.assertGreater(self.lateness("lo-fi") - tight, 9.0)      # lo-fi lays back behind it
        self.assertGreater(self.lateness("boom bap") - tight, 6.0)

    def test_every_genre_has_knowledge_and_sources(self):
        for g in GENRES + ["pop"]:
            self.assertIn(g, SP.GENRE_FEEL)
            self.assertTrue(SP.SOURCES.get(g), g)
        for f in SP.TECHNIQUE:
            self.assertIn(f, SP.FAMILIES)

    def test_gfunk_whistle_glides(self):
        S = self.beat("g-funk", seed=2)
        if S.inst["lead"] != "gfunk_whistle":
            self.skipTest("no whistle lead")
        gl = [a for a in (S.art.get("lead") or {}).values() if "glide" in a]
        self.assertTrue(gl)
        import numpy as np
        w = I.get("gfunk_whistle", "/nonexistent")
        a = next(iter(gl))
        y = C._articulate(w.render(72, 0.6, 0.5, __import__("random").Random(1)), a)
        self.assertTrue(np.isfinite(y).all() and float(np.abs(y).max()) > 0)

    def test_winds_breathe(self):
        S = self.beat("boom bap", seed=8, prefs={"inst": {"lead": {"flute": 100}}})
        if S.inst["lead"] != "flute":
            self.skipTest("no flute")
        ns = sorted(S.notes["lead"])
        run, longest = ns[0][0], 0.0
        for a, b in zip(ns, ns[1:]):
            if b[0] - (a[0] + a[2]) > 0.1:
                run = b[0]
            longest = max(longest, b[0] - run)
        self.assertLess(longest, 6.0)

    def test_articulations_render_cleanly(self):
        import numpy as np
        y = (np.sin(np.arange(C.SR) * 0.06)[:, None].repeat(2, 1) * 0.3).astype(np.float32)
        for a in ({"glide": (-2.0, 45)}, {"vib": {"after": 0.3, "depth": 0.14, "rate": 5.4}}, {"swell": True}, {"wow": (7, 1.0)},
                  {"glide": (-1.0, 70), "vib": True, "swell": True, "wow": (7, 0.3), "cut": 0.5}):
            z = C._articulate(y, a)
            self.assertTrue(np.isfinite(z).all() and len(z) > 0, a)
        x = (np.random.RandomState(1).randn(C.SR, 2) * 0.1).astype(np.float32)
        z = C._colour(x, 180, 5200, 0.3)
        self.assertAlmostEqual(float(np.sqrt(np.mean(z ** 2))), float(np.sqrt(np.mean(x ** 2))), delta=0.02)

    def test_the_report_says_how_he_played(self):
        S = self.beat("lo-fi")
        line = next(c[1] for c in S.checks if c[1].startswith("Session Player"))
        self.assertIn("laid back", line)
        self.assertIn("tape wow", line)


class SessionPlayerV4(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "make sure the Session Player has more control to make every sound more natural and human
    and refined ... fix all our instruments"). Variety 4 = new beats; variety 3 beats (made earlier tonight) re-play exactly."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def beat(self, g, seed=3, variety=4, **kw):
        return C.compose(g, seed=seed, duration=120.0, available=self.AV, recent=[], form_hist=self.FH, variety=variety,
                         prefs=kw.pop("prefs", {}), **kw)

    def test_variety_3_beats_replay_exactly(self):
        import importlib.util
        ref = "/tmp/oldc/composer_v3ref.py"
        if not os.path.exists(ref):
            self.skipTest("no reference composer")
        spec = importlib.util.spec_from_file_location("composer_v3ref", ref)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.HISTORY_FILE = C.HISTORY_FILE
        for g in ("drill", "rage", "r&b", "pop"):
            a = self.beat(g, seed=11, variety=3)
            b = old.compose(g, seed=11, duration=120.0, available=self.AV, recent=[], form_hist=old_fh(), variety=3, prefs={})
            self.assertEqual(a.inst, b.inst)
            self.assertEqual(a.notes, b.notes)
            self.assertEqual(a.art, b.art)

    def test_piano_is_repedalled_and_strings_are_human(self):
        S = self.beat("r&b", seed=2, prefs={"inst": {"chords": {"piano": 100}, "lead": {"strings": 100}}})
        self.assertEqual(S.inst["chords"], "piano")
        ch = S.art.get("chords") or {}
        self.assertTrue(any(a.get("damp") for a in ch.values()))
        tunes = [a["tune"] for a in (S.art.get("lead") or {}).values() if "tune" in a]
        self.assertTrue(tunes and all(abs(x) <= 6.0 for x in tunes) and len(set(tunes)) > 3)

    def test_rage_leads_stab(self):
        S = self.beat("rage", seed=5)
        if SP.family(S.inst["lead"]) != "synth_lead":
            self.skipTest("lead is not a synth lead")
        ns = sorted(S.notes["lead"])
        joined = sum(1 for a, b in zip(ns, ns[1:]) if a[0] + a[2] >= b[0])
        self.assertLess(joined, len(ns) * 0.5)

    def test_human_feel_control(self):
        def spread(mode):
            S = self.beat("lo-fi", seed=7, prefs={"feel": {"player": mode}})
            step = S.bar_s / 16
            d = [((n[0] / step) - round(n[0] / step)) * step for n in S.notes["lead"]]
            m = sum(d) / len(d)
            return (sum((x - m) ** 2 for x in d) / len(d)) ** 0.5, S
        tight, St = spread("tight")
        loose, Sl = spread("loose")
        self.assertLess(tight, loose)
        self.assertEqual(Sl.player_mode, "loose")
        self.assertIn("player", C.FEEL_OPTS)
        self.assertEqual(C.feel_defaults("trap")["player"], "natural")

    def test_recorded_sounds_come_first(self):
        n_mod = {3: 0, 4: 0}
        for v in (3, 4):
            for sd in range(30):
                S = self.beat("trap", seed=100 + sd, variety=v)
                n_mod[v] += sum(1 for r in ("chords", "lead", "counter", "pad") if S.inst.get(r) in C.MODELLED_ACOUSTIC)
        self.assertLessEqual(n_mod[4], n_mod[3])

    @unittest.skipUnless(__import__("shutil").which("ffmpeg"), "needs ffmpeg to read the test notes (not on the GitHub runner)")
    def test_piano_release_sound(self):
        import numpy as np, tempfile, wave
        tmp = tempfile.mkdtemp()
        def wav(p, f0, n=0.6):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            t = np.arange(int(44100 * n)) / 44100
            y = (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 3) * 0.3 * 32767).astype("<i2")
            with wave.open(p, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(y.tobytes())
        for o in (3, 4, 5):
            wav(f"{tmp}/_packs/VCSL_Keys/Upright Piano, Y/Sustains/Upright1_Sus_C{o}_vl2_rr1.wav", 440 * 2 ** ((12 * (o + 1) - 69) / 12), 2.0)
            wav(f"{tmp}/_packs/VCSL_Keys/Upright Piano, Y/Releases/Upright1_Rel_C{o}_vl2_rr1.wav", 80, 0.3)
        inst = I.Instrument("piano", tmp)
        r = inst.release_note(60, 0.6, __import__("random").Random(1))
        self.assertIsNotNone(r)
        self.assertTrue(np.isfinite(r).all() and 0 < float(np.abs(r).max()) < 2.0)
        self.assertEqual(inst.layers, 1)


class ProducerAndPlayerV5(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "the Session Player and the producer work together ... natural, high quality ... balanced
    through and through"). Variety 5 = new beats; variety 4 beats re-play exactly."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def beat(self, g, seed=3, variety=5, **kw):
        return C.compose(g, seed=seed, duration=120.0, available=self.AV, recent=[], form_hist=self.FH, variety=variety,
                         prefs=kw.pop("prefs", {}), **kw)

    def test_variety_4_beats_replay_exactly(self):
        import importlib.util
        ref = "/tmp/oldc/composer_v4ref.py"
        if not os.path.exists(ref):
            self.skipTest("no reference composer")
        spec = importlib.util.spec_from_file_location("composer_v4ref", ref)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.HISTORY_FILE = C.HISTORY_FILE
        for g in ("boom bap", "r&b", "drill"):
            a = self.beat(g, seed=21, variety=4)
            b = old.compose(g, seed=21, duration=120.0, available=self.AV, recent=[], form_hist=old_fh(), variety=4, prefs={})
            self.assertEqual((a.inst, a.notes, a.art), (b.inst, b.notes, b.art))

    def test_parts_sit_where_the_producer_wants_them(self):
        import numpy as np
        S = self.beat("trap", seed=4)
        t = np.arange(C.SR * 8) / C.SR
        held = np.repeat((0.5 * np.sin(2 * np.pi * 330 * t))[:, None], 2, 1).astype(np.float32)        # a loud held sound
        pl = np.zeros_like(held)
        for k in range(8):                                                                              # a quiet sparse pluck
            i = k * C.SR
            seg = (0.05 * np.sin(2 * np.pi * 660 * t[:C.SR // 4]) * np.exp(-t[:C.SR // 4] * 8))
            pl[i:i + len(seg)] += seg[:, None]
        prod = {"levels": {}, "lowcut": {}, "carve": None}
        a = C._producer_part(S, "lead", "piano", pl, prod)
        b = C._producer_part(S, "pad", "synth_pad", held, prod)
        want = SP.producer("trap")["levels"]
        self.assertAlmostEqual(C._active_loudness(a) - C._active_loudness(b), want["lead"] - want["pad"], delta=1.5)

    def test_low_end_belongs_to_the_bass(self):
        import numpy as np
        S = self.beat("drill", seed=4)
        t = np.arange(C.SR * 4) / C.SR
        x = np.repeat((0.3 * np.sin(2 * np.pi * 50 * t) + 0.3 * np.sin(2 * np.pi * 800 * t))[:, None], 2, 1).astype(np.float32)
        y = C._producer_part(S, "chords", "piano", x, {"levels": {}, "lowcut": {}, "carve": None})
        F = np.abs(np.fft.rfft(y[:, 0])); f = np.fft.rfftfreq(len(y), 1 / C.SR)
        lo, hi = F[(f > 45) & (f < 55)].max(), F[(f > 790) & (f < 810)].max()
        self.assertLess(20 * np.log10(lo / hi), -12.0)

    def test_bass_player(self):
        S = self.beat("boom bap", seed=6)
        if S.inst["bass"] == "808":
            self.skipTest("808")
        art = S.art.get("bass") or {}
        self.assertTrue(art and any("cut" in a for a in art.values()))
        self.assertIn("bass: fingers lift", next(c[1] for c in S.checks if c[1].startswith("Session Player")))

    def test_oud_tremolo_and_slides(self):
        S = self.beat("hip hop", seed=6, prefs={"inst": {"lead": {"oud": 100}}})
        if S.inst["lead"] != "oud":
            self.skipTest("no oud lead")
        ns = sorted(S.notes["lead"])
        reps = sum(1 for a, b in zip(ns, ns[1:]) if a[1] == b[1] and abs((b[0] - a[0]) - S.bar_s / 16) < 0.02)
        self.assertGreater(reps, 5)

    def test_articulated_bass_renders(self):
        import numpy as np
        y = (np.sin(np.arange(C.SR) * 0.01)[:, None].repeat(2, 1) * 0.3).astype(np.float32)
        z = C._articulate(y, {"glide": (2.0, 60), "cut": 0.3})
        self.assertTrue(np.isfinite(z).all() and len(z) < len(y))


class RealerInstrumentsV6(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "make instruments sound real and better ... updated for each genre's limits and mood").
    Variety 6 = new beats; variety 5 beats re-play exactly."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def beat(self, g, seed=3, variety=6, words="", **kw):
        return C.compose(g, seed=seed, words=words, duration=120.0, available=self.AV, recent=[], form_hist=self.FH,
                         variety=variety, prefs=kw.pop("prefs", {}), **kw)

    def test_variety_5_beats_replay_exactly(self):
        import importlib.util
        ref = "/tmp/oldc/composer_v5ref.py"
        if not os.path.exists(ref):
            self.skipTest("no reference composer")
        spec = importlib.util.spec_from_file_location("composer_v5ref", ref)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.HISTORY_FILE = C.HISTORY_FILE
        for g, w in (("lo-fi", "a dark lo-fi beat"), ("trap", "an aggressive trap beat"), ("r&b", "")):
            a = self.beat(g, seed=31, variety=5, words=w)
            b = old.compose(g, seed=31, words=w, duration=120.0, available=self.AV, recent=[], form_hist=old_fh(), variety=5, prefs={})
            self.assertEqual((a.inst, a.notes, a.art), (b.inst, b.notes, b.art))

    def test_mood_moves_the_playing(self):
        def touch(words):
            S = self.beat("trap", seed=9, words=words)
            vs = [n[3] for n in S.notes["chords"]]
            return sum(vs) / len(vs), S
        soft, Ss = touch("a sad trap beat")
        hard, Sh = touch("an aggressive trap beat")
        self.assertLess(soft, hard)
        self.assertEqual(Ss.moods, ["sad"])
        self.assertIn("played aggressive", next(c[1] for c in Sh.checks if c[1].startswith("Session Player")))

    def test_better_recordings_are_hidden_upgrades(self):
        self.assertEqual(I.UPGRADE["piano"], "piano_knight")
        for x in I.UPGRADE.values():
            self.assertIn(x, I.SPECS)
            self.assertIn(x, I.ARTICULATIONS)              # never offered as an instrument of its own
        self.assertIn("piano_knight", I.RELEASES)

    @unittest.skipUnless(__import__("shutil").which("ffmpeg"), "needs ffmpeg to read the test notes (not on the GitHub runner)")
    def test_upgrade_used_only_by_new_beats(self):
        import numpy as np, tempfile, wave, collections
        tmp = tempfile.mkdtemp()
        def wav(p, f0, n=1.0):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            t = np.arange(int(44100 * n)) / 44100
            y = (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 3) * 0.3 * 32767).astype("<i2")
            with wave.open(p, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(y.tobytes())
        for o in range(1, 7):
            for nm, k in (("C", 0), ("E", 4), ("G#", 8)):
                f = 440 * 2 ** ((12 * (o + 1) + k - 69) / 12)
                wav(f"{tmp}/_packs/VCSL_Keys/Upright Piano, Y/Sustains/Upright1_Sus_{nm}{o}_vl2_rr1.wav", f)
                wav(f"{tmp}/_packs/VCSL_Keys/Upright Piano, Knight/Sustains/Player_vl2_rr1_{nm}{o}.wav", f)
        seen = collections.Counter()
        orig = I.Instrument.render
        def spy(self_, *a, **k):
            seen[self_.name] += 1
            return orig(self_, *a, **k)
        I.Instrument.render = spy
        try:
            for v in (5, 6):
                S = C.compose("r&b", seed=2, duration=30.0, available=self.AV, recent=[], form_hist=self.FH, variety=v,
                              prefs={"inst": {"chords": {"piano": 100}}})
                seen.clear()
                C.render(S, tmp)
                self.assertTrue(seen["piano_knight" if v == 6 else "piano"] > 0, (v, dict(seen)))
        finally:
            I.Instrument.render = orig


def _scipy_signal_ok():
    try:
        import scipy.signal  # noqa: F401  (inside the full suite this sandbox's scipy sometimes fails to import)
        return True
    except Exception:
        return False


class RebuiltModelsV7(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "rebuild coded instruments to a higher quality ... sound how they are supposed to sound").
    Variety 7 = new beats play the rebuilt models (studio_synth v7); variety 6 beats re-play exactly."""
    AV = InstrumentVariety.AV
    FH = {"all1": [], "g3": [], "seen": []}

    def test_variety_6_beats_replay_exactly(self):
        import importlib.util
        ref = "/tmp/oldc/composer_v6ref.py"
        if not os.path.exists(ref):
            self.skipTest("no reference composer")
        spec = importlib.util.spec_from_file_location("composer_v6ref", ref)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.HISTORY_FILE = C.HISTORY_FILE
        for g, w in (("r&b", "a chill r&b beat"), ("drill", ""), ("lo-fi", "dreamy")):
            a = C.compose(g, seed=17, words=w, duration=120.0, available=self.AV, recent=[], form_hist=old_fh(), variety=6, prefs={})
            b = old.compose(g, seed=17, words=w, duration=120.0, available=self.AV, recent=[], form_hist=old_fh(), variety=6, prefs={})
            self.assertEqual((a.inst, a.notes, a.art), (b.inst, b.notes, b.art))
            self.assertFalse(getattr(a, "v7", False))

    def test_rebuilt_models_are_hidden_and_built(self):
        import studio_synth as SY
        for k, x in I.UPGRADE7.items():
            self.assertIn(k, I.SPECS)
            self.assertIn(x, I.SPECS)
            self.assertIn(x, I.ARTICULATIONS)                  # never offered as an instrument of its own
            self.assertIn(x, I.BUILT_ONLY)
            folder = I.SPECS[x][0][0].split("/")[1]
            self.assertIn(folder, SY.INSTR_V7, f"{x}: studio_synth builds {folder}")

    def test_rhodes_barks_only_when_hit_hard(self):
        if not _scipy_signal_ok():
            self.skipTest("scipy.signal unavailable here")
        import numpy as np, studio_synth as SY
        def h2(v, m=52):
            x = SY.rhodes7(m, v).mean(1)[2205:24255] * np.hanning(22050)
            sp = np.abs(np.fft.rfft(x)); fr = np.fft.rfftfreq(22050, 1 / 44100); f = SY.hz(m)
            a = lambda k: sp[np.argmin(abs(fr - f * k)) - 3: np.argmin(abs(fr - f * k)) + 4].max()
            return 20 * np.log10(a(2) / a(1))
        self.assertLess(h2(0.4), -8)                           # soft: nearly a sine (the tine)
        self.assertGreater(h2(1.0), h2(0.4) + 6)               # hard: the pickup's bark

    def test_music_box_is_a_cantilever(self):
        if not _scipy_signal_ok():
            self.skipTest("scipy.signal unavailable here")
        import numpy as np, studio_synth as SY
        f = SY.hz(84)
        x = SY.music_box7(84).mean(1)[:22050] * np.hanning(22050)
        sp = np.abs(np.fft.rfft(x)); fr = np.fft.rfftfreq(22050, 1 / 44100)
        band = (fr > f * 5.5) & (fr < f * 7.5)
        self.assertGreater(sp[band].max(), sp[(fr > f * 1.8) & (fr < f * 2.2)].max() * 5)   # 6.27x, not an octave


class MajorKeysV9(unittest.TestCase):
    """22 Dec: 'A# major' (a linked song's measured key) was read as A# minor - fixed for new beats (variety 9)."""
    def test_major_read_right_for_new_beats_only(self):
        import random
        self.assertEqual(C.parse_key("A# major", random.Random(1), major_fix=True), (10, False))
        self.assertEqual(C.parse_key("A# major", random.Random(1)), (10, True))      # old beats keep their reading
        self.assertEqual(C.parse_key("Dm", random.Random(1), major_fix=True), (2, True))
        S = C.compose("r&b", key="A# major", seed=4, duration=120.0, available=InstrumentVariety.AV, prefs={}, recent=[],
                      form_hist={"all1": [], "g3": [], "seen": []})
        self.assertEqual(S.key, "A#")
