"""Downloads MORE free CC0 instruments from the Versilian Community Sample Library (VCSL, github.com/sgossner/VCSL)
into <studio>\\samples\\_packs\\VCSL_More\\ - only the folders the studio uses, not the whole 5 GB library.
CC0: use for anything, no credit, no royalties. Resumes: files already here are skipped. Run again any time.

MooNxShaDoOW 18 Dec: 'can we get missing instruments with high quality? for all genres?'
"""
import json
import os
import shutil
import sys
import time
import urllib.parse
import urllib.request

import checked_files

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "samples", "_packs", "VCSL_More")
LIC = os.path.join(HERE, "samples", "_licences")
REPO = "sgossner/VCSL"
COMMIT = "c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e"                        # the tested state of the library
UA = {"User-Agent": "shadoows-studio-sample-fetcher/1.0"}
AUDIO = (".wav", ".flac", ".ogg")

# (what the studio calls it, how VCSL names the folder - matched case-insensitively at the START of a folder name,
#  optionally only one sub-folder of it: the sustained notes, not the release tails or other articulations)
WANTED = [
    ("vibraphone", "Vibraphone"),
    ("tenor_sax", "Tenor Saxophone"),
    ("kalimba", "Kalimba"),
    ("tubular_bells", "Tubular Bells 1"),
    ("hand_chimes", "Hand Chimes"),
    ("congas", "Conga"),
    ("bongos", "Bongo"),
    ("darbuka", "Darbuka"),
    ("shaker", "Shaker, Small"),
    ("tambourine", "Tambourine 1"),
    ("cowbells", "Cowbells"),
    ("claps", "Claps"),
    ("fm_piano", "FM Piano"),
    # MooNxShaDoOW 19 Dec: "add any instruments if available and good quality" - each checked by ear-maths first
    # (clean noise floor, clear pitch): about 160 MB more
    ("ocarina", "Ocarina, Typical", "Sustains/"),
    ("pipe_organ", "Pipe Organ", "Quiet/"),
    ("harpsichord", "Harpsichord, Flemish", "Sustains/Low/"),
    ("saxello", "Saxello", "Vibrato/"),
    ("balafon", "Balafon", "Soft Mallet/"),
    ("psaltery", "Psaltery", "Pluck/"),
]


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def get_json(url):
    req = urllib.request.Request(url, headers={**UA, "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


GIT = {}                                                                  # path -> git's own fingerprint of the file


def list_files():
    """Every file of the repo with its size, in one request (falls back to walking folders if GitHub truncates it)."""
    for branch in (COMMIT,):                                              # (one fixed state of the library, the tested one)
        try:
            t = get_json(f"https://api.github.com/repos/{REPO}/git/trees/{branch}?recursive=1")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            raise
        if not t.get("truncated"):
            GIT.update({x["path"]: x["sha"] for x in t["tree"] if x.get("type") == "blob"})
            return branch, [(x["path"], x.get("size", 0)) for x in t["tree"] if x.get("type") == "blob"]
        out = []                                                      # truncated: walk the folders one by one

        def walk(p):
            for x in get_json(f"https://api.github.com/repos/{REPO}/contents/{urllib.parse.quote(p)}?ref={branch}"):
                if x["type"] == "dir":
                    walk(x["path"])
                elif x["type"] == "file":
                    out.append((x["path"], x.get("size", 0)))
        for top in ("Aerophones", "Chordophones", "Electrophones", "Idiophones", "Membranophones"):
            walk(top)
        return branch, out
    raise RuntimeError("could not read the VCSL file list")


def pick(files):
    """-> {studio name: (folder, [(path, size)])} - the first VCSL folder whose name starts with the wanted name."""
    chosen = {}
    for key, want, *sub in WANTED:
        w = want.lower()
        sub = sub[0] if sub else ""
        folders = sorted({"/".join(p.split("/")[:i + 1]) for p, _ in files
                          for i, seg in enumerate(p.split("/")[:-1]) if seg.lower().startswith(w)},
                         key=lambda f: (len(f.split("/")), f))
        if not folders:
            continue
        top = folders[0]
        got = [(p, s) for p, s in files if p.startswith(top + "/" + sub) and p.lower().endswith(AUDIO)]
        if got:
            chosen[key] = (top, got)
    return chosen


def download(url, dst, git=""):
    tmp = dst + ".part"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
        data = r.read()
        if not git or checked_files.git_print(data) != git:
            raise RuntimeError("not the tested file (its fingerprint is different)")
        f.write(data)
    os.replace(tmp, dst)


def main():
    print("Reading the VCSL file list from GitHub...", flush=True)
    try:
        branch, files = list_files()
    except Exception as e:
        print(f"Could not reach GitHub ({str(e)[:120]}).\nCheck the internet connection and run this again "
              "(GitHub allows about 60 look-ups an hour without signing in - waiting an hour also helps).")
        return 1
    chosen = pick(files)
    want = (checked_files._json(checked_files.LOCK).get("packs") or {}).get("VCSL_More") or {}
    if checked_files.listing_print([(p, s, GIT.get(p, "")) for _t, got in chosen.values() for p, s in got]) != want.get("sha256"):
        print("The list of files is not the one the studio was tested with, so nothing was downloaded.")
        return 1
    missing = [w[1] for w in WANTED if w[0] not in chosen]
    todo, total, have = [], 0, 0
    print("\nInstruments to fetch (all CC0):")
    for key, (top, got) in chosen.items():
        size = sum(s for _, s in got)
        print(f"  {key:14s} {len(got):4d} files  {human(size):>8s}   ({top})")
        for p, s in got:
            dst = os.path.join(PACK, *p.split("/"))
            if (os.path.exists(dst) and os.path.getsize(dst) == s) or os.path.exists(os.path.splitext(dst)[0] + ".flac"):
                have += s                                                # (a .flac = the same sample, slimmed)
                continue
            todo.append((p, s, dst))
            total += s
    if missing:
        print("  not found in VCSL (skipped): " + ", ".join(missing))
    print(f"\nTo download: {human(total)} in {len(todo)} files" + (f" ({human(have)} already here)" if have else ""))
    if not todo:
        print("Everything is already here.")
    else:
        free = shutil.disk_usage(HERE).free
        if free < total * 1.2 + 1024 ** 3:
            print(f"Not enough free disk space ({human(free)} free) - free up some room and run this again.")
            return 1
        if "--yes" not in sys.argv and input("Download now? Type Y and press Enter: ").strip().lower() not in ("y", "yes"):   # --yes: the installer
            print("Nothing downloaded.")
            return 0
        failed = []

        def one(job):
            p, s, dst = job
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            url = f"https://raw.githubusercontent.com/{REPO}/{branch}/" + urllib.parse.quote(p)
            for attempt in range(3):
                try:
                    download(url, dst, GIT.get(p, ""))
                    break
                except Exception as e:
                    if attempt == 2:
                        failed.append(p)
                        print(f"\n    problem with {p}: {str(e)[:80]}")
                    time.sleep(3)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8) as ex:                                 # (one after the other these small files took a quarter of an hour)
            for i, _ in enumerate(ex.map(one, todo), 1):
                print(f"\r  {i}/{len(todo)} files", end="", flush=True)
        print()
        if failed:
            print(f"{len(failed)} files failed - run this again later, it only fetches what's missing.")
        import get_free_samples
        get_free_samples.lossless(PACK)
    os.makedirs(LIC, exist_ok=True)
    with open(os.path.join(LIC, "VCSL_More.txt"), "w", encoding="utf-8") as f:
        f.write(f"Pack: VCSL_More (folders of the Versilian Community Sample Library)\nSource: https://github.com/{REPO}\n"
                f"Licence: CC0 1.0 (public domain)\nDownloaded: {time.strftime('%Y-%m-%d')}\nShareable in exports: yes\n")
    os.makedirs(PACK, exist_ok=True)
    with open(os.path.join(PACK, "manifest.json"), "w", encoding="utf-8") as f:   # tells the studio which folder is which
        json.dump({k: top for k, (top, _) in chosen.items()}, f, indent=1)
    print(f"\nDone. The new instruments are in {PACK}\nRestart MooNxShaDoOW's Beat Lab to use them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
