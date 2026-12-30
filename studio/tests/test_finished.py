"""Only finished beats get into the beats folder: never half an MP3, never a stopped one - and a finished one is never lost."""
import os
import shutil
import tempfile
import time
import types
import unittest
from unittest import mock

import numpy as np
import _setup  # noqa: F401
from _setup import studio
from test_team_room import AV


class _Killed(BaseException):
    """The program is gone in the middle."""


class OnlyFinished(unittest.TestCase):
    def setUp(self):
        self.S = studio()
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.beats, self.tmp = os.path.join(t.name, "beats"), os.path.join(t.name, "temp")
        os.makedirs(self.beats), os.makedirs(self.tmp)
        self.set(self.S, "BEATS_DIR", self.beats), self.set(tempfile, "tempdir", self.tmp)

    def set(self, thing, name, v):
        m = mock.patch.object(thing, name, v)
        m.start(), self.addCleanup(m.stop)

    def files(self):
        return sorted(os.path.relpath(os.path.join(r, f), self.beats).replace("\\", "/") for r, _d, fs in os.walk(self.beats) for f in fs)

    def beat(self, judge, master=None, stems=True):
        S, z = self.S, np.zeros((100, 2), dtype=np.float32)

        def mastered(raw, mp3, *a, **k):
            with open(mp3, "wb") as fh:
                fh.write(b"the whole beat")

        def kept(st, mp3, out_dir=""):
            os.makedirs(out_dir or S._stems_for(mp3))
            with open(os.path.join(out_dir or S._stems_for(mp3), "drums.mp3"), "wb") as fh:
                fh.write(b"drums")
        for k, v in {"_cr": None, "_slib": lambda: None, "_example_anchors": lambda: {}, "_speed_plan": lambda: {"workers": 1},
                     "stem_and_master": master or mastered, "_tone_fix": lambda *a, **k: None, "_rp": None, "_genre_profile": lambda g: {},
                     "_ins": types.SimpleNamespace(available=lambda *a: AV), "KEEP_STEMS": stems, "_export_beat_stems": kept, "_check": lambda p, s="": {"duration": 150.0},
                     "_evaluate": judge, "_specialists": lambda *a, **k: {}, "_write_report": lambda *a, **k: None, "_word_copy": lambda p: "",
                     "_critique_line": lambda ev: "", "_save_project": lambda *a, **k: None}.items():
            self.set(S, k, v)
        self.set(S._tc, "short_line", lambda c: "")
        self.set(S._comp, "render", lambda *a, **k: {"mix": z, "drums": z, "bass": z, "melody": z, "used": {}})
        self.set(S._comp, "remember", lambda *a: None)
        return S._composed_beat_run("trap", "trap", None, "", None, 150.0, n_aud=1)

    def test_a_beat_arrives_when_it_is_finished(self):
        seen = []

        def judge(mp3, *a, **k):
            seen.append((self.files(), os.path.isfile(mp3), os.path.basename(mp3)))
            return {}
        r = self.beat(judge)
        self.assertEqual(seen, [([], True, os.path.basename(r["file"]))])      # listened to under its own name, but not in the folder yet
        name = os.path.splitext(os.path.basename(r["file"]))[0]
        self.assertEqual(self.files(), sorted([f"{name}.mp3", f"stems/{name}/drums.mp3"]))
        self.assertEqual(os.path.dirname(r["file"]), self.beats)
        self.assertIn(f"file: {r['file']}", r["text"])
        with open(r["file"], "rb") as fh:
            self.assertEqual(fh.read(), b"the whole beat")
        self.assertEqual([n for n in os.listdir(self.tmp) if n.startswith("composed_")], [])

    def test_a_stopped_beat_leaves_nothing(self):
        def judge(*a, **k):
            raise self.S._Cancelled()
        with self.assertRaises(self.S._Cancelled):
            self.beat(judge)
        self.assertEqual(self.files(), [])

    def test_closed_in_the_middle_leaves_nothing_in_the_beats_folder(self):
        def half(raw, mp3, *a, **k):
            with open(mp3, "wb") as fh:
                fh.write(b"half")
            raise _Killed()

        def judge(*a, **k):
            raise _Killed()
        with self.assertRaises(_Killed):
            self.beat(lambda *a, **k: {}, master=half)
        with self.assertRaises(_Killed):
            self.beat(judge)
        self.assertEqual(self.files(), [])

    def test_a_beat_whose_judging_fails_is_kept(self):
        def judge(*a, **k):
            raise RuntimeError("the ears are gone")
        with self.assertRaises(RuntimeError):
            self.beat(judge)
        self.assertEqual(len(self.files()), 2)

    def test_the_last_step_is_all_or_nothing(self):
        made = os.path.join(self.tmp, "x.mp3")
        with open(made, "wb") as fh:
            fh.write(b"new")
        to = os.path.join(self.beats, "Trap_140BPM_Dm.mp3")

        def half(a, b):
            with open(b, "wb") as fh:
                fh.write(b"n")
            raise OSError(28, "No space left on device")
        with mock.patch.object(shutil, "copyfile", half), self.assertRaises(OSError):
            self.S._deliver(made, to)
        self.assertEqual(self.files(), [])
        with open(to, "wb") as fh:
            fh.write(b"the user's")
        got = self.S._deliver(made, to)                                        # a name taken meanwhile: nothing is overwritten
        self.assertNotEqual(got, to)
        self.assertRegex(os.path.basename(got), r"^Trap_140BPM_Dm_\d{6}\.mp3$")
        self.assertEqual(len({self.S._deliver(made, to) for _ in range(3)} | {got}), 4)
        with open(to, "rb") as fh:
            self.assertEqual(fh.read(), b"the user's")

    def test_left_work_is_cleaned_and_nothing_else(self):
        now, S = time.time(), self.S
        for n, h in (("composed_old", 7), ("composed_now", 1), ("split_old", 2), ("split_now", .5), ("vprobe_old", 9), ("my_song", 99)):
            d = os.path.join(self.tmp, n)
            os.makedirs(d)
            os.utime(d, (now - h * 3600,) * 2)
        for n, h in (("a.mp3.1.beatlab-part", 7), ("b.mp3.1.beatlab-part", 1), ("user.mp3", 99), ("user.mp3.part", 99), ("composed_by_me.mp3", 99)):
            f = os.path.join(self.beats, n)
            with open(f, "wb") as fh:
                fh.write(b"12345")
            os.utime(f, (now - h * 3600,) * 2)
        self.assertEqual(S._drop_left_work(now - 3600), 5)
        self.assertEqual(S._drop_left_work(now), 0)                            # a quick job in another window: what is half an hour old may be a mix being made
        self.assertEqual(sorted(os.listdir(self.tmp)), ["composed_now", "my_song", "split_now"])
        self.assertEqual(self.files(), sorted(["b.mp3.1.beatlab-part", "user.mp3", "user.mp3.part", "composed_by_me.mp3"]))


if __name__ == "__main__":
    unittest.main()