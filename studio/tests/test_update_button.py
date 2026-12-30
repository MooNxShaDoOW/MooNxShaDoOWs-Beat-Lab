"""The Update button (updater.py): only GitHub's own file is taken, the user's things are never touched, and a swap that is cut off is undone.
GitHub is played by a small server on this PC."""
import hashlib
import http.server
import io
import json
import os
import re
import shutil
import socket
import ssl
import stat
import sys
import tempfile
import threading
import unittest
import zipfile
from unittest import mock

import _setup
import updater as U

APP = '''"""stand-in"""
VERSION = "%s"
import http.server, json, os, sys
%s
port = int(next(a for a in sys.argv if a.startswith("--port="))[7:])
class H(http.server.BaseHTTPRequestHandler):
    server_version = "MooNxShaDoOWsBeatLab/" + VERSION
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps({"loading": False, "load_error": %r}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        if self.path == "/quit": os._exit(0)
http.server.HTTPServer(("127.0.0.1", port), H).serve_forever()
'''
MINE = {"studio_config.json": "{}", ".env": "KEY=1", "app/app_settings.json": "{1}", "app/albums.json": "{2}", "app/update.json": "{}", "app/window.txt": "1", "logs/genre_library.json": "his",
        "logs/projects/Trap.pkl": "p", "beats/Trap.mp3": "m", "samples/producer_tag/tag.json": "t", "samples/producer_tag/shadow_tag.wav": "s", "models/m.bin": "m", "my own notes.txt": "n",
        "runtime/env.json": "{}", ".venv/x.py": "v"}


def release(version, extra="", err="", **more):
    """{path inside studio: text} of a small release."""
    d = {f: "%s of %s" % (f, version) for f in U.NEEDED}
    with open(U.__file__, encoding="utf-8") as fh:
        d["updater.py"] = fh.read() + "# " + version
    d.update({"app/studio_app.py": APP % (version, extra, err), "composer.py": "# " + version, "same.py": "# same", "locks/studio.txt": "numpy==1.0 --hash=sha256:aa\n",
              "logs/genre_library.json": "shipped", "samples/producer_tag/shadow_tag.wav": "shipped", "studio_config.json": "shipped", ".env": "shipped"})
    d.update(more)
    return d


def put(root, files):
    for f, text in files.items():
        p = os.path.join(root, *f.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)


def zipped(version, files, names=(), top=True):
    root, b = "MooNxShaDoOWs-Beat-Lab-v" + version, io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for f, text in files.items():
            z.writestr(f"{root}/studio/{f}", text)
        if top:
            z.writestr(f"{root}/Setup.exe", "setup " + version)
            z.writestr(f"{root}/README.md", "readme " + version)
        for n in names:
            z.writestr(n if isinstance(n, zipfile.ZipInfo) else zipfile.ZipInfo(n), "x")
    return b.getvalue()


def tree(root, skip=("_update", "_backups", "__pycache__")):
    out = {}
    for d, dn, fs in os.walk(root):
        dn[:] = [x for x in dn if x not in skip]
        for f in fs:
            p = os.path.join(d, f)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, root).replace(os.sep, "/")] = fh.read()
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.mkdtemp(prefix="upd_")
        self.addCleanup(shutil.rmtree, self.top, True)
        self.S = os.path.join(self.top, "studio")
        self.old = release("1.7", **{"old_only.py": "# stays"})
        for k in ("logs/genre_library.json", "studio_config.json", ".env"):
            self.old.pop(k)
        put(self.S, {**self.old, **MINE})
        put(self.top, {"Setup.exe": "setup 1.7", "README.md": "readme 1.7", "My Beats/A.mp3": "beat"})
        self.before = tree(self.top)

    def stage(self, files=None, version="1.8", names=()):
        """The new version, unpacked and compared, as prepare() leaves it."""
        zp = os.path.join(self.top, "r.zip")
        with open(zp, "wb") as fh:
            fh.write(zipped(version, files or release(version, **{"new/part.py": "# new"}), names))
        try:
            new = U.unpack(zp, U._box(self.S, "new"), version)
        finally:
            os.remove(zp)
        c = U.compare(self.S, new, [os.path.join(self.top, "My Beats"), os.path.join(self.S, "logs")])
        return {"from": "1.7", "to": version, "new": new, "files": c["files"], "repair": c["repair"], "loose": c["loose"]}

    def untouched(self):
        self.assertEqual(tree(self.top), self.before)


