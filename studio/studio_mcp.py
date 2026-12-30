import os, re, time, random, shutil, hashlib, tempfile, traceback, subprocess, threading

# Every helper program (ffmpeg, demucs, yt-dlp ...) gets a time limit and no console window: a frozen helper can't
# hang the studio forever (it holds the GPU lock), and nothing pops up on screen. Calls that set their own keep them.
_SUBPROCESS_RUN = subprocess.run


def _mmss(sec) -> str:
    """Seconds as m:ss for reports - 81 -> '1:21' (file names keep MooNxShaDoOW's Hook1@81s format)."""
    t = int(round(float(sec or 0)))
    return f"{t // 60}:{t % 60:02d}"

def _clock(ts=None) -> str:
    """Time of day in MooNxShaDoOW's 12-hour format: '4:28 PM'."""
    return time.strftime("%I:%M %p", time.localtime(ts if ts is not None else time.time())).lstrip("0")


def _stamp(ts=None) -> str:
    """Date + time for logs and reports, 12-hour: '2026-12-15 4:28:05 PM'."""
    t_ = time.localtime(ts if ts is not None else time.time())
    return time.strftime("%Y-%m-%d ", t_) + time.strftime("%I:%M:%S %p", t_).lstrip("0")

def _guarded_run(*args, stop=None, **kw):
    """subprocess.run that never opens a window and never waits forever. stop: asked every half second; what it raises ends the program too."""
    kw.setdefault("timeout", 1800)
    if os.name != "nt":
        return _SUBPROCESS_RUN(*args, **kw)
    nw = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    kw.setdefault("creationflags", nw)
    timeout, check, inp = kw.pop("timeout"), kw.pop("check", False), kw.pop("input", None)
    if kw.pop("capture_output", False):
        kw["stdout"], kw["stderr"] = subprocess.PIPE, subprocess.PIPE
    if inp is not None:
        kw.setdefault("stdin", subprocess.PIPE)
    with subprocess.Popen(*args, **kw) as p:
        try:
            end = time.time() + timeout if stop and timeout is not None else None
            while True:
                try:
                    out, err = p.communicate(inp, timeout=0.5 if stop else timeout)
                    break
                except subprocess.TimeoutExpired:
                    if not stop:
                        raise
                    inp = None   # handed over already
                    stop()
                    if end and time.time() > end:
                        raise subprocess.TimeoutExpired(p.args, timeout) from None
        except BaseException:   # too long, or stopped
            # kill the WHOLE tree (yt-dlp -> ffmpeg ...): grandchildren would otherwise keep the pipes open forever
            _SUBPROCESS_RUN(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, creationflags=nw)
            try:
                p.communicate(timeout=15)
            except Exception:
                pass
            raise
    cp = subprocess.CompletedProcess(p.args, p.returncode, out, err)
    if check:
        cp.check_returncode()
    return cp
subprocess.run = _guarded_run
import numpy as np
import librosa
import soundfile as sf
import torch, torchaudio

def _sf_save(uri, src, sample_rate, **kwargs):
    arr = src.detach().cpu().numpy()
    sf.write(str(uri), arr.T if arr.ndim == 2 else arr, int(sample_rate))

torchaudio.save = _sf_save

from mcp.server.mcpserver import MCPServer as FastMCP

mcp = FastMCP("ai-music-studio")
import graphics as _gfx     # is there an NVIDIA card? (time limits, warnings)
import studio_paths as _sp   # every folder and tool, found on ANY PC (export / share) - see studio_paths.py


# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.
#  nothing to see here. keep scrolling.                     (data miners: base64 is not encryption. you earned it.)
_B4CK_R00M = "WW91IGZvdW5kIHRoZSBiYWNrIHJvb20uIE1vb054U2hhRG9PVydzIEJlYXQgTGFiIHdhcyBidWlsdCBieSBNb29OeFNoYURvT1cgLSBldmVyeSBob29rLCBldmVyeSBoYXQgdGhhdCBnb3QgdHVybmVkIGRvd24sIGV2ZXJ5IGxhdGUgbmlnaHQuIE5vdGhpbmcgaGVyZSB3YXMgc3RvbGVuOiBldmVyeSBzb3VuZCBpcyBDQzAsIG1hZGUgZnJvbSBtYXRocywgb3IgTW9vTnhTaGFEb09XJ3Mgb3duLiBJZiB5b3UgcmVhZCBjb2RlIGZvciBmdW4sIHlvdSdyZSBvbmUgb2YgdXMuIENsb3NlIHRoZSBlZGl0b3IgYW5kIGdvIG1ha2UgYSBiZWF0LiAtLSBzaGFkb3c="
# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.
STUDIO_DIR = _sp.STUDIO_DIR
FFMPEG = _sp.FFMPEG
FFMPEG_DIR = _sp.FFMPEG_DIR
FFPROBE = _sp.FFPROBE
YTDLP, YTDLP_CMD = _sp.YTDLP, _sp.YTDLP_CMD
DEMUCS_PY = _sp.DEMUCS_PY
NODE_EXE = _sp.NODE_EXE            # JS runtime yt-dlp needs for YouTube (since yt-dlp 2025.11)
DESK = _sp.DESK
BEATS_DIR = _sp.BEATS_DIR
LOG_DIR = _sp.LOG_DIR
try:
    os.makedirs(LOG_DIR, exist_ok=True)   # a new data folder: without it the first request was not remembered ('again')
