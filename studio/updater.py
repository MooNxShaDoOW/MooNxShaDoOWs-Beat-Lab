"""Updates the Beat Lab from its own GitHub page - only after somebody pressed the button for it.

1. look()     asks GitHub for the newest release: its ZIP, the size, the notes and GitHub's own SHA-256 for that file.
2. fetch()    downloads the ZIP (https, certificates checked, only GitHub's addresses, a size limit) and compares the SHA-256.
              No fingerprint or another one: the file is deleted and nothing of it is used.
3. unpack()   puts it into _update\\new, next to the installation; names that lead anywhere else are refused.
4. finish()   runs in a small process of its own while the app is closed: a copy of every file that changes goes to _backups\\update_...,
              the new files are swapped in one by one, the app starts again. It doesn't start: the old files come back.
The journal (_update\\journal.json) says what is being swapped: after a power cut the next start undoes it (recover()).
Never touched: beats, logs, projects, samples, models, settings, .env - only the program's own files are replaced. Nothing is installed:
when a version needs other Python packages the app says so (Setup -> Repair).

Only Python's own modules here: this file has to work while the rest is half swapped."""
import hashlib
import json
import os
import re
import shutil
import ssl
import stat
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab"
API = "https://api.github.com/repos/%s/releases/latest" % REPO
PAGE = "https://github.com/%s/" % REPO
HOSTS = ("api.github.com", "github.com", "objects.githubusercontent.com", "release-assets.githubusercontent.com")   # GitHub sends its files from the last two
MB = 1024 * 1024
MAX_ZIP, MAX_ALL, MAX_FILES, MAX_ONE = 200 * MB, 600 * MB, 6000, 100 * MB
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)

NO_PRINT = "GitHub has no fingerprint for this file, so it can't be checked. Nothing was installed."
WRONG = "The download isn't the file GitHub promised. Nothing was installed. Try again."
STRANGE = "The update looks wrong inside. Nothing was installed. Get it from GitHub yourself instead."
NOT_THERE = "This version has no download yet. Try again later."
OTHER_VERSION = "There's an even newer version now. Look at it first, then press Update."
NEW_SOUNDS = "This version brings new sounds, so it needs the full download from GitHub."
FROM_GIT = "This copy came from git. Update it with git pull."
BROKEN = "The new version didn't start, so your old version is back. Nothing is lost."
HALF = "The update stopped half way, so your old version is back. Nothing is lost."
STUCK = "A file was in use, so nothing was changed. Close other programs and try again."
SAYS = (NO_PRINT, WRONG, STRANGE, NOT_THERE, OTHER_VERSION, NEW_SOUNDS, FROM_GIT, BROKEN, HALF, STUCK)


class Refused(Exception):
    """An update that isn't installed; the text is one of the sentences above, meant for people."""

    @property
    def why(self) -> str:
        return self.args[0] if self.args and self.args[0] in SAYS else ""


def ver(v) -> tuple:
    return tuple(int(x) for x in v.split(".")) if re.fullmatch(r"\d{1,4}(\.\d{1,4}){1,3}", str(v or "")) else ()


# ---------------------------------------------------------------- GitHub
def allowed(url) -> bool:
    """https to one of GitHub's own addresses, no other port, no name in front."""
    try:
        u = urllib.parse.urlsplit(url)
        return u.scheme == "https" and u.hostname in HOSTS and u.port in (None, 443) and not u.username and not u.password
    except ValueError:
        return False


class _Same(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise Refused(WRONG)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def context():
    c = ssl.create_default_context()
    c.minimum_version = ssl.TLSVersion.TLSv1_2
    return c


def _open(url, timeout=30):
    if not allowed(url):
        raise Refused(WRONG)
    op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context()), _Same())
    return op.open(urllib.request.Request(url, headers={"User-Agent": "BeatLab", "Accept": "application/vnd.github+json" if url == API else "application/octet-stream"}),
                   timeout=timeout)


