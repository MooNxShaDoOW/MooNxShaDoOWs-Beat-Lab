"""MooNxShaDoOW's Beat Lab - the standalone app (MooNxShaDoOW 17 Dec: 'port it as a Windows program without Bionic').

The same studio (studio_mcp.py, its team, rules and reports) - called directly, without a chat model in between.
A small local server (127.0.0.1 only: no other computer can reach it) serves the interface in ui/ and runs one studio job at
a time. Beats are made on this PC; the internet is used only for song links, looking up a song or an unknown style,
keeping the YouTube downloader working and asking GitHub for a newer version.
Started by "ShaDoOWs Studio.exe" (launcher/), which opens the interface as its own app window.

Built for mid-range PCs: the studio loads ONCE in the background while the window is already usable, runs at
below-normal priority with a capped number of CPU threads, and the "Balanced" profile renders one audition per beat.
Rules (developer notes, app/RULES.md - the people's Guide is app/ui/guide.js): every request goes to the studio exactly as typed; the Head of Quality's line comes first;
the app never deletes or moves any file; beats stay in the beats folder; reports are opened, never changed.
"""
import json
import mimetypes
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if sys.stdout is None or sys.stderr is None:   # started hidden (pythonw, no console): everything printed goes to a log
    _log = open(os.path.join(APP_DIR, "app_log.txt"), "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stdout or _log
    sys.stderr = sys.stderr or _log
STUDIO_DIR = os.path.dirname(APP_DIR)
UI_DIR = os.path.join(APP_DIR, "ui")
SETTINGS_FILE = os.path.join(APP_DIR, "app_settings.json")
VERSION = "1.7.2"
REPO = "MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab"
UPDATING = "Beat Lab is updating. Wait until it's done."
UPDATE_FILE = os.path.join(APP_DIR, "update.json")
sys.path[:0] = [STUDIO_DIR, APP_DIR]   # (both: a test or another program may load this file from elsewhere)
import updater
if __name__ == "__main__":
    try:   # an update that was cut off (a power cut): undone before anything else is loaded
        updater.recover(STUDIO_DIR)
    except Exception:
        traceback.print_exc()
import safe_files as SF
import voice as VOICE
import song_file as SONG
try:   # paths written down for this install, if there are any: the helper programs find their Python there
    for k_, v_ in json.load(open(os.path.join(STUDIO_DIR, "runtime", "env.json"), encoding="utf-8")).items():
        os.environ.setdefault(k_, v_)
except Exception:
    pass

DEFAULTS = {"profile": "balanced", "lang": "en", "accent": "violet", "chime": "on", "notify": "on", "libview": "list",
            "theme": "midnight", "density": "comfortable", "nickname": "", "album": "", "report_lang": "", "beats_dir": "",
            "stems": "off", "learn": "on", "learn_since": ""}
LANG_CODES = ["en", "ar", "zh", "hi", "es", "fr", "bn", "pt", "ru", "ur", "tr", "id", "ja", "ko", "de"]
PROFILES = {   # mid-range PCs first
    # 22 Dec (MooNxShaDoOW: "it depends on each user's PC ... some PCs are already under heavy load"): Light = half the
    # cores, one thing at a time. Every profile also asks speed.py before each beat and backs off when the PC is busy.
    "light":    {"auditions": 1, "threads_frac": 0.5, "priority": "below_normal", "label": "Light (older or busy PC)"},
    # all cores in both: idle cores only waste time. "below normal" priority is what keeps the PC smooth - Windows serves
    # whatever you're doing first, and the studio gets everything that's left (Bionic ran it like this, full speed)
    "balanced": {"auditions": 1, "threads_frac": 1.0, "priority": "below_normal", "label": "Balanced (mid-range PC)"},
    "best":     {"auditions": 2, "threads_frac": 1.0, "priority": "normal", "label": "Best quality (strong PC)"},
}


_UNREAD = {"settings": False}   # the settings were there at the start, but couldn't be read


def load_settings() -> dict:
    try:
        d = SF.read(SETTINGS_FILE, {}, strict=True)
        _UNREAD["settings"] = False
    except OSError:
        d = {}
        _UNREAD["settings"] = True
    return {**DEFAULTS, **d}


_swap = SF.swap


def save_settings(d: dict) -> None:
    with SF.changing(SETTINGS_FILE):
        if _UNREAD["settings"]:   # started with the defaults: what was changed since goes on top of what is really in the file
            d.update({**DEFAULTS, **SF.read(SETTINGS_FILE, {}, strict=True), **{k: v for k, v in d.items() if v != DEFAULTS.get(k)}})
            _UNREAD["settings"] = False
        SF.write(SETTINGS_FILE, d, indent=1)


SETTINGS = load_settings()
ALBUMS_FILE = os.path.join(APP_DIR, "albums.json")   # beat file -> album (also written into each MP3's tags)


def _settings_out() -> dict:
    try:
        bd = _paths().BEATS_DIR
    except Exception:
        bd = ""
    try:
        tg = _tag_state()
    except Exception:
        tg = {"on": True, "own": ""}
    return {**SETTINGS, "nick": nickname(), "album_now": album_now(), "beats_dir_now": bd,
            "tag": "on" if tg["on"] else "off", "tag_file": tg["own"]}


def nickname() -> str:
    """The producer's name: the greeting and the artist on every beat. Set once in Settings (asked on first start). Never the Windows account's
    name: that is often a real name, and beats are shared."""
    return (SETTINGS.get("nickname") or "").strip() or "Producer"


def album_now() -> str:
    """The album new beats go into (Settings); by default '<nickname>'s Beats'."""
    return (SETTINGS.get("album") or "").strip() or f"{nickname()}'s Beats"


def load_albums(strict=False) -> dict:
    """strict: before a save (safe_files.py)."""
    return SF.read(ALBUMS_FILE, {}, strict)


def save_albums(d: dict) -> None:
    SF.write(ALBUMS_FILE, d, indent=1, ensure_ascii=False)


def _limit_threads(profile: str) -> None:
    """Before the heavy libraries load: cap their CPU threads so the PC stays usable while a beat renders."""
    n = max(2, int((os.cpu_count() or 4) * PROFILES.get(profile, PROFILES["balanced"])["threads_frac"]))
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ.setdefault(k, str(n))


def _set_priority(profile: str) -> None:
    if os.name != "nt":
        return
    import speed
    speed.full_speed(profile != "light")
    try:
        import ctypes
        cls = {"below_normal": 0x4000, "normal": 0x20}[PROFILES.get(profile, PROFILES["balanced"])["priority"]]
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), cls)
    except Exception:
        pass


_limit_threads(SETTINGS["profile"])
_set_priority(SETTINGS["profile"])

# ---------------------------------------------------------------- the studio (loaded once, in the background)
STATE = {"loading": True, "load_error": "", "S": None, "paths": None}
JOB = {"running": False, "text": "", "t0": 0.0, "result": "", "error": "", "card": None, "n": 0, "stopping": False,
       "kind": "", "eta": None}
JOB_LOCK = threading.Lock()
RECENT = []         # the last 40 finished jobs, oldest first: {n, request, card, removed} (agents: with several jobs in a row "last" alone lost some)
QUEUE = []          # requests waiting their turn (one studio job at a time)
QUEUE_LOCK = threading.Lock()
SAVE_LOCK = threading.RLock()   # 23 Dec (stress test): settings, ratings, albums and lyrics are saved one at a time - 8 at once lost a third of them


def _kind(text: str) -> str:
    t = text.lower()
    if t.startswith("mixer edit {"):
        return "mixer"
    if t.startswith("pro export {"):
        return "export"
    if re.search(r"self ?test|is everything ok|health|doctor", t):
        return "health"
    if re.search(r"\bcheck\b|is it good|which version", t):
        return "check"
    if re.search(r"swap|instruments of", t):
        return "swap"
    if re.search(r"\bbeat\s+like\b", t):    # "make a beat like <link>" is a new beat from a reference, not a remix
        return "beat like"                    # (18 Dec: Moses's was filed as a remix - wrong ETA, wrong history)
    if re.search(r"remix|remake|https?://|youtu", t):
        return "remix"
    m = re.search(r"\b(\d)\s+(?:\w+\s+)?beats\b", t)
    return f"beat x{m.group(1)}" if m and m.group(1) != "1" else "beat"


