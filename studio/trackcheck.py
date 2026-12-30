"""Local self-check for AI Music Studio tracks (numpy + ffmpeg only).

analyze_track(mp3, stems_dir=None) -> dict of measurements
format_report(result) -> plain-language PASS / WARN report
take_score(result) -> number for ranking takes (higher = better)
"""
import os, re, subprocess, sys
import numpy as np

SR = 11025
HOP = 256


def _decode(path, sr=SR, ch=1, ffmpeg="ffmpeg", seconds=None):
    cmd = [ffmpeg, "-v", "error"] + (["-t", str(seconds)] if seconds else []) + ["-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)
    return x.reshape(-1, 2) if ch == 2 else x


def _onset(y):
    n = (len(y) - HOP) // HOP
    if n <= 2:
        return np.zeros(1)
    e = (y[: n * HOP].reshape(n, HOP) ** 2).sum(1)
    d = np.maximum(0, np.diff(np.log1p(e * 1e4)))
    return (d - d.mean()) / (d.std() + 1e-9)


def _tempo(o):
    """(bpm, steadiness 0-1) from an onset envelope via autocorrelation."""
    o = o[:4000]
    if len(o) < 400:
        return 0.0, 0.0
    ac = np.correlate(o, o, "full")[len(o) - 1:]
    if ac[0] < 1e-6:                                                          # silence has no tempo
        return 0.0, 0.0
    fr = SR / HOP
    lags = np.arange(len(ac))
    bpm = 60 * fr / np.maximum(lags, 1)
    m = (bpm > 70) & (bpm < 200)
    i = int(np.argmax(ac[m]))
    st = float(ac[m][i] / (ac[0] + 1e-9))
    # a groove can repeat per bar / 2 beats rather than per beat (drill triplet hats, syncopated trap kicks): a pattern
    # that loops exactly every bar is steady too - the beat-only reading called programmed drill loops "drifting"
    mb = (bpm > 30) & (bpm <= 70)
    if mb.any():
        st = max(st, float(ac[mb].max() / (ac[0] + 1e-9)))
    return float(60 * fr / lags[m][i]), st


def _lock(drums_o, vox_o):
    """How much more the drum hits line up with the vocal rhythm than chance (≈0 = random)."""
    L = min(len(drums_o), len(vox_o))
    if L < 400:
        return None
    d, v = drums_o[:L], vox_o[:L]
    real = float(np.dot(d, v) / L)
    base = float(np.mean([np.dot(np.roll(d, k), v) / L for k in (37, 71, 113, 151, 197)]))
    return real - base


def analyze_track(path, stems_dir=None, ffmpeg="ffmpeg", ffprobe=None):
    ffprobe = ffprobe or os.path.join(os.path.dirname(ffmpeg), "ffprobe.exe" if ffmpeg.lower().endswith(".exe") else "ffprobe")
    r = {"file": path, "name": os.path.basename(path)}
    # format
    try:
        out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration,bit_rate:stream=sample_rate,channels",
                              "-of", "default=nw=1", path], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        kv = dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
        r["duration"] = float(kv.get("duration", 0) or 0)
        r["kbps"] = round(float(kv.get("bit_rate", 0) or 0) / 1000)
        r["sample_rate"] = int(kv.get("sample_rate", 0) or 0)
    except Exception:
        r.update(duration=0.0, kbps=0, sample_rate=0)
    # loudness + true peak
    try:
        err = subprocess.run([ffmpeg, "-hide_banner", "-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        summ = err[err.rfind("Summary:"):] if "Summary:" in err else err
        r["lufs"] = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
        r["lra"] = float(re.search(r"LRA:\s+([\d.]+) LU", summ).group(1))
        tp = re.search(r"True peak:\s*\n?\s*Peak:\s+(-?[\d.inf]+) dBFS", summ)
        r["true_peak"] = float(tp.group(1)) if tp else None
    except Exception:
        r.update(lufs=None, lra=None, true_peak=None)
    # signal-based measurements
    y = _decode(path, ffmpeg=ffmpeg)
    st = _decode(path, sr=44100, ch=2, ffmpeg=ffmpeg, seconds=150)
    if len(y) < SR * 5:
        r["error"] = "audio too short or unreadable"
        return r
    w = SR * 2
    rms = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w + 1, w)])
    db = 20 * np.log10(rms + 1e-9)
    mid = db[2:-4] if len(db) > 8 else db
    r["dropouts"] = int(np.sum(mid < -45))
    r["fade_db"] = float(np.mean(db[:-2]) - db[-1]) if len(db) > 3 else 0.0
    m, s = st.mean(1), (st[:, 0] - st[:, 1]) / 2
    r["width"] = float(np.sqrt(np.mean(s ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9))
    seg = m[44100 * 10:] if len(m) > 44100 * 40 else m
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / 44100)
    tot = X.sum() + 1e-12
    r["bass_share"] = float(X[(fr >= 20) & (fr < 120)].sum() / tot)
    r["high_share"] = float(X[(fr >= 4000)].sum() / tot)
    # tempo / groove from the drums stem when there is one
    drums = os.path.join(stems_dir, "drums.wav") if stems_dir else ""
    vocals = os.path.join(stems_dir, "vocals.wav") if stems_dir else ""
    d_o = _onset(_decode(drums, ffmpeg=ffmpeg, seconds=200)) if drums and os.path.exists(drums) else _onset(y[:SR * 200])
    r["bpm"], r["steadiness"] = _tempo(d_o)
    r["drums_stem"] = bool(drums and os.path.exists(drums))
    r["vocal_lock"] = _lock(d_o, _onset(_decode(vocals, ffmpeg=ffmpeg, seconds=200))) if vocals and os.path.exists(vocals) else None
    # hooks from the Mode 1 file name
    h = re.search(r"Hook1@(\d+)s_Hook2@(\d+)s", r["name"])
    r["hooks"] = (int(h.group(1)), int(h.group(2))) if h else None
    if r["hooks"]:
        try:
            r["hook_starts"] = [section_rise(path, x, ffmpeg=ffmpeg) for x in r["hooks"]]
        except Exception:
            r["hook_starts"] = None
    # glitches + structure (what a listener notices)
    try:
        st = _decode_stereo(path, ffmpeg)
        r["click_times"] = find_clicks(st)
        r["clicks"] = len(r["click_times"])
        r["phase"] = stereo_phase(st)
        mono = st.mean(axis=1)
        sec = 44100
        env = np.array([np.sqrt(np.mean(mono[i:i + sec] ** 2) + 1e-12) for i in range(0, len(mono) - sec, sec)])
        db = 20 * np.log10(env + 1e-9)
        loud = np.percentile(db, 90)
        r["intro_sec"] = int(np.argmax(db > loud - 6)) if len(db) else 0
        bpm_m = re.search(r"_(\d{2,3})BPM_", r["name"])
        if bpm_m:
            r["kick_pattern"], r["kick_beat"], r["kick_bar"] = kick_pattern(path, int(bpm_m.group(1)), ffmpeg)
        if r["hooks"] and bpm_m:
            bar = 240.0 / int(bpm_m.group(1))
            hl = int((16 if bar < 2 else 8) * bar)
            mask = np.zeros(len(db), bool)
            for h in r["hooks"]:
                mask[h:h + hl] = True
            verse = np.zeros(len(db), bool)
            verse[r["intro_sec"]:] = True
            verse &= ~mask
            if mask.any() and verse.any():
                r["hook_lift_db"] = float(np.mean(db[mask]) - np.mean(db[verse]))
    except Exception:
        pass
    return r


