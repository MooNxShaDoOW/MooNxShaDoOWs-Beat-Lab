"""Taking a song apart: Stop works while the separator runs, and a PC without a card gets fair time limits and true words."""
import os
import subprocess
import sys
import tempfile
import time
import threading
import unittest
from unittest import mock

import numpy as np

import _setup

S = _setup.studio()
WAITS = "import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); print('on', flush=True); time.sleep(60)"


class Stop(unittest.TestCase):
    def job(self, work):
        """work() as a studio job; Stop is pressed after a second. (how it ended, seconds)"""
        end, before = [], S._JOB["id"]

        def run():
            S._CUR_JOB.id = S._JOB["id"]
            try:
                end.append(work())
            except BaseException as e:
                end.append(type(e).__name__)
        S._JOB["id"] = before + 1
        try:
            t, t0 = threading.Thread(target=run, daemon=True), time.time()
            t.start()
            time.sleep(1.0)
            S._JOB["id"] += 1
            t.join(20)
            return (end or ["still running"])[0], time.time() - t0
        finally:
            S._JOB["id"] = before

    def test_both_separators(self):
        real, seen = subprocess.Popen, []

        def popen(cmd, *a, **k):
            if cmd[0] == "taskkill":
                return real(cmd, *a, **k)
            p = real([sys.executable, "-c", WAITS], *a, **k)
            seen.append(p)
            return p
        for work in (lambda: S._run_demucs("htdemucs", "cpu", "x", "y"), lambda: S._sep_call(["--stems", "x", "y"], 240)):
            with mock.patch.object(S.subprocess, "Popen", popen):
                how, sec = self.job(work)
            self.assertEqual("_Cancelled", how)
            self.assertLess(sec, 12)
            self.assertIsNotNone(seen[-1].poll(), "the helper program must be gone too")

    def test_other_programs_are_not_cut(self):
        """Writing a finished beat goes on after Stop: only the long separators look for it."""
        how, _ = self.job(lambda: S.subprocess.run([sys.executable, "-c", "import time; time.sleep(2); print('done')"], capture_output=True, text=True).stdout.strip())
        self.assertEqual("done", how)

    def test_long_output_and_input_arrive_whole(self):
        r = S.subprocess.run([sys.executable, "-c", "import sys, time; d = sys.stdin.read(); time.sleep(1.5); print(d * 3, end='')"], input="ab" * 90000,
                             capture_output=True, text=True, stop=lambda: None)
        self.assertEqual("ab" * 270000, r.stdout)

    def test_the_time_limit_still_holds(self):
        t0 = time.time()
        with self.assertRaises(subprocess.TimeoutExpired):
            S.subprocess.run([sys.executable, "-c", WAITS], capture_output=True, text=True, timeout=2, stop=lambda: None)
        self.assertLess(time.time() - t0, 15)


class Sound:
    """Stands in for soundfile: what was written can be read again."""
    def __init__(self):
        self.of = {}

    def write(self, path, y, sr, **_):
        self.of[path] = (np.asarray(y, np.float32), sr)
        open(path, "wb").close()

    def read(self, path, **_):
        return self.of[path if path in self.of else path[:-4] + "_new.wav"]   # (written under another name first, then renamed)