def _eta(kind: str):
    """How long this kind of request took lately on THIS PC (median of the last 8), in seconds."""
    try:
        h = json.load(open(HISTORY_FILE, encoding="utf-8"))
        d = sorted(x["secs"] for x in h if x.get("kind") == kind and x.get("secs"))[-8:]
        if d:
            return int(sorted(d)[len(d) // 2])
        if kind.startswith("beat x"):
            one = sorted(x["secs"] for x in h if x.get("kind") == "beat" and x.get("secs"))
            if one:
                return int(one[len(one) // 2] * int(kind[-1]))
    except Exception:
        pass
    return None


def show_text(text: str) -> str:
    """What the window shows for a request ('mixer edit {json}' -> 'Mixer: <beat> - <what changes>')."""
    if str(text).startswith("mixer edit {"):
        try:
            pl = json.loads(text[len("mixer edit "):])
            return "Mixer: " + str(pl.get("label") or pl.get("beat") or "")
        except ValueError:
            return "Mixer edit"
    if str(text).startswith("pro export {"):
        try:
            return "Export: " + os.path.splitext(str(json.loads(text[len("pro export "):]).get("beat") or ""))[0]
        except ValueError:
            return "Export"
    return SONG.words(text, _paths().LOG_DIR) if SONG.HOST in str(text) else text


NOT_YOURS = "That wasn't asked for by you."


class Ask(str):
    """A request and who sent it: by = the AI app's own number, "" = the window. (Two can ask with the same words.)"""
    by = ""


def _ask(text, by="") -> Ask:
    a = Ask(text)
    a.by = str(by or "")[:64]
    return a


def _start(text: str) -> int:
    JOB.update(running=True, text=text, by=getattr(text, "by", ""), t0=time.time(), result="", error="", card=None, n=JOB["n"] + 1, stopping=False,
               kind=_kind(text), eta=_eta(_kind(text)))
    threading.Thread(target=_run_job, args=(text,), daemon=True).start()
    return JOB["n"]


def _stop_holds(n: int) -> None:
    """Stop pressed in the job's very first moment came before the studio had numbered the job, and was lost (23 Dec): look again for a while."""
    J = STATE["S"]._JOB
    for _ in range(60):
        time.sleep(0.05)
        with JOB_LOCK:
            if not JOB["running"] or JOB["n"] != n:
                return
            if J.get("busy") and J.get("mine") is not None and J["mine"] == J["id"]:
                J["id"] += 1
                return


def _next_in_queue():
    with JOB_LOCK:
        if JOB["running"] or STATE["S"] is None or INSTALL.busy():
            return
        with QUEUE_LOCK:
            if not QUEUE:
                return
            text = QUEUE.pop(0)
        _start(text)


LOAD_GO = threading.Event()   # set by the window's first /api/status: its own files are in, the heavy engine may start


def _load_studio():
    LOAD_GO.wait(6.0)   # the engine's imports (TensorFlow, torch) hog Python for a while - the window's files go first
    try:
        import studio_paths as P
        STATE["paths"] = P
        import studio_mcp as S   # the MCP server only starts when studio_mcp.py is run directly
        STATE["S"] = S
        _apply_profile()
    except Exception as e:
        STATE["load_error"] = _plain(e)
        traceback.print_exc()
    finally:
        STATE["loading"] = False
    if STATE["S"] is not None:
        _next_in_queue()   # anything asked for while the engine warmed up starts now
        S_ = STATE["S"]
        # 19 Dec: the studio's own start-up jobs (they only ran when studio_mcp.py was started directly, never in the app):
        # keep the YouTube downloader fresh + a quiet health check (after a minute), and build the studio-made sounds once
        try:
            threading.Thread(target=S_._startup_health, daemon=True).start()
        except Exception:
            pass
        try:
            lib_ = S_._slib()
            if lib_ is not None:
                threading.Thread(target=lib_.ensure_built, daemon=True).start()
        except Exception:
            pass


def _apply_profile():
    S = STATE["S"]
    if S is not None:
        S.COMPOSE_AUDITIONS = PROFILES.get(SETTINGS["profile"], PROFILES["balanced"])["auditions"]
        S.KEEP_STEMS = SETTINGS.get("stems") == "on"
    try:   # how much may run side by side (speed.py reads it before every beat)
        _paths().CFG["speed_profile"] = SETTINGS.get("profile") or "balanced"
    except Exception:
        pass   # Settings -> Beats folder: drums / bass / melody MP3s per new beat
    try:   # the engine tags each new beat with these (studio_mcp._beat_tags reads studio_paths.CFG)
        P = _paths()
        P.CFG["artist"] = nickname()
        P.CFG["album"] = album_now()
        P.CFG["learn"], P.CFG["learn_since"] = SETTINGS.get("learn"), SETTINGS.get("learn_since")   # rating_push.py
        P.CFG["report_lang"] = SETTINGS.get("report_lang") or "en"   # report_to_word writes Word reports in it
        _apply_beats_dir(SETTINGS.get("beats_dir") or "")
    except Exception:
        pass


_DEFAULT_BEATS = {}


def _plain(e) -> str:
    """What went wrong, in a sentence that says what to do (plain_errors.py); the technical text goes to logs/errors.log."""
    try:
        import plain_errors
        return plain_errors.say(e)
    except Exception:
        return "Something went wrong inside Beat Lab. Try again."


def _tag_dir() -> str:
    return os.path.join(STUDIO_DIR, "samples", "producer_tag")


def _tag_state(strict=False) -> dict:
    """The producer tag: {"on": bool, "own": path of the user's own tag or ""} - read from samples/producer_tag/tag.json.
    No such file (a new install) = off: it is written when somebody makes a choice."""
    c = SF.read(os.path.join(_tag_dir(), "tag.json"), {}, strict) or {"on": False, "file": "shadow_tag.wav"}
    own = c.get("file") == "my_tag.wav"
    return {"on": bool(c.get("on", True)), "own": c.get("source", "") if own else ""}


def _apply_tag(on=None, own_path=None) -> dict:
    """Producer tag (Settings -> You). Off until it is switched on; MooNxShaDoOW's own 'shadow' tag, a credit to the studio's creator.
    own_path = a file of the user's (which switches it on): converted to samples/producer_tag/my_tag.wav (mono, 44.1 kHz, max 8 s);
    own_path = "" = back to MooNxShaDoOW's tag."""
    d = _tag_dir()
    os.makedirs(d, exist_ok=True)
    st = _tag_state(strict=True)
    cfg = {"on": st["on"] if on is None else bool(on), "file": "my_tag.wav" if st["own"] else "shadow_tag.wav",
           "source": st["own"]}
    if own_path is not None:
        p = os.path.abspath(os.path.expanduser(str(own_path).strip().strip('"'))) if str(own_path).strip() else ""
        if p:
            if not os.path.isfile(p):
                raise FileNotFoundError("that file isn't there")
            tmp = os.path.join(d, "my_tag.part.wav")
            r = subprocess.run([_paths().FFMPEG, "-y", "-v", "error", "-i", p, "-t", "8", "-ac", "1", "-ar", "44100",
                                "-c:a", "pcm_s16le", tmp], capture_output=True,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if r.returncode != 0 or not os.path.exists(tmp):
                raise ValueError("that file isn't audio the studio can read")
            os.replace(tmp, os.path.join(d, "my_tag.wav"))
            cfg.update(file="my_tag.wav", source=p, on=cfg["on"] if on is not None else True)
        else:
            cfg.update(file="shadow_tag.wav", source="")
    SF.write(os.path.join(d, "tag.json"), cfg, indent=1)
    return _tag_state()


def _apply_beats_dir(path: str) -> str:
    """Where new beats are saved (and what the library shows): the chosen folder, or the studio's default.
    Switched live in every loaded module that keeps the folder. Returns the folder in use."""
    P = _paths()
    _DEFAULT_BEATS.setdefault("dir", P.BEATS_DIR)
    d = os.path.abspath(os.path.expanduser(path)) if path.strip() else _DEFAULT_BEATS["dir"]
    os.makedirs(d, exist_ok=True)
    if not os.access(d, os.W_OK):
        raise PermissionError(f"can't write to {d}")
    old = P.BEATS_DIR
    P.BEATS_DIR = d
    os.environ["BEATS_DIR"] = d
    try:
        P.SEARCH_DIRS[:] = [d if x == old else x for x in P.SEARCH_DIRS]
        if d not in P.SEARCH_DIRS:
            P.SEARCH_DIRS.insert(0, d)
    except Exception:
        pass
    for mod in list(sys.modules.values()):
        try:
            if getattr(mod, "BEATS_DIR", None) == old and mod is not P:
                mod.BEATS_DIR = d
        except Exception:
            pass
    BEATS_CACHE["sig"] = None
    return d


def _paths():
    P = STATE["paths"]
    if P is None:
        import studio_paths as P
        STATE["paths"] = P
    return P


# ---------------------------------------------------------------- reading the studio's answer
def _md_link(s):
    m = re.search(r"\[([^\]]+)\]\(([^)]+)\)", s or "")
    if not m:
        return None
    u = m.group(2)
    if u.startswith("file:"):
        u = urllib.parse.unquote(re.sub(r"^file:/*", "", u))
    return {"name": m.group(1), "path": u}


def parse_result(text: str) -> dict:
    """The studio's answer -> one card per take: Head of Quality first, then file, length, hooks, verdict, team, links."""
    t = str(text or "")
    takes, cur = [], None
    for ln in t.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("--- take") or (s.startswith("file:") and cur and cur.get("file")):
            cur = None
        if cur is None and (s.startswith("file:") or s.startswith("Head of Quality:") or s.startswith("--- take")):
            cur = {}
            takes.append(cur)
        if cur is None:
            continue
        if s.startswith("Head of Quality:"):
            m = re.search(r"Head of Quality:\s*([\d.]+)/10(?:\s*-\s*(.*))?", s)
            cur["hoq"] = float(m.group(1)) if m else None
            cur["hoq_line"] = s
            fx_ = re.sub(r"(?i)^biggest fix:\s*", "", (m.group(2) or "").strip()) if m else ""   # the card adds its own label
            cur["fix"] = "" if fx_.lower().startswith("nothing important") else fx_
        elif s.startswith("file:"):
            cur["file"] = s[5:].strip()
        elif s.startswith("length:"):
            cur["length"] = s[7:].strip()
        elif re.match(r"hook \d:", s):
            cur.setdefault("hooks", []).append(s.split(":", 1)[1].strip().split(" ")[0])
        elif s.startswith("hook_sections:"):   # 21 Dec: each hook's real start and end, so the card draws it where it is
            sec_ = lambda x: int(x.split(":")[0]) * 60 + int(x.split(":")[1])
            cur["hook_secs"] = [[sec_(a), sec_(b)] for a, b in re.findall(r"(\d+:\d\d)-(\d+:\d\d)", s)]
        elif s.startswith("verdict:"):
            cur["verdict"] = s[8:].strip()
        elif s.startswith("team rating:"):
            cur["team"] = s[12:].strip()
        elif s.startswith("Full team report:"):
            cur["report"] = _md_link(s)
        elif s.startswith("Word report:"):
            cur["word"] = _md_link(s)
        elif s.lower().startswith("similarity to the reference"):
            cur["similarity"] = s
    ok = t.startswith("SUCCESS") or any(x.get("file") for x in takes)
    # 21 Dec: the studio's warnings ("WARNING (tell the user): ...") never reached the card - now they're shown above it
    warn = [re.sub(r"^WARNING(?: \(tell the user\))?:\s*", "", ln.strip()) for ln in t.splitlines() if ln.strip().startswith("WARNING")]
    out = {"ok": ok, "error": not ok and bool(re.search(r"(?m)^ERROR", t)), "takes": [x for x in takes if x], "text": t, "warn": warn}
    m = re.search(r"(?m)^export_folder: (.+)$", t)                            # Pro export: its own small card
    if ok and m:
        num = lambda k: int((re.search(rf"(?m)^{k}: (\d+)", t) or [0, 0])[1])
        out["export"] = {"folder": m.group(1).strip(), "beat": (re.search(r"(?m)^exported: (.+)$", t) or ["", ""])[1].strip(),
                         "stems": num("export_stems"), "mb": num("export_mb")}
    return out


def _stage_now():
    S = STATE["S"]
    if S is None:
        return ""
    try:
        marks = [m for m in (S._STAGE.get("t_marks") or []) if m[1] >= JOB["t0"] - 1]   # never the previous job's steps
        if marks:
            return str(marks[-1][0]).replace("composing starts", "start")   # (the page knows its steps by these names)
    except Exception:
        pass
    return ""


def _timeline():
    """The current job's steps so far: [(label, seconds since the start)]."""
    S = STATE["S"]
    try:
        marks = [m for m in (S._STAGE.get("t_marks") or []) if m[1] >= JOB["t0"] - 1]   # this job only
        t0 = JOB["t0"]
        return [(str(a), round(b - t0)) for a, b in marks if a not in ("start", "composing starts")][-12:]
    except Exception:
        return []


def _beat_files() -> set:
    try:
        return {n for n in os.listdir(_paths().BEATS_DIR) if n.lower().endswith(".mp3")}
    except Exception:
        return set()


_OURS_RE = re.compile(r"[A-Za-z&]+_\d+BPM_[A-G][#b]?m?(_|\.)|.*_Remix")   # names only the studio gives


def _made_now(name: str, t0: float) -> bool:
    """Was this MP3 made by the job that started at t0? 23 Dec (stress test): Stop also threw away a song of the user's own that he had copied into
    the beats folder while a beat was being made. Only a file with one of the studio's own names, written since the job began, is ours to remove."""
    try:
        return bool(_OURS_RE.match(name)) and os.path.getmtime(os.path.join(_paths().BEATS_DIR, name)) >= t0 - 2
    except OSError:
        return False


def _remove_unfinished(name: str) -> list:
    """Deletes a beat this job started but didn't finish (Stop pressed): its MP3 and kept stems - the studio's own
    output from the last minutes, never anything older."""
    P = _paths()
    gone = []
    fp = os.path.join(P.BEATS_DIR, name)
    try:
        if os.path.isfile(fp) and time.time() - os.path.getmtime(fp) < 6 * 3600:
            os.remove(fp)
            gone.append(name)
    except OSError:
        pass
    sd = os.path.join(P.BEATS_DIR, "stems", os.path.splitext(name)[0])
    try:
        if os.path.isdir(sd) and time.time() - os.path.getmtime(sd) < 6 * 3600:
            import shutil
            shutil.rmtree(sd, ignore_errors=True)
    except OSError:
        pass
    return gone


def _run_job(text: str):
    S = STATE["S"]
    n_, t0, kind = JOB["n"], JOB["t0"], JOB.get("kind")
    before = _beat_files()
    album, out = album_now(), ""
    try:
        out = S._studio_sync(text, "", "")
        JOB["result"] = out
        card = parse_result(out)
    except Exception as e:
        JOB["error"] = _plain(e)
        JOB["result"] = "ERROR: " + JOB["error"]
        card = parse_result(JOB["result"])
    JOB["card"] = card
    removed = []
    try:
        secs = time.time() - t0
        stopped = JOB["stopping"]
        _history_add(text, card, None if stopped else secs, kind)
        fresh = _beat_files() - before
        if stopped:   # Stop = the beat being made is thrown away; beats this job already FINISHED (report written) stay
            for f_ in sorted(fresh):
                if _made_now(f_, t0) and not _report_for(f_):
                    removed.extend(_remove_unfinished(f_))
        new = fresh - set(removed)   # the new beats belong to the album that was current when they were made
        if new:
            with SAVE_LOCK:
                al = load_albums(strict=True)
                from_ = re.search(r"(?m)^original kept: (.+)$", out if isinstance(out, str) else "")   # a quick change stays in the album of its beat
                from_ = os.path.basename(from_.group(1).strip()) if from_ else ""
                al.update({f_: al.get(from_) or album for f_ in new})
                save_albums(al)
    except Exception:
        traceback.print_exc()
    finally:
        BEATS_CACHE["sig"] = None
        # the finished job's card stays readable after the next queued job starts (18 Dec: a queued request started at once,
        # the window never saw the finished beat and it looked cancelled). 23 Dec: the job counts as running until all of this is written -
        # a request that came in between started at once and the finished beat was announced without its result
        with JOB_LOCK:
            JOB["removed"] = removed
            JOB["last"] = {"n": n_, "card": card, "removed": list(removed)}
            RECENT.append(dict(JOB["last"], request=show_text(text)))
            del RECENT[:-40]
            JOB["stopping"] = False
            JOB["running"] = False
        _next_in_queue()


HISTORY_FILE = os.path.join(APP_DIR, "app_history.json")


def _history_add(text, card, secs=None, kind=""):
    try:
        h = SF.read(HISTORY_FILE, [], strict=True)
    except OSError:   # not readable right now: this line is left out, the list stays
        return
    h.append({"t": time.strftime("%Y-%m-%d %I:%M %p"), "request": show_text(text),
              "files": [x.get("file") for x in (card or {}).get("takes", []) if x.get("file")],
              "hoq": [x.get("hoq") for x in (card or {}).get("takes", [])],
              "secs": round(secs) if secs and (any(x.get("file") for x in (card or {}).get("takes", [])) or (kind or "") in ("health", "check") or (card or {}).get("export")) else None,
              "kind": kind or _kind(text)})
    h = h[-200:]
    try:
        SF.write(HISTORY_FILE, h)
    except Exception:
        pass


# ---------------------------------------------------------------- the beats library
def _report_for(mp3_name: str) -> str:
    P = _paths()
    p = os.path.join(P.LOG_DIR, "sessions", os.path.splitext(mp3_name)[0] + ".txt")
    return p if os.path.exists(p) else ""


def _word_for(mp3_name: str) -> str:
    P = _paths()
    p = os.path.join(P.LOG_DIR, "sessions", "word", os.path.splitext(mp3_name)[0] + ".docx")
    return p if os.path.exists(p) else ""


_SUM_CACHE = {}
BEATS_CACHE = {"sig": None, "items": []}


def _summary(report_path: str) -> dict:
    try:
        k = (report_path, os.path.getmtime(report_path))
        if k in _SUM_CACHE:
            return dict(_SUM_CACHE[k])
    except OSError:
        return {}
    out = _summary_read(report_path)
    _SUM_CACHE[k] = dict(out)
    return out


def _summary_read(report_path: str) -> dict:
    out = {}
    try:
        t = open(report_path, encoding="utf-8", errors="replace").read(20000)
        m = re.search(r"Head of Quality: ([\d.]+)/10(?: - biggest fix: ([^\n]+))?", t)
        if m:
            out["hoq"] = float(m.group(1))
            out["fix"] = (m.group(2) or "").strip()
        m = re.search(r"TEAM VERDICT ([\d.]+)/10", t)
        if m:
            out["team"] = float(m.group(1))
        m = re.search(r"(?m)^composed: (.+?) at (\d+) BPM in (\S+)", t)
        if m:
            out["genre"] = m.group(1)
        m = re.search(r"sound design: ([^\n]+)", t)
        if m:
            out["design"] = m.group(1)[:160]
        m = re.search(r"song shape: ([^\n]+)", t)
        if m:
            out["shape"] = m.group(1)[:120]
        m = re.search(r"(?m)^hook_sections: ([^\n]+)", t)   # 19 Dec: every hook (2-hook and 3-hook beats) with its length
        if m:
            secs_ = lambda s_: int(s_.split(":")[0]) * 60 + int(s_.split(":")[1])
            hk_ = [[secs_(a), secs_(b)] for a, b in re.findall(r"(\d+:\d\d)-(\d+:\d\d)", m.group(1))]
            if hk_:
                out["hk"] = hk_
    except Exception:
        pass
    return out


def _my_scores() -> dict:
    P = _paths()
    p = os.path.join(P.LOG_DIR, "benchmark", "my_scores.jsonl")
    out = {}
    try:
        for l in open(p, encoding="utf-8"):
            try:
                d = json.loads(l)
                out[d["file"]] = d.get("mine")
            except Exception:
                pass
    except Exception:
        pass
    return out


def _beats_sig():
    P = _paths()
    sig = []
    for p in (P.BEATS_DIR, os.path.join(P.LOG_DIR, "sessions"), os.path.join(P.LOG_DIR, "benchmark", "my_scores.jsonl"), ALBUMS_FILE):
        try:
            sig.append(os.path.getmtime(p))
        except OSError:
            sig.append(0)
    return tuple(sig)


def list_beats(limit=None) -> list:
    """The beats folder, newest first - re-read only when the folder, the reports or your ratings changed."""
    sig = _beats_sig()
    if BEATS_CACHE["sig"] == sig:
        return BEATS_CACHE["items"]
    items = _list_beats(limit)
    BEATS_CACHE.update(sig=sig, items=items)
    return items


GENRE_NAMES = {"gfunk": "g-funk", "boombap": "boom bap", "lofi": "lo-fi", "rb": "r&b", "hiphop": "hip hop", "hardrock": "hard rock",
               "drumandbass": "drum and bass", "saudishaabi": "saudi shaabi",
               "jerseyclub": "jersey club", "memphisrap": "memphis rap", "ninetiesgfunk": "90s g-funk"}   # (a file name has no digits in its genre)
GENRE_PARENT = {}   # style -> its genre (the library's filter: 11 genres, the styles inside them)
try:   # every style by its own name (styles.py), so a new one is never shown as "newjackswing"
    import styles as _sty_
    GENRE_NAMES.update({n_.replace(" ", "").replace("-", "").lower(): n_ for n_ in _sty_.STYLES})
    GENRE_PARENT.update({n_: s_["parent"] for n_, s_ in _sty_.STYLES.items()})
except Exception:
    pass


def _list_beats(limit=None) -> list:
    P = _paths()
    d = P.BEATS_DIR
    if not os.path.isdir(d):
        return []
    mine = _my_scores()
    albums = load_albums()
    asked = {}   # beat -> the words it was made from (the app's history), for 'another take' of a library beat
    try:   # only single-beat requests that MADE something (not 'make it darker' / 'make 3 beats: ...')
        for h_ in json.load(open(HISTORY_FILE, encoding="utf-8")) if os.path.exists(HISTORY_FILE) else []:
            k_ = str(h_.get("kind") or "")
            rq_ = str(h_.get("request") or "")
            if " x" in k_ or k_ in ("check", "health", "mixer", "export") or rq_.startswith("Mixer:") or re.match(
                    r"(?i)\s*(another|again|one more|redo|re-?do|make it|give it|hard punchy|check|same)\b", rq_):
                continue
            for f_ in h_.get("files") or []:
                asked[os.path.basename(str(f_))] = rq_
    except Exception:
        pass
    items = []

    def stems(*where):   # one look at a folder instead of one per beat: thousands of beats list in a moment
        try:
            return {x.lower() for x in os.listdir(os.path.join(P.LOG_DIR, *where))}
        except OSError:
            return set()
    reports, words, projects = stems("sessions"), stems("sessions", "word"), stems("projects")
    files = []
    with os.scandir(d) as there:
        for e in there:
            if e.name.lower().endswith(".mp3"):
                try:
                    files.append((e.name, e.stat()))
                except OSError:
                    pass
    for n, st in files:
        own = os.path.splitext(n)[0]
        rp = _report_for(n) if own.lower() + ".txt" in reports else ""
        it = {"name": n, "mtime": st.st_mtime, "size": st.st_size, "report": rp, "word": _word_for(n) if own.lower() + ".docx" in words else "",
              "when": time.strftime("%b %d, %I:%M %p", time.localtime(st.st_mtime)), "ts": int(st.st_mtime), "mine": mine.get(n), "album": albums.get(n) or "",
              "request": asked.get(n, "")}
        it["mixer"] = own.lower() + ".pkl" in projects   # the Mixer can re-play it
        m = re.match(r"([A-Za-z&]+)_(\d+)BPM_([A-G][#b]?m?)(?:_Hook1@(\d+)s)?(?:_Hook2@(\d+)s)?(?:_NoHook)?(?:_(?:mix|rev|\d{6})\w*)*(?:\.mp3)?$", n) \
            or re.match(r"([A-Za-z&]+)_(\d+)BPM_([A-G][#b]?m?)_Hook1@(\d+)s_Hook2@(\d+)s", n)
        if m:
            it.update(kind="beat", parent=GENRE_PARENT.get(GENRE_NAMES.get(m.group(1).lower(), m.group(1).lower()), ""), genre=GENRE_NAMES.get(m.group(1).lower(), m.group(1).lower()), bpm=int(m.group(2)), key=m.group(3),
                      h1=int(m.group(4)) if m.group(4) else None, h2=int(m.group(5)) if m.group(5) else None)
        else:
            it["kind"] = "remix" if "_Remix" in n else "other"
        if rp:
            sm_ = _summary(rp)
            if it.get("genre"):
                sm_.pop("genre", None)   # the file name's genre, in the studio's own spelling
            it.update(sm_)
        items.append(it)
    items.sort(key=lambda x: -x["mtime"])
    return items if limit is None else items[:limit]


# ---------------------------------------------------------------- your ratings -> the team's calibration
def rate(file_name: str, score: float, note: str = "") -> dict:
    """Same as calibrate_team: your score + the team's scores for that beat go into logs/benchmark/my_scores.jsonl,
    then every member's weight is recomputed (logs/calibration.json). The studio picks it up on its next beat."""
    import numpy as np
    score = float(score)
    if not np.isfinite(score):   # 23 Dec: "not a number" was saved as 10/10
        raise ValueError("the rating must be a number from 1 to 10")
    P = _paths()
    bdir = os.path.join(P.LOG_DIR, "benchmark")
    os.makedirs(bdir, exist_ok=True)
    allp = os.path.join(bdir, "my_scores.jsonl")
    rows = []
    if os.path.exists(allp):
        for l in open(allp, encoding="utf-8"):
            try:
                rows.append(json.loads(l))
            except Exception:
                pass
    rp = _report_for(file_name)
    t = open(rp, encoding="utf-8", errors="replace").read() if rp else ""
    num = lambda rx: (lambda m: float(m.group(1)) if m else None)(re.search(rx, t))
    roles = {}
    for m in re.finditer(r"(?m)^\s{2,3}([A-Za-z&/ ]+?) (\d+)/10(?: - |:)", t):
        roles.setdefault(m.group(1).strip(), int(m.group(2)))
    row = {"file": file_name, "mine": max(1.0, min(10.0, float(score))), "team": num(r"TEAM VERDICT ([\d.]+)/10"),
           "hoq": num(r"Head of Quality: ([\d.]+)/10"), "critic": num(r"CRITIQUE \w+ \((\d+)/10\)"), "roles": roles,
           "kind": "remix" if "_Remix" in file_name else "beat", "t": round(time.time(), 1)}
    if note:
        row["note"] = note[:200]
    rows = [r for r in rows if r.get("file") != file_name] + [row]
    S = STATE["S"]
    if S is not None:                                                         # what each rated beat was made of (rating_push.py); older ratings get it once
        import rating_push
        for r in rows:
            if "made" not in r:
                try:
                    r["made"] = rating_push.made((S._load_project(r["file"]) or {}).get("S"))
                except Exception:
                    r["made"] = {}
    BEATS_CACHE["sig"] = None
    with open(allp + ".tmp", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    _swap(allp + ".tmp", allp)

    def corr(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if len(a) < 3 or a.std() < 1e-9 or b.std() < 1e-9:
            return None
        return float(np.corrcoef(a, b)[0, 1])
    rep = {}
    for k in ("team", "hoq", "critic"):
        p_ = [(r[k], r["mine"]) for r in rows if isinstance(r.get(k), (int, float))]
        rep[k] = corr([x for x, _ in p_], [y for _, y in p_]) if p_ else None
    W, rc = {}, {}
    for role in sorted({k for r in rows for k in (r.get("roles") or {})}):
        p_ = [(r["roles"][role], r["mine"]) for r in rows if role in (r.get("roles") or {})]
        c = corr([x for x, _ in p_], [y for _, y in p_])
        rc[role] = c
        tr = min(1.0, len(p_) / 30.0)
        W[role] = round(max(0.15, (1 - tr) + tr * max(0.0, c or 0.0) * 2.0), 2)
    cal = {"time": time.strftime("%Y-%m-%d %H:%M"), "ratings": len(rows), "role_weights": W, "agreement": {"judges": rep, "roles": rc}}
    with open(os.path.join(P.LOG_DIR, "calibration.json") + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(cal, fh, indent=1)
    _swap(os.path.join(P.LOG_DIR, "calibration.json") + ".tmp", os.path.join(P.LOG_DIR, "calibration.json"))
    try:   # the running studio uses the new weights at once
        if S is not None and getattr(S, "_cr", None) is not None:
            S._cr._STATE["role_weights"] = W
    except Exception:
        pass
    return {"ratings": len(rows), "agreement": {k: (round(v, 2) if v is not None else None) for k, v in rep.items()}}


# ---------------------------------------------------------------- waveform peaks (computed once per beat, cached)
PEAKS_DIR = os.path.join(APP_DIR, "cache", "peaks")


def wave_shape(x, sr, n):
    """The wave's picture, 0-1. 24 Dec (MooNxShaDoOW: "hook waves dont match"): each bar of the picture took the one highest peak in its 0.44 s, so it
    depended on where the kicks fell between two bars - three identical hooks were drawn three ways. Now each looks at how loud the music is around
    it (about a second), so the same music gets the same picture."""
    import numpy as np
    f = max(1, int(sr * 0.05))
    m = len(x) // f
    e = (x[: m * f].reshape(m, f) ** 2).mean(1)
    w = np.hanning(33)[1:-1]                                                  # 31 steps of 50 ms: soft edges
    e = np.convolve(np.pad(e, 15, mode="edge"), w / w.sum(), mode="valid")
    v = np.sqrt(np.interp((np.arange(n) + 0.5) * m / n, np.arange(m) + 0.5, e))
    return (v / (v.max() + 1e-9)) ** 0.9


def peaks(name: str, n: int = 480) -> list:
    import subprocess
    import numpy as np
    P = _paths()
    fp = os.path.join(P.BEATS_DIR, name)
    if not os.path.isfile(fp):
        return []
    os.makedirs(PEAKS_DIR, exist_ok=True)
    cp = os.path.join(PEAKS_DIR, re.sub(r"[^\w.-]+", "_", name) + f".{int(os.path.getmtime(fp))}.v2.json")
    if os.path.exists(cp):
        try:
            return json.load(open(cp, encoding="utf-8"))
        except Exception:
            pass
    ff = getattr(P, "FFMPEG", "ffmpeg") or "ffmpeg"
    raw = subprocess.run([ff, "-v", "error", "-i", fp, "-ac", "1", "-ar", "2000", "-f", "s16le", "-"],
                         capture_output=True, creationflags=0x08000000 if os.name == "nt" else 0).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    if len(x) < n:
        return []
    pk = wave_shape(x, 2000, n)
    out = [round(float(v), 3) for v in pk]
    try:
        with open(cp, "w", encoding="utf-8") as fh:
            json.dump(out, fh)
    except Exception:
        pass
    return out


def stats() -> dict:
    """Insights: grades per genre, your ratings vs the team, how well each judge hears like you."""
    beats = list_beats()
    per = {}
    for b in beats:
        g = (b.get("genre") or b.get("kind") or "other").lower()
        e = per.setdefault(g, {"n": 0, "hoq": [], "team": [], "mine": []})
        e["n"] += 1
        for k in ("hoq", "team", "mine"):
            if isinstance(b.get(k), (int, float)):
                e[k].append(float(b[k]))
    avg = lambda v: round(sum(v) / len(v), 1) if v else None
    genres = sorted(({"genre": g, "n": e["n"], "hoq": avg(e["hoq"]), "team": avg(e["team"]), "mine": avg(e["mine"])}
                     for g, e in per.items()), key=lambda r: -r["n"])
    cal = {}
    try:
        cal = json.load(open(os.path.join(_paths().LOG_DIR, "calibration.json"), encoding="utf-8"))
    except Exception:
        pass
    recent = [b.get("hoq") for b in beats[:20] if isinstance(b.get("hoq"), (int, float))][::-1]
    return {"genres": genres, "total": len(beats), "rated": sum(1 for b in beats if b.get("mine") is not None),
            "calibration": cal, "trend": recent}


# ---------------------------------------------------------------- HTTP
# ---------------------------------------------------------------- MP3 tags: albums, artist (no re-encoding - tags only)
_NAME_RE = re.compile(r"([A-Za-z&]+)_(\d+)BPM_([A-G][#b]?m?)(?=[_.]|$)")   # (beats with one hook or none too)


def _tags_for(name: str, album: str) -> list:
    """The full tag set for a beat file (from its name), with this album. Comments stay as they are."""
    S = STATE["S"]
    m = _NAME_RE.match(name)
    if m and S is not None and hasattr(S, "_beat_tags"):
        g = GENRE_NAMES.get(m.group(1).lower(), m.group(1).lower())
        t = S._beat_tags(g, m.group(3), m.group(2), "")
        kv = [t[i + 1] for i in range(len(t) - 1) if t[i] == "-metadata"]
    else:
        nk = nickname()
        kv = [f"artist={nk}", f"album_artist={nk}", "encoded_by=MooNxShaDoOW's Beat Lab"]
    kv = [x for x in kv if not x.startswith(("comment=", "album="))] + [f"album={album}"]
    out = []
    for x in kv:
        out += ["-metadata", x]
    return out


def retag(name: str, album: str) -> bool:
    """Rewrites a beat's MP3 tags in place (stream copy - the audio isn't touched)."""
    P = _paths()
    fp = os.path.join(P.BEATS_DIR, os.path.basename(name))
    if not os.path.isfile(fp):
        return False
    tmp = fp + ".tagging.mp3"
    try:
        subprocess.run([P.FFMPEG, "-y", "-v", "error", "-i", fp, "-map", "0", "-c", "copy", "-map_metadata", "0",
                        "-id3v2_version", "3", *_tags_for(os.path.basename(fp), album), tmp],
                       check=True, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        st = os.stat(fp)
        for _ in range(20):   # the player may be reading it for a moment
            try:
                os.replace(tmp, fp)
                os.utime(fp, (st.st_atime, st.st_mtime))   # keep its date, so the library order doesn't change
                return True
            except PermissionError:
                time.sleep(0.15)
        return False
    except Exception:
        traceback.print_exc()
        return False
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)   # our own temp file only
        except OSError:
            pass


def set_album(files: list, album: str) -> dict:
    album = (album or "").strip()[:80]
    ok, done = 0, []
    for n in files:
        n = os.path.basename(str(n))
        if retag(n, album):
            ok += 1
            done.append(n)
    with SAVE_LOCK:   # on top of what is there NOW (a beat may have finished meanwhile)
        now_ = load_albums(strict=True)
        for n in done:
            if album:
                now_[n] = album
            else:
                now_.pop(n, None)
        save_albums(now_)
    BEATS_CACHE["sig"] = None
    return {"done": ok, "of": len(files)}


def retag_all() -> dict:
    """Old beats get today's tags: your name as artist, a readable title, genre, BPM and key - albums kept."""
    al = load_albums()
    names = sorted(_beat_files())
    ok = sum(1 for n in names if retag(n, al.get(n, "")))
    BEATS_CACHE["sig"] = None
    return {"done": ok, "of": len(names)}


# ---------------------------------------------------------------- what the studio knows (for the click-to-build panel)
MOODS_FALLBACK = ["dark", "chill", "sad", "happy", "aggressive", "energetic", "melodic", "emotional", "hard", "bouncy",
                  "smooth", "epic", "cinematic", "dreamy", "ambient", "gritty", "uplifting", "hype", "romantic"]


_NET = {"t": 0.0, "ok": True}


def net_ok() -> bool:
    """Is the internet reachable? (19 Dec: the 'works better online' chip.) A quick TCP connect to a few big hosts,
    remembered for 15 s, so the window can ask often without slowing anything."""
    import socket
    now = time.time()
    if now - _NET["t"] < 15:
        return _NET["ok"]
    ok = False
    for host in ("www.youtube.com", "www.google.com", "1.1.1.1"):
        try:
            socket.create_connection((host, 443), timeout=2.5).close()
            ok = True
            break
        except OSError:
            continue
    _NET.update(t=now, ok=ok)
    return ok


def catalog() -> dict:
    """Genres, moods and instruments exactly as the studio spells them - the panel only offers what it understands."""
    S = STATE["S"]
    if S is None:   # warming up: the composer's own files answer (light), the instruments as listed
        try:
            import genre_instruments as gi
            import composer as C_
            return {"ready": True, "warming": True, "genres": list(C_.GENRES), "moods": list(MOODS_FALLBACK),
                    **_inst_catalog(gi, list(gi.NAMES.values())), "by_genre": {g: list(v) for g, v in gi.GENRE_INSTRUMENTS.items()}, "styles": _styles(), "tops": _tops()}
        except Exception:
            return {"ready": False}
    if S._comp is None:
        return {"ready": False, "why": S.COMPOSER_GONE}
    try:   # the composer's own kit on this PC (genre_instruments.py, English names) - the only instruments it plays
        import genre_instruments as gi
        kit = set(S.composer_instrument_names())
        by_genre = {}
        for g, lst in gi.GENRE_INSTRUMENTS.items():   # the offered list first (most typical), then the rest of its own palette
            own_ = [gi.NAMES[i] for i in S._comp.genre_own(g) if i in gi.NAMES]
            by_genre[g] = [i for i in list(dict.fromkeys(list(lst) + own_)) if i in kit]
        studio_ = set(gi.NAMES.values())
        offered = [i for i in gi.NAMES.values() if i in kit] + [n for n in kit if n not in studio_]   # + his own (Yours)
    except Exception:
        by_genre, offered = {}, []
    try:
        import genre_instruments as gi
        cat_ = _inst_catalog(gi, offered)
    except Exception:
        cat_ = {"instruments": [{"family": "All", "items": sorted(offered)}], "feel": {}}
    return {"ready": True, "genres": [g for g in S._comp.GENRES], "moods": list(S._MOODS), "moods_apart": __import__("mood").opposites(), "moods_guest": __import__("mood").guests(), **cat_, "by_genre": by_genre, "styles": _styles(), "tops": _tops(),
            "card": S._gfx.has_card()}


def _styles() -> dict:
    """{genre: [{name, say}]}: the styles that live in it (styles.py)."""
    try:
        import styles as ST
        out = {}
        for n, s in ST.STYLES.items():
            out.setdefault(s["parent"], []).append({"name": n, "say": s["say"]})
        return out
    except Exception:
        return {}


def _tops() -> dict:
    """{style: its genre} for a style others are named after (deep house, tech house -> house): people look for it as a genre of its own."""
    try:
        import styles as ST
        return ST.tops()
    except Exception:
        return {}


def _inst_catalog(gi, offered) -> dict:
    """The picker's families (genre_instruments.FAMILY, in its order; anything else -> "Yours") and feel words."""
    inv = {v: k for k, v in gi.NAMES.items()}
    fams = {f: [] for f in gi.FAMILY_ORDER}
    for name in offered:
        fams[gi.family_of(inv.get(name, name))].append(name)
    order = {n: i for i, n in enumerate(gi.NAMES.values())}
    return {"instruments": [{"family": f, "items": sorted(v, key=lambda n: order.get(n, 999))} for f, v in fams.items() if v],
            "feel": {n: gi.FEEL.get(inv.get(n, n), "") for n in offered}}


def _open_path(p: str) -> bool:
    """Opens a report / the beats folder with its Windows app. Only paths inside the studio's own folders."""
    if not str(p or "").strip():   # 25 Dec: a blank path became the folder the app runs from, and Explorer opened it
        return False
    P = _paths()
    p = os.path.abspath(p)
    allowed = [os.path.abspath(P.BEATS_DIR), os.path.abspath(P.LOG_DIR), os.path.abspath(STUDIO_DIR)]
    if not any(p == a or p.startswith(a + os.sep) for a in allowed) or not os.path.exists(p):
        return False
    if os.name == "nt":
        try:    # outside the Beat Lab's Windows job: Word / the player stay open when the Beat Lab closes
            subprocess.Popen(["explorer.exe", p], creationflags=0x01000000)     # CREATE_BREAKAWAY_FROM_JOB
        except OSError:
            os.startfile(p)   # noqa - Windows only
    return True


PROBLEM_FORMS = {"broken": "bug_report.yml", "genre": "wrong_genre.yml"}   # (.github/ISSUE_TEMPLATE: their field ids are the names in the address)


def problem_url(kind, genre="") -> str:
    """GitHub's form for a problem, with the version and a genre or style of our own filled in. Nothing else ever goes into the address."""
    import genre_instruments
    own = {"template": PROBLEM_FORMS[kind], "version": VERSION}
    if genre in set(genre_instruments.GENRE_INSTRUMENTS) | set(GENRE_NAMES.values()):
        own["genre"] = genre
    return f"https://github.com/{REPO}/issues/new?" + urllib.parse.urlencode(own, quote_via=urllib.parse.quote)


def _open_problem(kind, genre="") -> bool:
    if kind not in PROBLEM_FORMS or os.name != "nt":
        return False
    url = problem_url(kind, genre)
    try:                                                                      # (in quotes: Explorer doesn't open an address with ? and & without them)
        subprocess.Popen(f'explorer.exe "{url}"', creationflags=0x01000000)   # outside the Beat Lab's job
    except OSError:
        os.startfile(url)   # noqa - Windows only
    return True


def _reveal_beat(name: str) -> bool:
    """File Explorer opens the beats folder with this MP3 selected (18 Dec: 'path shortcut needed')."""
    P = _paths()
    p = os.path.join(os.path.abspath(P.BEATS_DIR), os.path.basename(str(name or "")))
    if not os.path.basename(p) or not os.path.isfile(p):
        return False
    if os.name == "nt":
        try:
            subprocess.Popen(["explorer.exe", "/select,", p], creationflags=0x01000000)   # outside the Beat Lab's job
        except OSError:
            subprocess.Popen(["explorer.exe", "/select,", p])
    return True


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128   # Python's own 5 turned callers away when many came at once


class H(BaseHTTPRequestHandler):
    timeout = 120   # a caller that stops halfway doesn't keep its thread for ever
    server_version = "MooNxShaDoOWsBeatLab/" + VERSION

    def log_message(self, *a):
        pass

    def end_headers(self):
        """No web page may show this window inside itself: laid under a page of its own, it could make somebody press our buttons."""
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
        super().end_headers()

    def _not_theirs(self, by, d) -> bool:
        """A program (an AI app) may stop or take back only what it asked for itself: it says its number, and Beat Lab never tells it another one's. The window always sends its Origin;
        anyones = the user said so. (No lock against a program that lies - that one could close Beat Lab as well - but nobody does it by mistake.)"""
        return not self.headers.get("Origin") and d.get("anyones") is not True and not (d.get("by") and d["by"] == by)

    def _json(self, obj, code=200):
        b = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        try:
            self.end_headers()
            self.wfile.write(b)
        except ConnectionError:
            pass

    def _outsider(self) -> bool:
        """23 Dec: a web page open in any browser could send commands to 127.0.0.1 - only this window, and programs on this PC (the agent
        connector: they send no Origin), may. The Host check stops a web address that was pointed at this PC."""
        ok = lambda h: (h or "").rsplit(":", 1)[0].lower() in ("127.0.0.1", "localhost")
        org, get = self.headers.get("Origin"), self.headers.get
        me = self.server.server_address[1]   # a page of another program on this PC has another port: an outsider too
        if ok(get("Host")) and (org is None or org.lower() in (f"http://127.0.0.1:{me}", f"http://localhost:{me}")) \
                and (get("Sec-Fetch-Site") not in ("cross-site", "same-site") or get("Sec-Fetch-Mode") == "navigate" and get("Sec-Fetch-Dest") in (None, "document")):
            return False
        self.close_connection = True
        if 0 < self._length() <= 1 << 20:                                     # hear it out first: a door shut mid-sentence reaches the caller as a broken line
            try:
                self.connection.settimeout(3)                                 # (and never waits for one that says nothing)
                self.rfile.read(self._length())
            except OSError:
                pass
        self.send_error(403)
        return True

    def _length(self) -> int:
        try:
            return max(0, int(self.headers.get("Content-Length") or 0))
        except ValueError:
            return 0

    MOST = 16 * 1024 * 1024

    def _body(self):
        """The request's JSON object (nothing sent = an empty one). One that is too big or can't be read is refused by name -> None, and the answer is out."""
        n = self._length()
        if n > self.MOST:
            self.close_connection = True
            self._json({"ok": False, "why": "That request is too big."}, 413)
            return None
        try:
            d = json.loads(self.rfile.read(n) or b"{}")
            if d is None or isinstance(d, dict):
                return d or {}
        except (ValueError, RecursionError, OSError):
            pass
        self._json({"ok": False, "why": "That request couldn't be read: it isn't a JSON object."}, 400)
        return None

    def _file(self, fp, ctype=None):
        try:
            size = os.path.getsize(fp)
            rng = self.headers.get("Range")
            ctype = ctype or mimetypes.guess_type(fp)[0] or "application/octet-stream"
            part, a, b = False, 0, size - 1
            m_ = re.match(r"bytes=(\d*)-(\d*)$", (rng or "").strip())       # anything else is ignored: the whole file
            if m_ and (m_.group(1) or m_.group(2)) and not (m_.group(1) and m_.group(2) and int(m_.group(2)) < int(m_.group(1))):
                part = True
                if m_.group(1):
                    a, b = int(m_.group(1)), min(int(m_.group(2)) if m_.group(2) else size - 1, size - 1)
                else:                                                         # "-500": the last 500 bytes
                    a, b = max(0, size - int(m_.group(2))), size - 1
            if part and (a >= size or b < a):
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            with open(fp, "rb") as fh:                                        # closed BEFORE it is sent: who has the last byte may rename or
                fh.seek(a)                                                    # delete the beat at once, and Windows refuses that while it is open here
                data = fh.read(b - a + 1) if part else fh.read()
            self.send_response(206 if part else 200)
            if part:
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            self.send_header("Content-Type", ctype)
            if ctype.startswith(("text/", "application/javascript")) or fp.endswith((".js", ".css", ".html")):
                self.send_header("Cache-Control", "no-cache")                 # the window always picks up UI updates
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except ConnectionError:   # the window stopped listening (he skipped to another beat)
            pass
        except Exception:
            self.send_error(404)

    def do_GET(self):
        if self._outsider():
            return None
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path in ("/", "/index.html"):
            return self._file(os.path.join(UI_DIR, "index.html"), "text/html; charset=utf-8")
        if u.path.startswith("/ui/"):
            fp = os.path.normpath(os.path.join(UI_DIR, u.path[4:]))
            if fp.startswith(UI_DIR + os.sep) and os.path.isfile(fp):
                return self._file(fp)
            return self.send_error(404)
        if u.path == "/api/status":
            LOAD_GO.set()
            el = time.time() - JOB["t0"] if JOB["running"] else 0
            S = STATE["S"]
            calib = None
            try:
                if S is not None and S._CALIB.get("running"):
                    calib = {"done": S._CALIB.get("songs_done", 0), "total": S._CALIB.get("songs_total", 0)}
            except Exception:
                pass
            line_ = list(QUEUE)
            me_ = (q.get("by") or [""])[0]
            own_ = {"mine": bool(JOB["running"]) and JOB.get("by") == me_, "queue_mine": [getattr(x, "by", "") == me_ for x in line_]} if me_ else {}
            return self._json({**own_, "loading": STATE["loading"], "load_error": STATE["load_error"], "running": JOB["running"],
                               "text": show_text(JOB["text"]), "elapsed": round(el), "stage": _stage_now() if JOB["running"] else "",
                               "n": JOB["n"], "version": VERSION, "card": JOB["card"], "stopping": JOB["stopping"], "calib": calib,
                               "eta": JOB.get("eta"), "kind": JOB.get("kind"), "queue": [show_text(x) for x in line_], "removed": JOB.get("removed") or [], "last": JOB.get("last"),
                               "timeline": _timeline() if JOB["running"] else [],
                               "settings": _settings_out(), "profiles": {k: v["label"] for k, v in PROFILES.items()}})
        if u.path == "/api/beats":
            try:
                return self._json({"beats": list_beats()})
            except Exception as e:
                return self._json({"beats": [], "error": _plain(e)})
        if u.path == "/api/audio":
            name = os.path.basename((q.get("f") or [""])[0])
            fp = os.path.join(_paths().BEATS_DIR, name)
            if name.lower().endswith(".mp3") and os.path.isfile(fp):
                return self._file(fp, "audio/mpeg")
            return self.send_error(404)
        if u.path == "/api/report":
            name = os.path.basename((q.get("f") or [""])[0])
            rp = _report_for(name)
            if rp:
                return self._json({"text": open(rp, encoding="utf-8", errors="replace").read()})
            return self._json({"text": ""})
        if u.path == "/api/preview":   # ~1.5 s of an instrument / bass / kit / 808 (hover a chip, or the Mixer)
            S = STATE["S"]
            kind = (q.get("kind") or ["inst"])[0]
            name = (q.get("name") or [""])[0]
            if S is None or not name:
                return self.send_error(404)
            try:
                import genre_instruments as gi_
                inv_ = {v: k for k, v in gi_.NAMES.items()}
                try:
                    inv_.update({v: k for k, v in S._mine_words().items()})   # his own sounds, by the name he gave them
                except Exception:
                    pass
                iid = inv_.get(name, name) if kind in ("inst", "bass") else name
                g_ = re.sub(r"[^a-z&\- ]", "", ((q.get("genre") or [""])[0]).lower())[:20]
                fp = S.preview_sound(kind, iid, g_) if g_ else S.preview_sound(kind, iid)
            except Exception:
                fp = ""
            return self._file(fp, "audio/wav") if fp and os.path.isfile(fp) else self.send_error(404)
        if u.path == "/api/mine":   # the user's own sounds (Sound editor variants + imports)
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."})
            try:
                return self._json(S.mine_list())
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)})
        if u.path == "/api/mine/preview":   # ?base=<id>&r=<recipe json>&genre=
            S = STATE["S"]
            if S is None:
                return self.send_error(404)
            try:
                r_ = json.loads((q.get("r") or ["{}"])[0] or "{}")
                g_ = re.sub(r"[^a-z&\- ]", "", ((q.get("genre") or [""])[0]).lower())[:20]
                fp = S.mine_preview((q.get("base") or [""])[0], r_ if isinstance(r_, dict) else {}, g_)
            except Exception:
                fp = ""
            return self._file(fp, "audio/wav") if fp and os.path.isfile(fp) else self.send_error(404)
        if u.path == "/api/mixer/beat":
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."})
            try:
                return self._json(S.mixer_info(os.path.basename((q.get("f") or [""])[0])))
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)})
        if u.path == "/api/mixer/notes":   # one part's notes (?f=<beat>&part=lead), or a sound /api/mixer/notes made (?k=<number>)
            S, k_ = STATE["S"], (q.get("k") or [""])[0]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."})
            if k_:
                fp = os.path.join(S.PREVIEW_DIR, f"notes_{k_}.wav")
                return self._file(fp, "audio/wav") if re.fullmatch(r"[0-9]{1,24}", k_) and os.path.isfile(fp) else self.send_error(404)
            try:
                return self._json(S.part_notes(os.path.basename((q.get("f") or [""])[0]), (q.get("part") or [""])[0]))
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/mixer/genre":
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."})
            g = (q.get("g") or ["trap"])[0]
            try:
                return self._json({"ok": True, "settings": S.mixer_settings(), "defaults": S.mixer_defaults(g),
                                   "choices": S.mixer_choices(), "genres": list(S._comp.GENRES), "styles": _styles(), "tops": _tops()})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)})
        if u.path == "/api/mixer/presets":
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."})
            try:
                return self._json(S.mixer_presets("list"))
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)})
        if u.path == "/api/peaks":
            try:
                return self._json({"peaks": peaks(os.path.basename((q.get("f") or [""])[0]))})
            except Exception as e:
                return self._json({"peaks": [], "error": _plain(e)})
        if u.path == "/api/stats":
            try:
                return self._json(stats())
            except Exception as e:
                return self._json({"error": _plain(e)})
        if u.path == "/api/history":
            try:
                h = json.load(open(HISTORY_FILE, encoding="utf-8"))
            except Exception:
                h = []
            return self._json({"history": h[-60:][::-1]})
        if u.path == "/api/tidy":
            try:
                import tidy_studio as td
                r = td.folder_report()
                return self._json({"ok": True, **r})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 500)
        if u.path == "/api/catalog":
            return self._json(catalog())
        if u.path == "/api/results":   # every job finished after job number ?after= (the agent connector)
            try:
                a_ = int((q.get("after") or ["0"])[0])
            except ValueError:
                a_ = 0
            with JOB_LOCK:
                return self._json({"results": [r for r in RECENT if r["n"] > a_]})
        if u.path == "/api/net":
            return self._json({"online": net_ok()})
        if u.path == "/api/connect":   # the AI apps on this PC and whether they are connected; nothing else of their settings
            import connect_agents
            return self._json({"apps": connect_agents.apps()})
        if u.path == "/api/ping":
            return self._json({"ok": True})
        if u.path == "/api/update":
            return self._json(UPDATES.state())
        if u.path == "/api/voice":   # the takes recorded over a beat
            try:
                return self._json({"ok": True, "takes": VOICE.takes(_paths().BEATS_DIR, (q.get("f") or [""])[0])})
            except VOICE.VoiceError as e:
                return self._json({"ok": False, "why": _plain(e)}, 404)
        if u.path == "/api/voice/take":
            try:
                return self._file(VOICE.take_file(_paths().BEATS_DIR, (q.get("f") or [""])[0], (q.get("n") or [""])[0]), "audio/wav")
            except VOICE.VoiceError:
                return self.send_error(404)
        if u.path == "/api/lyrics":   # 22 Dec: the rap writing pad - the beat's sections in bars + what he wrote
            return self._json(lyrics_get(os.path.basename((q.get("f") or [""])[0])))
        return self.send_error(404)

    def _settings_in(self, d):
        if "tag" in d or "tag_file" in d:   # the producer tag lives with the samples (tag.json), not in app settings
            try:
                _apply_tag(on=(str(d["tag"]) == "on") if "tag" in d else None,
                           own_path=d.get("tag_file") if "tag_file" in d else None)
            except Exception as e:
                _plain(e)                                                      # (the details: logs/errors.log)
                return self._json({"ok": False, "why": "That tag couldn't be used. Pick another sound file."}, 400)
        if "beats_dir" in d:   # check the folder before saving it
            try:
                _apply_beats_dir(str(d["beats_dir"] or ""))
            except Exception as e:
                _apply_beats_dir(SETTINGS.get("beats_dir") or "")
                _plain(e)
                return self._json({"ok": False, "why": "That folder couldn't be used"}, 400)
            SETTINGS["beats_dir"] = str(d["beats_dir"] or "").strip()
        if "report_lang" in d and str(d["report_lang"]) not in LANG_CODES:
            return self._json({"ok": False, "why": "unknown language"}, 400)
        for k in ("profile", "lang", "accent", "chime", "notify", "libview", "theme", "density", "nickname", "album", "report_lang", "stems", "learn"):
            if k in d:
                SETTINGS[k] = str(d[k]).strip()[:60] if k in ("nickname", "album") else str(d[k])
        if SETTINGS["profile"] not in PROFILES:
            SETTINGS["profile"] = "balanced"
        if d.get("learn_forget"):                                             # only ratings from now on count (rating_push.py)
            SETTINGS["learn_since"] = str(int(time.time()))
        save_settings(SETTINGS)
        _apply_profile()
        _set_priority(SETTINGS["profile"])
        return self._json({"ok": True, "settings": _settings_out()})

    def do_POST(self):
        if self._outsider():
            return None
        u = urllib.parse.urlparse(self.path)
        if u.path == "/api/voice/take":   # a recording (WAV) from the window: ?f=<beat>&start=<seconds>&shift=&volume=
            n = self._length()
            if not 0 < n <= VOICE.MAX_BYTES:
                self.close_connection = True
                return self._json({"ok": False, "why": VOICE.TOO_LONG if n else VOICE.NO_SOUND}, 400)
            q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
            data = self.rfile.read(n)
            try:
                if len(data) != n:
                    raise VOICE.VoiceError(VOICE.NO_SOUND)
                return self._json({"ok": True, "take": VOICE.add(_paths().BEATS_DIR, q.get("f"), data, q.get("start"), q)})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/song/upload":   # a song picked instead of a link: ?fn=<its name>, body = the file's bytes
            n, fn = self._length(), (urllib.parse.parse_qs(u.query).get("fn") or [""])[0]
            if not 0 < n <= SONG.MAX_MB * 1024 * 1024 or not fn.lower().endswith(SONG.EXT):
                self.close_connection = True
                return self._json({"ok": False, "why": SONG.TOO_BIG if n > SONG.MAX_MB * 1024 * 1024 else SONG.NOT_A_SONG}, 400)
            fd, tmp = tempfile.mkstemp(prefix="beatlab_song_", suffix=os.path.splitext(fn)[1].lower())
            try:
                left = n
                with os.fdopen(fd, "wb") as fh:                               # in pieces: a long WAV never sits in the memory
                    while left > 0:
                        part = self.rfile.read(min(left, 1 << 20))
                        if not part:
                            raise SONG.SongError(SONG.NOT_A_SONG)
                        fh.write(part)
                        left -= len(part)
                P = _paths()
                return self._json({"ok": True, **SONG.add(tmp, fn, P.LOG_DIR, P.FFMPEG)})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        if u.path in ("/api/mine/upload", "/api/mine/guess"):   # one raw audio file of an import (?tok=&fn=), body = the file's bytes
            S = STATE["S"]
            n = self._length()
            if S is None or n <= 0 or n > 60 * 1024 * 1024:
                self.rfile.read(min(max(n, 0), 64 * 1024 * 1024))
                return self._json({"ok": False, "why": "That file is too big. 60 MB per file is the most." if n > 0 else "That file is empty."}, 400)
            q = urllib.parse.parse_qs(u.query)
            data = self.rfile.read(n)
            try:
                if u.path.endswith("/guess"):   # which drum it probably is; it isn't kept
                    return self._json(S.mine_guess((q.get("fn") or [""])[0], data))
                return self._json(S.mine_upload((q.get("tok") or [""])[0], (q.get("fn") or [""])[0], data))
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/cover/upload":   # the cover picture for an export, body = the file's bytes
            import pro_export as PX_
            n = self._length()
            if n <= 0 or n > PX_.COVER_MB * 1024 * 1024:
                self.rfile.read(min(max(n, 0), 64 * 1024 * 1024))
                return self._json({"ok": False, "why": "That picture is over 10 MB. Pick a smaller one." if n > 0 else "That isn't a JPG or PNG picture. Pick another file."}, 400)
            data = self.rfile.read(n)
            try:
                P = _paths()
                return self._json({"ok": True, "cover": PX_.cover_save(data, os.path.join(P.LOG_DIR, "covers"), P.FFMPEG)})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        d = self._body()
        if d is None:
            return None
        if u.path.startswith("/api/mine/"):
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."}, 409)
            a_ = u.path.rsplit("/", 1)[-1]
            try:
                if a_ == "save":
                    out = S.mine_save(str(d.get("base") or ""), str(d.get("name") or ""), d.get("recipe") or {}, str(d.get("id") or ""))
                elif a_ == "import":
                    out = S.mine_import(str(d.get("tok") or ""), str(d.get("name") or ""), str(d.get("kind") or "auto"))
                elif a_ == "remove":
                    out = S.mine_remove(str(d.get("id") or ""))
                elif a_ == "rename":
                    out = S.mine_rename(str(d.get("id") or ""), str(d.get("name") or ""))
                else:
                    return self._json({"ok": False, "why": "unknown"}, 404)
                return self._json(out)
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/run":
            text = _ask(str(d.get("text") or "").strip(), d.get("by"))
            if not text:
                return self._json({"ok": False, "why": "empty"}, 400)
            if INSTALL.busy():
                return self._json({"ok": False, "why": UPDATING}, 409)
            if STATE["loading"]:   # warming up: it waits in the queue and starts by itself when the engine is ready
                with QUEUE_LOCK:
                    QUEUE.append(text)
                    n_q = len(QUEUE)
                if not STATE["loading"] and STATE["S"] is not None:   # the engine got ready this very moment: nobody else would start it
                    _next_in_queue()
                return self._json({"ok": True, "queued": n_q, "waiting": True})
            if STATE["S"] is None:
                return self._json({"ok": False, "why": STATE["load_error"] or "the studio didn't start"}, 409)
            with JOB_LOCK:
                if INSTALL.busy():
                    return self._json({"ok": False, "why": UPDATING}, 409)
                if JOB["running"]:
                    if d.get("queue"):
                        with QUEUE_LOCK:
                            QUEUE.append(text)
                        return self._json({"ok": True, "queued": len(QUEUE)})
                    return self._json({"ok": False, "why": "busy"}, 409)
                n_ = _start(text)
            return self._json({"ok": True, "n": n_})
        if u.path == "/api/mixer/preset":
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."}, 409)
            a_ = str(d.get("action") or "")
            if a_ not in ("save", "load", "default", "undo", "import", "reveal"):
                return self._json({"ok": False, "why": "unknown action"}, 400)
            try:
                return self._json(S.mixer_presets(a_, str(d.get("name") or ""), str(d.get("text") or ""), by=nickname()))
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path in ("/api/mixer/save", "/api/mixer/reset"):
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."}, 409)
            try:
                if u.path.endswith("reset"):
                    out = S.mixer_settings(reset=str(d.get("genre") or "all"))
                else:
                    out = S.mixer_settings(update={k: d[k] for k in ("genre", "inst", "volume", "mute", "rules", "feel") if k in d})
                return self._json({"ok": True, "settings": out})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/queue":
            with QUEUE_LOCK:
                if (d.get("clear") or "remove" in d) and self._not_theirs(None, d):
                    return self._json({"ok": False, "why": NOT_YOURS}, 403)
                i = d.get("remove")
                if isinstance(i, int) and 0 <= i < len(QUEUE):
                    QUEUE.pop(i)
                if isinstance(d.get("remove_text"), str):   # by its words: the place in the line may have moved meanwhile
                    for i_ in range(len(QUEUE) - 1, -1, -1):
                        if d["remove_text"] in (QUEUE[i_], show_text(QUEUE[i_])) and not self._not_theirs(getattr(QUEUE[i_], "by", ""), d):
                            QUEUE.pop(i_)
                            break
                if d.get("clear"):
                    QUEUE.clear()
                return self._json({"ok": True, "queue": [show_text(x) for x in QUEUE]})
        if u.path == "/api/stop":
            with JOB_LOCK:
                if d.get("n") not in (None, JOB["n"]):                        # that job is over: another one runs now, and it wasn't meant
                    return self._json({"ok": False, "why": "That job has already finished."}, 409)
                if JOB["running"] and self._not_theirs(JOB.get("by"), d):
                    return self._json({"ok": False, "why": NOT_YOURS}, 403)
                if STATE["S"] is not None and JOB["running"]:
                    STATE["S"]._JOB["id"] += 1   # the studio's own stop: the running job quits at its next step
                    JOB["stopping"] = True
                    threading.Thread(target=_stop_holds, args=(JOB["n"],), daemon=True).start()
            return self._json({"ok": True})
        if u.path == "/api/reveal":
            return self._json({"ok": _reveal_beat(d.get("name"))})
        if u.path == "/api/open":
            p = str(d.get("path") or "")
            if d.get("what") == "beats":
                p = _paths().BEATS_DIR
            return self._json({"ok": _open_path(p)})
        if u.path == "/api/problem":
            return self._json({"ok": _open_problem(str(d.get("kind") or ""), str(d.get("genre") or ""))})
        if u.path == "/api/connect":   # {app, on}: only the window itself (a page always sends its Origin), never a program or the AI app
            if not self.headers.get("Origin"):
                return self.send_error(403)
            try:
                import connect_agents
                connect_agents.switch(str(d.get("app") or ""), d.get("on") is True)
                return self._json({"ok": True})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/rate":
            try:
                with SAVE_LOCK:
                    return self._json({"ok": True, **rate(os.path.basename(str(d.get("file"))), float(d.get("score")), str(d.get("note") or ""))})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/settings":
            SAVE_LOCK.acquire()
            try:
                return self._settings_in(d)
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
            finally:
                SAVE_LOCK.release()
        if u.path == "/api/album":
            fl_ = d.get("files")
            return self._json({"ok": True, **set_album(fl_ if isinstance(fl_, list) else [], str(d.get("album") or ""))})
        if u.path == "/api/retag":
            return self._json({"ok": True, **retag_all()})
        if u.path == "/api/tidy":   # move junk to _to_delete, or empty it (only with DELETE typed)
            try:
                import tidy_studio as td
                if d.get("action") == "move":
                    m = td.move_junk()
                    return self._json({"ok": True, **m})
                if d.get("action") == "empty":
                    e = td.empty_bin(str(d.get("confirm") or ""))
                    return self._json(e, 200 if e.get("ok") else 400)
                return self._json({"ok": False, "why": "unknown action"}, 400)
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 500)
        if u.path == "/api/remake_word":   # the Word copies of every report, again, in the chosen language
            try:
                import report_to_word as rw
                n = rw.convert_all(redo=True, lang=SETTINGS.get("report_lang") or "en")
                return self._json({"ok": True, "done": n})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 500)
        if u.path == "/api/voice":   # {f, n, and one of: keep (the sliders) / save ["voice", "mix_mp3", "mix_wav"] / remove / folder}
            P, f, n = _paths(), d.get("f"), d.get("n")
            try:
                if d.get("folder"):
                    fd = VOICE.folder(P.BEATS_DIR, f)
                    if os.path.isdir(fd) and os.name == "nt":
                        os.startfile(fd)   # noqa - Windows only
                    return self._json({"ok": os.path.isdir(fd)})
                if d.get("save"):
                    return self._json({"ok": True, "files": VOICE.save(P.BEATS_DIR, f, n, d, d["save"], P.FFMPEG)})
                if d.get("remove"):
                    VOICE.put_away(P.BEATS_DIR, f, n)
                else:
                    VOICE.keep(P.BEATS_DIR, f, n, d)
                return self._json({"ok": True})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/mixer/notes":   # hear a part with the changes so far: {f, part, section, changes, start, secs} -> {k}
            S = STATE["S"]
            if S is None:
                return self._json({"ok": False, "why": "The studio is still starting - try again in a moment."}, 409)
            try:
                fp = S.hear_notes(os.path.basename(str(d.get("f") or "")), str(d.get("part") or ""), int(d.get("section") or 0),
                                  d["changes"] if isinstance(d.get("changes"), dict) else {}, float(d.get("start") or 0), float(d.get("secs") or 30))
                return self._json({"ok": bool(fp), "k": os.path.basename(fp)[6:-4], "why": "" if fp else "There's nothing to hear here."})
            except Exception as e:
                return self._json({"ok": False, "why": _plain(e)}, 400)
        if u.path == "/api/lyrics":
            return self._json(lyrics_save(os.path.basename(str(d.get("f") or "")), d.get("parts")))
        if u.path == "/api/update":
            if d.get("open") and os.name == "nt":     # only this one page: the release notes + the download
                try:
                    subprocess.Popen(["explorer.exe", "https://github.com/%s/releases/latest" % REPO], creationflags=0x01000000)
                except OSError:
                    os.startfile("https://github.com/%s/releases/latest" % REPO)   # noqa - Windows only
            if d.get("look"):   # the newest version: what's new and how big (one request to GitHub)
                try:
                    r_ = updater.look()
                    return self._json({"ok": True, **{k: r_[k] for k in ("version", "notes", "size")}, "checked": bool(r_["sha256"])})
                except updater.Refused as e:
                    return self._json({"ok": False, "why": e.why}, 409)
                except Exception as e:
                    return self._json({"ok": False, "why": _plain(ConnectionError(str(e)) if isinstance(e, TimeoutError) else e)}, 502)
            if "install" in d:
                why = start_update(str(d["install"] or ""), d.get("go") is True)
                return self._json({"ok": not why, "why": why, **UPDATES.state()}, 409 if why else 200)
            if d.get("cancel"):
                INSTALL.cancel()
            if d.get("seen"):
                INSTALL.seen()
            UPDATES.set(d)
            return self._json(UPDATES.state())
        if u.path == "/api/shutdown":
            threading.Thread(target=lambda: (time.sleep(0.3), os._exit(0)), daemon=True).start()
            return self._json({"ok": True})
        return self.send_error(404)