def look() -> dict:
    """The newest release: {version, notes, name, url, size, sha256 ("" = GitHub gives none)}."""
    with _open(API) as r:
        d = json.loads(r.read(4 * MB).decode("utf-8", "replace"))
    tag = str(d.get("tag_name") or "")
    v = tag.lstrip("vV")
    if not ver(v) or d.get("draft") or d.get("prerelease"):
        raise Refused(NOT_THERE)
    name = "MooNxShaDoOWs-Beat-Lab-v%s.zip" % v
    a = next((x for x in d.get("assets") or [] if x.get("name") == name and x.get("state", "uploaded") == "uploaded"), None)
    url = "%sreleases/download/%s/%s" % (PAGE, tag, name)
    if not a or a.get("browser_download_url") != url:
        raise Refused(NOT_THERE)
    m = re.fullmatch(r"sha256:([0-9a-f]{64})", str(a.get("digest") or "").lower())
    return {"version": v, "notes": str(d.get("body") or "")[:6000], "name": name, "url": url, "size": int(a.get("size") or 0), "sha256": m.group(1) if m else ""}


def fetch(rel, dst, step=lambda pct: None, stop=lambda: False):
    """Downloads the release's ZIP to dst; it stays there only when size and SHA-256 are what GitHub says."""
    if not rel["sha256"]:
        raise Refused(NO_PRINT)
    if not 0 < rel["size"] <= MAX_ZIP:
        raise Refused(STRANGE)
    h, n, good = hashlib.sha256(), 0, False
    try:
        with _open(rel["url"]) as r, open(dst, "wb") as fh:
            while True:
                b = r.read(256 * 1024)
                if not b:
                    break
                n += len(b)
                if n > rel["size"] or stop():
                    break
                h.update(b)
                fh.write(b)
                step(int(n * 100 / rel["size"]))
            fh.flush()
            os.fsync(fh.fileno())
        if stop():
            raise Refused("")
        if n != rel["size"] or h.hexdigest() != rel["sha256"]:
            raise Refused(WRONG)
        good = True
    finally:
        if not good and os.path.exists(dst):
            os.remove(dst)


# ---------------------------------------------------------------- unpacking
_DEVICE = re.compile(r"(?i)(con|prn|aux|nul|conin\$|conout\$|com[0-9\u00b9\u00b2\u00b3]|lpt[0-9\u00b9\u00b2\u00b3])(\..*)?")


def safe_name(name) -> bool:
    """A plain relative path that Windows takes as it is written."""
    if not name or len(name) > 200 or name.startswith("/") or re.search(r'[\\:*?"<>|\x00-\x1f]', name):
        return False
    parts = name.rstrip("/").split("/")
    return all(p and p not in (".", "..") and p == p.rstrip(". ") and not _DEVICE.fullmatch(p) for p in parts)


