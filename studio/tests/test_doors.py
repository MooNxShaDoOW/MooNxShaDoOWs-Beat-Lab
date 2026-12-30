"""Three doors that stay shut: a doctored beat project, a path to somebody else's computer, another program's web page on this PC."""
import http.client
import importlib
import os
import pickle
import sys
import tempfile
import threading
import unittest
from unittest import mock

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(os.path.dirname(HERE), "app"), os.path.dirname(HERE), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
from _setup import studio  # noqa: E402
import composer as C  # noqa: E402


class Bad:
    """What a doctored file does: it names a function that runs when the file is opened."""
    def __init__(self, f, *a):
        self.f, self.a = f, a

    def __reduce__(self):
        return self.f, self.a


class Projects(unittest.TestCase):
    def setUp(self):
        self.S = studio()
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name
        m = mock.patch.object(self.S, "PROJECTS_DIR", self.d)
        m.start(), self.addCleanup(m.stop)

    def put(self, name, data):
        with open(os.path.join(self.d, name + ".pkl"), "wb") as fh:
            fh.write(data)

    def test_every_genre_opens_again(self):
        for g in ("trap", "g-funk", "pop"):
            s = C.compose(g, seed=7, duration=90, available=None, prefs={}, recent=[])
            s.tried = {"n": np.float64(1.5), "i": np.int32(3), "a": np.arange(4.0), "set": {1, 2}, "frozen": frozenset("ab"), "t": (1, None, True)}
            self.S._save_project("One", s, {"kit": "x"}, 8.5)
            pj = self.S._load_project("One.mp3")
            self.assertEqual((pj["grade"], pj["var"], pj["S"].notes, pj["S"].sections), (8.5, {"kit": "x"}, s.notes, s.sections))
            t = pj["S"].tried
            self.assertEqual((t["n"], t["i"], t["set"], t["frozen"], t["t"], list(t["a"])), (1.5, 3, {1, 2}, frozenset("ab"), (1, None, True), [0, 1, 2, 3]))

    def test_a_doctored_project_runs_nothing(self):
        flag = os.path.join(self.d, "flag")
        for bad in (Bad(os.mkdir, flag), Bad(exec, f"import os; os.mkdir({flag!r})"), Bad(getattr, C.Song, "__init__"), Bad(C.compose, "trap"),
                    Bad(np.load, "x.npy")):
            data = pickle.dumps({"v": 1, "S": bad})
            self.put("Bad", data)
            self.assertIsNone(self.S._load_project("Bad.mp3"))
            self.assertFalse(os.path.exists(flag))
        pickle.loads(pickle.dumps(Bad(os.mkdir, flag)))                       # (the proof that such a file is dangerous for an ordinary reader)
        self.assertTrue(os.path.exists(flag))

    def test_the_other_numpy_names(self):
        """Projects of a PC with numpy 1 open with numpy 2, and the other way round."""
        data = pickle.dumps({"v": 1, "S": np.float64(2.25)}, protocol=3)
        new, old = b"numpy._core.multiarray", b"numpy.core.multiarray"
        self.assertTrue(new in data or old in data)
        for d in (data.replace(new, old), data.replace(old, new)):
            self.put("Old", d)
            self.assertEqual(self.S._load_project("Old.mp3")["S"], 2.25)


class Paths(unittest.TestCase):
    def test_nobody_elses_computer_is_asked(self):
        S = studio()
        asked, real = [], os.path.isfile

        def isfile(p):
            asked.append(str(p))
            return False if str(p).startswith(("\\\\", "//")) else real(p)
        with mock.patch.object(os.path, "isfile", isfile):
            for p in ("\\\\evil.example\\x\\song.mp3", "//evil.example/x/song.mp3", "\\\\?\\UNC\\evil.example\\x\\song.mp3", "\\\\.\\pipe\\x.mp3",
                      '"\\\\evil.example\\x\\song.mp3"', ' "//evil.example/x/song.mp3" ', "/\\evil.example\\x\\song.mp3"):
                self.assertEqual(S.resolve_audio(p), "", p)
        self.assertEqual([a for a in asked if a.replace("/", "\\").startswith("\\\\")], [])

    def test_a_beats_folder_on_the_network_still_works(self):
        S = studio()
        nas = "\\\\nas\\music\\beats"
        with mock.patch.object(S, "SEARCH_DIRS", [nas]), mock.patch.object(S, "BEATS_DIR", nas), \
                mock.patch.object(os.path, "isfile", lambda p: p in (nas + "\\Trap.mp3", "\\\\nas\\music\\beats2\\Trap.mp3")), \
                mock.patch.object(os.path, "isdir", lambda p: False):
            self.assertEqual(S.resolve_audio(nas + "\\Trap.mp3"), nas + "\\Trap.mp3")
            self.assertEqual(S.resolve_audio("\\\\nas\\music\\beats2\\Trap.mp3"), "")
            self.assertEqual(S.resolve_audio(nas + "\\..\\beats2\\Trap.mp3"), "")

    def test_files_on_this_pc_still_work(self):
        S = studio()
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "a song.mp3")
            with open(f, "wb") as fh:
                fh.write(b"x")
            self.assertEqual(os.path.normcase(S.resolve_audio(f'"{f}"')), os.path.normcase(f))
            self.assertTrue(S.resolve_audio("\\\\?\\" + os.path.abspath(f)))


class OtherPages(unittest.TestCase):
    def test_only_this_window(self):
        A = importlib.import_module("studio_app")
        srv = A.Server(("127.0.0.1", 0), A.H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close), self.addCleanup(srv.shutdown)
        me = srv.server_address[1]

        def ask(path="/api/ping", **h):
            c = http.client.HTTPConnection("127.0.0.1", me, timeout=10)
            c.request("GET", path, headers={k.replace("_", "-"): v for k, v in h.items()})
            r = c.getresponse().status
            c.close()
            return r
        self.assertEqual([ask(), ask(Origin=f"http://127.0.0.1:{me}"), ask(Origin=f"http://localhost:{me}")], [200] * 3)
        for bad in (f"http://127.0.0.1:{me + 1}", "http://localhost", "http://127.0.0.1", f"https://127.0.0.1:{me}", f"http://127.0.0.1:{me}.evil.example", "http://[::1", "null", ""):
            self.assertEqual(ask(Origin=bad), 403, bad)
        self.assertEqual([ask(Sec_Fetch_Site=s, Sec_Fetch_Mode="no-cors") for s in ("same-origin", "none", "same-site", "cross-site")], [200, 200, 403, 403])
        self.assertEqual(ask("/", Sec_Fetch_Site="cross-site", Sec_Fetch_Mode="navigate"), 200)   # opening the window itself, from a link or the starter
        for d, code in (("document", 200), ("iframe", 403), ("frame", 403), ("embed", 403), ("object", 403)):
            self.assertEqual(ask("/", Sec_Fetch_Site="cross-site", Sec_Fetch_Mode="navigate", Sec_Fetch_Dest=d), code, d)
        for path in ("/", "/ui/app.js", "/api/ping", "/nothing"):             # no page can put this window inside itself, whatever the browser sends
            c = http.client.HTTPConnection("127.0.0.1", me, timeout=10)
            c.request("GET", path)
            r = c.getresponse()
            self.assertEqual((r.getheader("X-Frame-Options"), r.getheader("Content-Security-Policy")), ("DENY", "frame-ancestors 'none'"), path)
            c.close()


if __name__ == "__main__":
    unittest.main()
