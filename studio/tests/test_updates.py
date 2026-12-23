"""22 Dec: the update notice (GitHub once a day) and the translated team notes."""
import io
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.request

import _setup  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "app"))
import studio_app as A  # noqa: E402


class UpdateNotice(unittest.TestCase):
    def setUp(self):
        self.old = A.UPDATE_FILE
        A.UPDATE_FILE = os.path.join(tempfile.mkdtemp(), "update.json")

    def tearDown(self):
        A.UPDATE_FILE = self.old

    def fake(self, tag, url=None):
        body = json.dumps({"tag_name": tag, "html_url": url or "https://github.com/%s/releases/tag/%s" % (A.REPO, tag)}).encode()

        class R(io.BytesIO):
            def __enter__(s): return s
            def __exit__(s, *a): return False
        return lambda rq, timeout=None: R(body)

    def test_newer_shows_later_hides_off_stops(self):
        u, old = A.Updates(), urllib.request.urlopen
        urllib.request.urlopen = self.fake("v9.0")
        try:
            u.check_now()
        finally:
            urllib.request.urlopen = old
        self.assertTrue(u.state()["available"])
        self.assertTrue(A.Updates().state()["available"], "remembered")
        u.set({"later": True})
        self.assertFalse(u.state()["available"])
        u.info["latest"] = "9.1"
        self.assertTrue(u.state()["available"])
        u.set({"on": False})
        self.assertFalse(u.state()["available"])

    def test_same_version_and_strange_answers(self):
        u = A.Updates()
        u.info = {"latest": A.VERSION}
        self.assertFalse(u.state()["available"])
        old = urllib.request.urlopen
        urllib.request.urlopen = self.fake("v9.0", "https://evil.example/x")
        try:
            with self.assertRaises(ValueError):
                u.check_now()
        finally:
            urllib.request.urlopen = old

    def test_window_has_banner_and_switch(self):
        ui = os.path.join(os.path.dirname(HERE), "app", "ui")
        html = open(os.path.join(ui, "index.html"), encoding="utf-8").read()
        js = open(os.path.join(ui, "i18n.js"), encoding="utf-8").read()
        for k in ('id="upd"', 'id="upd-get"', 'id="upd-later"', 'id="set-updates"'):
            self.assertIn(k, html)
        for k in ("Update available", "See what's new", "Tell me when there's an update (checks GitHub once a day)"):
            self.assertIn('"%s":' % k, js)
        self.assertNotIn("The only thing you ever paste is a YouTube link", html)


class TeamNotesTranslated(unittest.TestCase):
    def test_every_pattern_has_14_translations_with_the_same_slots(self):
        js = open(os.path.join(os.path.dirname(HERE), "app", "ui", "i18n.js"), encoding="utf-8").read()
        keys = re.findall(r'new RegExp\(".*?"\), ("(?:[^"\\]|\\.)*")\]', js)
        self.assertGreaterEqual(len(keys), 25)
        for k in keys:
            k = json.loads(k)
            row = re.search(r'\n  %s: (\[.*\]),\n' % re.escape(json.dumps(k, ensure_ascii=False)), js)
            self.assertIsNotNone(row, k)
            vals = json.loads(row.group(1))
            self.assertEqual(len(vals), 14, k)
            for v in vals:
                self.assertEqual(set(re.findall(r"\{\d\}", v)), set(re.findall(r"\{\d\}", k)), (k, v))


class RapPad(unittest.TestCase):
    """22 Dec: the rap writing pad saves next to the beats (Lyrics/<beat>.json) and gives the sections in felt bars."""

    def test_save_and_load(self):
        import types
        tmp = tempfile.mkdtemp()
        old_p, old_s = A._paths, A.STATE.get("S")
        A._paths = lambda: types.SimpleNamespace(BEATS_DIR=tmp)
        B = types.SimpleNamespace(bpm=140.0, felt=70.0, bar_s=240 / 140, sections=[("intro", 0, 8), ("verse1", 8, 32), ("hook1", 40, 16)])
        A.STATE["S"] = types.SimpleNamespace(_load_project=lambda n: {"S": B})
        try:
            self.assertFalse(A.lyrics_get("x.wav")["ok"])
            self.assertTrue(A.lyrics_save("Trap_140BPM.mp3", {"1": "line one\nline two", "2": "  "})["ok"])
            r = A.lyrics_get("Trap_140BPM.mp3")
            self.assertEqual(r["parts"], {"1": "line one\nline two"}, "empty boxes aren't kept")
            self.assertEqual([x[3] for x in r["sections"]], [4, 16, 8], "bars as a rapper counts them (half-time)")
            self.assertEqual(r["bpm"], 70)
            self.assertTrue(os.path.isfile(os.path.join(tmp, "Lyrics", "Trap_140BPM.json")))
        finally:
            A._paths, A.STATE["S"] = old_p, old_s


class BuilderClicks(unittest.TestCase):
    """22 Dec: the Change panel's 'how much' chips reused data-bm - their click handler replaced the Mood chips' one,
    so moods stopped registering. Every data-* attribute the Create panel wires is wired once."""
    def test_each_click_attribute_wired_once(self):
        js = open(os.path.join(os.path.dirname(HERE), "app", "ui", "builder.js"), encoding="utf-8").read()
        wired = re.findall(r'querySelectorAll\("\[(data-[\w-]+)\]"\)', js)
        self.assertEqual(sorted(set(x for x in wired if wired.count(x) > 1)), [])


