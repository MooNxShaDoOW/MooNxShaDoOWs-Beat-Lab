"""A song file from the PC instead of a link (song_file.py): it is kept and named, bad files get one clear sentence, and its link works everywhere without going online."""
import http.client
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.parse
from unittest import mock

import _setup
import song_file as F
import studio_paths as P
import test_create_page as CP
import test_ui_works as W
sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import studio_app as A

ROOT = tempfile.mkdtemp(prefix="songfile_")


def tearDownModule():
    shutil.rmtree(ROOT, ignore_errors=True)


def song(name="My Song.mp3", secs=40, sound="sine=frequency=220", tags=(), more=()):
    """A file made with ffmpeg: a tone or silence."""
    p = os.path.join(tempfile.mkdtemp(dir=ROOT), name)
    subprocess.run([P.FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-t", str(secs), "-i", sound, *more, *[x for t in tags for x in ("-metadata", t)], p], check=True)
    return p


def add(p, log, name=""):
    return F.add(p, name or os.path.basename(p), log, P.FFMPEG)


def read(p):
    with open(p, "rb") as fh:
        return fh.read()


class Kept(unittest.TestCase):
    def setUp(self):
        self.log = tempfile.mkdtemp(dir=ROOT)

    def test_every_kind_of_file(self):
        for ext in F.EXT:
            p = song("Band - Tune" + ext)
            before = read(p)
            r = add(p, self.log)
            self.assertRegex(r["link"], r"^https://song\.invalid/[0-9a-f]{12}$")
            self.assertEqual((r["title"], round(r["secs"])), ("Band - Tune", 40), ext)
            s = F.find(r["link"], self.log)
            self.assertEqual((s["artist"], s["track"]), ("Band", "Tune"))
            self.assertGreater(os.path.getsize(s["path"]), 1_000_000)         # 320 kbps
            self.assertEqual(read(p), before)                                 # the picked file is as it was
        self.assertFalse([f for f in os.listdir(os.path.join(self.log, "songs")) if ".part" in f])

    def test_its_name(self):
        self.assertEqual(add(song("x.mp3", tags=("artist=The Band", "title=A Tune")), self.log)["title"], "The Band - A Tune")
        arabic = "\u0623\u063a\u0646\u064a\u0629"
        for f, want in (("03 - My Song.mp3", "My Song"), ("a_b_-_c.mp3", "a b - c"), ("99 Problems.mp3", "99 Problems"), (arabic + ".mp3", arabic)):
            self.assertEqual(F._named({}, f)[0], want)
        self.assertNotRegex(F._named({"artist": "<b>", "title": "\"x\""}, "x.mp3")[0], r"[<>\"{}]")

    def test_bad_files_say_what_to_do(self):
        no, trick = os.path.join(ROOT, "text.mp3"), os.path.join(ROOT, "list.mp3")
        with open(no, "w") as fh:
            fh.write("not a song")
        with open(trick, "w") as fh:                                          # a playlist that calls itself a song may not fetch anything
            fh.write("#EXTM3U\n#EXTINF:60,\nhttp://127.0.0.1:9/x.ts\n")
        for p, name, why in ((no, "", F.NOT_A_SONG), (trick, "", F.NOT_A_SONG), (song(), "song.exe", F.NOT_A_SONG), (song(secs=5), "", F.TOO_SHORT),
                             (song(secs=700, more=("-b:a", "32k")), "", F.TOO_LONG), (song("quiet.wav", sound="anullsrc"), "", F.SILENT)):
            with self.assertRaises(F.SongError) as e:
                add(p, self.log, name)
            self.assertEqual(str(e.exception), why, p)
        d = os.path.join(self.log, "songs")
        self.assertEqual(os.listdir(d) if os.path.isdir(d) else [], [])

    def test_the_newest_stay(self):
        links = []
        for i in range(F.KEEP + 2):
            links.append(add(song(f"s{i}.mp3", 31, f"sine=frequency={200 + i * 20}", more=("-b:a", "32k")), self.log)["link"])
            f, t = F.find(links[-1], self.log)["path"], time.time() - 1000 + i
            os.utime(f, (t, t))
        there = [os.path.isfile(os.path.join(self.log, "songs", x[-12:] + ".mp3")) for x in links]
        self.assertEqual(there, [False] * 2 + [True] * F.KEEP)
        with self.assertRaises(F.SongError):
            F.find(links[0], self.log)
        self.assertEqual(F.words(f"beat like {links[0]}, drums", self.log), "beat like a song file, drums")

    def test_only_its_own_links(self):
        for x in ("https://youtu.be/dQw4w9WgXcQ", "https://song.invalid/", "https://song.invalid/x/y", "https://song.invalid/abcdefabcdef99", "", None):
            self.assertIsNone(F.find(x, self.log), x)
            self.assertIsNone(F.info(x, self.log), x)


class Everywhere(unittest.TestCase):
    """The link goes through the studio like any other, and nothing is downloaded for it."""
    @classmethod
    def setUpClass(cls):
        cls.S = _setup.studio()
        cls.log, cls.cache = tempfile.mkdtemp(dir=ROOT), tempfile.mkdtemp(dir=ROOT)
        cls.r = add(song("Band - Tune.wav"), cls.log)

    def setUp(self):
        for k, v in (("LOG_DIR", self.log), ("REF_CACHE_DIR", self.cache)):
            m = mock.patch.object(self.S, k, v)
            m.start()
            self.addCleanup(m.stop)

    def test_taken_instead_of_a_download(self):
        def never(*a, **k):
            raise AssertionError("started a download: " + str(a)[:200])
        with mock.patch.object(self.S.subprocess, "run", never):
            p, title = self.S._download_yt_audio(self.r["link"], trim_intro=False)
            i = self.S._yt_info(self.r["link"])
            self.assertEqual(self.S._resolve_song(self.r["link"])[1], "Band - Tune")
        self.assertTrue(os.path.isfile(p) and title == "Band - Tune")
        self.assertEqual((i["artist"], i["track"], round(i["duration"])), ("Band", "Tune", 40))

    def test_the_four_ways_to_use_it(self):
        L = self.r["link"]
        for text, mode, key in ((f"make a trap beat like {L}, follow it closely", "beat", "reference_audio_path"), (f"make a beat like {L}", "beat", "reference_audio_path"),
                                (f"remix {L} drill with piano", "restyle", "song_query_or_file"), (f"swap the instruments of {L} with piano, flute", "swap", "song_query_or_file"),
                                (f"check {L}", "analyze", "search_query")):
            r = self.S._route(text)
            self.assertEqual((r["mode"], r["args"].get(key)), (mode, L), text)

    def test_the_report_says_where_it_is_from(self):
        with mock.patch.object(self.S._ureq, "urlopen", side_effect=OSError("offline")):
            said = " ".join(str(n) for n in self.S._research_song(self.r["link"])["notes"])
        self.assertIn("Tune by Band", said)
        self.assertNotIn("YouTube", said)

    def test_a_song_that_is_gone(self):
        with mock.patch.object(self.S, "_research_song", lambda u: {"notes": [], "instruments": []}):
            out = self.S._studio_run("make a trap beat like https://song.invalid/0123456789ab")
        self.assertIn("ERROR: Nothing was made. " + F.GONE, out)
        self.assertNotIn("YouTube", out)
        self.assertNotIn("song.invalid", out)


class TheApp(unittest.TestCase):
    def setUp(self):
        self.log = tempfile.mkdtemp(dir=ROOT)
        m = mock.patch.object(P, "LOG_DIR", self.log)
        m.start()
        self.addCleanup(m.stop)
        self.srv = A.Server(("127.0.0.1", 0), A.H)
        self.port = self.srv.server_address[1]
        me = mock.patch.dict(A.STATE, {"port": self.port})
        me.start()
        self.addCleanup(me.stop)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def post(self, fn, data, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        self.addCleanup(c.close)
        c.request("POST", "/api/song/upload?fn=" + urllib.parse.quote(fn), body=data, headers=headers or {})
        r = c.getresponse()
        return r.status, json.loads(r.read() or b"{}")

    def test_sending_one(self):
        name = "Band - T\u00fcne.mp3"
        data = read(song(name))
        n, r = self.post(name, data)
        self.assertEqual((n, r.get("ok"), r.get("title")), (200, True, name[:-4]), r)
        self.assertEqual(A.show_text(f"make a trap beat like {r['link']}, best quality"), "make a trap beat like \u201cBand - T\u00fcne\u201d, best quality")
        self.assertEqual(A._kind(f"make a trap beat like {r['link']}"), "beat like")
        self.assertEqual(self.post("x.mp3", b"no song")[1]["why"], F.NOT_A_SONG)
        self.assertEqual(self.post("x.exe", b"no song")[1]["why"], F.NOT_A_SONG)
        self.assertEqual(self.post("x.mp3", b"")[1]["why"], F.NOT_A_SONG)
        self.assertFalse([f for f in os.listdir(tempfile.gettempdir()) if f.startswith("beatlab_song_")])

    def test_another_website_cannot(self):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        self.addCleanup(c.close)
        c.request("POST", "/api/song/upload?fn=Band.mp3", body=b"x", headers={"Origin": "https://example.com"})
        self.assertEqual(c.getresponse().status, 403)
        self.assertEqual(os.listdir(self.log), [])

    def test_ai_apps_can_name_a_file(self):
        import agent_connector as G
        with mock.patch.object(G, "_port", lambda: self.port):
            self.assertRegex(G._link(song("Band - Tune.mp3")), F.LINK)
            for bad in ("C:/nothing/here.mp3", "//pc/share/x.mp3", "C:/Windows/win.ini", "ftp://x/y.mp3"):
                with self.assertRaises(G.BeatLabError):
                    G._link(bad)


@unittest.skipUnless(W.NODE, "Node isn't installed")
class ThePage(unittest.TestCase):
    def test_a_picked_song_makes_the_request(self):
        out = CP.js("""globalThis.fetch = async u => ({json: async () => u.includes("bad") ? {ok: false, why: "no"} : {ok: true, link: "https://song.invalid/0123456789ab", title: "Band"}});
          drawBuilder = () => {};
          (async () => { const o = [], f = n => ({name: n, size: 5});
            B.action = "like"; o.push(problem(), linkField().includes("b-songfile"));
            const p = pickSong(f("a.mp3")); o.push(problem()); await p; o.push(problem(), sentence(), linkField().includes("Band"), linkField().includes("b-paste"));
            B.action = "remix"; B.genres = ["drill"]; o.push(sentence());
            await pickSong(f("bad.mp3")); o.push(B.link);
            await pickSong(f("x.txt")); o.push(B.link); resetBuilder(); o.push(B.link, B.song);
            o.push(isLink("https://song.invalid/0123456789ab"), isLink("https://song.invalid/x"));
            console.log(JSON.stringify(o)); })();""")
        L = "https://song.invalid/0123456789ab"
        self.assertEqual(out, ["Paste a song link or pick a song file to continue", True, "Reading the song\u2026", "", f"make a beat like {L}", True, False, f"remix {L} drill", L, L, "", "", True, False])

    def test_every_text_in_every_language(self):
        rows, page = CP.rows(), CP.ui("builder.js")
        for k in F.ALL + ("Use a song file", "Reading the song\u2026", "Song", "A song", "Paste a song link or pick a song file to continue",
                          "The song stays on this PC. Only its name is looked up online, to find its genre.", "No answer from Beat Lab. Try again."):
            if k != F.GONE:                                                   # (the studio's own answer: it stands in the result)
                self.assertEqual(len(rows.get(k, [])), 14, k)
        for k in (F.NOT_A_SONG, F.TOO_BIG):
            self.assertIn(k, page)
        self.assertEqual(json.loads(re.search(r"SONG_EXT = (\[.*?\]);", page).group(1)), list(F.EXT))


if __name__ == "__main__":
    unittest.main()
