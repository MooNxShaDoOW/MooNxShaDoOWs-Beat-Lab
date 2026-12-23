"""23 Dec: the old limiter flattened the hooks (7 dB of lift became 1) and the drums. Runs the real ffmpeg on a small synthetic beat."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

import numpy as np

import _setup  # noqa: F401
import maker_808  # noqa: F401  (loads scipy before the studio puts a stand-in torch in place)
from scipy.io import wavfile
import composer as C

try:
    import studio_mcp as S
    OK = bool(shutil.which("ffmpeg"))
except Exception:
    OK = False


def beat(sr=44100, secs=48):
    """Verse (0-16, 32-48 s) 5 dB under the hook (16-32 s): a long 808, sharp drum hits, soft hats."""
    t = np.arange(sr * secs) / sr
    r = np.random.default_rng(1)
    hit = lambda every, dec: np.exp(-(t % every) / dec)
    x = 0.30 * np.sin(2 * np.pi * 48 * t) * hit(2.0, 1.2) + 0.55 * r.standard_normal(len(t)) * hit(0.5, 0.006) + 0.10 * np.sin(2 * np.pi * 440 * t)
    x *= np.where((t >= 16) & (t < 32), 1.0, 10 ** (-5 / 20))
    return np.repeat(x[:, None], 2, 1).astype(np.float32) * 0.6


@unittest.skipUnless(OK, "needs ffmpeg")
class PunchyMaster(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)
        self.src = os.path.join(self.d, "in.wav")
        wavfile.write(self.src, 44100, beat())
        self.addCleanup(S._ADAPT.clear)

    def master(self, punchy):
        out = os.path.join(self.d, f"{punchy}.mp3")
        S._ADAPT.clear()
        S._ADAPT.update(composed=True, punchy_master=punchy, genre="trap")
        with mock.patch.multiple(S, FFMPEG="ffmpeg"):
            S._two_pass_master("[0:a]volume=1,loudnorm=I=-10:TP=-1:LRA=7,alimiter=limit=0.86:level=false[out]", [self.src], out, [], self.d)
            lu, tp = S._lufs_tp(out)
            x = S._tc._decode_stereo(out, "ffmpeg").mean(1)
        db = lambda a, b: 10 * np.log10((x[a * 44100:b * 44100] ** 2).mean())
        return lu, tp, db(17, 31) - db(2, 15)

    def test_lift_level_and_safe_peaks(self):
        old, new = self.master(False), self.master(True)
        self.assertLessEqual(new[1], S.SAFE_TP_MAX + 0.05)
        self.assertGreater(new[2], old[2] + 0.5)               # the hook stays above the verse
        self.assertGreater(new[2], 3.0)
        self.assertAlmostEqual(new[0], S._punchy_target("trap"), delta=0.6)

    def test_falls_back(self):
        with mock.patch.object(S, "_punchy_master", side_effect=RuntimeError("old ffmpeg")):
            lu, _, _ = self.master(True)
        self.assertGreater(lu, -16)

    def test_targets(self):
        for g in C.GENRES:
            self.assertTrue(-13.4 <= S._punchy_target(g) <= -12.4)


if __name__ == "__main__":
    unittest.main()
