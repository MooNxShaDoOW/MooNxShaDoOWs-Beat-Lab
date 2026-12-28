"""24 Dec: the finished mix is brought back to the low end the beat aims at, by the bass alone (06_mastering._bass_back)."""
import os
import tempfile
import unittest

import _setup  # noqa: F401
import numpy as np
import studio_mcp as M


class BassBack(unittest.TestCase):
    def run_it(self, share, want):
        sr, t = 44100, np.arange(44100) / 44100
        low, top = np.sin(2 * np.pi * 55 * t), np.sin(2 * np.pi * 900 * t)
        a = float(np.sqrt(share / (1 - share)))
        files = {"bass": np.stack([a * low] * 2, 1).astype("float32")}
        state = {"y": files["bass"][:, 0] + top}

        class SF:
            @staticmethod
            def read(p, **k):
                return files["bass"], sr

            @staticmethod
            def write(p, y, s, **k):
                files[os.path.basename(p)] = y

        def mix(inputs):
            state["y"] = files[os.path.basename(inputs[1])][:, 0] + top

        def prof(*a_):
            X = np.abs(np.fft.rfft(state["y"])) ** 2
            return {"bass": X[20:120].sum() / X.sum()}
        keep = M.sf, M._tc.mix_share
        M.sf, M._tc.mix_share = SF, lambda path, what, ffmpeg: prof(path, ffmpeg)[what]
        M._STAGE.pop("bass_back", None)
        try:
            with tempfile.TemporaryDirectory() as d:
                M._bass_back(["drums", "bass", "melody"], mix, "mix", d, want)
        finally:
            M.sf, M._tc.mix_share = keep
        return M._STAGE.get("bass_back")

    def test_it_comes_back_from_both_sides(self):
        for share, want in ((.86, .78), (.45, .55), (.62, .70)):
            r = self.run_it(share, want)
            self.assertLess(abs(r["after"] - want), .025, r)

    def test_near_enough_is_left_alone_and_never_more_than_3_db(self):
        self.assertIsNone(self.run_it(.70, .71))
        self.assertLessEqual(abs(self.run_it(.30, .80)["db"]), 3.0)

    def test_no_beat_aims_at_an_odd_record_for_its_low_end(self):
        import aims
        for g in ("phonk", "trap", "pop"):
            v = [x["profile"]["bass"] for x in aims.refs(g)]
            for s in range(30):
                b = aims.pick(g, s)["bass"]
                self.assertTrue(np.percentile(v, 22) - 1e-3 <= b <= np.percentile(v, 88) + 1e-3, (g, b))

    def test_a_pop_song_keeps_its_choruses(self):
        import composer as C
        for s in range(8):
            S = C.compose("pop", None, None, s * 17 + 3, "", None, 210.0, None, prefs={}, recent=[], hooks_pick=2)
            h = [x[2] * S.bar_s for x in S.sections if x[0].startswith("hook")]
            self.assertEqual(len(h), 2)                                       # his rule: 2 or 3, the studio draws it once
            self.assertGreater(sum(h) / S.duration, .2, S.sections)
            self.assertNotEqual(S.form, "three-verse")


if __name__ == "__main__":
    unittest.main()
