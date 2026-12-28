"""The Beat Lab's folder was moved or renamed after Setup: puts right what still points at the old place. Downloads nothing, deletes nothing.

moved.bat runs it with the studio's own Python (runtime\\uv_python), because the starters in .venv\\Scripts are what stops working: they carry the
full path of the folder they were installed in. Python's own starters read it from pyvenv.cfg instead, so from then on one line is enough."""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

S = os.path.dirname(os.path.abspath(__file__))
REG_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\MooNxShaDoOWsBeatLab"
MARK = "\\runtime\\uv_python"


def top(studio):
    """The release's folder around the studio: <Beat Lab>\\studio. A studio of another name stands for itself."""
    return os.path.dirname(studio) if os.path.basename(studio).lower() == "studio" else studio


def new_place(path, old, new):
    """Where a path of the old folder is now ("" = it isn't one of its paths)."""
    for a, b in ((old, new), (top(old), top(new))):
        if path.lower() == a.lower() or path.lower().startswith(a.lower() + "\\"):
            return b + path[len(a):]
    return ""


def fix_python(studio, base):
    """Every environment finds the Python that came along. -> the studio's old folder, "" when it wasn't moved"""
    old = ""
    for cfg in glob.glob(os.path.join(glob.escape(studio), ".*venv", "pyvenv.cfg")):
        with open(cfg, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        home = next((x.split("=", 1)[1].strip() for x in lines if x.split("=")[0].strip() == "home"), "")
        if not home or os.path.isfile(os.path.join(home, "python.exe")):
            continue
        k = home.lower().find(MARK)
        old = home[:k] if k > 0 else old
        for n in ("python.exe", "pythonw.exe"):
            shutil.copyfile(os.path.join(base, "Lib", "venv", "scripts", "nt", n), os.path.join(os.path.dirname(cfg), "Scripts", n))
        with open(cfg + ".new", "w", encoding="utf-8") as fh:
            fh.write("\n".join("home = " + base if x.split("=")[0].strip() == "home" else x for x in lines) + "\n")
        os.replace(cfg + ".new", cfg)
    return old


def fix_settings(studio, old):
    """The folders in studio_config.json (the beats, ffmpeg): only one that is gone and is here now."""
    p = os.path.join(studio, "studio_config.json")
    try:
        with open(p, encoding="utf-8-sig") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        return
    was = dict(cfg)
    for k, v in was.items():
        there = new_place(os.path.normpath(v), old, studio) if isinstance(v, str) and os.path.isabs(v) else ""
        if there and not os.path.exists(v) and os.path.exists(there):
            cfg[k] = there
    if cfg != was:
        with open(p + ".new", "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, indent=1)
        os.replace(p + ".new", p)


def fix_windows(studio, old):
    """The entry under Installed apps and the two shortcuts, if they are this copy's."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_KEY, 0, winreg.KEY_READ | winreg.KEY_WRITE) as k:
            if os.path.normcase(winreg.QueryValueEx(k, "InstallLocation")[0]) == os.path.normcase(old):
                for n in ("InstallLocation", "DisplayIcon", "UninstallString", "ModifyPath"):
                    v = winreg.QueryValueEx(k, n)[0]
                    winreg.SetValueEx(k, n, 0, winreg.REG_SZ, v.replace(old, studio))
    except OSError:
        pass
    if '"' in studio + old:
        return
    fd, p = tempfile.mkstemp(suffix=".vbs")
    os.close(fd)
    app = "\\app\\ShaDoOWs Studio.exe"
    with open(p, "w", encoding="utf-16") as fh:
        fh.write(f"""Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
For Each where In Array(sh.SpecialFolders("Desktop"), sh.SpecialFolders("Programs"))
  f = where & "\\MooNxShaDoOW's Beat Lab.lnk"
  If fso.FileExists(f) Then
    Set s = sh.CreateShortcut(f)
    If LCase(s.TargetPath) = LCase("{old}{app}") Then
      s.TargetPath = "{studio}{app}"
      s.WorkingDirectory = "{studio}\\app"
      s.IconLocation = "{studio}\\app\\app.ico"
      s.Save
    End If
  End If
Next
""")
    try:
        subprocess.run(["cscript", "//nologo", p], capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        pass
    finally:
        os.remove(p)


def main():
    old = fix_python(S, os.path.realpath(sys.base_prefix))
    if old and os.path.normcase(old) != os.path.normcase(S):
        fix_settings(S, old)
        fix_windows(S, old)
        print("The Beat Lab's folder was moved: everything points here now.")


if __name__ == "__main__":
    main()
