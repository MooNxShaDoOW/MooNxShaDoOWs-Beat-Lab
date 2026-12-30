"""How much the Beat Lab may do at once on THIS PC, right now (22 Dec, MooNxShaDoOW: "make it fast - but it depends on each
user's PC, and some PCs are already under heavy load").

Asked before every beat, so it follows the PC's load as it changes:
  * what the PC has: CPU cores, total and free memory
  * how busy it is now: CPU use over a short moment, free memory
  * the Performance setting: Light never does two things at once; Balanced / Best quality do when the PC has room
The answer only changes how many things run side by side - never what is made: the beats are the same either way.
No extra packages: Windows' own counters through ctypes (psutil isn't installed), /proc on Linux."""
import os
import time

_LAST = {}


def full_speed(on=True) -> bool:
    """Windows moves a program without a window of its own to the slow, thrifty cores of a processor that has two kinds, whatever its priority is.
    on: this program may use all of them (the same beat took 49 s instead of 92 to 100); off: Windows decides again.
    What the user is doing still comes first: that is the priority's job, and it stays as it is. -> did Windows take it?"""
    if os.name != "nt":
        return False
    try:
        import ctypes

        class _Power(ctypes.Structure):
            _fields_ = [("Version", ctypes.c_ulong), ("ControlMask", ctypes.c_ulong), ("StateMask", ctypes.c_ulong)]
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        p = _Power(1, 1 if on else 0, 0)                                      # 1: "execution speed" is decided here, 0: and it is not held back
        return bool(k.SetProcessInformation(ctypes.c_void_p(k.GetCurrentProcess()), 4, ctypes.byref(p), ctypes.sizeof(p)))
    except Exception:                                                         # (Windows before 10 doesn't know it)
        return False


def _mem_gb():
    """(total GB, free GB) or (None, None)."""
    try:
        if os.name == "nt":
            import ctypes

            class _MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = _MS()
            m.dwLength = ctypes.sizeof(_MS)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                return m.ullTotalPhys / 2 ** 30, m.ullAvailPhys / 2 ** 30
        else:
            info = {}
            with open("/proc/meminfo") as fh:
                for line in fh:
                    k, v = line.split(":", 1)
                    info[k] = float(v.split()[0]) / 2 ** 20
            return info.get("MemTotal"), info.get("MemAvailable")
    except Exception:
        pass
    return None, None


def _cpu_times():
    """(idle, total) since boot, all cores together."""
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        i_, k_, u_ = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(i_), ctypes.byref(k_), ctypes.byref(u_)):
            raise OSError("GetSystemTimes")
        f = lambda t: (t.dwHighDateTime << 32) | t.dwLowDateTime
        idle, kern, user = f(i_), f(k_), f(u_)
        return idle, kern + user                                   # kernel time already includes idle
    with open("/proc/stat") as fh:
        v = [float(x) for x in fh.readline().split()[1:]]
    return v[3] + (v[4] if len(v) > 4 else 0.0), sum(v)


def cpu_busy(sample_s: float = 0.4):
    """How busy the whole PC's CPU is right now, 0..1 (None if it can't be read)."""
    try:
        i0, t0 = _cpu_times()
        time.sleep(sample_s)
        i1, t1 = _cpu_times()
        dt = t1 - t0
        return None if dt <= 0 else max(0.0, min(1.0, 1.0 - (i1 - i0) / dt))
    except Exception:
        return None


def gpu_temp():
    """The NVIDIA card's temperature in C (nvidia-smi ships with every NVIDIA driver), None if it can't be read.
    (Windows gives normal apps no reliable CPU temperature without admin rights - the CPU is protected by the load
    checks instead: low priority, and backing off when the PC is busy.)"""
    import subprocess
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=4,
                           creationflags=0x08000000 if os.name == "nt" else 0)          # no console window
        vals = [float(v) for v in r.stdout.split() if v.strip().replace(".", "", 1).isdigit()]
        return max(vals) if vals else None
    except Exception:
        return None


