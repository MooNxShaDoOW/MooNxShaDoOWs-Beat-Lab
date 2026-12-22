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


def read_midi(path):
    """-> (ppq, [track: (name, tempo bpm, markers, [(start tick, end tick, channel, note)])]) - a small strict reader."""
    b = open(path, "rb").read()
    assert b[:4] == b"MThd"
    _n, fmt, ntr, ppq = struct.unpack(">IHHH", b[4:14])
    i, out = 14, []
    for _ in range(ntr):
        assert b[i:i + 4] == b"MTrk"
        end = i + 8 + struct.unpack(">I", b[i + 4:i + 8])[0]
        j, t, on, notes, name, bpm, marks = i + 8, 0, {}, [], "", None, []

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
            if st & 0xF0 == 0x90:
                assert (st, m) not in on, "the same key struck while it is still down"
                on[(st, m)] = t
            else:
                notes.append((on.pop((st | 0x10, m)), t, st & 15, m))
        assert not on, "a note never ends"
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
