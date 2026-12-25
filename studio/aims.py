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


def pick(genre, seed, last=(), style=""):
    """This beat's aim, or None when the genre has too few measured songs. last: the aims of the genre's last beats (not again so soon).
    style: aim at a record of the style itself (version 41; new jack swing is far brighter than r&b, pluggnb darker than plugg, and house: its genre is pop, and pop's records are 2-6 dB darker from 4 kHz up, less punchy and lighter
    below 120 Hz: a house beat brought there came out soft and muffled). With fewer than five songs of its own it stays with the genre."""
    R = style_refs(style) if style else []
    style = style if len(R) >= 5 else ""
    R = R if style else refs(genre)
    if len(R) < 5:
        return None
    r = random.Random(f"{seed or 1}:aim")
    used = {(x or {}).get("song") for x in list(last or ())[:3] if ((x or {}).get("style") or "") == style}
    i = r.choice([k for k in range(len(R)) if k not in used])
    out = {"song": i, "of": len(R), **({"style": style} if style else {})}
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
def _limits(kind, wide=False, warm=False):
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


def moves(mix, target, sr, wide=False, warm=False):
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
        lo, hi = _limits(k, wide, warm)
        g = np.clip(d, lo, hi)
        g = np.convolve(np.pad(g, 1, mode="edge"), (0.2, 0.6, 0.2), mode="valid")
        if float(np.abs(g).max()) >= 0.6:
            out[k] = [round(float(x), 2) for x in g]
    return out


def settle(drums, bass, melody, target, sr, warm=False):
    """Two looks (variety 32): the moves, then what they left. Returns ({part: dB per band}, drums, bass, melody)."""
    parts = {"drums": drums, "bass": bass, "melody": melody}
    if warm:                                                                  # finished g-funk still came out 1.5 to 2.5 dB brighter at 3 to 5 kHz than the nine songs
        target = [v - (2.0 if 2900 < f < 5500 else 1.0 if 2400 < f < 6500 else 0.0) for f, v in zip(BANDS, target)]
    first = moves(drums + bass + melody, target, sr, True, warm)
    now = {k: shape(x, first[k], sr) if k in first else x for k, x in parts.items()}
    more = moves(sum(now.values()), target, sr, True, warm)
    out = {}
    for k in ("melody", "drums", "bass"):
        lo, hi = _limits(k, True, warm)
        g = np.clip(np.array(first.get(k) or [0.0] * len(BANDS)) + np.array(more.get(k) or [0.0] * len(BANDS)), lo, hi)
        if float(np.abs(g).max()) >= 0.6:
            out[k] = [round(float(x), 2) for x in g]
            now[k] = shape(parts[k], out[k], sr)
        else:
            now[k] = parts[k]
    return out, now["drums"], now["bass"], now["melody"]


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
