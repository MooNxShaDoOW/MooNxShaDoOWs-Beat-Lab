"""The producer's pass on a Mode 2 remix (2A swap / 2B restyle), before the master.

It listens to the song's own stems, finds the beat grid, the bars and where the hooks come in (where the vocal gets
fuller and louder), then plays with the arrangement the way a producer would:
  - a drop before each hook: drums + bass cut for the last beat(s), the hook hits on beat 1 with a crash
  - phrase-end moments with the real kit: a snare stutter, a rim/perc fill (only at the end of 4-bar phrases)
  - (2B) the hooks lift a little: drums + bass +1.2 dB inside hooks, smooth ramps
How much it plays is set by `freedom`: 0 = leave the arrangement alone, 1 = normal, 2 = a special remix.
2A (swap) is the same song, so it stays light-handed: 1-beat drops, at most 2 phrase moments, no lift.
Everything works on copies (new wav files); the vocal is never touched.
"""
import os
import numpy as np
import soundfile as sf

FREE_WORDS = ("special", "experimental", "creative", "crazy", "switch up", "switch-up", "wild", "unique", "surprise", "hard switch")
STRICT_WORDS = ("faithful", "no changes", "same arrangement", "untouched", "as is", "keep everything", "no producer")


def freedom_from(words: str, default: int = 1) -> int:
    t = (words or "").lower()
    if any(w in t for w in STRICT_WORDS):
        return 0
    if any(w in t for w in FREE_WORDS):
        return 2
    return default


def _mono(x):
    return x.mean(axis=1) if x.ndim > 1 else x


def _frames_rms(x, hop):
    n = len(x) // hop
    return np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)


def refine_tempo(drums, sr, approx, span=1.5):
    """The song's EXACT tempo from its drum stem (MooNxShaDoOW 16 Dec: a test song at exactly 100.00 BPM; a grid built at 99 drifted ~2 s
    by the end and the rap fell off the new drums). Scores every tempo within +-span BPM (0.05 then 0.005 steps) by
    how well one steady grid lines up with the hits across the WHOLE song; returns the best (or approx if unsure)."""
    if isinstance(drums, str):
        import soundfile as _sf
        drums, sr = _sf.read(drums, dtype="float32", always_2d=True)
    x = _mono(drums).astype(np.float64)
    hop = 256
    env = _frames_rms(x, hop)
    flux = np.maximum(0, np.diff(np.log(env + 1e-6), prepend=0))
    if len(flux) < 400 or not approx:
        return float(approx)

    def sc(b):
        per = 60.0 / b * sr / hop
        best = 0.0
        for ph in np.arange(0, per, 0.5):
            idx = np.round(np.arange(ph, len(flux) - 1, per)).astype(int)
            best = max(best, float(flux[idx].mean()))
        return best
    grid = np.arange(approx - span, approx + span + 1e-9, 0.05)
    s1 = [sc(b) for b in grid]
    b1 = float(grid[int(np.argmax(s1))])
    fine = np.arange(b1 - 0.06, b1 + 0.0601, 0.005)
    s2 = [sc(b) for b in fine]
    b2 = float(fine[int(np.argmax(s2))])
    base = float(np.median(s1))
    return round(b2, 3) if max(s2) > 1.5 * base else float(approx)


