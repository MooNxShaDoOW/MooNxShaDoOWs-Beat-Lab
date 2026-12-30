"""24 Dec, variety 29 (MooNxShaDoOW: "we still have some elements same in some genre they sound similar something missing ... pull more data and compare"):
every beat aims at the BALANCE of one real record of its genre instead of the same average each time.

Measured, 145 of his beats against the 94 real songs in logs/genre_library.json: within a genre the records differ 2-3 times as much as his beats did
(bass share .17 / .08, width .13 / .04, highs .021 / .007), and genres lay closer together than they do on record (tone 1.8 dB apart / 2.6).
Only four numbers and a tone curve are used - how much bass, how wide, how punchy, how bright - never a note, a rhythm or a sound of the song.

The records have a singer or rapper in the middle and there are only 8-10 of them per genre, so a beat goes part of the way: 65% that song, 35% the
genre's middle, and never outside where most of the genre's songs are."""
import json
import os
import random

import numpy as np

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", "genre_library.json")
BANDS = (160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000)
KEYS = ("bass", "width", "punch_db", "high")
SONG = 0.65
# what the studio's own master does to the tone, measured on 11 beats in 11 genres (nearly the same in all): a mix is compared with records as it WILL sound
# ... and since its bands arrive together (24 Dec, variety 32; before, there was a hole at 5 kHz)
MASTER32 = np.array([-1.2, -.7, -.7, -1.1, -1.1, -1.3, -1.5, -1.4, -1.2, -.6, .2, .7, 1.1, 1.6, 1.8, 1.7, 1.5, 1.4, .8])
MASTER = np.array([-2, -1, -1, -1, -1, -1, -1, -1, -1, -.5, .5, 1.5, 1, 0, 1.5, -4, .5, .5, 1])
_REFS = {}
#  Version 72: g-funk is written like the records of the nineties, but it sounds like g-funk made today. Those records were made with their time's means; next to modern
#  instrumentals ours was 3-4 dB too full at 250-500 Hz and 3-4 dB short at 2-4 kHz, with the melody parts 5 dB too loud. Five modern instrumentals, measured; numbers only.
MODERN = {"g-funk": [
    {"profile": {"bass": 0.4863, "width": 0.2202, "punch_db": 12.2822, "high": 0.049},
     "curve": [16.32, 12.66, 8.06, 5.31, 3.53, 1.45, 0.97, 1.24, 2.34, 2.01, 0.41, -0.65, -2.77, -3.74, -8.13, -9.33, -7.12, -8.89, -13.67]},
    {"profile": {"bass": 0.6919, "width": 0.2725, "punch_db": 11.4609, "high": 0.0222},
     "curve": [17.58, 14.81, 8.9, 7.77, 7.89, 5.19, 5.43, 2.31, 1.18, 1.19, -0.69, -3.2, -4.84, -6.96, -9.75, -10.66, -12.14, -11.67, -12.34]},
    {"profile": {"bass": 0.8315, "width": 0.1548, "punch_db": 9.7613, "high": 0.0164},
     "curve": [17.74, 12.24, 7.26, 5.99, 4.56, 3.77, 5.94, 2.12, 2.96, 0.6, -1.91, -2.84, -3.62, -6.19, -8.67, -8.98, -7.8, -8.35, -14.82]},
    {"profile": {"bass": 0.7611, "width": 0.1408, "punch_db": 9.9388, "high": 0.0157},
     "curve": [17.32, 13.38, 10.09, 6.94, 2.92, 1.28, 3.93, 2.19, 2.75, -0.97, -0.98, -0.45, -0.5, -3.86, -5.56, -8.49, -10.69, -13.64, -15.66]},
    {"profile": {"bass": 0.6152, "width": 0.1768, "punch_db": 10.8343, "high": 0.0105},
     "curve": [14.01, 12.56, 8.37, 10.32, 9.8, 7.74, 7.72, 1.44, 2.92, 4.6, 2.04, 1.15, -2.68, -7.7, -10.18, -11.7, -13.48, -16.32, -20.59]},
]}
#  the melody parts against the whole mix, dB, before the master (lowest, highest). Finished modern g-funk: -15.6 to -8.4, the middle one -11.8; ours was -7.7 to -5.5.
#  Finishing brings the melody back up by two to five dB (eight finished beats), so it is set that much lower here
MELODY = {"g-funk": (-16.5, -14.0)}
#  how loud each part is heard, seven finished modern g-funk instrumentals against ten beats of ours (K-weighted, against the whole beat): snare and clap 2.8 dB over it, ours 4.1; the
#  hats and the top 18.8 under it, ours 15.3; the whistle 16.8 under it, ours 19.0, with the melody parts as a whole alike. So: (the hit on 2 and 4, the hats, the parts beside the lead), dB
HEARD = {"g-funk": (-1.3, -2.5, -2.5)}


