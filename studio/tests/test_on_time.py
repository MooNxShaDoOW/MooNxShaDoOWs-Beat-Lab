"""24 Dec: the master's three bands arrive together - the deep part of the kick was 16 ms late, with holes where the bands met."""
import shutil
import subprocess
import unittest

import _setup  # noqa: F401
import numpy as np
import studio_mcp as M

SR = 44100


@unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
class OnTime(unittest.TestCase):
    def play(self, x, aligned):
        fc = M._punchy_chain(0.0, -1.0, (), aligned)
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-filter_complex", fc, "-map", "[o]", "-f", "f32le", "-ac", "2", "-"],
                           input=np.repeat(x.astype(np.float32), 2).tobytes(), capture_output=True, check=True)
        return np.frombuffer(r.stdout, np.float32)[::2]

    def test_no_holes_between_the_bands(self):
        x = np.random.default_rng(1).standard_normal(SR * 5) * .01
        f = np.fft.rfftfreq(SR * 3, 1 / SR)
        P = lambda y: np.abs(np.fft.rfft(y[SR: SR * 4])) ** 2
        new, old, was = P(self.play(x, True)), P(self.play(x, False)), P(x)
        for hz in (90, 120, 150, 4200, 5000, 6000):
            b = (f > hz / 1.06) & (f < hz * 1.06)
            self.assertLess(abs(10 * np.log10(new[b].mean() / was[b].mean())), 1.0, hz)
        b = (f > 113) & (f < 127)
        self.assertLess(10 * np.log10(old[b].mean() / was[b].mean()), -5)      # (older beats re-play with the master they had)


if __name__ == "__main__":
    unittest.main()
