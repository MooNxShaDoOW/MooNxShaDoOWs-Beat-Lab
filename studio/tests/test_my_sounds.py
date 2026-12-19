"""19 Dec: the user's own sounds (Sound editor recipes + imported instruments), the new instruments' registration,
and the rules around them (out-of-genre sounds are never picked by the studio itself; every named instrument plays)."""
import os
import sys
import tempfile
import unittest
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import composer as C  # noqa: E402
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
            own = set(C.genre_own(g))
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
