"""Record your voice over a beat (app/voice.py, ui/voice.js): the takes land beside the beat, line up with it to the sample, and nothing else is touched."""
import http.client
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
import wave

import _setup
sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
import plain_errors
import studio_app as A
import studio_paths as P
import voice as V

BEAT = "Trap_140BPM_Dm_Hook1@30s.mp3"
RATE = 48000


def wav(secs=1.0, at=0.5, ch=1, width=3, rate=RATE, silent=False):
    """A recording with one click at `at` seconds."""
    n, b = int(secs * rate), io.BytesIO()
    pcm = bytearray(n * ch * width)
    if not silent:
        i = int(at * rate) * ch * width
        pcm[i:i + width] = (int(0.8 * (1 << (8 * width - 1)))).to_bytes(width, "little", signed=True)
    with wave.open(b, "wb") as w:
        w.setnchannels(ch), w.setsampwidth(width), w.setframerate(rate)
        w.writeframes(bytes(pcm))
    return b.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="voice_")
        self.addCleanup(shutil.rmtree, self.d, True)
        with open(os.path.join(self.d, BEAT), "wb") as fh:
            fh.write(b"beat")

    def ls(self, *p):
        d = os.path.join(self.d, "My Voice", BEAT[:-4], *p)
        return sorted(os.listdir(d)) if os.path.isdir(d) else []


class Takes(Base):
    def test_kept_as_recorded(self):
        t = V.add(self.d, BEAT, wav(), "-0.4", {"shift": "-60", "volume": "3.5"})
        self.assertEqual((t["n"], t["start"], t["secs"], t["shift"], t["volume"], t["lowcut"]), (1, -0.4, 1.0, -60.0, 3.5, False))
        with open(V.take_file(self.d, BEAT, 1), "rb") as fh:
            self.assertEqual(fh.read(), wav())
        self.assertEqual(V.add(self.d, BEAT, wav(), 30, {})["n"], 2)
        V.keep(self.d, BEAT, 1, {"shift": -900, "volume": float("nan"), "lowcut": True, "even": "yes", "start": 9})
        t = V.takes(self.d, BEAT)[0]
        self.assertEqual((t["start"], t["shift"], t["volume"], t["lowcut"], t["even"]), (-0.4, -500.0, 0.0, True, False))

    def test_put_away_is_not_deleted(self):
        V.add(self.d, BEAT, wav(), 0, {}), V.add(self.d, BEAT, wav(), 0, {})
        V.put_away(self.d, BEAT, 2)
        self.assertEqual([t["n"] for t in V.takes(self.d, BEAT)], [1])
        self.assertEqual(len(self.ls("Takes", "Removed")), 1)
        self.assertEqual(V.add(self.d, BEAT, wav(), 0, {})["n"], 3, "a number is used once")

    def test_only_sound_gets_in(self):
        for b in (b"", b"RIFF", b"<html>", wav()[:30], wav(silent=True), wav(secs=0.1, at=0), wav(ch=2), wav(width=1), wav(rate=4000)):
            with self.assertRaises(V.VoiceError):
                V.add(self.d, BEAT, b, 0, {})
        self.assertEqual(self.ls("Takes"), [])
        V.add(self.d, BEAT, wav() + b"MZ something behind the sound", 0, {})
        with open(V.take_file(self.d, BEAT, 1), "rb") as fh:
            self.assertEqual(fh.read(), wav())

    def test_names_lead_nowhere(self):
        with open(os.path.join(self.d, "notes.txt"), "w") as fh:
            fh.write("x")
        for n in ("", None, "..", "../x.mp3", "..\\x.mp3", "C:\\x.mp3", "x.mp3", "notes.txt", "a:b.mp3", BEAT + "/", "My Voice/" + BEAT, {"a": 1}):
            with self.assertRaises(V.VoiceError, msg=str(n)):
                V.add(self.d, n, wav(), 0, {})
        for n in ("..", "1/../../x", "", None, "1.wav", -1, "٣x"):
            with self.assertRaises(V.VoiceError, msg=str(n)):
                V.take_file(self.d, BEAT, n)
        self.assertEqual(sorted(os.listdir(self.d)), sorted([BEAT, "notes.txt"]))

    def test_a_damaged_list_loses_no_recording(self):
        V.add(self.d, BEAT, wav(), 3, {})
        for text in ("{broken", "[]", '{"takes": 5}', '{"takes": {"1": 7}}', '{"takes": {"1": {"start": "x", "shift": null}}}'):
            with open(os.path.join(self.d, "My Voice", BEAT[:-4], "Takes", "takes.json"), "w") as fh:
                fh.write(text)
            self.assertEqual([(t["n"], t["start"]) for t in V.takes(self.d, BEAT)], [(1, 0.0)], text)


