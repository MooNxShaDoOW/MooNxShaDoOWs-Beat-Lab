"""MooNxShaDoOW's Beat Lab - uninstall (Windows Settings > Apps > Installed apps, or uninstall.bat).

Removes what the installer put on this PC: the studio's folder contents (its Python environments, ffmpeg, the
instruments, the separator models, the app), the AI models it downloaded to your user folder, the Desktop /
Start-menu shortcuts and its entry in Installed apps. YOUR BEATS and what the studio learned about your taste are
kept unless you tick them. The files are removed by a small helper that runs after this window closes (Windows
can't delete the Python that is running this window)."""
import glob
import os
import re
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import messagebox

S = os.path.dirname(os.path.abspath(__file__))
NAME = "MooNxShaDoOW's Beat Lab"
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MooNxShaDoOWsBeatLab"
LNK = NAME + ".lnk"
KEEP_BEATS, KEEP_TASTE = "beats", "logs"
BG, CARD, FG, DIM, ACC, BAD = "#12121a", "#1c1c28", "#ececf4", "#8b8ba3", "#8a5cff", "#ff5c7a"


def size_of(path) -> int:
    if os.path.isfile(path):
        return os.path.getsize(path)
    n = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                n += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return n


def gb(n) -> str:
    return f"{n / 1024 ** 3:.1f} GB" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.0f} MB"


def user_models() -> list:
    """Only the Beat Lab's own downloads in the shared user caches - never anything else there."""
    home = os.path.expanduser("~")
    hf = os.environ.get("HF_HUB_CACHE") or os.path.join(os.environ.get("HF_HOME") or os.path.join(home, ".cache", "huggingface"), "hub")
    out = [p for p in (os.path.join(hf, "models--laion--larger_clap_general"), os.path.join(hf, "models--facebook--audiobox-aesthetics"))
           if os.path.isdir(p)]
    th = os.path.join(os.environ.get("TORCH_HOME") or os.path.join(home, ".cache", "torch"), "hub", "checkpoints")
    out += [p for p in glob.glob(os.path.join(th, "*.th")) if re.match(r"^[0-9a-f]{8}-[0-9a-f]{8}\.th$", os.path.basename(p))]   # demucs
    return out


def beats_dir() -> str:
    try:
        sys.path.insert(0, S)
        import studio_paths
        return os.path.abspath(studio_paths.BEATS_DIR)
    except Exception:
        return os.path.join(S, KEEP_BEATS)


def top_folder() -> str:
    """The release layout: <Beat Lab>\\Setup.bat + <Beat Lab>\\studio (this folder). '' for a flat install."""
    top = os.path.dirname(S)
    return top if os.path.basename(S).lower() == "studio" and any(os.path.isfile(os.path.join(top, f))
                                                                   for f in ("Setup.exe", "Setup.bat")) else ""


TOP_FILES = ("Setup.exe", "Uninstall.exe", "Setup.bat", "Uninstall.bat", "README.md", "LICENSE", "CREDITS.md", ".gitignore")


def shortcuts() -> list:
    out = []
    try:
        sys.path.insert(0, S)
        import studio_paths
        desk = studio_paths._windows_desktop() or os.path.join(os.path.expanduser("~"), "Desktop")
    except Exception:
        desk = os.path.join(os.path.expanduser("~"), "Desktop")
    progs = os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs")
    for d in (desk, progs):
        p = os.path.join(d, LNK)
        if os.path.isfile(p):
            out.append(p)
    return out


def unregister():
    try:
        import winreg
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG_KEY)
    except Exception:
        pass