def heard(S):
    """(hit on 2 and 4, hats, the parts beside the lead) in dB for a beat that aims at the records of today, else zeros."""
    return HEARD.get(S.genre, (0.0, 0.0, 0.0)) if (getattr(S, "own_aim", None) or {}).get("modern") else (0.0, 0.0, 0.0)


def refs(genre):
    if genre not in _REFS:
        try:
            with open(LIB, encoding="utf-8") as fh:
                rows = (json.load(fh).get(genre) or {}).get("refs") or []
            _REFS[genre] = [r for r in rows if not r.get("skip") and not r.get("outlier") and r.get("curve")
                            and all(isinstance((r.get("profile") or {}).get(k), (int, float)) for k in KEYS)]
        except Exception:
            _REFS[genre] = []
    return _REFS[genre]


def style_refs(style):
    """The real songs of one style that can be believed (logs/style_library.json), read as whole records like the genres' (beat-only readings lose the middle with
    the singer: their bass share is 8-23 points high and pushed beats boomy, 18 Dec)."""
    import tuning
    v = min(tuning.now(), tuning.latest())
    if ("style", style, v) not in _REFS:
        try:
            import style_refs as SR
            rows = SR.songs(SR.as_known(SR.load(os.path.join(os.path.dirname(LIB), "style_library.json")), v), style)
            _REFS["style", style, v] = [r for r in rows if r.get("curve") and all(isinstance((r.get("profile") or {}).get(k), (int, float)) for k in KEYS)]
        except Exception:
            _REFS["style", style, v] = []
    return _REFS["style", style, v]


def pick(genre, seed, last=(), style="", old=False):
    """This beat's aim, or None when the genre has too few measured songs. last: the aims of the genre's last beats (not again so soon).
    style: aim at a record of the style itself (version 41; new jack swing is far brighter than r&b, pluggnb darker than plugg, and house: its genre is pop, and pop's records are 2-6 dB darker from 4 kHz up, less punchy and lighter
    below 120 Hz: a house beat brought there came out soft and muffled). With fewer than five songs of its own it stays with the genre."""
    R = style_refs(style) if style else []
    style = style if len(R) >= 5 else ""
    import tuning
    modern = not style and not old and genre in MODERN and tuning.now() >= 72   # (old: the genre's earlier sound, styles.OLD)
    R = R if style else MODERN[genre] if modern else refs(genre)
    if len(R) < 5:
        return None
    r = random.Random(f"{seed or 1}:aim")
    used = {(x or {}).get("song") for x in list(last or ())[:3] if ((x or {}).get("style") or "") == style and bool((x or {}).get("modern")) == modern}
    i = r.choice([k for k in range(len(R)) if k not in used])
    out = {"song": i, "of": len(R), **({"style": style} if style else {}), **({"modern": round(r.uniform(*MELODY[genre]), 1)} if modern else {})}
    for k in KEYS:
        v = [float(x["profile"][k]) for x in R]
        w = SONG * v[i] + (1 - SONG) * float(np.median(v))
        out[k] = round(float(np.clip(w, np.percentile(v, 12), np.percentile(v, 88))), 4)
    v = [float(x["profile"]["bass"]) for x in R]                              # a phonk beat aimed at the one record with half the low end of the others: thin (24 Dec)
    out["bass"] = round(float(np.clip(out["bass"], np.percentile(v, 22), np.percentile(v, 88))), 4)
    out["width"] = max(0.17, out["width"])                                    # (nearly mono was rightly marked narrow)
    c = np.array([x["curve"] for x in R], float)
    out["curve"] = [round(float(x), 2) for x in np.clip(SONG * c[i] + (1 - SONG) * np.median(c, 0), np.percentile(c, 12, axis=0), np.percentile(c, 88, axis=0))]
    return out


