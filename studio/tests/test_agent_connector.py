"""23 Dec (MooNxShaDoOW: "can we make beat lab accessible by agents ?"). The real app server with a stand-in engine, the real connector
started as an agent app starts it, and a real MCP client."""
import importlib.util
import _socket
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from http.server import ThreadingHTTPServer

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONNECTOR = os.path.join(STUDIO, "agent_connector.py")
HAS_MCP = subprocess.run([sys.executable, "-c", "import mcp.server.mcpserver"], capture_output=True).returncode == 0


def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def http(port, path, data=None, **headers):
    """One plain request to this PC (the tests' internet guard blocks the usual way). -> the status code"""
    h = dict({"Host": f"127.0.0.1:{port}", "Connection": "close"}, **headers)
    body = data or b""
    with socket.socket() as c:
        c.settimeout(10)
        _socket.socket.connect(c, ("127.0.0.1", port))                        # (this test's own server, on this PC only)
        c.sendall((f"{'GET' if data is None else 'POST'} {path} HTTP/1.0\r\n" + "".join(f"{k}: {v}\r\n" for k, v in h.items())
                   + f"Content-Length: {len(body)}\r\n\r\n").encode() + body)
        got = b""
        while b"\r\n" not in got:
            more = c.recv(4096)
            if not more:
                break
            got += more
    return int(got.split()[1])


class Agent:
    """A small MCP client over stdio (plain JSON lines), so the test needs nothing but Python."""

    def __init__(self, port):
        self.p = subprocess.Popen([sys.executable, CONNECTOR], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  text=True, encoding="utf-8", env=dict(os.environ, BEATLAB_PORT=str(port)))
        self.i = 0
        self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.p.stdin.flush()

    def ask(self, method, params):
        self.i += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.i, "method": method, "params": params}) + "\n")
        self.p.stdin.flush()
        while True:
            d = json.loads(self.p.stdout.readline())
            if d.get("id") == self.i:
                return d["result"]

    def __call__(self, tool, **a):
        return json.loads(self.ask("tools/call", {"name": tool, "arguments": a})["content"][0]["text"])

    def close(self):
        self.p.stdin.close()
        self.p.wait(10)
        self.p.stdout.close()