def unpack(zp, to, version):
    """The ZIP into a new folder. Everything is checked before the first file is written. Returns the folder with the release in it."""
    top = "MooNxShaDoOWs-Beat-Lab-v%s" % version
    try:
        with zipfile.ZipFile(zp) as z:
            all_, seen, total = z.infolist(), set(), 0
            if not all_ or len(all_) > MAX_FILES:
                raise Refused(STRANGE)
            for i in all_:
                kind = stat.S_IFMT(i.external_attr >> 16)
                k = i.filename.rstrip("/").lower()
                total += i.file_size
                if (not safe_name(i.filename) or i.orig_filename != i.filename or kind not in (0, stat.S_IFREG, stat.S_IFDIR) or i.external_attr & 0x400   # 0x400: a Windows link
                        or i.flag_bits & 1 or i.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                        or k in seen or i.filename.split("/")[0] != top or i.file_size > MAX_ONE or total > MAX_ALL):
                    raise Refused(STRANGE)
                seen.add(k)
            root = os.path.realpath(to)
            os.makedirs(root)
            for i in all_:
                p = os.path.join(root, *i.filename.rstrip("/").split("/"))
                if not os.path.realpath(p).startswith(root + os.sep):
                    raise Refused(STRANGE)
                if i.is_dir():
                    os.makedirs(p, exist_ok=True)
                    continue
                os.makedirs(os.path.dirname(p), exist_ok=True)
                left = i.file_size
                with z.open(i) as src, open(p, "xb") as out:
                    while True:
                        b = src.read(MB)
                        if not b:
                            break
                        left -= len(b)
                        if left < 0:
                            raise Refused(STRANGE)
                        out.write(b)
    except (zipfile.BadZipFile, zipfile.LargeZipFile, EOFError, NotImplementedError, FileExistsError, NotADirectoryError, RuntimeError, ValueError, UnicodeError) as e:
        raise Refused(STRANGE) from e
    root = os.path.join(root, top)
    if version_of(os.path.join(root, "studio")) != version or not all(os.path.isfile(os.path.join(root, "studio", *f.split("/"))) for f in NEEDED):
        raise Refused(STRANGE)
    return root


NEEDED = ("updater.py", "studio_mcp.py", "composer.py", "install.py", "Setup.bat", "app/ui/index.html", "app/ui/app.js", "locks/studio.txt")


def version_of(studio) -> str:
    try:
        with open(os.path.join(studio, "app", "studio_app.py"), encoding="utf-8") as fh:
            return re.search(r'(?m)^VERSION = "([\d.]+)"', fh.read()).group(1)
    except (OSError, AttributeError, UnicodeError):
        return ""


# ---------------------------------------------------------------- what gets replaced
TOP_FILES = ("Setup.exe", "Uninstall.exe", "Setup.bat", "Uninstall.bat", "README.md", "LICENSE", "CREDITS.md", "CHANGELOG.md")
OWN_DIRS = {"beats", "my beats", "logs", "samples", "models", "sep_models", "runtime", "webview_data", "cache", "ace-step-1.5"}   # the user's, or downloaded by Setup
OWN_FILES = {"studio_config.json", "app/app_settings.json", "app/app_history.json", "app/albums.json", "app/app_log.txt", "app/window.txt", "app/update.json"}
LAST = ("updater.py", "app/studio_app.py")   # swapped at the very end: until then the old start-up code is there to undo it


def mine(rel) -> bool:
    """Does this path (a/b/c inside studio) belong to the user? Then no update touches it."""
    p = rel.lower().split("/")
    return any(x[0] == "." for x in p) or any(x[0] == "_" or x in OWN_DIRS for x in p[:-1]) or rel.lower() in OWN_FILES \
        or p[-1].endswith((".exe", ".dll", ".log", ".tmp", ".pkl", ".mp3", ".wav", ".flac")) or ".damaged-" in p[-1]


def top_folder(S) -> str:
    top = os.path.dirname(S)
    return top if os.path.basename(S).lower() == "studio" and any(os.path.isfile(os.path.join(top, f)) for f in ("Setup.exe", "Setup.bat")) else ""


def sha(p) -> str:
    h = hashlib.sha256()
    try:
        with open(p, "rb") as fh:
            for b in iter(lambda: fh.read(MB), b""):
                h.update(b)
    except (FileNotFoundError, IsADirectoryError):
        return ""
    return h.hexdigest()


def _link(p) -> bool:
    try:
        st = os.lstat(p)
    except OSError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_reparse_tag", 0) & 0x20000000)


def _target(S, e) -> str:
    base = top_folder(S) if e["top"] else S
    if not base or not safe_name(e["rel"]) or (e["rel"] not in TOP_FILES if e["top"] else mine(e["rel"])):
        raise Refused(STRANGE)
    p = base
    for x in e["rel"].split("/"):   # a link on the way would lead out of the installation
        p = os.path.join(p, x)
        if _link(p):
            raise Refused(STRANGE)
    return p


