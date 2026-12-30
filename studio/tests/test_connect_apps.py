"""Settings > Connect to an AI app: one entry in the app's own settings file, everything else in it letter for letter as it was. Only fake folders are used here.
The JavaScript check needs Node."""
import http.client
import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

import _setup

sys.path[:0] = [p for p in (_setup.STUDIO, os.path.join(_setup.STUDIO, "app")) if p not in sys.path]
import connect_agents as CA
import test_ui_works as W

ui = W.ui
SECRET = "sk-not-a-real-key"
FILES = {   # written by hand, by other programs, with other line breaks
    "two spaces": '{\n  "theme": "نص",\n  "mcpServers": {\n    "other": {\n      "command": "x",\n      "env": {"KEY": "%s"}\n    }\n  },\n  "n": 1.0,  "big": 1e5\n}\n' % SECRET,
    "tabs and Windows": '{\r\n\t"mcpServers": {\r\n\t\t"other": {"url": "https://a.example/mcp", "headers": {"A": "%s"}}\r\n\t},\r\n\t"x": [1,2 ,3]\r\n}' % SECRET,
    "one line": '{"mcpServers":{"a":{"command":"b"}},"k":"%s"}' % SECRET,
    "none yet": '{\n    "preferences": {"a": true}\n}\n',
    "an empty list": '{\n  "mcpServers": {}\n}',
    "nothing": "{}",
}