class OnlyGitHub(unittest.TestCase):
    def test_addresses(self):
        for u in (U.API, U.PAGE + "releases/download/v1.8/x.zip", "https://release-assets.githubusercontent.com/a?b=c"):
            self.assertTrue(U.allowed(u), u)
        for u in ("http://github.com/x", "https://github.com.evil.example/x", "https://evil.example/github.com", "https://github.com@evil.example/", "https://a:b@github.com/", "https://github.com:8443/x",
                  "file:///c:/x", "ftp://github.com/x", "https://raw.githubusercontent.com/x", ""):
            self.assertFalse(U.allowed(u), u)
            with self.assertRaises(U.Refused):
                U._open(u)

    def test_certificates_are_checked(self):
        c = U.context()
        self.assertEqual((c.verify_mode, c.check_hostname), (ssl.CERT_REQUIRED, True))

    def test_the_repository_is_the_apps(self):
        sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
        import studio_app as A
        self.assertEqual(U.REPO, A.REPO)
        self.assertIn(U.REPO, U.API)


class Downloads(Base):
    """A server on this PC plays GitHub: the same code, only the allowed address differs."""

    def setUp(self):
        super().setUp()
        self.zip = zipped("1.8", release("1.8"))
        self.api = {"tag_name": "v1.8", "body": "What's new", "assets": [{"name": "MooNxShaDoOWs-Beat-Lab-v1.8.zip", "state": "uploaded", "size": len(self.zip),
                                                                       "digest": "sha256:" + hashlib.sha256(self.zip).hexdigest()}]}
        me, self.asked = self, []

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                me.asked.append(self.path)
                if self.path == "/moved":
                    self.send_response(302)
                    self.send_header("Location", "http://evil.example/x.zip")
                    self.end_headers()
                    return
                b = json.dumps(me.api).encode() if self.path == "/api" else me.zip
                self.send_response(200)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b[:len(b) // 2] if me.cut and self.path != "/api" else b)
        self.cut = False
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        base = "http://127.0.0.1:%d/" % self.srv.server_address[1]
        self.api["assets"][0]["browser_download_url"] = base + "releases/download/v1.8/MooNxShaDoOWs-Beat-Lab-v1.8.zip"
        for k, v in (("API", base + "api"), ("PAGE", base), ("allowed", lambda u: str(u).startswith(base))):
            p = mock.patch.object(U, k, v)
            p.start()
            self.addCleanup(p.stop)
        self.base, self.busy, self.left = base, "", []
        self.up = U.Update(self.S, lambda: [os.path.join(self.S, "beats")], lambda: self.busy, lambda: self.left.append(1), ["--port=1"], 1)

    def failed(self, why):
        self.assertFalse(self.up.prepare("1.8", "1.7"))
        self.assertEqual((self.up.step, self.up.why), ("failed", why))
        self.assertFalse(self.up.busy())
        self.assertFalse(os.path.exists(U._box(self.S, "new")) or os.path.exists(U._box(self.S, "release.zip")))
        self.untouched()

    def test_a_good_one_is_ready(self):
        self.assertTrue(self.up.prepare("1.8", "1.7"), self.up.why)
        self.untouched()                                                      # so far everything lies beside the installation
        self.assertEqual({e["rel"] for e in self.up.job["files"]} & {"same.py", "studio_config.json", ".env", "logs/genre_library.json"}, set())
        self.assertFalse(self.up.job["repair"])

    def test_a_broken_download(self):
        self.cut = True
        self.failed(U.WRONG)

    def test_a_wrong_or_missing_fingerprint(self):
        for d, why in (("sha256:" + "0" * 64, U.WRONG), (None, U.NO_PRINT), ("md5:abc", U.NO_PRINT), ("sha256:xyz", U.NO_PRINT)):
            self.api["assets"][0]["digest"] = d
            self.asked.clear()
            self.failed(why)
            if why == U.NO_PRINT:
                self.assertEqual(self.asked, ["/api"], "not even downloaded")

    def test_a_file_that_is_longer_than_promised(self):
        self.api["assets"][0]["size"] -= 10
        self.failed(U.WRONG)

    def test_too_big(self):
        self.api["assets"][0]["size"] = U.MAX_ZIP + 1
        self.failed(U.STRANGE)

    def test_sent_somewhere_else(self):
        with self.assertRaises(U.Refused):
            U._open(self.base + "moved")

    def test_another_address_in_the_answer(self):
        self.api["assets"][0]["browser_download_url"] = "https://github.com/somebody/else/releases/download/v1.8/MooNxShaDoOWs-Beat-Lab-v1.8.zip"
        self.failed(U.NOT_THERE)

    def test_another_version_than_the_one_agreed_to(self):
        self.assertFalse(self.up.prepare("1.9", "1.7"))
        self.assertEqual(self.up.why, U.OTHER_VERSION)
        self.assertFalse(self.up.prepare("1.8", "1.8"), "never the same or an older one")

    def test_the_zip_is_another_version(self):
        self.zip = zipped("1.8", release("1.6"))
        self.api["assets"][0].update(size=len(self.zip), digest="sha256:" + hashlib.sha256(self.zip).hexdigest())
        self.failed(U.STRANGE)

    def test_cancel(self):
        self.up._open = None
        real = U.fetch
        with mock.patch.object(U, "fetch", lambda *a: (self.up.cancel(), real(*a))):
            self.assertFalse(self.up.prepare("1.8", "1.7"))
        self.assertEqual((self.up.step, self.up.why), ("", ""))
        self.untouched()

    def test_other_packages_ask_first(self):
        self.zip = zipped("1.8", release("1.8", **{"locks/studio.txt": "numpy==2.0 --hash=sha256:bb\n"}))
        self.api["assets"][0].update(size=len(self.zip), digest="sha256:" + hashlib.sha256(self.zip).hexdigest())
        self.assertFalse(self.up.prepare("1.8", "1.7"))
        self.assertEqual(self.up.step, "ask")
        self.untouched()
        self.up.cancel()
        self.assertFalse(self.up.busy() or os.path.exists(U._box(self.S, "new")))

    def test_new_sounds_and_git_are_refused(self):
        self.zip = zipped("1.8", release("1.8", **{"samples/studio_built/808/new.wav": "x"}))
        self.api["assets"][0].update(size=len(self.zip), digest="sha256:" + hashlib.sha256(self.zip).hexdigest())
        self.failed(U.NEW_SOUNDS)
        os.makedirs(os.path.join(self.top, ".git"))
        self.failed(U.FROM_GIT)

    def test_not_while_a_beat_is_being_made(self):
        self.assertTrue(self.up.prepare("1.8", "1.7"))
        self.busy = "A beat is being made. Update when it's done."
        with mock.patch.object(U.subprocess, "Popen", side_effect=AssertionError("started anyway")):
            self.up.go()
        self.assertEqual((self.up.step, self.up.why, self.left), ("failed", self.busy, []))
        self.untouched()


class Unpacking(Base):
    def refused(self, *names, files=None):
        with self.assertRaises(U.Refused, msg=str(names)):
            self.stage(files, names=names)
        self.untouched()
        shutil.rmtree(U._box(self.S), ignore_errors=True)

    def test_path_tricks(self):
        t = "MooNxShaDoOWs-Beat-Lab-v1.8/"
        for n in ("../evil.py", t + "../../evil.py", t + "studio/../../../evil.py", "/evil.py", "C:/evil.py", t + "studio\\..\\..\\evil.py", t + "studio/a.py:hidden", t + "studio/con.py", t + "studio/COM1", t + "studio/nul",
                  t + "studio/dot.", t + "studio/space /x.py", t + "studio//x.py", t + "studio/./x.py", "other/x.py", t + "studio/COMPOSER.py", t + "studio/tab\t.py", t + "studio/" + "a" * 250):
            self.refused(n)
        self.assertFalse(os.path.exists(os.path.join(self.top, "evil.py")))

    def test_links(self):
        for mode in (stat.S_IFLNK | 0o777, stat.S_IFIFO, stat.S_IFCHR):
            i = zipfile.ZipInfo("MooNxShaDoOWs-Beat-Lab-v1.8/studio/link.py")
            i.create_system, i.external_attr = 3, mode << 16
            self.refused(i)

    def test_bombs(self):
        with mock.patch.object(U, "MAX_ALL", 100):
            self.refused()
        with mock.patch.object(U, "MAX_ONE", 100):
            self.refused()
        with mock.patch.object(U, "MAX_FILES", 5):
            self.refused()

    def test_something_missing_or_no_zip(self):
        f = release("1.8")
        f.pop("composer.py")
        self.refused(files=f)
        p = os.path.join(self.top, "x.zip")
        for b in (b"", b"no zip", zipped("1.8", release("1.8"))[:-400]):
            with open(p, "wb") as fh:
                fh.write(b)
            with self.assertRaises(U.Refused):
                U.unpack(p, U._box(self.S, "new"), "1.8")
        os.remove(p)

    @unittest.skipUnless(os.name == "nt", "junctions are a Windows thing")
    def test_a_link_in_the_installation_leads_nowhere(self):
        import subprocess
        away = tempfile.mkdtemp(prefix="away_")
        self.addCleanup(shutil.rmtree, away, True)
        shutil.rmtree(os.path.join(self.S, "locks"))
        if subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(self.S, "locks"), away], capture_output=True).returncode:
            self.skipTest("no junctions here")
        with self.assertRaises(U.Refused):
            self.stage()
        os.rmdir(os.path.join(self.S, "locks"))
        self.assertEqual(os.listdir(away), [])


