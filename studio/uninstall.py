"""MooNxShaDoOW's Beat Lab - uninstall (Windows Settings > Apps > Installed apps, or uninstall.bat).

Removes what the installer put on this PC: the studio's folder contents (its Python environments, ffmpeg, the
instruments, the separator models, the app), the AI models it downloaded to your user folder, the Desktop /
Start-menu shortcuts and its entry in Installed apps. YOUR BEATS, your own sounds and what the studio learned about
your taste are kept unless you tick them - and with "My beats" ticked only what the Beat Lab has a record of making is taken,
never another file in that folder. The files are removed by a small helper that runs after this window closes (Windows can't delete the
Python that is running this window)."""
import glob
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import messagebox

S = os.path.dirname(os.path.abspath(__file__))
NAME = "MooNxShaDoOW's Beat Lab"
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MooNxShaDoOWsBeatLab"
LNK = NAME + ".lnk"
KEEP_BEATS, KEEP_TASTE = "beats", "logs"
BG, CARD, FG, DIM, ACC, BAD = "#12121a", "#1c1c28", "#ececf4", "#8b8ba3", "#8a5cff", "#ff5c7a"


def _is_link(p) -> bool:
    """A symlink or a junction: it points at another place, so nothing behind it is ours to delete or to measure.
    (A OneDrive file is a 'reparse point' too, but not one that points elsewhere: only the 'name surrogate' bit counts.)"""
    try:
        st = os.lstat(p)
    except (OSError, ValueError):
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_reparse_tag", 0) & 0x20000000)


def _ls(d) -> list:
    """Full paths of what is in a folder; [] when it can't be read (then it is left alone)."""
    try:
        return [os.path.join(d, n) for n in sorted(os.listdir(d))]
    except (OSError, ValueError):
        return []


def size_of(path) -> int:
    n, todo = 0, [path]
    while todo:
        p = todo.pop()
        try:
            if _is_link(p):
                continue
            if os.path.isdir(p):
                todo += _ls(p)
            else:
                n += os.path.getsize(p)
        except OSError:
            pass
    return n


def gb(n) -> str:
    if 0 < n < 1024 ** 2:            # a few recipes of his own sounds are small, not nothing
        return "under 1 MB"
    return f"{n / 1024 ** 3:.1f} GB" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.0f} MB"


def user_models() -> list:
    """Only the Beat Lab's own downloads in the shared user caches - never anything else there."""
    home = os.path.expanduser("~")
    hf = os.environ.get("HF_HUB_CACHE") or os.path.join(os.environ.get("HF_HOME") or os.path.join(home, ".cache", "huggingface"), "hub")
    out = [p for p in (os.path.join(hf, "models--" + n) for n in ("laion--larger_clap_general", "facebook--audiobox-aesthetics", "adefossez--HTDemucs"))
           if os.path.isdir(p)]
    th = os.path.join(os.environ.get("TORCH_HOME") or os.path.join(home, ".cache", "torch"), "hub", "checkpoints")
    out += [p for p in glob.glob(os.path.join(th, "*.th")) if re.match(r"^[0-9a-f]{8}-[0-9a-f]{8}\.th$", os.path.basename(p))]   # demucs
    return out


def top_folder() -> str:
    """The release layout: <Beat Lab>\\Setup.bat + <Beat Lab>\\studio (this folder). '' for a flat install."""
    top = os.path.dirname(S)
    return top if os.path.basename(S).lower() == "studio" and any(os.path.isfile(os.path.join(top, f))
                                                                   for f in ("Setup.exe", "Setup.bat")) else ""


TOP_FILES = ("Setup.exe", "Uninstall.exe", "Setup.bat", "Uninstall.bat", "README.md", "LICENSE", "CREDITS.md", "CHANGELOG.md", ".gitignore")


