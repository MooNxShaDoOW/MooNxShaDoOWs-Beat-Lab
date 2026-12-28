"""19 Dec: the user's own sounds (Sound editor recipes + imported instruments), the new instruments' registration,
and the rules around them (out-of-genre sounds are never picked by the studio itself; every named instrument plays)."""
import json
import os
import sys
import tempfile
import unittest
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
import rnbpop as RP  # noqa: E402
import genre_instruments as gi  # noqa: E402
import instruments as I  # noqa: E402
import my_sounds as M  # noqa: E402

SR = 44100


def _tone(midi, secs=1.2, noise=0.0):
    t = np.arange(int(secs * SR)) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    y = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 2, 3)) * np.exp(-t * 2.5) * 0.4
    y = y + noise * np.random.default_rng(1).standard_normal(len(t))
    y[:200] *= np.linspace(0, 1, 200)
    return np.stack([y, y], 1).astype(np.float32)


def _write(p, x):
    with wave.open(p, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32000).astype("<i2").tobytes())


def _read(p):
    with wave.open(p, "rb") as w:
        b = w.readframes(w.getnframes())
        return (np.frombuffer(b, "<i2").reshape(-1, w.getnchannels()) / 32768.0).astype(np.float32)


def _measure(x):   # a simple pitch reader for the test (the studio passes instruments.measure_midi)
    m = x.mean(1)[2000:30000]
    S = np.abs(np.fft.rfft(m * np.hanning(len(m)), 1 << 17))
    f = np.fft.rfftfreq(1 << 17, 1 / SR)
    k = f > 50
    return 69 + 12 * np.log2(f[k][np.argmax(S[k])] / 440)


class Recipes(unittest.TestCase):
    def test_clean_recipe(self):
        r = M.clean_recipe({"tone": -3, "octave": 1.6, "room": 0.4, "level": 0, "bogus": 1, "width": "x"})
        self.assertEqual(r, {"tone": -1.0, "octave": 2, "room": 0.4})
        self.assertEqual(M.clean_recipe(None), {})

    def test_variant_renders(self):
        class Base:
            kind = "decay"

            def range(self):
                return (48, 84)

            def render(self, midi, vel, secs, rng=None):
                return _tone(midi, max(0.2, secs))
        v = M.Variant(Base(), {"tone": -0.5, "attack": 0.3, "width": 0.6, "drive": 0.4, "room": 0.5, "vibrato": 0.5,
                               "octave": -1, "length": 0.5, "level": -6})
        y = v.render(64, 0.8, 0.8)
        self.assertTrue(np.isfinite(y).all())
        self.assertEqual(y.shape[1], 2)
        self.assertLess(float(np.abs(y).max()), 1.5)
        self.assertEqual(v.range(), (60, 96))

    def test_save_rename_remove(self):
        with tempfile.TemporaryDirectory() as d:
            r = M.save_variant(d, "piano", "Night Keys", {"tone": -0.4})
            self.assertTrue(r["ok"])
            self.assertTrue(r["id"].startswith("my_"))
            self.assertEqual(M.names(d)[r["id"]], "Night Keys")
            self.assertFalse(M.save_variant(d, "piano", "  ", {})["ok"])
            self.assertTrue(M.rename(d, r["id"], "Dark Keys")["ok"])
            self.assertTrue(M.remove(d, r["id"])["ok"])
            self.assertEqual(M.names(d), {})