class TheSwap(Base):
    def after(self, version="1.8"):
        """What should be there afterwards: the new program, everything of the user's as it was."""
        want = dict(self.before)
        for f, text in release(version, **{"new/part.py": "# new"}).items():
            if f not in MINE:
                want["studio/" + f] = text.encode()
        want.update({"Setup.exe": b"setup 1.8", "README.md": b"readme 1.8"})
        return want

    def test_everything_of_the_users_stays(self):
        U.swap(self.S, self.stage())
        now, want = tree(self.top), self.after()
        self.assertEqual(set(now), set(want))
        for f in want:
            self.assertEqual(now[f], want[f], f)
        for f, text in MINE.items():
            self.assertEqual(now["studio/" + f], text.encode(), f)
        back = os.path.join(self.S, "_backups", os.listdir(os.path.join(self.S, "_backups"))[0])
        self.assertEqual(tree(back)["studio/composer.py"], b"# 1.7")

    def test_what_is_the_users(self):
        for f in ("logs/a.txt", "beats/x.mp3", "samples/a/b.wav", "app/app_settings.json", "app/cache/x.json", "app/webview_data/x", ".env", "a/.env", "studio_config.json", "app/albums.json.damaged-2026", "runtime/uv.exe", "app/ShaDoOWs Studio.exe",
                  "_to_delete/x.py", "sep_models/a", ".venv/Lib/a.py"):
            self.assertTrue(U.mine(f), f)
        for f in ("composer.py", "tests/_setup.py", "app/ui/app.js", "tuning.json", "studio_config.example.json", "locks/studio.txt", "docs/a.png"):
            self.assertFalse(U.mine(f), f)

    def test_power_cut_at_every_step(self):
        """The PC goes off after 0, 1, 2 ... files: the next start has the whole old version again - or, after the last file, the whole new one."""
        class Off(BaseException):
            pass
        n = 0
        while True:
            job = self.stage()
            total = len(job["files"])
            self.assertEqual([e["rel"] for e in job["files"]][-2:], list(U.LAST), "the start-up code goes last")
            done, real = [0], U._move

            def move(a, b, tries=40):
                if not b.endswith("journal.json"):
                    if done[0] == n:
                        raise Off
                    done[0] += 1
                return real(a, b, tries)
            with mock.patch.object(U, "_move", move):
                try:
                    U.swap(self.S, job)
                    break
                except Off:
                    pass
            self.assertEqual(U.version_of(self.S), "1.7", "the old start-up code is there to undo it")
            self.assertEqual(U.recover(self.S), "undone", n)
            self.untouched()
            r = U._read(U._box(self.S, "result.json"))
            self.assertEqual((r["ok"], r["why"]), (False, U.HALF))
            self.assertEqual(U.recover(self.S), "", "once is enough")
            shutil.rmtree(U._box(self.S))
            n += 1
        self.assertEqual(n, total)
        self.assertEqual(U.recover(self.S), "kept")                           # power cut after the last file, before the first start
        self.assertEqual(tree(self.top), self.after())

    def test_power_cut_while_undoing(self):
        class Off(BaseException):
            pass
        job, real, c = self.stage(), U._move, [0]

        def move(a, b, tries=40):
            c[0] += 1
            if c[0] == 7:
                raise PermissionError(13, "in use")
            if c[0] == 10:
                raise Off
            return real(a, b, tries)
        with mock.patch.object(U, "_move", move):
            with self.assertRaises(Off):
                U.swap(self.S, job)
        self.assertNotEqual(tree(self.top), self.before)
        self.assertEqual(U.recover(self.S), "undone")
        self.untouched()

    def test_a_file_that_is_stuck(self):
        job, real = self.stage(), U._move
        with mock.patch.object(U, "_move", lambda a, b, tries=40: (_ for _ in ()).throw(PermissionError(13, "in use")) if b.endswith("composer.py") and os.path.realpath(a).startswith(os.path.realpath(U._box(self.S))) else real(a, b, tries)):
            with self.assertRaises(PermissionError):
                U.swap(self.S, job)
        self.untouched()
        self.assertFalse(os.path.exists(U._box(self.S, "journal.json")))

    def test_a_file_changed_since_it_was_looked_at(self):
        job = self.stage()
        put(job["new"], {"studio/composer.py": "# something else"})
        with self.assertRaises(U.Refused):
            U.swap(self.S, job)
        self.untouched()

    def test_a_journal_that_was_tampered_with(self):
        job = self.stage()
        for bad in ({"back": "..\\..\\x"}, {"files": [{"top": False, "rel": "../../x", "new": "1", "old": ""}]}, {"files": [{"top": False, "rel": "logs/projects/Trap.pkl", "new": U.sha(os.path.join(self.S, "logs", "projects", "Trap.pkl")), "old": "0"}]}):
            U._write(U._box(self.S, "journal.json"), {"state": "swapping", "back": "update_x", "files": job["files"], **bad})
            with self.assertRaises(Exception):
                U.recover(self.S)
            self.untouched()


    def test_a_journal_that_cannot_be_opened_just_now_is_kept(self):
        """A virus scanner holds it: nothing is thrown away, and the next start puts the old version back."""
        job, real, op = self.stage(), U._move, open
        n = [0]

        def move(a, b, tries=40):
            n[0] += not b.endswith("journal.json")
            if n[0] == 3:
                raise SystemExit("power cut")
            return real(a, b, tries)
        with mock.patch.object(U, "_move", move), self.assertRaises(SystemExit):
            U.swap(self.S, job)

        def held(p, *a, **k):
            if str(p).endswith("journal.json"):
                raise PermissionError(13, "in use")
            return op(p, *a, **k)
        with mock.patch("builtins.open", held), mock.patch.object(U.time, "sleep"):
            self.assertEqual(U.recover(self.S), "")
        self.assertTrue(os.path.isfile(U._box(self.S, "journal.json")))
        self.assertEqual(U.recover(self.S), "undone")
        self.untouched()

    def test_a_damaged_journal_uses_the_backup(self):
        for bad, twin in (("", 1), ("{", 1), ("[]", 1), ("\0" * 40, 1), ('{"unexpected": true}', 1), ('{"back": "update_x", "files": []}', 1), ("{", 0)):
            job, real = self.stage(), U._move
            n = [0]

            def move(a, b, tries=40):
                n[0] += not b.endswith("journal.json")
                if n[0] == 4:
                    raise SystemExit("power cut")
                return real(a, b, tries)
            with mock.patch.object(U, "_move", move), self.assertRaises(SystemExit):
                U.swap(self.S, job)
            self.assertNotEqual({k: v for k, v in tree(self.top).items() if k in self.before}, self.before)
            with open(U._box(self.S, "journal.json"), "w") as fh:
                fh.write(bad)
            if not twin:                                                       # both damaged: at least every old file is back
                with open(os.path.join(self.S, "_backups", U._newest(self.S), "journal.json"), "w") as fh:
                    fh.write(bad)
            self.assertEqual(U.recover(self.S), "undone")
            now = tree(self.top)
            self.assertEqual({k: now.get(k) for k in self.before}, self.before)
            if twin:
                self.untouched()                                               # (also what was only in the new version is gone again)
            self.assertFalse(os.path.exists(U._box(self.S, "journal.json")))
            shutil.rmtree(os.path.join(self.S, "_backups"))
            for k in set(now) - set(self.before):                              # (a new file nobody uses may be left)
                os.remove(os.path.join(self.top, k))


