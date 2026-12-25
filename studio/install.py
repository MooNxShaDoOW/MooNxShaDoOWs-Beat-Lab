"""MooNxShaDoOW's Beat Lab - the installer (run by the setup window, Setup.bat, with the studio's own Python).

Sets the studio up on a fresh Windows PC with an NVIDIA graphics card, inside its own folder:
  1. checks the graphics card and driver (NVIDIA only - the AI ears and the separator run on the GPU)
  2. ffmpeg (a portable build in runtime\\ffmpeg - nothing is installed into Windows)
  3. the studio's three Python environments (main, the vocal separator, the second ear) with pinned packages
  4. the AI models (the listening model, the separator models, the second ear) - downloaded once
  5. the free CC0 instruments
  6. the app window (WebView2), the Desktop / Start menu shortcut and the Installed-apps entry (with Uninstall)
  7. a final check (the studio's own tests)
Re-running it is safe: every finished step is checked and skipped. Nothing outside the studio folder is changed
(the only exceptions: the shortcut on your Desktop / Start menu and the entry in Windows' Installed apps).
Credits for the instruments, AI models and tools it downloads: CREDITS.md."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import zipfile

S = os.path.dirname(os.path.abspath(__file__))
RT = os.path.join(S, "runtime")
UV = os.path.join(RT, "uv.exe")
STATE = os.path.join(RT, "install_state.json")


def python_dir(rt=RT) -> str:
    """Where uv keeps Python: runtime\\uv_python - or, on a FAT32 / exFAT drive (no folder links; Setup.bat leaves
    runtime\\python_dir.txt as the sign), this user's AppData\\Local\\MooNxShaDoOWsBeatLab\\uv_python."""
    if os.path.isfile(os.path.join(rt, "python_dir.txt")) and os.environ.get("LOCALAPPDATA"):
        return os.path.join(os.environ["LOCALAPPDATA"], "MooNxShaDoOWsBeatLab", "uv_python")
    return os.path.join(rt, "uv_python")


# hardlink: the three environments use the same PyTorch, and Windows keeps one copy of it for all (about 6 GB less). A drive that can't link (exFAT) gets copies.
ENV = dict(os.environ, UV_PYTHON_INSTALL_DIR=python_dir(), UV_CACHE_DIR=os.path.join(RT, "uv_cache"),
           UV_LINK_MODE="hardlink", UV_NATIVE_TLS="1", PYTHONUTF8="1", HF_HUB_DISABLE_SYMLINKS_WARNING="1",
           PATH=os.path.join(RT, "ffmpeg") + os.pathsep + os.environ.get("PATH", ""))   # the separator looks ffmpeg up by name
# 25 Dec 2026: every download is one exact version, checked against its SHA-256 fingerprint before anything in it runs (a review found that this one
# didn't). Newer versions come with a new release of the Beat Lab, tested together. The fingerprints: ffmpeg from gyan.dev, Node.js from its signed release notes (nodejs.org),
# PyTorch from download.pytorch.org, everything else from PyPI (locks\\*.txt).
FFMPEG = ("9.1", "https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip",
          "b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd")
NODE = ("26.15.1", "https://nodejs.org/dist/v26.15.1/node-v26.15.1-win-x64.zip", "d2547f11d5f9b9d227c73ae32ce7c47ea9acfdf1fe77421268909c5e0c37de1e")
# PyTorch for the GPU: the build that matches the driver (cu132 = what the creator runs; cu126 for older drivers)
TORCH = {"cu132": [("torch==2.15.0+cu132", "6a8508e286b91dfd4cd47a1063f62d8d303e7178426ffbff79f074ca822fd926"),
                   ("torchaudio==2.11.1+cu132", "c3a9228e74828810bc7afcf6cc3df5bd8f6557ba07fc73d14d66c981b221b3ab")],
         "cu126": [("torch==2.14.1+cu126", "4cff57ddd28c8bdf8bf2fc473f149c1b5f0063b1a6bd57593288e0bf18459adb"),
                   ("torchaudio==2.11.0+cu126", "bb5f58154b78c618006716d1eebbe38a161149e6b46f88a0b1b12ce6ede0acd3")]}
LOCKS = {".venv": "studio.txt", ".sep_venv": "separator.txt", ".aes_venv": "second_ear.txt"}


def say(t=""):
    print(t, flush=True)


def step(n, total, t):
    say("\n" + "=" * 72 + f"\n  {n}/{total}  {t}\n" + "=" * 72)


