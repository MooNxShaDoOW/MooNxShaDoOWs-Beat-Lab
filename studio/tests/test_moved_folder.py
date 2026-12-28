"""The downloader still starts after the studio's folder was moved."""
import os
import tempfile
import unittest
from unittest import mock

import _setup  # noqa: F401
import studio_paths as P


class Moved(unittest.TestCase):
    def test_goes_through_its_own_python(self):
        with tempfile.TemporaryDirectory() as d:
            exe, py = (os.path.join(d, ".venv", "Scripts", x) for x in ("yt-dlp.exe", "python.exe"))
            os.makedirs(os.path.dirname(exe))
            open(py, "wb").close()
            with mock.patch.object(P, "YTDLP", exe):
                self.assertEqual(P.ytdlp_cmd(), [exe])                        # not installed as a package there: the program itself
                os.makedirs(os.path.join(d, ".venv", "Lib", "site-packages", "yt_dlp"))
                self.assertEqual(P.ytdlp_cmd(), [py, "-m", "yt_dlp"])

    def test_nobody_starts_the_small_program_by_itself(self):
        import glob
        for f in glob.glob(os.path.join(P.STUDIO_DIR, "studio_parts", "*.py")):
            with open(f, encoding="utf-8") as fh:
                self.assertNotIn("run([YTDLP,", fh.read(), os.path.basename(f))


if __name__ == "__main__":
    unittest.main()
