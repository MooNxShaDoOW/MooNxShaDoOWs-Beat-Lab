"""Small things that only show in a brand-new data folder or after a stop in the middle."""
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import _setup

S = _setup.studio()


class NewFolder(unittest.TestCase):
    def test_the_first_request_can_be_remembered(self):
        with tempfile.TemporaryDirectory() as d:
            code = ("import _setup, os, sys, studio_paths; studio_paths.LOG_DIR = sys.argv[1]; S = _setup.studio(); "
                    "print('there' if os.path.isdir(sys.argv[1]) and S.LOG_DIR == sys.argv[1] else 'missing')")
            r = subprocess.run([sys.executable, "-W", "ignore", "-c", code, os.path.join(d, "new", "logs")], cwd=os.path.dirname(os.path.abspath(__file__)),
                               capture_output=True, text=True)
            self.assertIn("there", r.stdout, r.stderr[-400:])


class SongParts(unittest.TestCase):
    def test_a_stopped_copy_is_never_reused(self):
        with tempfile.TemporaryDirectory() as d:
            song = os.path.join(d, "song.mp3")
            parts = {k: os.path.join(d, k + ".wav") for k in ("vocals", "drums", "bass", "harmony_all")}
            for p in [song, *parts.values()]:
                with open(p, "wb") as fh:
                    fh.write(b"x" * 1000)
            real, n = S.shutil.copyfile, []

            def stops(a, b, **k):
                n.append(b)
                if len(n) == 4:                               # the last part: half of it, then the program is gone
                    with open(b, "wb") as fh:
                        fh.write(b"x" * 500)
                    raise KeyboardInterrupt
                return real(a, b, **k)
            with mock.patch.object(S, "REF_CACHE_DIR", os.path.join(d, "cache")), mock.patch.object(S, "_split_6stems_or_4stems", lambda *_: parts):
                with mock.patch.object(S.shutil, "copyfile", stops), self.assertRaises(KeyboardInterrupt):
                    S._cached_split(song)
                got = S._cached_split(song)
                self.assertEqual({1000}, {os.path.getsize(p) for p in got.values()})


if __name__ == "__main__":
    unittest.main()