def follow_plan(r, plan, path, ffmpeg="ffmpeg"):
    """The form the composer meant (S.form_plan). A club form's drops are measured over their own bars, against its grooves: a breakdown without kick and bass is
    quieter on purpose, and counted with the verses it made every drop look far too loud."""
    r["form_plan"] = dict(plan or {})
    if r["form_plan"].get("kind") == "hook first":                            # version 49: the verses come after the hook: the hooks are measured against them
        plan = dict(plan, grooves=plan.get("verses") or [])
    elif r["form_plan"].get("bare"):                                          # version 49: a part without chords is quieter on purpose: hooks and verses are compared where the band plays
        off = {x for b, n in plan["bare"] for x in range(b, b + n)}
        full = lambda spans: [[x, 1] for b, n in spans or [] for x in range(b, b + n) if x not in off]
        plan = dict(plan, drops=full(plan.get("drops")), grooves=full(plan.get("verses")))
    elif r["form_plan"].get("kind") != "club":
        return r
    if r.get("hook_lift_db") is None:
        return r
    try:
        m = _decode_stereo(path, ffmpeg).mean(axis=1)
        db = np.array([20 * np.log10(np.sqrt(np.mean(m[i:i + 44100] ** 2) + 1e-12) + 1e-9) for i in range(0, len(m) - 44100, 44100)])
        T = plan["bar_s"]
        at = lambda spans: np.concatenate([db[int(np.ceil(b * T)):int((b + n) * T)] for b, n in spans] or [db[:0]])
        a, b = at(plan["drops"]), at(plan.get("grooves") or [])
        if len(a) and len(b):
            r["hook_lift_db"] = float(np.mean(a) - np.mean(b))
    except Exception:
        pass
    return r


def _decode_mono(path, ffmpeg="ffmpeg", sr=11025, seconds=None):
    cmd = [ffmpeg, "-v", "error", "-i", path] + (["-t", str(seconds)] if seconds else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)


