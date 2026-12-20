"""The user's OWN sounds (19 Dec, MooNxShaDoOW: "make it so users can change how an instrument sounds and save it as an
extra" + "allow users to add their instruments ... its their choice and consequence"). Everything stays on this PC.

Two kinds, both kept in <studio>/samples/_mine/ (never uploaded, never part of a release):
  variant  a recipe on top of one of the studio's instruments - the Sound editor's sliders (tone, attack, length,
           octave, width, drive, room, vibrato, level). Only the recipe is stored: tiny, and shareable as words.
  import   the user's own audio files: ONE file (played across the keyboard from its measured pitch) or a folder of
           notes. Files are checked (pitch, silence, clipping, noise, clicks) and copied to _mine/<id>/ as
           <id>_<note>[_vlN].<ext>, so the studio's normal sampler (instruments.Instrument) plays them.

  drum     (20 Dec, MooNxShaDoOW: "mixer can't edit how drums sound") - a recipe on top of one drum of one of the
           studio's kits (kick, snare, clap, hi-hat, open hat, rim) or on an 808 flavour: tone, pitch, snap, length,
           drive, room, level. The composer plays it in place of the kit's own (or the 808's) - exactly as designed.

sounds.json: {"version": 1, "sounds": {id: {"name", "type", "base"?, "part"?, "kit"?, "recipe"?, "kind", "files"?, "made"}}}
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
# a drum hit (kick / snare / clap / hats / rim): no octave, width or vibrato - a pitch in semitones and a 'snap' instead
DRUM_RECIPE = {   # (the editor shows them in this order; 20 Dec pm, MooNxShaDoOW: "allow more modification to their sounds")
    "pitch":    (-12.0, 12.0, 0.0),  # semitones (a deeper kick, a higher snare)
    "drop":     (0.0, 1.0, 0.0),     # the pitch falls right after the hit: a boomy kick, a laser tom
    "tone":     (-1.0, 1.0, 0.0),    # darker <-> brighter
    "body":     (-1.0, 1.0, 0.0),    # the lows (under ~180 Hz): thin <-> full
    "presence": (-1.0, 1.0, 0.0),    # ~1.5-6 kHz: the crack that cuts through - softer <-> cutting
    "snap":     (0.0, 1.0, 0.0),     # the first few ms lifted: more click / crack
    "attack":   (0.0, 1.0, 0.0),     # a softer start (up to ~25 ms fade-in): as recorded <-> soft
    "length":   (0.25, 2.0, 1.0),    # shorter (tighter) <-> longer (more body / ring)
    "drive":    (0.0, 1.0, 0.0),
    "room":     (0.0, 1.0, 0.0),
    "lowcut":   (0.0, 1.0, 0.0),     # takes the lows away (20 Hz -> ~600 Hz): a thin, lifted sound
    "highcut":  (0.0, 1.0, 0.0),     # takes the top away (open -> ~1.5 kHz): muffled, behind a wall
    "layer":    (0.0, 1.0, 0.0),     # how much of a second kit's same drum is blended in (layer_kit)
    "vary":     (0.0, 1.0, 0.5),     # in a beat: how different each hit is (0 = every hit the same)
    "level":    (-12.0, 6.0, 0.0),
}
# an 808 (its notes follow the bass line, so no pitch / drop / low cut)
B808_RECIPE = {k: DRUM_RECIPE[k] for k in ("tone", "body", "presence", "snap", "attack", "length", "drive", "highcut", "layer", "level")}
SLIDERS = {"melodic": RECIPE, "drum": DRUM_RECIPE, "808": B808_RECIPE}
# the drum parts a sound can be made from / play as: part -> (the sample library's folder, file suffix)
DRUM_PARTS = {"kick": ("kick", ""), "snare": ("snare", ""), "clap": ("clap", "_layered"), "hat": ("hat_closed", ""),
              "ohat": ("hat_open", ""), "rim": ("rim", "")}
PART_NAMES = {"kick": "kick", "snare": "snare", "clap": "clap", "hat": "hi-hat", "ohat": "open hat", "rim": "rim", "808": "808"}


def kind_of(s: dict) -> str:
    """'melodic' (variants, imports), 'drum' (a kit drum) or '808'."""
    if (s or {}).get("type") == "drum":
        return "808" if s.get("part") == "808" else "drum"
    return "melodic"


def clean_recipe(r, kind: str = "melodic") -> dict:
    """Only known sliders (of this kind of sound), each clamped to its range; neutral values dropped (default = {})."""
    out = {}
    for k, (lo, hi, neutral) in SLIDERS.get(kind, RECIPE).items():
        try:
            v = float((r or {}).get(k, neutral))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(v):
            continue
        v = min(hi, max(lo, v))
        if k == "octave":
            v = int(round(v))
        elif k == "pitch":
            v = round(v * 2) / 2                                         # half-semitone steps
        else:
            v = round(v, 3)
        if v != neutral:
            out[k] = v
    if kind in ("drum", "808"):                                          # the second kit blended in (Layer)
        lk = re.sub(r"[^\w-]", "", str((r or {}).get("layer_kit") or ""))[:40]
        if lk and out.get("layer", 0) > 0:
            out["layer_kit"] = lk
        else:
            out.pop("layer", None)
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


RESERVED = set()   # the studio's own instrument names (lower case) - filled by the studio (07_beats)


def unique_name(samples_dir, name: str, sid: str = "") -> str:
    """Two of his sounds never share a name, and none takes a studio instrument's name (the name is how he types it:
    "a pop beat with meaow", so it must mean one sound) - 'meaow 2', 'piano 2'."""
    taken = {str(v.get("name", "")).strip().lower() for k, v in load(samples_dir)["sounds"].items() if k != sid} | RESERVED
    out, i = name, 2
    while out.lower() in taken:
        sfx = f" {i}"
        out, i = name[:40 - len(sfx)] + sfx, i + 1
    return out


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
        name = unique_name(samples_dir, name, sid)
        d["sounds"][sid].update({"name": name, "base": base, "recipe": clean_recipe(recipe)})
    else:
        name = unique_name(samples_dir, name)
        sid = new_id(samples_dir, name)
        d["sounds"][sid] = {"name": name, "type": "variant", "base": base, "recipe": clean_recipe(recipe),
                            "made": time.strftime("%Y-%m-%d")}
    _save(samples_dir, d)
    return {"ok": True, "id": sid, "name": name}


def save_drum(samples_dir, part: str, kit: str, name: str, recipe: dict, sid: str = "") -> dict:
    """A drum of his own: one part of one kit (or an 808 flavour, part='808') through his recipe."""
    name = clean_name(name)
    if not name:
        return {"ok": False, "why": "give it a name"}
    if part not in DRUM_PARTS and part != "808":
        return {"ok": False, "why": "unknown drum"}
    kit = re.sub(r"[^\w-]", "", str(kit or ""))[:40]
    if not kit:
        return {"ok": False, "why": "pick a kit to start from"}
    kind = "808" if part == "808" else "drum"
    d = load(samples_dir)
    if sid and sid in d["sounds"] and d["sounds"][sid].get("type") == "drum":
        name = unique_name(samples_dir, name, sid)
        d["sounds"][sid].update({"name": name, "part": part, "kit": kit, "recipe": clean_recipe(recipe, kind)})
    else:
        name = unique_name(samples_dir, name)
        sid = new_id(samples_dir, name)
        d["sounds"][sid] = {"name": name, "type": "drum", "part": part, "kit": kit, "recipe": clean_recipe(recipe, kind),
                            "made": time.strftime("%Y-%m-%d")}
    _save(samples_dir, d)
    return {"ok": True, "id": sid, "name": name}


def rename(samples_dir, sid: str, name: str) -> dict:
    name = clean_name(name)
    d = load(samples_dir)
    if sid not in d["sounds"] or not name:
        return {"ok": False}
    name = unique_name(samples_dir, name, sid)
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


# ------------------------------------------------------------------ his own drums (20 Dec)
def drums_of(samples_dir) -> dict:
    """part -> [(id, name)] of his drum sounds (part '808' for his 808s)."""
    out = {}
    for sid, s in load(samples_dir)["sounds"].items():
        if s.get("type") == "drum" and sid.startswith("my_"):
            out.setdefault(s.get("part", ""), []).append((sid, s.get("name") or sid))
    return out


def _lp(y, fc):
    return np.asarray(_onepole(y, math.exp(-2 * math.pi * min(fc, SR * 0.45) / SR)), np.float32)


def process_drum(x, recipe: dict, kind: str = "drum"):
    """One drum hit (mono float, 44.1 kHz) through his recipe -> mono float32. Its peak stays where it was (Level is the
    only loudness control), so a longer or driven sound never comes out louder by accident."""
    r = clean_recipe(recipe, kind)
    y = np.asarray(x, np.float32).reshape(-1).copy()
    if not len(y):
        return y
    pk0 = float(np.abs(y).max()) + 1e-9
    p = float(r.get("pitch", 0.0))
    if p:                                                              # like a sampler: higher = shorter, deeper = longer
        ratio = 2 ** (p / 12.0)
        n = max(16, int(len(y) / ratio))
        y = np.interp(np.arange(n) * ratio, np.arange(len(y)), y).astype(np.float32)
    dp = float(r.get("drop", 0.0))
    if dp > 0:                                                         # the hit starts up to an octave higher and falls
        t0 = np.arange(len(y)) / SR                                    # (played faster at first, then at its own speed)
        pos = np.cumsum(1.0 + dp * np.exp(-t0 / 0.035))
        pos = pos[pos < len(y) - 1]
        y = np.interp(pos, np.arange(len(y)), y).astype(np.float32)
    t = np.arange(len(y)) / SR
    ln = float(r.get("length", 1.0))
    if ln < 1.0:                                                       # tighter: the ring dies sooner
        y = y * np.exp(-t * (1.0 / ln - 1.0) * 9.0)
    elif ln > 1.0:                                                     # more body: the tail lifted after the hit
        y = y * (1.0 + 1.6 * (ln - 1.0) * (1.0 - np.exp(-t / 0.035)))
    sn = float(r.get("snap", 0.0))
    if sn > 0:                                                         # the attack: the first ~10 ms lifted
        y = y * (1.0 + 2.2 * sn * np.exp(-t / 0.008))
    at = float(r.get("attack", 0.0))
    if at > 0:                                                         # a softer start
        n_ = max(1, min(len(y), int(at * 0.025 * SR)))
        y[:n_] *= np.linspace(0.0, 1.0, n_) ** 1.5
    tone = float(r.get("tone", 0.0))
    if tone:
        y = _tilt(y[:, None], tone)[:, 0]
    bd = float(r.get("body", 0.0))
    if bd:                                                             # a low shelf, +/-9 dB under ~180 Hz
        y = y + _lp(y, 180.0) * (10 ** (9 * bd / 20) - 1)
    pr = float(r.get("presence", 0.0))
    if pr:                                                             # the ~1.5-6 kHz band, +/-10 dB
        band = _lp(_lp(y, 6000.0), 6000.0) - _lp(_lp(y, 1500.0), 1500.0)
        y = y + band * (10 ** (10 * pr / 20) - 1)
    lc = float(r.get("lowcut", 0.0))
    if lc > 0:                                                         # high-pass, 12 dB/oct: 20 Hz -> ~600 Hz
        fc = 20.0 * 30.0 ** lc
        for _ in range(2):
            y = y - _lp(y, fc)
    hc = float(r.get("highcut", 0.0))
    if hc > 0:                                                         # low-pass, 12 dB/oct: open -> ~1.5 kHz
        fc = 18000.0 * (1500.0 / 18000.0) ** hc
        for _ in range(2):
            y = _lp(y, fc)
    dr = float(r.get("drive", 0.0))
    if dr > 0:
        k = 1 + 9 * dr
        pk = float(np.abs(y).max()) + 1e-9
        y = np.tanh(y / pk * k) / np.tanh(k) * pk
    rm = float(r.get("room", 0.0))
    if rm > 0:
        y = Variant(None, {}, "")._room(np.stack([y, y], 1).astype(np.float32), rm).mean(1)
    y = np.asarray(y, np.float32)
    y = y * (pk0 / (float(np.abs(y).max()) + 1e-9))                   # the original peak ...
    f = min(len(y), int(0.004 * SR))
    if f:
        y[-f:] *= np.linspace(1, 0, f)
    return (y * 10 ** (float(r.get("level", 0.0)) / 20.0)).astype(np.float32)   # ... then his Level


def drum_source(lib, part: str, kit: str, recipe: dict, sr: int = SR, midi: int = None):
    """The raw hit his recipe starts from: the kit's drum (or the 808 flavour's note), with a second kit's same drum
    blended in when he set a Layer. Both start together and are matched in loudness first. None if missing."""
    if lib is None:
        return None
    if part == "808":
        a = lib.bass808(kit, 24 if midi is None else midi, sr)
    else:
        fo_, sfx_ = DRUM_PARTS.get(part, (part, ""))
        a = lib.drum(fo_, kit, sr, sfx_)
    if a is None:
        return None
    a = np.asarray(a, np.float32)
    r = recipe or {}
    try:
        mix = float(r.get("layer", 0.0) or 0.0)
    except (TypeError, ValueError):
        mix = 0.0
    lk = re.sub(r"[^\w-]", "", str(r.get("layer_kit") or ""))[:40]
    if mix <= 0 or not lk or lk == kit:
        return a
    if part == "808":
        b = lib.bass808(lk, 24 if midi is None else midi, sr)
    else:
        b = lib.drum(fo_, lk, sr, sfx_)
    if b is None:
        return a
    b = np.asarray(b, np.float32)
    n_ = int(0.1 * sr)
    ra, rb = float(np.sqrt(np.mean(a[:n_] ** 2))) + 1e-9, float(np.sqrt(np.mean(b[:n_] ** 2))) + 1e-9
    m = np.zeros(max(len(a), len(b)), np.float32)
    mix = min(1.0, max(0.0, mix))
    m[:len(a)] += (1.0 - mix) * a
    m[:len(b)] += mix * b * (ra / rb)
    return m * (float(np.abs(a).max()) / (float(np.abs(m).max()) + 1e-9))


def drum_takes(x, amount: float, n: int = 3, seed: int = 0, part: str = ""):
    """n slightly different takes of one hit (like a player never hits twice the same): a hair of tuning, colour and
    transient between them. amount 0 = n copies of the same hit; 1 = clearly different (kicks move half as much)."""
    x = np.asarray(x, np.float32)
    if amount <= 0 or x is None or not len(x):
        return [x] * max(1, n)
    import random as _r
    rr = _r.Random(seed)
    k = amount * (0.5 if part in ("kick", "808") else 1.0)
    out = [x]
    for i in range(1, n):
        rec = {"pitch": 0.0, "tone": round(rr.uniform(-0.18, 0.18) * k, 3), "snap": round(max(0.0, rr.uniform(-0.1, 0.25) * k), 3),
               "length": round(1.0 + rr.uniform(-0.12, 0.12) * k, 3)}
        y = process_drum(x, rec, "drum")
        st = rr.choice((-1, 1)) * rr.uniform(0.08, 0.3) * k                 # a few cents up or down
        if abs(st) > 0.01:
            ratio = 2 ** (st / 12.0)
            y = np.interp(np.arange(int(len(y) / ratio)) * ratio, np.arange(len(y)), y).astype(np.float32)
        out.append(y.astype(np.float32))
    return out


_DRUM_CACHE = {}


def _stamp(samples_dir):
    try:
        return os.path.getmtime(os.path.join(_dir(samples_dir), FILE))
    except OSError:
        return 0


def drum_hit(sid, samples_dir, lib, sr: int = SR):
    """His drum (kick / snare / ... ) as the composer places it: the kit's own hit through his recipe. None if gone."""
    key = (sid, samples_dir, _stamp(samples_dir), sr)
    if key in _DRUM_CACHE:
        return _DRUM_CACHE[key]
    s = load(samples_dir)["sounds"].get(sid)
    out = None
    if s and s.get("type") == "drum" and s.get("part") in DRUM_PARTS and lib is not None:
        x = drum_source(lib, s["part"], s.get("kit", ""), s.get("recipe") or {}, sr)
        if x is not None:
            out = process_drum(x, s.get("recipe") or {}, "drum")
    _DRUM_CACHE[key] = out
    return out