# ---------------------------------------------------------------- what the Beat Lab makes in a beats folder
# The folder can be a general one (Music), so only these names are ours there: {name pattern: None = a file, {...} = a folder
# and what is ours inside it}. A name that only looks similar (".._vocals.mp3", "Song (Remix).mp3") is the user's.
# A name alone is no proof either ("MySong_140BPM_Am.mp3" can be anybody's): a beat is ours when the studio has its own record of making it
# (_recorded), a settings file when it says so inside. Everything else stays.
_AGAIN = r"(?:_(?:mix|rev|alt|\d{6}|v\d+|s\d+))*"          # an edit, a second take, the time when the name was taken
_KEY = r"[A-G][#b]?m?"
_BEAT = r"(?P<beat>(?:[A-Za-z0-9&]+_\d+BPM_" + _KEY + r"(?:_Hook1@\d+s)?(?:_Hook2@\d+s)?(?:_NoHook)?|[A-Za-z0-9_-]+_Remix)" + _AGAIN + ")"
OUR_MP3 = "a beat with our mark"                            # its name isn't enough: a file of the user's can have taken its place (_marked, _as_made)
MIXER_KIND = "MooNxShaDoOW's Beat Lab - Mixer settings"     # what a saved Mixer settings file says it is (studio_parts/07_beats.py)
_TAG = r"[\d.]+BPM " + _KEY
OURS = {
    _BEAT + r"\.mp3": OUR_MP3,
    _BEAT + r"\.mp3(?:\.(?:tagging|keep|safe)\.mp3|\.\d+\.beatlab-part)": None,
    r"_check_\d+_\d+\.tmp": None,
    "stems": {_BEAT: {r"\.?(?:drums|bass|melody|vocals)(?:\.tmp)?\.(?:mp3|wav)": None}},
    "parts": {_BEAT: {r"(?:drums|bass|guitar|piano|other|vocals|melody_all|melody_less_reverb)\.wav": None}},
    "Pro Exports": {_BEAT + r"(?: \(\d+\))*": {r"Read me\.txt": None, _TAG + r" - (?:Master|Unmastered mix)\.wav": None,
                                             "Ready to send": {r"Cover\.jpg": None, r".+ - (?:" + _TAG + r"|Remix)(?: \((?:no tag|louder)\))?\.(?:mp3|wav)": None},
                                             "Stems": {r"\d\d .+ - " + _TAG + r"\.wav": None},
                                             "MIDI": {r"\d\d .+ - " + _TAG + r"\.mid": None}}},
    "Lyrics": {_BEAT + r"\.json(?:(?:\.\d+-\d+)?\.tmp)?": None},
    "Mixer Settings": {r".+\.json(?:(?:\.\d+-\d+)?\.tmp)?": MIXER_KIND},
    "benchmark": {r"\d{8}_\d{4}": {r"\d\d_" + _BEAT + r"\.mp3": None, r"(?:SCORECARD|MY_SCORES)\.txt": None}},
}
# The program's own things at the top of the studio folder. Needed only when anything else there may be the user's: the
# settings can't be read, or the studio folder itself is the beats folder.
PROGRAM_DIRS = {".venv", ".sep_venv", ".aes_venv", "app", "docs", "locks", "logs", "models", "runtime", "samples", "sep_models",
                "studio_parts", "tests", "_backups", "_backups_portable", "_update", "_to_delete", "__pycache__", "ace-step-1.5"}
PROGRAM_FILES = r".+\.(?:py|pyc|bat)|[A-Z_]+\.md|agent_guide\.md|INSTALLED\.txt|LICENSE|\.gitignore|" \
                r"(?:studio_config|studio_config\.example|tuning|style_songs|genre_ears|drum_homes|song_courses)\.json"


def _program(p) -> bool:
    n = os.path.basename(p)
    return n.lower() in PROGRAM_DIRS if os.path.isdir(p) else bool(re.fullmatch(PROGRAM_FILES, n))


def _recorded(logs) -> dict:
    """{the name of every beat the studio wrote down as its own: when}. A report (sessions) or, without one, a Mixer project for each. Its first moment: a rating rewrites a report later."""
    out = {}
    for sub, end in (("projects", ".pkl"), ("sessions", ".txt")):
        for d in logs:
            for p in _ls(os.path.join(d, sub)):
                n = os.path.basename(p).lower()
                if n.endswith(end):
                    try:
                        st = os.stat(p)
                        out[n[:-len(end)]] = min(st.st_mtime, st.st_ctime)
                    except OSError:
                        pass
    return out


SAME_TIME = 60.0   # seconds (433 real beats: none is newer than its report at all)