@unittest.skipUnless(HAS_MCP, "needs the mcp package")
class Connector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        cls.app = A = load("beatlab_app_under_test", os.path.join(STUDIO, "app", "studio_app.py"))
        for k in ("HISTORY_FILE", "ALBUMS_FILE", "SETTINGS_FILE"):
            setattr(A, k, os.path.join(cls.d, k + ".json"))
        beats, logs = os.path.join(cls.d, "beats"), os.path.join(cls.d, "logs")
        for p in (beats, os.path.join(logs, "sessions"), os.path.join(logs, "projects")):
            os.makedirs(p)
        cls.beats, cls.hold, cls.seen = beats, threading.Event(), []
        cls.hold.set()

        def run(text, *_):
            cls.seen.append(text)
            cls.hold.wait(20)
            n = f"Trap_140BPM_Fm_Hook1@40s_Hook2@{100 + len(cls.seen)}s.mp3"
            open(os.path.join(beats, n), "wb").write(b"x")
            open(os.path.join(logs, "sessions", n[:-4] + ".txt"), "w").write("Head of Quality: 8.5/10 - biggest fix: more bass\n" + "line\n" * 2000)
            return f"SUCCESS\nHead of Quality: 8.5/10 - biggest fix: more bass\nfile: {n}\nlength: 3:30\nverdict: GOOD (9/10)\nWARNING (tell the user): a test\n"
        info = {"ok": True, "genre": "trap", "bpm": 140, "key": "Fm", "sections": [["intro", 0, 13]], "kit": "classic", "808": "made", "reroll": True,
                "parts": [{"part": "lead", "inst": "piano", "db": 0}, {"part": "bass", "inst": "808", "db": 0}, {"part": "hats", "inst": None, "db": 0}],
                "own": {"lead": ["piano", "flute"]}, "choices": {"melodic": [{"id": "flute", "name": "flute"}], "bass": [{"id": "808", "name": "808"}],
                                                                "kit": [{"id": "hard", "name": "hard"}], "808": []}}
        A.STATE.update(S=types.SimpleNamespace(_studio_sync=run, _STAGE={}, _CALIB={}, _JOB={"id": 0}, mixer_info=lambda f: info),
                       paths=types.SimpleNamespace(BEATS_DIR=beats, LOG_DIR=logs), loading=False, load_error="")
        A.LOAD_GO.set()
        A.catalog = lambda: {"ready": True, "genres": ["trap", "r&b"], "moods": ["dark"], "by_genre": {"trap": ["piano"]},
                             "instruments": [{"family": "Keys", "items": ["piano", "grand piano"]}]}
        A._tag_state = lambda: {"on": True, "own": ""}
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), A.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.port = cls.srv.server_address[1]
        cls.ai = Agent(cls.port)

    @classmethod
    def tearDownClass(cls):
        cls.hold.set()
        cls.ai.close()
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_1_tools_are_described(self):
        ts = {t["name"]: t for t in self.ai.ask("tools/list", {})["tools"]}
        self.assertGreaterEqual(len(ts), 14)
        for n, t in ts.items():
            self.assertGreater(len(t.get("description") or ""), 60, n)
        self.assertIn("genre", ts["make_beat"]["inputSchema"]["required"])
        self.assertFalse([n for n in ts if "delete" in n or "shutdown" in n])

    def test_2_make_wait_report(self):
        r = self.ai("make_beat", genre="Trap", moods=["dark"], instruments=["Piano"], bpm=140, key="F minor", best_quality=True)
        self.assertEqual(r["sent"], "make a dark trap beat with piano, 140 bpm, in F minor, best quality")
        w = self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        b = w["result"]["beats"][0]
        self.assertEqual((b["head_of_quality"], b["biggest_fix"]), (8.5, "more bass"))
        self.assertEqual(w["result"]["warnings"], ["a test"])
        self.assertEqual(self.ai("list_beats")["beats"][0]["file"], b["file"])
        rep = self.ai("beat_report", file=b["file"][:-4])
        self.assertIn("more", rep)
        self.assertIn("8.5/10", rep["report"])

    def test_3_wrong_names_are_explained_and_nothing_is_sent(self):
        n = len(self.seen)
        for t, a in (("make_beat", {"genre": "polka"}), ("make_beat", {"genre": "trap", "instruments": ["pian"]}), ("make_beat", {"genre": "trap", "bpm": 900}),
                     ("make_beat", {"genre": "trap", "key": "H; stop"}), ("beat_like_song", {"link": "file:///C:/x"}), ("ask_studio", {"request": 'mixer edit {"a":1}'}),
                     ("change_beat", {"instruments": {"lead": "banjo"}}), ("change_beat", {"mute": ["choir"]}), ("beat_report", {"file": "..\\..\\secret.mp3"}),
                     ("save_users_rating", {"file": "", "score": 9})):
            r = self.ai(t, **a)
            self.assertFalse(r["ok"], (t, r))
            self.assertGreater(len(r["why"]), 10)
        time.sleep(0.3)
        self.assertEqual(len(self.seen), n)

    def test_4_change_and_export(self):
        r = self.ai("change_beat", instruments={"lead": "flute"}, volumes_db={"hats": -50}, new_part=["lead"], drum_kit="hard")
        self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        d = json.loads(self.seen[-1][len("mixer edit "):])
        self.assertEqual(d["changes"], {"inst": {"lead": "flute"}, "volume": {"hats": -30.0}, "reroll": ["lead"], "kit": "hard"})
        self.assertIn(d["beat"], os.listdir(self.beats))
        r = self.ai("export_beat", what=["midi"])
        self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        self.assertEqual(json.loads(self.seen[-1][len("pro export "):])["what"], ["midi"])

    def test_5_the_users_job_is_his(self):
        self.hold.clear()
        try:
            self.assertEqual(http(self.port, "/api/run", json.dumps({"text": "make his beat"}).encode()), 200)
            r = self.ai("make_beat", genre="trap")
            self.assertEqual((r["state"], r["place_in_queue"]), ("waiting in the queue", 1))
            w = self.ai("wait_for_beats", seconds=1)
            self.assertEqual((w["state"], w["request"]), ("still working", "make his beat"))
            self.assertIn("by the user", self.ai("stop_job")["why"])
            self.assertFalse(self.app.JOB["stopping"])
        finally:
            self.hold.set()
        for _ in range(3):
            w = self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"] + 1)
        self.assertNotIn("still_to_come", w)

    def test_6_it_can_stop_its_own(self):
        self.hold.clear()
        try:
            self.ai("make_beat", genre="trap")
            self.assertTrue(self.ai("stop_job")["stopped"])
            self.assertTrue(self.app.JOB["stopping"])
        finally:
            self.hold.set()
        self.ai("wait_for_beats")

    def test_7_web_pages_are_kept_out(self):
        for h, code in (({}, 200), ({"Origin": f"http://127.0.0.1:{self.port}"}, 200), ({"Origin": "https://evil.example"}, 403), ({"Origin": "null"}, 403),
                        ({"Origin": "http://127.0.0.1.evil.example"}, 403), ({"Host": "evil.example"}, 403)):
            for data in (None, b"{}"):
                got = http(self.port, "/api/" + ("ping" if data is None else "queue"), data, **h)
                self.assertEqual(got, code, (h, data))

    def test_8_closed_beat_lab(self):
        ai = Agent(1)
        try:
            self.assertFalse(ai("beat_lab_status")["open"])
            self.assertIn("isn't open", ai("make_beat", genre="trap")["why"])
        finally:
            ai.close()


