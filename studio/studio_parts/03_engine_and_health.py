"""MooNxShaDoOW's Beat Lab - studio part 03: the old ACE-Step engine (retired), the health check, generation logs.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
import json as _json, urllib.request as _ureq, urllib.parse as _uparse

_ACE15_PROC = None
ACE15_ENV = {"ACESTEP_CONFIG_PATH": "acestep-v15-turbo", "ACESTEP_INIT_LLM": "false",
             "ACESTEP_NO_INIT": "false", "ACESTEP_DOWNLOAD_SOURCE": "huggingface", "LANGUAGE": "en"}

def _tie_children_to_studio() -> None:
    """Windows: put this studio process in a job that kills every child (ACE server, Demucs, FFmpeg)
    when the studio exits - also when Bionic is closed or crashes."""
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

def _stop_ace15() -> None:
    p = _ACE15_PROC
    if p is not None and p.poll() is None:
        try:
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, timeout=15)
        except Exception:
            try: p.kill()
            except Exception: pass

_HEALTH = {"warns": [], "shown": False}


def _startup_health() -> None:
    """In the background when the app starts: keep yt-dlp fresh (YouTube breaks old versions) and run the doctor.
    Problems are shown once, on the first reply."""
    try:
        time.sleep(60)   # let the music server and the critic load first
        try:
            v = subprocess.run([YTDLP, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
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
                    r = subprocess.run([uv_, "pip", "install", "--upgrade", "yt-dlp[default]", "--python", py],
                                       capture_output=True, text=True, timeout=600, env=env_)
                else:
                    subprocess.run([py, "-m", "ensurepip", "--upgrade"], capture_output=True, text=True, timeout=300)
                    r = subprocess.run([py, "-m", "pip", "install", "-U", "yt-dlp[default]"], capture_output=True, text=True, timeout=600)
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


ACE_RETIRED = True   # MooNxShaDoOW 17 Dec, "ace out": the composer + real instruments make everything; the AI server never starts


def _warm_up_ace15() -> None:
    """(retired) The old AI music server is never started any more."""
    return None

def _http_json(method: str, path: str, body=None, timeout=30):
    data = _json.dumps(body).encode("utf-8") if body is not None else None
    req = _ureq.Request(ACE15_URL + path, data=data, method=method, headers={"Content-Type": "application/json"})
    with _ureq.urlopen(req, timeout=timeout) as r:
        return _json.loads(r.read().decode("utf-8"))

def _ace15_up(wait_sec: int = 0) -> bool:
    """True if the ACE-Step 1.5 server answers. Starts it (once) if installed and wait_sec > 0.
    Retired (ACE_RETIRED): always False - nothing in the studio may start or use it."""
    global _ACE15_PROC
    if ACE_RETIRED:
        return False
    try:
        _http_json("GET", "/health", timeout=3)
        return True
    except Exception:
        pass
    if wait_sec <= 0 or not os.path.exists(os.path.join(ACE15_DIR, "pyproject.toml")) or not os.path.exists(ACE15_UV):
        return False
    if _ACE15_PROC is None or _ACE15_PROC.poll() is not None:
        os.makedirs(LOG_DIR, exist_ok=True)
        lp = os.path.join(LOG_DIR, "acestep15_server.log")
        try:   # keep the log small: past 5 MB the current one becomes .old.log (one generation kept)
            if os.path.getsize(lp) > 5_000_000:
                os.replace(lp, lp[:-4] + ".old.log")
        except OSError:
            pass
        log = open(lp, "a", encoding="utf-8")
        env = dict(os.environ, **ACE15_ENV)   # one music model on the GPU; env wins over .env
        _ACE15_PROC = subprocess.Popen([ACE15_UV, "run", "acestep-api"], cwd=ACE15_DIR, stdout=log, stderr=subprocess.STDOUT,
                                       env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    t0 = time.time()
    while time.time() - t0 < wait_sec:
        time.sleep(3)
        try:
            _http_json("GET", "/health", timeout=3)
            return True
        except Exception:
            if _ACE15_PROC.poll() is not None:
                return False
    return False

def _ace15_key(key: str) -> str:
    m = re.match(r"\s*([A-Ga-g][#b]?)\s*(major|minor|maj|min|m)?", str(key))
    if not m:
        return ""
    q = (m.group(2) or "major").lower()
    return f"{m.group(1).upper()} {'Minor' if q in ('minor', 'min', 'm') else 'Major'}"

def _ace15_generate(out_wav: str, seed: int, task: str, prompt: str, audio_duration: float,
                    ref_audio_input: str = "", ref_audio_strength: float = 0.0, repaint_src: str = "",
                    repaint_span=None, **_) -> None:
    """One generation on the ACE-Step 1.5 server; writes out_wav."""
    m = re.match(r"\s*(\d+)\s*bpm,\s*([^,]+),", prompt)
    body = {
        "prompt": prompt, "lyrics": "[Instrumental]", "audio_duration": float(audio_duration),
        "inference_steps": ACE15_STEPS, "batch_size": 1, "audio_format": "wav",
        "use_random_seed": False, "seed": int(seed), "thinking": False,
        "time_signature": "4", "infer_method": "ode",
    }
    if m:
        body["bpm"] = int(m.group(1))
        body["key_scale"] = _ace15_key(m.group(2))
        body["prompt"] = prompt[m.end():].strip(" ,")   # tempo/key go in as settings; caption = the sound
    if task == "repaint" and repaint_src and repaint_span:
        # re-render ONLY this stretch; the rest of the take is kept, blended at the edges
        body.update({"task_type": "repaint", "src_audio_path": os.path.abspath(repaint_src),
                     "repainting_start": float(repaint_span[0]), "repainting_end": float(repaint_span[1]),
                     "repaint_mode": "balanced", "repaint_strength": 0.7, "repaint_wav_crossfade_sec": 0.12})
    elif task == "audio2audio" and ref_audio_input:
        body.update({"task_type": "cover", "src_audio_path": os.path.abspath(ref_audio_input),
                     "audio_cover_strength": float(max(0.05, min(1.0, ref_audio_strength)))})
    else:
        body["task_type"] = "text2music"
    qm = _quality_model() if _QUALITY["on"] else ""
    _cool_down()
    if qm:
        # swap FIRST: the quality model replaces turbo (and the memory turbo still holds), THEN measure what is really free
        # No free-memory gate: nvidia-smi counts the music server's REUSABLE cache as used (it showed 1.8 GB "free" while
        # the server itself had 9.7 GB). The server guards itself (CPU offload, one model part at a time, tiled decode);
        # the studio adds cool-down pauses, at most 1 remake, and logs the GPU peak in every report.
        _ace15_use(qm)
    if qm:
        body.update({"inference_steps": QUALITY_STEPS, "guidance_scale": QUALITY_CFG})
        _STAGE["quality_model"] = qm
    else:
        _ace15_use(TURBO_MODEL)
    body["_model"] = qm or TURBO_MODEL   # remembered for a self-healing retry
    _ace15_run(body, out_wav)

class _ServerTrouble(RuntimeError):
    """The music server died or froze - the studio restarts it and tries again."""


def _ace15_restart(why: str) -> bool:
    """Self-healing: stop the frozen/crashed music server and start a fresh one."""
    global _CUR_MODEL
    _stop_ace15()
    _CUR_MODEL = None
    time.sleep(3)
    ok = _ace15_up(wait_sec=300)
    _FIXES_PRE.append(f"self-healing: the music server {why} - restarted it and tried again")
    _STAGE.setdefault("self_heal", []).append(why)
    return ok


def _ace15_run(body: dict, out_wav: str) -> None:
    """Submit one task, wait for it, save the audio. A crash or freeze of the server -> restart it + one retry."""
    try:
        return _ace15_run_once(body, out_wav)
    except _ServerTrouble as e:
        if not _ace15_restart(str(e)):
            raise RuntimeError(f"the music server {e} and did not come back - see {os.path.join(LOG_DIR, 'acestep15_server.log')}")
        model = body.get("_model")
        if model:
            _ace15_use(model)
        return _ace15_run_once(body, out_wav)


def _ace15_run_once(body: dict, out_wav: str) -> None:
    """Submit one task to the ACE-Step 1.5 server, wait for it, save the audio to out_wav."""
    body = {k: v for k, v in body.items() if not k.startswith("_")}
    try:
        resp = _http_json("POST", "/release_task", body, timeout=60)
    except Exception as e:
        raise _ServerTrouble(f"did not answer ({str(e)[-60:]})")
    task_id = (resp.get("data") or {}).get("task_id")
    if not task_id:
        raise RuntimeError(f"ACE-Step 1.5 refused the task: {resp.get('error') or resp}")
    t0 = time.time()
    peak = [0.0, 0.0]   # GPU memory (GB) and temperature (C) while the model works -> in the take's report
    n = 0
    fails = 0
    my_id = getattr(_CUR_JOB, "id", 0)
    while True:
        time.sleep(2)
        n += 1
        _checkpoint(my_id)   # stopped in the chat -> stop waiting (the server finishes its ~30 s task on its own)
        if n % 3 == 0:
            g = _gpu_stats()
            if g:
                peak[0], peak[1] = max(peak[0], g[0]), max(peak[1], g[2])
                _STAGE["gpu_peak"] = {"vram_gb": round(peak[0], 1), "of_gb": round(g[1], 1), "temp_c": int(peak[1])}
        try:
            q = _http_json("POST", "/query_result", {"task_id_list": [task_id]}, timeout=30)
            fails = 0
        except Exception as e:
            fails += 1
            if fails >= 6 or (_ACE15_PROC is not None and _ACE15_PROC.poll() is not None):
                raise _ServerTrouble(f"stopped answering ({str(e)[-60:]})")
            continue
        item = (q.get("data") or [{}])[0]
        st = item.get("status")
        stall = 900 if int(body.get("inference_steps") or 8) > 8 else 420   # far longer than a normal take
        if st not in (1, 2) and time.time() - t0 > stall:
            raise _ServerTrouble(f"froze (no result after {stall // 60} min)")
        if st == 1:
            res = item.get("result")
            res = _json.loads(res) if isinstance(res, str) else res
            f = (res[0] if isinstance(res, list) else res)["file"]
            url = f if f.startswith("http") else (ACE15_URL + f if f.startswith("/v1/audio") else f"{ACE15_URL}/v1/audio?path={_uparse.quote(f, safe='')}")
            with _ureq.urlopen(url, timeout=120) as r, open(out_wav, "wb") as fh:
                shutil.copyfileobj(r, fh)
            try:   # the server keeps its own copy of every result: remove it (same PC)
                srv_path = _uparse.unquote(_uparse.parse_qs(_uparse.urlparse(url).query).get("path", [""])[0])
                if srv_path and os.path.isfile(srv_path) and srv_path.lower().endswith((".wav", ".mp3", ".flac")):
                    os.remove(srv_path)
            except Exception:
                pass
            _log_raw_generation(body, out_wav)
            return
        if st == 2:
            raise RuntimeError(f"ACE-Step 1.5 task failed: {str(item.get('result'))[:300]}")
        if time.time() - t0 > 1800:
            raise RuntimeError("ACE-Step 1.5 task timed out after 30 minutes")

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
    Everything needed to see WHAT to fix: prompt, raw model output, repairs, hooks, measurements, full critique."""
    try:
        os.makedirs(REPORT_DIR, exist_ok=True)
        chk_small = {k: v for k, v in (chk or {}).items() if k not in ("click_times",)}
        rep = {
            "time": _stamp(), "mode": mode, "file": os.path.basename(mp3), "kept": kept,
            "note": note.strip(), "engine": _engine_name(), "request": request,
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

def _log_raw_generation(body: dict, wav: str) -> None:
    """Diagnostics: tone/width of what ACE-Step produced BEFORE our stem split + mastering.
    One line per generation in logs/generation_log.txt (tiny text file, no audio kept)."""
    try:
        r = _tc.analyze_track(wav, None, FFMPEG, FFPROBE)
        cap = str(body.get("prompt") or body.get("caption") or "")[:400].replace("\n", " ")
        line = (f"{_stamp()} task={body.get('task_type', 'text2music')} "
                f"width={r.get('width', 0):.2f} bass={r.get('bass_share', 0):.2f} high={r.get('high_share', 0):.3f} "
                f"lufs={r.get('lufs')} | {cap}\n")
        _STAGE["raw"] = {"task": body.get("task_type", "text2music"), "width": r.get("width"), "bass": r.get("bass_share"),
                         "high": r.get("high_share"), "lufs": r.get("lufs"), "steadiness": r.get("steadiness")}
        _STAGE["caption"] = str(body.get("prompt") or "")[:600]
        _STAGE["settings"] = {k: body.get(k) for k in ("bpm", "key_scale", "seed", "inference_steps", "audio_duration",
                                                        "audio_cover_strength", "task_type")}
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, "generation_log.txt"), "a", encoding="utf-8") as fh:
            fh.write(line)
    except Exception:
        pass

