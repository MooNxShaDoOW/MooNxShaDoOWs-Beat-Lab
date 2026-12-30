"""MooNxShaDoOW's Beat Lab - the installer (run by the setup window, Setup.bat, with the studio's own Python).

Sets the studio up on a fresh Windows PC, inside its own folder:
  1. looks for an NVIDIA graphics card (graphics.py); without one the smaller PyTorch for the processor is used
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

import graphics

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
# PyTorch: the build that matches the driver (cu132 = what the creator runs; cu126 for older drivers), or the processor's (cpu: 121 MB instead of 2 GB, the same versions as cu132)
TORCH = {"cu132": [("torch==2.15.0+cu132", "6a8508e286b91dfd4cd47a1063f62d8d303e7178426ffbff79f074ca822fd926"),
                   ("torchaudio==2.11.1+cu132", "c3a9228e74828810bc7afcf6cc3df5bd8f6557ba07fc73d14d66c981b221b3ab")],
         "cu126": [("torch==2.14.1+cu126", "4cff57ddd28c8bdf8bf2fc473f149c1b5f0063b1a6bd57593288e0bf18459adb"),
                   ("torchaudio==2.11.0+cu126", "bb5f58154b78c618006716d1eebbe38a161149e6b46f88a0b1b12ce6ede0acd3")],
         "cpu": [("torch==2.15.0+cpu", "773a685c0210c9c29e0ff4b6bc7f5ff98d3f7fa5853d62770c83babd75adf8c4"),
                 ("torchaudio==2.11.1+cpu", "225163573057c05095824dcb7955b4bf605cae688add842951cba20d54cc4470")]}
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
    g = graphics.find()
    if g["state"] == "driver":
        fail(g["why"])
    if g["state"] == "ok":
        say(f"  GPU: {g['name']}, {g['vram_gb']} GB, driver {g['driver']}, CUDA {g['cuda'] or '?'}")
        if g["vram_gb"] < 5.5:
            say("  NOTE: under 6 GB of graphics memory - the studio works, but remixes (the vocal separator) may be slow.")
    else:
        say("  no NVIDIA graphics card the studio can use" + (f" (found: {g['name']})" if g["name"] else "") + " - that's fine, it runs on the processor:")
        say(f"  {graphics.NO_CARD}.")
    return {**{k: g[k] for k in ("name", "vram_gb", "driver", "cuda", "torch")}, "card": g["state"] == "ok"}


def pick_torch(gpu: dict, before: dict) -> dict:
    """An install that already has the NVIDIA version keeps it when the card isn't found this time (a broken driver, a card taken out): it runs on the
    processor too. The other way round, a card added later gets its version."""
    had = next((before[k] for k in ("venv" + n for n in LOCKS) if str(before.get(k)).startswith("cu")), "")
    if gpu["torch"] == "cpu" and had:
        say("  the NVIDIA version of PyTorch that is already here stays: it also works without the card, and with it again.")
        return dict(gpu, torch=had)
    return gpu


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
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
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


def runs(*exes) -> bool:
    """Is every one of these programs here, and does it start? One that was cut off while it was unpacked is there too, and nothing would ever repair it."""
    for exe in exes:
        try:
            if subprocess.run([exe, "--version" if os.path.basename(exe) == "node.exe" else "-version"], capture_output=True, timeout=60).returncode:
                return False
        except (OSError, subprocess.SubprocessError):
            return False
    return True


def unpack(zf, name, exe):
    """One program out of a zip, under its own name only when all of it is there."""
    with zf.open(name) as src, open(exe + ".part", "wb") as out:
        shutil.copyfileobj(src, out)
    os.replace(exe + ".part", exe)


def get_node():
    """A portable Node.js (just node.exe, in runtime\\node - nothing is installed into Windows): yt-dlp needs a JavaScript
    runtime to download from YouTube (remixes, 'Beat like a song'). 19 Dec: friends' PCs had none."""
    dst = os.path.join(RT, "node")
    exe = os.path.join(dst, "node.exe")
    if runs(exe):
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
            unpack(zf, n, exe)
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
    both = [os.path.join(dst, n) for n in ("ffmpeg.exe", "ffprobe.exe")]
    if runs(*both):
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
                unpack(zf, n, os.path.join(dst, b))
    os.remove(z)
    if not runs(*both):
        fail("ffmpeg couldn't be unpacked - check the internet connection and run again.")


