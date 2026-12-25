"""Fetches only the recordings the studio plays out of a big free pack (get_free_samples.py).

Setup used to download every pack whole (5.8 GB) and delete the half the studio never plays. Now it reads the pack's table of contents first, asks
instruments.py which files it would play, and fetches those alone, several at a time. A zip on a server that can send parts is read in place; a pack that
lives in a GitHub repository is fetched file by file from one fixed commit. Every file is checked (the zip's CRC, or git's own fingerprint of the file).
Anything unexpected raises an error, and get_free_samples.py downloads the whole pack the old way.
"""
import io
import json
import os
import shutil
import struct
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed

import checked_files

HEAD = {"User-Agent": "ai-studio-sample-fetcher/1.0"}
AT_ONCE = 8                     # downloads side by side
PIECE = 8 * 2 ** 20             # neighbours in a zip travel together, up to this much
GAP = 64 * 2 ** 10              # ... over a hole of at most this much


def _get(url, first=None, last=None, tries=4):
    want = None if first is None else last - first + 1
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={**HEAD, **({"Range": f"bytes={first}-{last}"} if want else {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                if want and r.status != 206:
                    raise ValueError("this server doesn't send parts")
                data = r.read()
            if want and len(data) != want:
                raise OSError("the answer was cut short")
            return data
        except ValueError:
            raise
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(1.5 * 2 ** k)


class _Remote(io.RawIOBase):
    """A file on a server, for zipfile to read the table of contents from."""

    def __init__(self, url):
        req = urllib.request.Request(url, headers={**HEAD, "Range": "bytes=0-0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            if r.status != 206:
                raise ValueError("this server doesn't send parts")
            self.size = int(r.headers["Content-Range"].split("/")[1])
        self.url, self.at = url, 0
        self.tail_at = max(0, self.size - 2 ** 20)
        self.tail = _get(url, self.tail_at, self.size - 1)

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, n, how=0):
        self.at = n + (0, self.at, self.size)[how]
        return self.at

    def readinto(self, b):
        n = min(len(b), self.size - self.at)
        if n <= 0:
            return 0
        x = self.tail[self.at - self.tail_at:][:n] if self.at >= self.tail_at else _get(self.url, self.at, self.at + n - 1)
        b[:len(x)] = x
        self.at += len(x)
        return len(x)


def wanted(name, files):
    """Which files of a pack the studio plays or must keep (its licence, its readme): asked of the same code that trims a pack on the disk, on a tree of empty files."""
    import slim_studio
    with tempfile.TemporaryDirectory(prefix="beatlab_pack_") as d:
        root = os.path.join(d, "_packs", name)
        for f in files:
            p = os.path.join(root, *f.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").close()
        used = slim_studio.used_sample_files(d)
        return [f for f in files if os.path.normcase(os.path.abspath(os.path.join(root, *f.split("/")))) in used or slim_studio.DOC_KEEP.search(f.split("/")[-1])]


def _safe(f):
    return bool(f) and not f.startswith(("/", "\\")) and ".." not in f.split("/") and ":" not in f and "\\" not in f


def _save(dest, f, data):
    p = os.path.join(dest, *f.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".new", "wb") as fh:
        fh.write(data)
    os.replace(p + ".new", p)


def _run(jobs, total, say):
    """Runs the downloads side by side. A job is (function, bytes)."""
    done, t0, last = 0, time.time(), 0.0
    with ThreadPoolExecutor(AT_ONCE) as ex:
        F = {ex.submit(fn): n for fn, n in jobs}
        try:
            for f in as_completed(F):
                f.result()
                done += F[f]
                if say and (time.time() - last > 1 or done == total):
                    last = time.time()
                    say(done, total, done / max(1e-6, time.time() - t0))
        except BaseException:
            for f in F:
                f.cancel()
            raise


def from_zip(name, url, dest, say=None):
    """-> (files, bytes fetched, bytes of the whole pack)"""
    far = _Remote(url)
    with zipfile.ZipFile(io.BufferedReader(far, 2 ** 16)) as z:
        I = {i.filename: i for i in z.infolist() if not i.is_dir() and _safe(i.filename)}
        edge = z.start_dir
    take = sorted((I[f] for f in wanted(name, list(I))), key=lambda i: i.header_offset)
    if not take or any(i.compress_type not in (0, 8) or i.flag_bits & 1 for i in take):
        raise ValueError("this zip has to be read whole")
    starts = sorted(i.header_offset for i in I.values()) + [edge]
    after = {a: b for a, b in zip(starts, starts[1:])}                        # where the next file begins
    have = lambda i: os.path.isfile(os.path.join(dest, *i.filename.split("/"))) and os.path.getsize(os.path.join(dest, *i.filename.split("/"))) == i.file_size
    groups = []
    for i in take:
        if have(i):                                                           # (a stopped Setup goes on where it was)
            continue
        a, b = i.header_offset, after[i.header_offset]
        if groups and a - groups[-1][1] <= GAP and b - groups[-1][0] <= PIECE:
            groups[-1][1] = b
            groups[-1][2].append(i)
        else:
            groups.append([a, b, [i]])

    def one(g):
        raw = _get(url, g[0], g[1] - 1)
        for i in g[2]:
            o = i.header_offset - g[0]
            if raw[o:o + 4] != b"PK\x03\x04":
                raise ValueError("the zip isn't laid out as its table of contents says")
            o += 30 + sum(struct.unpack("<HH", raw[o + 26:o + 30]))
            x = raw[o:o + i.compress_size]
            x = zlib.decompress(x, -15) if i.compress_type == 8 else x
            if len(x) != i.file_size or zlib.crc32(x) != i.CRC:
                raise OSError("a file arrived damaged: " + i.filename)
            _save(dest, i.filename, x)
    n = sum(g[1] - g[0] for g in groups)
    _run([(lambda g=g: one(g), g[1] - g[0]) for g in groups], n, say)
    checked_files.pack(name, dest, [i.filename for i in take])
    return len(take), n, far.size


def from_github(name, repo, commit, dest, say=None):
    """The same for a pack that is a repository: one fixed commit, each file checked against git's fingerprint."""
    tree = json.loads(_get(f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1"))
    if tree.get("truncated"):
        raise ValueError("the list of files is incomplete")
    top = f"{repo.split('/')[-1]}-master/"                                    # (the folder the repository's own zip has)
    I = {top + x["path"]: x for x in tree["tree"] if x["type"] == "blob" and _safe(x["path"])}
    take = wanted(name, list(I))
    if not take:
        raise ValueError("nothing to play in this pack")

    def one(f):
        x = I[f]
        data = _get(f"https://raw.githubusercontent.com/{repo}/{commit}/" + urllib.parse.quote(x["path"]))
        if checked_files.git_print(data) != x["sha"]:
            raise OSError("a file arrived damaged: " + f)
        _save(dest, f, data)
    left = [f for f in take if not (os.path.isfile(os.path.join(dest, *f.split("/"))) and os.path.getsize(os.path.join(dest, *f.split("/"))) == I[f]["size"])]
    n = sum(I[f]["size"] for f in left)
    _run([(lambda f=f: one(f), I[f]["size"]) for f in left], n, say)
    checked_files.pack(name, dest, take)
    return len(take), n, sum(x["size"] for x in I.values())


def fetch(name, source, dest, say=None):
    """source: a zip's address, or "owner/repo@commit". The pack appears at dest when all of it is there."""
    part = dest + ".fetching"
    os.makedirs(part, exist_ok=True)
    if source.startswith("https://"):
        r = from_zip(name, source, part, say)
    else:
        repo, commit = source.split("@")
        r = from_github(name, repo, commit, part, say)
    if os.path.isdir(dest) and not os.listdir(dest):
        os.rmdir(dest)
    os.replace(part, dest)
    return r


def whole(name, folder):
    """A pack that was downloaded and unpacked whole: the files the studio plays must be the tested ones too."""
    F = [os.path.relpath(os.path.join(d, f), folder).replace(os.sep, "/") for d, _dn, fs in os.walk(folder) for f in fs]
    checked_files.pack(name, folder, wanted(name, F))


def drop(dest):
    shutil.rmtree(dest + ".fetching", ignore_errors=True)