COMPLETE_MODEL = "acestep-v15-base"
_TRACK_RULES = [
    (r"synthwave|retrowave|80s|synth|edm|house|techno", ["synth", "keyboard"]),
    (r"rock|metal|punk|grunge|guitar", ["guitar"]),
    (r"arabic|oud|qanun|ney|darbuka|khaleeji|maqam|oriental", ["strings", "percussion", "woodwinds"]),
    (r"slavic|balalaika|domra|bayan|accordion|folk", ["strings", "keyboard"]),
    (r"jazz|soul|r&b|rnb|funk|g-?funk", ["keyboard", "brass"]),
    (r"orchestral|cinematic|epic|strings", ["strings", "brass"]),
    (r"trap|drill|hip ?hop|rap|808|boom ?bap|lo-?fi", ["synth", "keyboard"]),
    (r"pop|dance", ["synth", "keyboard"]),
    (r"country|bluegrass|banjo", ["guitar", "strings"]),
]

def _tracks_for(style_text: str, with_drums: bool) -> list:
    picked = []
    for pat, tracks in _TRACK_RULES:
        if re.search(rf"(?i)\b({pat})", style_text):
            picked += [t for t in tracks if t not in picked]
    picked = picked[:3] or ["keyboard", "synth"]
    return (["drums"] if with_drums else []) + ["bass"] + picked

