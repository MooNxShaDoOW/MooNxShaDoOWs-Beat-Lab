"""Is a downloaded file the one the studio was tested with? (locks\\files.json: the AI models and the instrument packs; the programs and the packages have
their own lists in install.py and locks\\*.txt.) A file is checked before anything opens it. What doesn't match is set aside as .refused and never used."""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, "locks", "files.json")
try:
    import studio_paths as _sp
    _LOGS = _sp.LOG_DIR
except Exception:
    _LOGS = os.path.join(HERE, "logs")
SEEN = os.path.join(_LOGS, "checked_files.json")   # checked once; again only when the file changes


class Refused(RuntimeError):
    pass


def _json(p):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def known(name):
    return (_json(LOCK).get("models") or {}).get(name)


def model(path, name=None):
    """The path, when the file is the tested one. A name without a fingerprint raises too: ask known() first."""
    want = known(name or os.path.basename(path))
    if not want:
        raise Refused(f"{name or os.path.basename(path)} has no fingerprint in locks/files.json")
    st = os.stat(path)
    mark, key = f"{st.st_size}:{st.st_mtime_ns}:{want}", os.path.normcase(os.path.realpath(path))
    seen = _json(SEEN)
    if seen.get(key) == mark:
        return path
    if sha256(path) != want:
        try:
            os.replace(path, path + ".refused")
        except OSError:
            pass
        raise Refused(f"{os.path.basename(path)} is not the file the studio was tested with (its SHA-256 fingerprint is different), so it wasn't used. "
                      "Usually the download was damaged: run Setup again.")
    try:
        os.makedirs(os.path.dirname(SEEN), exist_ok=True)
        with open(SEEN + ".new", "w", encoding="utf-8") as fh:
            json.dump({**seen, key: mark}, fh, indent=1)
        os.replace(SEEN + ".new", SEEN)
    except OSError:
        pass
    return path


def pack_print(folder, files):
    """One fingerprint for a whole pack: of the list of its files with the SHA-256 of each."""
    from concurrent.futures import ThreadPoolExecutor
    files = sorted(files)
    with ThreadPoolExecutor(8) as ex:
        H = list(ex.map(lambda f: sha256(os.path.join(folder, *f.split("/"))), files))
    return hashlib.sha256("\n".join(f"{f} {h}" for f, h in zip(files, H)).encode("utf-8")).hexdigest()


def pack(name, folder, files):
    want = (_json(LOCK).get("packs") or {}).get(name)
    if not want or len(files) != want["files"] or pack_print(folder, files) != want["sha256"]:
        raise Refused(f"the pack {name} is not the one the studio was tested with, so it wasn't used")


def listing_print(items):
    """The fingerprint of a repository's list of files: (path, size, git's own fingerprint) each."""
    return hashlib.sha256("\n".join(f"{p} {n} {s}" for p, n, s in sorted(items)).encode("utf-8")).hexdigest()


def git_print(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()