"""23 Dec (MooNxShaDoOW: Pro export "in a way that suits our layout and works best for pros ... simple for normal users")."""
import json
import os
import pickle
import struct
import tempfile
import unittest
from unittest import mock

import _setup  # noqa: F401
import numpy as np

import composer as C
import instruments as I
import pro_export as X

try:
    import studio_mcp as S
except Exception:  # pragma: no cover
    S = None


WHEEL = {}   # track name -> its pitch bends and controllers, from the last file read


def read_midi(path):
    """-> (ppq, [track: (name, tempo bpm, markers, [(start tick, end tick, channel, note)])]) - a small strict reader."""
    b = open(path, "rb").read()
    assert b[:4] == b"MThd"
    _n, fmt, ntr, ppq = struct.unpack(">IHHH", b[4:14])
    i, out = 14, []
    for _ in range(ntr):
        assert b[i:i + 4] == b"MTrk"
        end = i + 8 + struct.unpack(">I", b[i + 4:i + 8])[0]
        j, t, on, notes, name, bpm, marks, wheel = i + 8, 0, {}, [], "", None, [], []

        def vlq(j):
            v = 0
            while True:
                v = (v << 7) | (b[j] & 0x7F)
                j += 1
                if not b[j - 1] & 0x80:
                    return v, j
        while j < end:
            d, j = vlq(j)
            t += d
            if b[j] == 0xFF:
                k = b[j + 1]
                n, j = vlq(j + 2)
                data = b[j:j + n]
                j += n
                if k == 0x03:
                    name = data.decode()
                elif k == 0x51:
                    bpm = 60e6 / int.from_bytes(data, "big")
                elif k == 0x06:
                    marks.append((t, data.decode()))
                continue
            st, m, v = b[j], b[j + 1], b[j + 2]
            j += 3
            assert m < 128 and v < 128
            if st & 0xF0 in (0xE0, 0xB0):
                wheel.append((t, st, m, v))
                continue
            if st & 0xF0 == 0x90:
                assert (st, m) not in on, "the same key struck while it is still down"
                on[(st, m)] = t
            else:
                notes.append((on.pop((st | 0x10, m)), t, st & 15, m))
        assert not on, "a note never ends"
        WHEEL[name] = wheel
        out.append((name, bpm, marks, notes))
        i = end
    assert i == len(b)
    return ppq, out


def beat(genre="g-funk", bpm=94, seed=3):
    return C.compose(genre, bpm, "Fm", seed, "", None, 150.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[])


