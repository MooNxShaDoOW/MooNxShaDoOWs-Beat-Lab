"""A beat carries its maker's name, the voice tag waits until somebody wants it, and what is fetched is what was tested."""
import calendar
import hashlib
import importlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import types
import unittest
import zipfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
for p in (os.path.join(STUDIO, "app"), STUDIO, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
from _setup import studio  # noqa: E402


def app():
    return importlib.import_module("studio_app")


def fields(args):
    return dict(a.split("=", 1) for a in args if "=" in a)


class Name(unittest.TestCase):
    def test_the_artist_is_the_maker_alone(self):
        S, A = studio(), app()
        with mock.patch.dict(S._sp.CFG, {"artist": "Someone"}):
            t = fields(S._beat_tags("trap", "Dm", 140, "x"))
        self.assertEqual((t["artist"], t["album_artist"], t["encoded_by"]), ("Someone", "Someone", "MooNxShaDoOW's Beat Lab"))
        with mock.patch.dict(A.SETTINGS, {"nickname": "Someone"}), mock.patch.dict(A.STATE, {"S": None}):
            t = fields(A._tags_for("My own file.mp3", "First"))
        self.assertEqual((t["artist"], t["album_artist"], t["album"], t["encoded_by"]), ("Someone", "Someone", "First", "MooNxShaDoOW's Beat Lab"))

    def test_no_name_yet_never_shows_the_windows_account(self):
        S, A = studio(), app()
        with mock.patch.dict(os.environ, {"USERNAME": "private.person"}), mock.patch.dict(A.SETTINGS, {"nickname": "", "album": ""}):
            self.assertEqual((A.nickname(), A.album_now()), ("Producer", "Producer's Beats"))
        cfg = {k: v for k, v in S._sp.CFG.items() if k not in ("artist", "album")}
        with mock.patch.dict(S._sp.CFG, cfg, clear=True):
            t = fields(S._beat_tags("trap", "Dm", 140, "x"))
        self.assertEqual((t["artist"], t["album"]), ("Producer", "Producer's Beats"))


class VoiceTag(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = os.path.join(t.name, "producer_tag")
        m = mock.patch.object(app(), "_tag_dir", lambda: self.d)
        m.start(), self.addCleanup(m.stop)

    def saved(self):
        with open(os.path.join(self.d, "tag.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_off_until_somebody_switches_it_on(self):
        import remix_producer as RP
        A = app()
        self.assertFalse(os.path.exists(os.path.join(STUDIO, "samples", "producer_tag", "tag.json")))   # a new install brings no choice along
        self.assertEqual(A._tag_state(), {"on": False, "own": ""})
        self.assertEqual(RP.load_tag(os.path.dirname(self.d)), (None, ""))
        self.assertTrue(A._apply_tag(on=True)["on"])
        self.assertEqual(self.saved()["file"], "shadow_tag.wav")
        self.assertFalse(A._apply_tag(on=False)["on"])

    def test_who_has_it_on_keeps_it(self):
        A = app()
        os.makedirs(self.d)
        for old in ({"on": True, "file": "shadow_tag.wav"}, {"file": "shadow_tag.wav"}):
            with open(os.path.join(self.d, "tag.json"), "w", encoding="utf-8") as fh:
                json.dump(old, fh)
            self.assertTrue(A._tag_state()["on"])

    def test_choosing_your_own_tag_switches_it_on(self):
        A = app()
        own = os.path.join(os.path.dirname(self.d), "me.wav")
        with open(own, "wb") as fh:
            fh.write(b"x")

        def ffmpeg(cmd, **k):
            with open(cmd[-1], "wb") as fh:
                fh.write(b"tag")
            return types.SimpleNamespace(returncode=0)
        with mock.patch.object(A.subprocess, "run", ffmpeg), mock.patch.object(A, "_paths", lambda: types.SimpleNamespace(FFMPEG="ffmpeg")):
            self.assertEqual(A._apply_tag(own_path=own), {"on": True, "own": own})
            self.assertFalse(A._apply_tag(on=False, own_path=own)["on"])
            self.assertEqual(A._apply_tag(own_path=""), {"on": False, "own": ""})        # back to the default tag: on or off stays as it was

    def test_the_settings_say_so(self):
        with open(os.path.join(STUDIO, "app", "ui", "index.html"), encoding="utf-8") as fh:
            page = fh.read()
        says = re.search(r"Producer tag at the start of each beat</b><small>(.*?)</small>", page).group(1)
        self.assertTrue(says.startswith("Off until you switch it on"), says)
        with open(os.path.join(STUDIO, "app", "ui", "i18n.js"), encoding="utf-8") as fh:
            line = next(l for l in fh if l.strip().startswith(json.dumps(says, ensure_ascii=False)))
        self.assertEqual(len(json.loads("{" + line.strip().rstrip(",") + "}")[says]), 14)


class Fetched(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("get_webview2", os.path.join(STUDIO, "app", "launcher", "get_webview2.py"))
        self.G = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.G)
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.G.APP = self.d = t.name
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            for n in ("lib/net462/Microsoft.Web.WebView2.Core.dll", "lib/net462/Microsoft.Web.WebView2.WinForms.dll", "runtimes/win-x64/native/WebView2Loader.dll"):
                z.writestr(n, n)
        self.good = b.getvalue()

    def fetch(self, data):
        asked = []

        def get(req, timeout=0):
            asked.append(req.full_url)
            return io.BytesIO(data)
        with mock.patch.object(self.G.urllib.request, "urlopen", get), mock.patch("builtins.print"):
            return self.G.main(), asked, sorted(os.listdir(self.d))

    def test_only_the_tested_window_files(self):
        self.assertRegex(self.G.VERSION, r"^\d+(\.\d+){3}$")
        self.assertRegex(self.G.SHA512, r"^[0-9a-f]{128}$")
        code, asked, files = self.fetch(self.good)                             # not the tested package: nothing is unpacked
        self.assertEqual((code, files), (1, []))
        self.assertIn(self.G.VERSION, asked[0])
        self.G.SHA512 = hashlib.sha512(self.good).hexdigest()
        self.assertEqual(self.fetch(self.good), (0, asked, sorted(self.G.NEED)))
        self.assertEqual(self.fetch(self.good), (0, [], sorted(self.G.NEED)))   # there already: nothing is fetched

    def test_the_youtube_downloader_updates_nothing_else(self):
        S, asked = studio(), []

        def run(cmd, **k):
            asked.append(cmd)
            return types.SimpleNamespace(stdout="2020.01.01", stderr="", returncode=0)
        with mock.patch.object(S.time, "sleep"), mock.patch.object(S.subprocess, "run", run), mock.patch.object(S.os.path, "exists", lambda p: True), \
                mock.patch.object(S, "studio_doctor", lambda: ""), mock.patch.dict(S._HEALTH, {"warns": []}):
            S._startup_health()
        up = next(c for c in asked if "install" in c)
        self.assertNotIn("--upgrade", up)                                      # (that would move every library it leans on past its tested version)
        self.assertEqual([up[i + 1] for i, x in enumerate(up) if x == "--upgrade-package"], ["yt-dlp", "yt-dlp-ejs"])
        day = up[up.index("--exclude-newer") + 1]                              # a release has been out for three days first
        self.assertRegex(day, r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        age = S.time.time() - calendar.timegm(S.time.strptime(day, "%Y-%m-%dT%H:%M:%SZ"))
        self.assertAlmostEqual(age / 86400, 3, places=1)


if __name__ == "__main__":
    unittest.main()
