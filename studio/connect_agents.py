"""Connects Beat Lab to the AI apps on this PC (Claude, LM Studio): Settings > Connect to an AI app, or connect_agents.bat. Adds ONE entry, "beat-lab",
to the app's own list of MCP servers. Everything else in that file stays as it is, letter for letter, and a dated copy is kept next to it first.
`--remove` takes the entry out again. Other apps (Bionic, Cursor ...): the command to paste is shown at the end.
Where the files are: modelcontextprotocol.io/docs/develop/connect-local-servers (Claude), lmstudio.ai/blog/lmstudio-v0.3.17 (LM Studio)."""
import glob
import json
import os
import re
import shutil
import sys
import time

import safe_files as SF

HERE = os.path.dirname(os.path.abspath(__file__))
NAME, LIST = "beat-lab", "mcpServers"
APPS = ("Claude", "LM Studio")


def entry() -> dict:
    py = os.path.join(HERE, ".venv", "Scripts", "python.exe")
    if not os.path.exists(py):                                                # (the app itself runs in pythonw, which has no input and output to talk through)
        py = re.sub(r"(?i)pythonw(\.exe)?$", r"python\1", sys.executable)
    return {"command": py, "args": [os.path.join(HERE, "agent_connector.py")]}


def places() -> list:
    """[(app, its settings file)] - only apps that are installed here. Claude from the Microsoft Store keeps its file in its own folder."""
    out, seen = [], set()
    roam, loc, home = os.environ.get("APPDATA", ""), os.environ.get("LOCALAPPDATA", ""), os.path.expanduser("~")
    dirs = [("Claude", os.path.join(roam, "Claude"), "claude_desktop_config.json")] if roam else []
    dirs += [("Claude", d, "claude_desktop_config.json") for d in glob.glob(os.path.join(glob.escape(loc), "Packages", "*Claude*", "LocalCache", "Roaming", "Claude"))] if loc else []
    dirs += [("LM Studio", os.path.join(home, ".lmstudio"), "mcp.json")]
    for app, d, f in dirs:
        if os.path.isdir(d) and os.path.realpath(d) not in seen:
            seen.add(os.path.realpath(d))
            out.append((app, os.path.join(d, f)))
    return out


def _read(path) -> tuple:
    """-> (the bytes, the text, what it says). ValueError: nothing here that could be changed safely. The message never has a word of the file in it."""
    raw = b""
    if os.path.exists(path):
        with open(path, "rb") as f:
            raw = f.read()
    try:
        t = raw.decode("utf-8-sig")
        t = t if t.strip() else "{}"
        d = json.loads(t)
    except (ValueError, RecursionError):
        raise ValueError("Its settings file has a mistake in it, so it was left alone.") from None
    if not isinstance(d, dict) or not isinstance(d.get(LIST, {}), dict):
        raise ValueError("Its settings file looks different than expected, so it was left alone.")
    return raw, t, d


def _ours(e) -> bool:
    """The entry starts the Beat Lab of this folder."""
    flat = lambda x: [os.path.normcase(str(p)) for p in [x.get("command"), *(x.get("args") or [])]]
    return isinstance(e, dict) and isinstance(e.get("args"), list) and flat(e) == flat(entry())


def _members(t, at) -> tuple:
    """The object that opens at t[at] -> ([(key, its place, the place of its value, the value's end)], the place of the closing bracket)."""
    read, skip, out = json.JSONDecoder().raw_decode, lambda i: re.compile(r"\s*").match(t, i).end(), []
    i = skip(at + 1)
    while t[i] != "}":
        key, end = read(t, i)
        val = skip(skip(end) + 1)                                             # (past the colon)
        out.append((key, i, val, read(t, val)[1]))
        i = skip(out[-1][3])
        i = skip(i + 1) if t[i] == "," else i
    return out, i


def _put(t, at, key, value) -> str:
    """The text with this key of the object at t[at] set, written like its neighbours."""
    ms, end = _members(t, at)
    nl, unit = "\r\n" if "\r\n" in t else "\n", (re.search(r"\n([ \t]+)\S", t) or ["", "  "])[1]
    line = re.match(r"[ \t]*", t[t.rfind("\n", 0, at) + 1:])[0]
    lead = t[at + 1:ms[0][1]] if ms else nl + line + unit
    says = json.dumps(value, ensure_ascii=False, indent=unit).replace("\n", nl + lead.rpartition("\n")[2]) if "\n" in lead else json.dumps(value, ensure_ascii=False)
    old = next((m for m in reversed(ms) if m[0] == key), None)
    if old:
        return t[:old[2]] + says + t[old[3]:]
    if ms:
        return t[:ms[-1][3]] + "," + lead + f'"{key}": {says}' + t[ms[-1][3]:]
    return t[:at + 1] + lead + f'"{key}": {says}' + nl + line + t[end:]


