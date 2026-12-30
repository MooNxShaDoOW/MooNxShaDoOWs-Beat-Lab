"""3.4: an export to sell or send (own title, cover, no tag, louder). The whole way with real ffmpeg on a small synthetic beat."""
import copy
import json
import os
import struct
import subprocess
import sys
import unittest
import zlib
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _setup import STUDIO, studio
import _sound as A
import numpy as np
from test_quick_changes import song, tags

S = studio()
import pro_export as X  # noqa: E402
import uninstall as U  # noqa: E402

NAME = "Trap_120BPM_Am_Hook1@6s_Hook2@18s"


def png(w=300, h=300):
    def part(k, d):
        return struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"tEXt", b"Comment\0secret place") \
        + part(b"IDAT", zlib.compress((b"\0" + b"\x80\x20\x60" * w) * h)) + part(b"IEND", b"")


@unittest.skipUnless(A.FFMPEG, "needs ffmpeg")
class Selling(unittest.TestCase):
    def setUp(self):
        self.parts = A.parts()
        for p in (mock.patch.multiple(S, FFMPEG=A.FFMPEG, sf=A.soundfile, _slib=lambda: None), mock.patch.dict(sys.modules, {"soundfile": A.soundfile}),
                  mock.patch.object(S._comp, "render", self.render), mock.patch.object(S, "_tone_fix", lambda *a, **k: None)):
            p.start()
            self.addCleanup(p.stop)
        S.shutil.rmtree(S.BEATS_DIR, ignore_errors=True)
        os.makedirs(S.BEATS_DIR)
        self.addCleanup(S.shutil.rmtree, S.BEATS_DIR, True)
        self.mp3 = os.path.join(S.BEATS_DIR, NAME + ".mp3")
        wav = os.path.join(S.BEATS_DIR, "x.wav")
        A.soundfile.write(wav, sum(self.parts.values()) * 0.75, A.SR)
        with mock.patch.dict(S._sp.CFG, {"artist": "Somebody", "album": "First Album"}):
            subprocess.run([A.FFMPEG, "-y", "-v", "error", "-i", wav, "-af", "volume=-2dB", *S._beat_tags("trap", "Am", 120, "made here"), *S.MP3_ARGS, self.mp3], check=True)
        os.remove(wav)
        S._save_project(NAME, song(), {"kit": "x"})
        rep = os.path.join(S.LOG_DIR, "sessions", NAME + ".txt")               # every finished beat has its report, also one without a project
        os.makedirs(os.path.dirname(rep), exist_ok=True)
        with open(rep, "w", encoding="utf-8") as fh:
            fh.write("report")
        self.addCleanup(os.remove, rep)
        self.before = open(self.mp3, "rb").read()

    def render(self, s, *a, stems=False, **k):
        p = self.parts
        out = {"mix": sum(p.values()), "drums": p["kick"] + p["hats"], "bass": p["bass"].copy(), "melody": p["chords"].copy(), "used": {}}
        return dict(out, parts=dict(p)) if stems else out

    def go(self, what, **k):
        r = S._studio_run("pro export " + json.dumps(dict({"beat": NAME + ".mp3", "what": what}, **k)))
        self.assertEqual(open(self.mp3, "rb").read(), self.before)
        if "SUCCESS" not in r:
            return r
        d = S.re.search(r"(?m)^export_folder: (.+)$", r).group(1)
        self.assertEqual([f for f in U._made_here(S.BEATS_DIR, U._recorded([S.LOG_DIR]))[0] if d in f].__len__(), sum(len(f) for _, _, f in os.walk(d)))   # Uninstall knows every one of them
        return d

    def test_title_and_cover_on_the_same_sound(self):
        tok = X.cover_save(png(), S.COVERS_DIR, A.FFMPEG)
        d = self.go(["mp3"], title="Night: Drive?/\u0644\u064a\u0644", cover=tok)
        self.assertEqual(sorted(os.listdir(os.path.join(d, X.SEND))), ["Cover.jpg", "Night Drive\u0644\u064a\u0644 - 120BPM Am.mp3"])
        out = os.path.join(d, X.SEND, "Night Drive\u0644\u064a\u0644 - 120BPM Am.mp3")
        a, b = tags(self.mp3), tags(out)
        self.assertEqual(b["title"], "Night: Drive?/\u0644\u064a\u0644")
        for k in ("artist", "album_artist", "album", "genre", "TBPM", "TKEY", "comment", "encoded_by"):
            self.assertEqual(a[k], b[k], k)
        self.assertTrue(np.array_equal(A.decode(self.mp3), A.decode(out)))
        got = subprocess.run([A.FFMPEG, "-hide_banner", "-i", out], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        self.assertRegex(got, r"Video: mjpeg.*attached pic")
        self.assertNotIn(b"secret place", open(os.path.join(d, X.SEND, "Cover.jpg"), "rb").read())
        self.assertIsNotNone(S._load_project(NAME))                           # the beat and its project keep their name
        txt = open(os.path.join(d, "Read me.txt"), encoding="utf-8").read()
        self.assertIn(NAME, txt)
        self.assertIn("with your cover", txt)

    def test_everything_at_once(self):
        """The four of a music program and the three to sell, with the quick changes of the beat on them."""
        S._save_project(NAME, song(), {"kit": "x"}, quick=[{"do": {"bass_up": 2.0}, "hooks": []}])
        voice = np.zeros((A.SR, 2), np.float32) + 0.3 * np.sin(2 * np.pi * 3000 * np.arange(A.SR) / A.SR)[:, None].astype(np.float32)
        seen = []

        def put(path, tag, t_end, **k):
            x, sr = A.soundfile.read(path)
            x[A.SR:2 * A.SR] += voice
            A.soundfile.write(path, x, sr)
            seen.append(path)
            return 1.0
        s = song()
        s.sections = [("intro", 0, 3), ("verse1", 3, 3), ("hook1", 6, 6)]
        S._save_project(NAME, s, {"kit": "x"}, quick=[{"do": {"bass_up": 2.0}, "hooks": []}])
        with mock.patch.object(S._rp, "load_tag", lambda *a: (voice[:, 0], "tag")), mock.patch.object(S._rp, "place_tag", put):
            d = self.go(["stems", "midi", "master", "mix", "mp3", "notag", "loud"], title="All of it")
        self.assertEqual(len(seen), 1)                                        # only the normal master carries the voice
        self.assertEqual(sorted(os.listdir(d)), ["120BPM Am - Master.wav", "120BPM Am - Unmastered mix.wav", "MIDI", "Read me.txt", X.SEND, "Stems"])
        self.assertEqual(sorted(os.listdir(os.path.join(d, X.SEND))), ["All of it - 120BPM Am (louder).mp3", "All of it - 120BPM Am (no tag).mp3",
                                                                       "All of it - 120BPM Am (no tag).wav", "All of it - 120BPM Am.mp3"])
        m, _ = A.soundfile.read(os.path.join(d, "120BPM Am - Master.wav"))
        n, _ = A.soundfile.read(os.path.join(d, X.SEND, "All of it - 120BPM Am (no tag).wav"))
        one = slice(A.SR, 2 * A.SR)
        self.assertGreater(A.band(m[one], 2900, 3100) - A.band(n[one], 2900, 3100), 10)
        self.assertEqual(tags(os.path.join(d, X.SEND, "All of it - 120BPM Am (no tag).mp3"))["title"], "All of it")
        stems = [A.soundfile.read(os.path.join(d, "Stems", f))[0] for f in os.listdir(os.path.join(d, "Stems"))]
        mix, _ = A.soundfile.read(os.path.join(d, "120BPM Am - Unmastered mix.wav"))
        self.assertLess(float(np.abs(sum(stems) - mix).max()), 0.002)
        raw = sum(self.parts.values())
        self.assertGreater((A.band(mix, 40, 80) - A.band(mix, 1700, 1900)) - (A.band(raw, 40, 80) - A.band(raw, 1700, 1900)), 2.5)   # "more bass" is in there
        self.assertGreater((A.band(n, 40, 80) - A.band(n, 1700, 1900)) - (A.band(raw, 40, 80) - A.band(raw, 1700, 1900)), 1.0)
        self.assertIn("more bass (a lot)", open(os.path.join(d, "Read me.txt"), encoding="utf-8").read())

    def test_louder_stays_clean(self):
        d = self.go(["loud"])
        out = os.path.join(d, X.SEND, "Trap - 120BPM Am (louder).mp3")
        lu0, tp0, _ = S._loud_stats(self.mp3)
        lu, tp, _ = S._loud_stats(out)
        print(f"louder: {lu0} LUFS / {tp0} dB -> {lu} LUFS / {tp} dB", file=sys.stderr)
        self.assertLessEqual(tp, -1.0)
        self.assertLessEqual(lu, -9.8)
        self.assertGreater(lu, lu0 + 1.5)
        x, y = A.decode(self.mp3), A.decode(out)
        k = len(x) // 2
        lag = max(range(-300, 301), key=lambda g: float(np.dot(x[k:k + 40000, 0], y[k + g:k + g + 40000, 0])))
        self.assertLess(abs(lag), 45)                                         # still on bar 1
        n = len(x) - 1000
        a, b = x[500:n], y[500 + lag:n + lag]
        g = float((a * b).sum() / (a * a).sum())
        self.assertLess(A.db(b - g * a) - A.db(b), -20)                       # what the limiter did is over 20 dB below the beat
        self.assertLess(float(np.abs(x).max()) * 10 ** ((lu - lu0) / 20) / float(np.abs(y).max()), 10 ** (3.6 / 20))
        txt = open(os.path.join(d, "Read me.txt"), encoding="utf-8").read()
        self.assertIn("an extra", txt)

    def test_a_beat_without_a_project(self):
        for f in os.listdir(S.PROJECTS_DIR):
            os.remove(os.path.join(S.PROJECTS_DIR, f))
        self.assertIn("ERROR", self.go(["mp3", "notag"], title="x"))
        d = self.go(["mp3", "loud"], title="Old one")
        self.assertEqual(sorted(os.listdir(os.path.join(d, X.SEND))), ["Old one - 120BPM Am (louder).mp3", "Old one - 120BPM Am.mp3"])

    def test_a_remix(self):
        with open(os.path.join(S.BEATS_DIR, "My_Song_Drill_Remix.mp3"), "wb") as fh:
            fh.write(self.before)
        r = S.pro_export("My_Song_Drill_Remix.mp3", ["mp3"], "")
        self.assertIn("SUCCESS", r)
        self.assertEqual(os.listdir(os.path.join(S.BEATS_DIR, "Pro Exports", "My_Song_Drill_Remix", X.SEND)), ["My Song Drill Remix - Remix.mp3"])

    def test_clear_answers(self):
        for bad in ("0" * 32, "../../x", "C:/x.jpg"):
            self.assertRegex(self.go(["mp3"], cover=bad), "ERROR: The cover picture isn't there any more. Pick it again")
        os.remove(self.mp3)
        self.assertRegex(S.pro_export(NAME, ["loud"]), "ERROR: The MP3 of this beat isn't in your beats folder")
        self.assertFalse(os.path.exists(os.path.join(S.BEATS_DIR, "Pro Exports")))


@unittest.skipUnless(A.FFMPEG, "needs ffmpeg")
class Cover(unittest.TestCase):
    def setUp(self):
        self.d = S.tempfile.mkdtemp()

    def test_kept_small_and_clean(self):
        p = X.cover_file(self.d, X.cover_save(png(3000, 1500), self.d, A.FFMPEG))
        self.assertEqual(X._picture(open(p, "rb").read()), (1400, 700))
        self.assertEqual(X._picture(open(X.cover_file(self.d, X.cover_save(open(p, "rb").read(), self.d, A.FFMPEG)), "rb").read()), (1400, 700))   # and a JPG

    def test_everything_else_is_refused(self):
        for data, says in ((b"", "isn't a JPG or PNG"), (b"GIF89a" + b"\0" * 99, "isn't a JPG or PNG"), (b"<svg/>" * 20, "isn't a JPG or PNG"), (b"\xff\xd8\xff\xe0\0", "isn't a JPG or PNG"),
                           (png()[:60] + b"\0" * 400, "can't be opened"), (png(1, 1).replace(struct.pack(">II", 1, 1), struct.pack(">II", 90000, 90000)), "too large"),
                           (png() + b"\0" * (11 << 20), "over 10 MB")):
            try:
                X.cover_save(data, self.d, A.FFMPEG)
                said = ""
            except ValueError as e:
                said = __import__("plain_errors").say(e, self.d)              # what the window shows
            self.assertIn(says, said)
            self.assertRegex(said, r"Pick (a|another|one) .*\.$")
        self.assertEqual([f for f in os.listdir(self.d) if f.endswith(".jpg")], [])

    def test_old_ones_go(self):
        p = X.cover_file(self.d, X.cover_save(png(), self.d, A.FFMPEG))
        os.utime(p, (1, 1))
        open(os.path.join(self.d, "mine.jpg"), "w").close()
        X.cover_save(png(), self.d, A.FFMPEG)
        self.assertEqual((os.path.exists(p), len(os.listdir(self.d))), (False, 2))


class Names(unittest.TestCase):
    def test_a_title_as_a_file_name(self):
        for t, f in (("  a/b\\c:d  ", "abcd"), ("...", ""), ("x" * 99, "x" * 60), ("CON", "CON"), ("a\nb", "ab"), ("\u591c\u306e\u6b4c", "\u591c\u306e\u6b4c")):
            self.assertEqual(X.file_title(t), f)
        self.assertEqual(X.clean_title(" a\nb\0 "), "a b")

    def test_the_guide_for_agents_and_the_app_know_it(self):
        with open(os.path.join(STUDIO, "app", "studio_app.py"), encoding="utf-8") as fh:
            self.assertIn('"/api/cover/upload"', fh.read())


if __name__ == "__main__":
    unittest.main()
