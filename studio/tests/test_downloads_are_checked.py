"""Setup fetches only what the studio plays, and nothing it fetched is opened before its fingerprint was checked."""
import http.server
import io
import json
import os
import re
import sys
import tempfile
import threading
import unittest
import zipfile

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S)
import checked_files as C
import fetch_parts as P


class _Server(http.server.BaseHTTPRequestHandler):
    data, parts = b"", True

    def do_GET(self):
        m = re.match(r"bytes=(\d+)-(\d+)", self.headers.get("Range") or "")
        if m and self.parts:
            a, b = int(m[1]), min(int(m[2]), len(self.data) - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {a}-{b}/{len(self.data)}")
            x = self.data[a:b + 1]
        else:
            self.send_response(200)
            x = self.data
        self.send_header("Content-Length", str(len(x)))
        self.end_headers()
        self.wfile.write(x)

    def log_message(self, *a):
        pass


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = self.t.name
        self.old = C.LOCK, C.SEEN, P.wanted
        C.LOCK, C.SEEN = os.path.join(self.d, "files.json"), os.path.join(self.d, "logs", "seen.json")

    def tearDown(self):
        C.LOCK, C.SEEN, P.wanted = self.old
        self.t.cleanup()

    def lock(self, **k):
        with open(C.LOCK, "w", encoding="utf-8") as fh:
            json.dump(k, fh)

    def put(self, name, data):
        p = os.path.join(self.d, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(data)
        return p


class Models(Base):
    def test_the_tested_one_is_used_and_a_changed_one_is_not(self):
        p = self.put("m.ckpt", b"good")
        self.lock(models={"m.ckpt": C.sha256(p)})
        self.assertEqual(C.model(p), p)
        self.assertEqual(C.model(p), p)
        self.put("m.ckpt", b"evil!")
        with self.assertRaises(C.Refused):
            C.model(p)
        self.assertFalse(os.path.exists(p))                              # set aside, so the next Setup fetches it again
        self.assertTrue(os.path.exists(p + ".refused"))

    def test_one_that_is_not_on_the_list_is_refused(self):
        self.lock(models={})
        with self.assertRaises(C.Refused):
            C.model(self.put("x.ckpt", b"?"))


class Packs(Base):
    FILES = {"Pack/play/a.wav": b"a" * 5000, "Pack/other/b.wav": os.urandom(400000), "Pack/play/c.wav": b"c" * 70000, "Pack/license.txt": b"CC0"}

    def serve(self, files, parts=True):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
            for f, x in files.items():
                z.writestr(f, x)
        H = type("H", (_Server,), {"data": b.getvalue(), "parts": parts})
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        P.wanted = lambda name, fs: [f for f in fs if "/other/" not in f]
        return f"http://127.0.0.1:{s.server_address[1]}/pack.zip"

    def good(self):
        for f, x in self.FILES.items():
            self.put("first/" + f, x)
        w = [f for f in self.FILES if "/other/" not in f]
        self.lock(packs={"Pack": {"files": len(w), "sha256": C.pack_print(os.path.join(self.d, "first"), w)}})

    def test_only_what_is_played_arrives(self):
        self.good()
        to = os.path.join(self.d, "to")
        n, got, whole = P.from_zip("Pack", self.serve(self.FILES), to)
        self.assertEqual(n, 3)
        self.assertLess(got, whole / 10)
        self.assertFalse(os.path.exists(os.path.join(to, "Pack", "other")))
        with open(os.path.join(to, "Pack", "play", "c.wav"), "rb") as fh:
            self.assertEqual(fh.read(), self.FILES["Pack/play/c.wav"])

    def test_another_recording_or_a_file_too_many_is_refused(self):
        self.good()
        for k, more in enumerate(({"Pack/play/a.wav": b"b" * 5000}, {"Pack/play/new.wav": b"n"})):
            with self.assertRaises(C.Refused):
                P.from_zip("Pack", self.serve({**self.FILES, **more}), os.path.join(self.d, f"to{k}"))

    def test_a_file_never_lands_outside_its_folder(self):
        for f in ("../x.wav", "/x.wav", "C:/x.wav", "a/../../x.wav", "a\\..\\x.wav", ""):
            self.assertFalse(P._safe(f), f)

    def test_a_server_without_parts_is_left_to_the_old_way(self):
        self.good()
        with self.assertRaises(ValueError):
            P.from_zip("Pack", self.serve(self.FILES, parts=False), os.path.join(self.d, "to"))


class TheList(unittest.TestCase):
    def test_every_pack_and_every_model_setup_fetches_is_on_it(self):
        import critic
        import get_free_samples as F
        L = C._json(C.LOCK)
        for name, *_ in F.PACKS_LIST:
            self.assertIn(name, L["packs"])
        self.assertIn("VCSL_More", L["packs"])
        for m in critic.MODEL_IDS + ["facebook/audiobox-aesthetics", "955717e8.safetensors", "BS-Roformer-SW.ckpt"]:
            self.assertRegex(L["models"][m], r"^[0-9a-f]{64}$")


class Lossless(unittest.TestCase):
    def test_a_recording_stays_the_same_to_the_last_bit(self):
        import numpy as np
        import slim_studio
        try:
            import soundfile as sf
        except ImportError:
            self.skipTest("soundfile is not installed (GitHub has it)")
        with tempfile.TemporaryDirectory() as d:
            x = (np.random.default_rng(1).normal(0, .1, (30000, 2)) * 2 ** 23).astype(np.int32) * 256
            sf.write(os.path.join(d, "a.wav"), x, 48000, subtype="PCM_24")
            sf.write(os.path.join(d, "f.wav"), x / 2 ** 31, 48000, subtype="FLOAT")       # (FLAC can't hold it: left alone)
            before = sf.read(os.path.join(d, "a.wav"), dtype="int32")[0]
            self.assertEqual(slim_studio.to_lossless(d)[0], 1)
            self.assertEqual(sorted(os.listdir(d)), ["a.flac", "f.wav"])
            self.assertTrue(np.array_equal(before, sf.read(os.path.join(d, "a.flac"), dtype="int32")[0]))


if __name__ == "__main__":
    unittest.main()