def beat_grid(drums, sr, bpm, song_bpm=None):
    """Beat times (s) of the song from its drum stem: the phase that best lines up with the hits, and the downbeat
    = the beat (of 4) with the most low-end (kick) energy.
    song_bpm = the song's OWN tempo, when the grid asked for is twice / half of it (a trap remix of a 91 BPM song is
    built at 182). 19 Dec: searched directly at the doubled tempo, the phase often locked on the hi-hats BETWEEN the
    beats - on a 100 BPM song the new downbeat sat exactly half a beat off, and every new kick and snare landed on the
    'and' (RAP OFF THE BEAT in 8 of 11 trap remixes). Now the song's own beats are found first, then split / merged."""
    if song_bpm and bpm and float(song_bpm) > 0:
        r_ = float(bpm) / float(song_bpm)
        n_ = int(round(np.log2(r_))) if r_ > 0 else 0
        if n_ != 0 and abs(r_ / (2.0 ** n_) - 1.0) < 0.04:
            bs, ds = beat_grid(drums, sr, float(song_bpm))
            if len(bs) < 8:
                return bs, ds
            if n_ > 0:   # faster grid: every song beat split into 2^n
                m_ = 2 ** n_
                per = float(np.median(np.diff(bs)))
                fine = (bs[:, None] + np.arange(m_)[None, :] * per / m_).ravel()
                return fine, (ds * m_) % 4
            m_ = 2 ** (-n_)   # slower grid: every 2^n-th song beat, the downbeat kept on one of them
            start = ds % m_
            coarse = bs[start::m_]
            return coarse, ((ds - start) // m_) % 4
    x = _mono(drums).astype(np.float64)
    hop = 256
    # the beat is where the KICK and SNARE hit (19 Dec): the phase is searched on the sound under ~2 kHz - sharp
    # hi-hats between the beats no longer pull the grid onto the 'and'
    try:
        from scipy.signal import lfilter as _lf
        a2 = np.exp(-2 * np.pi * 2000 / sr)
        ks = x
        for _ in range(3):   # a firm low-pass: the kick's thump and the snare's body, little hi-hat
            ks = _lf([1 - a2], [1, -a2], ks)
    except Exception:
        F2 = np.fft.rfft(x)
        F2[np.fft.rfftfreq(len(x), 1 / sr) > 2000] = 0
        ks = np.fft.irfft(F2, len(x))
    env_ks = _frames_rms(ks, hop)
    fl1 = 0.1 * float(np.percentile(env_ks, 90)) + 1e-6   # a floor: a faint tick out of near-silence isn't a big hit
    flux = np.maximum(0, np.diff(np.log(env_ks + fl1), prepend=0))
    # low band (kick) envelope: everything under ~150 Hz
    try:
        from scipy.signal import lfilter
        a = np.exp(-2 * np.pi * 150 / sr)
        lo = lfilter([1 - a], [1, -a], x)
    except Exception:
        F = np.fft.rfft(x)
        F[np.fft.rfftfreq(len(x), 1 / sr) > 150] = 0
        lo = np.fft.irfft(F, len(x))
    lo_env = _frames_rms(lo, hop)
    period = 60.0 / float(bpm) * sr / hop
    best, ph_best = -1, 0.0
    for ph in np.arange(0, period, 0.5):
        idx = np.round(np.arange(ph, len(flux) - 1, period)).astype(int)
        s = flux[idx].sum() + 0.5 * flux[np.clip(idx + 1, 0, len(flux) - 1)].sum()
        if s > best:
            best, ph_best = s, ph
    beats = np.arange(ph_best, len(flux) - 1, period) * hop / sr
    if len(beats) < 8:
        return beats, 0
    bi = np.clip(np.round(beats * sr / hop).astype(int), 0, len(lo_env) - 1)
    down = int(np.argmax([lo_env[bi[k::4]].mean() for k in range(4)]))
    return beats, down


def find_hooks(vox, sr, bars, min_bars=4):
    """Bar indices where a hook comes in: the vocal turns fuller/louder (top part of the sung bars) for 4+ bars,
    after a quieter stretch. Returns (entries, hook_bar_mask, bar_db)."""
    v = _mono(vox).astype(np.float64)
    db = []
    for a, b in zip(bars[:-1], bars[1:]):
        seg = v[int(a * sr):int(b * sr)]
        db.append(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) if len(seg) else -120)
    db = np.array(db)
    if not len(db):
        return [], np.zeros(0, bool), db
    sung = db > np.percentile(db, 90) - 18
    if sung.sum() < 8:
        return [], np.zeros(len(db), bool), db
    lo_, hi_ = np.percentile(db[sung], 20), np.percentile(db[sung], 95)
    if hi_ - lo_ < 2.0:                                           # the vocal never gets fuller: no hooks to find
        return [], np.zeros(len(db), bool), db
    thr = (lo_ + hi_) / 2
    hot = (db >= thr) & sung
    for i in range(1, len(hot) - 1):                              # a one-bar dip inside a hook is still the hook
        if not hot[i] and hot[i - 1] and hot[i + 1]:
            hot[i] = True
    mask = np.zeros(len(db), bool)
    i = 0
    while i < len(hot):
        if hot[i]:
            j = i
            while j < len(hot) and hot[j]:
                j += 1
            if j - i >= min_bars:
                mask[i:j] = True
            i = j
        else:
            i += 1
    entries = [i for i in range(1, len(mask)) if mask[i] and not mask[i - 1]]
    # snap each entry to the nearest 4-bar phrase start when within 1 bar (hooks start on phrases)
    out = []
    for e in entries:
        s4 = int(round(e / 4.0) * 4)
        e2 = s4 if abs(s4 - e) <= 1 and s4 > 0 else e
        if not out or e2 - out[-1] >= 8:
            out.append(e2)
    return out, mask, db