class Midi(unittest.TestCase):
    def test_valid_complete_and_in_time(self):
        for g, bpm, sd in (("g-funk", 94, 3), ("trap", 140, 5), ("lo-fi", 80, 7)):
            Sg = beat(g, bpm, sd)
            d = tempfile.mkdtemp()
            inf = X.info(Sg, "x", C)
            files = X.write_midi(Sg, d, inf, C)
            ppq, tr = read_midi(os.path.join(d, files[0]))
            self.assertAlmostEqual(tr[0][1], Sg.bpm, places=2)
            self.assertEqual([m[1] for m in tr[0][2]][0], X._sec(Sg.sections[0][0]))
            self.assertEqual(len(files), len(tr))                             # one file each + the full one
            for (t_, _nm), (_n, b0, _nb) in zip(tr[0][2], Sg.sections):       # markers on the bar lines
                self.assertAlmostEqual(t_ / ppq / 4, b0, delta=0.01)
            chords = next(x for x in tr if x[0].startswith("Chords"))[3]
            first = min(n[0] for n in Sg.notes["chords"])
            self.assertAlmostEqual(min(c[0] for c in chords) / ppq * 60 / Sg.bpm, first, delta=0.002)
            self.assertTrue(all(c == 9 for _a, _b, c, _m in next(x for x in tr if x[0] == "Drums")[3]))

    def bends(self, S_, start):
        """The file's own pitch curve of a track: [(seconds, semitones)]."""
        d = tempfile.mkdtemp()
        ppq, tr = read_midi(os.path.join(d, X.write_midi(S_, d, X.info(S_, "x", C), C)[0]))
        name = next(x[0] for x in tr if x[0].startswith(start))
        w = WHEEL[name]
        self.assertEqual([x[2:] for x in w[:6]], [(101, 0), (100, 0), (6, X.BEND), (38, 0), (101, 127), (100, 127)])
        return [(t / ppq * 60 / S_.bpm, (lo + hi * 128 - 8192) / 8192 * X.BEND) for t, st, lo, hi in w if st & 0xF0 == 0xE0]

    def test_808_slides(self):
        Sg = beat("trap", 140, 5)
        b = 60 / 140
        Sg.inst["bass"], Sg.art = "808", {}
        Sg.notes["bass"] = [(0.0, 36, 2 * b, .9, 48), (2 * b, 48, b, .9, None), (4 * b, 36, 2 * b, .9, 31), (8 * b, 36, b, .9, 36)]
        w = self.bends(Sg, "Bass")
        at = lambda t: next((y for x, y in reversed(w) if x <= t + 0.002), 0.0)
        self.assertEqual(at(0.1), 0.0)
        self.assertAlmostEqual(at(2 * b - 0.003), 12, delta=0.05)               # it arrives an octave up ...
        self.assertEqual(at(2 * b), 0.0)                                      # ... and the next note starts straight
        self.assertAlmostEqual(at(6 * b), -5, delta=0.1)
        self.assertTrue(0 < at(2 * b - 0.09) < 12)
        self.assertEqual(at(8 * b + .1), 0.0)
        self.assertEqual(w[-1][1], 0.0)

    def test_a_player_slides_too_but_never_a_chord(self):
        Sg = beat("boom bap", 90, 4)
        Sg.inst["lead"], Sg.notes["lead"] = "oud", [(1.0, 60, .5, .8), (1.5, 62, .5, .8), (3.0, 64, 1.0, .8), (3.0, 67, 1.0, .8), (5.0, 60, 1.0, .8)]
        Sg.art = {"lead": {1.5: {"glide": (-2, 80)}, 3.0: {"glide": (-2, 80)}, 5.0: {"fall": (3.0, .2)}}}
        w = self.bends(Sg, "Lead")
        self.assertAlmostEqual(next(y for x, y in w if abs(x - 1.5) < .002), -2, delta=.02)
        self.assertEqual([x for x, _ in w if 2.0 < x < 4.9], [])
        self.assertAlmostEqual(min(y for x, y in w if x > 5), -3, delta=.05)

    def test_the_whistle_as_it_is_played(self):
        import gfunk_voice as V
        Sg = beat("g-funk", 94, 3)
        Sg.inst["lead"], Sg.notes["lead"] = "gfunk_whistle", [(2.0, 72, .4, .8), (2.4, 76, .4, .8), (2.8, 74, 1.6, .8)]
        self.assertTrue(C.gfunk_on(Sg))
        w = self.bends(Sg, "Lead")
        self.assertLess(min(y for x, y in w if 2.39 < x < 2.42), -2)           # it leaves from the note before
        self.assertLess(abs(next(y for x, y in reversed(w) if x < 2.75)), 1.2)
        self.assertEqual(X._octave(Sg, C, "lead"), V.octave(Sg.notes["lead"], (Sg.design.get("oct") or {}).get("lead", 0)))

    def test_no_slides_no_bends(self):
        Sg = beat("trap", 140, 5)
        Sg.art, Sg.inst["bass"] = {}, "808"
        Sg.notes = {k: [tuple(n[:4]) + (None,) if k == "bass" else n for n in v] for k, v in Sg.notes.items()}
        d = tempfile.mkdtemp()
        read_midi(os.path.join(d, X.write_midi(Sg, d, X.info(Sg, "x", C), C)[0]))
        self.assertEqual(WHEEL[next(k for k in WHEEL if k.startswith("Bass"))], [])

    def test_percussion_as_it_sounds(self):
        Sg = beat("trap", 140, 5)
        Sg.design = dict(Sg.design or {}, timekeeper=None)
        Sg.drums = [(0.0, "kick", .9), (.5, "perc", .5), (1.0, "perc", .2), (1.5, "hat", .5), (2.0, "cowbell", .5), (2.5, "scratch", .6), (3.0, "chop", .6), (3.5, "rim", .5)]

        def tracks():
            d = tempfile.mkdtemp()
            tr = read_midi(os.path.join(d, X.write_midi(Sg, d, X.info(Sg, "x", C), C)[0]))[1]
            return {x[0]: [m for _a, _b, c, m in x[3] if c == 9] for x in tr}
        for kind, notes in (("conga", [63, 62]), ("bongos", [60, 60]), ("shaker", [70, 70]), ("tambourine", [54, 54]), ("darbuka", [60, 60]), (None, [37, 37])):
            Sg.perc_kind = kind
            got = tracks()
            self.assertEqual(sorted(got["Drums"]), sorted([36, 42, 56, 37] + notes), kind)
            self.assertEqual(got["Scratches"], [29])
        del Sg.perc_kind
        self.assertIn(63, tracks()["Drums"])
        Sg.design["timekeeper"] = {"kind": "shaker"}
        self.assertIn(70, tracks()["Drums"])
        Sg.mix_edit = {"mute": ["perc"]}
        got = tracks()
        self.assertEqual((sorted(got["Drums"]), "Scratches" in got), ([36, 70], False))

    def test_names_as_people_write_them(self):
        """The genre with its spaces, the instrument as the app calls it, times rounded like the app's."""
        assert [X.spaced(x) for x in ("DriftPhonk", "UKDrill", "PluggnB", "GFunk", "RB", "House")] == ["Drift Phonk", "UK Drill", "PluggnB", "G-Funk", "R&B", "House"]
        d = tempfile.mkdtemp()
        Sg = beat("trap", 140, 5)
        files = X.write_midi(Sg, d, X.info(Sg, "x", C), C, lambda i: "my own name")
        assert any("(my own name)" in f for f in files), files
        X.write_readme(os.path.join(d, "r.txt"), {"name": "x", "duration": 210.6, "bar_s": 2.0, "sections": [("hook1", 21, 8)], "genre": "drift phonk"})
        text = open(os.path.join(d, "r.txt"), encoding="utf-8").read()
        assert "3:31" in text and "Genre: drift phonk" in text

    def test_a_muted_part_stays_out(self):
        Sg = beat()
        Sg.mix_edit = {"mute": ["lead", "hats"]}
        d = tempfile.mkdtemp()
        files = X.write_midi(Sg, d, X.info(Sg, "x", C), C)
        self.assertFalse(any("Lead" in f for f in files))
        dr = next(x for x in read_midi(os.path.join(d, files[0]))[1] if x[0] == "Drums")[3]
        self.assertFalse({42, 46} & {m for _a, _b, _c, m in dr})


