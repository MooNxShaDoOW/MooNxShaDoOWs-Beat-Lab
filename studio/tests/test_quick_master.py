"""The mastering step takes shortcuts only where the sound stays the same, bit for bit."""
import os
import re
import shutil
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import soundfile as sf  # noqa: E402
import trackcheck as TC  # noqa: E402


FFMPEG = shutil.which("ffmpeg") or os.path.join(HERE, "runtime", "ffmpeg", "ffmpeg.exe")


class QuickMaster(unittest.TestCase):
    @unittest.skipUnless(os.path.isfile(FFMPEG), "needs ffmpeg to read the test sounds (not on the GitHub runner)")
    def test_one_number_is_the_number_the_whole_reading_gives(self):
        r = np.random.RandomState(3)
        with tempfile.TemporaryDirectory() as d:
            for k, (sr, sub) in enumerate(((44100, "FLOAT"), (44100, "PCM_16"), (48000, "FLOAT"))):
                t = np.arange(sr * 45) / sr
                y = np.stack([np.sin(2 * np.pi * 55 * t) * .3 + r.randn(len(t)) * .05, np.sin(2 * np.pi * 440 * t) * .2 + r.randn(len(t)) * .05], 1).astype("float32")
                p = os.path.join(d, f"{k}.wav")
                sf.write(p, y, sr, subtype=sub)
                whole = TC.mix_profile(p, FFMPEG)
                for what in ("bass", "width"):
                    self.assertEqual(TC.mix_share(p, what, FFMPEG), whole[what], (sr, sub, what))

    def test_a_mix_is_only_reused_for_the_same_files_and_filters(self):
        t = open(os.path.join(HERE, "studio_parts", "06_mastering.py"), encoding="utf-8").read()
        body = re.search(r"    def mix_\(files, ahead=False\):.*?    mix_\.ahead", t, re.S).group(0)
        self.assertIn("key = (fc_mix, *((p, os.stat(p).st_size, os.stat(p).st_mtime_ns) for p in files))", body)
        self.assertLess(body.index("subprocess.run"), body.index("kept_[key] = made"))       # a mix that failed is never kept


if __name__ == "__main__":
    unittest.main()