def _as_made(p, when) -> bool:
    """The studio writes a beat and its report in the same moment, and keeps a beat's date when it changes its tags: one that is newer was changed by somebody - a voice recorded over it,
    saved under the same name (many programs keep the tags)."""
    try:
        return os.path.getmtime(p) <= when + SAME_TIME
    except OSError:
        return False


def _marked(p) -> bool:
    """Is this MP3 one the studio wrote? Every version since 1.0 writes its name into the tag at the front ("encoded by")."""
    try:
        with open(p, "rb") as fh:
            h = fh.read(10)
            if h[:3] != b"ID3" or len(h) < 10:
                return False
            n = h[6] << 21 | h[7] << 14 | h[8] << 7 | h[9]
            tag = fh.read(min(n, 1 << 25))
    except OSError:
        return False
    for m in re.finditer(b"TENC", tag):
        t = tag[m.end():m.end() + 200]
        if any("MooNxShaDoOW's Beat Lab".encode(c) in t for c in ("latin-1", "utf-16-le", "utf-16-be")):
            return True
    return False


def _made_here(folder, known, names=None, alike=None) -> tuple:
    """(files, folders) the Beat Lab made in this beats folder. The folders may hold other files too.
    known: _recorded(). alike collects what has the name of a beat but isn't known: it stays."""
    files, dirs = [], []
    for p in _ls(folder):
        if _is_link(p):
            continue
        isdir = os.path.isdir(p)
        for pat, inside in (OURS if names is None else names).items():
            m = re.fullmatch(pat, os.path.basename(p), re.I if isdir else 0) if isdir == isinstance(inside, dict) else None
            if m:
                beat = m.groupdict().get("beat", "").lower()
                if beat and beat not in known or isinstance(inside, str) and not (
                        _marked(p) and _as_made(p, known[beat]) if inside == OUR_MP3 else _read(p)[0].get("kind") == inside):
                    if alike is not None:
                        alike.append(p)
                elif isdir:
                    f, d = _made_here(p, known, inside, alike)
                    files += f
                    dirs += d + [p]
                else:
                    files.append(p)
                break
    return files, dirs


# ---------------------------------------------------------------- where the user's things are
def _key(p) -> str:
    """One spelling per place: letter case, slashes, short names, links and drive letters made with subst all resolved."""
    return os.path.normcase(os.path.realpath(p))


def _own_key(p) -> str:
    """Like _key, but a link is itself, not the place it points at."""
    p = os.path.abspath(p)
    return os.path.normcase(os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)))


def _within(p, folder) -> bool:
    """Both from _key: p is this folder or lies in it."""
    return p == folder or p.startswith(folder.rstrip(os.sep) + os.sep)


def _read(path) -> tuple:
    """(settings, are they all we need to know?). A file that isn't there was simply never written - but one set aside as
    damaged (safe_files.py: name.damaged-...) may have named a beats folder that the new file doesn't."""
    whole = not any(os.path.basename(p).lower().startswith(os.path.basename(path).lower() + ".damaged-") for p in _ls(os.path.dirname(path)))
    if not os.path.lexists(path):
        return {}, whole
    try:
        with open(path, encoding="utf-8-sig") as fh:
            d = json.load(fh)
        return (d, whole) if isinstance(d, dict) else ({}, False)
    except (OSError, ValueError, RecursionError):
        return {}, False


def kept_folders(studio, top="", env=None) -> tuple:
    """(beats folders, taste folders, are the settings complete?) - the beats folder in use comes first.
    Same order as the app and studio_paths. They are read here again, not imported: an import hides a damaged file."""
    env = os.environ if env is None else env
    cfg, ok1 = _read(os.path.join(studio, "studio_config.json"))
    app, ok2 = _read(os.path.join(studio, "app", "app_settings.json"))
    sure, data = ok1 and ok2, env.get("BEATLAB_DATA") or ""

    def places(v, *bases):
        """A setting as full paths. One without a drive counts from the folder the studio was started in: each likely one."""
        nonlocal sure
        if v is None or isinstance(v, str) and not v.strip():
            return []
        try:
            out = [os.path.abspath(os.path.join(b, os.path.expanduser(v.strip()))) for b in bases or (studio, os.path.join(studio, "app"))]
            for p in out:
                _key(p)
            return out
        except (AttributeError, ValueError, OSError):        # not a text, or not a path at all
            sure = False
            return []
    beats = places(app.get("beats_dir"))
    if data:
        beats += places(os.path.join(data, "beats"))
    beats += places(cfg.get("beats_dir")) + places(env.get("BEATS_DIR")) + [os.path.join(studio, KEEP_BEATS)]
    if top:
        beats.append(os.path.join(top, "My Beats"))
    logs = (places(os.path.join(data, "logs")) if data else []) + places(cfg.get("log_dir")) + [os.path.join(studio, KEEP_TASTE)]
    return beats, logs, sure