#  Version 55: the library's records have a singer, and a voice makes the low end look smaller than the beat under it has. Low-end share of the aims above (lowest, highest) and
#  of official instrumentals of the genre, measured the same way (the fifth from below, the fifth from above; 3 to 9 each). None were found for r&b, lo-fi and plugg: as before
BARE = {"trap": ((.55, .82), (.77, .91)), "drill": ((.46, .79), (.71, .83)), "rage": ((.76, .83), (.73, .81)), "phonk": ((.55, .81), (.59, .88)), "g-funk": ((.36, .62), (.54, .78)),
        "boom bap": ((.47, .66), (.49, .74)), "hip hop": ((.63, .87), (.61, .72)), "pop": ((.39, .65), (.72, .78))}
PART = .75                                                                    # how much of the way: few records each


def bare(genre, low):
    """The low end this beat aims at: its record's place among the genre's records, looked up among the instrumentals."""
    if genre not in BARE:
        return low
    (a, b), (c, d) = BARE[genre]
    there = c + (d - c) * min(1.0, max(0.0, (low - a) / (b - a)))
    return low + PART * (there - low)


def wide_back(S):
    """Version 57: the width the finished mix is brought back to, or 0. The compressors lift drums and bass, which stand in the middle, and one beat in five came out a third
    narrower than it was composed (0.12 where its record has 0.18). Never wider than its own record; a width or volumes set by hand stay as set."""
    R = getattr(S, "replay", None) or {}
    if int(R.get("variety") or 1) < 57 or getattr(S, "remix", False) or (getattr(S, "feel", None) or {}).get("width") or getattr(S, "mix_used", None) or (R.get("follow") or {}).get("like"):
        return 0.0
    return round(min(.3, float((getattr(S, "own_aim", None) or {}).get("width") or 0)), 3)


def wider(y, k, sr):
    """The melody parts' sides times k over 150 Hz; the middle, and so the sound on one speaker, stays as it is."""
    from scipy.signal import butter, sosfiltfilt
    side = (y[:, 0] - y[:, 1]) / 2
    more = sosfiltfilt(butter(2, 150, "hp", fs=sr, output="sos"), side).astype(np.float32) * (k - 1)
    return np.stack([y[:, 0] + more, y[:, 1] - more], 1).astype(np.float32)


# Version 58. The bass's body: 65-130 Hz against 30-65 Hz in finished music, dB (instrumentals where there are any, else the songs themselves: a voice isn't down there).
# (the lowest of the genre's real songs, their middle). Trap and plugg live from the deep end alone; a hip hop, r&b or g-funk bass is also heard above it.
BODY = {"trap": (-13.9, -9.5), "rage": (-5.5, -4.4), "r&b": (-2.9, -0.3), "deep house": (-6.2, -5.3), "drill": (-6.0, -3.2), "boom bap": (-3.5, 4.4),
        "lo-fi": (-2.7, -2.2), "tech house": (-2.9, -2.7), "g-funk": (-5.1, -0.7), "pop": (-4.1, -2.9), "plugg": (-14.5, -9.2), "afro house": (-5.6, -1.4),
        "phonk": (-10.4, -7.4), "hip hop": (-5.8, -4.0), "house": (-5.7, -2.2), "dance pop": (-2.0, -0.6)}


def body(S):
    """(under this the bass is thinner than any real one, where it is brought to), or None: an older beat, a remix, a beat like a song, an 808 of one's own or a clean one."""
    R = getattr(S, "replay", None) or {}
    if int(R.get("variety") or 1) < (60 if (R.get("follow") or {}).get("like") else 58) or getattr(S, "remix", False) or (getattr(S, "feel", None) or {}).get("drive") == "clean":
        return None
    low, mid = BODY.get((getattr(S, "design", None) or {}).get("style")) or BODY.get(S.genre) or (None, None)
    return None if low is None else (low, round(min((low + mid) / 2, low + 1.5), 2))