def run(cmd, log=None, **kw):
    say("  > " + " ".join(str(c) for c in cmd)[:180])
    if log:
        with open(log, "a", encoding="utf-8", errors="replace") as fh:
            fh.write("\n> " + " ".join(str(c) for c in cmd) + "\n")
            return subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=ENV, **kw).returncode
    return subprocess.run(cmd, env=ENV, **kw).returncode


def state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def done(k, v=True):
    st = state()
    st[k] = v
    os.makedirs(RT, exist_ok=True)
    json.dump(st, open(STATE, "w", encoding="utf-8"), indent=1)


def fail(why):
    say("\n  STOPPED: " + why)
    say("  Fix that and run Setup again - everything already done is kept.")
    sys.exit(1)


# ---------------------------------------------------------------- 1. the graphics card
def check_gpu() -> dict:
    smi = shutil.which("nvidia-smi") or os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "nvidia-smi.exe")
    try:
        q = subprocess.run([smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                           capture_output=True, text=True, timeout=30)
        head = subprocess.run([smi], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        fail("no NVIDIA graphics card (or driver) was found. MooNxShaDoOW's Beat Lab needs an NVIDIA GPU - "
             "its AI ears and the vocal separator run on it.")
    line = (q.stdout or "").strip().splitlines()[0] if (q.stdout or "").strip() else ""
    if not line:
        fail("nvidia-smi didn't answer - install or update the NVIDIA driver (nvidia.com/drivers) and try again.")
    name, mem, drv = [x.strip() for x in line.split(",")[:3]]
    m = re.search(r"CUDA(?: UMD| Driver)? Version\s*:?\s*([\d]+\.[\d]+)", head or "", re.I)
    cuda = float(m.group(1)) if m else 0.0
    try:   # 18 Dec: an RTX 2060 SUPER on driver 621.47 printed no readable CUDA line - the driver number tells it too
        dmaj = float(re.match(r"\d+(\.\d+)?", drv).group(0))
    except Exception:
        dmaj = 0.0
    if not cuda and dmaj:
        cuda = 13.0 if dmaj >= 580 else 12.6 if dmaj >= 560 else 0.0
    vram = round(float(mem) / 1024, 1)
    say(f"  GPU: {name}, {vram} GB, driver {drv}, CUDA {cuda or '?'}")
    if vram < 5.5:
        say("  NOTE: under 6 GB of graphics memory - the studio works, but remixes (the vocal separator) may be slow.")
    if cuda >= 13.2 and dmaj >= 590:
        cu = "cu132"
    elif cuda >= 12.6:
        cu = "cu126"
    else:
        fail(f"the NVIDIA driver {drv} is too old for the studio (needs 560 or newer). Update it from nvidia.com/drivers, then run again.")
    return {"name": name, "vram_gb": vram, "driver": drv, "cuda": cuda, "torch": cu}


# ---------------------------------------------------------------- 2. ffmpeg
def _cert_problem(e) -> bool:
    import ssl
    r = getattr(e, "reason", e)
    return isinstance(r, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(e)


def fetch(url, dst, label, hook=None):
    """Download url -> dst. If Python can't check the site's certificate (19 Dec, a friend's PC: a site that leaves out a
    middle certificate), Windows' own curl does it the Windows way - the check stays ON."""
    try:
        urllib.request.urlretrieve(url, dst, hook)
        return
    except Exception as e:
        if not _cert_problem(e):
            raise
    curl = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe")
    if not os.path.isfile(curl):
        curl = shutil.which("curl") or ""
    if not curl:
        raise RuntimeError(f"{label}: the site's certificate couldn't be checked and Windows' curl isn't available")
    say(f"  {label}: the site's certificate needs Windows' own check - downloading with Windows' curl")
    r = subprocess.run([curl, "-L", "--fail", "--retry", "3", "--silent", "--show-error", "-o", dst, url],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{label}: " + (r.stderr or r.stdout).strip()[-160:])


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_checked(url, dst, label, want, hook=None):
    """fetch(), then the fingerprint. A file that isn't exactly the expected one is thrown away and nothing of it is used."""
    fetch(url, dst, label, hook)
    got = sha256(dst)
    if got != want:
        os.remove(dst)
        raise RuntimeError(f"{label}: the downloaded file isn't the expected one (fingerprint {got[:12]}..., expected {want[:12]}...) - nothing of it was used. "
                           "Usually the download was damaged: run Setup again.")
    say(f"  {label}: fingerprint checked")


def get_node():
    """A portable Node.js (just node.exe, in runtime\\node - nothing is installed into Windows): yt-dlp needs a JavaScript
    runtime to download from YouTube (remixes, 'Beat like a song'). 19 Dec: friends' PCs had none."""
    dst = os.path.join(RT, "node")
    exe = os.path.join(dst, "node.exe")
    if os.path.isfile(exe):
        say("  Node.js: already here")
        return True
    os.makedirs(dst, exist_ok=True)
    z = os.path.join(RT, "node.zip")
    v, url, want = NODE
    say(f"  downloading Node.js {v} (about 30 MB) - YouTube downloads need it...")
    try:
        fetch_checked(url, z, "Node.js", want)
        with zipfile.ZipFile(z) as zf:
            n = next(n for n in zf.namelist() if n.endswith("/node.exe"))
            with zf.open(n) as src, open(exe, "wb") as out:
                shutil.copyfileobj(src, out)
    except Exception as e:
        say(f"  Node.js: not installed ({str(e)[:100]}) - YouTube downloads may be limited; run Setup again later")
        return False
    finally:
        if os.path.exists(z):
            os.remove(z)
    say("  Node.js: ready")
    return True


def get_ffmpeg():
    dst = os.path.join(RT, "ffmpeg")
    if os.path.isfile(os.path.join(dst, "ffmpeg.exe")):
        say("  ffmpeg: already here")
        return
    os.makedirs(dst, exist_ok=True)
    z = os.path.join(RT, "ffmpeg.zip")
    say(f"  downloading ffmpeg {FFMPEG[0]} (about 110 MB)...")
    last = [-1]

    def hook(blocks, bs, total):   # a progress line every 5% - the setup window turns it into its small bar
        if total > 0:
            pct = min(100, blocks * bs * 100 // total)
            if pct // 5 != last[0]:
                last[0] = pct // 5
                say(f"  ffmpeg: {blocks * bs // 2**20} MB of {total // 2**20} MB ({pct}%)")
    try:
        fetch_checked(FFMPEG[1], z, "ffmpeg", FFMPEG[2], hook)
    except Exception as e:
        fail(f"ffmpeg didn't download: {str(e)[:260]}")
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            b = os.path.basename(n)
            if b in ("ffmpeg.exe", "ffprobe.exe") and "/bin/" in n:
                with zf.open(n) as src, open(os.path.join(dst, b), "wb") as out:
                    shutil.copyfileobj(src, out)
    os.remove(z)
    if not os.path.isfile(os.path.join(dst, "ffmpeg.exe")):
        fail("ffmpeg couldn't be unpacked - check the internet connection and run again.")


# ---------------------------------------------------------------- 3. the Python environments
def venv(name: str, cu: str, log: str):
    py = os.path.join(S, name, "Scripts", "python.exe")
    if not os.path.isfile(py):
        if run([UV, "venv", os.path.join(S, name), "--python", "3.11"], log) != 0:
            fail(f"couldn't create the {name} environment - see {log}")
    idx = f"https://download.pytorch.org/whl/{cu}"
    what = {".venv": "the studio", ".sep_venv": "the vocal separator", ".aes_venv": "the second ear"}.get(name, name)
    say(f"  {what}: PyTorch for your GPU " + ("(downloading about 2.1 GB - the longest wait; details in logs\\install_log.txt)..." if name == ".venv" else "(the same files, shared - no second download)..."))
    want = os.path.join(RT, f"torch_{cu}.txt")
    with open(want, "w", encoding="utf-8") as fh:
        fh.writelines(f"{p} --hash=sha256:{h}\n" for p, h in TORCH[cu])
    exact = [UV, "pip", "install", "--python", py, "--no-deps", "--require-hashes"]   # the lists are complete, so nothing else can slip in
    if run([*exact, "-r", want, "--index-url", idx], log) != 0:                # PyTorch: only from pytorch.org
        fail(f"PyTorch for the GPU didn't install in {name} - see {log}")
    say(f"  {what}: installing its packages...")
    if run([*exact, "-r", os.path.join(S, "locks", LOCKS[name]), "--index-url", "https://pypi.org/simple"], log) != 0:   # the rest: only from PyPI
        fail(f"the packages of {name} didn't install - see {log}")
    gpu = subprocess.run([py, "-c", "import torch; print(torch.cuda.is_available())"], capture_output=True, text=True, env=ENV)
    if "True" not in (gpu.stdout or ""):
        fail(f"PyTorch in {name} can't see the graphics card ({(gpu.stdout or gpu.stderr or '').strip()[-200:]}).")
    say(f"  {name}: ready (GPU OK)")


def register():
    """Puts the Beat Lab in Windows Settings > Apps > Installed apps (for this user - no admin), with Uninstall."""
    try:
        import winreg
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MooNxShaDoOWsBeatLab")
        pyw = os.path.join(S, ".venv", "Scripts", "pythonw.exe")
        for n, v in (("DisplayName", "MooNxShaDoOW's Beat Lab"), ("Publisher", "MooNxShaDoOW"), ("DisplayVersion", app_version()),
                     ("InstallLocation", S), ("DisplayIcon", os.path.join(S, "app", "app.ico")),
                     ("UninstallString", f'"{pyw}" "{os.path.join(S, "uninstall.py")}"'),
                     ("ModifyPath", f'"{pyw}" "{os.path.join(S, "setup_gui.py")}"'),
                     ("InstallDate", time.strftime("%Y%m%d"))):
            winreg.SetValueEx(k, n, 0, winreg.REG_SZ, v)
        winreg.SetValueEx(k, "NoRepair", 0, winreg.REG_DWORD, 1)
        winreg.CloseKey(k)
        say("  added to Windows Installed apps (uninstall from there any time)")
    except Exception as e:
        say(f"  couldn't add it to Installed apps ({e}) - uninstall.bat in the folder still works")


def app_version() -> str:
    """The version in app/studio_app.py (Windows shows it under Installed apps)."""
    try:
        with open(os.path.join(S, "app", "studio_app.py"), encoding="utf-8") as fh:
            return re.search(r'(?m)^VERSION = "([\d.]+)"', fh.read()).group(1)
    except Exception:
        return "1"


def main():
    os.makedirs(os.path.join(S, "logs"), exist_ok=True)
    log = os.path.join(S, "logs", "install_log.txt")
    st = state()
    T = 7
    say("MooNxShaDoOW's Beat Lab - installer. Takes 20-60 minutes the first time (about 9 GB of downloads).")
    say("You can close this window at any point - running it again continues where it stopped.")

    step(1, T, "Your graphics card")
    gpu = check_gpu()
    done("gpu", gpu)
    free = shutil.disk_usage(S).free / 1024 ** 3
    say(f"  free space on this drive: {free:.0f} GB")
    need = 25 if os.path.isfile(os.path.join(RT, "python_dir.txt")) else 18   # (a FAT32 / exFAT drive can't share files: three full copies of PyTorch)
    if free < need:
        fail(f"only {free:.0f} GB free here - the studio needs about {need} GB while it installs (about 8.5 GB afterwards). Free some space, or run Setup again and pick another drive (Install to -> Change...).")

    step(2, T, "ffmpeg (audio tools) and Node.js (for YouTube)")
    get_ffmpeg()
    if get_node():
        done("node")
    cfg_p = os.path.join(S, "studio_config.json")
    cfg = {}
    try:
        cfg = json.load(open(cfg_p, encoding="utf-8"))
    except Exception:
        pass
    cfg.setdefault("ffmpeg", os.path.join(RT, "ffmpeg", "ffmpeg.exe"))
    top = os.path.dirname(S)   # the release layout: <Beat Lab>\studio = the program, <Beat Lab>\My Beats = the user's beats
    if os.path.basename(S).lower() == "studio" and "beats_dir" not in cfg and \
            any(os.path.isfile(os.path.join(top, f)) for f in ("Setup.exe", "Setup.bat")):
        cfg["beats_dir"] = os.path.join(top, "My Beats")
        os.makedirs(cfg["beats_dir"], exist_ok=True)
        say("  your beats will be saved in: " + cfg["beats_dir"])
    json.dump(cfg, open(cfg_p, "w", encoding="utf-8"), indent=1)

    step(3, T, "Python environments (PyTorch for your GPU + the studio's packages)")
    for name in LOCKS:
        if st.get("venv" + name) != gpu["torch"]:
            venv(name, gpu["torch"], log)
            done("venv" + name, gpu["torch"])
        else:
            say(f"  {name}: already installed")
    py = os.path.join(S, ".venv", "Scripts", "python.exe")
    cache_ = os.path.join(RT, "uv_cache")   # 19 Dec: the downloaded packages (PyTorch x3...) are installed now - the
    if os.path.isdir(cache_):              # cache only helped the three environments share them: give the space back
        before_ = shutil.disk_usage(S).free
        run([UV, "cache", "clean"], log)
        freed_ = (shutil.disk_usage(S).free - before_) / 1024 ** 3
        if freed_ > 0.2:
            say(f"  freed {freed_:.1f} GB of download leftovers")

    step(4, T, "AI models (the listening model, the vocal separator, the second ear)")
    if not st.get("models"):
        if run([py, "-c", "import critic, sys; ok = critic.available(); print('listening model:', ok); sys.exit(0 if ok else 1)"],
               cwd=S) != 0:
            fail("the listening model didn't download - see the message above.")
        if run([os.path.join(S, ".sep_venv", "Scripts", "python.exe"), "sep_worker.py", "--probe"], cwd=S) != 0:
            fail("the vocal separator didn't pass its test - see the message above.")
        if run([os.path.join(S, ".aes_venv", "Scripts", "python.exe"), "aes_worker.py", "--probe"], cwd=S) != 0:
            say("  the second ear didn't pass its test - the studio works without it (reporting only).")
        done("models")
    else:
        say("  already downloaded")
    if not state().get("demucs"):   # the back-up stem splitter's weights, now - not in the middle of someone's first remix
        if run([py, "-c", "import glob, os, checked_files as c; from huggingface_hub import constants as k; from demucs.pretrained import get_model; get_model('htdemucs'); f = glob.glob(os.path.join(k.HF_HUB_CACHE, 'models--adefossez--HTDemucs', 'snapshots', '*', '955717e8.safetensors')); [c.model(p) for p in f]; assert f; print('demucs htdemucs: ready, fingerprint checked')"], cwd=S) == 0:
            done("demucs")
        else:
            say("  the back-up stem splitter didn't download - it downloads by itself the first time it's needed.")
    if not state().get("sep_on"):   # the clean-vocal models for remixes, then switch the new separator ON
        sep_py = os.path.join(S, ".sep_venv", "Scripts", "python.exe")
        if run([sep_py, "sep_worker.py", "--probe-vocals"], cwd=S) != 0:
            say("  the clean-vocal models didn't pass their test - remixes use the standard vocal (still works).")
        cfg_f = os.path.join(S, "logs", "sep_models.json")
        try:
            cfg_s = json.load(open(cfg_f, encoding="utf-8"))
            if cfg_s.get("stems"):
                cfg_s["use"] = True   # a fresh install has no old separator to compare with - the tested one is used
                json.dump(cfg_s, open(cfg_f, "w", encoding="utf-8"), indent=1)
                say("  vocal separator: switched on (" + str(cfg_s.get("stems")) + ")")
        except Exception as e:
            say(f"  couldn't switch the separator on ({e}) - remixes use the older separator")
        done("sep_on")

    step(5, T, "Instruments (free CC0 sample libraries)")
    if not st.get("samples"):
        for tool in ("get_free_samples.py", "get_more_samples.py"):
            if run([py, tool, "--yes"], cwd=S) != 0:
                fail(f"{tool} didn't finish - check the internet connection and run again.")
        done("samples")
        done("samples_19dec")
        done("samples_25dec")
    elif not st.get("samples_19dec") or not st.get("samples_25dec"):
        if not st.get("samples_19dec"):   # 19 Dec: more CC0 instruments (ocarina, pipe organ, harpsichord, ...) - only what's new
            if run([py, "get_more_samples.py", "--yes"], cwd=S) != 0:
                fail("get_more_samples.py didn't finish - check the internet connection and run again.")
            done("samples_19dec")
        if not st.get("samples_25dec"):   # 25 Dec: the baritone sax plays better recordings of a pack that is already here
            if run([py, "get_free_samples.py", "--yes"], cwd=S) == 0:
                done("samples_25dec")
            else:
                say("  the baritone sax's better recordings couldn't be fetched - it keeps its old sound until Setup runs again")
    else:
        say("  already here")

    step(6, T, "The app window and the shortcut")
    if run(["cmd", "/c", os.path.join(S, "app", "build_app.bat"), "nopause"], cwd=os.path.join(S, "app")) != 0:
        say("  the app window couldn't be built - you can still start the studio with app\\start_app.bat")
    else:
        done("app")
    register()

    step(7, T, "Final check")
    rc = run([py, "quick_check.py"], cwd=S)
    say("\n" + ("  ALL DONE. Open MooNxShaDoOW's Beat Lab from the Desktop shortcut. The first start builds the studio's own "
                "synth sounds (a minute or two)." if rc == 0 else
                "  Installed, but something isn't right yet (see above). Run Setup again; if it stays, send a screenshot of this window."))
    say("  Credits - the free instruments, AI models and tools the Beat Lab is built on: CREDITS.md")
    done("finished", time.strftime("%Y-%m-%d %H:%M"))


if __name__ == "__main__":
    main()
