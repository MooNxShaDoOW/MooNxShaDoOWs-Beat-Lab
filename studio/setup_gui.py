"""MooNxShaDoOW's Beat Lab - the setup window (started by Setup.bat).

A friendly face on install.py: it runs the same installer, shows the 7 steps with a progress bar instead of a black
console, keeps the PC awake while it works (so it can be left alone for hours), and ends with an "Open Beat Lab"
button. Closing the window stops the install - running Setup again continues where it stopped.
If the studio is already installed it offers: Open, Repair / update, Uninstall."""
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import graphics

S = os.path.dirname(os.path.abspath(__file__))
PY = os.path.join(S, ".venv", "Scripts", "python.exe")
PYW = os.path.join(S, ".venv", "Scripts", "pythonw.exe")
STATE = os.path.join(S, "runtime", "install_state.json")
APP_EXE = os.path.join(S, "app", "ShaDoOWs Studio.exe")
NAME = "MooNxShaDoOW's Beat Lab"
FOLDER_NAME = "MooNxShaDoOWs Beat Lab"
TOP = os.path.dirname(S)                                   # release layout: <top>\Setup.exe + <top>\studio\
RELEASE = os.path.basename(S).lower() == "studio" and os.path.isfile(os.path.join(TOP, "README.md"))
MOVED = os.path.join(S, "runtime", "moved_to.txt")         # this unzipped copy was installed somewhere else
ENV_READY = re.compile(r"ready \((?:GPU OK|runs on the processor)\)|already installed")   # install.py says it once per Python environment

# the installer's 7 steps: what the user reads, and how much of the whole job each one is (downloads dominate)
STEPS = [("Checking your graphics card", 1), ("Audio tools (ffmpeg + Node.js)", 3), ("Python and PyTorch", 24),
         ("AI models - the studio's ears", 16), ("Instruments - free sample libraries", 50), ("The app window", 3),
         ("Final check", 3)]
TOTAL_W = sum(w for _, w in STEPS)

BG, CARD, FG, DIM, ACC, OK, BAD = "#12121a", "#1c1c28", "#ececf4", "#8b8ba3", "#8a5cff", "#3ddc97", "#ff5c7a"


def _state() -> dict:
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def _keep_awake(on: bool):
    """Stops Windows sleeping while the install runs (the screen may still turn off). Undone when it ends."""
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception:
        pass


def open_app():
    if os.path.isfile(APP_EXE):
        os.startfile(APP_EXE)
    else:
        subprocess.Popen(["cmd", "/c", "start", "", os.path.join(S, "app", "start_app.bat")], cwd=S)


def _shortcuts() -> bool:
    try:
        sys.path.insert(0, os.path.join(S, "app", "launcher"))
        import shortcut
        return bool(shortcut.there())
    except Exception:
        return False


def show_credits(parent):
    """CREDITS.md in a small window: the instruments, AI models and tools the Beat Lab is built on."""
    w = tk.Toplevel(parent)
    w.title("Credits - " + NAME)
    w.configure(bg=BG)
    w.geometry("640x560")
    t = tk.Text(w, bg=BG, fg=FG, relief="flat", wrap="word", font=("Segoe UI", 10), padx=22, pady=16, spacing1=2, spacing3=2)
    sb = ttk.Scrollbar(w, command=t.yview)
    t.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    t.pack(fill="both", expand=True)
    t.tag_configure("h1", font=("Segoe UI Semibold", 18), foreground=FG, spacing3=8)
    t.tag_configure("h2", font=("Segoe UI Semibold", 12), foreground=ACC, spacing1=12, spacing3=4)
    t.tag_configure("li", lmargin1=10, lmargin2=24)
    t.tag_configure("p", foreground=DIM)
    try:
        lines = open(os.path.join(S, "CREDITS.md"), encoding="utf-8").read().splitlines()
    except Exception:
        lines = ["# Credits", "See CREDITS.md in the Beat Lab folder."]
    para = []

    def flush():
        if para:
            t.insert("end", " ".join(para) + "\n", "p")
            para.clear()
    for ln in lines:
        clean = ln.replace("**", "").replace("*", "")
        if ln.startswith("# "):
            flush(); t.insert("end", clean[2:] + "\n", "h1")
        elif ln.startswith("## "):
            flush(); t.insert("end", clean[3:] + "\n", "h2")
        elif ln.startswith("- "):
            flush(); t.insert("end", "\u2022 " + clean[2:] + "\n", "li")
        elif ln.startswith("  ") and ln.strip():
            t.insert("end-2c", " " + clean.strip(), "li")   # a bullet's second line
        elif ln.strip():
            para.append(clean.strip())
        else:
            flush()
    flush()
    t.configure(state="disabled")