def own_sounds(studio) -> list:
    """What he imported or designed himself (my_sounds.py) and his own producer tag."""
    return [os.path.join(studio, "samples", "_mine"), os.path.join(studio, "samples", "producer_tag", "my_tag.wav")]


def _with_beats(folder, known, skip) -> list:
    """Folders in the studio that hold beats though no setting names them (any more): he picked another folder since."""
    out, todo = [], [p for p in _ls(folder) if os.path.basename(p).lower() not in skip]
    if any(re.fullmatch(_BEAT + r"\.mp3", os.path.basename(p)) for p in todo):
        out.append(folder)
    while todo:
        p = todo.pop()
        if _is_link(p) or not os.path.isdir(p) or any(_within(_key(p), k) for k in known):
            continue
        inside = _ls(p)
        if any(re.fullmatch(_BEAT + r"\.mp3", os.path.basename(q)) for q in inside):
            out.append(p)
        todo += inside
    return out


# ---------------------------------------------------------------- the choice
def plan(studio, top="", beats=False, taste=False, sounds=False, extra=(), env=None) -> dict:
    """Everything the uninstaller will remove, as exact lists. Only looks, never changes anything.

    files   deleted one by one            dirs   removed whole: nothing in them is kept
    links   only the link goes            empty  removed only if nothing is left in them (deepest first)
    made    the beats among the files     where  the folders those are in (for the question)
    alike   named like ours, but the studio has no record of making them: they stay
    sizes   what each line of the window frees when it is ticked: {"beats", "taste", "sounds"} -> paths
    show    the folder to open afterwards, "" if nothing stays
    sure    False when the settings can't be read: whatever isn't surely the program's then stays
    extra = files and folders outside the studio that go too (the AI models)."""
    known, logs, sure = kept_folders(studio, top, env)
    home = _key(studio)
    around = [k for k in map(_key, known) if _within(home, k)]             # a beats folder that contains the studio itself
    known += _with_beats(studio, [k for k in map(_key, known) if k not in around], PROGRAM_DIRS if sure else ())
    once = {}
    for p in known:                                                        # each place once, in its first spelling
        once.setdefault(_key(p), p)
    known = list(once.values())
    mine = own_sounds(studio)
    keep = known + ([] if taste else logs) + ([] if sounds else mine)
    # A beats folder stays even with "My beats" ticked: what is ours in it is listed file by file further down.
    loose = not sure or any(_key(p) == home for p in keep)                 # then only what is surely the program goes
    keep = [p for p in keep if not _within(home, _key(p))]
    kept = {k for p in keep for k in (_key(p), _own_key(p), os.path.normcase(os.path.abspath(p)))}
    out = {"files": [], "links": [], "dirs": [], "empty": [], "made": [], "where": [], "alike": [], "show": "", "sure": sure}

    def take(p):
        k = _own_key(p)
        if not os.path.lexists(p) or any(_within(k, x) for x in kept):
            return
        holds = any(_within(x, k) for x in kept)
        if _is_link(p):
            if not holds:
                folder = getattr(os.lstat(p), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_DIRECTORY
                out["links" if folder else "files"].append(p)
        elif not os.path.isdir(p):
            out["files"].append(p)
        elif holds:
            for q in _ls(p):
                take(q)
            out["empty"].append(p)
        else:
            out["dirs"].append(p)
    for p in _ls(studio):
        if not loose or _program(p):
            take(p)
    if top:                              # the launchers and READMEs at the top go too - only your kept folders stay
        for f in TOP_FILES + (".github",):
            take(os.path.join(top, f))
    for p in extra:
        take(p)
    if beats:
        proven = _recorded(logs)
        for p in known:
            root = os.path.realpath(p) if _is_link(p) else p
            f, d = _made_here(root, proven, alike=out["alike"])
            if f:
                out["made"] += f
                out["where"].append(root)
            out["empty"] += d
            k = _key(root)
            if not _within(home, k):
                out["empty"].append(root)
                if _within(k, _key(top or studio)):                        # in our own folder an empty one is a leftover
                    todo = _ls(root)
                    while todo:
                        q = todo.pop()
                        if os.path.isdir(q) and not _is_link(q):
                            out["empty"].append(q)
                            todo += _ls(q)
        out["files"] += out["made"]
    out["sizes"] = {"beats": out["made"], "taste": [p for p in logs if _within(_key(p), home) and _key(p) != home], "sounds": mine}
    out["empty"] += [studio] + ([top] if top else [])
    out["empty"] = [os.path.realpath(p) if _is_link(p) else p for p in out["empty"]]   # rmdir on a link would drop the link
    out["empty"].sort(key=lambda p: -p.rstrip(os.sep).count(os.sep))
    for k in ("files", "links", "dirs", "empty", "made"):
        out[k] = list(dict.fromkeys(out[k]))
    if not beats and os.path.isdir(known[0]):
        out["show"] = known[0]
    elif loose or any(os.path.lexists(p) and _within(_key(p), home) for p in keep):
        out["show"] = studio
    return out


TRIES, ROUNDS, FIRST, GAP = 60, 50, 3, 5     # how often the helper tries by itself, how often it may be asked to go on, the seconds before it begins and between two tries
HELPER = """@echo off
chcp 65001 >nul
title Removing {name}
echo Removing {name} - this window closes by itself when it's done.
set LEFT=
call :work 9>"{mark}"
del "{mark}" >nul 2>nul
for /f "usebackq tokens=1* delims=|" %%A in ("{list}") do if %%A==X if exist "%%B" start "" explorer "%%B"
del "{list}"
(goto) 2>nul & del "%~f0"
exit /b
:work
rem While this part runs it holds the mark open: no Setup, update or second uninstall begins in the folder (updater.being_removed).
"%SystemRoot%\\System32\\ping.exe" -n {first} 127.0.0.1 >nul
set ROUND=0
:more
set TRY=0
:again
for /f "usebackq tokens=1* delims=|" %%A in ("{list}") do (
  if %%A==F if not exist "%%B\\*" del /f /q /a "%%B" >nul 2>nul
  if %%A==L rmdir "%%B" 2>nul
  if %%A==D if exist "%%B" rmdir /s /q "%%B" 2>nul
  if %%A==E rmdir "%%B" 2>nul
)
set LEFT=
for /f "usebackq tokens=1* delims=|" %%A in ("{list}") do if not %%A==E if not %%A==X if exist "%%B" set LEFT=1
if not defined LEFT exit /b
set /a TRY+=1
if %TRY%==1 echo Some files are still in use. Close the Beat Lab - this tries again by itself every few seconds.
if %TRY% GEQ {tries} goto stuck
"%SystemRoot%\\System32\\ping.exe" -n {gap} 127.0.0.1 >nul
goto again
:stuck
set /a ROUND+=1
echo.
echo These are still in use:
for /f "usebackq tokens=1* delims=|" %%A in ("{list}") do if not %%A==E if not %%A==X if exist "%%B" echo   %%B
echo Restart the PC and delete them yourself, or press a key here to try again.
if %ROUND% GEQ {rounds} exit /b
pause >nul
goto more
"""


def _mark_name() -> str:
    """Beside the helper, in the same folder for temporary files."""
    try:
        import updater
        return os.path.basename(updater.removing_mark(S))
    except Exception:                                                         # a damaged Beat Lab: nothing else could look at it either
        return f"beatlab_removing_{os.getpid()}"


def write_helper(p, folder) -> str:
    """The helper .bat, and beside it the list it works through (F file, L link, D whole folder, E if empty, X show).
    The paths are not in the .bat: there cmd would read % in a folder's name as a variable, but what it reads from a list
    it takes as it is - also & ^ ! and names in any alphabet (both files are UTF-8, hence chcp 65001).
    The names carry this process's number: cmd reads a .bat while it runs, so a second helper must not replace the first."""
    name = f"beatlab_uninstall_{os.getpid()}"
    rows = [k + "|" + x for k, xs in (("F", p["files"]), ("L", p["links"]), ("D", p["dirs"]), ("E", p["empty"]),
                                      ("X", [p["show"]] if p["show"] else [])) for x in xs]
    bat, lst = os.path.join(folder, name + ".bat"), os.path.join(folder, name + ".txt")
    with open(lst, "w", encoding="utf-8", newline="\r\n") as fh:
        for r in rows:
            try:
                r.encode("utf-8")
            except UnicodeEncodeError:   # a broken name (half a character): cmd couldn't find it, so it stays
                continue
            fh.write(r + "\n")
    with open(bat, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(HELPER.replace("{name}", NAME.replace("'", "")).replace("{list}", name + ".txt").replace("{mark}", _mark_name()).replace("{tries}", str(TRIES)).replace("{rounds}", str(ROUNDS)).replace("{first}", str(FIRST + 1)).replace("{gap}", str(GAP + 1)))
    return bat


def _to_us(link, folder=S) -> bool:
    """Does this shortcut open the copy in this folder? Another Beat Lab on the same PC keeps its own."""
    try:
        with open(link, "rb") as fh:
            b = fh.read().lower()
        f = folder.rstrip("\\/").lower() + "\\"
        return f.encode("utf-16-le") in b or f.encode("mbcs", "replace") in b
    except Exception:
        return False


def shortcuts() -> list:
    out = []
    try:
        sys.path.insert(0, S)
        import studio_paths
        desk = studio_paths._windows_desktop() or os.path.join(os.path.expanduser("~"), "Desktop")
    except Exception:
        desk = os.path.join(os.path.expanduser("~"), "Desktop")
    progs = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs")
    for d in (desk, progs):
        p = os.path.join(d, LNK)
        if os.path.isfile(p) and _to_us(p):
            out.append(p)
    return out


def unregister():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY) as k:
            if _key(winreg.QueryValueEx(k, "InstallLocation")[0]) != _key(S):   # the entry of another copy on this PC
                return
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_KEY)
    except Exception:
        pass


