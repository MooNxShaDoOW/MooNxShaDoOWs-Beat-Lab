"""Slims MooNxShaDoOW's Beat Lab down before release (MooNxShaDoOW 18 Dec: "lower the folder size", steps 1-4).

Four steps, each shows what it would do and how much it saves, asks first, checks itself, and MOVES what it removes
into _to_delete\\<date>_slim (nothing is deleted - tidy_studio.bat empties _to_delete only after you type DELETE):

  1  SAMPLES  keep only the sample files the studio actually plays (its instrument list, cowbell, hand percussion);
              the rest of each free pack (other instruments, mic positions, PDFs, images, other players' files) moves.
  2  FLAC     the remaining WAV samples -> FLAC: lossless (checked sample by sample), about half the size.
  3  EAR      the listening model (CLAP) saved in half precision: ~390 MB instead of 776 MB. Kept only if it hears the
              same as before on your own beats (checked); the old file moves.
  4  PYTHON   a) packages in the studio's Python that nothing in the studio uses any more (the retired ACE engine's,
                 TensorFlow, ...) are uninstalled - a full list is saved first so anything can be put back;
              b) the second ear (Audiobox) moves into the separator's environment (same PyTorch) - one copy of
                 PyTorch less - only if that changes nothing the separator uses.

Run with: slim_studio.bat  (uses the studio's own Python). Close MooNxShaDoOW's Beat Lab first.
"""
import ast
import glob
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "samples")
PACKS = os.path.join(SAMPLES, "_packs")
BIN = os.path.join(HERE, "_to_delete", time.strftime("%Y-%m-%d_%H%M") + "_slim")
LOGS = os.path.join(HERE, "logs")
sys.path.insert(0, HERE)
DOC_KEEP = re.compile(r"(?i)(licen[cs]e|readme|copying|credits|\.txt$|\.md$|manifest\.json$)")
NOWIN = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}


def gb(n):
    return f"{n / 1024 ** 3:.2f} GB" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.0f} MB"