class TheRestart(Base):
    """finish() with a real process: the app closes, the files change, the app comes back."""

    def setUp(self):
        super().setUp()
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.addCleanup(self.quit)

    def quit(self):
        try:
            U._ask(self.port, "/quit")
        except (OSError, ValueError):
            pass

    def run_it(self, files):
        job = self.stage(files)
        U._write(U._box(self.S, "job.json"), {k: job[k] for k in ("from", "to", "files", "repair", "loose")})
        ok = U.finish(self.S, 0, self.port, ["--port=%d" % self.port], (30.0, 30.0))
        who = ""
        for _ in range(100):
            try:
                who = U._ask(self.port, "/")[0].split(" ")[0]
                break
            except OSError:
                __import__("time").sleep(0.1)
        return ok, who, U._read(U._box(self.S, "result.json"))

    def test_it_comes_back_as_the_new_version(self):
        ok, who, r = self.run_it(release("1.8"))
        self.assertEqual((ok, who, r["ok"], r["to"]), (True, "MooNxShaDoOWsBeatLab/1.8", True, "1.8"))
        self.assertEqual(sorted(os.listdir(U._box(self.S))), ["lock", "result.json"])

    def test_setup_was_faster_and_the_old_one_comes_back_after_it(self):
        """Never while Setup still works on the files; as soon as it has ended."""
        import time
        k = U.Lock(self.S)
        self.addCleanup(k.free)
        threading.Timer(2.5, k.free).start()
        t0, at = time.time(), []
        with mock.patch.object(U, "_start", side_effect=lambda *a, **q: at.append(time.time() - t0)):
            self.assertFalse(U.finish(self.S, 0, self.port, ["--port=1"], (5.0, 5.0), (0.3, 30.0)))
        self.assertEqual(len(at), 1)
        self.assertGreater(at[0], 2.4)
        self.assertEqual(U._read(U._box(self.S, "result.json"))["why"], U.STUCK)
        self.assertFalse(os.path.exists(U._box(self.S, "job.json")))
        self.untouched()

    def test_a_setup_that_never_ends_is_left_alone(self):
        k = U.Lock(self.S)
        self.addCleanup(k.free)
        with mock.patch.object(U, "_start") as start:
            self.assertFalse(U.finish(self.S, 0, self.port, ["--port=1"], (5.0, 5.0), (0.2, 1.0)))
        self.assertFalse(start.called)

    def test_it_waits_a_moment_for_the_folder(self):
        k = U.Lock(self.S)
        threading.Timer(1.0, k.free).start()
        ok, who, _r = self.run_it(release("1.8"))
        self.assertEqual((ok, who), (True, "MooNxShaDoOWsBeatLab/1.8"))

    def test_a_version_that_does_not_start_or_load(self):
        for f in (release("1.8", extra="raise SystemExit(3)"), release("1.8", err="the engine is broken")):
            ok, who, r = self.run_it(f)
            self.assertEqual((ok, who, r["ok"], r["why"]), (False, "MooNxShaDoOWsBeatLab/1.7", False, U.BROKEN))
            self.untouched()
            self.quit()

    def test_with_setup_to_come_the_engine_may_wait(self):
        ok, who, r = self.run_it(release("1.8", err="a part is missing", **{"locks/studio.txt": "numpy==2.0 --hash=sha256:bb\n"}))
        self.assertEqual((ok, who, r["repair"]), (True, "MooNxShaDoOWsBeatLab/1.8", True))