def _ramp_gain(n, sr, segs, default=1.0, ramp=0.03):
    """A gain curve: 1.0 everywhere except the (start_s, end_s, gain) segments, with short ramps (no clicks)."""
    g = np.full(n, default, np.float32)
    r = max(1, int(ramp * sr))
    for a, b, gv in segs:
        i0, i1 = max(0, int(a * sr)), min(n, int(b * sr))
        if i1 <= i0:
            continue
        g[i0:i1] = gv
        k0 = max(0, i0 - r)
        g[k0:i0] = np.linspace(g[k0], gv, i0 - k0) if i0 > k0 else g[k0:i0]
        k1 = min(n, i1 + r)
        if k1 > i1:
            g[i1:k1] = np.linspace(gv, default, k1 - i1)
    return g


def _place(buf, smp, t, sr, vel):
    if smp is None:
        return
    i = int(t * sr)
    if i >= len(buf) or i < 0:
        return
    L = min(len(smp), len(buf) - i)
    s = smp[:L] if smp.ndim == 1 else smp[:L].mean(axis=1)
    if buf.ndim == 2:
        buf[i:i + L] += (vel * s)[:, None]
    else:
        buf[i:i + L] += vel * s


HOOK_LIFT_DB = 2.5   # 2B hooks lift on drums + bass (1.2 left remixes flat: 1.7 dB of movement, 'low energy')