class Imports(unittest.TestCase):
    def test_folder_of_notes(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as src:
            ps = []
            for m in (55, 60, 67):
                p = os.path.join(src, f"take {m}.wav")
                _write(p, _tone(m))
                ps.append(p)
            p = os.path.join(src, "noise.wav")
            _write(p, (np.random.default_rng(2).standard_normal((SR, 2)) * 0.3).astype(np.float32))
            ps.append(p)
            rep = M.import_files(d, ps, "My Keys", measure=_measure, decode=_read, parse=lambda p: (None, None))
            self.assertTrue(rep["ok"])
            notes = sorted(f["note"] for f in rep["files"] if f.get("note"))
            self.assertEqual(notes, ["C4", "G3", "G4"])
            bad = [f for f in rep["files"] if f["file"] == "noise.wav"][0]
            self.assertFalse(bad.get("ok", True))
            files = os.listdir(os.path.join(d, M.MINE, rep["id"]))
            self.assertEqual(len(files), 3)
            for fn in files:   # exact note names the sampler reads
                self.assertIsNotNone(I.parse_note(fn)[0])
            # removing moves the files aside, never deletes
            self.assertTrue(M.remove(d, rep["id"])["ok"])
            self.assertTrue(os.listdir(os.path.join(d, M.MINE, "_to_delete")))

    def test_problems_are_reported(self):
        x = _tone(62, noise=0.0)
        self.assertEqual(M.check_file(x)["problems"], [])
        self.assertTrue(M.check_file(np.zeros((SR, 2), np.float32))["ok"] is False)
        clip = np.clip(x * 8, -1, 1)
        self.assertTrue(any("clips" in p for p in M.check_file(clip)["problems"]))


class NewInstruments(unittest.TestCase):
    def test_every_offered_name_is_playable_and_understood(self):
        for iid, name in gi.NAMES.items():
            self.assertTrue(iid in I.SPECS or iid in I.SYNTHS or iid == "wah_guitar", iid)
            self.assertIn(iid, gi.FEEL, iid)
            self.assertIn(gi.family_of(iid), gi.FAMILY, iid)
            hit = C.asked_instruments(f"make a beat with {name}", available=set(gi.NAMES))
            self.assertIn(iid, hit, name)

    def test_out_of_genre_never_picked_by_itself(self):
        avail = set(I.SPECS) | set(I.SYNTHS)
        for g in C.GENRES:
            own = set(C.genre_own(g)) | (set(RP.CORE) if g == "pop" else set())   # (its kinds bring their own)
            for seed in range(6):
                S = C.compose(g, seed=seed, duration=60, available=avail)
                for role, inst in S.inst.items():
                    if role != "bass" and inst:
                        self.assertIn(inst, own, f"{g}: {role}={inst}")

    def test_every_named_instrument_plays(self):
        avail = set(I.SPECS) | set(I.SYNTHS)
        S = C.compose("trap", seed=3, duration=60, available=avail, words="celesta, church organ, oud")
        used = set(S.inst.values())
        for i in ("celesta", "pipe_organ", "oud"):
            self.assertIn(i, used)
        self.assertEqual(C.outside_instruments(S), ["oud"])
        self.assertIn("vibe", C.user_choices(S))


if __name__ == "__main__":
    unittest.main()


# ------------------------------------------------------------------ 20 Dec: drums in the Sound editor + using his sounds
class _FakeLib:
    """A sample library with one kit and one 808 flavour (synthetic hits)."""
    def __init__(self):
        t = np.arange(int(0.5 * SR)) / SR
        self.kick = (np.sin(2 * np.pi * (50 + 120 * np.exp(-t * 30)) * t) * np.exp(-t * 6)).astype(np.float32)
        self.snare = (np.random.default_rng(3).standard_normal(len(t)) * np.exp(-t * 14) * 0.6).astype(np.float32)

    def kits(self):
        return ["hard"]

    def flavours808(self):
        return ["warm"]

    def drum(self, part, kit, sr, suffix=""):
        if kit != "hard":
            return None
        return self.kick if part == "kick" else self.snare

    def bass808(self, flavour, midi, sr):
        if flavour != "warm":
            return None
        t = np.arange(int(1.0 * SR)) / SR
        return (np.sin(2 * np.pi * 55 * t) * np.exp(-t * 2)).astype(np.float32)


class Drums(unittest.TestCase):
    def test_drum_recipes_and_processing(self):
        r = M.clean_recipe({"pitch": -3.3, "snap": 2, "octave": 1, "vibrato": 0.5, "level": -3}, "drum")
        self.assertEqual(r, {"pitch": -3.5, "snap": 1.0, "level": -3.0}, "drums: no octave / vibrato, half-semitone pitch")
        self.assertNotIn("pitch", M.clean_recipe({"pitch": 4}, "808"), "an 808 follows the bass line: no pitch")
        lib = _FakeLib()
        x = lib.kick
        same = M.process_drum(x, {}, "drum")
        e_ = len(x) - int(0.004 * SR)                                   # (the last 4 ms get a click-free fade)
        self.assertLess(float(np.abs(same[:e_] - x[:e_]).max()), 1e-3, "an empty recipe leaves the drum as it is")
        deep = M.process_drum(x, {"pitch": -12}, "drum")
        self.assertGreater(len(deep), 1.9 * len(x), "an octave deeper plays twice as long (like a sampler)")
        for rec in ({"length": 1.8}, {"drive": 1}, {"snap": 1}, {"room": 1}, {"tone": 1}):
            y = M.process_drum(x, rec, "drum")
            self.assertTrue(np.isfinite(y).all())
            self.assertAlmostEqual(float(np.abs(y).max()), float(np.abs(x).max()), 3, f"{rec}: the peak stays (Level is the only loudness)")
        tight = M.process_drum(x, {"length": 0.3}, "drum")
        self.assertLess(float(np.abs(tight[int(0.2 * SR):]).max()), 0.2 * float(np.abs(x[int(0.2 * SR):]).max()))
        q = M.process_drum(x, {"level": -6}, "drum")
        self.assertAlmostEqual(float(np.abs(q).max()), float(np.abs(x).max()) * 10 ** (-6 / 20), 3)

    def test_save_play_and_names(self):
        lib = _FakeLib()
        with tempfile.TemporaryDirectory() as d:
            M.RESERVED = {"piano"}
            try:
                k = M.save_drum(d, "kick", "hard", "Boom", {"pitch": -2, "snap": 0.5})
                self.assertTrue(k["ok"])
                self.assertEqual(M.save_drum(d, "kick", "hard", "boom", {})["name"], "boom 2", "names never repeat")
                self.assertEqual(M.save_variant(d, "piano", "Piano", {})["name"], "Piano 2", "never a studio instrument's name")
                self.assertFalse(M.save_drum(d, "cowbell", "hard", "x", {})["ok"])
                b8 = M.save_drum(d, "808", "warm", "Grit", {"drive": 0.6})
                self.assertEqual(M.kind_of(M.load(d)["sounds"][b8["id"]]), "808")
                self.assertIsNotNone(M.drum_hit(k["id"], d, lib))
                self.assertIsNone(M.drum_hit(b8["id"], d, lib), "an 808 isn't a kit drum")
                self.assertIsNotNone(M.note_808(b8["id"], d, lib, 33))
                self.assertEqual(sorted(M.drums_of(d)), ["808", "kick"])
                self.assertIsNone(I.get(k["id"], d), "a drum is never offered as a melodic instrument")
                # editing keeps the id; the sound changes
                h1 = M.drum_hit(k["id"], d, lib).copy()
                import time
                time.sleep(0.02)
                M.save_drum(d, "kick", "hard", "Boom", {"pitch": 5}, sid=k["id"])
                os.utime(os.path.join(d, M.MINE, M.FILE))
                self.assertNotEqual(len(M.drum_hit(k["id"], d, lib)), len(h1))
            finally:
                M.RESERVED = set()

    def test_how_often_and_choices(self):
        import random
        sounds = {"my_a": {"type": "drum", "part": "kick"}, "my_b": {"type": "drum", "part": "snare"}}
        n = lambda w: sum(bool(M.pick_own({"my_a": w}, sounds, "kick", random.Random(i))) for i in range(600)) / 600
        self.assertEqual(n(100), 1.0)
        self.assertAlmostEqual(n(1), 0.5, delta=0.07)
        self.assertAlmostEqual(n(2), 2 / 3, delta=0.07)
        self.assertAlmostEqual(n(0.5), 1 / 3, delta=0.07)
        self.assertEqual(n(0), 0.0)
        self.assertEqual(M.pick_own({"my_b": 100}, sounds, "kick", random.Random(1)), "", "only a sound made for that part")
        self.assertEqual(M.pick_own({"808": 100}, sounds, "kick", random.Random(1)), "")

    def test_composer_plays_his_drums_and_the_judge_respects_them(self):
        lib = _FakeLib()
        avail = set(I.SPECS) | set(I.SYNTHS)
        with tempfile.TemporaryDirectory() as d:
            k = M.save_drum(d, "kick", "hard", "Boom", {"pitch": -3})["id"]
            b8 = M.save_drum(d, "808", "warm", "Grit", {"drive": 0.5})["id"]
            S = C.compose("trap", seed=5, duration=60, available=avail, prefs={"inst": {"kick": {k: 100}, "808": {b8: 100}}})
            self.assertEqual(C.own_drum_choice(S, d), {"kick": k, "808": b8})
            self.assertEqual(C.own_drum_choice(S, d), C.own_drum_choice(S, d), "the same beat keeps the same drums")
            S.mix_edit = {"drums": {"kick": ""}}
            self.assertEqual(C.own_drum_choice(S, d), {"808": b8}, "Edit a beat: 'the kit's own' wins")
            S.mix_edit = {}
            S.own_drums = C.own_drum_choice(S, d)
            uc = C.user_choices(S)
            for tag in ("mix_ref", "muddy", "thin"):
                self.assertEqual(uc.get(tag), "your own drum sounds", tag)
            S2 = C.compose("trap", seed=5, duration=60, available=avail, prefs={})
            self.assertEqual(C.own_drum_choice(S2, d), {}, "not used anywhere = never plays")

    def test_his_melodic_sound_plays_where_he_puts_it(self):
        avail = set(I.SPECS) | set(I.SYNTHS) | {"my_meaow"}
        for role in ("lead", "chords", "counter", "pad", "double", "arp"):
            for seed in range(3):
                S = C.compose("pop", seed=seed, duration=60, available=avail, prefs={"inst": {role: {"my_meaow": 100}}})
                self.assertEqual(S.inst.get(role), "my_meaow", f"{role} seed {seed}")
            self.assertIn("my_meaow", C.outside_instruments(S), "the judge sees it as his choice")


class SharingDrums(unittest.TestCase):
    def test_a_shared_drum_is_rebuilt_from_the_friends_kit(self):
        import _setup  # noqa: F401  (stand-ins for the heavy libraries)
        import studio_mcp as S_
        lib = _FakeLib()
        with tempfile.TemporaryDirectory() as root:
            samples = os.path.join(root, "samples")
            old = (S_.STUDIO_DIR, S_._slib)
            S_.STUDIO_DIR, S_._slib = root, (lambda: lib)
            try:
                k = M.save_drum(samples, "kick", "hard", "Boom", {"pitch": -3})["id"]
                body = {"genres": {"trap": {"inst": {"kick": {k: 100}}}}}
                shared = S_._mx_share_sounds(body)
                self.assertEqual(shared[k]["type"], "drum")
                self.assertEqual(shared[k]["recipe"], {"pitch": -3.0})
                M.remove(samples, k)                                   # a friend's PC: no 'Boom' there
                out, rebuilt, missing = S_._mx_take_sounds(json.loads(json.dumps(body)), shared)
                new_id = list(out["genres"]["trap"]["inst"]["kick"])[0]
                self.assertEqual((rebuilt, missing), (["Boom"], []))
                self.assertEqual(M.load(samples)["sounds"][new_id]["recipe"], {"pitch": -3.0})
                shared[k]["kit"] = "not_here"                           # a kit he doesn't have: missing, never a crash
                _, rebuilt2, missing2 = S_._mx_take_sounds(json.loads(json.dumps(body)), shared)
                self.assertEqual(rebuilt2, [])
            finally:
                S_.STUDIO_DIR, S_._slib = old


class JudgesRespectHisLead(unittest.TestCase):
    def test_his_lead_is_not_a_missing_signature(self):
        """20 Dec (his phonk beat): 'meaow 2' as the lead was marked 'FIX genre DNA - signature lead: cowbell808'."""
        avail = set(I.SPECS) | set(I.SYNTHS) | {"my_meaow_2"}
        old = dict(C.MINE_WORDS)
        C.MINE_WORDS.clear()
        C.MINE_WORDS["meaow 2"] = "my_meaow_2"
        try:
            S = C.compose("phonk", seed=4, duration=90, available=avail, prefs={"inst": {"lead": {"my_meaow_2": 100}}})
            self.assertEqual(S.inst["lead"], "my_meaow_2")
            sig = [(ok, t) for ok, t in S.checks if "signature lead" in t]
            self.assertTrue(sig and all(ok for ok, _ in sig), sig)
            self.assertIn("your choice (meaow 2) instead of cowbell808", sig[0][1])
            self.assertIn("lead: meaow 2 (yours)", C.describe(S, {"lead": "my_meaow_2", "kit": "bright"}))
            S2 = C.compose("phonk", seed=4, duration=90, available=avail, prefs={})   # no choice of his: still checked
            self.assertTrue(all(ok for ok, t in S2.checks if "signature lead" in t) or S2.inst["lead"] != "cowbell808")
        finally:
            C.MINE_WORDS.clear()
            C.MINE_WORDS.update(old)


class DrumVariety(unittest.TestCase):
    """20 Dec pm (MooNxShaDoOW: 'drums need to be varied, some of them sound the same, also allow more modification to
    their sounds'): each beat's own drum character, takes so no two hits are the same, and the drum editor's new controls."""

    def setUp(self):
        self.lib = _FakeLib()

    def test_new_controls_change_the_sound_and_stay_safe(self):
        x = self.lib.snare
        for k, v in (("drop", 1), ("body", 1), ("body", -1), ("presence", 1), ("presence", -1), ("lowcut", 1),
                     ("highcut", 1), ("attack", 1)):
            y = M.process_drum(x, {k: v})
            self.assertTrue(np.isfinite(y).all(), k)
            self.assertAlmostEqual(float(np.abs(y).max()), float(np.abs(x).max()), places=3, msg=f"{k}: Level is the only loudness")
            n = min(len(x), len(y))
            self.assertGreater(float(np.abs(y[:n] - x[:n]).mean()), 1e-4, f"{k} {v} does something")
        self.assertTrue(np.allclose(M.process_drum(x, {})[:-200], x[:-200]), "no sliders moved = the kit's own")
        hi = M.process_drum(x, {"highcut": 1})
        sp = lambda a: np.abs(np.fft.rfft(a[:8192], 8192))
        f = np.fft.rfftfreq(8192, 1 / SR)
        self.assertLess(sp(hi)[f > 6000].sum(), 0.3 * sp(x)[f > 6000].sum(), "High cut takes the top away")
        self.assertNotIn("drop", M.clean_recipe({"drop": 0.5}, "808"), "an 808 has no pitch drop")

    def test_layer_with_another_kit(self):
        r = M.clean_recipe({"layer": 0.5, "layer_kit": "hard"}, "drum")
        self.assertEqual(r, {"layer": 0.5, "layer_kit": "hard"})
        self.assertEqual(M.clean_recipe({"layer_kit": "hard"}, "drum"), {}, "a kit without a mix: no layer")
        self.assertEqual(M.clean_recipe({"layer": 0.5}, "drum"), {}, "a mix without a kit: no layer")
        self.assertNotIn("layer_kit", M.clean_recipe({"layer": 0.5, "layer_kit": "x"}, "melodic"))

        class Two(_FakeLib):
            def drum(self, part, kit, sr, suffix=""):
                return {"hard": self.kick, "soft": self.snare}.get(kit) if part == "kick" else None
        lib = Two()
        a = M.drum_source(lib, "kick", "hard", {})
        b = M.drum_source(lib, "kick", "hard", {"layer": 0.5, "layer_kit": "soft"})
        self.assertTrue(np.array_equal(a, lib.kick))
        self.assertFalse(np.allclose(a, b[:len(a)]), "the layer is blended in")
        self.assertAlmostEqual(float(np.abs(b).max()), float(np.abs(a).max()), places=4)
        self.assertTrue(np.array_equal(M.drum_source(lib, "kick", "hard", {"layer": 0.5, "layer_kit": "gone"}), lib.kick),
                        "a missing layer kit: just the drum")

    def test_takes_differ_a_little(self):
        tk = M.drum_takes(self.lib.snare, 0.5, 3, seed=1, part="snare")
        self.assertEqual(len(tk), 3)
        self.assertTrue(np.array_equal(tk[0], self.lib.snare))
        for y in tk[1:]:
            n = min(len(y), len(self.lib.snare))
            diff = float(np.abs(y[:n] - self.lib.snare[:n]).mean()) / float(np.abs(self.lib.snare).mean())
            self.assertTrue(0.001 < diff < 1.5, diff)
        same = M.drum_takes(self.lib.snare, 0.0, 3)
        self.assertTrue(all(np.array_equal(y, self.lib.snare) for y in same), "variation 0: every hit the same")

    def test_each_beat_its_own_character(self):
        a, b = C.drum_character(5, "normal"), C.drum_character(6, "normal")
        self.assertEqual(a, C.drum_character(5, "normal"), "a re-play: the same character")
        self.assertNotEqual(a, b, "the next beat: another one")
        self.assertEqual(C.drum_character(5, "same"), {})
        self.assertEqual(set(a), set(C.DRUM_CHAR))
        wide = C.drum_character(5, "wide")
        self.assertGreater(sum(abs(v) for r in wide.values() for k, v in r.items() if k != "length"),
                           sum(abs(v) for r in a.values() for k, v in r.items() if k != "length"), "wide goes further")
        self.assertIn("snare", C.drum_character_words(a))
        self.assertEqual(C.feel_defaults("trap")["drum_variety"], "normal")
        self.assertEqual(C.clean_feel({"drum_variety": "wide"}), {"drum_variety": "wide"})
        self.assertEqual(C.clean_feel({"drum_variety": "huge"}), {})
