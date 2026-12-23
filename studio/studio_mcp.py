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

def _guarded_run(*args, **kw):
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
            out, err = p.communicate(inp, timeout=timeout)
        except subprocess.TimeoutExpired:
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
import studio_paths as _sp   # every folder and tool, found on ANY PC (export / share) - see studio_paths.py


# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.
#  nothing to see here. keep scrolling.                     (data miners: base64 is not encryption. you earned it.)
_B4CK_R00M = "WW91IGZvdW5kIHRoZSBiYWNrIHJvb20uIE1vb054U2hhRG9PVydzIEJlYXQgTGFiIHdhcyBidWlsdCBieSBNb29OeFNoYURvT1cgLSBldmVyeSBob29rLCBldmVyeSBoYXQgdGhhdCBnb3QgdHVybmVkIGRvd24sIGV2ZXJ5IGxhdGUgbmlnaHQuIE5vdGhpbmcgaGVyZSB3YXMgc3RvbGVuOiBldmVyeSBzb3VuZCBpcyBDQzAsIG1hZGUgZnJvbSBtYXRocywgb3IgTW9vTnhTaGFEb09XJ3Mgb3duLiBJZiB5b3UgcmVhZCBjb2RlIGZvciBmdW4sIHlvdSdyZSBvbmUgb2YgdXMuIENsb3NlIHRoZSBlZGl0b3IgYW5kIGdvIG1ha2UgYSBiZWF0LiAtLSBzaGFkb3c="
# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.
STUDIO_DIR = _sp.STUDIO_DIR
FFMPEG = _sp.FFMPEG
FFMPEG_DIR = _sp.FFMPEG_DIR
FFPROBE = _sp.FFPROBE
YTDLP = _sp.YTDLP
DEMUCS_PY = _sp.DEMUCS_PY
NODE_EXE = _sp.NODE_EXE            # JS runtime yt-dlp needs for YouTube (since yt-dlp 2025.11)
DESK = _sp.DESK
BEATS_DIR = _sp.BEATS_DIR
LOG_DIR = _sp.LOG_DIR
REF_CACHE_DIR = os.path.join(tempfile.gettempdir(), "bionic_ref_cache")
SEARCH_DIRS = _sp.SEARCH_DIRS
ACE15_DIR = _sp.ACE15_DIR          # ACE-Step 1.5 (installed by install_acestep15.bat)
ACE15_URL = "http://127.0.0.1:8001"
ACE15_UV = _sp.ACE15_UV
ACE15_STEPS = 8          # turbo model: 8 steps recommended
QUALITY_STEPS = 50       # best quality: the full (non-distilled) model, 50 steps + CFG (ACE-Step's recommended setting)
QUALITY_CFG = 7.0
_QUALITY = {"on": False}   # set by Mode 1's quality="best" for the length of that call
GPU_HOT_C = 82             # pause before the next generation above this GPU temperature ...
GPU_COOL_C = 74            # ... until it is back under this (max 3 minutes)