def _lyrics_file(name: str) -> str:
    return os.path.join(_paths().BEATS_DIR, "Lyrics", os.path.splitext(name)[0] + ".json")


def _line_of(name: str):
    """A beat and the beats it is a version of, newest first: [(name without .mp3, its project or None)]."""
    S, out, n = STATE["S"], [], os.path.splitext(os.path.basename(name))[0]
    while n and n not in [x[0] for x in out] and len(out) < 30:
        try:
            pj = S._load_project(n) if S is not None else None
        except Exception:
            pj = None
        out.append((n, pj))
        n = os.path.basename(str((pj or {}).get("from") or "")) or (re.sub(r"_(mix|rev)(_\d{6})?$", "", n) if re.search(r"_(mix|rev)(_\d{6})?$", n) else "")
    return out


def lyrics_get(name: str) -> dict:
    """The beat's sections in the bars a rapper counts (felt bars), with their times, and the saved lyrics: its own, else those of the beat it is a
    version of (they become its own with the first change, so both can go their own way)."""
    if not name.lower().endswith(".mp3"):
        return {"ok": False, "why": "no beat"}
    secs, bpm = [], None
    line = _line_of(name)
    pj = next((p for _, p in line if p and p.get("S") is not None), None)      # (a quick change keeps every section where it was)
    if pj and pj.get("S") is not None:
        B = pj["S"]
        pf = max(1, int(round(float(B.bpm) / float(getattr(B, "felt", B.bpm) or B.bpm))))
        bpm = round(float(getattr(B, "felt", B.bpm) or B.bpm))
        for n_, b0, nb in B.sections:
            secs.append([str(n_), round(b0 * B.bar_s, 2), round(nb * B.bar_s, 2), max(1, int(round(nb / pf)))])
    parts = {}
    for n_, _ in line:
        try:
            with open(_lyrics_file(n_ + ".mp3"), encoding="utf-8") as f:
                parts = (json.load(f) or {}).get("parts") or {}
            break
        except FileNotFoundError:
            continue
        except Exception:
            break
    return {"ok": True, "sections": secs, "bpm": bpm, "parts": {str(k): str(v) for k, v in parts.items()}}