def compare(S, new, own=()) -> dict:
    """What the update changes: {"files": [{top, rel, new, old}], "repair": Setup has to run once afterwards, "loose": before that the engine may not load}. own: folders of the user's inside the program."""
    ns, files = os.path.join(new, "studio"), []
    home = os.path.normcase(os.path.realpath(S)) + os.sep
    own = [o for o in (os.path.normcase(os.path.realpath(p)) + os.sep for p in own if p) if o.startswith(home) and o != home]

    def add(top, rel, src):
        e = {"top": top, "rel": rel}
        to = _target(S, e)
        if os.path.isdir(to) or any(os.path.normcase(os.path.realpath(to)).startswith(o) for o in own):
            raise Refused(STRANGE)
        e.update(new=sha(src), old=sha(to))
        if e["new"] != e["old"]:
            files.append(e)
    for d, dn, fs in os.walk(ns):
        dn.sort()
        for f in sorted(fs):
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ns).replace(os.sep, "/")
            if rel.split("/")[0].lower() == "samples" and not os.path.exists(os.path.join(S, *rel.split("/"))):
                raise Refused(NEW_SOUNDS)                                       # (the samples are never touched, so they have to be here already)
            if not mine(rel):
                add(False, rel, p)
    if top_folder(S):
        for f in TOP_FILES:
            if os.path.isfile(os.path.join(new, f)):
                add(True, f, os.path.join(new, f))
    files.sort(key=lambda e: LAST.index(e["rel"]) + 1 if not e["top"] and e["rel"] in LAST else 0)
    other = packages(S) != packages(ns)
    return {"files": files, "loose": other, "repair": other or any(e["rel"].startswith("app/launcher/") or e["rel"] == "app/build_app.bat" for e in files)}


def packages(S) -> tuple:
    """Every Python package a version wants, with its fingerprints."""
    out = []
    for f in ("studio", "separator", "second_ear"):
        try:
            with open(os.path.join(S, "locks", f + ".txt"), encoding="utf-8") as fh:
                out.append(tuple(sorted(x.strip(" \\\n") for x in fh if x.strip() and not x.startswith("#"))))
        except OSError:
            out.append(())
    try:
        with open(os.path.join(S, "install.py"), encoding="utf-8") as fh:
            out.append(tuple(sorted(re.findall(r'"((?:torch|torchaudio)==[^"]+)"', fh.read()))))
    except OSError:
        out.append(())
    return tuple(out)


# ---------------------------------------------------------------- the swap
def _box(S, *p) -> str:
    return os.path.join(S, "_update", *p)


def _write(p, d):
    """On the disk before it counts."""
    with open(p + ".part", "w", encoding="utf-8") as fh:
        json.dump(d, fh)
        fh.flush()
        os.fsync(fh.fileno())
    _move(p + ".part", p)


def _read(p) -> dict:
    try:
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _sound(d) -> bool:
    """Does it say everything a journal has to say? (That its paths are ours is looked at when they are used: _target.)"""
    return isinstance(d, dict) and bool(re.fullmatch(r"update_[\w.]+", str(d.get("back")))) and isinstance(d.get("files"), list) and bool(d["files"]) and all(
        isinstance(e, dict) and isinstance(e.get("rel"), str) and isinstance(e.get("top"), bool) and isinstance(e.get("new"), str) and isinstance(e.get("old"), str) for e in d["files"])


def _newest(S) -> str:
    d = os.path.join(S, "_backups")
    return max((n for n in (os.listdir(d) if os.path.isdir(d) else ()) if re.fullmatch(r"update_[\w.]+", n)), key=lambda n: (n[-15:], n), default="")   # (it ends in its time)