def gpu_load():
    """(how busy the NVIDIA card is in %, free video memory in MB) - (None, None) when it can't be read (AMD, Intel, no card)."""
    import subprocess
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.free", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=4,
                           creationflags=0x08000000 if os.name == "nt" else 0)
        a, b = r.stdout.strip().splitlines()[0].split(",")
        return float(a), float(b)
    except Exception:
        return None, None


def gpu_taken(max_busy: float = 60.0, min_free_mb: float = 1500.0) -> str:
    """Why an EXTRA model shouldn't start on the graphics card right now (a game is running), "" when there's room.
    Looks twice: the studio's own last step can still show for a moment."""
    for i in range(2):
        busy, free = gpu_load()
        if busy is None or (busy < max_busy and free >= min_free_mb):
            return ""
        if i == 0:
            time.sleep(1.0)
    return f"the graphics card is busy ({busy:.0f}%, {free / 1024:.1f} GB free)"


GPU_HOT = 80.0      # from here: one thing at a time
GPU_COOL = 75.0     # a cool-down pause waits for this


def cool_down(max_wait_s: float = 45.0, stop=None) -> float:
    """Before a beat: if the graphics card is hot (80 C+), wait until it's under 75 C (at most max_wait_s).
    -> seconds waited. stop(): called every few seconds (the Stop button)."""
    t = gpu_temp()
    if t is None or t < GPU_HOT:
        return 0.0
    t0 = time.time()
    while time.time() - t0 < max_wait_s:
        if stop is not None:
            stop()
        time.sleep(3.0)
        t = gpu_temp()
        if t is None or t < GPU_COOL:
            break
    return time.time() - t0


def plan(profile: str = "balanced") -> dict:
    """-> {"workers": takes rendered side by side (1 = one at a time), "prefetch": the next beat may start while this one
    is mastered, "why": one line for the report when the PC held it back}. Never raises."""
    cores = os.cpu_count() or 2
    total, free = _mem_gb()
    busy = cpu_busy()
    why = []
    workers, prefetch = 2, True
    if profile == "light":
        workers, prefetch = 1, False
    if cores < 6:
        workers, prefetch = 1, False
        why.append(f"{cores} CPU threads")
    if free is not None and free < 3.0:                            # two renders at once need ~1.5 GB
        workers, prefetch = 1, False
        why.append(f"only {free:.1f} GB memory free")
    elif free is not None and free < 5.0:
        prefetch = False
    if busy is not None and busy > 0.6:                            # a game, a render, a big download...
        workers, prefetch = 1, False
        why.append(f"the PC is busy ({busy * 100:.0f}% CPU)")
    gt = gpu_temp()
    if gt is not None and gt >= GPU_HOT:                           # a hot graphics card: no extra load on top
        workers, prefetch = 1, False
        why.append(f"the graphics card is hot ({gt:.0f} C)")
    out = {"workers": workers, "prefetch": prefetch, "cores": cores, "ram_free_gb": None if free is None else round(free, 1),
           "ram_total_gb": None if total is None else round(total, 1), "cpu_busy": None if busy is None else round(busy, 2),
           "profile": profile, "gpu_temp": gt,
           "why": ("one step at a time - " + ", ".join(why)) if why and profile != "light" else ""}
    _LAST.clear()
    _LAST.update(out)
    return out


def fits(seconds: float, free=None) -> float:
    """The length this PC has the memory for: a long beat needs about 1.2 GB and 0.55 GB a minute (measured: 3.1 GB at 3:30, 6.5 GB at 10:00).
    Never under 5:15, so it stays the kind of beat that was asked for."""
    if free is None:
        free = _mem_gb()[1]
    if free is None or seconds <= 300.5 or free >= 1.2 + seconds * 0.0092:
        return seconds
    return min(seconds, max(315.0, (free - 1.2) / 0.0092 // 15 * 15))


def still_room(min_free_gb: float = 2.0, max_busy: float = 0.75) -> bool:
    """A quick re-check just before starting extra work in the background (the load can change mid-beat)."""
    _total, free = _mem_gb()
    if free is not None and free < min_free_gb:
        return False
    b = cpu_busy(0.2)
    return b is None or b <= max_busy
