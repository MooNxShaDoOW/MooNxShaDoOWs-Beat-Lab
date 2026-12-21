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
