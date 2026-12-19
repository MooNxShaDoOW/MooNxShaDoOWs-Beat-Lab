"""The user's OWN sounds (19 Dec, MooNxShaDoOW: "make it so users can change how an instrument sounds and save it as an
extra" + "allow users to add their instruments ... its their choice and consequence"). Everything stays on this PC.

Two kinds, both kept in <studio>/samples/_mine/ (never uploaded, never part of a release):
  variant  a recipe on top of one of the studio's instruments - the Sound editor's sliders (tone, attack, length,
           octave, width, drive, room, vibrato, level). Only the recipe is stored: tiny, and shareable as words.
  import   the user's own audio files: ONE file (played across the keyboard from its measured pitch) or a folder of
           notes. Files are checked (pitch, silence, clipping, noise, clicks) and copied to _mine/<id>/ as
           <id>_<note>[_vlN].<ext>, so the studio's normal sampler (instruments.Instrument) plays them.

sounds.json: {"version": 1, "sounds": {id: {"name", "type", "base"?, "recipe"?, "kind", "files"?, "made"}}}
ids are "my_<slug>" - never the same as one of the studio's own instruments.
"""
import json
import math
import os
import re
import shutil
import time

import numpy as np

SR = 44100
MINE = "_mine"
FILE = "sounds.json"
AUDIO_EXT = (".wav", ".flac", ".ogg", ".mp3", ".aif", ".aiff", ".m4a")
MAX_FILE_MB = 60
MAX_FILES = 128

# the Sound editor's sliders: key -> (lowest, highest, neutral). The UI shows the same ranges.
RECIPE = {
    "tone":    (-1.0, 1.0, 0.0),     # darker <-> brighter
    "attack":  (0.0, 1.0, 0.0),      # 0 = as recorded, 1 = a slow 250 ms swell
    "length":  (0.25, 2.0, 1.0),     # how long notes ring / are held (x)
    "octave":  (-2, 2, 0),           # whole octaves
    "width":   (0.0, 1.0, 0.0),      # detuned copies left and right (chorus-like)
    "drive":   (0.0, 1.0, 0.0),      # warm saturation -> grit
    "room":    (0.0, 1.0, 0.0),      # its own small reverb
    "vibrato": (0.0, 1.0, 0.0),      # gentle pitch wobble (5.5 Hz)
    "level":   (-12.0, 6.0, 0.0),    # dB
}


def clean_recipe(r) -> dict:
    """Only known sliders, each clamped to its range; neutral values dropped (so the default sound = {})."""
    out = {}
    for k, (lo, hi, neutral) in RECIPE.items():
        try:
            v = float((r or {}).get(k, neutral))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(v):
            continue
        v = min(hi, max(lo, v))
        if k == "octave":
            v = int(round(v))
        else:
            v = round(v, 3)
        if v != neutral:
            out[k] = v
    return out


def _dir(samples_dir):
    return os.path.join(samples_dir, MINE)


def load(samples_dir) -> dict:
    try:
        with open(os.path.join(_dir(samples_dir), FILE), encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d.get("sounds"), dict) else {"version": 1, "sounds": {}}
    except Exception:
        return {"version": 1, "sounds": {}}


def _save(samples_dir, d):
    os.makedirs(_dir(samples_dir), exist_ok=True)
    p = os.path.join(_dir(samples_dir), FILE)
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


def slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", (name or "").lower()).strip("_")[:28]
    return s or "sound"


def new_id(samples_dir, name: str) -> str:
    have = set(load(samples_dir)["sounds"])
    base = "my_" + slug(name)
    i, out = 2, base
    while out in have or os.path.exists(os.path.join(_dir(samples_dir), out)):
        out, i = f"{base}_{i}", i + 1
    return out


def clean_name(name: str) -> str:
    n = re.sub(r"[\x00-\x1f<>\"\\/|?*]", "", str(name or "")).strip()
    return re.sub(r"\s+", " ", n)[:40]


def names(samples_dir) -> dict:
    """id -> the name the user gave it."""
    return {k: v.get("name") or k for k, v in load(samples_dir)["sounds"].items()}


def register(samples_dir, SPECS: dict, FIXED_OCTAVE: dict) -> list:
    """Adds the user's imported sounds to the sampler's SPECS (their files carry measured, exact note names)."""
    ids = []
    for sid, s in load(samples_dir)["sounds"].items():
        if s.get("type") == "import" and sid.startswith("my_"):
            SPECS[sid] = ([f"{MINE}/{sid}/*"], "sustain" if s.get("kind") == "sustain" else "decay",
                          0.3 if s.get("kind") == "sustain" else 0.2, None, 0)
            FIXED_OCTAVE[sid] = 0
            ids.append(sid)
    return ids