class InTheApp(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, os.path.join(_setup.STUDIO, "app"))
        import studio_app as A
        self.A = A
        self.old = dict(A.STATE)
        A.STATE.update(loading=False, S=mock.MagicMock(_CALIB={}))
        self.addCleanup(A.STATE.update, self.old)
        self.addCleanup(A.JOB.update, running=False)
        self.addCleanup(setattr, A.INSTALL, "step", "")

    def test_busy_refuses(self):
        A = self.A
        A.JOB["running"] = True
        self.assertIn("A beat is being made", A.start_update("9.9", False))
        A.JOB["running"] = False
        A.QUEUE.append("make a beat")
        try:
            self.assertIn("A beat is being made", A.start_update("9.9", False))
        finally:
            A.QUEUE.clear()
        A.STATE["loading"] = True
        self.assertTrue(A.start_update("9.9", False))
        self.assertFalse(A.INSTALL.busy())

    def test_no_beat_starts_meanwhile(self):
        A = self.A
        srv = A.Server(("127.0.0.1", 0), A.H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        import http.client

        def post(path, d, **head):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=10)
            c.request("POST", path, json.dumps(d), head)
            r = c.getresponse()
            return r.status, r.read()
        A.INSTALL.step = "getting"
        code, b = post("/api/run", {"text": "make a trap beat"})
        self.assertEqual((code, json.loads(b)["why"]), (409, A.UPDATING))
        self.assertFalse(A.JOB["running"])
        A.INSTALL.step = ""
        with mock.patch.object(A, "start_update", side_effect=AssertionError("started")):
            self.assertEqual(post("/api/update", {"install": "9.9"}, Origin="http://evil.example")[0], 403)   # a web page can't press it

    def test_nothing_by_itself(self):
        with open(os.path.join(_setup.STUDIO, "app", "studio_app.py"), encoding="utf-8") as fh:
            s = fh.read()
        self.assertEqual(len(re.findall(r"start_update\(str", s)), 1)
        up = s[s.index("class Updates:"):s.index("UPDATES = Updates()")]
        self.assertNotIn("prepare(", up[:up.index("INSTALL = ")])

    def test_every_sentence_is_translated(self):
        with open(os.path.join(_setup.STUDIO, "app", "ui", "i18n.js"), encoding="utf-8") as fh:
            js = fh.read()
        for k in (*U.SAYS, self.A.UPDATING, "A beat is being made. Update when it's done.", "Beat Lab is still starting or learning. Try again in a moment."):
            self.assertTrue("\n  %s: [" % json.dumps(k) in js, k)


class SetupAfterwards(unittest.TestCase):
    def test_other_packages_are_installed_again(self):
        import install as I
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "locks"))
        with mock.patch.object(I, "S", d):
            marks = []
            for t in ("a==1\n", "a==1\r\n", "a==2\n"):
                with open(os.path.join(d, "locks", "studio.txt"), "w", newline="") as fh:
                    fh.write(t)
                marks.append(I.lists(".venv", "cpu"))
        self.assertTrue(marks[0] == marks[1] != marks[2])


if __name__ == "__main__":
    unittest.main()