def _flux_rms(y, sr, hop=256, win=1024):
    n = len(y) // hop
    rms = np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    pad = np.pad(y, (win // 2, win // 2))
    spec = np.abs(np.fft.rfft(np.stack([pad[i * hop:i * hop + win] * np.hanning(win) for i in range(n)]), axis=1))
    flux = np.concatenate([[0], np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(axis=1)])
    return flux, rms, sr / hop


def estimate_tempo(y, sr):
    """Tempo from onset autocorrelation: take the strongest periodicity, then fold it into the usual 70-140 BPM
    range when the half/double tempo is also present (an 86 BPM song often peaks at 172 because of its hi-hats).
    Returns BPM."""
    flux, _, fr = _flux_rms(np.asarray(y, dtype=np.float32), sr)
    f = flux - flux.mean()
    ac = np.correlate(f, f, mode="full")[len(f) - 1:]
    ac = ac / (ac[0] + 1e-9)
    def A(bpm):
        lag = fr * 60.0 / bpm
        i = int(lag)
        if i + 1 >= len(ac):
            return -1.0
        w = lag - i
        return float((1 - w) * ac[i] + w * ac[i + 1])
    bs = np.arange(55.0, 200.5, 0.5)
    best = float(bs[int(np.argmax([A(b) for b in bs]))])
    # refine around the peak
    fine = np.arange(best - 1.0, best + 1.05, 0.1)
    best = float(fine[int(np.argmax([A(b) for b in fine]))])
    top = A(best)
    if best > 140 and A(best / 2) > 0.3 * top:
        best /= 2
    elif best < 70 and A(best * 2) > 0.3 * top:
        best *= 2
    return round(best, 1)


def _section_score(rms, fr, peak, t, span):
    """How strongly a new, loud section starts at t: loudness of the next `span` s + the jump from the `span` before."""
    n = len(rms)
    def m(a, b):
        a, b = int(max(0, a) * fr), int(min(n / fr, b) * fr)
        return float(rms[a:b].mean()) if b > a else 0.0
    after, before = m(t, t + span), m(t - span, t)
    return after / peak + 1.5 * max(0.0, after - before) / peak, (after - before) / peak


def find_section_starts(path, bpm, ffmpeg="ffmpeg", sr=11025):
    """Hook = the START of a high-energy section (chorus / drop). Searches every 0.25 s, then snaps to the
    nearest bar line. Hook 1 >= 30 s; Hook 2 >= Hook 1 + 40 s; both leave room for an 8-bar hook."""
    y = _decode_mono(path, ffmpeg, sr)
    flux, rms, fr = _flux_rms(y, sr)
    end = len(rms) / fr
    bpm = float(bpm) if bpm and float(bpm) > 40 else estimate_tempo(y[:sr * 120], sr)
    bar = 240.0 / bpm
    peak = float(np.percentile(rms, 95)) + 1e-9
    # bar grid phase: offset whose bar lines carry the strongest onsets
    offs = np.linspace(0, bar, 48, endpoint=False)
    vals = [flux[np.clip((np.arange(o, end, bar) * fr).astype(int), 0, len(flux) - 1)].sum() for o in offs]
    off = float(offs[int(np.argmax(vals))])
    def snap(t):
        g = off + round((t - off) / bar) * bar
        return g if abs(g - t) <= 0.6 * bar else t
    span = 8.0
    hook_len = (16 if bar < 2.0 else 8) * bar
    def best_in(a, b):
        ts = np.arange(a, b, 0.25)
        if len(ts) == 0:
            return None
        return float(ts[int(np.argmax([_section_score(rms, fr, peak, t, span)[0] for t in ts]))])
    # the beat should run at least one 8-bar verse before the first hook
    db = 20 * np.log10(rms + 1e-9)
    loud = np.percentile(db, 90)
    first_loud = float(np.argmax(db > loud - 6) / fr)
    lo = max(30.0, first_loud + 8 * bar)
    if lo > min(90.0, end - 60.0):
        lo = 30.0
    h1 = best_in(lo, max(lo + 1, min(lo + 60.0, end - 60.0)))
    h1 = snap(h1) if h1 is not None else 32.0
    h1 = max(h1, 30.0)
    h2 = best_in(h1 + 40.0, end - hook_len - 5)
    h2 = snap(h2) if h2 is not None else min(h1 + 48.0, end - 15)
    h2 = max(h2, h1 + 40.0)
    return int(round(h1)), int(round(h2))


def section_rise(path, t, ffmpeg="ffmpeg", sr=11025):
    """Where does the section around time t really start? Same scoring as find_section_starts.
    Returns (start_sec, rise) searching t-15..t+5 s."""
    y = _decode_mono(path, ffmpeg, sr)
    flux, rms, fr = _flux_rms(y, sr)
    peak = float(np.percentile(rms, 95)) + 1e-9
    ts = np.arange(max(0.0, t - 15), t + 5, 0.25)
    scores = [_section_score(rms, fr, peak, c, 8.0) for c in ts]
    k = int(np.argmax([sc for sc, _ in scores]))
    return float(ts[k]), float(scores[k][1])


def mmss(t):
    t = int(round(float(t)))
    return f"{t // 60}:{t % 60:02d}"


def _decode_stereo(path, ffmpeg="ffmpeg", sr=44100):
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def find_clicks(st, sr=44100):
    """Clicks/pops = an isolated spike: huge next to the local level (ratio) AND quiet a few samples either side
    (isolation). Drum hits are loud but stay busy around their peak, so they don't count.
    Returns a list of times in seconds."""
    hits = []
    for ch in range(st.shape[1]):
        x = st[:, ch].astype(np.float64)
        r = np.abs(np.diff(x, 2))
        w = int(sr * 0.01)
        cs = np.cumsum(np.concatenate([[0.0], r]))
        loc = (cs[w:] - cs[:-w]) / w
        loc = np.concatenate([np.full(w // 2, loc[0]), loc, np.full(len(r) - len(loc) - w // 2, loc[-1])])
        ratio = r / (loc + 1e-5)
        cand = np.where((ratio > 30) & (r > 0.05))[0]           # cheap pre-filter
        if len(cand) == 0:
            continue
        pad = np.pad(r, (40, 40))
        for n in cand:
            win = pad[n:n + 81]
            side = max(win[:37].max(), win[44:].max())
            iso = r[n] / (side + 1e-6)
            if iso > 12 or (iso > 9 and ratio[n] > 38):
                hits.append(n / sr)
    hits.sort()
    events = []
    for t in hits:
        if not events or t - events[-1] > 0.05:
            events.append(t)
    return events


def stereo_phase(st):
    l, r = st[:, 0].astype(np.float64), st[:, 1].astype(np.float64)
    return float(np.sum(l * r) / (np.sqrt(np.sum(l * l) * np.sum(r * r)) + 1e-12))


def kick_pattern(path, bpm, ffmpeg="ffmpeg", sr=22050, seconds=120):
    """How often the low-end (kick/808) repeats: 'every beat' = four-on-the-floor (house/disco/EDM),
    'half-time' = hip-hop/trap pattern. Returns (label, repeat-at-1-beat, repeat-at-1-bar)."""
    y = _decode_mono(path, ffmpeg, sr, seconds)
    n, hop = 2048, 512
    if len(y) < n * 4 or not bpm:
        return "", 0.0, 0.0
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * np.hanning(n)
    S = np.abs(np.fft.rfft(frames, axis=1))
    fq = np.fft.rfftfreq(n, 1 / sr)
    e = S[:, (fq >= 30) & (fq < 120)].sum(1)
    on = np.maximum(0, np.diff(np.log1p(e)))
    on -= on.mean()
    ac = np.correlate(on, on, "full")[len(on) - 1:]
    ac /= ac[0] + 1e-12
    beat = (sr / hop) * 60.0 / float(bpm)
    a1, a4 = float(ac[int(round(beat))]), float(ac[int(round(beat * 4))])
    label = "every beat" if a1 > 0.4 else "half-time" if a4 > 0.4 and a1 < 0.25 else "mixed"
    return label, a1, a4


def steady_kick(path, ffmpeg="ffmpeg", sr=22050, hop=256):
    """Does the kick fall on every beat at a house tempo (114 to 134)? How surely, 0 to 1. Of 192 beats 36 of the 37 with such a kick got 0.28 or more,
    and no other more than 0.15."""
    y = _decode_mono(path, ffmpeg, sr, 100)[20 * sr:]
    if len(y) < 30 * sr:
        return 0.0
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y, 1024)[::hop] * np.hanning(1024), axis=1))
    fq = np.fft.rfftfreq(1024, 1 / sr)
    on = np.maximum(0, np.diff(np.log1p(S[:, (fq >= 30) & (fq < 130)].sum(1))))
    on -= on.mean()
    ac = np.correlate(on, on, "full")[len(on) - 1:]
    ac /= ac[0] + 1e-12
    def at(bpm, beats):
        k = int(round(sr / hop * 60 / bpm * beats))
        return ac[max(0, k - 1):k + 2].max()
    return float(max(0.0, max(min(at(b, n) for n in (1, 2, 3, 4)) for b in np.arange(114, 135, 0.25))))


STEADY = 0.22


def felt_bpm(bpm, hiphop=True):
    """The tempo lyrics are counted in: above 105 BPM a line spans 2 bars (trap at 140 = 70, house at 125 = 62.5)."""
    return bpm / 2.0 if bpm >= 105 else float(bpm)


def place_hooks(path, bpm, felt, verse_bars, ffmpeg="ffmpeg", sr=11025, hook_bars=8, h1_max=None):
    """Put the hooks after a chosen verse length (in felt bars = lines of lyrics), nudged onto a nearby
    section start when there is one (+-1 bar), else onto the bar grid. verse_bars 0 = hook first (at 30 s).
    Hook 1 >= 30 s and Hook 2 >= Hook 1 + 40 s still hold."""
    y = _decode_mono(path, ffmpeg, sr)
    flux, rms, fr = _flux_rms(y, sr)
    end = len(rms) / fr
    fbar = 240.0 / float(felt)
    peak = float(np.percentile(rms, 95)) + 1e-9
    db = 20 * np.log10(rms + 1e-9)
    first_loud = float(np.argmax(db > np.percentile(db, 90) - 6) / fr)
    offs = np.linspace(0, fbar, 64, endpoint=False)
    vals = [flux[np.clip((np.arange(o, end, fbar) * fr).astype(int), 0, len(flux) - 1)].sum() for o in offs]
    off = float(offs[int(np.argmax(vals))])
    def grid(t):
        return off + round((t - off) / fbar) * fbar
    def nudge(t, lo=30.0, hi=None):
        """Best hook start from 8 bars before to 4 bars after the plan: a LOUD section start (never a breakdown), scored like the
        checker does, with a small penalty for moving away from the planned spot."""
        hi = end - 8 * fbar * 0.5 if hi is None else hi
        cands = [c for c in np.arange(grid(t) - 8 * fbar, grid(t) + 4 * fbar + 0.01, fbar / 2) if lo <= c <= hi]
        if not cands:
            return max(lo, grid(t))
        best, best_sc = cands[0], -9.0
        for c in cands:
            fine = np.arange(max(0.0, c - 0.5), c + 0.51, 0.125)
            scs = [_section_score(rms, fr, peak, x, 8.0) for x in fine]
            k = int(np.argmax([a for a, _ in scs]))
            sc = scs[k][0] - 0.015 * abs(fine[k] - t) / fbar   # loudness wins over staying exactly on plan
            if sc > best_sc:
                best, best_sc = float(fine[k]), sc
        return best

    hook_len = hook_bars * fbar
    plan1 = max(30.0, first_loud + verse_bars * fbar)
    if h1_max:   # the A&R's limit: the plan AND the nudge stay before ~1:02 (MooNxShaDoOW's 30 s minimum still holds)
        while plan1 > h1_max - fbar and plan1 - 4 * fbar >= 30.0:
            plan1 -= 4 * fbar
        t1 = nudge(min(plan1, h1_max), lo=30.0, hi=max(30.0 + fbar, h1_max))
    else:
        t1 = nudge(plan1, lo=30.0)
    t2 = nudge(t1 + hook_len + max(verse_bars, 8) * fbar, lo=t1 + 40.0)   # hook first still gets a real verse 2
    while t2 < t1 + 40.0:
        t2 += fbar
    if t2 > end - hook_len * 0.5:   # keep most of hook 2 inside the beat
        t2 = max(t1 + 40.0, grid(end - hook_len - 2))
    return int(round(t1)), int(round(t2)), first_loud


def hook_pad(path, bpm, felt, ffmpeg="ffmpeg", sr=11025, min_hook=30.0, max_bars=4, max_sec=9.5):
    """The beat's first big section (drop) starts a little BEFORE the 30 s minimum -> Hook 1 can't sit on it and a
    singer at 30 s comes in late. Returns (insert_at, pad_sec): repeat `pad_sec` (whole felt bars) of the build-up
    at `insert_at` so the drop moves to >= 30 s. (0, 0) when nothing is needed."""
    y = _decode_mono(path, ffmpeg, sr)
    flux, rms, fr = _flux_rms(y, sr)
    end = len(rms) / fr
    fbar = 240.0 / float(felt)
    peak = float(np.percentile(rms, 95)) + 1e-9
    offs = np.linspace(0, fbar, 64, endpoint=False)
    vals = [flux[np.clip((np.arange(o, end, fbar) * fr).astype(int), 0, len(flux) - 1)].sum() for o in offs]
    off = float(offs[int(np.argmax(vals))])
    def best_in(lo, hi):
        bt, bs = None, -9.0
        for t in np.arange(max(1.0, lo), hi, 0.125):
            sc, rise = _section_score(rms, fr, peak, t, 8.0)
            if rise > 0.12 and sc > bs:
                bt, bs = float(t), sc
        return bt, bs
    early, s_early = best_in(min_hook - min(max_bars * fbar, max_sec), min_hook - 1.5)
    if early is None:
        return 0.0, 0.0
    _, s_late = best_in(min_hook, min_hook + 8 * fbar)
    if s_late > s_early + 0.05:      # a clearly bigger section comes after 30 s anyway -> hooks go there
        return 0.0, 0.0
    early = off + round((early - off) / fbar) * fbar   # the drop on the bar grid
    n = int(np.ceil((min_hook - early) / fbar - 1e-6))
    if n < 1 or n > max_bars or n * fbar > max_sec + 0.5:
        return 0.0, 0.0
    pad = n * fbar
    ins = early - pad - fbar                   # repeat the bars just before the build-up (keep the last bar unique)
    while ins < 0:
        ins += fbar
    if ins + pad > early + 0.01:
        ins = early - pad
    if ins < 0:
        return 0.0, 0.0
    return round(float(ins), 3), round(float(pad), 3)


def lyrics_plan(h1, h2, felt, length, intro_end=0.0, hook_bars=8, hook_len_sec=None):
    """How many lines (bars) to write per section."""
    fbar = 240.0 / float(felt)
    hook_len = float(hook_len_sec) if hook_len_sec else hook_bars * fbar
    hook_bars = int(round(hook_len / fbar))
    def mm(t):
        t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
    parts = []
    intro_end = max(0.0, min(float(intro_end), h1 - fbar))
    if intro_end >= fbar:
        parts.append(f"intro {mm(0)}-{mm(intro_end)}")
    v1 = int(round((h1 - intro_end) / fbar))
    parts.append(f"verse 1: {v1} lines ({mm(intro_end)}-{mm(h1)})")
    parts.append(f"HOOK: {hook_bars} lines ({mm(h1)}-{mm(h1 + hook_len)})")
    v2 = int(round((h2 - h1 - hook_len) / fbar))
    if v2 > 0:
        parts.append(f"verse 2: {v2} lines ({mm(h1 + hook_len)}-{mm(h2)})")
    h2_end = min(length, h2 + hook_len)
    parts.append(f"HOOK again: {int(round((h2_end - h2) / fbar))} lines ({mm(h2)}-{mm(h2_end)})")
    if length - h2_end > fbar * 2:
        parts.append(f"outro / verse 3: {int(round((length - h2_end) / fbar))} lines ({mm(h2_end)}-{mm(length)})")
    return f"1 line = 1 bar = {fbar:.1f}s | " + " | ".join(parts)


def intro_cut(path, felt, ffmpeg="ffmpeg", sr=11025, max_intro=20.0, lead_bars=2):
    """Seconds to cut from the start when the beat takes too long to really begin (keeps a short lead-in of
    `lead_bars` felt bars, on a strong onset). 0 when the intro is already short."""
    y = _decode_mono(path, ffmpeg, sr)
    flux, rms, fr = _flux_rms(y, sr)
    db = 20 * np.log10(rms + 1e-9)
    first_loud = float(np.argmax(db > np.percentile(db, 90) - 6) / fr)
    if first_loud <= max_intro:
        return 0.0
    fbar = 240.0 / float(felt)
    target = max(0.0, first_loud - lead_bars * fbar)
    a, b = int(max(0, target - 0.5) * fr), int((target + 0.5) * fr)
    k = a + int(np.argmax(flux[a:b])) if b > a else int(target * fr)   # start on a hit, not mid-note
    return max(0.0, k / fr - 0.02)


def tone_shares(path, ffmpeg="ffmpeg"):
    """(bass_share, high_share) exactly as analyze_track measures them: energy under 120 Hz / above 4 kHz."""
    st = _decode_stereo(path, ffmpeg)
    m = st.mean(1)
    seg = m[44100 * 10:] if len(m) > 44100 * 40 else m
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / 44100)
    tot = X.sum() + 1e-12
    return float(X[(fr >= 20) & (fr < 120)].sum() / tot), float(X[(fr >= 4000)].sum() / tot)




def _samples(path, ffmpeg="ffmpeg"):
    """A stereo WAV of floats at 44.1 kHz (every mix in the making is one) is read straight from the disk: the same samples _decode_stereo gives."""
    try:
        import soundfile as sf
        i = sf.info(path)
        if (i.format, i.subtype, i.samplerate, i.channels) in (("WAV", "FLOAT", 44100, 2), ("WAVEX", "FLOAT", 44100, 2)):
            return sf.read(path, dtype="float32", always_2d=True)[0]
    except Exception:
        pass
    return _decode_stereo(path, ffmpeg)


def mix_share(path, what, ffmpeg="ffmpeg", seconds=150):
    """mix_profile's "bass" or "width" alone, the same number without measuring all the rest: the mix is read after every small move."""
    st = _samples(path, ffmpeg)[: 44100 * seconds]
    m = st.mean(1)
    if what == "width":
        return round(float(np.sqrt(np.mean(((st[:, 0] - st[:, 1]) / 2) ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9)), 4)
    seg = m[44100 * 10:] if len(m) > 44100 * 40 else m
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / 44100)
    return round(float(X[(fr >= 20) & (fr < 120)].sum() / (X.sum() + 1e-12)), 4)


def mix_profile(path, ffmpeg="ffmpeg", seconds=150):
    """A producer's quick read of a mix, comparable between any two songs:
    bass/highs share, stereo width, loudness (LUFS), punch (drum crest: peak vs body of each beat, dB)
    and movement (how much the level changes between sections, dB)."""
    st = _decode_stereo(path, ffmpeg)[: 44100 * seconds]
    m, sd = st.mean(1), (st[:, 0] - st[:, 1]) / 2
    seg = m[44100 * 10:] if len(m) > 44100 * 40 else m
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / 44100)
    tot = X.sum() + 1e-12
    out = {"bass": float(X[(fr >= 20) & (fr < 120)].sum() / tot), "high": float(X[fr >= 4000].sum() / tot),
           "mid": float(X[(fr >= 300) & (fr < 3000)].sum() / (X[fr >= 120].sum() + 1e-12)),   # voice range, of the non-bass sound
           "width": float(np.sqrt(np.mean(sd ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9))}
    w = 44100 // 4                                   # quarter-second windows: peak vs RMS = how hard the hits stick out
    n = len(m) // w
    blk = m[: n * w].reshape(n, w)
    rms = np.sqrt((blk ** 2).mean(1)) + 1e-9
    loud = rms > np.percentile(rms, 30)
    out["punch_db"] = float(np.median(20 * np.log10(np.abs(blk).max(1)[loud] / rms[loud]))) if loud.any() else 0.0
    w8 = 44100 * 8
    if len(m) > w8 * 4:
        sec = np.array([np.sqrt(np.mean(m[i:i + w8] ** 2)) for i in range(0, len(m) - w8, w8)])
        sdb = 20 * np.log10(sec + 1e-9)
        out["movement_db"] = float(np.percentile(sdb, 90) - np.percentile(sdb, 25))
    try:
        err = subprocess.run([ffmpeg, "-hide_banner", "-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        out["lufs"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    except Exception:
        out["lufs"] = None
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}


def band_share(path, t0, t1, lo=300.0, hi=3000.0, ffmpeg="ffmpeg"):
    """Share of the sound between lo and hi Hz inside [t0, t1] s (e.g. how busy a verse is where a voice sits)."""
    st = _decode_stereo(path, ffmpeg)
    seg = st[int(t0 * 44100): int(t1 * 44100)].mean(1)
    if len(seg) < 44100:
        return None
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1 / 44100)
    return float(X[(fr >= lo) & (fr < hi)].sum() / (X[fr >= 120].sum() + 1e-12))   # of the NON-bass sound (808s don't count)


CURVE_BANDS = [160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000]


def spectral_curve(path, ffmpeg="ffmpeg", max_sec=180):
    """Tone curve in third-octave bands (160 Hz-10 kHz), dB relative to the curve's own average - the 'shape' of a mix,
    independent of loudness. Below 160 Hz is left to the bass/tone rules; above 10 kHz YouTube's codec cuts."""
    x = _decode(path, sr=22050, ffmpeg=ffmpeg, seconds=max_sec)
    if len(x) < 22050 * 5:
        return None
    L = 8192
    k = len(x) // L
    P = (np.abs(np.fft.rfft(x[:k * L].reshape(k, L) * np.hanning(L), axis=1)) ** 2).mean(0)
    fr = np.fft.rfftfreq(L, 1 / 22050)
    out = []
    for fc in CURVE_BANDS:
        m = (fr >= fc / 2 ** (1 / 6)) & (fr < fc * 2 ** (1 / 6))
        out.append(10 * np.log10(P[m].mean() + 1e-20))
    out = np.array(out)
    return [round(float(v), 2) for v in (out - out.mean())]


def tuning_cents(path, lo, hi, ffmpeg="ffmpeg", max_sec=120):
    """Overall tuning of the notes between lo..hi Hz, in cents off concert pitch (A=440), -50..+50.
    Circular average of the strongest spectral peaks, weighted by their level. None if too little pitched sound."""
    x = _decode(path, sr=22050, ffmpeg=ffmpeg, seconds=max_sec)
    L = 32768 if lo < 100 else 8192   # ~0.7 Hz resolution for bass
    k = len(x) // L
    if k < 4:
        return None
    F = np.abs(np.fft.rfft(x[:k * L].reshape(k, L) * np.hanning(L), axis=1))
    fr = np.fft.rfftfreq(L, 1 / 22050)
    band = np.where((fr >= lo) & (fr < hi))[0]
    angs, ws = [], []
    for row in F:
        seg = row[band]
        if seg.max() <= 0 or seg.max() < 12 * np.median(seg):   # only frames with a clear pitched note (not kicks/noise)
            continue
        for j in np.argsort(seg)[-3:]:
            i = band[j]
            if 0 < i < len(row) - 1 and row[i] >= row[i - 1] and row[i] >= row[i + 1]:
                a_, b_, c_ = np.log(row[i - 1] + 1e-12), np.log(row[i] + 1e-12), np.log(row[i + 1] + 1e-12)
                off = 0.5 * (a_ - c_) / (a_ - 2 * b_ + c_ + 1e-12)   # sub-bin peak position
                f = (i + off) * fr[1]
                if f <= 0:
                    continue
                cents = 1200 * np.log2(f / 440.0)
                angs.append(2 * np.pi * cents / 100.0)
                ws.append(row[i])
    if len(angs) < 8:
        return None
    angs, ws = np.array(angs), np.array(ws)
    z = (ws * np.exp(1j * angs)).sum() / ws.sum()
    if abs(z) < 0.25:   # peaks disagree -> no clear tuning to read
        return None
    return round(float(np.angle(z) / (2 * np.pi) * 100.0), 1)


def find_song_span(path, song_sec, ffmpeg="ffmpeg"):
    """Where is the SONG inside a music video? Skits, spoken intros, outro scenes and mid-video breaks have little
    bass/kick energy. The official song length says HOW MUCH is extra: remove the lead-in and tail first, then only
    the longest non-music stretches until the length matches - the song's own quiet breakdowns stay.
    Returns [(start, end), ...] in order, or None if the video can't be read that way."""
    sr = 11025
    x = _decode(path, sr=sr, ffmpeg=ffmpeg)
    hop = sr // 2                                   # 0.5 s frames
    n = len(x) // hop
    vid = n * 0.5
    if n < 40 or song_sec < 30 or vid < song_sec + 4:
        return None
    F = np.abs(np.fft.rfft(x[:n * hop].reshape(n, hop) * np.hanning(hop), axis=1)) ** 2
    fr = np.fft.rfftfreq(hop, 1 / sr)
    low = 10 * np.log10(F[:, (fr >= 40) & (fr < 160)].sum(1) + 1e-12)
    tot = 10 * np.log10(F.sum(1) + 1e-12)
    # a song's bass comes and goes between kicks: judge each moment by the strongest bass within 2 s around it
    w_ = 2
    lowm = np.array([low[max(0, t - w_):t + w_ + 1].max() for t in range(n)])
    ratio = np.array([(low - tot)[max(0, t - w_):t + w_ + 1].max() for t in range(n)])
    music = (lowm > np.percentile(lowm, 75) - 14) & (ratio > -22)
    gaps, i = [], 0                                  # non-music stretches of 2 s or more
    while i < n:
        if not music[i]:
            j = i
            while j < n and not music[j]:
                j += 1
            if (j - i) * 0.5 >= 2.0 or i == 0 or j == n:
                gaps.append([i * 0.5, j * 0.5])
            i = j
        else:
            i += 1
    excess = vid - song_sec
    cut = []
    for g in gaps:                                   # 1) the lead-in and the tail
        if (g[0] == 0.0 or g[1] >= vid - 0.5) and (g[1] - g[0]) <= excess + 5:
            cut.append(g)
    left = excess - sum(b - a for a, b in cut)
    for g in sorted([g for g in gaps if g not in cut], key=lambda g: -(g[1] - g[0])):   # 2) longest breaks first
        d = g[1] - g[0]
        if left < 3:
            break
        if 4.0 <= d <= left + 4:
            cut.append(g)
            left -= d
    keep, pos = [], 0.0
    for a, b in sorted(cut):
        if a - pos >= 1.0:
            keep.append((pos, a))
        pos = b
    if vid - pos >= 1.0:
        keep.append((pos, vid))
    total = sum(b - a for a, b in keep)
    if abs(total - song_sec) <= 8:
        return keep
    # extras that still have music under them (a scene with background music): take the best song-length window
    win = int(song_sec / 0.5)
    c = np.concatenate([[0], np.cumsum(music.astype(int))])
    best = int(np.argmax(c[win:] - c[:-win])) if n > win else 0
    return [(best * 0.5, best * 0.5 + song_sec)]


def lock_of(drums_path, vocals_path, ffmpeg="ffmpeg"):
    """Vocal/drum lock + drum steadiness of any two stems (used on the ORIGINAL song as the yardstick)."""
    d_o = _onset(_decode(drums_path, ffmpeg=ffmpeg, seconds=200))
    return _lock(d_o, _onset(_decode(vocals_path, ffmpeg=ffmpeg, seconds=200))), _tempo(d_o)[1]


def _chroma(path, ffmpeg, sr=11025, hop_sec=0.5, max_sec=240):
    x = _decode(path, sr=sr, ffmpeg=ffmpeg, seconds=max_sec)
    L = int(sr * hop_sec)
    k = len(x) // L
    if k < 20:
        return None
    F = np.abs(np.fft.rfft(x[:k * L].reshape(k, L) * np.hanning(L), axis=1)) ** 2
    fr = np.fft.rfftfreq(L, 1 / sr)
    m = (fr >= 80) & (fr <= 2000)
    pc = np.round(12 * np.log2(fr[m] / 440.0)).astype(int) % 12
    C = np.zeros((k, 12))
    for i in range(12):
        C[:, i] = F[:, m][:, pc == i].sum(1)
    e = C.sum(1)
    C = C / (np.linalg.norm(C, axis=1, keepdims=True) + 1e-12)
    return C, e


def harmony_match(orig_path, new_path, ffmpeg="ffmpeg"):
    """Do the NEW instruments still play the original chords/melody? Pitch-class match, moment by moment,
    against the same comparison shifted in time (= chance). Returns (match, chance) or None."""
    a, b = _chroma(orig_path, ffmpeg), _chroma(new_path, ffmpeg)
    if a is None or b is None:
        return None
    (A, ea), (B, eb) = a, b
    n = min(len(A), len(B))
    A, B, ea, eb = A[:n], B[:n], ea[:n], eb[:n]
    ok = (ea > np.percentile(ea, 20)) & (eb > np.percentile(eb, 20))
    if ok.sum() < 10:
        return None
    match = float((A * B).sum(1)[ok].mean())
    chance = float(np.mean([(A * np.roll(B, s, axis=0)).sum(1)[ok].mean() for s in (14, 26, 46, 66) if s < n]))
    return round(match, 3), round(chance, 3)


def _mono22(path, ffmpeg, max_sec=240):
    raw = subprocess.run([ffmpeg, "-v", "error", "-t", str(max_sec), "-i", path, "-ac", "1", "-ar", "22050", "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def vocal_presence(vocal_path, backing_paths, gain_db=0.0, ffmpeg="ffmpeg"):
    """How clearly a vocal sits over its backing, in the voice range (300 Hz-4 kHz), only where the vocal is singing.
    over_db: median vocal-over-backing level; masked: share of sung moments where the backing is louder.
    Calibrated on real releases: pro mixes measure about +2 to +11 dB, covered 11-40% of the time."""
    v = _mono22(vocal_path, ffmpeg)
    b = None
    for bp in backing_paths:
        x = _mono22(bp, ffmpeg)
        if b is None:
            b = x.copy()
        else:
            n_ = min(len(b), len(x)); b = b[:n_] + x[:n_]
    n = min(len(v), len(b) if b is not None else 0)
    L = int(22050 * 0.25)
    k = n // L
    if k < 20:
        return None
    fr = np.fft.rfftfreq(L, 1 / 22050)
    band = (fr >= 300) & (fr < 4000)
    win = np.hanning(L)
    def E(x):
        return (np.abs(np.fft.rfft(x[:k * L].reshape(k, L) * win, axis=1)) ** 2)[:, band].sum(1)
    Ev, Eb = E(v) * 10 ** (gain_db / 10), E(b)
    dv = 10 * np.log10(Ev + 1e-12)
    act = dv > np.percentile(dv, 95) - 20
    if act.sum() < 8:
        return None
    r = 10 * np.log10((Ev[act] + 1e-12) / (Eb[act] + 1e-12))
    return {"over_db": round(float(np.median(r)), 1), "masked": round(float((r < 0).mean()), 2), "sung": round(float(act.mean()), 2)}


def measure_master(path, ffmpeg="ffmpeg"):
    """Loudness, clicks and phase of a mix before its final encode."""
    out = {}
    try:
        err = subprocess.run([ffmpeg, "-hide_banner", "-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        out["lufs"] = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    except Exception:
        out["lufs"] = None
    try:
        st = _decode_stereo(path, ffmpeg)
        ev = find_clicks(st)
        out["clicks"], out["click_times"] = len(ev), ev
        out["phase"] = stereo_phase(st)
    except Exception:
        out.update(clicks=0, click_times=[], phase=1.0)
    return out


def _verdicts(r):
    out = []  # (level, text) level: PASS / WARN / INFO
    if r.get("error"):
        return [("WARN", r["error"])]
    out.append(("PASS", f"320 kbps MP3, {r['duration']:.0f} s") if r["kbps"] >= 310 else ("WARN", f"bitrate is {r['kbps']} kbps, not 320"))
    if r.get("lufs") is not None:
        lo_ = float(r.get("level_lo") or -13.5)
        if lo_ <= r["lufs"] <= -8.5:
            out.append(("PASS", f"loudness {r['lufs']:.1f} LUFS (club/streaming level)"))
        else:
            out.append(("WARN", f"loudness {r['lufs']:.1f} LUFS ({'too quiet' if r['lufs'] < lo_ else 'too loud/squashed'})"))
    if r.get("true_peak") is not None:
        out.append(("PASS", f"no clipping (peak {r['true_peak']:.1f} dBTP)") if r["true_peak"] <= 0.0
                   else ("WARN", f"clipping risk: true peak {r['true_peak']:.1f} dBTP"))
    out.append(("PASS", "no silent gaps or dropouts") if r["dropouts"] == 0 else ("WARN", f"{r['dropouts']} near-silent gap(s) in the middle"))
    st = r["steadiness"]
    exp = re.search(r"_(\d{2,3})BPM_", r["name"])
    bpm_txt = ""   # a tempo guess without a target is often doubled/halved - don't print it
    if exp:
        e = int(exp.group(1))
        bpm_txt = f" at {e} BPM" if any(abs(r["bpm"] - e * k) / (e * k) < 0.06 for k in (0.5, 1, 2)) else ""
    if r.get("composed") and st >= 0.18:                                      # every hit is written on one tempo: a low number only says how much the pattern changes
        out.append(("PASS", f"groove on one tempo{bpm_txt} (pattern repeats {st:.2f})"))
    elif r.get("drums_stem"):
        out.append(("PASS" if st >= 0.40 else "INFO" if st >= 0.30 else "WARN",
                    f"groove {'steady' if st >= 0.40 else 'a bit loose' if st >= 0.30 else 'unsteady'}{bpm_txt} (steadiness {st:.2f})"))
    else:   # finished mix without stems: vocals/melody blur the pulse, so only flag clear problems
        out.append(("PASS" if st >= 0.25 else "INFO" if st >= 0.12 else "WARN",
                    f"groove {'steady' if st >= 0.25 else 'hard to read on the full mix' if st >= 0.12 else 'unsteady'}{bpm_txt} (steadiness {st:.2f})"))
    if r.get("vocal_lock") is not None:
        lk = r["vocal_lock"]
        out.append(("PASS" if lk >= 0.028 else "INFO" if lk >= 0.015 else "WARN",
                    f"beat vs vocals: {'tight' if lk >= 0.028 else 'OK' if lk >= 0.015 else 'loose, the rap may drift off the beat'} (lock {lk:.3f})"))
    if r.get("hooks"):
        h1, h2 = r["hooks"]
        ok = h1 >= 30 and h2 - h1 >= 40 and h2 <= r["duration"] - 10
        if r.get("follow_hooks"):   # 22 Dec (MooNxShaDoOW): 'follow it closely' keeps the linked song's own hook places
            out.append(("PASS", f"hooks at {h1}s and {h2}s - where the linked song has them (Follow it closely)"))
        elif (r.get("form_plan") or {}).get("kind") == "club":                # the same rule, in its own words
            out.append(("PASS" if ok else "WARN", f"drops at {h1}s and {h2}s, club form"))
        elif (r.get("form_plan") or {}).get("kind") == "hook first":          # version 49: hook 1 before 0:30 is what was meant (genre_ways.py)
            ok = __import__("genre_ways").hooks_ok(r, h1, h2) and h2 <= r["duration"] - 10
            out.append(("PASS" if ok else "WARN", f"hooks at {h1}s and {h2}s, " + ("the hook first, on purpose" if ok else "not what a song that starts with its hook needs (hook 1 before 0:30, hook 2 40s later)")))
        else:
            out.append(("PASS" if ok else "WARN", f"hooks at {h1}s and {h2}s {'follow the 30s / +40s rule' if ok else 'break the 30s / +40s rule'}"))
        for i, (h, (start, rise)) in enumerate(zip((h1, h2), r.get("hook_starts") or []), 1):
            if rise > 0.12 and abs(start - h) > 3 and not r.get("composed"):   # (a composed beat's marker IS the section)
                out.append(("WARN", f"hook {i} is marked at {h}s but the section really starts at ~{start:.0f}s - a singer coming in at {h}s would be late"))
            elif rise > 0.12:
                out.append(("PASS", f"hook {i} lands on a section start ({h}s)"))
    out.append(("PASS", "ends smoothly") if r["fade_db"] >= 6 else ("INFO", "ending is abrupt (no fade)"))
    if r.get("clicks"):
        out.append(("WARN", f"{r['clicks']} click(s)/pop(s) at {', '.join(mmss(t) for t in r['click_times'][:5])}"))
    elif r.get("clicks") == 0:
        out.append(("PASS", "no clicks or pops"))
    if r.get("phase") is not None and r["phase"] < 0.15:
        out.append(("WARN", f"phasey stereo (correlation {r['phase']:.2f}) - parts can vanish on phones / mono speakers"))
    if r.get("hook_lift_db") is not None:
        lift = r["hook_lift_db"]
        out.append(("PASS" if lift >= 1.5 else "INFO", f"hooks lift {lift:+.1f} dB over the verses" + ("" if lift >= 1.5 else " - they barely stand out")))
    b, hi, w = r["bass_share"], r["high_share"], r["width"]
    ref_b = float(r.get("ref_bass") or 0.0)      # the linked song's low end: heavy like the original is the goal, not mud
    judge = sys.modules.get("critic")                                          # (the same limit as the critic's, when it is here)
    mud = max(judge.low_of(r.get("genre") or (r.get("dna") or {}).get("genre")) if judge else 0.85, ref_b + 0.02)
    if b > mud or (b > 0.75 and hi < 0.004 and ref_b < 0.85):   # calibrated on MooNxShaDoOW's "good" beats (73-93% bass)
        out.append(("WARN", f"muddy: too much low end ({b * 100:.0f}% of the energy under 120 Hz, dull top)"))
    elif ref_b >= 0.85 and b > 0.85:
        out.append(("PASS", f"heavy low end like the reference song ({b * 100:.0f}% vs {ref_b * 100:.0f}% under 120 Hz)"))
    elif b < 0.10:
        out.append(("WARN", f"thin: weak low end (only {b * 100:.0f}% under 120 Hz)"))
    elif hi < 0.01:
        out.append(("INFO", "dull top end (very little above 4 kHz)"))
    else:
        out.append(("PASS", "tone balance OK"))
    if w < 0.25:
        out.append(("INFO", f"narrow stereo image (width {w:.2f}; wide mixes are 0.4+)"))
    return out


def format_report(r):
    v = _verdicts(r)
    overall = "WARN" if any(l == "WARN" for l, _ in v) else "PASS"
    lines = [f"CHECK {overall}: {r['name']}"] + [f"  [{l}] {t}" for l, t in v]
    return "\n".join(lines)


def short_line(r):
    v = _verdicts(r)
    warns = [t for l, t in v if l == "WARN"]
    return "check: PASS" if not warns else "check: WARN - " + "; ".join(warns)


def take_score(r):
    """Higher is better: steady groove, tight lock to the vocals (remixes), no warnings."""
    if r.get("error"):
        return -99.0
    s = r.get("steadiness", 0.0)
    if r.get("vocal_lock") is not None:
        s += 8.0 * r["vocal_lock"]
    s -= 0.15 * sum(1 for l, _ in _verdicts(r) if l == "WARN")
    b = r.get("bass_share", 0.3)
    s -= 0.6 * max(0.0, b - 0.85) + 0.6 * max(0.0, 0.15 - b)   # heavy low end is his taste; penalise only extremes
    s += 0.1 * min(r.get("width", 0.0), 0.6)                    # slight bonus for a real stereo image
    return float(s)