class ConnectApps(unittest.TestCase):
    def setUp(self):
        self.C = load("connect_agents_under_test", os.path.join(STUDIO, "connect_agents.py"))
        self.f = os.path.join(tempfile.mkdtemp(), "claude_desktop_config.json")

    def read(self):
        return json.loads(open(self.f, "rb").read().decode("utf-8-sig"))

    def test_adds_keeps_the_rest_and_undoes(self):
        was = {"mcpServers": {"photocraft": {"command": "x", "env": {"KEY": "s"}}}, "theme": "نص"}
        open(self.f, "wb").write(b"\xef\xbb\xbf" + json.dumps(was).encode())
        self.assertEqual(self.C.change(self.f), "added")
        d = self.read()
        self.assertEqual(d["mcpServers"].pop("beat-lab")["args"], [CONNECTOR])
        self.assertEqual(d, was)
        self.assertTrue(open(self.f, "rb").read().startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.C.change(self.f), "already there")
        self.assertEqual(len([x for x in os.listdir(os.path.dirname(self.f)) if x.endswith(".bak")]), 1)
        self.assertEqual(self.C.change(self.f, remove=True), "removed")
        self.assertEqual(self.read(), was)

    def test_new_and_broken_files(self):
        self.assertEqual(self.C.change(self.f), "added")
        open(self.f, "w").write("{ broken")
        with self.assertRaises(ValueError):
            self.C.change(self.f)
        self.assertEqual(open(self.f).read(), "{ broken")

    def test_the_bat_is_safe(self):
        b = open(os.path.join(STUDIO, "connect_agents.bat"), "rb").read()
        b.decode("ascii")
        self.assertEqual(b.count(b"\n"), b.count(b"\r\n"))
        self.assertNotIn(b"powershell", b.lower())


if __name__ == "__main__":
    unittest.main()