def _gpu_stats():
    """(used GB, total GB, temperature C) of the GPU, or None. Hidden nvidia-smi call, never fails."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,temperature.gpu",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip().splitlines()[0]
        u, t, c = [float(x) for x in out.split(",")]
        return u / 1024.0, t / 1024.0, c
    except Exception:
        return None


def _cool_down():
    """Protect the PC: if the GPU is hot from the last take, wait (max 3 min) before starting the next one."""
    g = _gpu_stats()
    if not g or g[2] < GPU_HOT_C:
        return
    t0 = time.time()
    while time.time() - t0 < 180:
        time.sleep(10)
        g = _gpu_stats()
        if not g or g[2] <= GPU_COOL_C:
            break
    _STAGE["cool_down_sec"] = round(time.time() - t0)
    _FIXES_PRE.append(f"paused {time.time() - t0:.0f}s to let the GPU cool down (it was over {GPU_HOT_C} C)")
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
try:   # the studio's own instrument library (signature kit, 808s) - optional: the studio runs without it
    import sample_library as _sl
except Exception:
    _sl = None
_SLIB = {}
try:   # the studio's own composer + real instruments (MooNxShaDoOW 16 Dec: "the engine uses them instead of hallucinating")
    import composer as _comp
    import instruments as _ins
except Exception:
    _comp = _ins = None
try:   # Mode 2B played by the composer on the song's own grid
    import remix_composer as _rc
except Exception:
    _rc = None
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

# Genre sound profiles (shared with the critic): genre_styles.py - (regex, caption, default bpm, rhythm genre?)
import genre_styles as _gs
GENRE_STYLES = [(g["pat"], g["caption"], g["bpm"], g["rhythm"], g["family"]) for g in _gs.GENRES]
PRODUCTION_TAIL = _gs.PRODUCTION_TAIL
DEFAULT_KEYS = ["A minor", "C minor", "D minor", "E minor", "F minor", "G minor", "F# minor", "B minor"]

def _style_match(text: str) -> list:
    """Genres named in the request, most specific first; a later match from the same family is skipped
    ('hard rock' wins over 'rock', 'deep house' over 'house')."""
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(text or ""))
    out, fams = [], set()
    for pat, cap, bpm, rhythm, fam in GENRE_STYLES:
        if fam not in fams and re.search(pat, t, re.I):
            out.append((cap, bpm, rhythm, fam))
            fams.add(fam)
    return out

def _style_caption(genre, tags, ref_prof=None, lean=False) -> str:
    """ACE-Step 1.5 caption: genre sound profile(s) first, then the user's own words, then the production target."""
    if isinstance(tags, list):
        tags = ", ".join(str(x) for x in tags)
    genre = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(genre or ""))   # 'DarkSlavicTrap' -> 'Dark Slavic Trap'
    parts, seen = [], set()
    for w in re.split(r"\s*,\s*", f"{genre}, {tags or ''}"):
        k = w.strip().lower()
        if k and k not in seen:
            seen.add(k)
            parts.append(w.strip())
    user = re.sub(r"\s+", " ", ", ".join(parts)).strip(" ,")
    prof = _style_match(user)
    # lean = locked to a linked song whose genre was only GUESSED: the genre profile's instrument words (e.g. boom bap's
    # "jazzy sampled chords, vinyl crackle") would fight the song's own sound - keep just the genre name + the song's mix
    parts = [c for c, _, _, _f in prof[:2]] if not lean else []
    fams = [f for _, _, _, f in prof[:2]]
    if "hiphop" in fams and "electronic" not in fams:
        # at 110-130 BPM the model otherwise slips into a house four-on-the-floor kick
        parts.append("half-time hip hop drum groove, kick not on every beat, no four-on-the-floor")
    boosters = [] if lean else [desc for kw, desc in INSTRUMENT_PROFILES.items() if re.search(rf"(?i)\b{re.escape(kw)}\b", str(tags or ""))]
    parts += boosters[:2]
    parts.append(user)
    parts.append(_gs.production_from_profile(ref_prof) if ref_prof else PRODUCTION_TAIL)
    return ", ".join(p for p in parts if p)

def _style_bpm(genre, tags) -> float:
    prof = _style_match(f"{genre or ''} {tags if isinstance(tags, str) else ' '.join(map(str, tags or []))}")
    rhythm = [b for _, b, r, _f in prof if r]
    return float(rhythm[0] if rhythm else prof[0][1] if prof else 100)

REMIX_STRENGTH = {"swap": 0.9, "restyle": 0.8}   # how closely remixes follow the original song (0-1)
LINK_STRENGTH = 0.6   # 'like <link>': very similar - full original backing as the guide, its tempo + key (0.72 = lock notes)


# ---------- the rest of the studio lives in studio_parts/ (one shared namespace, loaded in order) ----------
# 9,000 lines in one file were too much to read, so the studio is split into chapters (studio_parts/01_... 13_...).
# They all run inside THIS module, in order, exactly as if they were still one file: names are shared, and
# `import studio_mcp as S` reaches everything. Each part is compiled once and cached in __pycache__ like a normal
# import, and error messages name the part file and its real line.
def _load_parts():
    import glob as _glob
    import importlib.machinery as _ilm
    _dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studio_parts")
    _parts = sorted(_glob.glob(os.path.join(_dir, "[0-9][0-9]_*.py")))
    if len(_parts) != STUDIO_PARTS:
        raise ImportError(f"studio_parts next to {__file__} has {len(_parts)} of {STUDIO_PARTS} parts - "
                          f"the studio's code is incomplete (copy the whole studio folder again)")
    for _p in _parts:
        _name = "studio_mcp_part_" + os.path.basename(_p)[:-3]
        exec(_ilm.SourceFileLoader(_name, _p).get_code(_name), globals())


STUDIO_PARTS = 13
_load_parts()


if __name__ == "__main__":
    import atexit
    _tie_children_to_studio()      # the music server closes with Bionic
    atexit.register(_stop_ace15)
    _warm_up_ace15()               # the music server opens with Bionic
    threading.Thread(target=_startup_health, daemon=True).start()   # self-check + self-update in the background
    if _slib() is not None:
        threading.Thread(target=_slib().ensure_built, daemon=True).start()   # studio-made keys/synths: once, if missing
    if _cr is not None:
        _cr.warm_up_in_background()  # load the AI critic (CPU) so the first check is fast
    threading.Thread(target=_portable_copy_refresh, daemon=True).start()   # a recent copy of the studio on D:
    mcp.run()
