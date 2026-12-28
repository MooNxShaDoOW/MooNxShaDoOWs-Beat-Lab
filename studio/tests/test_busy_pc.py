"""23 Dec: three beats made while a game was running - each waited 3 minutes for the second ear, and a piano that only answers
the lead now and then was called missing."""
import subprocess
import types
import unittest
from unittest import mock

import _setup  # noqa: F401
import maker_808  # noqa: F401  (loads scipy before the studio puts a stand-in torch in place)
import speed

try:
    import studio_mcp as S
except Exception:
    S = None


class GpuTaken(unittest.TestCase):
    def test_reads(self):
        with mock.patch.object(speed.time, "sleep"):
            with mock.patch.object(speed, "gpu_load", return_value=(97.0, 900.0)):
                self.assertIn("busy", speed.gpu_taken())
            with mock.patch.object(speed, "gpu_load", side_effect=[(95.0, 9000.0), (4.0, 9000.0)]):
                self.assertEqual(speed.gpu_taken(), "")      # only the studio's own last step
            with mock.patch.object(speed, "gpu_load", return_value=(None, None)):
                self.assertEqual(speed.gpu_taken(), "")      # AMD: unknown, ask it (the time limit still protects)
        with mock.patch.object(subprocess, "run", return_value=types.SimpleNamespace(stdout="38, 5120\n")):
            self.assertEqual(speed.gpu_load(), (38.0, 5120.0))


@unittest.skipIf(S is None, "studio not importable here")
class SecondEar(unittest.TestCase):
    def setUp(self):
        self.addCleanup(S._AES_REST.update, until=0.0)

    def test_rests_after_a_time_out(self):
        with mock.patch.object(S, "_addon_run", side_effect=subprocess.TimeoutExpired("x", 75)), \
                mock.patch.object(speed, "gpu_taken", return_value=""):
            self.assertEqual(S._aes_wait(), "")
            with self.assertRaises(subprocess.TimeoutExpired):
                S._aes_score(["a.mp3"], 75)
            self.assertIn("too slow", S._aes_wait())

    def run_spec(self, busy, plays, picks, what="piano", strong=None):
        import numpy as np
        segs = [(t * 10.0, np.array([1.0, float(t)])) for t in range(21)]
        cr = types.SimpleNamespace(segment_embs=lambda *a: segs, INSTRUMENTS={what: what}, _STATE={},
                                   instrument_scores=lambda f, **k: {what: 1.0} if int(f[1]) in picks else {})
        ask = mock.Mock(return_value={"b.mp3": {"avg": {"PQ": 7.0, "CE": 5.0, "CU": 6.0}}})
        with mock.patch.multiple(S, _cr=cr, _aes_ready=lambda: True, _aes_votes=lambda: False, _aes_score=ask,
                                 _aes_wait=lambda: busy, _genre_instr_ear=lambda *a: {}, _instr_base=lambda: None):
            S._WARNINGS.clear()
            out = S._specialists("b.mp3", "beat", {"score10": 8}, core=[what], genre="drill", plays=plays, strong=strong)
            return out, ask, list(S._WARNINGS)

    def test_busy_card_skips_it_without_a_warning(self):
        out, ask, warn = self.run_spec("the graphics card is busy (97%, 0.9 GB free)", None, range(21))
        ask.assert_not_called()
        self.assertEqual(warn, [])
        self.assertTrue(any("not asked this time" in x for x in out["lines"]))
        out, ask, _ = self.run_spec("", None, range(21))
        ask.assert_called_once()

    def test_an_answering_piano_is_not_missing(self):
        three = {"piano": [(t * 10.0 + i, 0.5) for t in (4, 12, 17) for i in range(4)]}
        every = {"piano": [(t * 10.0 + i, 0.5) for t in range(21) for i in range(4)]}
        self.assertFalse([f for f in self.run_spec("x", three, {4})[0]["flags"] if f[0] == "instrument"])
        self.assertTrue([f for f in self.run_spec("x", every, {4})[0]["flags"] if f[0] == "instrument"])   # a real one is still heard
        self.assertFalse([f for f in self.run_spec("x", every, {4}, strong={"piano": 1.0})[0]["flags"] if f[0] == "instrument"])   # measured: louder than the rest
        self.assertTrue([f for f in self.run_spec("x", every, {4}, strong={"piano": -16.0})[0]["flags"] if f[0] == "instrument"])   # measured: buried

    def test_a_pad_under_the_rest_is_not_missing(self):
        out = self.run_spec("x", {"synth pad": [(t * 10.0, 9.0) for t in range(21)]}, {4}, "synth pad")[0]
        self.assertFalse([f for f in out["flags"] if f[0] == "instrument"])
        self.assertTrue(any("as a pad should" in x for x in out["lines"]))


if __name__ == "__main__":
    unittest.main()
