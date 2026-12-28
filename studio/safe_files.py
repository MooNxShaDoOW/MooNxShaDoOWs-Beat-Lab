"""The user's own lists (sounds, albums, settings, taste, learned songs): read and saved so that nothing is lost.

What went wrong before: a file that couldn't be read for a moment (a virus scanner, a backup, a cloud folder had it open) counted as an empty
list, and the next save wrote that empty list over the full one. So there are two ways to read:
    read(path, {})                to SHOW something: whatever goes wrong, the answer is empty
    read(path, {}, strict=True)   before a SAVE: a file that is there but can't be read is an error, never an empty list
A damaged file is set aside with its date (name.damaged-...), so it can be repaired, and the list starts again.
    with changing(path): ...      around read + save: two changes at once would lose one of them
"""
import json
import os
import threading
import time

TRIES, WAIT = 20, 0.05   # a second: longer than a virus scanner keeps a small file
_LOCKS, _LOCKS_LOCK = {}, threading.Lock()


def changing(path):
    """The lock of one file (the same thread may take it again)."""
    k = os.path.normcase(os.path.abspath(path))
    with _LOCKS_LOCK:
        return _LOCKS.setdefault(k, threading.RLock())


def _aside(path):
    """Moves a damaged file out of the way; its name says when. Returns the new name."""
    to = f"{path}.damaged-{time.strftime('%Y%m%d-%H%M%S')}"
    n = 1
    while os.path.exists(to):
        n += 1
        to = f"{path}.damaged-{time.strftime('%Y%m%d-%H%M%S')}-{n}"
    os.replace(path, to)
    return to


def read(path, empty, strict=False, fits=None):
    """The JSON in a file, or `empty` when there is none. What comes back has the type of `empty` (and passes fits(), if given)."""
    for i in range(TRIES if strict else 1):
        try:
            with open(path, encoding="utf-8-sig") as fh:
                d = json.load(fh)
            break
        except FileNotFoundError:
            return empty
        except OSError:
            if not strict:
                return empty
            if i == TRIES - 1:
                raise
            time.sleep(WAIT)
        except ValueError:   # not JSON (or not text): damaged
            d = None
            break
    if isinstance(d, type(empty)) and (fits is None or fits(d)):
        return d
    if strict:
        _aside(path)
    return empty


def write(path, data, **how):
    """Saves in one step: whoever reads sees the old file or the new one, never half of it. A full disk leaves the old file as it was."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = f"{path}.{os.getpid()}-{threading.get_ident()}.tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, **how)
            fh.flush()
            os.fsync(fh.fileno())   # on the disk before it takes the old one's place: a power cut leaves one of the two
        swap(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def swap(tmp, path):
    """os.replace, tried again for a moment: Windows refuses it while something has the file open."""
    for i in range(TRIES):
        try:
            return os.replace(tmp, path)
        except PermissionError:
            if i == TRIES - 1:
                raise
            time.sleep(WAIT)