class Fake(unittest.TestCase):
    """A made-up Windows user; the name has spaces and other letters."""

    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = os.path.join(t.name, "Ali [1] علي 山田")
        roam, loc = os.path.join(self.home, "AppData", "Roaming"), os.path.join(self.home, "AppData", "Local")
        self.claude = os.path.join(roam, "Claude", "claude_desktop_config.json")
        self.store = os.path.join(loc, "Packages", "Claude_abc", "LocalCache", "Roaming", "Claude", "claude_desktop_config.json")
        self.lm = os.path.join(self.home, ".lmstudio", "mcp.json")
        for p in (roam, loc):
            os.makedirs(p)
        m = mock.patch.dict(os.environ, {"APPDATA": roam, "LOCALAPPDATA": loc, "USERPROFILE": self.home, "HOME": self.home})
        m.start(), self.addCleanup(m.stop)

    def put(self, path, text=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if text is not None:
            with open(path, "wb") as fh:
                fh.write(text.encode("utf-8"))

    def text(self, path):
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8")

    def copies(self, path):
        return sorted(x for x in os.listdir(os.path.dirname(path)) if x.endswith(".bak"))

    def states(self):
        return {a["app"]: a["state"] for a in CA.apps()}


class AnotherCopy(Fake):
    def test_the_entry_of_another_folder_stays(self):
        """Two Beat Labs on one PC: removing one doesn't disconnect the other. One whose folder is gone may be removed."""
        other = os.path.join(self.home, "Other", "agent_connector.py")
        self.put(other, "# there")
        self.put(self.lm, json.dumps({"mcpServers": {CA.NAME: {"command": "python", "args": [other]}}}))
        was = self.text(self.lm)
        self.assertIn("left alone", CA.change(self.lm, remove=True))
        self.assertEqual(self.text(self.lm), was)
        os.remove(other)
        self.assertEqual(CA.change(self.lm, remove=True), "removed")
        self.assertNotIn(CA.NAME, self.text(self.lm))


class OneEntry(Fake):
    def test_no_app_no_change(self):
        self.assertEqual(self.states(), {"Claude": "", "LM Studio": ""})
        with self.assertRaisesRegex(ValueError, "isn't on this PC"):
            CA.switch("LM Studio", True)
        self.assertFalse(os.path.exists(self.lm))

    def test_an_app_without_a_file_gets_one(self):
        self.put(self.lm)
        self.assertEqual(self.states()["LM Studio"], "off")
        CA.switch("LM Studio", True)
        self.assertEqual(json.loads(self.text(self.lm)), {"mcpServers": {"beat-lab": CA.entry()}})
        self.assertEqual((self.states(), self.copies(self.lm)), ({"Claude": "", "LM Studio": "on"}, []))

    def test_everything_else_stays_letter_for_letter(self):
        for name, was in FILES.items():
            with self.subTest(name):
                self.put(self.claude, was)
                CA.switch("Claude", True)
                now, d = self.text(self.claude), json.loads(was)
                got = json.loads(now)
                self.assertEqual(got["mcpServers"].pop("beat-lab"), CA.entry())
                self.assertEqual(got, dict(d, mcpServers=d.get("mcpServers", {})))
                a = 0
                while a < len(was) and was[a] == now[a]:                        # one piece came in, at one place
                    a += 1
                z = len(was) - a
                self.assertTrue(name in ("an empty list", "nothing") or now.endswith(was[len(was) - z:]), now)
                if "\r\n" in was:
                    self.assertEqual(now.count("\n"), now.count("\r\n"))
                self.assertEqual(self.states()["Claude"], "on")
                CA.switch("Claude", True)
                self.assertEqual(self.text(self.claude), now)
                CA.switch("Claude", False)
                back = self.text(self.claude)
                if "mcpServers" in d:
                    self.assertEqual(re.sub(r"\{\s+\}", "{}", back), was)
                self.assertEqual(json.loads(back), dict(d, mcpServers=d.get("mcpServers", {})))
                self.assertEqual(self.states()["Claude"], "off")

    def test_first_middle_and_last_place(self):
        x = '"beat-lab": {"command": "old", "args": ["D:/gone/agent_connector.py"], "env": {"A": "1"}}'
        for was, left in (('{"mcpServers": {%s, "b": 1}}' % x, '{"mcpServers": {"b": 1}}'), ('{"mcpServers": {"a": 1, %s, "b": 1}}' % x, '{"mcpServers": {"a": 1, "b": 1}}'),
                          ('{"mcpServers": {"a": 1, %s}}' % x, '{"mcpServers": {"a": 1}}'), ('{"mcpServers": {%s}}' % x, '{"mcpServers": {}}')):
            self.put(self.claude, was)
            CA.switch("Claude", False)
            self.assertEqual(self.text(self.claude), left)

    def test_a_moved_folder(self):
        self.put(self.lm, '{"mcpServers": {"a": {"command": "b"}, "beat-lab": {"command": "D:/Old Beat Lab/python.exe", "args": ["D:/Old Beat Lab/agent_connector.py"], "env": {"A": "1"}}}}')
        self.assertEqual(self.states()["LM Studio"], "old")
        CA.switch("LM Studio", True)
        self.assertEqual(self.states()["LM Studio"], "on")
        self.assertEqual(json.loads(self.text(self.lm))["mcpServers"], {"a": {"command": "b"}, "beat-lab": dict(CA.entry(), env={"A": "1"})})

    def test_our_own_folder_with_other_letters(self):
        here = os.path.join(self.home, "Beat Lab ü 音")
        os.makedirs(os.path.join(here, ".venv", "Scripts"))
        open(os.path.join(here, ".venv", "Scripts", "python.exe"), "wb").close()
        self.put(self.claude, "{}")
        with mock.patch.object(CA, "HERE", here):
            CA.switch("Claude", True)
            self.assertIn("Beat Lab ü 音", self.text(self.claude))
            self.assertEqual(self.states()["Claude"], "on")
            if os.name == "nt":
                with mock.patch.object(CA, "HERE", here[0].swapcase() + here[1:]):   # D:\ and d:\ are the same folder
                    self.assertEqual(self.states()["Claude"], "on")
        self.assertEqual(self.states()["Claude"], "old")

    def test_never_the_python_without_a_console(self):
        with mock.patch.object(CA, "HERE", self.home), mock.patch.object(sys, "executable", r"C:\Py\pythonw.exe"):
            self.assertEqual(CA.entry()["command"], r"C:\Py\python.exe")

    def test_a_file_that_cannot_be_read_is_left_alone(self):
        for bad in ('{ "k": "%s" broken' % SECRET, '{"k": "%s", // a note\n "mcpServers": {}}' % SECRET, "[]", '{"mcpServers": []}', '{"mcpServers": null}', '"x"', "[" * 100000,
                    '{"mcpServers": {"beat-lab": 1, "beat-lab": 2}}'):
            self.put(self.claude, bad)
            twice = "beat-lab" in bad
            self.assertEqual(self.states()["Claude"], "old" if twice else "unreadable")
            with self.assertRaises(ValueError) as e:
                CA.switch("Claude", not twice)
            self.assertNotIn(SECRET, str(e.exception))
            self.assertIn("left alone", str(e.exception))
            self.assertEqual((self.text(self.claude), os.listdir(os.path.dirname(self.claude))), (bad, [os.path.basename(self.claude)]))
        with open(self.claude, "wb") as fh:
            fh.write(b'{"a": "\xff\xfe"}')
        self.assertEqual(self.states()["Claude"], "unreadable")

    def test_every_change_keeps_a_copy(self):
        was = FILES["two spaces"]
        self.put(self.claude, was)
        for on in (True, False, True):
            CA.switch("Claude", on)
        names = self.copies(self.claude)
        self.assertEqual(len(names), 3)
        self.assertIn(was, [self.text(os.path.join(os.path.dirname(self.claude), n)) for n in names])

    def test_the_app_saves_at_the_same_moment(self):
        self.put(self.claude, "{}")
        keep = CA._keep

        def meanwhile(path):
            keep(path)
            self.put(self.claude, '{"new": 1}')
        with mock.patch.object(CA, "_keep", meanwhile), self.assertRaisesRegex(ValueError, "same moment"):
            CA.switch("Claude", True)
        self.assertEqual(self.text(self.claude), '{"new": 1}')
        self.assertFalse([x for x in os.listdir(os.path.dirname(self.claude)) if x.endswith(".tmp")])

    def test_both_kinds_of_claude(self):
        self.put(self.claude, "{}"), self.put(self.store, FILES["one line"])
        CA.change(self.claude)
        self.assertEqual(self.states()["Claude"], "off")                      # one of the two isn't yet
        CA.switch("Claude", True)
        self.assertEqual(self.states()["Claude"], "on")
        CA.switch("Claude", False)
        self.assertEqual([CA._state(p) for _a, p in CA.places()], ["off", "off"])


class TheWindow(Fake):
    def setUp(self):
        super().setUp()
        self.A = importlib.import_module("studio_app")
        srv = self.A.Server(("127.0.0.1", 0), self.A.H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close), self.addCleanup(srv.shutdown)
        self.me = srv.server_address[1]

    def ask(self, body=None, origin=None):
        c = http.client.HTTPConnection("127.0.0.1", self.me, timeout=10)
        c.request("GET" if body is None else "POST", "/api/connect", None if body is None else json.dumps(body), {"Origin": origin} if origin else {})
        r = c.getresponse()
        got = r.status, r.read().decode("utf-8")
        c.close()
        return got

    def test_only_the_window_may_change_it(self):
        self.put(self.claude, "{}")
        for origin in (None, "https://evil.example", f"http://127.0.0.1:{self.me + 1}", "null"):
            self.assertEqual(self.ask({"app": "Claude", "on": True}, origin)[0], 403, origin)
        self.assertEqual(self.text(self.claude), "{}")
        self.assertEqual(self.ask({"app": "Claude", "on": True}, f"http://127.0.0.1:{self.me}"), (200, '{"ok": true}'))
        self.assertEqual(self.states()["Claude"], "on")

    def test_it_shows_the_state_and_nothing_else(self):
        self.put(self.claude, FILES["two spaces"]), self.put(self.lm, '{"k": "%s" broken' % SECRET)
        code, text = self.ask()
        self.assertEqual((code, json.loads(text)), (200, {"apps": [{"app": "Claude", "state": "off"}, {"app": "LM Studio", "state": "unreadable"}]}))
        with mock.patch.object(self.A, "_plain", wraps=self.A._plain) as plain:
            code, text = self.ask({"app": "LM Studio", "on": True}, f"http://127.0.0.1:{self.me}")
        self.assertEqual((code, json.loads(text)["why"]), (400, "Its settings file has a mistake in it, so it was left alone."))
        self.assertIsNone(plain.call_args[0][0].__cause__)
        self.assertEqual(self.ask({"app": "C:/x", "on": True}, f"http://127.0.0.1:{self.me}")[0], 400)


HEAD = """const document = {addEventListener() {}, querySelector: () => null, querySelectorAll: () => [], body: {classList: {toggle() {}}}, documentElement: {}, getElementById: () => null, createTreeWalker: () => ({nextNode: () => null})};
const window = {}, NodeFilter = {}; class MutationObserver { observe() {} }
"""


@unittest.skipUnless(W.NODE, "Node isn't installed")
class ThePage(unittest.TestCase):
    def test_every_state_in_every_language(self):
        code = HEAD + ui("i18n.js") + r"""
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c])), toasts = [], toast = x => toasts.push(x), posts = [];
let APPS = [], fail = "";
const api = async (p, b) => { if (b) { posts.push(b); return fail ? {ok: false, why: fail} : {ok: true}; } return {apps: APPS}; };
const els = {}, $ = q => els[q] = els[q] || {innerHTML: "", classList: {add() {}, remove() {}}, focus() {}, querySelectorAll() {
  return [...this.innerHTML.matchAll(/data-ai="([^"]+)" data-do="(\w+)"/g)].map(m => this[m[1]] = {dataset: {ai: m[1], do: m[2]}, focus() {}}); }};
""" + ui("connect.js") + r"""
(async () => { const out = {pages: {}};
APPS = [{app: "Claude", state: "off"}, {app: "LM Studio", state: ""}]; await window.drawConnect(); const box = els["#ai-apps"];
box.Claude.onclick(); out.asked = els["#modal-body"].innerHTML; out.before = posts.length; APPS[0].state = "on"; await els["#ai-yes"].onclick(); await new Promise(r => setTimeout(r, 20));
out.after = box.innerHTML; out.posts = [...posts]; box.Claude.onclick(); await new Promise(r => setTimeout(r, 20)); out.off = posts[1]; fail = "That app isn't on this PC any more."; LANG_NOW = "de"; box.Claude.onclick(); await new Promise(r => setTimeout(r, 20)); out.toasts = toasts;
for (const l of UI_LANGS) { LANG_NOW = l; out.pages[l] = []; for (const s of ["on", "off", "old", "unreadable", ""]) { APPS = [{app: "LM Studio", state: s}]; await window.drawConnect(); out.pages[l].push(box.innerHTML); } }
console.log(JSON.stringify(out)); })();"""
        r = subprocess.run([W.NODE, "-"], input=code, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        r = json.loads(r.stdout)
        self.assertIn("adds one entry, called beat-lab, to the settings of Claude", r["asked"])
        self.assertEqual((r["before"], r["posts"], r["off"]), (0, [{"app": "Claude", "on": True}], {"app": "Claude", "on": False}))
        self.assertIn("Close Claude completely", r["after"])
        self.assertIn("Not found on this PC: LM Studio", r["after"])
        self.assertIn("nicht mehr auf diesem PC", r["toasts"][-1])
        for lang, p in r["pages"].items():
            self.assertEqual([re.findall(r'data-do="(\w+)"', x) for x in p], [["Disconnect"], ["Connect"], ["Connect"], [], []], lang)
            for x in p[:3]:
                self.assertRegex(x, r'aria-label="[^"]+: LM Studio"')
            if lang != "en":
                self.assertNotRegex(re.sub(r"<[^>]*>", " ", " ".join(p)), r"\b(Connect|Connected|Disconnect|Not|older|settings|found)\b", lang)

    def test_no_technical_words_in_the_main_text(self):
        page = ui("index.html")
        box = page[page.index('id="sc-ai"'):]
        for text in (box[:box.index("</section>")], ui("connect.js").split('"use strict";')[1]):
            self.assertNotRegex(text, r"MCP|JSON|config")


if __name__ == "__main__":
    unittest.main()
