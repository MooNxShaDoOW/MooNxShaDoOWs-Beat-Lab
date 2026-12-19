"""Where everything is - found on ANY PC, so the studio can be exported, preserved and shared.

The studio's own folder is wherever this file lives (C:\\ai_studio on MooNxShaDoOW's PC, anywhere on another one).
Each tool / folder is looked for in this order:
  1. studio_config.json next to this file (optional - only to override a guess),
  2. an environment variable (FFMPEG, BEATS_DIR, ...),
  3. the usual places on Windows (the WinGet ffmpeg, the Desktop Windows reports, the studio's .venv, Program Files),
  4. anything on the system PATH.
Nothing here writes or moves files."""
import glob
import json
import os
import shutil
import sys

STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
CONFIG_FILE = os.path.join(STUDIO_DIR, "studio_config.json")


def _load_cfg() -> dict:
    try:
        with open(CONFIG_FILE, encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


CFG = _load_cfg()


def _first(*paths) -> str:
    return next((p for p in paths if p and os.path.exists(p)), "")


def _pick(key: str, env: str, *candidates) -> str:
    """Config -> environment -> the first candidate that exists."""
    v = CFG.get(key) or os.environ.get(env or "", "")
    if v and os.path.exists(v):
        return v
    return _first(*candidates)


# ---- folders
def _windows_desktop() -> str:
    """The Desktop as Windows itself reports it - wherever it is: OneDrive, a moved/redirected Desktop, another
    drive, another language's folder name. Nothing is assumed about OneDrive (some people remove it)."""
    if os.name != "nt":
        return ""
    try:
        import ctypes
        from ctypes import wintypes

        class _GUID(ctypes.Structure):
            _fields_ = [("a", wintypes.DWORD), ("b", wintypes.WORD), ("c", wintypes.WORD), ("d", ctypes.c_ubyte * 8)]
        g = _GUID(0xB4BFCC3A, 0xDB2C, 0x424C, (ctypes.c_ubyte * 8)(0xB0, 0x29, 0x7F, 0xE9, 0x9A, 0x87, 0xC6, 0x41))   # FOLDERID_Desktop
        p = ctypes.c_wchar_p()
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(p)) == 0:
            v = p.value
            ctypes.windll.ole32.CoTaskMemFree(p)
            return v or ""
    except Exception:
        pass
    return ""


DESK = (CFG.get("desktop") if CFG.get("desktop") and os.path.isdir(CFG.get("desktop")) else "") or _windows_desktop() \
       or _first(os.path.join(HOME, "Desktop"), os.path.join(HOME, "OneDrive", "Desktop")) or HOME
# BEATLAB_DATA (tests, portable runs): every file the studio writes goes under that one folder instead
_DATA = os.environ.get("BEATLAB_DATA", "")
BEATS_DIR = os.path.join(_DATA, "beats") if _DATA else (CFG.get("beats_dir") or os.environ.get("BEATS_DIR") or os.path.join(STUDIO_DIR, "beats"))
LOG_DIR = os.path.join(_DATA, "logs") if _DATA else (CFG.get("log_dir") or os.path.join(STUDIO_DIR, "logs"))
# backups + the always-recent portable copy: studio_config.json "backup_dir", else D:\ai_studio_backups only where that
# folder ALREADY exists (the creator's PC) - never a new folder on someone's D: drive - else next to the studio
BACKUP_DIR = CFG.get("backup_dir") or ("D:\\ai_studio_backups" if os.path.isdir("D:\\ai_studio_backups") else os.path.join(STUDIO_DIR, "_backups_portable"))
VENV_SCRIPTS = os.path.join(STUDIO_DIR, ".venv", "Scripts")
ACE15_DIR = CFG.get("ace15_dir") or os.path.join(STUDIO_DIR, "ACE-Step-1.5")
CHECKPOINTS = CFG.get("checkpoints") or os.path.join(STUDIO_DIR, "checkpoints")
SEARCH_DIRS = list(dict.fromkeys([d for d in [BEATS_DIR, os.path.join(BEATS_DIR, "stems"), DESK, os.path.join(DESK, "beats"),
                                  os.path.join(HOME, "Desktop"), os.path.join(HOME, "Downloads")] + list(CFG.get("search_dirs") or [])
                                  if d]))


# ---- tools
def _winget_ffmpeg() -> str:
    hits = glob.glob(os.path.join(HOME, "AppData", "Local", "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", "ffmpeg.exe"))
    return sorted(hits)[-1] if hits else ""


FFMPEG = _pick("ffmpeg", "FFMPEG", os.path.join(STUDIO_DIR, "runtime", "ffmpeg", "ffmpeg.exe"), _winget_ffmpeg(), shutil.which("ffmpeg") or "") or "ffmpeg"
FFMPEG_DIR = os.path.dirname(FFMPEG)
# tools that look ffmpeg up by name (the vocal separator, librosa) find the studio's own copy too (18 Dec: a fresh install
# keeps ffmpeg in runtime\ffmpeg, not on PATH, and the separator refused to start)
if FFMPEG_DIR and os.path.isdir(FFMPEG_DIR) and FFMPEG_DIR.lower() not in os.environ.get("PATH", "").lower().split(os.pathsep):
    os.environ["PATH"] = FFMPEG_DIR + os.pathsep + os.environ.get("PATH", "")
FFPROBE = _first(os.path.join(FFMPEG_DIR, "ffprobe.exe"), os.path.join(FFMPEG_DIR, "ffprobe")) or (shutil.which("ffprobe") or "ffprobe")
YTDLP = _pick("ytdlp", "YTDLP", os.path.join(VENV_SCRIPTS, "yt-dlp.exe"), shutil.which("yt-dlp") or "") or "yt-dlp"
DEMUCS_PY = _pick("python", "STUDIO_PYTHON", os.path.join(VENV_SCRIPTS, "python.exe"), sys.executable)
NODE_EXE = _pick("node", "NODE_EXE", os.path.join(STUDIO_DIR, "runtime", "node", "node.exe"),   # Setup's own portable copy
                 r"C:\Program Files\nodejs\node.exe", shutil.which("node") or "") or "node"
ACE15_UV = _pick("uv", "UV_EXE", os.path.join(HOME, ".local", "bin", "uv.exe"), shutil.which("uv") or "") \
           or os.path.join(HOME, ".local", "bin", "uv.exe")


def summary() -> dict:
    """What was found - for the health check and the export manifest."""
    return {"studio_dir": STUDIO_DIR, "beats_dir": BEATS_DIR, "log_dir": LOG_DIR, "desktop": DESK, "ffmpeg": FFMPEG,
            "ffprobe": FFPROBE, "yt-dlp": YTDLP, "python": DEMUCS_PY, "node": NODE_EXE, "ace15_dir": ACE15_DIR,
            "uv": ACE15_UV, "config_file": CONFIG_FILE if os.path.exists(CONFIG_FILE) else ""}


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--get":   # for .bat files:  python studio_paths.py --get ffmpeg
        print(summary().get(sys.argv[2], ""))
    else:
        for k, v in summary().items():
            print(f"{k:12s} {v}")
