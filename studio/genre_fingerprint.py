"""The Researcher's ears for a song's GENRE (MooNxShaDoOW 16 Dec: "make the Researcher do what you did").

The listening model judges the overall colour of a song - a dark, muffled trap beat sounded 'lo-fi' to it. This
measures the parts that define a genre (genre_dna.py), on the song's separated drums, bass and melody:
  - tempo (from the drums), hi-hat hits per bar and how many of them are fast ROLLS (triplets / 32nds = trap/drill)
  - 3+3+2 hat spacing (UK drill), where the snare repeats (every bar = half-time trap/drill; every half bar = 2 and 4)
  - how deep the bass sits (an 808 sub below 60 Hz vs a round bass guitar), how dark/filtered the melody is (lo-fi)
and scores each genre's DNA. Returns the best genre, how sure it is, and the evidence in plain words.
"""
import numpy as np
import soundfile as sf

SR = 44100


def _mono(path, seconds=150.0, start=15.0):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    if sr != SR:
        n = int(round(len(x) * SR / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    a = int(min(start, max(0.0, len(x) / SR - 30)) * SR)
    return x[a:a + int(seconds * SR)]


def _onsets(x, lo, hi, hop=128, n=1024):
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop]
    F = np.abs(np.fft.rfft(fr * np.hanning(n), axis=1))
    ff = np.fft.rfftfreq(n, 1 / SR)
    e = F[:, (ff >= lo) & (ff < hi)].sum(1)
    return np.maximum(0, np.diff(np.log(e + 1e-4), prepend=0)), hop / SR


def _ac_at(o, lag_frames):
    o = o - o.mean()
    L = len(o) - int(lag_frames) - 1
    if L < 100:
        return 0.0
    return float(np.dot(o[:L], o[int(lag_frames):int(lag_frames) + L]) / (np.dot(o, o) + 1e-9))


def _measure(drums, bass, melody):
    """Tempo-free measurements (done once): drum onset curve, hat hit times, snare curve, bass depth, melody tone."""
    d, b, m = _mono(drums), _mono(bass), _mono(melody)
    ao, hs = _onsets(d, 30, 16000)
    seg = ao[:8000] - ao[:8000].mean()
    ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
    lags = np.arange(len(ac))
    bpm_ = 60 / (np.maximum(lags, 1) * hs)
    sel = (bpm_ > 60) & (bpm_ < 200)
    tempo = float(bpm_[sel][np.argmax(ac[sel])])
    while tempo > 170:
        tempo /= 2
    ho, _ = _onsets(d, 7000, 15000)
    thr = ho.mean() + 2 * ho.std()
    pk = np.where((ho[1:-1] > thr) & (ho[1:-1] >= ho[:-2]) & (ho[1:-1] >= ho[2:]))[0] * hs
    so, _ = _onsets(d, 1500, 5000)
    B = np.abs(np.fft.rfft(b)) ** 2
    fb = np.fft.rfftfreq(len(b), 1 / SR)
    M = np.abs(np.fft.rfft(m)) ** 2
    fm = np.fft.rfftfreq(len(m), 1 / SR)
    cm = np.cumsum(M) / (M.sum() + 1e-12)
    return {"tempo0": tempo, "pk": pk, "dur": len(d) / SR, "so": so, "hs": hs,
            "sub_share": round(float(B[fb < 60].sum() / (B[fb < 250].sum() + 1e-12)), 2),
            "melody_rolloff": int(fm[min(len(fm) - 1, np.searchsorted(cm, 0.95))])}


def _at_tempo(r, tempo):
    """The rhythm features once a tempo is assumed (bar = 4 beats)."""
    bar, hs, pk = 240.0 / tempo, r["hs"], r["pk"]
    ioi = np.diff(pk) if len(pk) > 2 else np.array([1.0])
    s16 = bar / 16
    return {
        "tempo": round(tempo, 1),
        "hats_per_bar": round(len(pk) / (r["dur"] / bar), 1),
        "roll_share": round(float((ioi < bar / 24).mean()), 2),                       # triplet-16th / 32nd hits
        # UK drill 3+3+2: gaps of 3 sixteenths AND the 2-sixteenth gap that closes each group (even 8ths read at
        # a 3:2 tempo look like '3 apart' everywhere, without the 2s)
        "tresillo_share": round(float((np.abs(ioi - 3 * s16) < 0.4 * s16).mean())
                                if (np.abs(ioi - 2 * s16) < 0.4 * s16).mean() >= 0.35 * (np.abs(ioi - 3 * s16) < 0.4 * s16).mean()
                                else 0.0, 2),
        "halftime": round(_ac_at(r["so"], bar / hs) - _ac_at(r["so"], bar / 2 / hs), 2),
        "sub_share": r["sub_share"], "melody_rolloff": r["melody_rolloff"],
    }


def _candidates(t0):
    """The measured tempo and the readings a beat tracker usually confuses it with (double/half, 3:2)."""
    out = []
    for k in (1.0, 2.0, 0.5, 1.5, 2 / 3):
        t = t0 * k
        if 60 <= t <= 170 and all(abs(t - o) > 3 for o, _ in out):
            out.append((t, k == 1.0))
    return out


def features(drums, bass, melody, tempo_hint=None):
    r = _measure(drums, bass, melody)
    return _at_tempo(r, float(tempo_hint) if tempo_hint else r["tempo0"])


def score(f):
    t, r, tr, sub, mr, hpb = (f["tempo"], f["roll_share"], f["tresillo_share"], f["sub_share"],
                              f["melody_rolloff"], f["hats_per_bar"])
    drill_hats = tr >= 0.25
    s = {
        "trap": 2.0 * (r >= 0.15) + 1.5 * (sub >= 0.35) + 1.0 * (125 <= t <= 160 or 92 <= t <= 110)
                + 0.5 * (hpb >= 7) - 2.0 * drill_hats,
        "drill": 3.0 * drill_hats + 1.0 * (sub >= 0.35) + 0.5 * (r >= 0.1) + 1.0 * (135 <= t <= 150),
        "boom bap": 1.0 * (r < 0.08) + 1.5 * (sub < 0.3) + 1.5 * (85 <= t <= 100) + 0.5 * (hpb < 12),
        "lo-fi": 1.0 * (r < 0.08) + 1.5 * (sub < 0.3) + 1.5 * (65 <= t < 85) + 0.5 * (mr < 2000),
        "r&b": 1.0 * (60 <= t <= 80) + 1.0 * (r < 0.1) + 1.0 * (0.3 <= sub) + 0.5 * (hpb >= 10),
        "phonk": 1.0 * (sub >= 0.35) + 0.5 * (r >= 0.15) + 0.5 * (125 <= t <= 160),
    }
    return dict(sorted(s.items(), key=lambda kv: -kv[1]))


def detect(drums, bass, melody):
    """-> (genre or None, confidence 0-1, evidence text, features). Each genre gets the tempo reading that suits it
    best (a 70 BPM drill grid and a 140 BPM one are the same beat); the tracker's own reading gets a small bonus."""
    r = _measure(drums, bass, melody)
    best = {}
    for t, own in _candidates(r["tempo0"]):
        f = _at_tempo(r, t)
        for g, v in score(f).items():
            v += 0.5 * own
            if g not in best or v > best[g][0]:
                best[g] = (v, f)
    ranked = sorted(best.items(), key=lambda kv: -kv[1][0])
    (g1, (s1, f)), (g2, (s2, _)) = ranked[0], ranked[1]
    conf = max(0.0, min(1.0, (s1 - s2) / 2.0)) if s1 >= 3.5 else 0.0
    ev = (f"{f['tempo']:.0f} BPM; hats {f['hats_per_bar']}/bar with {int(f['roll_share'] * 100)}% fast rolls"
          f"{'; 3+3+2 hat spacing ' + str(int(f['tresillo_share'] * 100)) + '%' if f['tresillo_share'] >= 0.2 else ''}; "
          f"bass {int(f['sub_share'] * 100)}% below 60 Hz ({'808 sub' if f['sub_share'] >= 0.35 else 'round bass'}); "
          f"melody {'dark/filtered' if f['melody_rolloff'] < 2000 else 'open'} ({f['melody_rolloff']} Hz)")
    return (g1 if conf >= 0.25 else None), round(conf, 2), ev, f