except OSError:
    pass
REF_CACHE_DIR = os.path.join(tempfile.gettempdir(), "bionic_ref_cache")
SEARCH_DIRS = _sp.SEARCH_DIRS
ACE15_DIR = _sp.ACE15_DIR          # files of the retired AI engine, on PCs that still have them (the health check says they can go)
GPU_HOT_C = 82             # the health check calls the GPU hot from here


def _gpu_stats():
    """(used GB, total GB, temperature C) of the GPU, or None. Hidden nvidia-smi call, never fails."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,temperature.gpu",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=10,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip().splitlines()[0]
        u, t, c = [float(x) for x in out.split(",")]
        return u / 1024.0, t / 1024.0, c
    except Exception:
        return None


KEEP_STEMS = False        # False: stems live only in a temp folder for the self-check, then are deleted (saves ~110 MB per song)
CACHE_MAX_GB = 3.0       # temp download/analysis cache is trimmed to this size
CACHE_MAX_DAYS = 3       # and anything older than this is removed
MAX_DUR = 210          # Mode 1 beat length (MooNxShaDoOW's 3:30 format)
REMIX_MAX_DUR = 330    # remixes cover the WHOLE song (the engine allows 10 min); only songs over 5:30 are cut
MIN_DUR = 30
MAX_SOURCE_SEC = 360   # skip YouTube uploads longer than 6:00 (extended mixes, loops); real songs often run 4:30-6:00
                       # (Welcome To The Jungle 4:33) - music-video extras are cut by the song-vs-video check
MP3_ARGS = ["-c:a", "libmp3lame", "-b:a", "320k"]   # true 320 kbps CBR (no -q:a, which forces VBR)
GPU_LOCK = threading.RLock()  # one GPU job at a time; RE-ENTRANT: a step holding it may call another that takes it
                              # (18 Dec: _genre_from_song -> _cached_split deadlocked a fresh PC on the first "beat like <link>")
_JOB = {"id": 0}               # the newest request; an older (stopped) job notices and quits at its next step


class _Cancelled(BaseException):
    """The user pressed Stop (or a newer request arrived) - abandon this job. Not an Exception on purpose (23 Dec): the many
    'this step failed, go on without it' handlers of a session must not mistake Stop for a failed step."""


def _checkpoint(my_id: int) -> None:
    if my_id and _JOB["id"] != my_id:
        raise _Cancelled("stopped - a newer request took over")


def _stop_point() -> None:
    """Stop works here: the running job quits if the user pressed Stop (or a newer request replaced it)."""
    _checkpoint(getattr(_CUR_JOB, "id", 0))
_WARNINGS = []

from instruments_pro import INSTRUMENT_PROFILES
import trackcheck as _tc
import song_file as _song_file
try:   # the studio's own instrument library (signature kit, 808s) - optional: the studio runs without it
    import sample_library as _sl
except Exception:
    _sl = None
_SLIB = {}
try:   # the studio's own composer + real instruments - every beat is made with them
    import composer as _comp
    import instruments as _ins
    _COMP_WHY = ""
except Exception as _e_:   # nothing else can make a beat: every request that needs it says so (COMPOSER_GONE)
    _comp = _ins = None
    _COMP_WHY = f"{type(_e_).__name__}: {str(_e_)[:160]}"   # for the health check
try:   # Mode 2B played by the composer on the song's own grid
    import remix_composer as _rc
except Exception:
    _rc = None
COMPOSER_GONE = "The composer, the part of Beat Lab that writes every beat and remix, couldn't be loaded. Open Setup -> Repair (your beats are kept)."


def _composer_missing(remix: bool = False) -> str:
    """The answer to any request that needs the composer when it couldn't be loaded ("" = it's there)."""
    if _comp is not None and (_rc is not None or not remix):
        return ""
    return ("ERROR: Nothing was made - the composer, the part of Beat Lab that writes every beat and remix, couldn't be loaded.\n"
            "What you can do: open Setup -> Repair (your beats are kept).")


try:   # the Researcher's own ears for genre: measures drums/bass/melody against the genre DNA (MooNxShaDoOW 16 Dec)
    import genre_fingerprint as _gf
except Exception:
    _gf = None
_GENRE_EVIDENCE = {}   # the last song's measured genre evidence, for the Researcher's line in the meeting
try:   # the producer's own pass on Mode 2 remixes (MooNxShaDoOW 16 Dec: "give more control to producer in mode2")
    import remix_producer as _rp
except Exception:
    _rp = None
_PRE_STEMS = {}   # mix path -> stems the composer already rendered (no separation needed: they ARE the parts)


def _slib():
    """The sample library (samples/ next to the studio), or None when it isn't installed / is switched off."""
    if _sl is None:
        return None
    if "lib" not in _SLIB:
        try:
            _SLIB["lib"] = _sl.Library(os.path.join(STUDIO_DIR, "samples"))
        except Exception:
            _SLIB["lib"] = None
    return _SLIB["lib"]