class LikeASongIgnoresMixer(unittest.TestCase):
    """22 Dec: a beat like a song is made with the genre's defaults - the song decides, not his Mixer."""
    def test_like_passes_empty_prefs(self):
        src = open(os.path.join(os.path.dirname(HERE), "studio_parts", "07_beats.py"), encoding="utf-8").read()
        self.assertIn('pf_ = _comp.like_prefs() if like else _comp.user_prefs(g)', src)
        import composer as C_
        self.assertEqual(C_.like_prefs(), {})                                 # nothing of the Mixer - only what the sentence itself leaves out
        self.assertIn('**({"prefs": _comp.like_prefs()} if like else {})', src)
        self.assertIn("like=like_", src)


class SpeedPlan(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "make it fast ... depends on each user's PC ... some PCs already under heavy load")."""
    def setUp(self):
        import speed
        self.sp = speed
        self._mem, self._busy, self._cores, self._gt = speed._mem_gb, speed.cpu_busy, os.cpu_count, speed.gpu_temp
        speed.gpu_temp = lambda: 55.0

    def tearDown(self):
        self.sp._mem_gb, self.sp.cpu_busy, self.sp.gpu_temp = self._mem, self._busy, self._gt
        os.cpu_count = self._cores

    def fake(self, cores, free, busy):
        os.cpu_count = lambda: cores
        self.sp._mem_gb = lambda: (32.0, free)
        self.sp.cpu_busy = lambda s=0.4: busy

    def test_strong_idle_pc_runs_side_by_side(self):
        self.fake(24, 20.0, 0.1)
        p = self.sp.plan("balanced")
        self.assertEqual((p["workers"], p["prefetch"], p["why"]), (2, True, ""))

    def test_busy_pc_backs_off(self):
        self.fake(24, 20.0, 0.85)
        p = self.sp.plan("best")
        self.assertEqual((p["workers"], p["prefetch"]), (1, False))
        self.assertIn("busy", p["why"])

    def test_small_or_low_memory_pc_stays_one_at_a_time(self):
        self.fake(4, 20.0, 0.1)
        self.assertEqual(self.sp.plan("balanced")["workers"], 1)
        self.fake(16, 2.0, 0.1)
        self.assertEqual(self.sp.plan("balanced")["workers"], 1)

    def test_hot_gpu_backs_off_and_cools(self):
        self.fake(24, 20.0, 0.1)
        self.sp.gpu_temp = lambda: 84.0
        p = self.sp.plan("best")
        self.assertEqual((p["workers"], p["prefetch"]), (1, False))
        self.assertIn("hot", p["why"])
        temps = iter([84.0, 79.0, 74.0])
        self.sp.gpu_temp = lambda: next(temps)
        slept = []
        old_sleep = self.sp.time.sleep
        self.sp.time.sleep = lambda s: slept.append(s)
        try:
            self.sp.cool_down(45.0)
        finally:
            self.sp.time.sleep = old_sleep
        self.assertEqual(len(slept), 2)                      # waited until under 75 C

    def test_light_never_doubles_up(self):
        self.fake(32, 60.0, 0.0)
        p = self.sp.plan("light")
        self.assertEqual((p["workers"], p["prefetch"], p["why"]), (1, False, ""))

    def test_real_counters_read(self):
        self.sp._mem_gb, self.sp.cpu_busy = self._mem, self._busy
        p = self.sp.plan("balanced")                       # on this machine: never raises, sane numbers
        self.assertIn(p["workers"], (1, 2))


class SpeedSameSound(unittest.TestCase):
    def test_resample_cache_gives_identical_notes(self):
        import numpy as np, instruments as I
        inst = I.Instrument.__new__(I.Instrument)
        inst.name, inst.kind, inst.release, inst.gain_db = "t", "decay", 0.2, 0.0
        x = (np.random.RandomState(1).randn(44100 * 2, 2) * 0.1).astype(np.float32)
        inst.zones = [{"file": "f.wav", "midi": 60, "dyn": 0.6}]
        inst._load = lambda p: x
        import random
        a = inst.render(62.0, 0.7, 0.5, random.Random(1))
        b = inst.render(62.0, 0.7, 0.5, random.Random(1))        # second time: from the cache
        self.assertTrue(np.array_equal(a, b))
        I._RS_CACHE.clear()
        c = inst.render(62.0, 0.7, 0.5, random.Random(1))
        self.assertTrue(np.array_equal(a, c))

    def test_mastering_reads_level_in_the_same_pass(self):
        src = open(os.path.join(os.path.dirname(HERE), "studio_parts", "06_mastering.py"), encoding="utf-8").read()
        self.assertIn("asplit=2[o][m];[m]ebur128=peak=true", src)
        self.assertIn("got, tp = _limit(gain)", src)


class QuietHatsAreHisChoice(unittest.TestCase):
    """22 Dec: the darker top of composed beats comes from the quiet soft hats he asked for - noted, never a fault."""
    def test_dark_top_not_a_fault_for_composed(self):
        import critic as C
        bp = {"bass": 0.62, "high": 0.009, "width": 0.25, "punch_db": 9.0}
        tg = {"bass": 0.6, "high": 0.05, "width": 0.25, "punch_db": 9.0, "genre_refs": True}
        old = C._STATE.get("composed")
        try:
            C._STATE["composed"] = True
            notes, big = C._mix_notes(bp, tg, "the drill references")
            self.assertTrue(any("your choice" in n for n in notes))
            self.assertEqual(big, [])
            C._STATE["composed"] = False
            self.assertTrue(C._mix_notes(bp, tg, "x")[1])
        finally:
            C._STATE["composed"] = old