# ---------------------------------------------------------------- 3. the Python environments
def venv(name: str, cu: str, log: str, card: bool = True):
    py = os.path.join(S, name, "Scripts", "python.exe")
    if not os.path.isfile(py):
        if run([UV, "venv", os.path.join(S, name), "--python", "3.11"], log) != 0:
            fail(f"couldn't create the {name} environment - see {log}")
    idx = f"https://download.pytorch.org/whl/{cu}"
    what = {".venv": "the studio", ".sep_venv": "the vocal separator", ".aes_venv": "the second ear"}.get(name, name)
    size = "about 120 MB" if cu == "cpu" else "about 2.1 GB - the longest wait"
    say(f"  {what}: PyTorch " + (f"(downloading {size}; details in logs\\install_log.txt)..." if name == ".venv" else "(the same files, shared - no second download)..."))
    want = os.path.join(RT, f"torch_{cu}.txt")
    with open(want, "w", encoding="utf-8") as fh:
        fh.writelines(f"{p} --hash=sha256:{h}\n" for p, h in TORCH[cu])
    exact = [UV, "pip", "install", "--python", py, "--no-deps", "--require-hashes"]   # the lists are complete, so nothing else can slip in
    if run([*exact, "-r", want, "--index-url", idx], log) != 0:                # PyTorch: only from pytorch.org
        fail(f"PyTorch didn't install in {name} - see {log}")
    say(f"  {what}: installing its packages...")
    if run([*exact, "-r", os.path.join(S, "locks", LOCKS[name]), "--index-url", "https://pypi.org/simple"], log) != 0:   # the rest: only from PyPI
        fail(f"the packages of {name} didn't install - see {log}")
    gpu = subprocess.run([py, "-c", "import torch; print(torch.cuda.is_available())"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    if not card and "False" in (gpu.stdout or ""):       # (it loads: that is all it has to do here)
        say(f"  {name}: ready (runs on the processor)")
        return
    if "True" not in (gpu.stdout or ""):
        fail(f"PyTorch in {name} " + ("can't see the graphics card" if card else "doesn't start") + f" ({(gpu.stdout or gpu.stderr or '').strip()[-200:]}).")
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


def separator(card: bool) -> bool:
    """Downloads and tests the vocal separator. Only remixes need it: a weak PC without a card where it doesn't pass still gets its beats."""
    if run([os.path.join(S, ".sep_venv", "Scripts", "python.exe"), "sep_worker.py", "--probe"], cwd=S) == 0:
        return True
    if card:
        fail("the vocal separator didn't pass its test - see the message above.")
    say("  the vocal separator didn't pass its test on this PC - beats work, remixes use the simpler one. Setup -> Repair tries it again.")
    return False


def lists(name, cu) -> str:
    """The packages one environment should have, as a short mark: another one than last time (an update) = they are installed again."""
    with open(os.path.join(S, "locks", LOCKS[name]), "rb") as fh:
        return hashlib.sha256(fh.read().replace(b"\r\n", b"\n") + repr(TORCH[cu]).encode()).hexdigest()[:16]


def main():
    lock = None                                       # held until main() ends: two Setups in one folder would write over each other's work
    try:   # an update that was cut off is undone first
        import updater
        try:
            updater.recover(S)
        except Exception as e:
            say(f"  the last update couldn't be put right ({e})")
        lock = updater.Lock(S)
        for _ in range(12):                           # Windows can take a moment to let go of a Setup that was just closed (30 ms measured, more on a busy PC)
            if not lock.busy:
                break
            time.sleep(0.25)
            lock = updater.Lock(S)
    except Exception as e:
        fail(f"a part of Setup is missing or damaged ({e}). Download Beat Lab again and unzip it into this folder.")
    if lock.busy:
        fail("another Setup or an update is already working in this folder. Let it finish, then try again.")
    if not lock.fh:
        fail("Setup can't write to this folder. Check that it isn't write-protected and that no other program is using it, then try again.")
    os.makedirs(os.path.join(S, "logs"), exist_ok=True)
    log = os.path.join(S, "logs", "install_log.txt")
    st = state()
    T = 7
    say("MooNxShaDoOW's Beat Lab - installer. Usually takes 30-90 minutes the first time.")
    say("You can close this window at any point - running it again continues where it stopped.")

    step(1, T, "Your graphics card")
    gpu = pick_torch(check_gpu(), st)
    done("gpu", gpu)
    size = graphics.SIZE[gpu["torch"] != "cpu"]
    free = shutil.disk_usage(S).free / 1024 ** 3
    say(f"  downloads: about {size['load']} GB the first time. Free space on this drive: {free:.0f} GB")
    need = int(size["fat" if os.path.isfile(os.path.join(RT, "python_dir.txt")) else "need"])   # (a FAT32 / exFAT drive can't share files: three full copies of PyTorch)
    if free < need:
        fail(f"only {free:.0f} GB free here - the studio needs about {need} GB while it installs (about {size['after']} GB afterwards). Free some space, or run Setup again and pick another drive (Install to -> Change...).")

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

    step(3, T, "Python environments (PyTorch + the studio's packages)")
    for name in LOCKS:
        if st.get("venv" + name) != gpu["torch"] or st.get("lists" + name) != lists(name, gpu["torch"]):
            venv(name, gpu["torch"], log, gpu["card"])
            done("venv" + name, gpu["torch"])
            done("lists" + name, lists(name, gpu["torch"]))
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
    if not gpu["card"] and not (st.get("models") and st.get("sep_on")):
        say("  each model is tested here; on the processor that takes a while (often 10-20 minutes, longer on a slow PC) - it isn't stuck")
    if not st.get("models"):
        if run([py, "-c", "import critic, sys; ok = critic.available(); print('listening model:', ok); sys.exit(0 if ok else 1)"],
               cwd=S) != 0:
            fail("the listening model didn't download - see the message above.")
        sep_ok = separator(gpu["card"])
        if run([os.path.join(S, ".aes_venv", "Scripts", "python.exe"), "aes_worker.py", "--probe"], cwd=S) != 0:
            say("  the second ear didn't pass its test - the studio works without it (reporting only).")
        if sep_ok:
            done("models")
    else:
        say("  already downloaded")
    if not state().get("demucs"):   # the back-up stem splitter's weights, now - not in the middle of someone's first remix
        if run([py, "-c", "import glob, os, checked_files as c; from huggingface_hub import constants as k; from demucs.pretrained import get_model; get_model('htdemucs'); f = glob.glob(os.path.join(k.HF_HUB_CACHE, 'models--adefossez--HTDemucs', 'snapshots', '*', '955717e8.safetensors')); [c.model(p) for p in f]; assert f; print('demucs htdemucs: ready, fingerprint checked')"], cwd=S) == 0:
            done("demucs")
        else:
            say("  the back-up stem splitter didn't download - it downloads by itself the first time it's needed.")
    if state().get("models") and not state().get("sep_on"):   # the clean-vocal models for remixes, then switch the new separator ON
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
        window = False
        say("  the app window couldn't be built - you can still start the studio with app\\start_app.bat")
    else:
        window = True
        done("app")
    register()

    step(7, T, "Final check")
    rc = run([py, "quick_check.py"], cwd=S)
    say("\n" + ("  ALL DONE. " + ("Open MooNxShaDoOW's Beat Lab from the Desktop shortcut." if window else "Only its own window is missing: check the internet and run Setup again. "
                                     "Until then, app\\start_app.bat opens it in your browser.") + " The first start builds the studio's own "
                "synth sounds (a minute or two)." if rc == 0 else
                "  Installed, but something isn't right yet (see above). Run Setup again; if it stays, send a screenshot of this window."))
    say("  Credits - the free instruments, AI models and tools the Beat Lab is built on: CREDITS.md")
    done("finished", time.strftime("%Y-%m-%d %H:%M"))


if __name__ == "__main__":
    main()