def _journal(S, tries=20):
    """What is being swapped; None = nothing. One that can't be opened just now raises OSError. One that makes no sense: its twin beside the backup - ValueError when that is no better."""
    p = _box(S, "journal.json")
    for i in range(tries):
        try:
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            if _sound(d):
                return d
            raise ValueError("not a journal")
        except FileNotFoundError:
            return None
        except ValueError:
            n = _newest(S)
            d = _read(os.path.join(S, "_backups", n, "journal.json")) if n else {}
            if _sound(d) and d["back"] == n:
                return d
            raise
        except OSError:                                                       # (a virus scanner may hold it for a moment)
            if i == tries - 1:
                raise
            time.sleep(0.1)


def _from_backup(S):
    """The journal and its twin can't be understood: every old file is in the newest backup, which was finished before the journal was begun. (What is only in the new version can't be
    known then; no old file uses it.)"""
    newest = _newest(S)
    if not newest:
        raise Refused(STRANGE)
    root = os.path.join(S, "_backups", newest)
    for at, _ds, fs in os.walk(root):
        for f in fs:
            rel = os.path.relpath(os.path.join(at, f), root).replace("\\", "/")
            if rel == "journal.json":
                continue
            e = {"top": not rel.startswith("studio/"), "rel": rel.removeprefix("studio/")}
            to = _target(S, e)
            if sha(to) != sha(os.path.join(at, f)):
                _keep(os.path.join(at, f), to + ".beatlab-old")
                _move(to + ".beatlab-old", to)
    os.remove(_box(S, "journal.json"))


def _move(a, b, tries=40):
    for i in range(tries):   # a virus scanner may hold a new file for a moment
        try:
            return os.replace(a, b)
        except PermissionError:
            if i == tries - 1:
                raise
            time.sleep(0.1)


def _keep(src, dst):
    """A copy that is on the disk, with its date (Python's own cache goes by it)."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    with open(dst, "rb+") as fh:
        os.fsync(fh.fileno())


def clean(S):
    """Takes away what an update left in its own folder (the backups stay)."""
    for n in ("new", "release.zip", "journal.json", "journal.json.part"):
        p = _box(S, n)
        if _link(p) or _link(_box(S)):
            continue
        if os.path.isdir(p):
            shutil.rmtree(p, ignore_errors=True)
        elif os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass


def _place(root, e) -> str:
    return os.path.join(root, *([] if e["top"] else ["studio"]), *e["rel"].split("/"))


def swap(S, job, step=lambda i: None):
    """job: {from, to, new (folder), files}. Backup, journal, then file by file. An error puts everything back and is raised again."""
    files = job["files"]
    todo = [(e, _target(S, e), _place(job["new"], e)) for e in files]
    for e, to, src in todo:                                                   # exactly what was looked at before
        if sha(src) != e["new"] or sha(to) != e["old"]:
            raise Refused(STRANGE)
    back = os.path.join(S, "_backups", "update_%s_to_%s_%s" % (job["from"], job["to"], time.strftime("%Y%m%d_%H%M%S")))
    for e, to, _src in todo:
        if e["old"]:
            _keep(to, _place(back, e))
            if sha(_place(back, e)) != e["old"]:
                raise OSError("the backup differs")
    j = {"state": "swapping", "from": job["from"], "to": job["to"], "back": os.path.basename(back), "repair": bool(job.get("repair")), "files": files}
    os.makedirs(back, exist_ok=True)
    _write(os.path.join(back, "journal.json"), j)                             # its twin, in case this one is damaged
    _write(_box(S, "journal.json"), j)
    try:
        for i, (e, to, src) in enumerate(todo):
            step(i)
            os.makedirs(os.path.dirname(to), exist_ok=True)
            now = time.time()
            os.utime(src, (now, now))
            _move(src, to)
        if any(sha(to) != e["new"] for e, to, _s in todo):
            raise OSError("a file differs after the swap")
        _write(_box(S, "journal.json"), dict(j, state="swapped"))
    except Exception:
        undo(S)
        raise


def undo(S):
    """The old files back from the backup, last one first. Raises when a file is stuck: the journal stays, the next start tries again."""
    try:
        j = _journal(S)
    except ValueError:
        return _from_backup(S)
    if not j:
        return
    _write(_box(S, "journal.json"), dict(j, state="swapping"))
    back = os.path.join(S, "_backups", j["back"])
    for e in reversed(j["files"]):
        to, now = _target(S, e), sha(_target(S, e))
        if now == e["old"]:
            continue
        if not e["old"]:
            if now == e["new"]:                                               # new in this version; anything else isn't ours
                os.remove(to)
            continue
        if sha(_place(back, e)) != e["old"]:
            raise OSError("the backup differs")
        _keep(_place(back, e), to + ".beatlab-old")
        _move(to + ".beatlab-old", to)
    os.remove(_box(S, "journal.json"))


def removing_mark(S) -> str:
    """The file the uninstaller's helper holds open while it works. Not in the folder it removes."""
    return os.path.join(tempfile.gettempdir(), "beatlab_removing_" + hashlib.sha256(os.path.normcase(os.path.realpath(S)).encode("utf-8", "replace")).hexdigest()[:16])