def _free_gb(path: str) -> float:
    p = path
    while p and not os.path.exists(p):
        p = os.path.dirname(p.rstrip("\\/")) if os.path.dirname(p.rstrip("\\/")) != p else ""
    try:
        import shutil
        return shutil.disk_usage(p or path).free / 1024 ** 3
    except Exception:
        return 0.0


def _same(a: str, b: str) -> bool:
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def _ours(d: str) -> bool:
    """Is that folder a Beat Lab (also one whose Setup was cut off while copying)? A folder that only happens to have a "studio" in it isn't."""
    has = lambda *f: os.path.isfile(os.path.join(d, "studio", *f))
    return has("app", "studio_app.py") and has("studio_mcp.py") or has("runtime", "install_state.json") or has("_update", "lock")


def _fat(path: str) -> bool:
    """A drive that can't share files between folders (FAT32, exFAT) needs more space: three full copies of PyTorch."""
    try:
        import ctypes
        root, kind = ctypes.create_unicode_buffer(300), ctypes.create_unicode_buffer(60)
        k = ctypes.windll.kernel32
        return bool(k.GetVolumePathNameW(os.path.abspath(path), root, 300)) and bool(k.GetVolumeInformationW(root, None, 0, None, None, None, kind, 60)) and "FAT" in kind.value.upper()
    except Exception:
        return False


def _check_dest(dest: str) -> str:
    """'' when the folder can take the Beat Lab, else what's wrong (in plain words)."""
    d = os.path.abspath(dest)
    low = os.path.normcase(d)
    for env_ in ("ProgramFiles", "ProgramFiles(x86)", "SystemRoot", "ProgramData"):
        v = os.environ.get(env_)
        if v and (low == os.path.normcase(v) or low.startswith(os.path.normcase(v) + os.sep)):
            return f"Windows protects {v} - pick a folder of your own (for example on D: or in your user folder)."
    if low.startswith(os.path.normcase(S) + os.sep) or _same(d, S):
        return "That folder is inside the Beat Lab itself - pick another one."
    if os.path.isfile(os.path.join(d, "studio", "runtime", "install_state.json")) and not _same(d, TOP):
        return ""   # an earlier install there: it continues
    try:
        if os.path.exists(d) and not _ours(d) and any(n.lower() not in ("desktop.ini", "thumbs.db") for n in os.listdir(d)):
            return f"There are other files in {d}. Pick an empty folder or a new one, so nothing of yours is replaced - for example {os.path.join(d, FOLDER_NAME)}"
    except OSError:
        return "Can't open that folder - pick another one."
    try:
        os.makedirs(d, exist_ok=True)
        t_ = os.path.join(d, ".beatlab_write_test")
        with open(t_, "w") as fh:
            fh.write("ok")
        os.remove(t_)
    except Exception:
        return "Can't write to that folder - pick another one."
    return ""


def _long_paths_on() -> bool:
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem")
        return winreg.QueryValueEx(k, "LongPathsEnabled")[0] == 1
    except Exception:
        return False