@unittest.skipUnless(os.path.isfile(P.FFMPEG or "") or shutil.which(P.FFMPEG or "ffmpeg"), "needs ffmpeg")
class Files(Base):
    """Real sound: a beat with a click at 2 s, a voice with a click - where does it land?"""

    def setUp(self):
        super().setUp()
        n = RATE * 5
        with wave.open(os.path.join(self.d, "b.wav"), "wb") as w:
            w.setnchannels(2), w.setsampwidth(2), w.setframerate(RATE)
            w.writeframes(b"".join(struct.pack("<hh", *[int(6000 * math.sin(i * 0.02)) + (20000 if i == RATE * 2 else 0)] * 2) for i in range(n)))
        subprocess.run([P.FFMPEG, "-v", "error", "-y", "-i", os.path.join(self.d, "b.wav"), "-b:a", "320k", os.path.join(self.d, BEAT)], check=True)
        with open(os.path.join(self.d, BEAT), "rb") as fh:
            self.before = fh.read()

    def sound(self, f):
        r = subprocess.run([P.FFMPEG, "-v", "error", "-i", os.path.join(self.d, "My Voice", BEAT[:-4], f), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], capture_output=True, check=True)
        return struct.unpack("<%dh" % (len(r.stdout) // 2), r.stdout)

    def peak(self, x):
        i = max(range(len(x)), key=lambda k: abs(x[k]))
        return i / RATE

    def test_the_voice_lands_where_it_was_sung(self):
        for start, shift, at in ((1.0, 0, 1.5), (1.0, -100, 1.4), (-0.4, 0, 0.1), (-0.2, -100, 0.2), (3.0, 250, 3.75)):
            t = V.add(self.d, BEAT, wav(), start, {"shift": shift})
            made = V.save(self.d, BEAT, t["n"], {"shift": shift}, ["voice"], P.FFMPEG)
            x = self.sound(made[0])
            self.assertAlmostEqual(self.peak(x), at, delta=0.0002)
            self.assertAlmostEqual(len(x) / RATE, 5.0, delta=0.06)

    def test_mix_and_every_switch(self):
        V.add(self.d, BEAT, wav(secs=3), 1, {})
        a = V.save(self.d, BEAT, 1, {"volume": 6, "lowcut": True, "even": True}, ["voice", "mix_mp3", "mix_wav"], P.FFMPEG)
        self.assertEqual(a, ["Take 1 - voice.wav", "Take 1 - mix.mp3", "Take 1 - mix.wav"])
        self.assertEqual(V.save(self.d, BEAT, 1, {}, ["mix_mp3"], P.FFMPEG), ["Take 1 - mix (2).mp3"], "never over an older one")
        for f in a[1:]:
            x = self.sound(f)
            self.assertAlmostEqual(len(x) / RATE, 5.0, delta=0.06)
            self.assertGreater(max(map(abs, x[RATE * 4:RATE * 4 + 5000])), 2000, "the beat is in it")
            self.assertLess(max(map(abs, x)), 32700)
        self.assertEqual(V.takes(self.d, BEAT)[0]["volume"], 0.0)
        with open(os.path.join(self.d, BEAT), "rb") as fh:
            self.assertEqual(fh.read(), self.before, "the beat is only read")
        self.assertEqual([f for f in self.ls() if "part" in f], [])

    def test_a_broken_beat_leaves_nothing(self):
        V.add(self.d, BEAT, wav(), 0, {})
        with open(os.path.join(self.d, BEAT), "wb") as fh:
            fh.write(b"not sound")
        with self.assertRaises(V.VoiceError):
            V.save(self.d, BEAT, 1, {}, ["mix_mp3"], P.FFMPEG)
        self.assertEqual(self.ls(), ["Takes"])
        with self.assertRaises(V.VoiceError):
            V.save(self.d, BEAT, 1, {}, ["../x"], P.FFMPEG)


class TheServer(unittest.TestCase):
    def setUp(self):
        self.bd = P.BEATS_DIR
        os.makedirs(self.bd, exist_ok=True)
        p = os.path.join(self.bd, BEAT)
        with open(p, "wb") as fh:
            fh.write(b"beat")
        self.addCleanup(os.remove, p)
        self.addCleanup(shutil.rmtree, os.path.join(self.bd, "My Voice"), True)
        self.srv = A.Server(("127.0.0.1", 0), A.H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)

    def ask(self, how, path, body=None, **head):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=20)
        c.request(how, path, body if isinstance(body, bytes) or body is None else json.dumps(body), head)
        r = c.getresponse()
        return r.status, r.read()

    def test_there_and_back(self):
        q = urllib.parse.urlencode({"f": BEAT, "start": 2.5, "shift": -40, "volume": 2})
        code, b = self.ask("POST", "/api/voice/take?" + q, wav())
        self.assertEqual((code, json.loads(b)["take"]["start"]), (200, 2.5))
        f = urllib.parse.quote(BEAT)
        self.assertEqual(len(json.loads(self.ask("GET", "/api/voice?f=" + f)[1])["takes"]), 1)
        self.assertEqual(self.ask("GET", f"/api/voice/take?f={f}&n=1"), (200, wav()))
        self.assertTrue(json.loads(self.ask("POST", "/api/voice", {"f": BEAT, "n": 1, "shift": 10})[1])["ok"])
        self.assertTrue(json.loads(self.ask("POST", "/api/voice", {"f": BEAT, "n": 1, "remove": True})[1])["ok"])
        self.assertEqual(self.ask("GET", f"/api/voice/take?f={f}&n=1")[0], 404)

    def test_bad_ones(self):
        q = "/api/voice/take?f=" + urllib.parse.quote(BEAT)
        for b in (b"", b"no sound"):
            code, a = self.ask("POST", q, b)
            self.assertEqual((code, json.loads(a)["why"]), (400, V.NO_SOUND))
        self.assertEqual(self.ask("POST", q, None, **{"Content-Length": str(V.MAX_BYTES + 1)})[0], 400)
        self.assertEqual(self.ask("POST", q, wav(), Origin="http://evil.example")[0], 403)
        self.assertEqual(self.ask("GET", "/api/voice?f=../../x.mp3")[0], 404)
        self.assertEqual(json.loads(self.ask("POST", "/api/voice", {"f": BEAT, "n": 7, "save": ["voice"]})[1])["why"], V.NO_TAKE)
        self.assertFalse(os.path.exists(os.path.join(self.bd, "My Voice")))


class Words(unittest.TestCase):
    def read(self, *p):
        with open(os.path.join(_setup.STUDIO, *p), encoding="utf-8") as fh:
            return fh.read()

    def test_translated(self):
        js, ui = self.read("app", "ui", "i18n.js"), self.read("app", "ui", "voice.js")
        said = re.findall(r'(?:\bE|\bt)\("([^"]+)"', ui) + re.findall(r'sl\("\w+", "([^"]+)"', ui) + re.findall(r'(?:Error: |\? |: )"([A-Z][^"]{12,}\.)"', ui)
        self.assertGreater(len(said), 30)
        for k in {*said, *V.SAYS}:
            self.assertTrue("\n  %s: [" % json.dumps(k, ensure_ascii=False) in js, k)

    def test_errors_reach_the_screen_as_they_are(self):
        for go in (lambda: V.folder(self.id(), "x.mp3"), lambda: V._wav("", "x")):
            try:
                go()
            except V.VoiceError as e:
                self.assertIn(plain_errors.say(e), V.SAYS)

    def test_the_window_may_use_the_microphone_only_for_itself(self):
        s = self.read("app", "launcher", "Launcher.cs")
        s = s[s.index("PermissionRequested"):]
        s = s[:s.index("};")]
        self.assertIn('u.Host != "127.0.0.1" || u.Port != Port) return;', s)
        self.assertIn("PermissionKind.Microphone", s)


if __name__ == "__main__":
    unittest.main()
