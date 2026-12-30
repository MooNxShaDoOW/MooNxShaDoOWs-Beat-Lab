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
from unittest import mock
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
                "own": {"lead": ["piano", "flute"], "kit": ["classic", "hard"], "bass": ["808"]}, "own_drums": {}, "choices": {"drums": {"kick": [{"id": "my_boom", "name": "Boom"}]}, "my808": [], "melodic": [{"id": "flute", "name": "flute"}], "bass": [{"id": "808", "name": "808"}],
                                                                "kit": [{"id": "hard", "name": "hard"}], "808": []}}
        def notes(f, part):
            if part != "lead":
                raise ValueError("no such part")
            sec = lambda i, name, hooks, ns: {"i": i, "name": name, "at": 0, "bars": 8, "hooks": hooks, "sum": 70 + i, "keys": [[0, 5, 8]], "notes": ns}
            return {"ok": True, "part": part, "name": "piano", "key": "Fm", "lo": 48, "hi": 84, "mono": False, "bar": 1.714, "sections": [sec(0, "verse1", 0, []), sec(2, "hook1", 2, [[0.0, 65, 0.4], [0.5, 68, 0.4]])]}
        A.STATE.update(S=types.SimpleNamespace(part_notes=notes, _studio_sync=run, _STAGE={}, _CALIB={}, _JOB={"id": 0}, mixer_info=lambda f: info),
                       paths=types.SimpleNamespace(BEATS_DIR=beats, LOG_DIR=logs, FFMPEG="ffmpeg"), loading=False, load_error="")
        A.LOAD_GO.set()
        A.catalog = lambda: {"ready": True, "genres": ["trap", "r&b"], "moods": ["dark"], "styles": {"trap": [{"name": "detroit", "say": "x"}]}, "by_genre": {"trap": ["piano"]},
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
        self.assertEqual((rep["head_of_quality"], rep["biggest_fix"]), (8.5, "more bass"))
        self.assertLess(len(json.dumps(rep)), 5000)
        self.assertIn("8.5/10", self.ai("beat_report", file=b["file"], full=True)["report"])

    def test_2b_other_names_for_a_setting_are_understood(self):
        """An AI app wrote tempo, verse_length, exclude and vibe: all four were lost without a word, and the beat was made without them."""
        r = self.ai("make_beat", genre="trap", tempo=180, key="C# minor", length_seconds=180, verse_length=12, hooks=4, instruments=["piano"], exclude=["bass", "vocals", "drums"], vibe="dark factory")
        self.assertEqual(r["sent"], "make a dark trap beat with piano, 180 bpm, in C# minor, 12 bar verses, 4 hooks, 180 seconds long, no bass, no drums")
        self.assertIn("dark factory", r["good_to_know"])
        r = self.ai("make_beat", genre="trap", beatsPerMinute="90 BPM", duration="3 minutes", without="bass and drums", mood="dark, dark", instrument="Piano")
        self.assertEqual(r["sent"], "make a dark trap beat with piano, 90 bpm, 180 seconds long, no bass, no drums")
        r = self.ai("make_beat", genre="trap", bpm=100, tempo=140, loudness="very")
        self.assertEqual(r["sent"], "make a trap beat, 100 bpm")                # the setting's own name wins, and the rest is told
        self.assertIn("tempo: 140", r["not_used"])
        self.assertIn("loudness: very", r["not_used"])
        self.assertNotIn("not_used", self.ai("make_beat", genre="trap"))      # (nothing sticks from the call before)
        r = self.ai("make_beat", genre="trap", vibe="medieval cathedral")
        self.assertEqual(r["sent"], "make a trap beat")
        self.assertIn("medieval cathedral", r["good_to_know"])
        self.assertFalse(self.ai("make_beat", genre="trap", tempo=400)["ok"])
        self.assertFalse(self.ai("make_beat", genre="trap", verse_length=45)["ok"])
        self.assertIn("more", self.ai("beat_report", filename=self.ai("list_beats")["beats"][0]["file"]))

    def test_2c_every_name_leads_to_a_real_setting(self):
        C = load("connector_names", CONNECTOR)
        sets = {n: set(C.mcp._tool_manager.get_tool(n).fn_metadata.arg_model.model_fields) for n in ("make_beat", "change_beat", "adjust_beat", "beat_report", "compare_beats", "beat_like_song", "remix_song", "ask_studio")}
        self.assertFalse(set(C.OTHER_NAMES) - set().union(*sets.values()))
        names = [o for v in C.OTHER_NAMES.values() for o in v.split()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual([C._whole("length", v) for v in ("3:20", "3 min", "180", 139.6, "soon")], [200, 180, 180, 140, "soon"])
        self.assertEqual(C._whole("length_minutes", 2), 120)
        self.assertEqual(set(C.SOUNDS_OUT), {"piano", "guitar", "strings", "organ", "choir", "flute", "bells", "pad"})
        ins = ["piano", "organ", "marimba", "kalimba", "steel drum", "bowed bass", "electric piano", "synth pad", "tubular bells", "pan flute"]
        cat = {"genres": ["pop"], "styles": {}, "moods": [], "instruments": [{"items": ins}]}
        with mock.patch.object(C, "_choices", return_value=cat), mock.patch.object(C, "_send", side_effect=lambda t: {"sent": t}):
            for i in ins:                                                     # "no bass" was refused with a marimba: its "ba"
                for x in C.LEAVE_OUT:
                    a = json.loads(C.make_beat("pop", instruments=[i], leave_out=[x]))
                    clash = {"piano": "piano", "electric piano": "piano", "organ": "organ", "synth pad": "pad", "tubular bells": "bells", "pan flute": "flute"}.get(i) == x
                    self.assertEqual("sent" not in a, clash, (i, x, a))
        self.assertEqual(C._pick("lo-fi hip hop", ["lo-fi", "hip hop"], "a genre"), ["lo-fi"])
        self.assertEqual(C._pick("Synthesizer", ["piano", "synth lead"], "an instrument"), ["synth lead"])

    def test_3_wrong_names_are_explained_and_nothing_is_sent(self):
        n = len(self.seen)
        for t, a in (("make_beat", {"genre": "polka"}), ("make_beat", {"genre": "trap", "instruments": ["pian"]}), ("make_beat", {"genre": "trap", "bpm": 900}),
                     ("make_beat", {"genre": "trap", "key": "H; stop"}), ("make_beat", {"genre": "trap", "length_seconds": 9}),
                     ("make_beat", {"genre": "trap", "hooks": 0, "hook_early": True}), ("make_beat", {"genre": "trap", "instruments": ["piano"], "leave_out": ["piano"]}),
                     ("adjust_beat", {"make_it": ["darker", "brighter"]}), ("adjust_beat", {"make_it": ["purple"]}), ("compare_beats", {"files": ["", ""]}),
                     ("cancel_waiting", {"request": "make his beat"}), ("how_to_use", {"topic": "cooking"}), ("beat_like_song", {"link": "file:///C:/x"}), ("ask_studio", {"request": 'mixer edit {"a":1}'}),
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
        r = self.ai("change_beat", new_part=["drums"], make_it=["darker", "more bass"], how_much="a little")
        self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        self.assertEqual(json.loads(self.seen[-1][len("mixer edit "):])["changes"], {"reroll": ["drums"], "quick": "a little darker, a little more bass"})
        r = self.ai("export_beat", what=["midi"])
        self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        self.assertEqual(json.loads(self.seen[-1][len("pro export "):])["what"], ["midi"])

    def test_4a_several_parts_own_sounds_and_notes(self):
        send = lambda **a: (self.ai("wait_for_beats", finished_jobs_before=self.ai("change_beat", **a)["finished_jobs_before"]), json.loads(self.seen[-1][len("mixer edit "):])["changes"])[1]
        self.assertEqual(send(instruments={"lead": "other"}, drum_kit="other", new_part=["drums"]), {"inst": {"lead": "flute"}, "kit": "hard", "reroll": ["drums"]})
        self.assertEqual(self.ai("beat_parts")["users_own_drums"], {"kick": ["Boom"]})
        self.assertEqual(send(own_drums={"kick": "boom"}), {"drums": {"kick": "my_boom"}})
        self.assertEqual(send(own_drums={"kick": ""}), {"drums": {"kick": ""}})
        d = self.ai("beat_notes", part="Lead")
        self.assertEqual((d["section"], d["in_every_hook"], d["scale"], d["notes"]), (2, True, ["C", "F", "G#"], [[0, 0.0, 65, 0.4], [1, 0.5, 68, 0.4]]))
        self.assertEqual(self.ai("beat_notes", part="lead", section=0)["notes"], [])
        self.assertEqual(send(notes={"lead": {"2": {"set": [[1, 0.5, 72, 0.4]]}}}), {"notes": {"lead": {"2": {"set": [[1, 0.5, 72, 0.4]], "del": [], "add": [], "sum": 72}}}})
        n = len(self.seen)
        for a in ({"instruments": {"bass": "other"}}, {"own_drums": {"snare": "Boom"}}, {"notes": {"lead": {"1": {"del": [0]}}}}, {"notes": {"lead": {"2": {"sum": [1]}}}}, {"notes": {"pad": {"2": {"del": [0]}}}},
                  {"notes": {"lead": {"2": {"del": [0]}}}, "new_part": ["lead"]}, {"new_part": ["chords"]}):
            self.assertFalse(self.ai("change_beat", **a)["ok"], a)
        self.assertEqual(len(self.seen), n)

    def test_4b_export_to_sell(self):
        import pro_export as X
        got = []
        with mock.patch.object(X, "cover_save", lambda data, folder, ff: got.append((data, folder)) or "a" * 32):
            pic = os.path.join(self.d, "my cover.png")
            with open(pic, "wb") as fh:
                fh.write(b"picture")
            r = self.ai("export_beat", what=["louder", "notag"], title="Night Drive", cover=pic)
            self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        d = json.loads(self.seen[-1][len("pro export "):])
        self.assertEqual((sorted(d["what"]), d["title"], d["cover"]), (["loud", "notag"], "Night Drive", "a" * 32))
        self.assertEqual(got, [(b"picture", os.path.join(self.d, "logs", "covers"))])
        r = self.ai("export_beat", title="Just a name")                       # a title needs an MP3 it goes into
        self.ai("wait_for_beats", finished_jobs_before=r["finished_jobs_before"])
        self.assertEqual(json.loads(self.seen[-1][len("pro export "):])["what"], ["stems", "midi", "master", "mix", "mp3"])
        for bad in ("//other/pc/x.jpg", os.path.join(self.d, "HISTORY_FILE.json"), os.path.join(self.d, "none.jpg")):
            self.assertIn("JPG or PNG file on this PC", self.ai.ask("tools/call", {"name": "export_beat", "arguments": {"cover": bad}})["content"][0]["text"])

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
        w = self.ai("wait_for_beats", all_done=True)                          # (his and its own, however busy the PC is)
        self.assertEqual([x["request"] for x in w["results"]][-2:], ["make his beat", "make a trap beat"])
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

    def test_61_everything_the_user_can_ask_for_has_a_field(self):
        r = self.ai("make_beat", genre="RnB", hooks=0, length_seconds=120, verse_bars=8, leave_out=["drums", "Producer tag"])
        self.assertEqual(r["sent"], "make a r&b beat, 8 bar verses, no hooks, 120 seconds long, no drums, no producer tag")
        self.assertEqual(self.ai("make_beat", genre="Detroit")["sent"], "make a detroit beat")
        b = self.ai("list_beats", limit=1)["beats"][0]["file"]
        self.assertEqual(self.ai("adjust_beat", make_it=["darker", "space for vocals"], file=b, how_much="a little")["sent"],
                         f"make it a little darker, a little space for my vocals {b}")
        self.ai("wait_for_beats", all_done=True)

    def test_62_no_result_is_ever_missed(self):
        self.ai("wait_for_beats", all_done=True)
        self.hold.clear()
        try:
            for _ in range(4):
                self.ai("make_beat", genre="trap")
        finally:
            self.hold.set()
        w = self.ai("wait_for_beats", all_done=True)
        self.assertEqual(len(w["results"]), 4)
        self.assertEqual(len({x["beats"][0]["file"] for x in w["results"]}), 4)
        self.assertIn("nothing new", self.ai("wait_for_beats")["note"])

    def test_63_it_takes_back_only_its_own_waiting_requests(self):
        self.hold.clear()
        try:
            self.ai("make_beat", genre="trap")
            http(self.port, "/api/run", json.dumps({"text": "make his beat", "queue": True}).encode())
            self.ai("make_beat", genre="trap", moods=["dark"])
            r = self.ai("cancel_waiting")
            self.assertEqual((r["cancelled"], r["queue"]), (["make a dark trap beat"], ["make his beat"]))
        finally:
            self.hold.set()
        self.ai("wait_for_beats", all_done=True)

    def test_631_the_same_words_are_not_the_same_request(self):
        """30 Dec, an outside review: the user asked for exactly what the AI app had asked for before - it is still the user's."""
        said = self.ai("make_beat", genre="trap")["sent"]
        self.ai("wait_for_beats", all_done=True)
        self.hold.clear()
        try:
            for _ in range(2):
                http(self.port, "/api/run", json.dumps({"text": said, "queue": True}).encode())
            self.assertIn("by the user", self.ai("stop_job")["why"])
            self.assertFalse(self.app.JOB["stopping"])
            self.ai("make_beat", genre="trap")
            r = self.ai("cancel_waiting")
            self.assertEqual((r["cancelled"], r["queue"]), ([said], [said]))
            self.assertEqual([x.by for x in self.app.QUEUE], [""], "the user's stays")
            n = self.app.JOB["n"]
            self.assertEqual(http(self.port, "/api/stop", json.dumps({"n": n - 1}).encode()), 409)   # (a job that is over)
            self.assertFalse(self.app.JOB["stopping"])
            body = lambda **d: json.dumps(d).encode()
            for path, d in (("/api/stop", {}), ("/api/stop", {"n": n, "by": "another"}), ("/api/queue", {"clear": True}), ("/api/queue", {"remove": 0})):   # a program asks for what isn't its own
                self.assertEqual(http(self.port, path, body(**d)), 403, (path, d))
            http(self.port, "/api/queue", body(remove_text=said))
            self.assertEqual((self.app.JOB["stopping"], len(self.app.QUEUE)), (False, 1))
            me = {"Origin": f"http://127.0.0.1:{self.port}"}                    # the window may
            http(self.port, "/api/queue", body(remove_text=said), **me)
            self.assertEqual(len(self.app.QUEUE), 0)
            import urllib.request
            st = self.app.H._json
            seen = []
            with mock.patch.object(self.app.H, "_json", lambda h, o, code=200: (seen.append(o), st(h, o, code))[1]):
                http(self.port, "/api/status")
            self.assertFalse({"by", "queue_by", "mine"} & set(seen[0]), "it tells nobody who asked")
            self.assertTrue(self.ai("stop_job", users_own_job_too=True)["stopped"])
        finally:
            self.hold.set()
        self.ai("wait_for_beats", all_done=True)

    def test_64_compare_and_the_best(self):
        fs = [b["file"] for b in self.ai("list_beats", limit=2, sort="best", min_score=8, genre="Trap")["beats"]]
        c = self.ai("compare_beats", files=fs)
        self.assertEqual((len(c["beats"]), c["first"]), (2, None))
        self.assertEqual(self.ai("list_beats", min_score=9)["found"], 0)

    def test_65_the_guide_is_true(self):
        g = self.ai("how_to_use")
        self.assertEqual(g["topics"], ["start", "recipes", "improve", "scores", "genres", "moods", "mistakes"])
        self.assertTrue(self.ai("how_to_use", topic="scores")["guide"].startswith("## scores"))
        ts = {t["name"]: t for t in self.ai.ask("tools/list", {})["tools"]}
        import re
        self.assertNotIn("<!--", g["guide"])
        for name, args in re.findall(r"\b([a-z]+(?:_[a-z]+)+)\(([^`]*?)\)", g["guide"]):            # every tool and every field it names exists
            self.assertIn(name, ts)
            for a in re.findall(r"(\w+)=", args):
                self.assertIn(a, ts[name]["inputSchema"]["properties"], (name, a))
        self.assertTrue(ts["list_beats"]["annotations"]["readOnlyHint"])
        self.assertFalse(ts["make_beat"]["annotations"]["readOnlyHint"])

    def test_66_a_real_report_becomes_fields(self):
        C = load("connector_under_test", CONNECTOR)
        d = C._read_report("Head of Quality: 6.5/10 - biggest fix: energy\nwhy: 94 BPM: the tempo you chose.\ncomposed: boom bap at 94\nTHE TEAM (each hears it):\n  Producer 7/10 - Hooks barely lift.\n"
                           "      + good\n      - flat\n  A&R 8/10 - ok.\n      + fine\nTEAM VERDICT 7.9/10 - x\nWhy it may sound bad (most important first):\n  - ENERGY - flat\n"
                           "What works:\n  + tone\nAI listening:\n  mix numbers: bass 53%\nTry next:\n  > Another take\n(AI)")
        self.assertEqual((d["head_of_quality"], d["team_average"], d["team"]["Producer"], d["team"]["A&R"]), (6.5, 7.9, {"score": 7.0, "complains": ["flat"]}, {"score": 8.0}))
        self.assertEqual(d["why"], "94 BPM: the tempo you chose.")
        self.assertEqual((d["problems"], d["works"], d["try_next"], d["numbers"]), (["ENERGY - flat"], ["tone"], ["Another take"], "bass 53%"))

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