# Version 58. The bass's low end (30-130 Hz) against the kick's, dB, where the bass plays: finished songs split into their parts, 3 to 5 of each genre;
# where the middle ones are (6 dB at most: the splitter hears a long 808 kick as bass).
LOW = {"hip hop": (-2.1, 0.4), "pop": (-3.1, 2.8), "g-funk": (-2.5, 0.0), "trap": (3.0, 6.0), "house": (-3.5, -0.8), "r&b": (1.2, 1.9), "deep house": (-5.2,
        -0.7), "boom bap": (-5.2, -1.1), "tech house": (-3.9, -1.4), "drill": (-1.4, 1.7), "afro house": (-6.2, -4.3), "phonk": (2.5, 6.0), "dance pop":
        (-1.6, -0.8), "lo-fi": (-7.6, -3.9), "plugg": (3.0, 6.0), "rage": (2.0, 5.0)}


def low_balance(S):
    """Where this beat's bass stands beside its kick in the low end, dB: somewhere in the middle of its genre, a little different in every beat. None: an older beat or a remix."""
    R = getattr(S, "replay", None) or {}
    if int(R.get("variety") or 1) < (60 if (R.get("follow") or {}).get("like") else 58) or getattr(S, "remix", False):
        return None
    got = LOW.get((getattr(S, "design", None) or {}).get("style")) or LOW.get(S.genre)
    return round(random.Random(f"{getattr(S, 'seed', None) or 1}:low").uniform(*got), 1) if got else None


def apart(bass, kick, sr):
    """The bass's low end (30-130 Hz) against the kick's, dB, read where the bass plays."""
    n = 16384
    k = min(len(bass), len(kick)) // n
    if k < 4:
        return None
    w, fr = np.hanning(n).astype(np.float32), np.fft.rfftfreq(n, 1 / sr)
    on = (fr >= 30) & (fr < 130)
    b, d = (np.array([(np.abs(np.fft.rfft(x[i * n:(i + 1) * n].mean(1) * w)) ** 2)[on].sum() for i in range(k)]) for x in (bass, kick))
    plays = b > .05 * np.percentile(b, 90)
    return float(10 * np.log10((b[plays].sum() + 1e-9) / (d[plays].sum() + 1e-9))) if b.max() > 1e-6 else None


def body_db(x, sr):
    """65-130 Hz against 30-65 Hz, dB."""
    m = x.mean(1) if x.ndim > 1 else x
    n = 16384
    k = len(m) // n
    if k < 4:
        return None
    w, fr = np.hanning(n).astype(np.float32), np.fft.rfftfreq(n, 1 / sr)
    P = sum(np.abs(np.fft.rfft(m[i * n:(i + 1) * n] * w)) ** 2 for i in range(k))
    return float(10 * np.log10((P[(fr >= 65) & (fr < 130)].sum() + 1e-12) / (P[(fr >= 30) & (fr < 65)].sum() + 1e-12)))