def being_removed(S) -> bool:
    """Is that helper at work? Windows refuses a file that cmd is writing to, and lets go of it when its window ends, whatever the reason: nothing can run out or be left behind."""
    try:
        with open(removing_mark(S), "r+b"):
            return False
    except PermissionError:
        return True
    except OSError:
        return False


class Lock:
    """One process at a time works on the files (an update, Setup); Windows lets go of it when that process ends, whatever the reason.
    fh: we have it - only then may anything be changed. busy: another process has it, or the folder is being removed (neither: the folder can't be written to)."""

    def __init__(self, S):
        self.fh, self.busy = None, False
        if being_removed(S):
            self.busy = True
            return
        try:
            os.makedirs(_box(S), exist_ok=True)
            self.fh = open(_box(S, "lock"), "a+b")
            if os.name == "nt":
                import msvcrt
                self.fh.seek(0)
                msvcrt.locking(self.fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.busy = self.fh is not None
            self.free()

    def free(self):
        if self.fh:
            self.fh.close()
        self.fh = None


def result(S, ok, j, why="", repair=False):
    _write(_box(S, "result.json"), {"ok": ok, "from": j.get("from", ""), "to": j.get("to", ""), "why": why, "repair": repair})


def recover(S=HERE) -> str:
    """At every start, before anything else is loaded. An update that was cut off is undone; one that had finished is kept. -> "", "undone" or "kept"."""
    if os.environ.pop("BEATLAB_UPDATING", "") or not os.path.isfile(_box(S, "journal.json")):
        return ""                                                             # (started by finish(), which watches it itself)
    lock = Lock(S)
    if not lock.fh:
        return ""
    try:
        try:
            j = _journal(S) or {}
        except OSError:                                                       # it can't be read now: it stays, and the next start tries again
            return ""
        except ValueError:
            j = {}
        if j.get("files") and all(sha(_target(S, e)) == e["new"] for e in j["files"]):
            result(S, True, j, repair=bool(j.get("repair")))
            clean(S)
            return "kept"
        undo(S)
        result(S, False, j, HALF)
        clean(S)
        return "undone"
    finally:
        lock.free()


# ---------------------------------------------------------------- the small process that does it while the app is closed
def _gone(pid, wait=60.0) -> bool:
    if os.name != "nt":
        return True
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = ctypes.c_void_p
    k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    h = k.OpenProcess(0x100000, False, int(pid))
    if not h:
        return True
    try:
        return k.WaitForSingleObject(h, int(wait * 1000)) == 0
    finally:
        k.CloseHandle(h)


def _start(S, args, watched=True):
    env = dict(os.environ, **({"BEATLAB_UPDATING": "1"} if watched else {}))
    return subprocess.Popen([sys.executable, os.path.join(S, "app", "studio_app.py"), *args], cwd=S, env=env, creationflags=NOWIN,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _ask(port, path):
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with op.open("http://127.0.0.1:%d%s" % (port, path), timeout=5) as r:
        return str(r.headers.get("Server") or ""), json.loads(r.read(4 * MB) or b"{}")


def runs(p, port, version, loose, wait=(90.0, 300.0)) -> bool:
    """Does the new version answer, and does its engine load? loose: only the first (Setup has to run before the engine can)."""
    t0, up = time.time(), False
    while time.time() - t0 < wait[1 if up else 0]:
        if p.poll() is not None:
            return up and p.returncode == 0                                   # closed by hand meanwhile is fine
        try:
            who, st = _ask(port, "/api/status")
            if ("/" + version + " ") not in who + " ":
                return False
            up = True
            if loose or not st.get("loading"):
                return loose or not st.get("load_error")
        except (OSError, ValueError):
            pass
        time.sleep(0.5)
    return up                                                                 # slow, but it runs


def _end(p):
    if p.poll() is None and os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=NOWIN)
    elif p.poll() is None:
        p.kill()
    try:
        p.wait(20)
    except subprocess.TimeoutExpired:
        pass


def finish(S, pid, port, args, wait=(90.0, 300.0), patience=(30.0, 7200.0)) -> bool:
    """Waits for the app to end, swaps, starts it again. Whatever goes wrong: the old version runs again."""
    lock, ok, job, t0 = Lock(S), False, _read(_box(S, "job.json")), time.time()
    while not lock.fh and time.time() - t0 < patience[0]:
        time.sleep(0.25)
        lock = Lock(S)
    if not lock.fh:                                                           # Setup was faster: nothing is changed, and the app that is closing comes back
        if being_removed(S):
            return False
        gone = _gone(pid)
        for tell in (lambda: result(S, False, job, STUCK), lambda: os.remove(_box(S, "job.json"))):
            try:
                tell()
            except OSError as e:
                _log(S, e)
        while lock.busy and time.time() - t0 < patience[1]:                   # never while Setup still works on the files
            time.sleep(1.0)
            lock = Lock(S)
        lock.free()
        if gone and not lock.busy and not being_removed(S):
            try:
                _ask(port, "/api/ping")                                       # (Setup's own button, or the user, opened it meanwhile)
            except (OSError, ValueError):
                _start(S, args, watched=False)
        return False
    try:
        if not _gone(pid):
            result(S, False, job, STUCK)
            return False
        try:
            os.remove(_box(S, "job.json"))
            job["new"] = _box(S, "new", "MooNxShaDoOWs-Beat-Lab-v" + job["to"])
            swap(S, job)
            p = _start(S, args)
            ok = runs(p, port, job["to"], bool(job.get("loose")), wait)
            if ok:
                result(S, True, job, repair=bool(job.get("repair")))
            else:
                _end(p)
                undo(S)
                result(S, False, job, BROKEN)
        except Exception as e:
            _log(S, e)
            result(S, False, job, e.why if isinstance(e, Refused) else STUCK if isinstance(e, PermissionError) else HALF)
            ok = False
        for _ in range(0 if ok else 5):                                       # something still held a file: again in a moment
            if not os.path.isfile(_box(S, "journal.json")):
                break
            try:
                undo(S)
            except Exception as e:
                _log(S, e)
                time.sleep(1.0)
        left = not ok and os.path.isfile(_box(S, "journal.json"))
        if not left:
            clean(S)
        if not ok:
            lock.free()                                                       # (what is still left, the app's own start puts right: recover())
            _start(S, args, watched=not left)
        return ok
    finally:
        lock.free()


def _log(S, e):
    import traceback
    try:
        with open(_box(S, "log.txt"), "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + "".join(traceback.format_exception(type(e), e, e.__traceback__)) + "\n")
    except OSError:
        pass


# ---------------------------------------------------------------- the button
class Update:
    """What the app's window sees: step = "" | getting | checking | ask (Setup will be needed: go on?) | restart | failed."""

    def __init__(self, S=HERE, own=lambda: (), ready=lambda: "", leave=None, args=None, port=8765):
        self.S, self.own, self.ready, self.leave, self.args, self.port = S, own, ready, leave, args or [], port
        self.step, self.pct, self.why, self.job, self._stop = "", 0, "", None, False

    def busy(self) -> bool:
        return self.step in ("getting", "checking", "ask", "restart")

    def state(self) -> dict:
        r = _read(_box(self.S, "result.json"))
        return {"step": self.step, "pct": self.pct, "why": self.why, "result": r or None,
                "pending": not self.busy() and os.path.isfile(_box(self.S, "journal.json"))}                     # just started again, still being watched

    def seen(self):
        if os.path.isfile(_box(self.S, "result.json")):
            os.remove(_box(self.S, "result.json"))
        if not self.busy():
            self.step, self.why = "", ""

    def cancel(self):
        self._stop = True
        if self.step == "ask":
            self.step = ""
            clean(self.S)

    def prepare(self, version, now) -> bool:
        """Download, check, unpack, compare. True = it can go straight on. The caller runs this in a thread; now = the version that is running."""
        self.step, self.pct, self.why, self.job, self._stop = "getting", 0, "", None, False
        lock = Lock(self.S)
        try:
            if not lock.fh or os.path.isfile(_box(self.S, "journal.json")):
                raise Refused(STUCK)
            if any(os.path.exists(os.path.join(d, ".git")) for d in (self.S, top_folder(self.S)) if d):
                raise Refused(FROM_GIT)
            clean(self.S)
            rel = look()
            if rel["version"] != version or not ver(version) > ver(now):
                raise Refused(OTHER_VERSION)
            if shutil.disk_usage(self.S).free < rel["size"] * 5 + 300 * MB:
                raise OSError(28, "No space left on device")
            fetch(rel, _box(self.S, "release.zip"), lambda p: setattr(self, "pct", p), lambda: self._stop)
            self.step = "checking"
            new = unpack(_box(self.S, "release.zip"), _box(self.S, "new"), version)
            os.remove(_box(self.S, "release.zip"))
            c = compare(self.S, new, self.own())
            if not c["files"]:
                raise Refused(STRANGE)
            if self._stop:
                raise Refused("")
            self.job = {"from": now, "to": version, "files": c["files"], "repair": c["repair"], "loose": c["loose"]}
            if c["repair"]:
                self.step = "ask"
                return False
            return True
        except Exception as e:
            clean(self.S)
            if isinstance(e, Refused):
                self.step, self.why = ("failed", e.why) if e.why else ("", "")
            else:
                self.step = "failed"
                import plain_errors
                self.why = plain_errors.say(ConnectionError(str(e)) if isinstance(e, TimeoutError) else e)
            return False
        finally:
            lock.free()

    def go(self, loose=False):
        """Hands over to the small process and ends the app. ready() says why not (a beat is being made)."""
        why = self.ready()
        if why or not self.job:
            clean(self.S)
            self.step, self.why = "failed", why or STUCK
            return
        self.step = "restart"
        try:
            _write(_box(self.S, "job.json"), dict(self.job, loose=loose or self.job["loose"]))
            subprocess.Popen([sys.executable, "-B", os.path.join(self.S, "updater.py"), "--finish", str(os.getpid()), str(self.port), *self.args], cwd=self.S,
                             creationflags=NOWIN, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e:
            clean(self.S)
            self.step, self.why = "failed", STUCK
            _log(self.S, e)
            return
        self.leave()


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--finish":
        finish(HERE, int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:])