class Uninstall(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Uninstall " + NAME)
        self.configure(bg=BG)
        self.geometry("640x470")
        try:
            self.iconbitmap(os.path.join(S, "app", "app.ico"))
        except Exception:
            pass
        b = tk.Frame(self, bg=BG)
        b.pack(fill="both", expand=True, padx=26, pady=20)
        tk.Label(b, text="Uninstall " + NAME, bg=BG, fg=FG, font=("Segoe UI Semibold", 18)).pack(anchor="w")
        tk.Label(b, text="From: " + S, bg=BG, fg=DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 12))
        if os.path.isfile(os.path.join(S, "MASTER_MEMORY.md")):     # the creator's own working studio - never
            tk.Label(b, text="This is the creator's working studio - uninstall is switched off here.", bg=BG, fg=BAD,
                     font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=20)
            tk.Button(b, text="Close", command=self.destroy, bg=CARD, fg=FG, relief="flat", padx=16, pady=6).pack(anchor="e")
            return
        self.card = tk.Frame(b, bg=CARD)
        self.card.pack(fill="x")
        self.v_prog = tk.BooleanVar(value=True)
        self.v_models = tk.BooleanVar(value=True)
        self.v_beats = tk.BooleanVar(value=False)
        self.v_taste = tk.BooleanVar(value=False)
        self.lbl = {}
        for key, var, text, locked in (("prog", self.v_prog, "The program: Python, tools, instruments, separator models, the app", True),
                                       ("models", self.v_models, "AI models it downloaded to your user folder", False),
                                       ("beats", self.v_beats, "My beats - kept unless you tick this", False),
                                       ("taste", self.v_taste, "What the studio learned about my taste (the logs folder)", False)):
            row = tk.Frame(self.card, bg=CARD)
            row.pack(fill="x", padx=14, pady=6)
            cb = tk.Checkbutton(row, text=text, variable=var, bg=CARD, fg=FG, selectcolor="#2a2a3a", activebackground=CARD,
                                activeforeground=FG, font=("Segoe UI", 10), state="disabled" if locked else "normal")
            cb.pack(side="left")
            self.lbl[key] = tk.Label(row, text="...", bg=CARD, fg=DIM, font=("Segoe UI", 9))
            self.lbl[key].pack(side="right")
        tk.Label(b, text="Close the Beat Lab before you continue.", bg=BG, fg=DIM, font=("Segoe UI", 9)).pack(anchor="w", pady=10)
        bar = tk.Frame(b, bg=BG)
        bar.pack(side="bottom", fill="x")
        tk.Button(bar, text="Uninstall", command=self.go, bg=BAD, fg="white", relief="flat", font=("Segoe UI Semibold", 11),
                  padx=18, pady=7, cursor="hand2").pack(side="right")
        tk.Button(bar, text="Cancel", command=self.destroy, bg=CARD, fg=FG, relief="flat", font=("Segoe UI", 11),
                  padx=18, pady=7).pack(side="right", padx=10)
        threading.Thread(target=self.measure, daemon=True).start()
        self.after(300, self._show_sizes)

    def measure(self):
        bd = beats_dir()
        prog = sum(size_of(os.path.join(S, f)) for f in os.listdir(S)
                   if f != KEEP_TASTE and os.path.abspath(os.path.join(S, f)) != bd)
        sizes = {"prog": prog, "models": sum(size_of(p) for p in user_models()),
                 "beats": size_of(bd) if os.path.isdir(bd) else 0, "taste": size_of(os.path.join(S, KEEP_TASTE))}
        self.sizes = sizes          # shown by _show_sizes on the window's own thread (tkinter isn't thread-safe)

    def _show_sizes(self):
        if getattr(self, "sizes", None) is None:
            self.after(300, self._show_sizes)
            return
        for k, n in self.sizes.items():
            self.lbl[k].configure(text=gb(n))

    def go(self):
        what = "Remove " + NAME + " from this PC?"
        if self.v_beats.get():
            what += "\n\nYOUR BEATS WILL BE DELETED TOO - this can't be undone."
        if not messagebox.askyesno("Uninstall", what, icon="warning", parent=self):
            return
        bd = beats_dir()
        keep = set()                     # full paths kept
        if not self.v_beats.get():
            keep.add(bd)
        if not self.v_taste.get():
            keep.add(os.path.join(S, KEEP_TASTE))
        dirs, files = [], []
        for f in os.listdir(S):
            p = os.path.abspath(os.path.join(S, f))
            if p in keep:
                continue
            (dirs if os.path.isdir(p) else files).append(p)
        if self.v_beats.get() and os.path.isdir(bd) and not bd.startswith(os.path.abspath(S) + os.sep):
            dirs.append(bd)              # My Beats next to the studio folder
        top = top_folder()
        if top:                          # the launchers and READMEs at the top go too - only your kept folders stay
            files += [os.path.join(top, f) for f in TOP_FILES]
            dirs.append(os.path.join(top, ".github"))
        if self.v_models.get():
            for p in user_models():
                (dirs if os.path.isdir(p) else files).append(p)
        files += shortcuts()
        unregister()
        L = ["@echo off", "chcp 65001 >nul", "title Removing " + NAME.replace("'", ""),
             "echo Removing " + NAME.replace("'", "") + " - this window closes by itself when it's done.",
             "timeout /t 3 /nobreak >nul"]
        for p in dirs:
            L.append(f'if exist "{p}" rmdir /s /q "{p}"')
        for p in files:
            L.append(f'if exist "{p}" del /f /q "{p}"')
        L.append(f'rmdir "{S}" 2>nul')          # only if it's empty now
        if top:
            L.append(f'rmdir "{top}" 2>nul')
        L += ["set LEFT="] + [f'if exist "{p}" set LEFT=1' for p in dirs[:40]] + ["if defined LEFT (",
              "  echo.", "  echo Some files were still in use - close the Beat Lab and run uninstall.bat again.", "  pause", ")"]
        if keep:
            shown = bd if bd in keep else S
            L += [f'start "" explorer "{shown}"']   # show the user where the kept files are
        L.append('(goto) 2>nul & del "%~f0"')
        bat = os.path.join(tempfile.gettempdir(), "beatlab_uninstall.bat")
        with open(bat, "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write("\n".join(L) + "\n")
        subprocess.Popen(["cmd", "/c", bat], cwd=tempfile.gettempdir(), creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
        self.destroy()


if __name__ == "__main__":
    Uninstall().mainloop()