def octave(y, sr):
    """(the bass's deepest notes, the same notes an octave up): the second follows the first in loudness and pitch, slides too, and starts where the bass's own octave
    does, so the two never cancel. Notes over about 65 Hz have their body already and stay out, so a line stays even."""
    from scipy.signal import butter, hilbert, resample_poly, sosfiltfilt
    q = max(1, sr // 900)
    m = resample_poly(y.mean(1) if y.ndim > 1 else y, 1, q)
    band = lambda a, b: hilbert(sosfiltfilt(butter(4, (a, b), "bp", fs=sr / q, output="sos"), m))
    deep, own = band(26, 65), band(65, 135)
    up = deep * deep / (np.abs(deep) + 1e-9)
    up = up * np.exp(1j * np.angle(np.sum(own * np.conj(up))))
    n = len(y)
    back = lambda x: np.pad(resample_poly(x, q, 1), (0, q))[:n].astype(np.float32)
    return back(deep.real), back(up.real)


def fuller(y, deep, up, k):
    """The bass with k of its octave; the deep end gives way by as much, so it gets no louder."""
    return (y + (k * up - (1 - np.sqrt(1 - k * k)) * deep)[:, None]).astype(np.float32)


def curve(x, sr):
    """The mix's tone in third octaves, dB around its own average (trackcheck.spectral_curve, on the sound in memory)."""
    m = x.mean(1) if x.ndim > 1 else x
    n = 16384 if sr > 30000 else 8192
    k = len(m) // n
    if k < 4:
        return None
    if k > 240:                                                               # enough of it, evenly spread
        idx = np.linspace(0, k - 1, 240).astype(int)
    else:
        idx = np.arange(k)
    w = np.hanning(n).astype(np.float32)
    P = np.mean([np.abs(np.fft.rfft(m[i * n:(i + 1) * n] * w)) ** 2 for i in idx], axis=0)
    fr = np.fft.rfftfreq(n, 1 / sr)
    out = np.array([10 * np.log10(P[(fr >= f / 2 ** (1 / 6)) & (fr < f * 2 ** (1 / 6))].mean() + 1e-20) for f in BANDS])
    return out - out.mean()


# how far each kind of part may be moved, dB: (down, up). The singer's place (500 Hz - 3 kHz) is never filled up, hats are never made louder than a little.
def _limits(kind, wide=False, warm=False, modern=False):
    """wide (variety 32, 24 Dec): our beats had 4-10 dB more at 160-400 Hz than the records they aim at - mud from the snare's body, the chords and the
    bass's overtones. Taking it out raised the energy in all six test beats, the mix stayed, and a voice gets the room. The bass gives least: those
    overtones are what a phone plays of it."""
    lo, hi = [], []
    for f in BANDS:
        if kind == "melody":
            lo.append(-6.5 if wide and f < 550 else -3.5)
            hi.append((4.5 if wide else 3.0) if f < 450 else 0.0 if f < 3500 else 2.5)
        elif kind == "bass":
            lo.append(-3.0 if 180 < f < 900 else 0.0)
            hi.append(0.0)
        else:
            lo.append((-7.0 if wide else -3.0) if f >= 3500 else (-7.0 if f >= 1900 else -4.0) if wide and (180 < f < 550 or f >= 1200) else 0.0)   # (pop's clap was 5-8 dB over the records at 2-4 kHz: harsh, and where a voice sits)
            hi.append((3.2 if wide else 1.5) if f >= 3500 else 0.0)
    if warm and kind == "melody":                                             # g-funk from version 41: the keys may fill the warm place just under the voice, a little
        hi = [2.0 if 450 < f < 850 else h for f, h in zip(BANDS, hi)]
    if modern and kind == "melody":                                           # version 72: the keys may give more of their cloud, and add none
        lo, hi = [-9.0 if 180 < f < 450 else v for f, v in zip(BANDS, lo)], [0.0 if f < 700 else h for f, h in zip(BANDS, hi)]   # (from 450 Hz up the whistle sings)
    elif modern and kind == "bass":                                           # ... what is missing under 220 Hz is the bass's to give
        hi = [3.0 if f < 220 else h for f, h in zip(BANDS, hi)]
    elif modern and kind == "drums":                                          # ... and the snare may have its snap
        lo, hi = [max(v, -3.0) if 1100 < f < 6000 else v for f, v in zip(BANDS, lo)], [1.0 if 1500 < f < 3500 else min(h, .5) for f, h in zip(BANDS, hi)]   # (+2.5 and +3.2: snare and hats came out louder than in any of the seven)
    return np.array(lo), np.array(hi)


#  What the master still adds to a house beat (version 41), over what MASTER32 expects: 12 finished house beats against their own aims came out 1-3 dB brighter at
#  3-6 kHz, each of them, where a hat ticks and a clap bites. Taken off the aim, so the instruments give it and the master puts it back.
HOUSE_ADDS = {3150: 1.4, 4000: 2.1, 5000: 2.6, 6300: 1.2}


#  Version 43: the same for a beat on a bass with strings, measured again once the master let the whole bass through (11 finished beats, bass guitar and upright). The
#  kick ducks the bass and its middle goes with it, 400 to 800 Hz came out 2 dB short and the top 1 dB bright. The 808 and the synth basses came out as MASTER32 says.
STRING_BASS = ("bass_guitar", "bass_pick", "upright_bass")
STRING_ADDS = {160: 1.0, 200: 0.8, 315: -1.0, 400: -2.1, 500: -2.2, 630: -2.0, 800: -1.4, 1000: -0.9, 1250: -0.5, 3150: 0.7, 4000: 1.0, 5000: 1.0, 6300: 1.3, 8000: 1.5, 10000: 2.0}


def target(own, bass=""):
    """The tone a beat's parts are brought to: its record's, less what the master adds to this style. bass: from version 43, this beat's bass."""
    return [v - (HOUSE_ADDS.get(f, 0.0) if "house" in (own.get("style") or "") else 0.0) - (STRING_ADDS.get(f, 0.0) if bass in STRING_BASS else 0.0)
            for f, v in zip(BANDS, own["curve"])]


def moves(mix, target, sr, wide=False, warm=False, modern=False):
    """{part: dB per band}: half of the way from this mix to the record, by gentle broad moves on the melody and on the top of the drums."""
    c = curve(mix, sr)
    if c is None:
        return {}
    # wide (variety 32): every beat has drums of its own now, so their top may be moved further to where the record has it
    d = (0.8 if wide else 0.6) * (np.asarray(target, float) - (c + (MASTER32 if wide else MASTER)))
    d = np.convolve(np.pad(d, 1, mode="edge"), (0.25, 0.5, 0.25), mode="valid")
    d = np.sign(d) * np.maximum(0.0, np.abs(d) - 0.4)
    out = {}
    for k in ("melody", "drums") + (("bass",) if wide else ()):
        lo, hi = _limits(k, wide, warm, modern)
        g = np.clip(d, lo, hi)
        g = np.convolve(np.pad(g, 1, mode="edge"), (0.2, 0.6, 0.2), mode="valid")
        if float(np.abs(g).max()) >= 0.6:
            out[k] = [round(float(x), 2) for x in g]
    return out


def settle(drums, bass, melody, target, sr, warm=False, modern=False):
    """Two looks (variety 32): the moves, then what they left. Returns ({part: dB per band}, drums, bass, melody)."""
    parts = {"drums": drums, "bass": bass, "melody": melody}
    if warm and not modern:                                                   # finished g-funk still came out 1.5 to 2.5 dB brighter at 3 to 5 kHz than the nine songs
        target = [v - (2.0 if 2900 < f < 5500 else 1.0 if 2400 < f < 6500 else 0.0) for f, v in zip(BANDS, target)]
    first = moves(drums + bass + melody, target, sr, True, warm, modern)
    now = {k: shape(x, first[k], sr) if k in first else x for k, x in parts.items()}
    more = moves(sum(now.values()), target, sr, True, warm, modern)
    out = {}
    for k in ("melody", "drums", "bass"):
        lo, hi = _limits(k, True, warm, modern)
        g = np.clip(np.array(first.get(k) or [0.0] * len(BANDS)) + np.array(more.get(k) or [0.0] * len(BANDS)), lo, hi)
        if float(np.abs(g).max()) >= 0.6:
            out[k] = [round(float(x), 2) for x in g]
            now[k] = shape(parts[k], out[k], sr)
        else:
            now[k] = parts[k]
    return out, now["drums"], now["bass"], now["melody"]


def seat_melody(drums, bass, melody, want):
    """The melody parts brought down to `want` dB against the whole mix (never up). Returns (melody, dB)."""
    n = min(len(drums), len(bass), len(melody))
    e = lambda x: float((x[:n].astype(np.float64) ** 2).mean()) + 1e-12
    rest, mel, part = e(drums[:n] + bass[:n]), e(melody), 10 ** (want / 10)
    db = min(0.0, 10 * float(np.log10(part / (1 - part) * rest / mel)))
    db = max(-15.0, db)                                                       # (a melody that starts out very loud has far to go: at -9 one beat in three stayed where it was)
    return (melody * 10 ** (db / 20)).astype(np.float32), round(db, 1)


MELODY_HEARD = {"g-funk": (-11.4, -10.6)}   # the melody parts in the finished mix as the ear weighs them, dB under the whole: (quieter than this is lifted, to here). Seven records: -7.3 to -11.4, middle -9.7


def melody_up(S, melody, others):
    """How much (dB, 0 to 4) the melody parts come up in the finished mix. seat_melody puts them in place, then the bass is filled up to its share: in one beat of nine they ended
    1 dB under the quietest record, and the whistle could hardly be heard. Whatever was turned down by hand stays down."""
    import composer as C
    if not heard(S)[0] or any(v not in (0.0, 1.0) for v in C.mix_gains(S).values()) or (getattr(S, "feel", None) or {}).get("voice") == "more":
        return 0.0
    n = min(len(melody), len(others))
    e = lambda x: sum(float((C._k_weight(x[:n, c]) ** 2).mean()) for c in (0, 1)) / 2 + 1e-12   # (each side by itself: in mono a wide melody hides 3 dB)
    mel, rest = e(melody), e(others)
    if mel < 1e-9 or rest < 1e-9:
        return 0.0
    least, to = MELODY_HEARD[S.genre]
    if 10 * np.log10(mel / (mel + rest)) >= least:
        return 0.0
    part = 10 ** (to / 10)
    return round(float(np.clip(10 * np.log10(part / (1 - part) * rest / mel), 0.0, 4.0)), 1)


def house_air(drums, rest, high, sr):
    """Version 48: (drums, dB). In house the hat between the kicks is half of the groove, so its top may not fall far under the record's: a soft hat and two
    cuts that met on one beat left .3 % above 4 kHz where the record has 1.9 (the other 25 beats: .7 to 3.6). Up to half of the record's, 5 dB at most.
    high: the record's share above 4 kHz. The master about doubles what is there (three beats: 1.6, 1.8 and 2.8 times)."""
    m = (drums + rest).mean(1)
    m = m[10 * sr:150 * sr] if len(m) > 40 * sr else m
    P = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
    fr = np.fft.rfftfreq(len(m), 1 / sr)
    now, want = 2 * float(P[fr >= 4000].sum() / (P[fr >= 20].sum() + 1e-20)), .5 * min(.04, float(high))
    if now >= want or now <= 1e-6:
        return drums, 0.0
    db = min(5.0, 10 * float(np.log10(want / now)))
    if db < .5:
        return drums, 0.0
    return shape(drums, [0.0 if f < 3500 else db * (.5 if f < 4500 else 1.0) for f in BANDS], sr), round(db, 1)


def top_aim(S):
    """Version 64: the least a finished beat has above 4 kHz: three quarters of its own record's (a bright record counts as 5%). None: a tone or level set by hand, a remix, a taped
    genre. Nine of 44 beats came out at 1.4% where their records have 3.7, and only those sounded muffled."""
    import composer as C
    o = getattr(S, "own_aim", None) or {}
    if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) < 64 or getattr(S, "remix", False) or not o.get("high") or (getattr(S, "feel", None) or {}).get("tone"):
        return None
    if any(v not in (0.0, 1.0) for v in C.mix_gains(S).values()):
        return None
    return .75 * min(.05, float(o["high"]))


def shape(x, gains, sr):
    """The part with that tone (linear phase, so nothing shifts against the other parts)."""
    from scipy.signal import firwin2, oaconvolve
    top = sr / 2
    f = [0, 100] + list(BANDS) + [13000, top]
    g = [0.0, 0.0] + list(gains) + [gains[-1], gains[-1]]
    h = firwin2(4097, f, [10 ** (v / 20) for v in g], fs=sr).astype(np.float32)
    return np.stack([oaconvolve(x[:, c], h, mode="same") for c in range(x.shape[1])], 1).astype(np.float32)


def say(a, mv=None):
    if not a:
        return ""
    t = f"this beat's own balance: one of {a['of']} real {a['style'] + ' songs' if a.get('style') else 'songs of the genre'} (bass {a['bass'] * 100:.0f}%, width {a['width']:.2f}, highs {a['high'] * 100:.1f}%)"
    for k, g in (mv or {}).items():
        lo, hi = min(g), max(g)
        t += f"; {k} tone " + " / ".join(f"{v:+.1f} dB at {BANDS[g.index(v)]} Hz" for v in dict.fromkeys((lo, hi)) if abs(v) >= 0.6)
    return t
