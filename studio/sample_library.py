"""The studio's own instrument library - what the engine plays ON TOP of the AI's stems.

samples/
  studio_built/    sounds the studio made itself (SoundCraft drum kits + 808s, studio_synth keys/organ/synths/choir)
  _packs/          free CC0 / public-domain libraries (get_free_samples.bat)
  signature.json   MooNxShaDoOW's signature kit: which drum kit and 808 each genre uses (his picks override the defaults)

Stage 1 (now): on rap / R&B / lo-fi beats the engine
  - layers the signature kick under every clear kick and the signature snare+clap under every backbeat of the AI drums
  - plays a clean, in-tune signature 808 under the AI bass line (only where the bass notes are clear)
Everything here works on the separated stems, before mixing; nothing touches the full mix (no mix EQ)."""
import os
import threading as _threading
_BUILD_LOCK = _threading.Lock()
import json
import glob
import numpy as np
import soundfile as sf

NAMES = ["C", "Cs", "D", "Ds", "E", "F", "Fs", "G", "Gs", "A", "As", "B"]
HH_GENRES = ("trap", "drill", "phonk", "rage", "plugg", "g-funk", "boom bap", "lo-fi", "hip hop", "r&b")

DEFAULT_SIG = {
    "use_samples": True,
    "picked_by_user": False,       # becomes true once he chooses from LISTEN_drum_kits.mp3 / LISTEN_808s.mp3
    "kit": {"trap": "trap_hard", "drill": "drill_dark", "phonk": "trap_grit", "rage": "trap_grit", "plugg": "classic",
            "g-funk": "classic", "boom bap": "boombap", "lo-fi": "boombap_dusty", "hip hop": "boombap", "r&b": "classic",
            "default": "classic"},
    "808": {"trap": "warm", "drill": "dirty", "phonk": "square_grit", "rage": "square_grit", "plugg": "clean",
            "g-funk": "clean", "boom bap": "short", "lo-fi": "short", "hip hop": "warm", "r&b": "clean",
            "default": "warm"},
    # MooNxShaDoOW (16 Dec): "keep them all and label each as a different variant ... to keep each beat vibrant and special"
    # -> "variants": every beat gets the kit / 808 of its genre's pool that was used LEAST recently (all get turns);
    #    "fixed": always the kit / 808 above.
    "mode": "variants",
    "pools": {
        "trap":     {"kit": ["trap_hard", "trap_grit", "classic", "punchy_short", "bright", "deep", "drill_dark"],
                     "808": ["warm", "clean", "dirty", "square_grit", "short"]},
        "drill":    {"kit": ["drill_dark", "drill_grit", "trap_hard", "trap_grit", "deep", "punchy_short"],
                     "808": ["dirty", "warm", "square_grit", "short"]},
        "phonk":    {"kit": ["trap_grit", "drill_grit", "trap_hard", "punchy_short", "bright"], "808": ["square_grit", "dirty", "warm"]},
        "rage":     {"kit": ["trap_grit", "drill_grit", "trap_hard", "punchy_short", "bright"], "808": ["square_grit", "dirty", "warm"]},
        "plugg":    {"kit": ["classic", "bright", "punchy_short", "deep", "trap_hard"], "808": ["clean", "warm", "short"]},
        "g-funk":   {"kit": ["classic", "deep", "boombap", "bright"], "808": ["clean"]},
        "boom bap": {"kit": ["boombap", "boombap_dusty", "classic", "punchy_short", "deep"], "808": ["short"]},
        "lo-fi":    {"kit": ["boombap_dusty", "boombap", "deep", "classic"], "808": ["short"]},
        "hip hop":  {"kit": ["boombap", "classic", "trap_hard", "punchy_short", "deep", "bright", "boombap_dusty"],
                     "808": ["warm", "clean", "short", "dirty"]},
        "r&b":      {"kit": ["classic", "deep", "bright", "punchy_short", "boombap_dusty"], "808": ["clean", "warm", "short"]},
    },
    "drum_mix": 0.45,               # signature hit level vs the AI hit it sits under (0.45 = clearly felt, not replacing)
    "808_mix": 0.55,                # signature 808 level vs the AI bass note
    "no_808_genres": ["boom bap", "lo-fi", "g-funk"],   # these use bass guitar / sampled bass, not 808s
}




