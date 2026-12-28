"""Mode 2B with the studio's own composer (MooNxShaDoOW 16 Dec: the AI backing of a vocal song remixed to trap didn't sound like trap).

The singer's real vocal stays untouched. Everything under it is PLAYED by the composer with real instruments, in the
new genre's DNA, on the SONG's own grid:
  - tempo: the song's (or half / double of it - whichever sits nearest the genre's range), bars from its drum stem
  - key and CHORDS: read bar by bar from the original backing (harmony + bass stems) - so it is still the same song
  - structure: from the vocal - where it sings, where the hook comes in (it gets fuller), where nobody sings
  - the composer's lead melodies play only where the singer doesn't (intros, gaps, outro)
Returns stems (drums / bass / harmony_all) for the remix mix, like the AI path did.
"""
import math
import re
import os
import random

import numpy as np
import soundfile as sf

import composer as C
import instruments as INS
import genre_dna as GD
import remix_producer as RP

SR = 44100


def _mono(path, sr_want=SR):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if sr != sr_want:
        n = int(round(len(x) * sr_want / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def _chroma(seg, lo, hi):
    """12 pitch-class energies of a segment between lo and hi Hz (averaged spectra; long windows for the bass,
    where semitones are only ~2 Hz apart)."""
    n = 32768 if hi <= 300 else 8192
    if len(seg) < n:
        seg = np.pad(seg, (0, n - len(seg)))
    frames = [seg[i:i + n] for i in range(0, len(seg) - n + 1, n // 2)][:24]
    F = np.mean([np.abs(np.fft.rfft(f * np.hanning(n))) for f in frames], axis=0)
    fr = np.fft.rfftfreq(n, 1 / SR)
    ch = np.zeros(12)
    m = (fr >= lo) & (fr <= hi)
    midi = 69 + 12 * np.log2(fr[m] / 440.0)
    np.add.at(ch, np.round(midi).astype(int) % 12, F[m] ** 2)
    return ch / (ch.sum() + 1e-12)


def song_chords(harm, bass, bar_times, tonic, minor):
    """The scale degree (0-6) of each bar: the diatonic triad that best matches the backing's pitch classes,
    the bass note counting double for the root. A chord holds unless another one clearly wins."""
    scale = C.SCALES["minor" if minor else "major"]
    out, prev = [], 0
    for a, b in bar_times:
        i0, i1 = int(a * SR), int(b * SR)
        ch = _chroma(harm[i0:i1], 110, 2000) if i1 - i0 > 2048 else np.zeros(12)
        cb = _chroma(bass[max(0, i0 - 8192):i1 + 8192], 30, 220) if i1 - i0 > 2048 else np.zeros(12)
        best, sc_best, sc_prev = prev, -1.0, 0.0
        for d in range(7):
            pcs = [(tonic + scale[(d + k) % 7]) % 12 for k in (0, 2, 4)]
            s_ = ch[pcs].sum() + 0.6 * ch[pcs[0]] + 1.2 * cb[pcs[0]] + 0.4 * cb[pcs[2]]
            if d == prev:
                sc_prev = s_
            if s_ > sc_best:
                best, sc_best = d, s_
        if sc_best < sc_prev * 1.12:   # not clearly better: the chord holds
            best = prev
        out.append(best)
        prev = best
    return out


def song_chord_spec(harm, bass, bar_times, tonic, minor):
    """Each bar's chord as (root pitch class, 'maj'|'min') - any of the 24 triads, not only the key's 7 (MooNxShaDoOW 18 Dec:
    the swap followed the original's chords barely above chance). Per bar: the normalised pitch classes of the
    backing and of the bass; the bass note counts strongly for the root; chords of the song's key get a small nudge;
    a chord holds unless another one clearly wins; a near-silent bar keeps the last chord."""
    scale = C.SCALES["minor" if minor else "major"]
    key_pcs = {(tonic + x) % 12 for x in scale}
    diat = set()
    for d in range(7):   # the key's own triads, with their quality
        r_, t_, f_ = [(tonic + scale[(d + k) % 7]) % 12 for k in (0, 2, 4)]
        diat.add((r_, "maj" if (t_ - r_) % 12 == 4 else "min"))
    cands = [(r, q) for r in range(12) for q in ("maj", "min")]
    out, prev = [], None
    for a, b in bar_times:
        i0, i1 = int(a * SR), int(b * SR)
        if i1 - i0 <= 2048:
            out.append(prev or ((tonic, "min") if minor else (tonic, "maj")))
            continue
        ch = _chroma(harm[i0:i1], 110, 2000)
        cb = _chroma(bass[max(0, i0 - 8192):i1 + 8192], 30, 220)
        e_ = float(ch.sum())
        if e_ < 1e-6:
            out.append(prev or ((tonic, "min") if minor else (tonic, "maj")))
            continue
        ch = ch / e_
        cb = cb / (float(cb.sum()) + 1e-9)
        scores = {}
        for r, q in cands:
            third = (r + (4 if q == "maj" else 3)) % 12
            fifth = (r + 7) % 12
            tones = {r, third, fifth}
            s_ = ch[r] * 1.3 + ch[third] * 1.1 + ch[fifth] * 0.8 - 0.35 * sum(ch[i] for i in range(12) if i not in tones)
            s_ += 0.9 * cb[r] + 0.25 * cb[fifth] - 0.2 * cb[third]
            if (r, q) in diat:
                s_ += 0.08
            elif third not in key_pcs or r not in key_pcs:
                s_ -= 0.04   # outside the key: allowed, but it has to be clearly there
            scores[(r, q)] = s_
        best = max(scores, key=scores.get)
        if prev is not None and scores[best] < scores[prev] + 0.06:
            best = prev   # not clearly better: the chord holds
        out.append(best)
        prev = best
    return out


def sound_lineup(harm, sr=SR):
    """The ORIGINAL's music, by how it SOUNDS - no instrument names (MooNxShaDoOW 18 Dec: the listening model 'heard' oud and
    fiddle in a boom bap song). Three ranges of the music stem (no vocals, drums or bass): how much sits there, whether
    it is HELD (pads, strings, organ) or STRUCK (piano, plucks, bells - sharp starts that fade), and how busy the
    starts are (an arpeggio). -> [{"job", "env": held|struck, "reg": low|mid|high, "share", "rate"}] strongest first."""
    x = np.asarray(harm, np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if len(x) < sr * 4:
        return []
    step = 2   # 22 kHz is plenty here
    x = x[::step]
    sr2 = sr // step
    n, hop = 2048, 512
    if len(x) > sr2 * 240:   # four minutes is enough to know the band
        x = x[: sr2 * 240]
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    fq = np.fft.rfftfreq(n, 1.0 / sr2)
    bands = {"low": (90, 300), "mid": (300, 1400), "high": (1400, 6000)}
    tot = float(mag[:, (fq >= 90) & (fq < 6000)].sum()) + 1e-9
    loud_ = mag.sum(axis=1)
    on_ = loud_ > np.percentile(loud_, 30)   # frames where the music plays (not the gaps)
    parts = []
    mm_ = mag[:, (fq >= 300) & (fq < 1400)]
    env_mid = mm_.sum(axis=1)
    flux_mid = np.maximum(0.0, np.diff(mm_, axis=0)).sum(axis=1)
    for reg, (lo, hi) in bands.items():
        m = mag[:, (fq >= lo) & (fq < hi)]
        share = float(m.sum()) / tot
        if share < 0.10:
            continue
        env = m.sum(axis=1)
        flux = np.maximum(0.0, np.diff(m, axis=0)).sum(axis=1)   # new energy arriving (attacks)
        if reg != "mid" and share < 0.35:   # moves in lockstep with the mid range: that instrument's own overtones/body
            try:
                if np.corrcoef(env, env_mid)[0, 1] > 0.75 and np.corrcoef(flux, flux_mid)[0, 1] > 0.8:
                    continue
            except Exception:
                pass
        att = float(flux[on_[1:]].mean() / (env[on_].mean() + 1e-9))   # attacks vs the level: struck sounds score high
        thr = np.percentile(flux, 85)
        peaks = int(((flux[1:-1] > thr) & (flux[1:-1] >= flux[:-2]) & (flux[1:-1] >= flux[2:])).sum())
        rate = peaks / (len(env) * hop / sr2)
        held = att < (0.10 if reg == "high" else 0.05)   # up high, real struck parts (plucks, bells) attack much harder
        if reg == "high":
            job = "arp" if (not held and rate > 2.2) else ("double" if held else "counter")
        elif reg == "mid":
            job = "chords"
        else:
            job = "pad"
        parts.append({"job": job, "env": "held" if held else "struck", "reg": reg, "share": round(share, 2),
                      "attack": round(att, 3), "rate": round(rate, 2)})
    return sorted(parts, key=lambda p_: -p_["share"])


def _bar_print(x, a, b, lo, hi, parts=4):
    """A bar's melodic fingerprint: the pitch classes of each of its beats (4 x 12), so the same sung line matches
    itself and a different line on the same chords does not."""
    seg = x[int(a * SR):int(b * SR)]
    if len(seg) < 2048:
        return np.zeros(12 * parts)
    out = []
    for k in range(parts):
        s_ = seg[k * len(seg) // parts:(k + 1) * len(seg) // parts]
        n = 4096
        s_ = np.pad(s_, (0, max(0, n - len(s_))))
        F = np.mean([np.abs(np.fft.rfft(s_[i:i + n] * np.hanning(n))) for i in range(0, len(s_) - n + 1, n // 2)], axis=0)
        fr = np.fft.rfftfreq(n, 1 / SR)
        m = (fr >= lo) & (fr <= hi)
        ch = np.zeros(12)
        np.add.at(ch, np.round(69 + 12 * np.log2(fr[m] / 440.0)).astype(int) % 12, F[m] ** 2)
        out.append(ch / (ch.sum() + 1e-12))
    v = np.concatenate(out)
    v = v - v.mean()
    return v / (np.linalg.norm(v) + 1e-12)


def repeated_hook(vox, harm, bar_times, sung):
    """MooNxShaDoOW 16 Dec: 'remix should respect the original song's hook and build around it'. The hook is the part of the
    song that COMES BACK - the same sung line over the same chords - not just the loudest part. Finds the 4- or 8-bar
    block that repeats most (bar fingerprints of the vocal + the music) and returns a per-bar hook mask, the
    occurrences (start bars) and the block length; (None, [], 0) when nothing clearly repeats."""
    n = len(bar_times)
    if n < 16:
        return None, [], 0
    V = np.array([np.concatenate([_bar_print(vox, a, b, 150, 1500), 0.6 * _bar_print(harm, a, b, 100, 2000)]) for a, b in bar_times])
    V = V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-12)
    Sm = V @ V.T
    best = None
    bar_len = float(np.median([b - a for a, b in bar_times]))
    for L in ((16, 8, 4) if bar_len < 2.1 else (8, 4)):   # fast tempos (short bars): a chorus is 16 of them
        for i in range(0, n - L + 1):
            if sum(sung[i:i + L]) < L * 0.75:
                continue
            occ, j = [i], 0
            cands = []
            for j in range(0, n - L + 1):
                if abs(j - i) < L:
                    continue
                sc = float(np.mean([Sm[i + k, j + k] for k in range(L)]))
                cands.append((sc, j))
            base = float(np.median([c for c, _ in cands])) if cands else 0.0
            for sc, j in sorted(cands, reverse=True):
                if sc < max(0.55, base + 0.25):
                    break
                if all(abs(j - o) >= L for o in occ):
                    occ.append(j)
            if len(occ) >= 2:
                strength = float(np.mean([np.mean([Sm[i + k, o + k] for k in range(L)]) for o in occ[1:]]))
                score = len(occ) * strength * {16: 1.3, 8: 1.15}.get(L, 1.0)
                if best is None or score > best[0]:
                    best = (score, sorted(occ), L, strength)
    if best is None:
        return None, [], 0
    _, occ, L, strength = best
    mask = np.zeros(n, bool)
    for o in occ:
        mask[o:o + L] = True
    return mask, occ, L


def song_melody(harm, bar_times, tonic, minor, loop_bars=(2, 4, 1)):
    """MooNxShaDoOW 16 Dec: Mode 2B = 'restyle the song, EXACT melody'. The song's own melodic loop, read from its music stem:
    the strongest pitch on every 16th step, then the MAJORITY note at each loop position across all repeats (one
    step is noisy, 30 repeats agree). Returns {"notes": [(step, midi, dur_steps)], "bars": loop length,
    "on": [bool per bar - the original plays melody there], "agree": how stable} or None when nothing clearly loops."""
    from collections import Counter
    if len(bar_times) < 8:
        return None
    n = 4096
    midis = np.arange(48, 85)
    f0 = 440 * 2 ** ((midis - 69) / 12)
    nb = len(bar_times)
    P, E = [], []
    for a, b in bar_times:
        st = (b - a) / 16
        for k in range(16):
            c = int((a + (k + 0.5) * st) * SR)
            seg = harm[max(0, c - n // 2):c + n // 2]
            if len(seg) < n:
                seg = np.pad(seg, (0, n - len(seg)))
            F = np.abs(np.fft.rfft(seg * np.hanning(n)))
            s = np.zeros(len(midis))
            for h in range(1, 5):
                s += F[np.clip(np.round(f0 * h / (SR / n)).astype(int), 0, len(F) - 1)] / h
            P.append(int(midis[np.argmax(s)]))
            E.append(float(s.max()))
    P, E = np.array(P), np.array(E)
    on = E > np.percentile(E, 35)
    pc = P % 12
    best = None
    for LB in loop_bars:
        L = 16 * LB
        cons = []
        for k in range(L):
            v = [pc[i] for i in range(k, len(pc), L) if on[i]]
            c = Counter(v).most_common(1)
            share = c[0][1] / max(1, len(v)) if c else 0.0
            cons.append((c[0][0] if c else -1, share))
        agree = []
        for c0 in range(0, len(pc) - L + 1, L):
            m = [pc[c0 + k] == cons[k][0] for k in range(L) if on[c0 + k] and cons[k][0] >= 0]
            if m:
                agree.append(np.mean(m))
        ag = float(np.median(agree)) if agree else 0.0
        if best is None or ag > best[0] + 0.05:
            best = (ag, LB, cons)
    ag, LB, cons = best
    if ag < 0.45:
        return None
    scale = [(tonic + s_) % 12 for s_ in C.SCALES["minor" if minor else "major"]]
    notes, k = [], 0
    L = 16 * LB
    while k < L:
        p_, sh_ = cons[k]
        if p_ < 0 or sh_ < 0.45:
            k += 1
            continue
        if p_ not in scale:   # a passing note the ear smeared: the nearest scale note
            p_ = min(scale, key=lambda q: min((p_ - q) % 12, (q - p_) % 12))
        j = k + 1
        while j < L and cons[j][0] == cons[k][0] and j - k < 4:
            j += 1
        notes.append((k, p_, j - k))
        k = j
    if len(notes) < 3:
        return None
    on_bar = [bool(np.mean(on[i * 16:(i + 1) * 16]) > 0.4) for i in range(nb)]
    return {"notes": notes, "bars": LB, "on": on_bar, "agree": round(ag, 2)}


def vocal_chops(vox, spans, n_max=6, semis=-4.0, length=0.2):
    """Memphis-style chops cut from the SONG's own vocal: the strongest syllable starts inside the given time spans
    (the chorus), each ~0.2 s, pitched DOWN (phonk's slowed-voice sound) and faded - played as percussion."""
    if vox is None or len(vox) < SR:
        return []
    hop = 512
    nfr = len(vox) // hop
    env = np.sqrt(np.mean(vox[:nfr * hop].reshape(nfr, hop) ** 2, axis=1))
    rise = np.maximum(0, np.diff(np.log(env + 1e-6), prepend=0))
    cands = []
    for a, b in spans or [(0, len(vox) / SR)]:
        i0, i1 = int(a * SR / hop), int(b * SR / hop)
        for i in range(max(1, i0), min(nfr - 1, i1)):
            if rise[i] > rise[i - 1] and rise[i] >= rise[i + 1] and env[i + 3 if i + 3 < nfr else i] > np.percentile(env, 70):
                cands.append((rise[i], i * hop))
    cands.sort(reverse=True)
    out, used = [], []
    ratio = 2 ** (semis / 12.0)
    L = int(length * SR)
    for _, s0 in cands:
        if any(abs(s0 - u) < L for u in used):
            continue
        seg = vox[s0:s0 + int(L * ratio) + 2]
        if len(seg) < 64:
            continue
        y = np.interp(np.arange(0, len(seg) - 1, ratio), np.arange(len(seg)), seg).astype(np.float32)[:L]   # slower = lower
        y *= np.minimum(1.0, np.arange(len(y)) / 64.0) * np.exp(-np.arange(len(y)) / (0.09 * SR))
        out.append(y / (np.abs(y).max() + 1e-9))
        used.append(s0)
        if len(out) >= n_max:
            break
    return out


def _tone(x):
    """(brightness, low weight) of a sound: spectral centroid in kHz and the share of energy under 150 Hz."""
    x = np.asarray(x, np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if len(x) < 1024:
        return 0.0, 0.0
    F = np.abs(np.fft.rfft(x[: SR * 60])) ** 2
    f = np.fft.rfftfreq(min(len(x), SR * 60), 1 / SR)
    tot = F.sum() + 1e-12
    return float((F * f).sum() / tot / 1000.0), float(F[f < 150].sum() / tot)


SIGNATURE_KITS = {"boom bap": ["break", "break_dusty"], "lo-fi": ["break_dusty", "break"], "g-funk": ["break", "classic"]}


def fit_variant(lib, genre, drums):
    """MooNxShaDoOW 16 Dec: 'let the team pick which fits the work'. For a remix the work is the SONG: of the genre's kits,
    the one whose kick + snare + hats sound closest to the song's own drums (brightness, low weight) - the new drums
    then sit in the same recording's world as the vocal. The 808 still comes from the genre's rotation."""
    base = dict(lib.next_variant(genre), genre=genre)
    try:
        pool = ((lib.signature().get("pools") or {}).get(lib._key(genre)) or {}).get("kit") or []
        sig_ = [k for k in SIGNATURE_KITS.get(genre, []) if k in pool and lib.drum("kick", k, SR) is not None]
        if sig_:   # the genre's own sound comes first (boom bap / lo-fi / g-funk ARE the sampled break)
            pool = sig_
        b0, l0 = _tone(drums)
        best = None
        for kit in pool:
            parts = [lib.drum(p, kit, SR) for p in ("kick", "snare", "hat_closed")]
            if any(p is None for p in parts):
                continue
            L = max(len(p) for p in parts)
            mix = np.zeros(L)
            for p, w in zip(parts, (1.0, 0.8, 0.5)):
                mix[:len(p)] += w * p
            b, l = _tone(mix)
            d = abs(b - b0) / max(0.5, b0) + 1.5 * abs(l - l0)
            if best is None or d < best[0]:
                best = (d, kit)
        if best:
            base["kit"] = best[1]
            base["label"] = f"kit '{best[1]}' (picked by the team: closest to the song's own drum sound) + 808 '{base.get('808')}'"
    except Exception:
        pass
    return base


def lyric_hook_mask(bars_abs, spans):
    """Per bar: inside one of the song's choruses from its synced lyrics ([(start s, end s)] in this audio's timeline).
    A bar counts when most of it is inside a chorus. None unless 2+ choruses land inside the song."""
    n = len(bars_abs) - 1
    if n <= 0 or not spans:
        return None
    mask = [False] * n
    hit = 0
    for a_, b_ in spans:
        got = False
        for i in range(n):
            lo, hi = bars_abs[i], bars_abs[i + 1]
            if min(hi, b_) - max(lo, a_) >= 0.5 * (hi - lo):
                mask[i] = got = True
        hit += got
    return mask if hit >= 2 else None


def song_sections(vox, bars_abs, sr=SR, harm=None, info=None, hooks_hint=None):
    """Per bar: hook / verse / gap; named runs like the composer's form (intro, verse1, hook1, ...). The hook is the
    song's OWN chorus - the block that repeats (repeated_hook) - and only when nothing clearly repeats, the part where
    the vocal gets louder. info (dict) receives how the hook was found."""
    entries, mask, db = RP.find_hooks(vox[:, None] if vox.ndim == 1 else vox, sr, bars_abs)
    rep_mask = None
    lyr_ = lyric_hook_mask(bars_abs, hooks_hint) if hooks_hint else None
    if lyr_ is not None:   # 19 Dec: the song's choruses from its synced lyrics - exact. The audio repeat search was fooled by
        mask = rep_mask = lyr_   # looped 90s beats (6 'hooks' in Electric Relaxation, a 43-bar verse in Shook Ones)
        if info is not None:
            info.update(how="lyrics", hooks=[(float(a_), float(b_)) for a_, b_ in hooks_hint])
    elif harm is not None:
        try:
            db_ = np.asarray(db) if len(db) else np.zeros(0)
            sung_ = db_ > (np.percentile(db_, 90) - 18) if len(db_) else db_
            bt_ = list(zip(bars_abs[:-1], bars_abs[1:]))
            rep_mask, occ_, L_ = repeated_hook(vox, harm, bt_, list(sung_))
            if rep_mask is not None:
                merged = []   # back-to-back repeats (a 4-bar line sung twice) are one hook
                for o in sorted(occ_):
                    if merged and o <= merged[-1][1]:
                        merged[-1][1] = max(merged[-1][1], o + L_)
                    else:
                        merged.append([o, o + L_])
                if len(merged) >= 2:
                    mask = rep_mask
                    if info is not None:
                        info.update(how="repeats", hooks=[(bars_abs[a], bars_abs[min(b, len(bars_abs) - 1)]) for a, b in merged])
                else:   # one 'chorus' is no chorus: the hooks come from the vocal's loudness instead
                    rep_mask = None
        except Exception:
            rep_mask = None
    if rep_mask is None and info is not None:
        info.update(how="loudness", hooks=[])
    n = len(bars_abs) - 1
    if n <= 0:
        return [], []
    db = np.asarray(db) if len(db) else np.full(n, -120.0)
    sung = db > (np.percentile(db, 90) - 18 if len(db) else 0)
    kinds = []
    first = next((i for i in range(n) if sung[i]), n)
    last = max((i for i in range(n) if sung[i]), default=-1)
    for i in range(n):
        if i < len(mask) and mask[i]:
            kinds.append("hook")
        elif sung[i]:
            kinds.append("verse")
        else:
            kinds.append("intro" if i < first else "outro" if i > last else "bridge")
    for i in range(1, n - 1):   # one stray bar takes its neighbours' part
        if kinds[i - 1] == kinds[i + 1] != kinds[i]:
            kinds[i] = kinds[i - 1]
    # sections move in 4-bar PHRASES like real songs (a loudness-only reading chopped it into 1-3 bar pieces):
    # each phrase takes the part most of its bars have - a hook wins with 2 of 4 bars
    for p0 in range(0, n, 4):
        if rep_mask is not None and any(kinds[i] == "hook" for i in range(p0, min(n, p0 + 4))):
            continue   # the song's own chorus keeps its exact bars
        blk = kinds[p0:p0 + 4]
        if not blk:
            continue
        k_ = "hook" if blk.count("hook") >= 2 else "verse" if blk.count("verse") + blk.count("hook") >= 2 else \
            max(set(blk), key=blk.count)
        if k_ in ("intro", "outro", "bridge") and any(x in ("verse", "hook") for x in blk):
            k_ = "verse"
        for i in range(p0, min(n, p0 + 4)):
            kinds[i] = k_
    if rep_mask is None:   # no repeating chorus (some rap songs): loudness 'hooks' stay hook-sized - 8 bars on, 8 off
        i = 0
        while i < n:
            j = i
            while j < n and kinds[j] == "hook":
                j += 1
            if j - i > 16:
                for k in range(j - i):
                    kinds[i + k] = "hook" if (k // 8) % 2 == 0 else "verse"
            i = max(j, i + 1)
    runs, cnt = [], {}
    i = 0
    while i < n:
        j = i
        while j < n and kinds[j] == kinds[i]:
            j += 1
        k = kinds[i]
        if k in ("verse", "hook"):
            cnt[k] = cnt.get(k, 0) + 1
            name = f"{k}{cnt[k]}"
        else:
            name = k
        runs.append((name, i, j - i))
        i = j
    return runs, [bool(s) for s in sung]


def chord_loop(chords, min_cover=0.25):
    """The progression a song keeps coming back to: the most repeated 4- or 8-bar chord loop (scale degrees, one per bar,
    phrase-aligned at any of its phases) -> (loop, bars per chord) or (None, 0) when no loop covers enough of the song.
    'Bars per chord' folds a loop that changes every 2 or 4 bars into its chords: [0,0,5,5] -> ([0, 5], 2)."""
    n = len(chords)
    best = None
    for L in (4, 8):
        if n < 2 * L:
            continue
        for ph in range(L):
            cnt = {}
            for i in range(ph, n - L + 1, L):
                g_ = tuple(chords[i:i + L])
                cnt[g_] = cnt.get(g_, 0) + 1
            if not cnt:
                continue
            g_, c_ = max(cnt.items(), key=lambda kv: (kv[1], -len(set(kv[0]))))
            cover = c_ * L / float(n)
            if c_ >= 2 and (best is None or cover > best[0] + 1e-9):
                best = (cover, list(g_))
    if best is None or best[0] < min_cover:
        return None, 0
    loop = best[1]
    if len(loop) == 8 and loop[:4] == loop[4:]:
        loop = loop[:4]
    per = 1
    while len(loop) >= 2 and len(loop) % 2 == 0 and all(loop[i] == loop[i + 1] for i in range(0, len(loop), 2)):
        loop, per = loop[::2], per * 2
    if len(set(loop)) == 1:   # one chord the whole loop: a vamp on it
        loop = loop[:1]
    k_ = next((i for i, d in enumerate(loop) if d == 0), 0)   # read from its home chord when the loop has one: the same
    return loop[k_:] + loop[:k_], per                          # chords, the phrase starts where the song feels 'home'


def song_layout(runs, min_bars=2):
    """The song's section order from song_sections' runs -> [(kind, song bars)] with kind intro / verse / hook / bridge /
    outro; pieces shorter than min_bars join the part before them, back-to-back pieces of one kind merge."""
    out = []
    for name, _b0, nb in runs:
        k_ = next((k for k in ("hook", "verse", "intro", "outro", "bridge") if str(name).startswith(k)), "verse")
        if out and (nb < min_bars or out[-1][0] == k_):
            out[-1] = (out[-1][0], out[-1][1] + nb)
        else:
            out.append((k_, int(nb)))
    for i, (k_, nb) in enumerate(out):   # an 'intro' / 'outro' in the middle of the song is a break
        if k_ in ("intro", "outro") and 0 < i < len(out) - 1:
            out[i] = ("bridge", nb)
    return out


def song_blueprint(orig, song_bpm, key_str):
    """'Follow it closely' for Beat like a song (MooNxShaDoOW 19 Dec): the linked song's CHORD LOOP and SECTION LAYOUT.
    Only which chord each bar sits on and where the song's parts begin and end are read - never its melody, never a
    note of it. orig: its stems {vocals, drums, bass, harmony_all}. -> {"song_bpm", "minor", "prog", "per", "layout"}
    (prog / layout left out when they can't be read reliably)."""
    sbpm = float(song_bpm)
    bar = 240.0 / sbpm
    drums = _mono(orig["drums"])
    beats, down = RP.beat_grid(drums, SR, sbpm, song_bpm=sbpm)
    bars_detected = beats[down::4]
    off = float(bars_detected[0] % bar) if len(bars_detected) else 0.0
    harm, bass = _mono(orig["harmony_all"]), _mono(orig["bass"])
    n = int((len(harm) / SR - off) // bar)
    tonic, minor = C.parse_key(key_str, random.Random(0), major_fix=True)
    out = {"song_bpm": sbpm, "minor": bool(minor)}
    if n < 8:
        return out
    bar_times = [(off + i * bar, off + (i + 1) * bar) for i in range(n)]
    prog, per = chord_loop(song_chords(harm, bass, bar_times, tonic, minor))
    if prog:
        out.update(prog=[int(d) for d in prog], per=int(per))
    try:
        vox = _mono(orig["vocals"])
        runs, _ = song_sections(vox, [a for a, _ in bar_times] + [bar_times[-1][1]], harm=harm)
        lay_ = song_layout(runs)
        if sum(1 for k_, _ in lay_ if k_ == "hook") >= 2:   # a layout without two clear hooks isn't one to follow
            out["layout"] = lay_
    except Exception:
        pass
    return out


def playing_style(harm_path, bpm, chord_mid=60):
    """HOW the linked song's main instrument is played (22 Dec, MooNxShaDoOW: "piano not similar"): how many times a bar it
    is struck, how short, how high and how bright - general playing habits only, never which notes or their rhythm pattern.
    -> {"style": pulse | stabs | held, "per_bar", "short" (0.35-1), "oct" (-12 / 0 / 12), "bright", "bpm"} or {}."""
    x = _mono(harm_path)
    if len(x) < SR * 20:
        return {}
    N, H = 2048, 512
    k = (len(x) - N) // H + 1
    fr = np.fft.rfftfreq(N, 1 / SR)
    band = (fr >= 200) & (fr <= 6000)
    win = np.hanning(N).astype(np.float32)
    flux, lev, prev = np.zeros(k), np.zeros(k), None
    low_, high_, spec = 0.0, 0.0, np.zeros(len(fr))
    for i in range(k):
        F = np.abs(np.fft.rfft(x[i * H:i * H + N] * win))
        spec += F ** 2
        m_ = np.log1p(30.0 * F[band] / N * 4)
        lev[i] = np.sqrt((F[band] ** 2).sum()) + 1e-9
        if prev is not None:
            flux[i] = np.maximum(m_ - prev, 0.0).sum()
        prev = m_
    dt = H / SR
    top = float(np.percentile(lev, 90))
    # an attack: a local peak of the flux, clearly above its surroundings and not tiny against the song's strong ones
    w = int(0.12 / dt)
    loc = np.convolve(flux, np.ones(4 * w + 1) / (4 * w + 1), mode="same")
    strong = float(np.percentile(flux, 98))
    att = [i for i in range(1, k - 1) if flux[i] >= flux[max(0, i - w):i + w + 1].max() and flux[i] > 1.5 * loc[i] + 0.15 * strong
           and lev[i:i + 8].max() > 1.25 * lev[max(0, i - 6):max(1, i - 1)].min()]   # the level really rises (a key let go is no attack)
    bar = 240.0 / float(bpm)
    cnt = {}
    for i in att:
        cnt[int(i * dt // bar)] = cnt.get(int(i * dt // bar), 0) + 1
    nb = int(k * dt // bar)
    act = [b for b in range(nb) if np.mean(lev[int(b * bar / dt):int((b + 1) * bar / dt)]) > 0.2 * top]
    if len(act) < 6:
        return {}
    per = float(np.median([cnt.get(b, 0) for b in act]))
    out = {"per_bar": per, "bpm": round(float(bpm), 2), "style": "pulse" if per >= 5.5 else "stabs" if per >= 2.5 else "held"}
    # how short: how far the sound has fallen just before the next attack (rings on: ~0-4 dB, cut short: 10+ dB)
    drops = []
    for a, b in zip(att, att[1:]):
        if 0.1 < (b - a) * dt < bar:
            pk = lev[a:min(b, a + w)].max()
            drops.append(20 * np.log10(pk / (lev[max(a, b - 4):max(a + 1, b - 1)].min() + 1e-9)))
    if drops:
        out["drop_db"] = round(min(40.0, float(np.median(drops))), 1)
        out["short"] = round(float(np.interp(out["drop_db"], (3.0, 6.0, 12.0), (1.0, 0.65, 0.42))), 2)
    # how high: the notes' own pitch (each candidate scored by its first harmonics), against where the studio plays chords
    fr2 = np.fft.rfftfreq(16384, 1 / SR)
    wn2 = np.hanning(16384)
    sal = np.zeros(128)
    for i in range(0, len(x) - 16384, SR):
        F = np.abs(np.fft.rfft(x[i:i + 16384] * wn2))
        for m in range(45, 97):
            f0 = 440.0 * 2 ** ((m - 69) / 12)
            pk = lambda f: F[max(0, int(f * 0.985 / fr2[1])):int(f * 1.015 / fr2[1]) + 2].max()
            sub = max(pk(f0 / 2), pk(f0 / 3)) if f0 > 110 else 0.0
            s_ = pk(f0) + 0.5 * pk(2 * f0) + 0.33 * pk(3 * f0)
            if pk(f0) > 1.0 * sub:                                            # (a harmonic of a lower note doesn't count)
                sal[m] += max(0.0, s_) ** 2
    if sal.sum() > 0:
        c_ = np.cumsum(sal) / sal.sum()
        mid = int(np.searchsorted(c_, 0.5))
        out["mid"] = mid
        out["oct"] = min((-12, 0, 12), key=lambda o: abs(chord_mid + o - mid))
    e_ = lambda a, b: float(spec[(fr >= a) & (fr < b)].sum()) + 1e-12
    out["bright_db"] = round(float(10 * np.log10(e_(2000, 8000) / e_(200, 2000))), 1)
    out["bright"] = bool(out["bright_db"] > -22.0)
    return out


def pick_tempo(song_bpm, genre):
    """The song's tempo, or half / double of it - whichever is nearest the genre's tempo range."""
    lo, hi = GD.dna(genre)["bpm"]
    best = None
    for k in (1.0, 2.0, 0.5):
        t = song_bpm * k
        d = 0 if lo <= t <= hi else min(abs(t - lo), abs(t - hi))
        if best is None or d < best[0] - 1e-6:
            best = (d, t)
    return best[1]


def _mmss(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


SECTION_DB = {"hook": 2.0, "verse": -1.5, "intro": -2.5, "outro": -2.5, "bridge": -0.5, "pre": 0.0}   # the backing per section


def _section_curve(S, off, n, sr):
    """A producer's level automation over the song's sections (MooNxShaDoOW 18 Dec: 'flat energy' - the song's own drums and
    bass sat at one level, so the hooks never lifted): hooks +2 dB, verses -1.5, intro/outro -2.5, 0.5 s ramps.
    -> gain per sample (n samples at sr). The singer's own vocal is never touched."""
    res = 100   # points per second, then smoothed and stretched to samples
    m = int(n / sr * res) + 2
    db = np.full(m, SECTION_DB["intro"], np.float32)
    for name, b0, nb in (getattr(S, "sections", None) or []):
        kind = next((k for k in ("hook", "verse", "intro", "outro", "bridge", "pre") if str(name).startswith(k)), "verse")
        a_ = int((off + b0 * S.bar_s) * res)
        b_ = int((off + (b0 + nb) * S.bar_s) * res)
        db[max(0, a_):max(0, min(m, b_))] = SECTION_DB[kind]
    k_ = res // 2
    db = np.convolve(np.pad(db, (k_, k_), mode="edge"), np.ones(k_ * 2 + 1) / (k_ * 2 + 1), mode="valid")[:m]
    g = 10 ** (db / 20.0)
    return np.interp(np.arange(n) / sr, np.arange(m) / res, g).astype(np.float32)


def as_loud_as(new, old, voice=None):
    """The gain that puts the new music where the song's own music was under its singer, and never under the voice itself:
    drums, bass and chords together carry more than one voice does (at most 11 dB up, 3 down)."""
    power = lambda parts: sum(float(np.mean(np.asarray(x, np.float64) ** 2)) for x in parts) + 1e-12
    return float(min(3.5, max(0.71, math.sqrt(max(power(old), power([voice]) if voice is not None else 0.0) / power(new)))))


def bass_up(out, genre):
    """The bass as loud as on the genre's records (their share under 120 Hz), at most 10 dB: a normal beat gets this from aim_at_refs, a remix went without."""
    want = float((C.ref_targets(genre) or {}).get("bass") or 0)
    gain = 1.0
    if want and float(np.abs(out["bass"]).max()) > 1e-5:
        for _ in range(14):
            if C._mix_read(out["drums"], out["bass"] * gain, out["melody"])["bass"] >= want - .03 or gain >= 3.1:
                break
            gain *= 1.09
    return gain


def build_backing(orig, song_bpm, key_str, dur, genre, samples_dir, lib, out_dir, ffmpeg="ffmpeg", seed=None, words="", swap=False,
                  orig_instruments=None, hooks_hint=None):
    """orig: the song's separated stems {vocals, drums, bass, harmony_all}. Returns (stems dict, description, Song).
    swap=True is Mode 2A: the song's ORIGINAL drums (and bass, unless a bass instrument is named) stay; the named
    instruments replay its chords + melody; genre = the song's own genre (its feel)."""
    g = C.genre_of(genre) or ("hip hop" if swap else "trap")
    rng = random.Random(seed)
    bpm = pick_tempo(float(song_bpm), g)
    bar = 240.0 / bpm
    drums = _mono(orig["drums"])
    beats, down = RP.beat_grid(drums, SR, bpm, song_bpm=float(song_bpm))   # on the song's own beats (19 Dec)
    bars_detected = beats[down::4]
    off = float(bars_detected[0] % bar) if len(bars_detected) else 0.0
    n_bars = int(math.ceil((dur - off) / bar))
    bar_times = [(off + i * bar, off + (i + 1) * bar) for i in range(n_bars)]
    tonic, minor = C.parse_key(key_str, rng, major_fix=True)
    harm, bass, vox = _mono(orig["harmony_all"]), _mono(orig["bass"]), _mono(orig["vocals"])
    chords = song_chords(harm, bass, bar_times, tonic, minor)
    try:
        chord_spec = song_chord_spec(harm, bass, bar_times, tonic, minor)
    except Exception:
        chord_spec = None
    try:
        sound_parts = sound_lineup(harm) if swap else []
    except Exception:
        sound_parts = []
    hk_info = {}
    runs, sung = song_sections(vox, [a for a, _ in bar_times] + [bar_times[-1][1]], harm=harm, info=hk_info, hooks_hint=hooks_hint)
    try:   # the song's OWN melody, played by the new genre's lead (Mode 2B keeps the exact melody)
        mel = song_melody(harm, bar_times, tonic, minor)
    except Exception:
        mel = None
    S = C.compose(g, bpm, key_str, seed=seed, words=words, available=INS.available(samples_dir, ffmpeg), freedom=0,
                  plan={"bpm": bpm, "key": key_str, "sections": runs, "chords": chords, "vocal": sung, "dur": n_bars * bar + 0.5,
                        "melody": mel, "prefer_words": bool(swap), "chord_spec": chord_spec, "sound_parts": sound_parts,
                        "orig_instruments": list(orig_instruments or []) if swap else []})
    S.song_hooks = [(round(float(a), 2), round(float(b), 2)) for a, b in hk_info.get("hooks") or []]   # the song's own chorus
    variant = fit_variant(lib, g, drums) if lib is not None else {}
    if g == "phonk":   # the chops come from the singer's own voice, from the chorus when we know it
        try:
            S.chops = vocal_chops(vox, hk_info.get("hooks") or [(a, b) for (a, b), s_ in zip(bar_times, sung) if s_][:16])
        except Exception:
            S.chops = []
    out = C.render(S, samples_dir, lib, variant, ffmpeg)
    if not swap:
        out["bass"] = out["bass"] * bass_up(out, g)
    pad = int(off * SR)
    L = int(dur * SR)
    level = 1.0 if swap else as_loud_as([out[k] for k in ("drums", "bass", "melody")], [drums, bass, harm], vox)
    os.makedirs(out_dir, exist_ok=True)
    stems = {}
    for k, key_ in (("drums", "drums"), ("bass", "bass"), ("melody", "harmony_all")):
        y = np.concatenate([np.zeros((pad, 2), np.float32), out[k]])[:L]
        if len(y) < L:
            y = np.concatenate([y, np.zeros((L - len(y), 2), np.float32)])
        p = os.path.join(out_dir, f"composed_{k}.wav")
        sf.write(p, y * level, SR, subtype="FLOAT")
        stems[key_] = p
    stems["other"] = stems["harmony_all"]
    if swap:   # 2A: the real groove - the song's own drums (and its bass unless a new bass was asked for)
        stems["drums"] = orig["drums"]
        # balance (MooNxShaDoOW 16 Dec: 'the piano was too low, the bass topped it'): the composer balanced the new
        # instruments against ITS drums, but the song's own drums + bass are louder - so the new instruments take
        # the level of the music they replace (+2 dB: they are the feature), the kept bass sits 2 dB lower
        def _rms(x):
            return float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)) + 1e-9)
        try:
            m_, _ = sf.read(stems["harmony_all"], dtype="float32", always_2d=True)
            target_ = max(_rms(harm) * 10 ** (2.0 / 20), _rms(bass) * 10 ** (-4.0 / 20))   # never buried under a trap 808
            gm_ = target_ / _rms(m_)
            sf.write(stems["harmony_all"], (m_ * gm_).astype(np.float32), SR, subtype="FLOAT")
        except Exception:
            pass
        if not re.search(r"(?i)\b(bass|808|sub)\b", words or ""):
            try:
                b_, sr_b = sf.read(orig["bass"], dtype="float32", always_2d=True)
                p_ = os.path.join(out_dir, "kept_bass.wav")
                sf.write(p_, (b_ * 10 ** (-2.0 / 20)).astype(np.float32), sr_b, subtype="FLOAT")
                stems["bass"] = p_
            except Exception:
                stems["bass"] = orig["bass"]
    try:   # the producer's level automation: hooks forward, verses back - on drums, bass and the new music alike
        for k_ in ("drums", "bass", "harmony_all"):
            y_, sr_ = sf.read(stems[k_], dtype="float32", always_2d=True)
            cv_ = _section_curve(S, off, len(y_), sr_)
            p_ = os.path.join(out_dir, f"auto_{k_}.wav")
            sf.write(p_, (y_ * cv_[:, None]).astype(np.float32), sr_, subtype="FLOAT")
            stems[k_] = p_
        stems["other"] = stems["harmony_all"]
        S.automation = dict(SECTION_DB)
    except Exception:
        S.automation = None
    degs = ["i", "ii", "iii", "iv", "v", "vi", "vii"] if minor else ["I", "ii", "iii", "IV", "V", "vi", "vii"]
    nm_ = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    seen_n = []
    for r_, q_ in (chord_spec or []):
        c_ = nm_[int(r_) % 12] + ("" if q_ == "maj" else "m")
        if not seen_n or seen_n[-1] != c_:
            seen_n.append(c_)
    seen = []
    for d in chords:
        if not seen or seen[-1] != d:
            seen.append(d)
    head_ = ((f"the song's own drums{'' if re.search(r'(?i)bass|808|sub', words or '') else ' + bass'} kept; the studio replayed its music "
              f"on {', '.join(dict.fromkeys(v for v in (S.inst.get('chords'), S.inst.get('lead')) if v))} ({bpm:.0f} BPM, {key_str}, ")
             if swap else f"the studio played {g} with real instruments on the song's own grid ({bpm:.0f} BPM, {key_str}, ")
    desc = (head_
            + (f"its chords {'-'.join(seen_n[:8])}{'...' if len(seen_n) > 8 else ''} (read bar by bar, any chord); " if seen_n else
               f"its chords {'-'.join(degs[d] for d in seen[:8])}{'...' if len(seen) > 8 else ''}; ")
            + (f"the song's own chorus kept - from its synced lyrics at {', '.join(_mmss(a) for a, _ in hk_info['hooks'])}); "
               if hk_info.get("how") == "lyrics" else
               f"the song's own chorus kept - it repeats at {', '.join(_mmss(a) for a, _ in hk_info['hooks'])}); "
               if hk_info.get("how") == "repeats" else
               f"{sum(1 for r in runs if r[0].startswith('hook'))} hook section(s) from where the vocal gets louder); ")
            + (f"the lead plays the song's own {mel['bars']}-bar melody loop ({len(mel['notes'])} notes, read from "
               f"{int(mel['agree'] * 100)}% agreeing repeats); " if mel else "the song's melody didn't loop clearly - the lead plays a new motif; ")
            + C.describe(S, out.get("used", {})))
    return stems, desc, S, variant