def producer_pass(vox_path, drums_path, bass_path, out_dir, bpm, mode, lib=None, kit="classic", freedom=1, seed=0, hooks=None):
    """Returns (new_drums_path, new_bass_path, moves[list of str]). Never raises for analysis trouble: on any problem
    it returns the original paths and an explanation."""
    rng = np.random.default_rng(seed)
    if freedom <= 0:
        return drums_path, bass_path, ["left the arrangement as it is (asked for a faithful remix)"]
    D, sr = sf.read(drums_path, dtype="float32", always_2d=True)
    B, srb = sf.read(bass_path, dtype="float32", always_2d=True)
    V, srv = sf.read(vox_path, dtype="float32", always_2d=True)
    if not (sr == srb == srv):
        return drums_path, bass_path, ["skipped: stems have different sample rates"]
    bpm = float(bpm)
    song_bpm_ = bpm
    while bpm < 100:          # a half-time reading would make 'bars' two real bars long: count on the faster grid
        bpm *= 2
    beats, down = beat_grid(D, sr, bpm, song_bpm=song_bpm_)   # the song's own beats first (19 Dec: off-beat drops)
    if len(beats) < 32:
        return drums_path, bass_path, ["skipped: song too short to find bars"]
    beat = 60.0 / float(bpm)
    bars = beats[down::4]
    entries, mask, _db = find_hooks(V, sr, bars)
    if hooks:   # the song's OWN chorus (where it repeats) - the drops and the lift are built around it
        mask = np.zeros(len(bars), bool)
        entries = []
        for a, b in hooks:
            i0 = int(np.argmin(np.abs(bars - a)))
            i1 = max(i0 + 1, int(np.argmin(np.abs(bars - b))))
            mask[i0:i1] = True
            entries.append(i0)
    swap = mode == "swap"
    moves, cut = [], []
    drops = entries[:4]
    for e in drops:                                              # the drop before each hook
        t1 = bars[e]
        nb = 1 if swap or freedom == 1 and rng.random() < 0.5 else 2
        t0 = t1 - nb * beat
        cut.append((t0, t1 - 0.005, 0.0))
        moves.append(f"{nb}-beat drop before the hook at {int(t1 // 60)}:{int(t1 % 60):02d}")
    D2, B2 = D.copy(), B.copy()
    if cut:
        g = _ramp_gain(len(D2), sr, cut, ramp=0.008)
        D2 *= g[:, None]
        B2 *= _ramp_gain(len(B2), sr, cut, ramp=0.008)[:len(B2), None]
    # the real kit for the producer's moments
    snare = crash = rim = None
    if lib is not None:
        try:
            snare = lib.drum("snare", kit, sr)
            rim = lib.drum("rim", kit, sr)
            cp = os.path.join(lib.built, "cymbals", f"crash_{kit}.wav")
            crash = lib._load(cp, sr) if os.path.exists(cp) else lib._load(os.path.join(lib.built, "cymbals", "crash_classic.wav"), sr)
        except Exception:
            snare = crash = rim = None
    lvl = float(np.percentile(np.abs(_mono(D)), 99.5)) or 0.3
    for e in drops:
        _place(D2, crash, bars[e], sr, 0.45 * lvl)
    # phrase-end moments: end of 4-bar phrases, not within 2 bars of a hook entry, not in the first 8 bars
    n_mom = (rng.integers(1, 3) if freedom == 1 else rng.integers(3, 6))
    if swap:
        n_mom = min(n_mom, 2)
    cands = [k for k in range(8, len(bars) - 6, 4) if all(abs(k - e) > 2 for e in entries) and k - 1 < len(mask)]
    rng.shuffle(cands)
    for k in sorted(cands[:n_mom]):
        t_end = bars[k]
        if snare is not None and (rim is None or rng.random() < 0.55):
            t0 = t_end - beat / 2
            for i in range(8):
                _place(D2, snare, t0 + i * beat / 16, sr, (0.15 + 0.035 * i) * lvl)   # softer (MooNxShaDoOW: no clicky bursts)
            moves.append(f"snare stutter into {int(t_end // 60)}:{int(t_end % 60):02d}")
        elif rim is not None:
            t0 = t_end - 2 * beat
            for i in range(8):
                _place(D2, rim, t0 + i * beat / 4, sr, (0.18 + 0.03 * i) * lvl)
            moves.append(f"rim fill into {int(t_end // 60)}:{int(t_end % 60):02d}")
    # 2B: hooks lift
    if not swap and mask.any():
        segs = []
        i = 0
        while i < len(mask):
            if mask[i]:
                j = i
                while j < len(mask) and mask[j]:
                    j += 1
                segs.append((bars[i], bars[min(j, len(bars) - 1)], 10 ** (HOOK_LIFT_DB / 20)))
                i = j
            else:
                i += 1
        gl = _ramp_gain(len(D2), sr, segs, ramp=0.25)
        D2 *= gl[:, None]
        B2 *= gl[:len(B2), None]
        moves.append(f"hooks lift +{HOOK_LIFT_DB:.1f} dB on drums + bass ({len(segs)} hook section(s))")
    pk = max(np.abs(D2).max(), 1e-9)
    if pk > 0.98:
        D2 *= 0.98 / pk
    pkb = max(np.abs(B2).max(), 1e-9)
    if pkb > 0.98:
        B2 *= 0.98 / pkb
    os.makedirs(out_dir, exist_ok=True)
    dp, bp = os.path.join(out_dir, "drums_producer.wav"), os.path.join(out_dir, "bass_producer.wav")
    sf.write(dp, D2, sr)
    sf.write(bp, B2, sr)
    if not entries:
        moves.append("no clear hook entries found in the vocal - only phrase moments")
    return dp, bp, moves