def save_variant(samples_dir, base: str, name: str, recipe: dict, sid: str = "") -> dict:
    name = clean_name(name)
    if not name:
        return {"ok": False, "why": "give it a name"}
    d = load(samples_dir)
    if sid and sid in d["sounds"] and d["sounds"][sid].get("type") == "variant":
        d["sounds"][sid].update({"name": name, "base": base, "recipe": clean_recipe(recipe)})
    else:
        sid = new_id(samples_dir, name)
        d["sounds"][sid] = {"name": name, "type": "variant", "base": base, "recipe": clean_recipe(recipe),
                            "made": time.strftime("%Y-%m-%d")}
    _save(samples_dir, d)
    return {"ok": True, "id": sid}


def rename(samples_dir, sid: str, name: str) -> dict:
    name = clean_name(name)
    d = load(samples_dir)
    if sid not in d["sounds"] or not name:
        return {"ok": False}
    d["sounds"][sid]["name"] = name
    _save(samples_dir, d)
    return {"ok": True}


def remove(samples_dir, sid: str) -> dict:
    """Takes a sound out of the studio. Imported files are MOVED to _mine/_to_delete (never deleted)."""
    d = load(samples_dir)
    s = d["sounds"].pop(sid, None)
    if s is None:
        return {"ok": False}
    src = os.path.join(_dir(samples_dir), sid)
    if os.path.isdir(src):
        dst_root = os.path.join(_dir(samples_dir), "_to_delete")
        os.makedirs(dst_root, exist_ok=True)
        dst = os.path.join(dst_root, sid + time.strftime("_%Y%m%d_%H%M%S"))
        shutil.move(src, dst)
    _save(samples_dir, d)
    return {"ok": True}


# ------------------------------------------------------------------ the recipe, applied to every note
class Variant:
    """A studio instrument played through the user's recipe."""

    def __init__(self, base, recipe: dict, name: str = ""):
        self.base, self.r, self.name = base, clean_recipe(recipe), name
        self.kind = getattr(base, "kind", "decay")
        self.ok = True
        self._ir = None

    def range(self):
        lo, hi = self.base.range()
        o = 12 * int(self.r.get("octave", 0))
        return lo - o, hi - o

    def render(self, midi: float, vel: float, seconds: float, rng=None):
        import random as _r
        rng = rng or _r
        r = self.r
        m = float(midi) + 12 * int(r.get("octave", 0))
        ln = float(r.get("length", 1.0))
        secs = max(0.03, float(seconds) * ln)
        y = self.base.render(m, vel, secs, rng)
        if y is None:
            return None
        y = np.asarray(y, np.float32)
        if y.ndim == 1:
            y = np.stack([y, y], 1)
        w = float(r.get("width", 0.0))
        if w > 0:                                                      # detuned copies, one each side
            c = 4 + 14 * w
            a = self.base.render(m + c / 100.0, vel, secs, rng)
            b = self.base.render(m - c / 100.0, vel, secs, rng)
            if a is not None and b is not None:
                n = min(len(y), len(a), len(b))
                a, b = np.asarray(a, np.float32)[:n], np.asarray(b, np.float32)[:n]
                y = y[:n].copy()
                y[:, 0] = y[:, 0] * (1 - 0.35 * w) + 0.55 * w * a.mean(1)
                y[:, 1] = y[:, 1] * (1 - 0.35 * w) + 0.55 * w * b.mean(1)
        if ln < 1.0 and self.kind == "decay":                          # shorter: the ring dies sooner
            t = np.arange(len(y)) / SR
            y = y * np.exp(-t * (1.0 / ln - 1.0) * 2.2)[:, None]
        v = float(r.get("vibrato", 0.0))
        if v > 0:
            y = _vibrato(y, depth_cents=8 + 32 * v, rate=5.5)
        tone = float(r.get("tone", 0.0))
        if tone:
            y = _tilt(y, tone)
        d = float(r.get("drive", 0.0))
        if d > 0:
            k = 1 + 9 * d
            pk = float(np.abs(y).max()) + 1e-9
            y = np.tanh(y / pk * k) / np.tanh(k) * pk
        at = float(r.get("attack", 0.0))
        if at > 0:
            n = min(len(y), int((0.004 + 0.25 * at) * SR))
            y[:n] *= (np.linspace(0, 1, n) ** 1.5)[:, None]
        rm = float(r.get("room", 0.0))
        if rm > 0:
            y = self._room(y, rm)
        g = 10 ** (float(r.get("level", 0.0)) / 20.0)
        return (y * g).astype(np.float32)

    def _room(self, y, amt):
        if self._ir is None:
            g = np.random.default_rng(7)
            n = int(1.1 * SR)
            t = np.arange(n) / SR
            env = np.exp(-t * 5.5)
            ir = g.standard_normal((n, 2)) * env[:, None]
            ir[: int(0.012 * SR)] = 0                                 # a short pre-delay
            self._ir = (ir / np.sqrt(np.sum(ir ** 2, 0))).astype(np.float32)
        from numpy.fft import irfft, rfft
        n = len(y) + len(self._ir)
        N = 1 << (n - 1).bit_length()
        wet = np.stack([irfft(rfft(y[:, c], N) * rfft(self._ir[:, c], N), N)[:n] for c in (0, 1)], 1)
        out = np.zeros((n, 2), np.float32)
        out[: len(y)] += y * (1 - 0.35 * amt)
        out += wet * (0.6 * amt)
        tail = int(0.25 * SR)
        out[-tail:] *= np.linspace(1, 0, tail)[:, None]
        return out