def _ace15_complete(out_wav: str, seed: int, src_audio: str, tracks: list, caption: str,
                    bpm: int, key: str, duration: float) -> None:
    """ACE-Step 1.5 'complete' (base model): build the listed instrument tracks AROUND the given audio, in its timing."""
    body = {
        "task_type": "complete",
        "instruction": f"Complete the input track with {', '.join(tracks)}:",
        "src_audio_path": os.path.abspath(src_audio), "prompt": caption, "lyrics": "",
        "bpm": int(bpm), "key_scale": _ace15_key(key), "time_signature": "4", "audio_duration": float(duration),
        "inference_steps": 40, "guidance_scale": 7.0, "batch_size": 1, "audio_format": "wav",
        "use_random_seed": False, "seed": int(seed), "thinking": False, "infer_method": "ode",
    }
    _ace15_use(COMPLETE_MODEL)
    body["_model"] = COMPLETE_MODEL
    _ace15_run(body, out_wav)

TURBO_MODEL = "acestep-v15-turbo"
_CUR_MODEL = None


def _quality_model() -> str:
    """SFT = ACE-Step's highest-quality 2B model (add_best_quality.bat downloads it); otherwise the base model."""
    for m in ("acestep-v15-sft", COMPLETE_MODEL):
        if os.path.isdir(os.path.join(ACE15_DIR, "checkpoints", m)):
            return m
    return ""