def note_808(sid, samples_dir, lib, midi: int, sr: int = SR):
    """One 808 note of his 808 sound (the flavour's recorded note through his recipe). None if gone."""
    key = (sid, samples_dir, _stamp(samples_dir), sr, 24 + (int(midi) - 24) % 12)
    if key in _DRUM_CACHE:
        return _DRUM_CACHE[key]
    s = load(samples_dir)["sounds"].get(sid)
    out = None
    if s and s.get("type") == "drum" and s.get("part") == "808" and lib is not None:
        x = drum_source(lib, "808", s.get("kit", ""), s.get("recipe") or {}, sr, midi)
        if x is not None:
            out = process_drum(x, s.get("recipe") or {}, "808")
    _DRUM_CACHE[key] = out
    return out


def pick_own(weights: dict, sounds: dict, part: str, rnd) -> str:
    """Which of his drum sounds plays this part in this beat ("" = the kit's own). weights = the Mixer's {id: weight}
    for the part: Always = always his; otherwise his sounds together get a chance like the Mixer's words say
    (Less 1 in 3, Normal 1 in 2, More 2 in 3)."""
    c = [(k, float(w)) for k, w in (weights or {}).items() if str(k).startswith("my_") and float(w) > 0
         and (sounds.get(k) or {}).get("type") == "drum" and (sounds.get(k) or {}).get("part") == part]
    if not c:
        return ""
    al = [k for k, w in c if w >= 100]
    if al:
        return rnd.choice(sorted(al))
    tot = sum(w for _, w in c)
    if rnd.random() >= min(0.85, tot / (tot + 1.0)):
        return ""
    return rnd.choices([k for k, _ in c], weights=[w for _, w in c])[0]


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
    name = unique_name(samples_dir, name)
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
    return {"ok": True, "id": sid, "name": name, "kind": kind, "files": report, "warnings": warn}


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