class Stems(unittest.TestCase):
    def test_settled_stems_add_up_and_stay_apart(self):
        n = C.SR * 2
        a, b = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)
        t = np.arange(4000) / C.SR
        for k in range(4):
            a[k * 22050:k * 22050 + 4000] += (np.sin(2 * np.pi * 60 * t) * np.exp(-t * 30))[:, None].astype(np.float32)
            b[k * 22050 + 11025:k * 22050 + 15025] += (np.sin(2 * np.pi * 900 * t) * np.exp(-t * 40))[:, None].astype(np.float32)
        bus = np.tanh((a + b) / 0.4).astype(np.float32) * 0.4                 # a clipper the stems never saw
        tr = {"kick": a.copy(), "snare": b.copy()}
        C._settle_stems(tr, bus)
        self.assertLess(float(np.abs(sum(tr.values()) - bus).max()), 1e-5)
        self.assertLess(float(np.abs(tr["kick"][11025 + 200:15025]).max()), 0.01)   # no snare in the kick stem


@unittest.skipIf(S is None, "studio not importable here")
class Export(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.old = (S.PROJECTS_DIR, S.BEATS_DIR)
        S.PROJECTS_DIR, S.BEATS_DIR = os.path.join(self.d, "p"), os.path.join(self.d, "b")
        os.makedirs(S.PROJECTS_DIR)
        os.makedirs(S.BEATS_DIR)
        with open(os.path.join(S.PROJECTS_DIR, "My beat.pkl"), "wb") as fh:
            pickle.dump({"v": 1, "S": beat(), "var": {}}, fh)

    def tearDown(self):
        S.PROJECTS_DIR, S.BEATS_DIR = self.old

    def go(self, what, name="My beat.mp3"):
        return S._studio_run("pro export " + json.dumps({"beat": name, "what": what}))

    def test_midi_only_and_never_overwrites(self):
        self.assertIn("SUCCESS", self.go(["midi"]))
        self.assertIn("SUCCESS", self.go(["midi"]))
        self.assertEqual(sorted(os.listdir(os.path.join(S.BEATS_DIR, "Pro Exports"))), ["My beat", "My beat (2)"])
        self.assertEqual(os.listdir(S.BEATS_DIR), ["Pro Exports"])            # nothing lands among the beats
        txt = open(os.path.join(S.BEATS_DIR, "Pro Exports", "My beat", "Read me.txt"), encoding="utf-8").read()
        self.assertIn("94 BPM", txt)

    def test_clear_answers(self):
        self.assertIn("ERROR", self.go(["midi"], "Old beat.mp3"))
        self.assertIn("ERROR", self.go([]) if False else self.go(["nothing"]))

    def test_the_files_add_up_to_the_mix(self):
        """30 Dec 2026, an outside review: a stem louder than its file can hold was turned down alone. The WAV files themselves are added up here."""
        import glob
        import sys
        import _sound as A
        sf = A.soundfile
        t = np.arange(C.SR) / C.SR
        w = np.stack([np.sin(2 * np.pi * 55 * t)] * 2, 1).astype(np.float32)
        for loud in (2.6, 0.7):                                               # two parts that nearly cancel each other; and a quiet beat: its level stays
            parts = {"kick": w * loud, "bass": w * (0.6 - loud), "lead": w[::-1] * 0.2}
            mix = sum(parts.values())
            made = {"mix": mix.copy(), "drums": parts["kick"], "bass": parts["bass"], "melody": parts["lead"], "used": {}, "parts": dict(parts)}
            with mock.patch.object(S._comp, "render", return_value=made), mock.patch.object(S, "_slib", lambda: None), mock.patch.dict(sys.modules, {"soundfile": sf}):
                self.assertIn("SUCCESS", self.go(["stems", "mix"]))
            box = max(glob.glob(os.path.join(S.BEATS_DIR, "Pro Exports", "*")), key=os.path.getctime)
            stems = [sf.read(p)[0] for p in glob.glob(os.path.join(box, "Stems", "*.wav"))]
            whole = sf.read(glob.glob(os.path.join(box, "*Unmastered mix.wav"))[0])[0]
            self.assertEqual(len(stems), 3)
            self.assertLess(float(np.abs(sum(stems) - whole).max()), 1e-5, loud)
            self.assertLessEqual(max(float(np.abs(x).max()) for x in stems), 0.9991)
            if loud < 1:
                self.assertAlmostEqual(float(np.abs(whole).max()), float(np.abs(mix).max()) * X.HEADROOM, places=4)

    def test_silence_has_no_tempo(self):
        import trackcheck as T
        self.assertEqual(T._tempo(T._onset(np.zeros(T.SR * 10, np.float32))), (0.0, 0.0))
        clicks = np.zeros(T.SR * 30, np.float32)
        clicks[::int(T.SR * 0.5)] = 1.0
        bpm, sure = T._tempo(T._onset(clicks))
        self.assertAlmostEqual(bpm, 120, delta=4)
        self.assertGreater(sure, 0.5)

    def test_a_failed_export_leaves_nothing_behind(self):
        with mock.patch.object(S._comp, "render", side_effect=RuntimeError("stop")), mock.patch.object(S, "_slib", lambda: None):
            with self.assertRaises(RuntimeError):
                self.go(["stems"])
        self.assertEqual(os.listdir(S.BEATS_DIR), [])

    def test_the_app_shows_it(self):
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app"))
        import studio_app as A
        rq = 'pro export {"beat": "My beat.mp3", "what": ["midi"]}'
        self.assertEqual((A._kind(rq), A.show_text(rq)), ("export", "Export: My beat"))
        c = A.parse_result(self.go(["midi"]))
        self.assertTrue(c["ok"])
        self.assertEqual((c["takes"], c["export"]["beat"]), ([], "My beat"))
        self.assertTrue(os.path.isdir(c["export"]["folder"]))

    def test_every_text_is_translated(self):
        ui = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "ui")
        js, tr = open(os.path.join(ui, "app.js"), encoding="utf-8").read(), open(os.path.join(ui, "i18n.js"), encoding="utf-8").read()
        for k in ("Export for your music program", "Separate instruments", "MIDI notes", "Finished beat in WAV", "Before mastering",
                  "Export is ready", "Open the folder", "About {0} MB"):
            self.assertIn(k, js)
            self.assertIn("  %s: [" % json.dumps(k), tr)


if __name__ == "__main__":
    unittest.main()