class Library:
    def __init__(self, samples_dir: str):
        self.root = samples_dir
        self.built = os.path.join(samples_dir, "studio_built")
        self.sig_path = os.path.join(samples_dir, "signature.json")
        self._cache = {}

    # ---------------- setup / status ----------------
    def signature(self) -> dict:
        sig = json.loads(json.dumps(DEFAULT_SIG))
        try:
            with open(self.sig_path, encoding="utf-8") as fh:
                user = json.load(fh)
            for k, v in user.items():
                if isinstance(v, dict) and isinstance(sig.get(k), dict):
                    sig[k].update(v)
                else:
                    sig[k] = v
        except FileNotFoundError:
            self.save_signature(sig)    # first run: write the defaults so MooNxShaDoOW can see / change them
        except Exception:
            pass                        # a broken file never stops a beat: defaults are used
        return sig

    def save_signature(self, sig: dict) -> None:
        try:
            os.makedirs(self.root, exist_ok=True)
            tmp = self.sig_path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(sig, fh, indent=1)
            os.replace(tmp, self.sig_path)
        except Exception:
            pass

    def ensure_built(self) -> int:
        """Build the studio's own melodic sounds if they are missing (once, ~30 s). One build at a time: the app starts
        it at launch (19 Dec) and the first beat asks too - the second caller waits for the first, then finds it done."""
        with _BUILD_LOCK:
            try:
                import studio_synth
                made = studio_synth.build(self.built)
                if made:
                    import instruments
                    instruments.look_again()
                return made
            except Exception:
                return 0

    def status(self) -> dict:
        out = {}
        for d in sorted(glob.glob(os.path.join(self.built, "*"))):
            if os.path.isdir(d):
                out[os.path.basename(d)] = len(glob.glob(os.path.join(d, "*.wav")) + glob.glob(os.path.join(d, "*.flac")))
        packs = os.path.join(self.root, "_packs")
        out["_packs"] = sorted(os.listdir(packs)) if os.path.isdir(packs) else []
        return out

    # ---------------- picking ----------------
    def _key(self, genre: str) -> str:
        g = (genre or "").lower()
        return next((k for k in HH_GENRES if k == g), "default")

    def uses_samples(self, genre: str) -> bool:
        return bool(self.signature().get("use_samples", True)) and (genre or "").lower() in HH_GENRES

    def pick(self, genre: str) -> dict:
        sig = self.signature()
        k = self._key(genre)
        kit = sig["kit"].get(k) or sig["kit"]["default"]
        b8 = sig["808"].get(k) or sig["808"]["default"]
        return {"kit": kit, "808": b8, "drum_mix": float(sig.get("drum_mix", 0.45)), "808_mix": float(sig.get("808_mix", 0.55)),
                "use_808": k not in sig.get("no_808_genres", []), "picked_by_user": bool(sig.get("picked_by_user") or any(v for k_, v in sig.items() if k_.startswith("picked_by_")))}

    def kits(self) -> list:
        """Every drum kit the studio has (the Mixer lists them)."""
        d = os.path.join(self.built, "kick")
        try:
            return sorted(f[5:-4] for f in os.listdir(d) if f.startswith("kick_") and f.endswith(".wav"))
        except OSError:
            return []

    def flavours808(self) -> list:
        d = os.path.join(self.built, "808")
        try:
            return sorted({f.split("_")[1] for f in os.listdir(d) if f.startswith("808_") and f.endswith(".wav") and f.count("_") >= 2})
        except OSError:
            return []

    def next_variant(self, genre: str, prefs: dict = None) -> dict:
        """This beat's variant: from the genre's pool, the kit and the 808 used LEAST recently (ties: random), so a
        run of beats walks through every variant. Remembered in samples/variant_history.json."""
        import random
        sig = self.signature()
        k = self._key(genre)
        base = self.pick(genre)
        if sig.get("mode") != "variants":
            fx_ = {"kit": base["kit"], "808": base["808"]}
            for part in ("kit", "808"):                                       # the user's 'always' still wins
                al_ = [c for c, wt in (((prefs or {}).get("inst") or {}).get(part) or {}).items() if float(wt) >= 100
                       and ((part == "808" and self.bass808(c, 24, 44100) is not None)
                            or (part == "kit" and os.path.exists(os.path.join(self.built, "kick", f"kick_{c}.wav"))))]
                if al_:
                    fx_[part] = random.choice(al_)
            return {**fx_, "label": f"kit '{fx_['kit']}' + 808 '{fx_['808']}' (fixed)"}
        pool = (sig.get("pools") or {}).get(k) or {}
        hist_p = os.path.join(self.root, "variant_history.json")
        try:
            with open(hist_p, encoding="utf-8") as fh:
                hist = json.load(fh)
        except Exception:
            hist = {}
        out = {}
        for part in ("kit", "808"):
            w_ = ((prefs or {}).get("inst") or {}).get(part) or {}             # the user's Mixer: kits / 808s
            cands = [c for c in list(dict.fromkeys(list(pool.get(part) or [base[part]]) + [c for c, wt in w_.items() if float(wt) > 0]))
                     if ((part == "808" and self.bass808(c, 24, 44100) is not None)
                         or (part == "kit" and os.path.exists(os.path.join(self.built, "kick", f"kick_{c}.wav"))))
                     and float(w_.get(c, 1)) > 0] or [base[part]]
            used = hist.get(f"{k}:{part}", [])
            al_ = [c for c in cands if float(w_.get(c, 1)) >= 100]
            if al_ or any(float(w_.get(c, 1)) != 1 for c in cands):
                out[part] = random.choice(al_) if al_ else random.choices(cands, weights=[float(w_.get(c, 1)) for c in cands])[0]
                hist[f"{k}:{part}"] = (used + [out[part]])[-30:]
                continue
            age = {c: (used[::-1].index(c) if c in used else 10 ** 6) for c in cands}   # beats since last use
            oldest = max(age.values())
            out[part] = random.choice([c for c in cands if age[c] == oldest])
            hist[f"{k}:{part}"] = (used + [out[part]])[-30:]
        try:
            tmp = hist_p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(hist, fh, indent=1)
            os.replace(tmp, hist_p)
        except Exception:
            pass
        out["label"] = f"kit '{out['kit']}'" + (f" + 808 '{out['808']}'" if base["use_808"] else "") + " (variants rotate each beat)"
        return out

    def _load(self, path: str, sr: int):
        key = (path, sr)
        if key not in self._cache:
            x, s0 = sf.read(path, dtype="float32", always_2d=True)
            x = x.mean(axis=1)
            if s0 != sr:   # simple, clean resample (samples are short)
                n = int(round(len(x) * sr / s0))
                x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
            self._cache[key] = x
        return self._cache[key]

    def drum(self, part: str, kit: str, sr: int, suffix: str = ""):
        cands = [os.path.join(self.built, part, f"{part}_{kit}{suffix}.wav"), os.path.join(self.built, part, f"{part}_classic{suffix}.wav")]
        p = next((c for c in cands if os.path.exists(c)), None)
        return None if p is None else self._load(p, sr)

    def bass808(self, flavour: str, midi: int, sr: int):
        """The 808 note: the exact recorded note (C1..B1); other octaves fold into that range (where 808s live)."""
        m = 24 + (int(midi) - 24) % 12
        nm = NAMES[m % 12] + str(m // 12 - 1)
        for fl in (flavour, "warm", "clean"):
            p = os.path.join(self.built, "808", f"808_{fl}_{nm}.wav")
            if os.path.exists(p):
                return self._load(p, sr)
        return None


# ---------------- analysis helpers ----------------
def _onsets(mono, sr, lo, hi, min_gap_s, k=3.0, hop=256, n_fft=256):
    """Clear hits in one frequency band -> SAMPLE positions. n_fft must hold a few cycles of the band's lowest
    note (bass: 2048 = 46 ms), or the measured energy wobbles with the waveform and fakes onsets."""
    if len(mono) < n_fft + 50 * hop:
        return [], np.zeros(0)
    fr_ = np.lib.stride_tricks.sliding_window_view(mono, n_fft)[::hop]
    F = np.abs(np.fft.rfft(fr_ * np.hanning(n_fft), axis=1))
    fr = np.fft.rfftfreq(n_fft, 1 / sr)
    e = np.log1p(F[:, (fr >= lo) & (fr < hi)].sum(1) * 100)
    d = np.maximum(0, np.diff(e, prepend=e[0]))
    thr = d.mean() + k * d.std()
    out, last, gap = [], -10 ** 9, max(1, int(min_gap_s * sr / hop))
    span = max(2, n_fft // hop)
    for i in np.where(d > thr)[0]:
        if i >= span and e[min(len(e) - 1, i + span)] - e[i - span] < 0.5:   # no real attack (a hit's own ring/pitch drop)
            continue
        if i - last >= gap:
            out.append(int(i * hop + n_fft // 2))   # energy rises fastest when the hit crosses the window centre
            last = i
    return out, e


def _refine(mono, s0, sr, win_s=0.012, smooth=32):
    """Hop-accurate -> sample-accurate: the steepest rise of the hit inside a short window."""
    a, b = max(0, s0 - int(win_s * sr)), min(len(mono), s0 + int(win_s * sr))
    seg = np.abs(mono[a:b])
    if len(seg) < 8:
        return s0
    env = np.convolve(seg, np.ones(smooth) / smooth, mode="same")   # bass: ~1 cycle, or it follows the waveform
    return a + int(np.argmax(np.diff(env, prepend=env[0])))


def _flux_peak(mono, sr, lo, hi, s0, n_fft=1024, hop=128, win_s=0.05):
    """Re-time one bass attack: found with long (robust) windows, placed with shorter ones (~7 ms accurate)."""
    a = max(0, s0 - int(win_s * sr) - n_fft // 2)
    b = min(len(mono), s0 + int(win_s * sr) + n_fft // 2)
    if b - a < n_fft + 4 * hop:
        return s0
    fr_ = np.lib.stride_tricks.sliding_window_view(mono[a:b], n_fft)[::hop]
    F = np.abs(np.fft.rfft(fr_ * np.hanning(n_fft), axis=1))
    fr = np.fft.rfftfreq(n_fft, 1 / sr)
    e = np.log1p(F[:, (fr >= lo) & (fr < hi)].sum(1) * 100)
    d = np.diff(e, prepend=e[0])
    return int(a + int(np.argmax(d)) * hop + n_fft // 2)


def _place(y, sample, s0, gain, mono_ref, sr):
    """Add the sample at s0; flip its polarity if it would CANCEL the AI hit's low end instead of reinforcing it."""
    e = min(len(y), s0 + len(sample))
    if e <= s0:
        return
    smp = sample[:e - s0] * gain
    look = min(len(smp), int(0.03 * sr))
    if look > 16 and float(np.dot(mono_ref[s0:s0 + look], smp[:look])) < 0:
        smp = -smp
    y[s0:e] += smp[:, None]


# ---------------- stage 1: drums ----------------
def layer_drums(lib: Library, drums_w: str, bpm: float, genre: str, variant: dict = None) -> dict:
    """Signature kick under every clear AI kick, signature snare + layered clap under every clear backbeat.
    Level follows each AI hit (quiet ghost hits get a quiet layer). Returns what was done."""
    pk = lib.pick(genre)
    if variant:
        pk["kit"] = variant.get("kit") or pk["kit"]
    y, sr = sf.read(drums_w, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    beat = 60.0 / float(bpm or 120)
    kick_s = lib.drum("kick", pk["kit"], sr)
    snare_s = lib.drum("snare", pk["kit"], sr)
    clap_s = lib.drum("clap", pk["kit"], sr, "_layered")
    if kick_s is None or snare_s is None:
        return {}
    if clap_s is not None:   # one backbeat sample: snare body + the realistic multi-slap clap
        L_ = max(len(snare_s), len(clap_s))
        bb = np.zeros(L_, np.float32)
        bb[:len(snare_s)] += 0.7 * snare_s
        bb[:len(clap_s)] += 0.6 * clap_s
        snare_s = bb / (np.abs(bb).max() + 1e-9)
    kicks, _ = _onsets(m, sr, 0, 150, 0.45 * beat, 3.5)
    snares, _ = _onsets(m, sr, 1500, 5000, 1.6 * beat, 3.5)
    def lowness(i):   # share of the hit's energy below 150 Hz (kick ~0.8+, snare ~0.1-0.4)
        seg = m[i:i + int(0.05 * sr)]
        if len(seg) < 64:
            return 0.0
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        fr = np.fft.rfftfreq(len(seg), 1 / sr)
        return float(S[fr < 150].sum() / (S[fr < 8000].sum() + 1e-12))
    near_sn = lambda i: any(abs(i - j) <= int(0.04 * sr) for j in snares)
    kicks = [i for i in kicks if lowness(i) > (0.6 if near_sn(i) else 0.5)]   # a kick is bass-heavy (snare ring is not)
    snares = [i for i in snares if all(abs(i - k) > int(0.04 * sr) or lowness(k) <= 0.6 for k in kicks)]
    mix = float(pk["drum_mix"])
    def lay(idx, smp):
        n_ = 0
        for i in idx:
            s0 = _refine(m, i, sr)
            seg = np.abs(m[s0:s0 + int(0.03 * sr)])
            if not len(seg):
                continue
            _place(y, smp, s0, mix * float(seg.max()) / (float(np.abs(smp).max()) + 1e-9), m, sr)
            n_ += 1
        return n_
    rms0 = float(np.sqrt(np.mean(y ** 2)) + 1e-12)
    nk, ns = lay(kicks, kick_s), lay(snares, snare_s)
    if nk + ns == 0:
        return {}
    y *= min(1.0, rms0 * 10 ** (1 / 20) / (float(np.sqrt(np.mean(y ** 2))) + 1e-12))   # at most +1 dB louder: punchier, same balance
    sf.write(drums_w, y, sr, subtype="FLOAT")   # float stem: the master limits peaks
    return {"kicks": nk, "snares": ns, "kit": pk["kit"]}


# ---------------- stage 1: 808 ----------------
def _f0(x, sr, fmin=30.0, fmax=220.0):
    """Pitch of a short mono stretch by normalised autocorrelation (numpy only). Returns (hz, clarity 0..1)."""
    x = x - x.mean()
    n = len(x)
    if n < int(2.2 * sr / fmin):
        return None, 0.0
    X = np.fft.rfft(x, 2 * n)
    ac = np.fft.irfft(np.abs(X) ** 2)[:n]
    if ac[0] <= 0:
        return None, 0.0
    ac = ac / ac[0] * (n / (n - np.arange(n)))   # unbiased
    lo, hi = int(sr / fmax), int(sr / fmin)
    lag = lo + int(np.argmax(ac[lo:hi]))
    # prefer the shortest lag that is nearly as strong (avoids picking an octave too low)
    for div in (3, 2):
        l2 = int(round(lag / div))
        if l2 >= lo:
            w0, w1 = max(lo, l2 - 2), min(hi, l2 + 3)
            l2 = w0 + int(np.argmax(ac[w0:w1]))
            if ac[l2] > 0.9 * ac[lag]:
                lag = l2
                break
    if 1 <= lag < n - 1:   # parabolic refinement
        a_, b_, c_ = ac[lag - 1], ac[lag], ac[lag + 1]
        den = a_ - 2 * b_ + c_
        lag = lag + (float(np.clip(0.5 * (a_ - c_) / den, -0.5, 0.5)) if den < 0 else 0.0)   # only at a real peak
    return sr / lag, float(min(1.0, max(0.0, ac[int(round(lag))])))


def _bass_notes(mono, sr, bpm, tune_cents=0.0):
    """Clear bass notes: (start sample, end sample, midi, level).
    1) the bass is pitch-tracked every 25 ms (100 ms windows)
    2) a note starts at a re-attack (energy jump) or where the pitch moves (legato 808 lines)
    3) a note's pitch is read from its MIDDLE only, and it counts only if that middle is clearly pitched and steady -
       glides and mumble get no note (the AI's own sound stays there)."""
    d = 8 if sr >= 32000 else 4                                   # ~5.5 kHz copy: plenty for 30-220 Hz
    lp = np.convolve(mono, np.ones(d) / d, mode="same")[::d]
    sr_d = sr / d
    win = int(0.10 * sr_d)
    hop = max(1, int(0.025 * sr_d))
    nf = max(0, (len(lp) - win) // hop)
    if nf < 20:
        return []
    tc = (np.arange(nf) * hop + win / 2) / sr_d                   # frame centre times (s)
    rms = np.array([float(np.sqrt(np.mean(lp[i * hop:i * hop + win] ** 2))) for i in range(nf)])
    floor = 0.08 * float(np.percentile(rms, 95) + 1e-12)
    mid = np.full(nf, np.nan)
    for i in np.where(rms > floor)[0]:
        f, c = _f0(lp[i * hop:i * hop + win], sr_d)
        if f and c >= 0.75:
            mid[i] = 69 + 12 * np.log2(f / 440.0)
    beat = 60.0 / float(bpm or 120)
    ons, _ = _onsets(mono, sr, 25, 200, 0.2 * beat, 2.5, hop=256, n_fft=2048)
    starts = [_flux_peak(mono, sr, 25, 200, o) / sr for o in ons]  # notes start ONLY where the bass re-attacks:
    moves = []                                                     # an 808 never gets an attack the AI didn't play
    for i in range(2, nf):                                         # legato pitch moves only END the note before
        if not (np.isnan(mid[i]) or np.isnan(mid[i - 2])) and abs(mid[i] - mid[i - 2]) > 0.8:
            t_ = float(tc[i - 1])
            if all(abs(t_ - x) > 0.09 for x in starts):
                moves.append(t_)
    bounds = sorted(starts + moves) + [len(mono) / sr]
    start_set = set(starts)
    notes = []
    for s_, e_ in zip(bounds[:-1], bounds[1:]):
        if s_ not in start_set:
            continue
        if e_ - s_ < 0.12:
            continue
        sel = np.where((tc >= s_ + 0.06) & (tc <= min(e_ - 0.04, s_ + 0.7)))[0]
        if len(sel) < 3:
            continue
        v = mid[sel]
        v = v[~np.isnan(v)]
        if len(v) < 0.6 * len(sel) or float(np.std(v)) > 0.35:
            continue
        # the note lasts until the next note or until it dies away (-15 dB under its peak)
        after = np.where(tc >= s_)[0]
        pk_ = float(rms[after[:6]].max()) if len(after) else 0.0
        end_t = e_
        for i in after:
            if tc[i] >= e_:
                break
            if tc[i] > s_ + 0.12 and rms[i] < 0.18 * pk_:
                end_t = float(tc[i])
                break
        midi = int(round(float(np.median(v)) - tune_cents / 100.0))   # nearest note IN THE SONG'S OWN TUNING
        if midi > 47:                                                  # above B2 (~123 Hz) it is not a bass note
            continue
        notes.append((int(s_ * sr), int(min(len(mono), end_t * sr)), midi, pk_))
    return notes


def layer_808(lib: Library, bass_w: str, bpm: float, genre: str, tune_cents: float = 0.0, variant: dict = None) -> dict:
    """A clean signature 808 under the AI bass line, note for note and in tune - in the song's OWN tuning
    (tune_cents = the melody's offset from A440, so the 808 never fights an AI song that sits a little sharp/flat).
    Only clear notes get one; if the bass line is unclear (few confident notes) nothing is changed."""
    pk = lib.pick(genre)
    if variant:
        pk["808"] = variant.get("808") or pk["808"]
    if not pk["use_808"]:
        return {}
    y, sr = sf.read(bass_w, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    notes = _bass_notes(m, sr, bpm, tune_cents)
    dur_s = len(m) / sr
    ratio = 2 ** (float(tune_cents) / 1200.0)
    if len(notes) < max(6, int(dur_s / 20)):   # fewer than ~1 clear note per 20 s: the line is too unclear to follow
        return {"skipped": f"bass line unclear ({len(notes)} clear notes)"}
    mix = float(pk["808_mix"])
    lay = np.zeros(len(m), np.float32)
    for s0, end, midi, pk_ in notes:
        smp = lib.bass808(pk["808"], midi, sr)
        if smp is None:
            continue
        if abs(ratio - 1.0) > 1e-4:   # retune the sample to the song (resample: pitch moves, length follows)
            smp = np.interp(np.arange(0, len(smp) - 1, ratio), np.arange(len(smp)), smp).astype(np.float32)
        L_ = min(len(smp), end - s0 + int(0.04 * sr), len(m) - s0)
        if L_ <= 0:
            continue
        part = smp[:L_].copy()
        f_ = min(L_, int(0.02 * sr))
        part[-f_:] *= np.linspace(1, 0, f_, dtype=np.float32)   # ends with the AI note: no overhang into the next
        seg = m[s0:s0 + int(0.25 * sr)]
        tgt = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
        cur = float(np.sqrt(np.mean(part[:int(0.25 * sr)] ** 2))) + 1e-9
        part *= mix * tgt / cur
        if float(np.dot(m[s0:s0 + min(L_, int(0.03 * sr))], part[:min(L_, int(0.03 * sr))])) < 0:
            part = -part                                             # reinforce, never cancel, the AI note's start
        lay[s0:s0 + L_] += part
    rms0 = float(np.sqrt(np.mean(y ** 2)) + 1e-12)
    y = y * (1.0 - 0.35 * mix) + lay[:, None]   # the AI bass steps back a little so the low end doesn't double up
    y *= min(1.0, rms0 * 10 ** (1 / 20) / (float(np.sqrt(np.mean(y ** 2))) + 1e-12))   # at most +1 dB: same balance
    sf.write(bass_w, y, sr, subtype="FLOAT")
    return {"notes": len(notes), "flavour": pk["808"]}