def lyrics_save(name: str, parts) -> dict:
    if not name.lower().endswith(".mp3") or not isinstance(parts, dict):
        return {"ok": False}
    clean = {str(k)[:8]: str(v)[:20000] for k, v in list(parts.items())[:64] if str(v).strip()}
    fp = _lyrics_file(name)
    try:
        with SAVE_LOCK:
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            tmp = fp + ".tmp"
            with open(tmp, "w", encoding="utf-8", errors="replace") as f:
                json.dump({"beat": name, "parts": clean, "saved": time.strftime("%Y-%m-%d %H:%M")}, f, ensure_ascii=False, indent=1)
            _swap(tmp, fp)
        return {"ok": True}
    except (OSError, ValueError) as e:
        return {"ok": False, "why": _plain(e)}


def _ver(v):
    try:
        return tuple(int(x) for x in str(v).strip().lstrip("vV").split("-")[0].split("."))
    except ValueError:
        return ()


class Updates:
    """22 Dec (like the Mic Lab): tells you when a newer Beat Lab is on GitHub. One small request (a few KB), at most
    once a day, a minute after start; remembered in app/update.json. Downloads and installs nothing by itself: that takes
    the button and its question (start_update, updater.py). Off switch in Settings; 'Later' hides that one version."""
    DAY = 24 * 3600

    def __init__(self):
        try:
            with open(UPDATE_FILE, encoding="utf-8") as f:
                self.info = json.load(f)
            if not isinstance(self.info, dict):
                self.info = {}
        except Exception:
            self.info = {}

    def _save(self):
        try:
            with open(UPDATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.info, f)
        except OSError:
            pass

    def check_now(self):
        import urllib.request
        rq = urllib.request.Request("https://api.github.com/repos/%s/releases/latest" % REPO,
                                    headers={"User-Agent": "BeatLab/" + VERSION, "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(rq, timeout=10) as r:
            d = json.loads(r.read(200000).decode("utf-8", "replace"))
        tag, url = str(d.get("tag_name") or ""), str(d.get("html_url") or "")
        if not _ver(tag) or not url.startswith("https://github.com/%s/" % REPO):
            raise ValueError("unexpected answer")
        self.info.update(checked=time.time(), latest=tag.lstrip("vV"), url=url)
        self._save()

    def run(self):
        wait = 60.0
        while True:
            time.sleep(wait)
            if self.info.get("off"):
                wait = 3600.0
                continue
            left = self.DAY - (time.time() - float(self.info.get("checked") or 0))
            if left > 0:
                wait = min(left, 6 * 3600.0)
                continue
            try:
                self.check_now()
                wait = self.DAY
            except Exception:
                self.info["checked"] = time.time() - self.DAY + 6 * 3600
                wait = 6 * 3600.0

    def state(self):
        latest = self.info.get("latest")
        new = bool(latest and _ver(latest) > _ver(VERSION) and latest != self.info.get("skip") and not self.info.get("off"))
        return {"available": new, "version": latest if new else "", "on": not self.info.get("off"), "current": VERSION, "install": INSTALL.state()}

    def set(self, d):
        if "on" in d:
            self.info["off"] = not bool(d["on"])
            if not self.info["off"]:
                self.info["checked"] = 0
        if d.get("later"):
            self.info["skip"] = self.info.get("latest")
        self._save()


def _not_now() -> str:
    """Why an update has to wait ("" = go)."""
    with JOB_LOCK:
        busy = JOB["running"] or bool(QUEUE)
    calib = getattr(STATE["S"], "_CALIB", None) or {}
    return "A beat is being made. Update when it's done." if busy else "Beat Lab is still starting or learning. Try again in a moment." \
        if STATE["loading"] or calib.get("running") else ""


def _own_folders() -> list:
    P = _paths()
    return [P.BEATS_DIR, P.LOG_DIR]


def _leave():
    time.sleep(0.8)   # the window reads "restarting" first
    os._exit(0)


INSTALL = updater.Update(STUDIO_DIR, _own_folders, _not_now, _leave)
_INSTALL_LOCK = threading.Lock()


def start_update(version: str, go: bool) -> str:
    """The Update button, after its question was answered. go: also when Setup has to run afterwards. -> why not, or ""."""
    with _INSTALL_LOCK:
        why = _not_now()
        if why:
            return why
        if go and INSTALL.step == "ask" and INSTALL.job and INSTALL.job["to"] == version:
            INSTALL.step = "checking"
            threading.Thread(target=INSTALL.go, args=(bool(STATE["load_error"]),), daemon=True).start()
            return ""
        if INSTALL.busy():
            return UPDATING
        INSTALL.step = "getting"

    def work():
        if INSTALL.prepare(version, VERSION):
            INSTALL.go(bool(STATE["load_error"]))
        _next_in_queue()
    threading.Thread(target=work, daemon=True, name="update").start()
    return ""


UPDATES = Updates()


def main():
    port = 8765
    try:   # the chosen beats folder, before the library is first listed
        _apply_beats_dir(SETTINGS.get("beats_dir") or "")
    except Exception:
        pass
    for a in sys.argv[1:]:
        if a.startswith("--port="):
            port = int(a.split("=", 1)[1])
    INSTALL.port, INSTALL.args = port, sys.argv[1:]
    threading.Thread(target=_load_studio, daemon=True).start()
    threading.Thread(target=UPDATES.run, daemon=True, name="updates").start()
    srv = Server(("127.0.0.1", port), H)
    print(f"MooNxShaDoOW's Beat Lab on http://127.0.0.1:{port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