def _drop(t, at, key) -> str:
    """The text without this key."""
    ms, end = _members(t, at)
    i = max(k for k, m in enumerate(ms) if m[0] == key)
    if i:
        return t[:ms[i - 1][3]] + t[ms[i][3]:]
    return t[:ms[0][1]] + t[ms[1][1]:] if len(ms) > 1 else t[:at + 1] + t[end:]


def _keep(path) -> None:
    """A dated copy next to it; an earlier one is never written over."""
    to = f"{path}.before_beat_lab_{time.strftime('%Y%m%d_%H%M%S')}"
    n = next(n for n in range(1, 10 ** 6) if not os.path.exists(f"{to}{f'_{n}' if n > 1 else ''}.bak"))
    shutil.copyfile(path, f"{to}{f'_{n}' if n > 1 else ''}.bak")


def _elsewhere(e) -> bool:
    """The entry opens the Beat Lab of another folder, and that one is still there."""
    a = e.get("args") if isinstance(e, dict) else None
    return not _ours(e) and any(isinstance(x, str) and os.path.isfile(x) for x in (a if isinstance(a, list) else ()))


def change(path, remove=False) -> str:
    """-> 'added' / 'updated' / 'already there' / 'removed' / 'not there' / 'left alone ...' (another folder's Beat Lab). Raises ValueError when the file can't be understood (then it's untouched)."""
    path = os.path.realpath(path)                                             # (a link stays a link)
    with SF.changing(path):
        raw, t, d = _read(path)
        top = t.index("{")
        inner = next((m[2] for m in reversed(_members(t, top)[0]) if m[0] == LIST), None)
        s = d.setdefault(LIST, {})
        old = s.get(NAME)
        if remove:
            if NAME not in s:
                return "not there"
            if _elsewhere(old):
                return "left alone, it opens the Beat Lab of another folder"
            del s[NAME]
            new, word = _drop(t, inner, NAME), "removed"
        else:
            if _ours(old):
                return "already there"
            word = "updated" if NAME in s else "added"
            s[NAME] = dict(old if isinstance(old, dict) else {}, **entry())
            new = _put(t, top, LIST, s) if inner is None else _put(t, inner, NAME, s[NAME])
        if json.loads(new) != d:                                              # (a name that is there twice, for example)
            raise ValueError("Its settings file looks different than expected, so it was left alone.")
        if raw:
            _keep(path)
        tmp = f"{path}.{os.getpid()}.tmp"
        try:
            with open(tmp, "wb") as f:
                f.write((b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + new.encode("utf-8"))
                f.flush()
                os.fsync(f.fileno())
            if _read(path)[0] != raw:
                raise ValueError("That app saved its settings at the same moment. Try again.")
            SF.swap(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    return word


def _state(path) -> str:
    try:
        s = _read(path)[2].get(LIST, {})
    except (ValueError, OSError):
        return "unreadable"
    return "off" if NAME not in s else "on" if _ours(s[NAME]) else "old"


def apps() -> list:
    """[{"app", "state"}] for the Settings page. state: on / off / old (another folder's Beat Lab) / unreadable / "" (not on this PC)."""
    have = [(app, _state(p)) for app, p in places()]                          # (an app can have two files: one is enough to need a click)
    return [{"app": a, "state": next((x for x in ("unreadable", "old", "off", "on") if (a, x) in have), "")} for a in APPS]


def switch(app, on) -> None:
    files = [p for a, p in places() if a == app]
    if not files:
        raise ValueError("That app isn't on this PC any more.")
    for p in files:
        change(p, remove=not on)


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
        print(f"  {' and '.join(APPS)} weren't found on this PC.")
    if not remove:
        e = entry()
        print("\nNow close the AI app completely (also from the tray) and open it again.")
        print("Then ask it: \"make me a dark trap beat in Beat Lab\"")
        print("\nAnother app (Bionic, Cursor ...)? Add an MCP server of the type 'stdio' there with:")
        print(f"  name:      {NAME}\n  command:   {e['command']}\n  arguments: {e['args'][0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