def _complete_available() -> bool:
    """Base model downloaded? (it is loaded only when a remix needs it, to keep VRAM free)"""
    return os.path.isdir(os.path.join(ACE15_DIR, "checkpoints", COMPLETE_MODEL)) and _ace15_up(wait_sec=240)

def _ace15_use(model: str) -> None:
    """Keep ONE music model on the GPU: switch the server's slot 1 to `model` if it isn't loaded already."""
    global _CUR_MODEL
    try:   # ask every time: the server may have been restarted since the last swap
        d = _http_json("GET", "/v1/models", timeout=10).get("data") or {}
        _CUR_MODEL = d.get("default_model") or _CUR_MODEL or TURBO_MODEL
    except Exception:
        _CUR_MODEL = _CUR_MODEL or TURBO_MODEL
    if _CUR_MODEL == model:
        return
    _http_json("POST", "/v1/init", {"model": model, "slot": 1, "init_llm": False}, timeout=900)
    _CUR_MODEL = model

_CUR_JOB = threading.local()


def _generate_checked(out_wav: str, seed_val: int, **kw) -> int:
    """ACE-Step 1.5 (the old ACE-Step 0.2 engine was removed).
    Two attempts; raises if both fail the quality check so nothing silent is ever exported."""
    use15 = _ace15_up(wait_sec=240)
    installed15 = os.path.exists(os.path.join(ACE15_DIR, "pyproject.toml"))
    if not use15 and installed15:
        raise RuntimeError(f"the ACE-Step 1.5 server did not start (see {os.path.join(LOG_DIR, 'acestep15_server.log')}); "
                           "double-click start_acestep_server.bat and try again")
    why = ""
    for attempt in range(2):
        cur_seed = seed_val if attempt == 0 else random.randint(1, 2147483647)
        if not use15:   # the old engine (ACE-Step 0.2) was removed (MooNxShaDoOW 16 Dec)
            raise RuntimeError("the AI engine (ACE-Step 1.5) is not installed - double-click install_acestep15.bat; "
                               "the studio's composer (real instruments) needs no AI engine")
        _ace15_generate(out_wav, cur_seed, **kw)   # errors are reported, never silently swapped
        ok, why = _verify_audio_quality(out_wav)
        if ok:
            return cur_seed
    raise RuntimeError(f"generation failed the quality check twice ({why}); nothing was exported")

def _complete_checked(out_wav, seed_val, src, tracks, caption, bpm, key, dur) -> int:
    why = ""
    for attempt in range(2):
        cur_seed = seed_val if attempt == 0 else random.randint(1, 2147483647)
        _ace15_complete(out_wav, cur_seed, src, tracks, caption, bpm, key, dur)
        ok, why = _verify_audio_quality(out_wav)
        if ok:
            return cur_seed
    raise RuntimeError(f"complete-mode generation failed the quality check twice ({why}); nothing was exported")

def _engine_name() -> str:
    return "ACE-Step 1.5" if _ace15_up() else "ACE-Step 0.2"