try:
    import critic as _cr          # AI listening critic (CLAP on the CPU)
except Exception:
    _cr = None
for _m_ in (_comp, _cr):   # Stop is noticed between the instruments and between the listening steps
    if _m_ is not None:
        _m_.STOP = _stop_point
try:   # the team's weights from MooNxShaDoOW's own ratings (calibrate_team.py)
    with open(os.path.join(_sp.LOG_DIR, "calibration.json"), encoding="utf-8") as _fh_:
        _CAL = __import__("json").load(_fh_)
    if _cr is not None and (_CAL.get("role_weights") or {}):
        _cr._STATE["role_weights"] = dict(_CAL["role_weights"])
except Exception:
    _CAL = {}
AUTO_REMAKE_MAX = 2               # per tool call: a take judged BAD is remade once (new seed), the better one is kept

# Genre sound profiles (shared with the critic): genre_styles.py
import genre_styles as _gs

REMIX_STRENGTH = {"swap": 0.9, "restyle": 0.8}   # how closely remixes follow the original song (0-1)


# ---------- the rest of the studio lives in studio_parts/ (one shared namespace, loaded in order) ----------
# 9,000 lines in one file were too much to read, so the studio is split into chapters (studio_parts/01_... 13_...).
# They all run inside THIS module, in order, exactly as if they were still one file: names are shared, and
# `import studio_mcp as S` reaches everything. Each part is compiled once and cached in __pycache__ like a normal
# import, and error messages name the part file and its real line.
def _load_parts():
    import importlib.machinery as _ilm
    _dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio_parts")
    _parts = [os.path.join(_dir, n) for n in STUDIO_PARTS]                    # by name: a part an older version left behind is never loaded
    _gone = [n for n, p in zip(STUDIO_PARTS, _parts) if not os.path.isfile(p)]
    if _gone:
        raise ImportError(f"studio_parts next to {__file__} is missing {', '.join(_gone)} - "
                          f"the studio's code is incomplete (copy the whole studio folder again)")
    for _p in _parts:
        _name = "studio_mcp_part_" + os.path.basename(_p)[:-3]
        exec(_ilm.SourceFileLoader(_name, _p).get_code(_name), globals())


STUDIO_PARTS = ("01_helpers.py", "02_web_and_songs.py", "03_engine_and_health.py", "04_session_and_tone.py", "05_team_listening.py", "06_mastering.py", "07_beats.py",
                "08_genre_library.py", "09_evaluate_and_stems.py", "10_remix.py", "11_researcher.py", "12_router.py", "13_studio_and_doctor.py")
_load_parts()


if __name__ == "__main__":
    _tie_children_to_studio()      # its helper programs close with it
    threading.Thread(target=_startup_health, daemon=True).start()   # self-check + self-update in the background
    if _slib() is not None:
        threading.Thread(target=_slib().ensure_built, daemon=True).start()   # studio-made keys/synths: once, if missing
    if _cr is not None:
        _cr.warm_up_in_background()  # load the AI critic (CPU) so the first check is fast
    mcp.run()