# ---------------------------------------------------------------- the producer tag (MooNxShaDoOW's "shadow", dry)
def load_tag(samples_dir, sr=44100):
    """samples/producer_tag/tag.json -> {"file": "shadow_tag.wav", "on": true}. Returns (mono float32, name) or (None, '')."""
    import json
    d = os.path.join(samples_dir, "producer_tag")
    try:
        with open(os.path.join(d, "tag.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
    except Exception:
        return None, ""
    if not cfg.get("on", True):
        return None, ""
    p = os.path.join(d, cfg.get("file") or "shadow_tag.wav")
    if not os.path.exists(p):
        return None, ""
    x, r = sf.read(p, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if r != sr:
        n = int(round(len(x) * sr / r))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x, os.path.splitext(os.path.basename(p))[0]


def drop_time(drums, sr, bpm, max_t=24.0, min_t=1.2):
    """Where the beat 'drops' in the first seconds: the first bar line where the drums get >= 6 dB louder than the
    bar before. Producers end the tag right there. Falls back to the 2nd (or 4th) bar line."""
    x = _mono(drums).astype(np.float64)
    bar = 240.0 / float(bpm)
    while bar < 1.2:
        bar *= 2
    best = None
    k = 1
    while k * bar <= max_t and (k + 1) * bar * sr < len(x):
        a = x[int((k - 1) * bar * sr):int(k * bar * sr)]
        b = x[int(k * bar * sr):int((k + 1) * bar * sr)]
        if k * bar >= min_t and _db(b) - _db(a) >= 6.0 and _db(b) > -45:
            best = k * bar
            break
        k += 1
    if best is None:
        best = 2 * bar if 2 * bar >= min_t else 4 * bar
    return best


def _db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-12)


def vocal_free_end(vox, sr, tag_len, beats=None, before=None, max_t=40.0):
    """Mode 2: the end time for the tag in the first stretch with no singing that can hold it (+0.3 s), ending on a
    beat. `before` = prefer ending right before this time (the first vocal entry). None when there is no room."""
    v = _mono(vox).astype(np.float64)
    hop = int(0.05 * sr)
    n = min(len(v) // hop, int(max_t / 0.05))
    if n < 10:
        return None
    env = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]) + 1e-9
    db = 20 * np.log10(env)
    ref = np.percentile(20 * np.log10(np.array([np.sqrt(np.mean(v[i:i + hop] ** 2)) + 1e-9 for i in range(0, len(v) - hop, hop * 4)])), 90)
    quiet = db < ref - 28
    need = int((tag_len + 0.3) / 0.05)
    i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if j - i >= need:
                end = j * 0.05 - 0.1                                           # just before the voice comes in
                if beats is not None and len(beats):
                    ok = [b for b in beats if i * 0.05 + tag_len + 0.15 <= b <= end]
                    end = ok[-1] if ok else end
                return end
            i = j
        else:
            i += 1
    return None


def place_tag(stem_path, tag, t_end, duck_db=6.0, level_db=None, sr_expect=None):
    """Mix the tag into a stem so it ENDS at t_end; the stem ducks under it (smooth). Writes the stem in place.
    Level: the tag sits ~3 dB over the stem's loud level (it must be heard, not shout). Returns the start time."""
    x, sr = sf.read(stem_path, dtype="float32", always_2d=True)
    t = tag
    t0 = max(0.0, t_end - len(t) / sr)
    i0 = int(t0 * sr)
    L = min(len(t), len(x) - i0)
    if L <= 0:
        return None
    hop = int(0.1 * sr)
    m = x.mean(axis=1)
    r = np.array([np.sqrt(np.mean(m[i:i + hop] ** 2)) for i in range(0, max(1, len(m) - hop), hop)]) + 1e-9
    loud = 20 * np.log10(np.percentile(r, 90))
    tl = _db(t[t ** 2 > (np.max(np.abs(t)) * 0.05) ** 2]) if np.any(np.abs(t) > 0) else -20
    g = 10 ** (((level_db if level_db is not None else loud + 3.0) - tl) / 20)
    duck = np.ones(len(x), np.float32)
    a, b = max(0, i0 - int(0.08 * sr)), min(len(x), i0 + L + int(0.12 * sr))
    duck[a:b] = 10 ** (-duck_db / 20)
    w = int(0.05 * sr)
    duck = np.convolve(duck, np.ones(w) / w, "same").astype(np.float32)
    x *= duck[:, None]
    x[i0:i0 + L] += (g * t[:L])[:, None]
    pk = float(np.abs(x).max())
    if pk > 0.99:
        x *= 0.99 / pk
    sf.write(stem_path, x, sr)
    return t0