def _tilt(y, tone):
    """Darker: a gentle low-pass (down to ~1.5 kHz). Brighter: a high shelf (+6 dB at most). One-pole, per channel."""
    out = np.empty_like(y)
    if tone < 0:
        fc = 18000 * (1500 / 18000) ** (-tone)
        a = math.exp(-2 * math.pi * fc / SR)
        for c in range(y.shape[1]):
            out[:, c] = _onepole(y[:, c], a)
        return out
    fc = 2500.0
    a = math.exp(-2 * math.pi * fc / SR)
    for c in range(y.shape[1]):
        lo = _onepole(y[:, c], a)
        out[:, c] = y[:, c] + (y[:, c] - lo) * (10 ** (6 * tone / 20) - 1)
    return out


def _onepole(x, a):
    try:
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x)
    except Exception:                                                  # numpy only: block-free recursion
        out = np.empty_like(x)
        s = 0.0
        for i, v in enumerate(x):
            s = (1 - a) * v + a * s
            out[i] = s
        return out


def _vibrato(y, depth_cents, rate):
    n = len(y)
    t = np.arange(n) / SR
    fade = np.clip(t / 0.35, 0, 1)                                     # vibrato grows in, like a player's
    dev = (2 ** (depth_cents / 1200.0) - 1) / (2 * math.pi * rate)
    pos = (t + dev * fade * np.sin(2 * math.pi * rate * t)) * SR
    pos = np.clip(pos, 0, n - 1)
    return np.stack([np.interp(pos, np.arange(n), y[:, c]) for c in range(y.shape[1])], 1).astype(np.float32)


def variant(sid, samples_dir, get_base):
    s = load(samples_dir)["sounds"].get(sid)
    if not s or s.get("type") != "variant":
        return None
    b = get_base(s.get("base", ""))
    return Variant(b, s.get("recipe") or {}, s.get("name", "")) if b is not None else None


# ------------------------------------------------------------------ importing the user's own files
def _note_name(m):
    names = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
    return f"{names[m % 12]}{m // 12 - 1}"