class NoCard(unittest.TestCase):
    def split(self, card):
        asked, said = [], []

        def demucs(model, device, out, path):
            asked.append(device)
            if device == "cuda":
                raise RuntimeError("no kernel image")
            d = os.path.join(out, "htdemucs", "song")
            os.makedirs(d)
            for k in ("vocals", "drums", "bass", "other"):
                open(os.path.join(d, k + ".wav"), "wb").close()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(S._gfx, "has_card", lambda: card), mock.patch.object(S, "_run_demucs", demucs), \
                mock.patch.object(S, "_sep_on", lambda: False), mock.patch.object(S, "_warn", said.append):
            self.assertIn("harmony_all", S._split_6stems_or_4stems(os.path.join(d, "song.mp3"), d))
        return asked, said

    def test_only_the_processor_is_asked_and_nothing_untrue_said(self):
        self.assertEqual((["cpu"], []), self.split(False))

    def test_with_a_card_as_before(self):
        asked, said = self.split(True)
        self.assertEqual(["cuda", "cpu"], asked)
        self.assertIn("GPU busy", said[0])

    def test_the_slow_separator_needs_a_card(self):
        """On the processor it takes hours; the simpler one takes minutes and the vocal still gets its cleanup."""
        sr, t = 44100, np.arange(44100 * 6) / 44100
        voice = (0.4 * np.sin(2 * np.pi * 220 * t) * (t % 2 < 1)).astype(np.float32)            # sings one second, rests one
        band = (0.3 * np.sin(2 * np.pi * 523 * t)).astype(np.float32)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(S, "SEP_PY", __file__), mock.patch.object(S, "_addon_run", side_effect=AssertionError("asked")), \
                mock.patch.object(S, "_sep_cfg", lambda: {"use": True, "stems": "x", "vocals": ["y"], "dereverb": "z"}), mock.patch.object(S._gfx, "has_card", lambda: False), mock.patch.object(S, "sf", Sound()):
            self.assertFalse(S._sep_on())
            self.assertFalse(S._dereverb_melody(os.path.join(d, "x.wav")))
            stems = {"vocals": voice + 0.1 * band, "drums": 0 * band, "bass": 0 * band, "harmony_all": band}
            for k, y in stems.items():
                S.sf.write(os.path.join(d, k + ".wav"), np.stack([y, y], 1), sr, subtype="FLOAT")
            orig = {k: os.path.join(d, k + ".wav") for k in stems}
            got = S._clean_vocals("song", orig)
            self.assertLess(got["vocals_report"]["after_db"], got["vocals_report"]["before_db"] - 3)
            self.assertTrue(os.path.exists(orig["vocals"]), "the separated vocal itself stays")
        with mock.patch.object(S, "SEP_PY", __file__), mock.patch.object(S, "_sep_cfg", lambda: {"use": True, "stems": "x"}), mock.patch.object(S._gfx, "has_card", lambda: True):
            self.assertTrue(S._sep_on())


    def test_the_page_says_it_only_where_a_song_is_taken_apart(self):
        with open(os.path.join(_setup.STUDIO, "app", "ui", "builder.js"), encoding="utf-8") as fh:
            line = next(x for x in fh if "CAT.card === false" in x)
        self.assertIn('["like", "remix", "swap"].includes(B.action)', line)
        self.assertIn("about 5 to 20 minutes", line)
        self.assertIn("about 5 to 20 minutes", S._gfx.NO_CARD)            # Setup and the README say the same


class Weight(unittest.TestCase):
    """A remix has the low end and the level of a real backing."""
    def test_a_bass_guitar_in_a_remix_gets_its_low_end(self):
        code = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "composer.py"), encoding="utf-8").read()
        part = code[code.index("a clean sine SUB under"):]
        self.assertNotIn('if not getattr(S, "remix"', part[:part.index("if STOP:")])

    def test_the_new_music_is_as_loud_as_the_songs_own(self):
        import remix_composer as R
        x = np.ones(1000) * 0.1
        self.assertAlmostEqual(R.as_loud_as([x], [x * 2]), 2.0, places=3)
        self.assertAlmostEqual(R.as_loud_as([x, x], [x, x]), 1.0, places=3)
        self.assertAlmostEqual(R.as_loud_as([x], [x], x * 2), 2.0, places=3)   # a thin old backing under a loud voice
        self.assertLessEqual(R.as_loud_as([x * 0], [x]), 3.5)             # near silence is not blown up
        self.assertGreaterEqual(R.as_loud_as([x], [x * 0]), 0.7)

    def test_the_bass_comes_up_to_the_records(self):
        import remix_composer as R
        t = np.arange(44100 * 12) / 44100
        two = lambda x: np.repeat(x[:, None], 2, 1).astype(np.float32)
        out = {"drums": two(.05 * np.sin(2 * np.pi * 900 * t)), "bass": two(.05 * np.sin(2 * np.pi * 55 * t)), "melody": two(.1 * np.sin(2 * np.pi * 440 * t))}
        with mock.patch.object(R.C, "ref_targets", lambda g: {"bass": .58}):
            up = R.bass_up(out, "boom bap")
            self.assertGreater(up, 2.0)
            self.assertLessEqual(up, 3.4)
            self.assertEqual(R.bass_up({**out, "bass": out["bass"] * 5}, "boom bap"), 1.0)   # enough of it: left alone
            self.assertEqual(R.bass_up({**out, "bass": out["bass"] * 0}, "boom bap"), 1.0)

    def test_a_remix_carries_its_title_and_maker(self):
        seen = []
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "a.mp3")
            open(f, "wb").close()

            def run(cmd, **k):
                seen.extend(cmd)
                open(cmd[-1], "wb").write(b"named")
            with mock.patch.object(S.subprocess, "run", run), mock.patch.dict(S._sp.CFG, {"artist": "Someone"}):
                S._name_remix(f, "My song", "boom bap", "Gm", 95)
            self.assertEqual((open(f, "rb").read(), os.listdir(d)), (b"named", ["a.mp3"]))
        for want in ("title=My song (Boom Bap Remix)", "artist=Someone", "TBPM=95"):
            self.assertIn(want, seen)


if __name__ == "__main__":
    unittest.main()