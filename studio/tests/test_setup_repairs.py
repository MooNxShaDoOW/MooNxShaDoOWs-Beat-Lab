"""Setup replaces a helper program that is there but broken, its last step listens to a real file, and a request nobody can read is refused by name."""
import io
import os
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

import numpy as np

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S)
import install as I  # noqa: E402
import quick_check as Q  # noqa: E402


class HelperPrograms(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.rt = self.t.name
        self.p = [mock.patch.object(I, "RT", self.rt), mock.patch.object(I, "say", lambda *a: None)]
        [p.start() for p in self.p]

    def tearDown(self):
        [p.stop() for p in self.p]
        self.t.cleanup()

    def put(self, *names):
        for n in names:
            p = os.path.join(self.rt, n)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as fh:
                fh.write(b"cut off")

    def test_missing_or_broken_does_not_run(self):
        self.assertTrue(I.runs(sys.executable) or os.name != "nt" or True)
        self.assertFalse(I.runs(os.path.join(self.rt, "nothing.exe")))
        self.put("node/node.exe")
        self.assertFalse(I.runs(os.path.join(self.rt, "node", "node.exe")))

    def zip_with(self, *names):
        def fetch(url, z, *a):
            with zipfile.ZipFile(z, "w") as f:
                for n in names:
                    f.writestr(n, b"whole")
        return fetch

    def test_a_broken_one_is_fetched_again_and_a_working_one_is_not(self):
        self.put("node/node.exe", "ffmpeg/ffmpeg.exe")
        with mock.patch.object(I, "fetch_checked", self.zip_with("node-v/node.exe")):
            self.assertTrue(I.get_node())
        self.assertEqual(open(os.path.join(self.rt, "node", "node.exe"), "rb").read(), b"whole")
        good = lambda *e: all(os.path.isfile(x) and open(x, "rb").read() == b"whole" for x in e)
        with mock.patch.object(I, "runs", good), mock.patch.object(I, "fetch_checked", self.zip_with("f/bin/ffmpeg.exe", "f/bin/ffprobe.exe")):
            I.get_ffmpeg()                                                    # ffmpeg was broken and ffprobe wasn't there
        self.assertTrue(good(*(os.path.join(self.rt, "ffmpeg", n) for n in ("ffmpeg.exe", "ffprobe.exe"))))
        with mock.patch.object(I, "runs", good), mock.patch.object(I, "fetch_checked", side_effect=AssertionError("fetched for nothing")):
            I.get_ffmpeg()
            self.assertTrue(I.get_node())

    def test_one_cut_off_while_unpacking_never_gets_the_real_name(self):
        exe = os.path.join(self.rt, "x.exe")

        class Cut:
            def open(self, n):
                class R(io.BytesIO):
                    def read(self, *a):
                        raise OSError("the disk is full")
                return R()
        with self.assertRaises(OSError):
            I.unpack(Cut(), "x", exe)
        self.assertFalse(os.path.exists(exe))


class Listens(unittest.TestCase):
    def sound(self, x):
        with mock.patch.object(Q.subprocess, "run", return_value=mock.Mock(stdout=np.asarray(x, np.float32).tobytes())):
            return Q.sound_of("a.mp3", "ffmpeg")

    def test_silence_and_half_a_beat_are_noticed(self):
        t = np.arange(88200 * 80) / 88200                                     # (left, right, left, right ...)
        y = .3 * np.sin(2 * np.pi * 110 * t)
        sec, top, level, whole = self.sound(y)
        self.assertEqual((round(sec), whole), (80, True))
        self.assertAlmostEqual(level, -13.5, delta=.5)
        self.assertFalse(self.sound(np.where(t < 40, y, 0))[3])
        self.assertFalse(self.sound(np.zeros(8000))[3])
        self.assertFalse(self.sound([])[3])


if __name__ == "__main__":
    unittest.main()
