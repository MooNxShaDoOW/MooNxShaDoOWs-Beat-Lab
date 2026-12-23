"""Connects Beat Lab to the AI apps on this PC (Claude, LM Studio) - double-click connect_agents.bat. Adds ONE entry, "beat-lab", to the app's own
list of MCP servers; everything else in that file stays as it is, and a dated copy is kept next to it first. `--remove` takes the entry out again.
Other apps (Bionic, Cursor ...): the command to paste is shown at the end."""
import glob
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "beat-lab"


def entry() -> dict:
    py = os.path.join(HERE, ".venv", "Scripts", "python.exe")
    return {"command": py if os.path.exists(py) else sys.executable, "args": [os.path.join(HERE, "agent_connector.py")]}


def places() -> list:
    """[(app, its settings file)] - only apps that are installed here. Claude from the Microsoft Store keeps its file in its own folder."""
    out, seen = [], set()
    roam, loc, home = os.environ.get("APPDATA", ""), os.environ.get("LOCALAPPDATA", ""), os.path.expanduser("~")
    dirs = [("Claude", os.path.join(roam, "Claude"), "claude_desktop_config.json")] if roam else []
    dirs += [("Claude", d, "claude_desktop_config.json") for d in glob.glob(os.path.join(loc, "Packages", "*Claude*", "LocalCache", "Roaming", "Claude"))] if loc else []
    dirs += [("LM Studio", os.path.join(home, ".lmstudio"), "mcp.json")]
    for app, d, f in dirs:
        if os.path.isdir(d) and os.path.realpath(d) not in seen:
            seen.add(os.path.realpath(d))
            out.append((app, os.path.join(d, f)))
    return out


def change(path, remove=False) -> str:
    """-> 'added' / 'updated' / 'already there' / 'removed' / 'not there'. Raises ValueError when the file can't be understood (then it's untouched)."""
    raw = b""
    if os.path.exists(path):
        with open(path, "rb") as f:
            raw = f.read()
    try:
        d = json.loads(raw.decode("utf-8-sig")) if raw.strip() else {}
    except ValueError:
        raise ValueError("its settings file has a mistake in it, so it was left alone")
    if not isinstance(d, dict) or not isinstance(d.get("mcpServers", {}), dict):
        raise ValueError("its settings file looks different than expected, so it was left alone")
    s = d.setdefault("mcpServers", {})
    old = s.get(NAME)
    if remove:
        if old is None:
            return "not there"
        s.pop(NAME)
        word = "removed"
    else:
        new = dict(old if isinstance(old, dict) else {}, **entry())
        if new == old:
            return "already there"
        s[NAME] = new
        word = "updated" if old is not None else "added"
    if raw:
        shutil.copyfile(path, f"{path}.before_beat_lab_{time.strftime('%Y%m%d_%H%M%S')}.bak")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write((b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + json.dumps(d, indent=2, ensure_ascii=False).encode("utf-8"))
    os.replace(tmp, path)
    return word


def main() -> int:
    remove = "--remove" in sys.argv
    print("MooNxShaDoOW's Beat Lab - " + ("disconnecting" if remove else "connecting") + " your AI apps\n")
    found = places()
    for app, p in found:
        try:
            print(f"  {app}: {change(p, remove)}")
        except (ValueError, OSError) as e:
            print(f"  {app}: not changed - {e}")
    if not found:
        print("  Claude and LM Studio weren't found on this PC.")
    if not remove:
        e = entry()
        print("\nNow close the AI app completely (also from the tray) and open it again.")
        print("Then ask it: \"make me a dark trap beat in Beat Lab\"")
        print("\nAnother app (Bionic, Cursor ...)? Add an MCP server of the type 'stdio' there with:")
        print(f"  name:      {NAME}\n  command:   {e['command']}\n  arguments: {e['args'][0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