def check_file(x) -> dict:
    """Quality of one decoded file (float32 (n, 2) at 44.1 kHz): problems are plain sentences."""
    probs, info = [], {}
    n = len(x)
    info["seconds"] = round(n / SR, 2)
    pk = float(np.abs(x).max()) if n else 0.0
    if n < int(0.08 * SR) or pk < 1e-3:
        return {"ok": False, "problems": ["it is silent or too short"], **info}
    mono = x.mean(1)
    if float(np.mean(np.abs(x) > 0.999)) > 0.0005:
        probs.append("it clips (some peaks are cut flat) - it may sound harsh")
    dc = float(np.mean(mono))
    if abs(dc) > 0.02 * pk:
        probs.append("it has a DC offset (it will be removed)")
    head = mono[: int(0.003 * SR)]
    if len(head) and float(np.abs(head[:8]).max()) > 0.25 * pk:
        probs.append("it starts mid-sound - a click at the start (it gets a tiny fade)")
    win = int(0.2 * SR)                                                 # the quietest 200 ms: hiss there = a noisy take
    if n > 3 * win:
        starts = range(0, n - win, win // 2)
        q0 = min(starts, key=lambda a: float(np.mean(mono[a:a + win] ** 2)))
        seg = x[q0:q0 + win]
        lvl = float(np.sqrt(np.mean(seg ** 2))) / (pk + 1e-9)
        info["noise_db"] = round(20 * math.log10(lvl + 1e-9), 1)
        if lvl > 10 ** (-45 / 20) and _flatness(seg) > 0.3:
            probs.append("it is noisy - there is hiss under the sound")
    return {"ok": True, "problems": probs, **info}


def import_files(samples_dir, paths, name: str, kind: str = "auto", measure=None, decode=None, parse=None) -> dict:
    """Checks and copies the user's files into _mine/<id>/ with exact note names. measure/decode/parse are
    instruments.measure_midi / _decode / parse_note (passed in so this file has no studio imports)."""
    name = clean_name(name)
    if not name:
        return {"ok": False, "why": "give it a name"}
    paths = [p for p in paths if os.path.isfile(p) and p.lower().endswith(AUDIO_EXT)][:MAX_FILES]
    if not paths:
        return {"ok": False, "why": "no audio files (wav, flac, ogg, mp3, aiff)"}
    sid = new_id(samples_dir, name)
    out_dir = os.path.join(_dir(samples_dir), sid)
    os.makedirs(out_dir, exist_ok=True)
    report, used, notes, held = [], [], set(), []
    for p in paths:
        base = os.path.basename(p)
        if os.path.getsize(p) > MAX_FILE_MB * 1024 * 1024:
            report.append({"file": base, "ok": False, "problems": ["bigger than 60 MB"]})
            continue
        try:
            x = decode(p)
            if x.shape[1] == 1:
                x = np.repeat(x, 2, 1)
            x = x[:, :2].astype(np.float32)
        except Exception as e:
            report.append({"file": base, "ok": False, "problems": ["it can't be read"]})
            continue
        q = check_file(x)
        if not q["ok"]:
            report.append({"file": base, **q})
            continue
        x = x - x.mean(0)                                              # no DC
        nz = np.where(np.abs(x).max(1) > 10 ** (-50 / 20) * float(np.abs(x).max()))[0]
        if len(nz):
            x = x[max(0, nz[0] - int(0.002 * SR)): nz[-1] + 1]          # no silence at the ends
        f = min(len(x), 88)
        x[:f] *= np.linspace(0, 1, f)[:, None]
        f = min(len(x), int(0.02 * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        if _flatness(x) > 0.25:
            report.append({"file": base, "ok": False, "problems": ["no clear pitch - a drum or noise? (it can't be played as notes)"]})
            continue
        named, dyn = (parse(p) if parse else (None, None))
        got = measure(x) if measure else None
        if got is None and named is None:
            report.append({"file": base, "ok": False, "problems": ["no clear pitch - a drum or noise? (it can't be played as notes)"]})
            continue
        if got is not None and named is not None:
            off = 12 * round((got - named) / 12.0)                     # trust the name's note, fix its octave by ear
            midi = int(named + off)
        else:
            midi = int(round(got if got is not None else named))
        held.append(_sustains(x))
        vl = ""
        k = 1
        while (midi, vl) in notes:                                     # the same note twice -> velocity layers
            k += 1
            vl = f"_vl{k}"
        notes.add((midi, vl))
        out = os.path.join(out_dir, f"{sid}_{_note_name(midi)}{vl}.wav")
        _write_wav(out, x)
        used.append(midi)
        report.append({"file": base, "note": _note_name(midi).replace("s", "#"), **q})
    if not used:
        shutil.rmtree(out_dir, ignore_errors=True)
        return {"ok": False, "why": "none of the files could be used", "files": report}
    if kind not in ("decay", "sustain"):
        kind = "sustain" if sum(held) > len(held) / 2 else "decay"
    span = (max(used) - min(used)) if len(used) > 1 else 0
    warn = []
    if len(set(used)) == 1:
        warn.append("one note only: notes far from it will sound stretched (chipmunk high, slow and dull low)")
    elif span > 0 and span / max(1, len(set(used)) - 1) > 7:
        warn.append("big gaps between your notes: some notes are stretched a lot")
    d = load(samples_dir)
    d["sounds"][sid] = {"name": name, "type": "import", "kind": kind, "files": len(used),
                        "range": [min(used), max(used)], "made": time.strftime("%Y-%m-%d")}
    _save(samples_dir, d)
    return {"ok": True, "id": sid, "kind": kind, "files": report, "warnings": warn}


def _flatness(x) -> float:
    """Spectral flatness of the note's body (0 = clear tone, 1 = pure noise)."""
    m = x.mean(1)
    seg = m[int(0.05 * SR): int(0.6 * SR)]
    if len(seg) < 2048:
        seg = m
    S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) + 1e-12
    S = S[: len(S) * 8000 // (SR // 2)]                                 # up to 8 kHz, where a tone's harmonics live
    return float(np.exp(np.mean(np.log(S))) / np.mean(S))


def _sustains(x) -> bool:
    """True if the sound holds its level (organ, pad, bowed) rather than dying away (piano, pluck)."""
    m = np.abs(x).mean(1)
    n = len(m)
    if n < int(0.6 * SR):
        return False
    a = float(np.mean(m[int(0.1 * SR): int(0.3 * SR)])) + 1e-9
    b = float(np.mean(m[int(0.45 * n): int(0.55 * n)]))
    return b / a > 0.5


def _write_wav(path, x):
    """16-bit PCM WAV with the standard library only (no soundfile needed)."""
    import wave
    y = np.clip(x, -1, 1)
    pk = float(np.abs(y).max())
    if pk > 0:
        y = y * (0.89 / pk)
    pcm = (y * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
