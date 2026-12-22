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
        self.assertIn('pf_ = {} if like else _comp.user_prefs(g)', src)
        self.assertIn('**({"prefs": {}} if like else {})', src)
        self.assertIn("like=like_", src)
