"""MooNxShaDoOW's Beat Lab - studio part 03: the health check at the start and the reports of every take.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
import json as _json, urllib.request as _ureq, urllib.parse as _uparse

def _tie_children_to_studio() -> None:
    """Windows: put this studio process in a job that kills every child (Demucs, FFmpeg)
    when the studio exits - also when it is closed from outside or crashes."""
    if os.name != "nt":
        return
    try:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_ulonglong) for n in ("r", "w", "o", "rb", "wb", "ob")]
        class BASIC(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]
        class EXTENDED(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IO_COUNTERS),
                        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

        job = k32.CreateJobObjectW(None, None)
        info = EXTENDED()
        info.BasicLimitInformation.LimitFlags = 0x2000          # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        if k32.AssignProcessToJobObject(job, k32.GetCurrentProcess()):
            globals()["_JOB_HANDLE"] = job                         # keep it open for the studio's lifetime
    except Exception:
        pass

_HEALTH = {"warns": [], "shown": False}


def _startup_health() -> None:
    """In the background when the app starts: keep yt-dlp fresh (YouTube breaks old versions) and run the doctor.
    Problems are shown once, on the first reply."""
    try:
        time.sleep(60)   # let the critic load first
        try:
            v = subprocess.run([*YTDLP_CMD, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30).stdout.strip()
            age = (time.time() - time.mktime(time.strptime(v[:10], "%Y.%m.%d"))) / 86400
        except Exception:
            age = 999
        if age > 30:
            py = os.path.join(os.path.dirname(YTDLP), "python.exe")
            if os.path.exists(py):
                # 19 Dec: the studio's Python is made by uv and has no pip - 'python -m pip' never updated anyone's yt-dlp.
                # uv updates it (like update_ytdlp.bat); pip only as a fallback
                rt_ = os.path.join(STUDIO_DIR, "runtime")
                uv_ = os.path.join(rt_, "uv.exe")
                if os.path.exists(uv_):
                    pyd_ = os.path.join(rt_, "uv_python")
                    if os.path.isfile(os.path.join(rt_, "python_dir.txt")) and os.environ.get("LOCALAPPDATA"):   # FAT32 / exFAT
                        pyd_ = os.path.join(os.environ["LOCALAPPDATA"], "MooNxShaDoOWsBeatLab", "uv_python")   # drive (Setup.bat)
                    env_ = dict(os.environ, UV_PYTHON_INSTALL_DIR=pyd_,
                                UV_CACHE_DIR=os.path.join(rt_, "uv_cache"), UV_LINK_MODE="copy", UV_NATIVE_TLS="1")
                    # only the downloader itself (its libraries stay at the tested versions), and only a release that has been out for three days
                    day_ = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3 * 86400))
                    r = subprocess.run([uv_, "pip", "install", "--upgrade-package", "yt-dlp", "--upgrade-package", "yt-dlp-ejs",
                                        "--exclude-newer", day_, "yt-dlp[default]", "--python", py],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, env=env_)
                else:
                    subprocess.run([py, "-m", "ensurepip", "--upgrade"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
                    r = subprocess.run([py, "-m", "pip", "install", "-U", "--upgrade-strategy", "only-if-needed", "yt-dlp[default]"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
                with open(os.path.join(LOG_DIR, "ytdlp_update.log"), "w", encoding="utf-8") as fh:
                    fh.write(r.stdout[-3000:] + "\n" + r.stderr[-2000:])
                if r.returncode == 0:
                    _HEALTH["warns"].append("updated the YouTube downloader by itself (it was over 30 days old)")
        rep_ = studio_doctor()
        with open(os.path.join(LOG_DIR, "health.txt"), "w", encoding="utf-8") as fh:
            fh.write(_stamp() + "\n" + rep_)
        _HEALTH["warns"] += [l[5:] for l in rep_.splitlines() if l.startswith("WARN")]
    except Exception as e:
        _HEALTH["warns"].append(f"start-up check failed ({str(e)[-60:]})")


REPORT_DIR = os.path.join(LOG_DIR, "reports")
_STAGE = {}   # facts collected while a take is made (raw output, tone fix, timings, caption...)

def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x

def _write_report(mp3: str, mode: str, request: dict, chk: dict, ev: dict, kept: bool, note: str = "") -> None:
    """Detailed per-take report for diagnosis: logs/reports/<time>_<file>.json + one line in logs/critique_log.jsonl.
    Everything needed to see WHAT to fix: request, repairs, hooks, measurements, full critique."""
    try:
        os.makedirs(REPORT_DIR, exist_ok=True)
        chk_small = {k: v for k, v in (chk or {}).items() if k not in ("click_times",)}
        rep = {
            "time": _stamp(), "mode": mode, "file": os.path.basename(mp3), "kept": kept,
            "note": note.strip(), "engine": "the studio composer + real instruments (no AI audio)", "request": request,
            "generation": dict(_STAGE),
            "auto_fixes": list(_FIXES),
            "measurements": chk_small,
            "click_times": [round(float(t), 2) for t in (chk or {}).get("click_times", [])][:20],
            "critique": {k: ev.get(k) for k in ("verdict", "score10", "score", "opinion", "problems", "works", "lines", "tips", "listened")},
        }
        name = f"{time.strftime('%Y%m%d_%H%M%S')}_{os.path.splitext(os.path.basename(mp3))[0][:60]}.json"
        with open(os.path.join(REPORT_DIR, name), "w", encoding="utf-8") as fh:
            _json.dump(_jsonable(rep), fh, indent=1)
        line = {"time": rep["time"], "mode": mode, "file": rep["file"], "kept": kept,
                "verdict": ev.get("verdict"), "score10": ev.get("score10"),
                "problems": [p[0] for p in ev.get("problems", [])],
                "lufs": chk_small.get("lufs"), "true_peak": chk_small.get("true_peak"), "width": chk_small.get("width"),
                "bass": chk_small.get("bass_share"), "hook_lift_db": chk_small.get("hook_lift_db"),
                "clicks": chk_small.get("clicks"), "raw": _STAGE.get("raw"), "tone_fix": _STAGE.get("tone_fix"),
                "family": _STAGE.get("family"), "mix_notes": next((l for l in ev.get("lines", []) if l.startswith("mix vs ")), ""),
                "panel": [[p_[0], p_[1]] for p_ in ev.get("panel", [])],
                "adapt": {k: v for k, v in _ADAPT.items() if k in ("high_db", "low_db", "verse_gain", "lock_plus", "auditions_plus", "verse_mel")}}
        lp = os.path.join(LOG_DIR, "critique_log.jsonl")
        with open(lp, "a", encoding="utf-8") as fh:
            fh.write(_json.dumps(_jsonable(line)) + "\n")
        try:   # keep the newest 2000 lines (it is read on every take)
            if os.path.getsize(lp) > 2_000_000:
                with open(lp, encoding="utf-8") as fh:
                    keep = fh.read().splitlines()[-2000:]
                with open(lp + ".tmp", "w", encoding="utf-8") as fh:
                    fh.write("\n".join(keep) + "\n")
                os.replace(lp + ".tmp", lp)
        except OSError:
            pass
        files = sorted(os.listdir(REPORT_DIR))   # keep the newest 300 reports (a few MB at most)
        for f in files[:-300]:
            try:
                os.remove(os.path.join(REPORT_DIR, f))
            except OSError:
                pass
    except Exception as e:
        _warn(f"report not written ({str(e)[-80:]})")


_CUR_JOB = threading.local()
