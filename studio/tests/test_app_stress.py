"""23 Dec: the window's own server under pressure (many requests at once, Stop, broken requests, saving together). A pretend engine, a temp folder."""
import collections, http.client, importlib, json, os, shutil, sys, tempfile, threading, time, types, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "app")):
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, HERE)
import _setup  # noqa: E402,F401

class Engine:
    def __init__(self):
        self._JOB, self._STAGE, self._CALIB, self.wait, self.now, self.most, self.done = {"id": 0}, {"t_marks": []}, {}, .001, 0, 0, []

    def _studio_sync(self, text, a, b):
        self.now += 1
        self.most = max(self.most, self.now)
        me, t0 = self._JOB["id"], time.time()
        while time.time() - t0 < self.wait and self._JOB["id"] == me:
            time.sleep(.001)
        self.now -= 1
        self.done.append(text)
        if "boom" in text:
            raise RuntimeError("boom")
        return "stopped" if self._JOB["id"] != me else f"SUCCESS\nfile: {text}"


class AppStress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.A = A = importlib.import_module("studio_app")
        cls.tmp = tempfile.mkdtemp()
        cls.keep = {k: getattr(A, k) for k in ("HISTORY_FILE", "ALBUMS_FILE", "SETTINGS_FILE", "PEAKS_DIR", "SETTINGS")}
        cls.state = dict(A.STATE)
        for k, v in (("HISTORY_FILE", "h.json"), ("ALBUMS_FILE", "a.json"), ("SETTINGS_FILE", "s.json"), ("PEAKS_DIR", "peaks")):
            setattr(A, k, os.path.join(cls.tmp, v))
        A.SETTINGS = dict(A.DEFAULTS)
        cls.bd, lg = os.path.join(cls.tmp, "beats"), os.path.join(cls.tmp, "logs")
        os.makedirs(cls.bd), os.makedirs(os.path.join(lg, "sessions"))
        cls.S = Engine()
        A.STATE.update(paths=types.SimpleNamespace(BEATS_DIR=cls.bd, LOG_DIR=lg, FFMPEG="ffmpeg", SEARCH_DIRS=[cls.bd], CFG={}), S=cls.S, loading=False)
        cls.env = os.environ.get("BEATS_DIR")
        cls.srv = A.Server(("127.0.0.1", 0), A.H)
        cls.crash = []
        cls.srv.handle_error = lambda *a: cls.crash.append(repr(sys.exc_info()[1]))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(), cls.srv.server_close()
        for k, v in cls.keep.items():
            setattr(cls.A, k, v)
        cls.A.STATE.clear(), cls.A.STATE.update(cls.state)
        os.environ.pop("BEATS_DIR", None)
        if cls.env is not None:
            os.environ["BEATS_DIR"] = cls.env
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ask(self, how, path, body=None, head=None):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_address[1], timeout=20)
        try:
            c.request(how, path, body if body is None or isinstance(body, bytes) else json.dumps(body), head or {})
            r = c.getresponse()
            return r.status, r.read()
        finally:
            c.close()

    def together(self, jobs):
        bad = []

        def run(f):
            try:
                f()
            except Exception as e:
                bad.append(repr(e))
        ts = [threading.Thread(target=run, args=(f,)) for f in jobs]
        [t.start() for t in ts], [t.join() for t in ts]
        self.assertEqual(bad, [])

    def calm(self):
        for _ in range(3000):
            with self.A.JOB_LOCK:   # (a request on its way from the queue to its start is in neither: 25 Dec, 1 run in 5 looked right then)
                if not self.A.JOB["running"] and not self.A.QUEUE:
                    return
            time.sleep(.01)
        self.fail("the queue never emptied")

    def test_many_requests_none_lost_one_at_a_time(self):
        self.S.done.clear()
        blind, stop = [], []

        def watch():
            while not stop:
                d = json.loads(self.ask("GET", "/api/status")[1])
                if d["last"] and d["last"]["card"] is None:
                    blind.append(1)
        w = threading.Thread(target=watch)
        w.start()
        want = [f"u{u}q{i}" + (" boom" if i % 7 == 0 else "") for u in range(8) for i in range(15)]
        self.together([lambda u=u: [self.ask("POST", "/api/run", {"text": t, "queue": True}) for t in want if t.startswith(f"u{u}q")] for u in range(8)])
        self.calm()
        stop.append(1), w.join()
        self.assertEqual(collections.Counter(self.S.done), collections.Counter(want))
        self.assertEqual((self.S.most, blind), (1, []))

    def test_stop_keeps_the_users_own_song(self):
        self.S.wait = 5
        self.ask("POST", "/api/run", {"text": "x"})
        time.sleep(.1)
        for n in ("My own song.mp3", "Trap_140BPM_Dm_Hook1@30s_Hook2@90s.mp3"):
            with open(os.path.join(self.bd, n), "wb") as f:
                f.write(b"x")
        self.ask("POST", "/api/stop", {}, {"Origin": f"http://127.0.0.1:{self.srv.server_address[1]}"})
        self.calm()
        self.S.wait = .001
        self.assertEqual([n for n in os.listdir(self.bd) if n.endswith(".mp3")], ["My own song.mp3"])

    def test_request_as_the_engine_gets_ready(self):
        A = self.A

        class Gap(dict):
            def __getitem__(s, k):
                if k == "loading" and s.pop("armed", False):
                    s["loading"] = False
                    A._next_in_queue()
                    return True
                return dict.__getitem__(s, k)
        old, A.STATE = A.STATE, Gap(A.STATE, armed=True, loading=True)
        try:
            self.ask("POST", "/api/run", {"text": "late"})
            self.calm()
        finally:
            A.STATE = old
        self.assertIn("late", self.S.done)

    def test_broken_requests_get_an_answer(self):
        self.crash.clear()
        for p in ("run", "queue", "stop", "reveal", "open", "rate", "settings", "album", "lyrics", "mixer/preset", "mixer/save", "mine/save", "nothing"):
            for b in (b"[1]", b"null", b"5", b"{bad", b"\xff", b"", b'{"text":7,"files":5,"parts":[],"score":NaN,"name":{},"path":[]}'):
                if p == "run" and b.startswith(b'{"text'):
                    continue
                self.assertTrue(self.ask("POST", "/api/" + p, b)[0], (p, b))
        self.assertTrue(self.ask("POST", "/api/run", b"", {"Content-Length": "abc"})[0])
        self.assertEqual(self.crash, [])
        self.assertEqual(self.ask("POST", "/api/rate", b'{"file":"x.mp3","score":NaN}')[0], 400)
        for b in (b"{bad", b"[1]", b"\xff", b"5"):
            code, said = self.ask("POST", "/api/settings", b)[:2]
            self.assertEqual((code, json.loads(said)["ok"]), (400, False), b)
        self.assertEqual(self.ask("POST", "/api/settings", b"", {"Content-Length": str(17 << 20)})[0], 413)

    def test_open_opens_only_what_was_asked(self):
        _setup.OPENED.clear()
        for b in ({}, {"path": ""}, {"path": "  "}, {"path": None}):
            self.assertFalse(json.loads(self.ask("POST", "/api/open", b)[1])["ok"], b)
        self.assertEqual(_setup.OPENED, [])
        self.assertTrue(json.loads(self.ask("POST", "/api/open", {"what": "beats"})[1])["ok"])
        self.assertEqual(len(_setup.OPENED), 1)

    def test_every_beat_shows_its_genre(self):
        ns = ["LoFi_82BPM_B_NoHook_rev.mp3", "Trap_140BPM_Dm_Hook1@30s_rev.mp3", "UKDrill_144BPM_A#m_Hook1@40s_Hook2@117s_mix_062125.mp3", "BoomBap_90BPM_Am_NoHook.mp3", "RB_80BPM_Am_Hook1@30s_Hook2@90s_061212.mp3"]
        for n in ns:
            with open(os.path.join(self.bd, n), "wb") as f:
                f.write(b"x")
        try:
            got = {b["name"]: (b["kind"], b.get("genre")) for b in self.A._list_beats()}
            self.assertEqual({b["name"]: b.get("parent") for b in self.A._list_beats()}[ns[2]], "drill")
            self.assertEqual([got[n] for n in ns], [("beat", g) for g in ("lo-fi", "trap", "uk drill", "boom bap", "r&b")])
        finally:
            for n in ns:
                os.remove(os.path.join(self.bd, n))

    def test_ranges(self):
        data = os.urandom(5003)
        with open(os.path.join(self.bd, "r.mp3"), "wb") as f:
            f.write(data)
        try:
            for h, code, want in (("bytes=0-9", 206, data[:10]), ("bytes=-50", 206, data[-50:]), ("bytes=5000-", 206, data[5000:]), ("bytes=9999-", 416, b""), ("bytes=x", 200, data)):
                self.assertEqual(self.ask("GET", "/api/audio?f=r.mp3", None, {"Range": h}), (code, want), h)
        finally:
            os.remove(os.path.join(self.bd, "r.mp3"))

    def test_a_file_is_closed_before_it_is_sent(self):
        """Who has the last byte may rename or delete the beat at once."""
        p, moved = os.path.join(self.bd, "sent.mp3"), []

        class Out:
            def write(s, data):
                os.replace(p, p + ".renamed")                                 # Windows refuses this while the app has the file open
                os.replace(p + ".renamed", p)
                moved.append(len(data))
        for head, n in (({}, 5000), ({"Range": "bytes=0-99"}, 100)):
            with open(p, "wb") as f:
                f.write(b"x" * 5000)
            h = types.SimpleNamespace(headers=head, wfile=Out(), send_response=lambda c: None, send_header=lambda *x: None, end_headers=lambda: None,
                                      send_error=lambda c: self.fail(f"error {c}: the file was still open"))
            self.A.H._file(h, p)
            self.assertEqual(moved.pop(), n)
        os.remove(p)

    def test_saving_together_loses_nothing(self):
        def one(u):
            for i in range(12):
                for p, b in (("settings", {"album": f"a{i}"}), ("rate", {"file": f"f{u}_{i}.mp3", "score": 7}), ("lyrics", {"f": "r.mp3", "parts": {"0": "w"}})):
                    self.assertTrue(json.loads(self.ask("POST", "/api/" + p, b)[1])["ok"], p)
        self.together([lambda u=u: one(u) for u in range(6)])
        with open(os.path.join(self.tmp, "logs", "benchmark", "my_scores.jsonl")) as f:
            self.assertEqual(sum('"f' in x and "_" in json.loads(x)["file"] for x in f), 72)


if __name__ == "__main__":
    unittest.main()