def _reserve():
    """The folder for us alone (updater.Lock) until the helper takes over: no Setup and no update can begin meanwhile. None: updater.py is missing or damaged, so nothing else could
    be working with it either - a broken Beat Lab can still be removed."""
    try:
        import updater
        return updater.Lock(S)
    except Exception:
        return None


def _hand_over(wait=10.0):
    """Keeps the folder until the helper holds it (updater.being_removed)."""
    try:
        import updater
        t0 = time.time()
        while not updater.being_removed(S) and time.time() - t0 < wait:
            time.sleep(0.05)
    except Exception:
        pass


class Uninstall(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Uninstall " + NAME)
        self.configure(bg=BG)
        self.geometry("640x510")
        try:
            self.iconbitmap(os.path.join(S, "app", "app.ico"))
        except Exception:
            pass
        b = tk.Frame(self, bg=BG)
        b.pack(fill="both", expand=True, padx=26, pady=20)
        tk.Label(b, text="Uninstall " + NAME, bg=BG, fg=FG, font=("Segoe UI Semibold", 18)).pack(anchor="w")
        tk.Label(b, text="From: " + S, bg=BG, fg=DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 12))
        if os.path.isfile(os.path.join(S, "MASTER_MEMORY.md")):     # the creator's own working studio - never
            tk.Label(b, text="This is the creator's working studio - uninstall is switched off here.", bg=BG, fg=BAD,
                     font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=20)
            tk.Button(b, text="Close", command=self.destroy, bg=CARD, fg=FG, relief="flat", padx=16, pady=6).pack(anchor="e")
            return
        self.card = tk.Frame(b, bg=CARD)
        self.card.pack(fill="x")
        self.v_prog = tk.BooleanVar(value=True)
        self.v_models = tk.BooleanVar(value=True)
        self.v_beats = tk.BooleanVar(value=False)
        self.v_sounds = tk.BooleanVar(value=False)
        self.v_taste = tk.BooleanVar(value=False)
        self.lbl = {}
        for key, var, text, locked in (("prog", self.v_prog, "The program: Python, tools, instruments, separator models, the app", True),
                                       ("models", self.v_models, "AI models it downloaded to your user folder", False),
                                       ("beats", self.v_beats, "My beats - kept unless you tick this", False),
                                       ("sounds", self.v_sounds, "My own sounds - kept unless you tick this", False),
                                       ("taste", self.v_taste, "What the studio learned about my taste (the logs folder)", False)):
            row = tk.Frame(self.card, bg=CARD)
            row.pack(fill="x", padx=14, pady=6)
            cb = tk.Checkbutton(row, text=text, variable=var, bg=CARD, fg=FG, selectcolor="#2a2a3a", activebackground=CARD,
                                activeforeground=FG, font=("Segoe UI", 10), state="disabled" if locked else "normal")
            cb.pack(side="left")
            self.lbl[key] = tk.Label(row, text="...", bg=CARD, fg=DIM, font=("Segoe UI", 9))
            self.lbl[key].pack(side="right")
        tk.Label(b, text="Close the Beat Lab before you continue.", bg=BG, fg=DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=10)
        bar = tk.Frame(b, bg=BG)
        bar.pack(side="bottom", fill="x")
        tk.Button(bar, text="Uninstall", command=self.go, bg=BAD, fg="white", relief="flat", font=("Segoe UI Semibold", 11),
                  padx=18, pady=7, cursor="hand2").pack(side="right")
        tk.Button(bar, text="Cancel", command=self.destroy, bg=CARD, fg=FG, relief="flat", font=("Segoe UI", 11),
                  padx=18, pady=7).pack(side="right", padx=10)
        threading.Thread(target=self.measure, daemon=True).start()
        self.after(300, self._show_sizes)

    def measure(self):
        top = top_folder()
        p = plan(S, top)
        full = plan(S, top, beats=True)["sizes"]
        sizes = {"prog": sum(size_of(x) for x in p["files"] + p["dirs"]), "models": sum(size_of(x) for x in user_models())}
        sizes.update({k: sum(size_of(x) for x in full[k]) for k in full})
        self.sizes = sizes          # shown by _show_sizes on the window's own thread (tkinter isn't thread-safe)

    def _show_sizes(self):
        if getattr(self, "sizes", None) is None:
            self.after(300, self._show_sizes)
            return
        for k, n in self.sizes.items():
            self.lbl[k].configure(text=gb(n))

    def go(self):
        lock = _reserve()
        if lock and not lock.fh:
            messagebox.showwarning("Uninstall", "Setup, an update or another uninstall is still working in this folder. Let it finish or close it, then try again." if lock.busy else
                                   "This folder can't be changed right now. Close other programs that use it, then try again.", parent=self)
            return
        try:
            self._go()
        finally:
            if lock:
                lock.free()

    def _go(self):
        beats, sounds = self.v_beats.get(), self.v_sounds.get()
        p = plan(S, top_folder(), beats, self.v_taste.get(), sounds, user_models() if self.v_models.get() else ())
        what = "Remove " + NAME + " from this PC?"
        if p["where"]:
            what += ("\n\nYOUR BEATS WILL BE DELETED TOO - this can't be undone. They are in:\n" + "\n".join(p["where"])
                     + "\nOther files there stay.")
        if p["alike"]:
            what += (f"\n\n{len(p['alike'])} more there are named like the Beat Lab's, but it can't be sure that it made them, so they stay. "
                     "Delete them yourself if you don't want them.")
        if sounds and any(os.path.lexists(x) for x in p["sizes"]["sounds"]):
            what += "\n\nYOUR OWN SOUNDS WILL BE DELETED TOO - this can't be undone."
        if not p["sure"]:
            what += "\n\nThe Beat Lab's settings can't be read, so files it doesn't know will stay."
        if not messagebox.askyesno("Uninstall", what, icon="warning", parent=self):
            return
        p["files"] += shortcuts()
        bat = write_helper(p, tempfile.gettempdir())     # first: if it can't be written, nothing has changed yet
        try:   # by its short name from its own folder: a user name with & or ^ in it would break the command line
            subprocess.Popen(["cmd", "/d", "/c", ".\\" + os.path.basename(bat)], cwd=os.path.dirname(bat),
                             creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
        except OSError as e:
            for f in (bat, bat[:-4] + ".txt"):
                os.remove(f)
            messagebox.showerror("Uninstall", f"Windows didn't start it, so nothing was removed ({e}).", parent=self)
            return
        _hand_over()
        unregister()
        self.destroy()


if __name__ == "__main__":
    Uninstall().mainloop()
