"""Which graphics card is here, and what that means: Setup picks the PyTorch with it, the studio asks it before slow work.

New beats need no card. Splitting a song into its parts (remixes, instrument swaps, "beat like a song") runs on an NVIDIA card in a minute or so; on the
processor a simpler separator does it, in about the song's own length or a few times that. Only the standard library is used here: Setup runs this before anything is installed."""
import os
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
#  GB: free space while installing (fat: on a FAT32 / exFAT drive, where the environments can't share files), what stays in use, what is downloaded
SIZE = {True: {"need": "18", "fat": "25", "after": "8.5", "load": "9"}, False: {"need": "16", "fat": "18", "after": "6", "load": "7"}}
NO_CARD = "beats work and take about 3 minutes or more each; remixes and instrument swaps about 5 to 20 minutes"


def _run(cmd, wait=30):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=wait, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def windows_cards() -> list:
    """[(name, hardware id)] of the display adapters Windows lists; [] when it can't be asked."""
    try:
        import ctypes
        from ctypes import wintypes as W

        class Dev(ctypes.Structure):
            _fields_ = [("cb", W.DWORD), ("DeviceName", W.WCHAR * 32), ("DeviceString", W.WCHAR * 128), ("StateFlags", W.DWORD), ("DeviceID", W.WCHAR * 128), ("DeviceKey", W.WCHAR * 128)]
        out, i = [], 0
        while True:
            d = Dev()
            d.cb = ctypes.sizeof(d)
            if not ctypes.windll.user32.EnumDisplayDevicesW(None, i, ctypes.byref(d), 0):
                return out
            if d.DeviceID.upper().startswith("PCI") and (d.DeviceString, d.DeviceID) not in out:      # (one card is listed once per output)
                out.append((d.DeviceString, d.DeviceID))
            i += 1
    except Exception:
        return []


def too_old(name: str) -> bool:
    """An NVIDIA card that never got a driver new enough for PyTorch (GeForce 8 to 700, except the GTX 745 / 750)."""
    return bool(re.search(r"(?i)geforce (?:gtx? ?|gts ?)?(?:[2-6]\d\d|7(?!45\b|50\b)\d\d|[89]\d00)m?x?\b|quadro (?:k(?!620|1200|2200)|\d00)\d*", name or ""))


def find(wait: int = 30) -> dict:
    """state: "ok" (torch = the PyTorch build for its driver), "none" (no NVIDIA card), "old" (too_old) - both use the processor's PyTorch - or
    "driver" (an NVIDIA card that only needs a newer or repaired driver; why = what to do)."""
    r = {"state": "none", "name": "", "vram_gb": 0.0, "driver": "", "cuda": 0.0, "torch": "cpu", "why": "", "busy": False}
    smi = shutil.which("nvidia-smi") or os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "nvidia-smi.exe")
    line = head = ""
    try:
        line = (_run([smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"], wait=wait).stdout or "").strip()
        head = _run([smi], wait=wait).stdout or ""
    except subprocess.TimeoutExpired:
        r["busy"] = True
    except Exception:
        pass
    part = [x.strip() for x in (line.splitlines() or [""])[0].split(",")]
    if len(part) < 3:
        cards = windows_cards()
        nv = [n for n, i in cards if "VEN_10DE" in i.upper()]
        r["name"] = (nv or [n for n, _i in cards] or [""])[0]
        if nv and too_old(nv[0]):
            r["state"] = "old"
        elif nv or r["busy"]:
            r.update(state="driver", why="an NVIDIA graphics card was found, but its driver doesn't answer - install or update the NVIDIA driver (nvidia.com/drivers) and try again.")
        return r
    name, mem, drv = part[:3]
    m = re.search(r"CUDA(?: UMD| Driver)? Version\s*:?\s*([\d]+\.[\d]+)", head, re.I)
    cuda = float(m.group(1)) if m else 0.0
    m = re.match(r"\d+(\.\d+)?", drv)
    dmaj = float(m.group(0)) if m else 0.0
    if not cuda and dmaj:                       # some drivers print no readable CUDA line: the driver number tells it too
        cuda = 13.0 if dmaj >= 580 else 12.6 if dmaj >= 560 else 0.0
    try:
        r["vram_gb"] = round(float(mem) / 1024, 1)
    except ValueError:
        pass
    r.update(name=name, driver=drv, cuda=cuda)
    if cuda >= 13.2 and dmaj >= 590:
        r.update(state="ok", torch="cu132")
    elif cuda >= 12.6:
        r.update(state="ok", torch="cu126")
    elif too_old(name):
        r["state"] = "old"
    else:
        r.update(state="driver", why=f"the NVIDIA driver {drv} is too old for the studio (needs 560 or newer). Update it from nvidia.com/drivers, then run again.")
    return r


# ---------------------------------------------------------------- for the installed studio
_KNOWN = {}      # asked once per start


def torch_build(folder: str = HERE) -> str:
    """"cuda" or "cpu": the PyTorch that takes songs apart, read from its version file ("" when there is none)."""
    for env in (".sep_venv", ".venv"):
        try:
            with open(os.path.join(folder, env, "Lib", "site-packages", "torch", "version.py"), encoding="utf-8") as fh:
                m = re.search(r"(?m)^cuda\b[^=\n]*=\s*(\S+)", fh.read())
            return "cuda" if m and m.group(1) != "None" else "cpu"
        except OSError:
            continue
    return ""


def has_card() -> bool:
    """Can the studio use an NVIDIA card right now?"""
    if "card" not in _KNOWN:
        hidden = os.environ.get("CUDA_VISIBLE_DEVICES", "0").strip() in ("", "-1")
        g = {} if hidden or torch_build() == "cpu" else find(5)
        if g.get("busy"):                       # no answer in time: a busy card, not a missing one (and asked again next time)
            return True
        _KNOWN["card"] = g.get("state") == "ok"
    return _KNOWN["card"]
