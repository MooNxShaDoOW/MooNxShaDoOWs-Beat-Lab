"""Downloads the FREE, licence-clean instrument libraries into <studio>\\samples\\_packs\\ (CC0 / public domain only:
use for anything, no credit, no royalties). Resumes if interrupted, skips packs already there, writes a licence file
per pack into samples\\_licences\\. Only the files the studio plays are fetched (about 2.5 GB) and kept, lossless. Run again any time - only what's missing is fetched.

Synth sounds, 808s, trap/drill drums, electric piano and organ are NOT downloaded: the studio builds those itself.
"""
import os
import shutil
import sys
import time
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "samples")
PACKS = os.path.join(SAMPLES, "_packs")
LIC = os.path.join(SAMPLES, "_licences")

PACKS_LIST = [
    # name, url, licence, what it gives the studio, approx size
    ("VCSL_Keys", "https://versilian-studios.com/Distro/VCSL_Keys.zip",
     "CC0 1.0 (public domain) - Versilian Studios, derivative of VCSL", "grand + upright pianos", "680 MB"),
    ("VSCO2_CE", "https://codeload.github.com/sgossner/VSCO-2-CE/zip/refs/heads/master",
     "CC0 1.0 (public domain) - Versilian Studios Chamber Orchestra 2 Community Edition",
     "strings, brass, woodwinds, orchestral percussion", "about 3 GB"),
    ("Karoryfer_Meatbass", "https://github.com/sfzinstruments/karoryfer.meatbass/releases/download/v1.001/Karoryfer.Meatbass.v1.001.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "upright (double) bass", "?"),
    # --- round 2 (16 Dec): guitars, electric basses, saxophones - all CC0 per sfzinstruments.github.io ---
    ("Karoryfer_Black_And_Green_Guitars", "https://github.com/sfzinstruments/karoryfer.black-and-green-guitars/releases/download/v1.000/Karoryfer_Black_And_Green_Guitars_1000.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "2 hollowbody electric guitars", "500 MB"),
    ("Karoryfer_Shinyguitar", "https://github.com/sfzinstruments/karoryfer.shinyguitar/releases/download/v1.002/Karoryfer.Shinyguitar.v1.002.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "archtop guitar (clean / jazz / R&B)", "352 MB"),
    ("Karoryfer_Emilyguitar", "https://github.com/sfzinstruments/karoryfer.emilyguitar/releases/download/v1.001/Karoryfer.Emilyguitar.v1.001.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "SG-style electric guitar (rock)", "98 MB"),
    ("Karoryfer_Fashionbass", "https://github.com/sfzinstruments/karoryfer.fashionbass/releases/download/v1.001/Karoryfer.Fashionbass.v1.001.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "jazz-style electric bass", "301 MB"),
    ("Karoryfer_Black_And_Blue_Basses", "https://github.com/sfzinstruments/karoryfer.black-and-blue-basses/releases/download/v1.002/Black_And_Blue_Basses_1002.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "2 five-string electric basses (finger + pick)", "about 1 GB"),
    ("Karoryfer_Weresax", "https://github.com/sfzinstruments/karoryfer.weresax/releases/download/v1.003/Karoryfer.Weresax.v.1.003.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "alto saxophone", "188 MB"),
    ("Karoryfer_Bear_Sax", "https://github.com/sfzinstruments/karoryfer.bear-sax/releases/download/v1.004/Karoryfer.Bear_Sax.v1.004.zip",
     "CC0 1.0 (public domain) - Karoryfer Samples", "baritone saxophone", "?"),
]


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def _cert_problem(e) -> bool:
    """Python couldn't verify the site's certificate (19 Dec, a friend's PC: versilian-studios.com, 'unable to get issuer
    certificate' - the site leaves out a middle certificate that Windows fetches by itself, Python doesn't)."""
    import ssl
    r = getattr(e, "reason", e)
    return isinstance(r, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(e)


def _curl_download(url, dst):
    """The same download with Windows' own curl (built into Windows 10/11): it checks the certificate the Windows way,
    fetching a missing middle certificate itself. Verification stays ON. Resumes a part-file; prints progress lines."""
    import subprocess
    import threading
    curl = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe")
    if not os.path.isfile(curl):
        curl = shutil.which("curl") or ""
    if not curl:
        raise RuntimeError("the site's certificate couldn't be checked and Windows' curl isn't available")
    tmp = dst + ".part"
    print("    the site's certificate needs Windows' own check - downloading with Windows' curl", flush=True)
    cmd = [curl, "-L", "--fail", "--retry", "3", "--silent", "--show-error", "-A", "ai-studio-sample-fetcher/1.0",
           "-C", "-", "-o", tmp, url]
    box = {}
    th = threading.Thread(target=lambda: box.update(r=subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")), daemon=True)
    th.start()
    t0 = time.time()
    while th.is_alive():
        th.join(1.0)
        if os.path.exists(tmp):
            print(f"\r    {human(os.path.getsize(tmp))}  ({int(time.time() - t0)} s)      ", end="", flush=True)
    print()
    r = box.get("r")
    if r is None or r.returncode != 0:
        raise RuntimeError("curl: " + ((r.stderr or r.stdout).strip()[-160:] if r else "didn't run"))
    os.replace(tmp, dst)


def download(url, dst):
    try:
        return _download_py(url, dst)
    except Exception as e:
        if _cert_problem(e):
            return _curl_download(url, dst)
        raise


def _download_py(url, dst):
    tmp = dst + ".part"
    have = os.path.getsize(tmp) if os.path.exists(tmp) else 0
    req = urllib.request.Request(url, headers={"User-Agent": "ai-studio-sample-fetcher/1.0",
                                               **({"Range": f"bytes={have}-"} if have else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        if have and r.status != 206:   # server ignored the resume: start over
            have = 0
        total = r.headers.get("Content-Length")
        total = (int(total) + have) if total else None
        done, t0, last = have, time.time(), 0
        with open(tmp, "ab" if have else "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
                done += len(b)
                if time.time() - last > 1:
                    last = time.time()
                    sp = (done - have) / max(1e-6, time.time() - t0)
                    print(f"\r    {human(done)}" + (f" of {human(total)} ({100 * done / total:.0f}%)" if total else "")
                          + f"  {human(sp)}/s      ", end="", flush=True)
    print()
    os.replace(tmp, dst)


# a pack that lives in a repository: the commit its files are taken from (fetch_parts.py); the other packs are read out of their zip
REPOS = {"VSCO2_CE": "sgossner/VSCO-2-CE@440300901dfe9275fd84e0b7763af1f8443ae62e"}


def only_what_plays(name, url, dest):
    """The recordings the studio plays, without the rest of the pack. -> True when they are here."""
    import fetch_parts
    try:
        say = lambda a, b, s: print(f"\r    {human(a)} of {human(b)} ({100 * a / b:.0f}%)  {human(s)}/s      ", end="", flush=True)
        n, got, whole = fetch_parts.fetch(name, REPOS.get(name, url), dest, say)
        print(f"\n    fetched the {n} files the studio plays: {human(got)} instead of {human(whole)}")
        return True
    except Exception as e:
        print(f"\n    (couldn't fetch parts of it: {str(e)[:100]} - downloading all of it)")
        fetch_parts.drop(dest)
        return False


def lossless(dest):
    """Half the space, exactly the same sound."""
    try:
        import slim_studio
        n, saved = slim_studio.to_lossless(dest)
        if n:
            print(f"    stored {n} recordings as FLAC, lossless ({human(saved)} less)")
    except Exception as e:
        print(f"    (kept as WAV: {str(e)[:80]})")


# 25 Dec: an instrument may start to play other recordings of a pack that was trimmed to what an older version played
LATER = {"Karoryfer_Bear_Sax": "*_looped_p.*"}


def short_of(name, packs=None):
    """Is a pack that is already here missing recordings the studio plays now?"""
    import glob
    root = os.path.join(packs or PACKS, name)
    return name in LATER and not glob.glob(os.path.join(root, "**", LATER[name]), recursive=True)


def fill_up(src, dest):
    """Puts the recordings a pack is missing beside the ones that are here; nothing is replaced. -> how many"""
    n = 0
    for dp, _dn, fns in os.walk(src):
        for f in fns:
            to = os.path.join(dest, os.path.relpath(os.path.join(dp, f), src))
            if not os.path.exists(to) and not os.path.exists(os.path.splitext(to)[0] + ".flac"):
                os.makedirs(os.path.dirname(to), exist_ok=True)
                os.replace(os.path.join(dp, f), to)
                n += 1
    shutil.rmtree(src, ignore_errors=True)
    return n


def main():
    os.makedirs(PACKS, exist_ok=True)
    os.makedirs(LIC, exist_ok=True)
    free = shutil.disk_usage(HERE).free
    print(f"Free disk space: {human(free)} (needs about 9 GB while unpacking)\n")
    if free < 9 * 1024 ** 3:
        print("Not enough free space - free up some room and run this again.")
        return 1
    import fetch_parts
    ok, failed = [], []
    for i, (name, url, lic, what, size) in enumerate(PACKS_LIST, 1):
        dest = os.path.join(PACKS, name)
        print(f"[{i}/{len(PACKS_LIST)}] {name} - {what} ({size})")
        here = os.path.isdir(dest) and bool(os.listdir(dest))
        if here and not short_of(name):
            print("    already here - skipped")
            ok.append(name)
            continue
        z = os.path.join(PACKS, name + ".zip")
        for attempt in range(3):
            try:
                if here or os.path.exists(z) or not only_what_plays(name, url, dest):
                    if not os.path.exists(z):
                        download(url, z)
                    print("    unpacking...", flush=True)
                    with zipfile.ZipFile(z) as zf:
                        zf.extractall(dest + ".unpacking")
                    fetch_parts.whole(name, dest + ".unpacking")          # (its fingerprint, before any of it is used)
                    if here:                                             # an older, trimmed pack: only what it is missing
                        fill_up(dest + ".unpacking", dest)
                    else:
                        os.replace(dest + ".unpacking", dest)
                    os.remove(z)   # the studio's own temp download - the unpacked files stay
                try:                                                     # keep only what the studio plays (18 Dec)
                    import slim_studio
                    n_, t_, _u = slim_studio.prune(only_packs=[name], direct=True)
                    if n_:
                        print(f"    trimmed {n_} files the studio never plays ({t_ / 1024 ** 2:.0f} MB)")
                except Exception as e_:
                    print(f"    (trim skipped: {str(e_)[:80]})")
                lossless(dest)
                with open(os.path.join(LIC, name + ".txt"), "w", encoding="utf-8") as f:
                    f.write(f"Pack: {name}\nWhat: {what}\nSource: {url}\nLicence: {lic}\n"
                            f"Downloaded: {time.strftime('%Y-%m-%d')}\nShareable in exports: yes (public domain)\n")
                ok.append(name)
                print("    done")
                break
            except fetch_parts.checked_files.Refused as e:
                print(f"    {e}")
                shutil.rmtree(dest + ".unpacking", ignore_errors=True)
                if os.path.exists(z):
                    os.remove(z)
            except zipfile.BadZipFile:
                print("    the download was damaged - fetching it again")
                if os.path.exists(z):
                    os.remove(z)
            except Exception as e:
                print(f"\n    problem: {str(e)[:120]} - retrying in 10 s ({attempt + 1}/3)")
                time.sleep(10)
        else:
            failed.append(name)
            shutil.rmtree(dest + ".unpacking", ignore_errors=True)
    print(f"\nDone: {len(ok)} of {len(PACKS_LIST)} packs in {PACKS}")
    if failed:
        print("Not downloaded (run this again later, it resumes): " + ", ".join(failed))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