def size_of(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    t = 0
    for dp, _dn, fns in os.walk(p):
        for f in fns:
            try:
                t += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return t


def ask(q):
    try:
        return input(q + " Type Y and press Enter (anything else skips): ").strip().upper() in ("Y", "YES")
    except EOFError:
        return False


def to_bin(path):
    """Move a file or folder into _to_delete, keeping its place in the studio's tree (same drive: instant)."""
    rel = os.path.relpath(path, HERE)
    dst = os.path.join(BIN, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.replace(path, dst)


def ffmpeg():
    try:
        import studio_paths as sp
        return getattr(sp, "FFMPEG", None) or "ffmpeg"
    except Exception:
        return "ffmpeg"


# ------------------------------------------------------------------------------------------------ 1  samples
def used_sample_files(samples=None):
    """Every pack file the studio can play: exactly what instruments.py would load (same globs, same filters),
    plus the cowbell and the hand percussion. VCSL_More is already only what the studio uses."""
    import instruments as I
    fake = type("F", (), {})()
    fake.root = samples or SAMPLES
    used = set()
    for name, spec in I.SPECS.items():
        globs, keep = spec[0], spec[3]
        if all(g.startswith("studio_built/") for g in globs):
            continue
        for p in I.Instrument._files(fake, globs, keep):
            used.add(os.path.normcase(os.path.abspath(p)))
    for p in glob.glob(os.path.join(samples or SAMPLES, "_packs", "VSCO2_CE", "*", "Percussion", "Cowbell1_Hit_v3*")):
        used.add(os.path.normcase(os.path.abspath(p)))
    return used


def plan_prune(only_packs=None):
    used = used_sample_files()
    moves, total = [], 0
    for pack in sorted(os.listdir(PACKS)) if os.path.isdir(PACKS) else []:
        root = os.path.join(PACKS, pack)
        if not os.path.isdir(root) or pack == "VCSL_More" or (only_packs and pack not in only_packs):
            continue
        for dp, _dn, fns in os.walk(root):
            for f in fns:
                p = os.path.join(dp, f)
                if os.path.normcase(os.path.abspath(p)) in used or DOC_KEEP.search(f):
                    continue
                moves.append(p)
                total += os.path.getsize(p)
    return moves, total, len(used)


def prune(only_packs=None, direct=False):
    """direct=True (fresh downloads in get_free_samples): the tool's own just-downloaded extras are deleted at once."""
    moves, total, n_used = plan_prune(only_packs)
    for p in moves:
        if direct:
            os.remove(p)
        else:
            to_bin(p)
    for pack in os.listdir(PACKS):                                        # folders left empty
        for dp, dn, fns in sorted(os.walk(os.path.join(PACKS, pack)), key=lambda x: -len(x[0])):
            if dp != os.path.join(PACKS, pack) and not os.listdir(dp):
                os.rmdir(dp)
    return len(moves), total, n_used


def step_samples():
    print("\n=== 1  SAMPLES: keep only what the studio plays ===")
    if not os.path.isdir(PACKS):
        print("no sample packs here - skipped")
        return 0
    moves, total, n_used = plan_prune()
    print(f"the studio plays {n_used} pack files; {len(moves)} other files ({gb(total)}) are never used")
    by = {}
    for p in moves:
        k = os.path.relpath(p, PACKS).split(os.sep)[0]
        by[k] = by.get(k, 0) + os.path.getsize(p)
    for k, v in sorted(by.items(), key=lambda x: -x[1]):
        print(f"   {gb(v):>9}  {k}")
    if not moves or not ask(f"Move the {len(moves)} unused files ({gb(total)}) to _to_delete?"):
        return 0
    n, t, _ = prune()
    print(f"moved {n} files, {gb(t)} freed")
    return t


# ------------------------------------------------------------------------------------------------ 2  FLAC
def _pcm(path, ff):
    r = subprocess.run([ff, "-v", "error", "-i", path, "-f", "s32le", "-acodec", "pcm_s32le", "-"], capture_output=True, **NOWIN)
    return r.stdout if r.returncode == 0 else None


def _to_flac(wav, ff):
    flac = os.path.splitext(wav)[0] + ".flac"
    if os.path.exists(flac):
        return None, "flac already there"
    tmp = flac + ".part.flac"
    r = subprocess.run([ff, "-v", "error", "-y", "-i", wav, "-map_metadata", "0", "-c:a", "flac", "-compression_level", "8", tmp],
                       capture_output=True, **NOWIN)
    if r.returncode != 0:
        return None, "could not convert"
    a, b = _pcm(wav, ff), _pcm(tmp, ff)
    if a is None or a != b:                                               # lossless or nothing (float WAVs stay WAV)
        os.remove(tmp)
        return None, "not bit-exact"
    os.replace(tmp, flac)
    return wav, os.path.getsize(wav) - os.path.getsize(flac)


def to_lossless(folder):
    """Fresh downloads (Setup): every WAV under folder becomes a FLAC, and the WAV goes, only when the FLAC gives back exactly the same samples. -> (files, bytes saved)"""
    import numpy as np
    import soundfile as sf

    def one(wav):
        flac, tmp = os.path.splitext(wav)[0] + ".flac", os.path.splitext(wav)[0] + ".part.flac"
        try:
            i = sf.info(wav)
            if os.path.exists(flac) or i.subtype not in ("PCM_16", "PCM_24") or i.channels > 8:
                return 0
            x, sr = sf.read(wav, dtype="int32", always_2d=True)
            sf.write(tmp, x, sr, format="FLAC", subtype=i.subtype)
            y, sr2 = sf.read(tmp, dtype="int32", always_2d=True)
            a, b = os.path.getsize(wav), os.path.getsize(tmp)
            if sr != sr2 or b >= a or not np.array_equal(x, y):
                os.remove(tmp)
                return 0
            os.replace(tmp, flac)
            os.remove(wav)
            return a - b
        except Exception:                                                 # (it stays the WAV it was)
            if os.path.exists(tmp):
                os.remove(tmp)
            return 0
    wavs = [os.path.join(d, f) for d, _dn, fs in os.walk(folder) for f in fs if f.lower().endswith(".wav")]
    with ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 2) // 2))) as ex:
        got = [n for n in ex.map(one, wavs) if n]
    return len(got), sum(got)


def step_flac():
    print("\n=== 2  FLAC: lossless, about half the size ===")
    wavs = [p for p in glob.glob(os.path.join(PACKS, "**", "*.wav"), recursive=True)]
    if not wavs:
        print("no WAV samples left - skipped")
        return 0
    tot = sum(os.path.getsize(p) for p in wavs)
    print(f"{len(wavs)} WAV samples ({gb(tot)}). Each one is converted, then decoded again and compared sample by sample;")
    print("only exact copies replace the WAV (the WAV moves to _to_delete).")
    if not ask(f"Convert {len(wavs)} samples to FLAC?"):
        return 0
    ff, saved, done, skipped = ffmpeg(), 0, 0, {}
    with ThreadPoolExecutor(max_workers=max(2, min(6, (os.cpu_count() or 4) // 2))) as ex:
        for i, (wav, res) in enumerate(ex.map(lambda p: _to_flac(p, ff), wavs), 1):
            if wav:
                to_bin(wav)
                saved += res
                done += 1
            else:
                skipped[res] = skipped.get(res, 0) + 1
            if i % 50 == 0 or i == len(wavs):
                print(f"\r   {i}/{len(wavs)}  saved {gb(saved)}", end="", flush=True)
    print(f"\nconverted {done}, {gb(saved)} freed" + (f"; kept as WAV: {skipped}" if skipped else ""))
    idx = os.path.join(SAMPLES, "_index")                                 # the instrument index rebuilds itself
    if os.path.isdir(idx):
        to_bin(idx)
    return saved


# ------------------------------------------------------------------------------------------------ 3  ear
def step_ear():
    print("\n=== 3  EAR: the listening model in half precision ===")
    import critic as K
    fp16 = getattr(K, "FP16_FILE", os.path.join(K.MODEL_DIR, "clap_fp16.safetensors"))
    bins = glob.glob(os.path.join(K.MODEL_DIR, "models--laion--larger_clap_general", "snapshots", "*", "pytorch_model.bin"))
    if os.path.exists(fp16) and not bins:
        print("already done - skipped")
        return 0
    if not bins:
        print("the listening model isn't downloaded here - skipped")
        return 0
    if not ask(f"Make a half-size copy of the listening model, check it, then retire the {gb(size_of(bins[0]))} original?"):
        return 0
    import numpy as np
    import torch
    from safetensors.torch import save_file
    beats = sorted(glob.glob(os.path.join(getattr(__import__("studio_paths"), "BEATS_DIR", HERE), "*.mp3")))[:8]
    texts = ["trap beat with 808 bass and hi-hats", "a warm electric piano", "orchestral strings", "a choir", "boom bap drums"]
    K._STATE["model"] = None
    m32, proc = K._load_one(K.MODEL_IDS[0], prefer_fp16=False)
    def embs(model):
        K._STATE["model"], K._STATE["proc"] = model, proc
        K._STATE["text_cache"] = {}                                       # don't compare a cache with itself
        K._EMB_CACHE.clear()
        a = [np.asarray(K._embed_audio_uncached(p, ffmpeg(), 2), float) for p in beats]
        t = np.asarray(K.embed_text(texts), float)
        return a, t
    a32, t32 = embs(m32)
    sd = {k: (v.half() if v.is_floating_point() else v).contiguous() for k, v in m32.state_dict().items()}
    tmp = fp16 + ".part"
    save_file(sd, tmp)
    os.replace(tmp, fp16)
    del m32
    m16, _ = K._load_one(K.MODEL_IDS[0], prefer_fp16=True)
    a16, t16 = embs(m16)
    K._STATE["model"] = None
    cos = lambda x, y: float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12))
    worst = min([cos(x, y) for x, y in zip(a32, a16) if x is not None and y is not None] + [cos(x, y) for x, y in zip(t32, t16)])
    print(f"checked on {len(beats)} of your beats + {len(texts)} descriptions: the two models agree {worst * 100:.3f}% (worst case)")
    if worst < 0.999:
        os.remove(fp16)
        print("not close enough - kept the original model, removed the copy")
        return 0
    saved = size_of(bins[0]) - os.path.getsize(fp16)
    to_bin(bins[0])
    print(f"done: the half-size model is in use, {gb(saved)} freed")
    return saved


# ------------------------------------------------------------------------------------------------ 4  python
KEEP_ALWAYS = {"pip", "setuptools", "wheel", "uv", "pywin32", "demucs", "yt-dlp", "yt-dlp-ejs", "torchcodec", "certifi",
               "truststore", "safetensors"}   # run as 'python -m', loaded by other packages, or Windows plumbing


def _norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def studio_imports():
    """Top-level modules imported anywhere in the studio's own code (not its venvs, samples or bin)."""
    mods, local = set(), set()
    files = []
    for dp, dn, fns in os.walk(HERE):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("_to_delete", "samples", "beats", "models", "logs",
                                                                       "runtime", "sep_models", "__pycache__", "webview_data")]
        for f in fns:
            if f.endswith(".py"):
                files.append(os.path.join(dp, f))
                local.add(f[:-3])
    for p in files:
        try:
            tree = ast.parse(open(p, encoding="utf-8", errors="ignore").read())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                mods.add(node.module.split(".")[0])
    return mods - local


def needed_dists():
    from importlib import metadata as md
    from packaging.requirements import Requirement
    pd = md.packages_distributions()
    want = {_norm(d) for m in studio_imports() for d in pd.get(m, [])} | {_norm(k) for k in KEEP_ALWAYS}
    dists = {_norm(d.metadata["Name"]): d for d in md.distributions() if d.metadata and d.metadata["Name"]}
    seen, stack = set(), [(w, frozenset()) for w in want]
    while stack:
        n, extras = stack.pop()
        if (n, extras) in seen:
            continue
        seen.add((n, extras))
        d = dists.get(n)
        if d is None:
            continue
        for r in d.requires or []:
            try:
                req = Requirement(r)
            except Exception:
                continue
            envs = [{"extra": e} for e in extras] or [{"extra": ""}]
            if req.marker is None or any(req.marker.evaluate(e) for e in envs):
                stack.append((_norm(req.name), frozenset(req.extras)))
    keep = {n for n, _ in seen}
    return keep, dists


def uv_exe():
    for c in (shutil.which("uv"), os.path.join(os.path.expanduser("~"), ".local", "bin", "uv.exe"),
              os.path.join(HERE, "runtime", "uv.exe")):
        if c and os.path.exists(c):
            return c
    return None


def import_check(py, code):
    r = subprocess.run([py, "-c", code], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, **NOWIN)
    return r.returncode == 0, (r.stderr or "").strip().splitlines()[-1:] if r.returncode else []


def step_python():
    print("\n=== 4  PYTHON: packages nothing uses + one PyTorch copy less ===")
    uv = uv_exe()
    if not uv:
        print("uv not found - skipped (it comes with fix_ai_ears_v2 / the installer)")
        return 0
    py = sys.executable
    keep, dists = needed_dists()
    extra = sorted(n for n in dists if n not in keep)
    sizes = {}
    for n in extra:
        try:
            sizes[n] = sum(os.path.getsize(f.locate()) for f in (dists[n].files or []) if os.path.exists(f.locate()))
        except Exception:
            sizes[n] = 0
    saved = 0
    if extra:
        tot = sum(sizes.values())
        print(f"a) {len(extra)} packages in the studio's Python that no studio file imports ({gb(tot)}):")
        print("   " + ", ".join(sorted(extra, key=lambda n: -sizes[n])[:40]) + (" ..." if len(extra) > 40 else ""))
        if ask(f"Uninstall them ({gb(tot)})? A list is saved first so they can be put back."):
            os.makedirs(LOGS, exist_ok=True)
            frz = os.path.join(LOGS, f"packages_before_slim_{time.strftime('%Y%m%d_%H%M')}.txt")
            with open(frz, "w", encoding="utf-8") as fh:
                fh.write(subprocess.run([uv, "pip", "freeze", "--python", py], capture_output=True, text=True, encoding="utf-8", errors="replace", **NOWIN).stdout)
            r = subprocess.run([uv, "pip", "uninstall", "--python", py] + [dists[n].metadata["Name"] for n in extra],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", **NOWIN)
            ok, err = import_check(py, "import studio_mcp, critic, composer, remix_composer, instruments, sample_library, "
                                       "report_to_word, report_i18n, request_i18n; import demucs.separate, yt_dlp")
            if ok:
                saved += tot
                rb = os.path.join(HERE, "restore_python_packages.bat")          # one click back, if ever needed
                with open(rb, "w", encoding="utf-8", newline="\r\n") as fh:
                    fh.write("@echo off\ntitle Put back the Python packages slim_studio removed\ncd /d \"%~dp0\"\n"
                             f"\"{uv}\" pip install --python \".venv\\Scripts\\python.exe\" -r \"{frz}\"\necho.\necho Done.\npause\n")
                print(f"done: {gb(tot)} freed, the studio still loads. To put them back: restore_python_packages.bat")
            else:
                print(f"the studio didn't load afterwards ({err}) - putting everything back from {frz} ...")
                subprocess.run([uv, "pip", "install", "--python", py, "-r", frz], **NOWIN)
                print("put back. Nothing changed.")
    else:
        print("a) nothing unused in the studio's Python")
    aes, sep = os.path.join(HERE, ".aes_venv"), os.path.join(HERE, ".sep_venv")
    aes_py, sep_py = os.path.join(aes, "Scripts", "python.exe"), os.path.join(sep, "Scripts", "python.exe")
    if os.path.exists(aes_py) and os.path.exists(sep_py):
        r = subprocess.run([uv, "pip", "freeze", "--python", aes_py], capture_output=True, text=True, encoding="utf-8", errors="replace", **NOWIN)
        pin = next((l.strip() for l in r.stdout.splitlines() if l.lower().startswith("audiobox")), "audiobox_aesthetics")
        dry = subprocess.run([uv, "pip", "install", "--python", sep_py, "--dry-run", pin], capture_output=True, text=True, encoding="utf-8", errors="replace", **NOWIN)
        changes = [l for l in (dry.stdout + dry.stderr).splitlines() if re.match(r"^\s*-\s+\S+==", l)]
        if dry.returncode != 0 or changes:
            print(f"b) the second ear can't share the separator's environment without changing it "
                  f"({len(changes)} package(s) would change) - both kept as they are")
        else:
            sz = size_of(aes)
            print("b) the second ear (Audiobox) fits into the separator's environment without changing anything there")
            if ask(f"Move it in and retire its own environment ({gb(sz)})?"):
                subprocess.run([uv, "pip", "install", "--python", sep_py, pin], capture_output=True, **NOWIN)
                ok1, e1 = import_check(sep_py, "import audiobox_aesthetics, audio_separator")
                if ok1:
                    to_bin(aes)
                    saved += sz
                    print(f"done: {gb(sz)} freed - the second ear now runs from .sep_venv")
                else:
                    print(f"the check failed ({e1}) - the second ear keeps its own environment")
    return saved


def main():
    print("SLIM MOONXSHADOOW'S BEAT LAB  (close the app first; nothing is deleted - removed things go to _to_delete)")
    before = size_of(HERE)
    print(f"the studio folder now: {gb(before)}")
    freed = 0
    for step in (step_samples, step_flac, step_ear, step_python):
        try:
            freed += step() or 0
        except Exception as e:
            print(f"   that step stopped: {type(e).__name__}: {str(e)[:160]} - nothing else was changed by it")
    print(f"\nmoved out / freed: {gb(freed)}.  Run tidy_studio.bat and type DELETE there to empty _to_delete for good.")
    print("Restart MooNxShaDoOW's Beat Lab afterwards.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