def _risky_dest(dest: str) -> str:
    """19 Dec ("check any issues that might happen to users during install"): places that install but cause trouble.
    '' = fine; else one plain warning (the user can still go on)."""
    d = os.path.abspath(dest)
    low = d.lower()
    one = [os.environ.get(k, "") for k in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")]
    if any(o and low.startswith(o.lower()) for o in one) or "\\onedrive" in low:
        return ("That folder is synced by OneDrive: 6 GB or more would upload, and OneDrive can lock or 'free up' files the "
                "studio needs while it runs. A folder outside OneDrive (like D:\\" + FOLDER_NAME + ") works best.")
    tmp = os.environ.get("TEMP", "")
    if tmp and low.startswith(tmp.lower()):
        return ("This looks like a temporary folder (opened from inside the zip?). Extract the zip first "
                "(right-click > Extract All...), then run Setup from the extracted folder.")
    if len(d) > 90 and not _long_paths_on():
        return ("That folder's path is very long - Windows limits paths to 260 characters and the AI packages have deep "
                "folders. A short one like D:\\" + FOLDER_NAME + " is safest.")
    if any(ord(c) > 127 for c in d):
        return ("That folder's name has non-English letters - a few AI tools can trip on that. "
                "A folder like D:\\" + FOLDER_NAME + " is safest.")
    return ""


def _size(g: dict, dest: str = "") -> dict:
    """The sizes for this PC and this drive (a card that only waits for its driver gets the NVIDIA version)."""
    z = graphics.SIZE[g["state"] in ("ok", "driver")]
    return dict(z, need=z["fat"]) if dest and _fat(dest) else z


def needs(g: dict, free: float, dest: str = "") -> list:
    """What the first page says about this PC (g: graphics.find())."""
    z = _size(g, dest)
    if g["state"] == "ok":
        card = ("\u25cf", f"Graphics card: {g['name']}" + ("" if g["vram_gb"] >= 5.5 else " - under 6 GB of memory, so remixes may be slow"), OK)
    elif g["state"] == "driver":
        card = ("\u25cf", g["why"][:1].upper() + g["why"][1:], BAD)
    else:
        card = ("\u25cf", "No NVIDIA graphics card the Beat Lab can use" + (f" (found: {g['name']})" if g["name"] else "") + f". It works without one: {graphics.NO_CARD}", ACC)
    return [card,
            ("\u25cf", f"About {z['need']} GB of free space while it installs, about {z['after']} GB afterwards - this drive has {free:.0f} GB free", OK if free >= int(z["need"]) else BAD),
            ("\u25cf", f"The internet: about {z['load']} GB of downloads. Usually 30-90 minutes, longer on slow connections", ACC),
            ("\u25cf", "You can leave the PC alone - it won't go to sleep while this runs", ACC),
            ("\u25cf", "Stopped half way? Just open Setup again - it continues where it stopped", ACC)]


class Setup(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(NAME + " - Setup")
        self.configure(bg=BG)
        self.geometry("720x560")
        self.minsize(640, 500)
        try:
            self.iconbitmap(os.path.join(S, "app", "app.ico"))
        except Exception:
            pass
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("TProgressbar", troughcolor=CARD, background=ACC, bordercolor=CARD, lightcolor=ACC, darkcolor=ACC, thickness=14)
        st.configure("Sub.Horizontal.TProgressbar", troughcolor=CARD, background=DIM, bordercolor=CARD, lightcolor=DIM, darkcolor=DIM, thickness=5)
        self.proc = None
        self.q = queue.Queue()
        self.cur = 0          # current step (1-7), 0 = not started
        self.sub = 0.0        # 0..1 inside the current step
        self.t0 = 0.0
        self.stopped_why = ""
        self.last_lines = []
        self.gpu = graphics.find(10)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.body = tk.Frame(self, bg=BG)
        self.body.pack(fill="both", expand=True, padx=28, pady=22)
        self.dest = tk.StringVar(value=TOP if RELEASE else S)
        moved = ""
        try:
            moved = open(MOVED, encoding="utf-8").read().strip() if os.path.isfile(MOVED) else ""
        except Exception:
            pass
        if _state().get("finished"):
            self.page_installed()
        elif moved and os.path.isdir(moved):
            self.page_moved(moved)
        else:
            self.page_welcome()
            if "--install" in sys.argv:
                self.after(400, self.start)

    # ------------------------------------------------------------ helpers
    def clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    def h1(self, t, sub=""):
        tk.Label(self.body, text=t, bg=BG, fg=FG, font=("Segoe UI Semibold", 20)).pack(anchor="w")
        if sub:
            tk.Label(self.body, text=sub, bg=BG, fg=DIM, font=("Segoe UI", 10), justify="left", wraplength=640).pack(anchor="w", pady=(4, 14))

    def btn(self, parent, t, cmd, primary=False):
        b = tk.Button(parent, text=t, command=cmd, bg=ACC if primary else CARD, fg="white" if primary else FG,
                      activebackground="#a07cff" if primary else "#2a2a3a", activeforeground="white", relief="flat",
                      font=("Segoe UI Semibold" if primary else "Segoe UI", 11), padx=18, pady=7, cursor="hand2", bd=0)
        return b

    def card(self, lines):
        c = tk.Frame(self.body, bg=CARD)
        c.pack(fill="x", pady=6)
        for icon, t, col in lines:
            row = tk.Frame(c, bg=CARD)
            row.pack(fill="x", padx=16, pady=5)
            tk.Label(row, text=icon, bg=CARD, fg=col, font=("Segoe UI Symbol", 12), width=2).pack(side="left")
            tk.Label(row, text=t, bg=CARD, fg=FG, font=("Segoe UI", 10), justify="left", wraplength=560).pack(side="left", padx=6)
        return c

    # ------------------------------------------------------------ pages
    def page_welcome(self):
        self.clear()
        can_move = RELEASE and not any(k_ for k_ in _state() if k_ != "finished")   # nothing installed here yet
        self.h1("Install " + NAME, "A local AI-assisted music studio: it composes beats on your PC (plus experimental remixes and instrument swaps), "
                "and a team of AI ears reviews every beat. Everything goes into one folder"
                + (" - choose where below." if can_move else ":\n" + S))
        if can_move:   # MooNxShaDoOW 19 Dec: 'make users select a path where to install the app'
            row = tk.Frame(self.body, bg=CARD)
            row.pack(fill="x", pady=(0, 6))
            tk.Label(row, text="Install to", bg=CARD, fg=DIM, font=("Segoe UI", 10)).pack(side="left", padx=(16, 8), pady=10)
            tk.Entry(row, textvariable=self.dest, bg="#0f0f16", fg=FG, insertbackground=FG, relief="flat",
                     font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, ipady=5)
            self.btn(row, "Change...", self.pick_dest).pack(side="left", padx=10, pady=6)
        free = _free_gb(self.dest.get())
        self.card(needs(self.gpu, free, self.dest.get()))
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(side="bottom", fill="x")
        self.btn(bar, "Install", self.start, True).pack(side="right")
        self.btn(bar, "Cancel", self.destroy).pack(side="right", padx=10)
        self.btn(bar, "Credits", lambda: show_credits(self)).pack(side="left")

    def pick_dest(self):
        d = filedialog.askdirectory(parent=self, initialdir=os.path.dirname(self.dest.get()) or "C:\\",
                                    title="Where should " + NAME + " go?", mustexist=False)
        if not d:
            return
        d = os.path.abspath(d)
        if not _same(d, TOP) and os.path.basename(d).lower() != FOLDER_NAME.lower() \
                and not _ours(d):
            d = os.path.join(d, FOLDER_NAME)          # its own folder inside the one picked (never loose files in D:\)
        self.dest.set(d)
        self.page_welcome()

    def page_moved(self, where):
        self.clear()
        self.h1(NAME + " is installed somewhere else", "This unzipped copy was installed to:\n" + where +
                "\n\nYou can delete this unzipped folder - the Beat Lab lives in the folder above.")
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=20)
        gui_ = os.path.join(where, "studio", "setup_gui.py")
        pyw_ = os.path.join(where, "studio", ".venv", "Scripts", "pythonw.exe")
        self.btn(bar, "Open its Setup (open / repair / uninstall)", lambda: (subprocess.Popen([pyw_, gui_], cwd=os.path.dirname(gui_)),
                                                                             self.destroy()), True).pack(fill="x", pady=5)
        self.btn(bar, "Install here instead", lambda: (os.remove(MOVED), self.page_welcome())).pack(fill="x", pady=5)
        self.btn(bar, "Close", self.destroy).pack(fill="x", pady=5)

    def relocate(self, dest):
        """Copies the program (not the bootstrap Python) to the chosen folder, makes its own small Python there and
        starts ITS setup window, which installs everything in that folder. Nothing here is deleted."""
        self.clear()
        self.h1("Getting the folder ready...", dest)
        self.lbl_now = tk.Label(self.body, text="Copying the program...", bg=BG, fg=DIM, font=("Segoe UI", 10), anchor="w")
        self.lbl_now.pack(fill="x")
        pb = ttk.Progressbar(self.body, mode="indeterminate")
        pb.pack(fill="x", pady=10)
        pb.start(12)
        res = {}

        def work():
            import shutil
            import updater
            lock, there = updater.Lock(S), None       # a second Setup window would copy into the same folder, also one of another download
            try:
                if not lock.busy:
                    there = updater.Lock(os.path.join(dest, "studio"))
                if lock.busy or there.busy:
                    raise RuntimeError("another Setup is already doing that. Let it finish.")
                if not there.fh or not lock.fh:
                    raise RuntimeError("Setup can't write to " + ("that folder." if lock.fh else "its own folder, " + S + "."))
                skip = shutil.ignore_patterns("_update", ".venv", ".aes_venv", ".sep_venv", "uv_python", "uv_cache", "__pycache__",
                                              "*.pyc", "install_state.json", "moved_to.txt")
                shutil.copytree(S, os.path.join(dest, "studio"), ignore=skip, dirs_exist_ok=True)
                for f in os.listdir(TOP):   # Setup.exe, Uninstall.exe, README, LICENSE, CREDITS...
                    fp = os.path.join(TOP, f)
                    if os.path.isfile(fp):
                        shutil.copy2(fp, os.path.join(dest, f))
                res["step"] = "Getting Python for the new folder (about a minute)..."
                st_ = os.path.join(dest, "studio")
                env = dict(os.environ, UV_PYTHON_INSTALL_DIR=os.path.join(st_, "runtime", "uv_python"),
                           UV_CACHE_DIR=os.path.join(st_, "runtime", "uv_cache"))
                have_ = os.path.isfile(os.path.join(st_, ".venv", "Scripts", "pythonw.exe"))   # an earlier install there
                r = subprocess.run([os.path.join(st_, "runtime", "uv.exe"), "venv", os.path.join(st_, ".venv"), "--python", "3.11"],
                                   cwd=st_, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) if not have_ else None
                if r is not None and r.returncode != 0:
                    raise RuntimeError("couldn't get Python: " + (r.stderr or r.stdout or "")[-300:])
                os.makedirs(os.path.dirname(MOVED), exist_ok=True)
                with open(MOVED, "w", encoding="utf-8") as fh:
                    fh.write(dest)
                res["ok"] = True
            except Exception as e:
                res["why"] = str(e)
            finally:
                lock.free()
                if there:
                    there.free()

        th = threading.Thread(target=work, daemon=True)
        th.start()

        def poll():
            if res.get("step"):
                self.lbl_now.configure(text=res.pop("step"))
            if th.is_alive():
                self.after(200, poll)
                return
            pb.stop()
            if not res.get("ok"):
                self.page_failed("Couldn't set up " + dest + ": " + res.get("why", "unknown error"))
                return
            st_ = os.path.join(dest, "studio")
            try:
                subprocess.Popen([os.path.join(st_, ".venv", "Scripts", "pythonw.exe"), os.path.join(st_, "setup_gui.py"), "--install"],
                                 cwd=st_)
            except Exception as e:
                self.page_failed(f"Couldn't start Setup in {dest}: {e}")
                return
            self.destroy()
        self.after(200, poll)

    def page_installed(self):
        self.clear()
        fin = _state().get("finished", "")
        self.h1(NAME + " is installed", f"Installed {fin} in {S}")
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=20)
        self.btn(bar, "Open Beat Lab", lambda: (open_app(), self.destroy()), True).pack(fill="x", pady=5)
        self.btn(bar, "Repair / update (re-checks every step, downloads only what's missing)", self.start).pack(fill="x", pady=5)
        self.btn(bar, "Uninstall...", self.uninstall).pack(fill="x", pady=5)
        self.btn(bar, "Credits", lambda: show_credits(self)).pack(fill="x", pady=5)

    def page_progress(self):
        self.clear()
        self.h1("Installing...", "You can leave this running - the PC stays awake until it's done.")
        self.rows = []
        box = tk.Frame(self.body, bg=CARD)
        box.pack(fill="x")
        for i, (t, _) in enumerate(STEPS, 1):
            r = tk.Frame(box, bg=CARD)
            r.pack(fill="x", padx=16, pady=3)
            ic = tk.Label(r, text="\u25cb", bg=CARD, fg=DIM, font=("Segoe UI Symbol", 12), width=2)
            ic.pack(side="left")
            lb = tk.Label(r, text=f"{i}. {t}", bg=CARD, fg=DIM, font=("Segoe UI", 10))
            lb.pack(side="left", padx=6)
            self.rows.append((ic, lb))
        tk.Frame(self.body, bg=BG, height=12).pack()
        self.pb = ttk.Progressbar(self.body, maximum=1000)
        self.pb.pack(fill="x")
        self.sb = ttk.Progressbar(self.body, maximum=1000, style="Sub.Horizontal.TProgressbar")
        self.sb.pack(fill="x", pady=(4, 0))
        row = tk.Frame(self.body, bg=BG)
        row.pack(fill="x", pady=(6, 0))
        self.lbl_pct = tk.Label(row, text="0%", bg=BG, fg=FG, font=("Segoe UI Semibold", 10))
        self.lbl_pct.pack(side="left")
        self.lbl_time = tk.Label(row, text="", bg=BG, fg=DIM, font=("Segoe UI", 9))
        self.lbl_time.pack(side="right")
        self.lbl_now = tk.Label(self.body, text="Starting...", bg=BG, fg=DIM, font=("Consolas", 9), anchor="w", justify="left")
        self.lbl_now.pack(fill="x", pady=(4, 0))
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(side="bottom", fill="x")
        self.btn_det = self.btn(bar, "Show details", self.toggle_details)
        self.btn_det.pack(side="left")
        self.btn(bar, "Stop", self.on_close).pack(side="right")
        self.det = tk.Text(self.body, bg="#0b0b10", fg="#b8b8cc", font=("Consolas", 8), height=8, relief="flat", wrap="none")
        self.det_on = False

    def toggle_details(self):
        self.det_on = not self.det_on
        if self.det_on:
            self.det.pack(fill="both", expand=True, pady=(10, 6))
            self.det.see("end")
        else:
            self.det.pack_forget()
        self.btn_det.configure(text="Hide details" if self.det_on else "Show details")

    def page_done(self, tests_ok: bool):
        self.clear()
        self.h1("All done!" if tests_ok else "Installed - with a warning",
                "Open the Beat Lab, click a genre and press Make it - the Guide page explains the rest. The first start builds the studio's "
                "own synth sounds (a minute or two)." if tests_ok else
                "Everything installed, but the final check found a problem. The studio may still work - if something "
                "doesn't, send the creator a screenshot of the details (logs\\install_log.txt has them too).")
        self.card([("\u2714", "Shortcut on your Desktop and in the Start menu: " + NAME, OK) if _shortcuts() else
                   ("\u25cf", "There is no shortcut yet: " + ("Windows didn't allow one. Start it here:\n" + APP_EXE if os.path.isfile(APP_EXE) else
                               "the app window couldn't be built. Check the internet and run Setup again. Until then the button below opens it in your browser."), BAD),
                   ("\u2714", "Uninstall any time: Windows Settings > Apps > Installed apps > " + NAME, OK),
                   ("\u2714", f"Took {self._elapsed()}", OK),
                   *([("\u25cf", f"This PC has no NVIDIA graphics card the Beat Lab can use: {graphics.NO_CARD}", ACC)] if (_state().get("gpu") or {}).get("card") is False else []),
                   ("\u2665", "Built with free instruments by Versilian Studios and Karoryfer Samples, and AI models by "
                               "LAION, Meta, jarredou, unwa, viperx, anvuew and the UVR community - see Credits", ACC)])
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(side="bottom", fill="x")
        self.btn(bar, "Open Beat Lab", lambda: (open_app(), self.destroy()), True).pack(side="right")
        self.btn(bar, "Close", self.destroy).pack(side="right", padx=10)
        self.btn(bar, "Credits", lambda: show_credits(self)).pack(side="left")
        self._attention()

    def page_failed(self, why: str):
        self.clear()
        self.h1("Setup stopped", "Nothing is lost - everything already done is kept. Fix the problem below and press "
                "Try again (or open Setup again later).")
        c = tk.Frame(self.body, bg=CARD)
        c.pack(fill="x")
        tk.Label(c, text=why or "The installer stopped unexpectedly.", bg=CARD, fg=BAD, font=("Segoe UI Semibold", 11),
                 justify="left", wraplength=620).pack(anchor="w", padx=16, pady=12)
        tail = tk.Text(self.body, bg="#0b0b10", fg="#b8b8cc", font=("Consolas", 8), height=10, relief="flat", wrap="none")
        tail.insert("end", "\n".join(self.last_lines[-40:]))
        tail.pack(fill="both", expand=True, pady=10)
        bar = tk.Frame(self.body, bg=BG)
        bar.pack(side="bottom", fill="x")
        self.btn(bar, "Try again", self.start, True).pack(side="right")
        self.btn(bar, "Copy details", lambda: (self.clipboard_clear(), self.clipboard_append(why + "\n\n" + "\n".join(self.last_lines[-80:])))).pack(side="right", padx=10)
        self.btn(bar, "Close", self.destroy).pack(side="left")
        self._attention()

    # ------------------------------------------------------------ the install itself
    def start(self):
        dest = os.path.abspath(self.dest.get().strip() or TOP) if RELEASE else S
        if RELEASE and not _same(dest, TOP):
            why = _check_dest(dest)
            if why:
                messagebox.showwarning(NAME, why, parent=self)
                return
            need_ = _size(self.gpu, dest)["need"]
            if _free_gb(dest) < int(need_) and not messagebox.askyesno(
                    NAME, f"That drive has {_free_gb(dest):.0f} GB free - the Beat Lab needs about {need_} GB.\n\nInstall there anyway?", parent=self):
                return
            risk_ = _risky_dest(dest)
            if risk_ and not messagebox.askyesno(NAME, risk_ + "\n\nUse it anyway?", parent=self):
                return
            self.relocate(dest)
            return
        risk_ = _risky_dest(dest) if not _state() else ""   # installing right here, the first time
        if risk_ and not messagebox.askyesno(NAME, risk_ + "\n\nInstall here anyway? (Install to -> Change... picks another folder.)", parent=self):
            return
        self.cur, self.sub, self.stopped_why, self.last_lines = 0, 0.0, "", []
        self.t0 = time.time()
        self.page_progress()
        env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        try:
            self.proc = subprocess.Popen([PY, "-u", os.path.join(S, "install.py")], cwd=S, env=env, stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception as e:
            self.page_failed(f"Couldn't start the installer: {e}")
            return
        _keep_awake(True)
        threading.Thread(target=self._reader, daemon=True).start()
        self.after(150, self._poll)
        self._tick()

    def _reader(self):
        buf = b""
        out = self.proc.stdout
        while True:
            ch = out.read1(4096) if hasattr(out, "read1") else out.read(1)
            if not ch:
                break
            buf += ch
            parts = re.split(rb"[\r\n]", buf)
            buf = parts.pop()
            for p in parts:
                if p.strip():
                    self.q.put(p.decode("utf-8", "replace"))
            if len(buf) > 300:          # a progress bar that never ends its line
                self.q.put(buf.decode("utf-8", "replace"))
                buf = b""
        if buf.strip():
            self.q.put(buf.decode("utf-8", "replace"))
        self.q.put(None)

    def _line(self, s: str):
        self.last_lines.append(s)
        if len(self.last_lines) > 400:
            self.last_lines = self.last_lines[-300:]
        if True:
            self.det.insert("end", s + "\n")
            if int(self.det.index("end-1c").split(".")[0]) > 2000:
                self.det.delete("1.0", "500.0")
            if self.det_on:
                self.det.see("end")
        m = re.match(r"\s+(\d)/7\s+\S", s)
        if m:
            self._set_step(int(m.group(1)))
            return
        if "STOPPED:" in s:
            self.stopped_why = s.split("STOPPED:", 1)[1].strip()
        if self.cur == 3 and ENV_READY.search(s):   # 3 environments, no % of their own
            self.n3 = getattr(self, "n3", 0) + 1
            self.sub = max(self.sub, min(0.97, self.n3 / 3))
        elif self.cur == 3 and "installing its packages" in s:
            self.sub = max(self.sub, min(0.97, (getattr(self, "n3", 0) + 0.7) / 3))
        k = re.search(r"\[(\d+)/(\d+)\]", s)        # the sample tools count their libraries: [3/10]
        pct = re.findall(r"(\d{1,3})%", s)
        if self.cur == 5 and k:
            self.k5 = (int(k.group(1)) - 1, int(k.group(2)))
        if pct:
            p = min(100, int(pct[-1])) / 100
            self.sb["value"] = p * 1000
            if self.cur == 5 and getattr(self, "k5", None):
                i, n = self.k5
                p = (i + p) / max(1, n)
            self.sub = max(self.sub, min(0.97, p)) if self.cur != 4 else max(self.sub, min(0.97, 0.15 + p * 0.3))
        show = s.strip()
        if len(show) > 110:
            show = show[:107] + "..."
        if show.startswith(">") or not show or set(show) <= set("=- "):
            show = ""                     # a raw command or a divider: keep the last friendly line
        if show:
            self.now_txt = show
            self.lbl_now.configure(text=show)
        self._update_bar()

    def _set_step(self, n: int):
        for i, (ic, lb) in enumerate(self.rows, 1):
            if i < n:
                ic.configure(text="\u2714", fg=OK)
                lb.configure(fg=FG)
            elif i == n:
                ic.configure(text="\u25b6", fg=ACC)
                lb.configure(fg=FG, font=("Segoe UI Semibold", 10))
            else:
                lb.configure(font=("Segoe UI", 10))
        self.cur, self.sub, self.k5, self.n3 = n, 0.0, None, 0
        self.sb["value"] = 0
        self._update_bar()

    def _update_bar(self):
        if not self.cur:
            return
        before = sum(w for _, w in STEPS[:self.cur - 1])
        frac = (before + STEPS[self.cur - 1][1] * self.sub) / TOTAL_W
        self.pb["value"] = frac * 1000
        self.lbl_pct.configure(text=f"{frac * 100:.0f}%  -  step {self.cur} of 7: {STEPS[self.cur - 1][0]}")
        try:
            self.title(f"{frac * 100:.0f}% - {NAME} Setup")
        except Exception:
            pass

    def _elapsed(self):
        m = int((time.time() - self.t0) // 60)
        return f"{m // 60} h {m % 60} min" if m >= 60 else f"{m} min"

    def _tick(self):
        if self.proc and self.proc.poll() is None:
            self.dots = (getattr(self, "dots", 0) + 1) % 4
            self.lbl_time.configure(text="still working" + "." * self.dots + "   running for " + self._elapsed())
            self.after(2000, self._tick)

    def _poll(self):
        try:
            while True:
                s = self.q.get_nowait()
                if s is None:
                    self._finished()
                    return
                self._line(s)
        except queue.Empty:
            pass
        self.after(150, self._poll)

    def _finished(self):
        rc = self.proc.wait()
        _keep_awake(False)
        self.title(NAME + " - Setup")
        txt = "\n".join(self.last_lines[-30:])
        if rc == 0 and "ALL DONE" in txt:
            self.page_done(True)
        elif rc == 0 and "Installed, but" in txt:
            self.page_done(False)
        elif getattr(self, "_user_stop", False):
            self.page_welcome()
        else:
            self.page_failed(self.stopped_why or f"The installer stopped (code {rc}).")

    def _attention(self):
        try:
            self.deiconify()
            self.lift()
            self.attributes("-topmost", True)
            self.after(800, lambda: self.attributes("-topmost", False))
            self.bell()
        except Exception:
            pass

    def on_close(self):
        if self.proc and self.proc.poll() is None:
            if not messagebox.askyesno(NAME, "Stop the install?\n\nNothing is lost - open Setup again later and it "
                                             "continues where it stopped.", parent=self):
                return
            self._user_stop = True
            subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            _keep_awake(False)
            self.destroy()
            return
        self.destroy()

    def uninstall(self):
        exe = PYW if os.path.isfile(PYW) else PY
        subprocess.Popen([exe, os.path.join(S, "uninstall.py")], cwd=S)
        self.destroy()


if __name__ == "__main__":
    Setup().mainloop()
