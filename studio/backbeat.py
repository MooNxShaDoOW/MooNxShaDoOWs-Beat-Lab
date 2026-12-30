"""The hit on 2 and 4 sits in the beat (tuning version 53).

Measured next to official instrumentals, the studio's snare had three faults, in every genre: between 1200 and 6000 Hz, where the ear is sharpest, it stayed at one level
for a tenth of a second (a real one cracks and falls 4-7 dB within 30 ms), it stood 1-3 dB further over the beat, and it came back at 93-100% strength every time.
Together that is a "daah" that carries the beat instead of the genre doing it. So here:

shape   the crack stays, what follows falls away as a real stroke does. Only ever turned down.
level   how far the backbeat steps back, by genre
human   no two bars are struck alike; the 2 a little under the 4 where a person plays. The hooks stay identical to each other.

Version 56: a step quieter in every genre, and the drum's own body falls away with its crack - what rang on after the hit was nearly all snare (76-98% between 1200 and
6000 Hz, 60 to 200 ms after it).

A sound somebody brought along, a kit chosen in the Mixer and a beat made like a song keep theirs."""
import random

import numpy as np

SR, SINCE = 44100, 53
#             level dB   drop after the crack dB   then dB per second   how much a hand varies dB   the 2 under the 4 dB
WAYS = {"boom bap": (-1.5, 4.5, 95, .9, .8), "g-funk": (-1.0, 4.5, 95, .8, .7), "hip hop": (-2.0, 4.5, 100, .5, .5), "lo-fi": (-2.0, 3.5, 85, 1.0, 1.0),
        "r&b": (-2.0, 4.0, 90, .7, .7), "pop": (-2.0, 5.0, 85, .4, .4), "trap": (-2.5, 4.0, 85, .3, .2), "drill": (-2.0, 5.0, 110, .4, .3),
        "phonk": (-1.5, 3.5, 70, .4, .3), "rage": (-1.5, 4.0, 85, .3, .2), "plugg": (-2.0, 4.0, 90, .4, .3)}
STYLES = {"neo soul": (-2.0, 4.0, 95, 1.1, 1.0), "jazz rap": (-1.5, 4.0, 90, 1.1, 1.0), "jazzhop": (-2.0, 3.5, 85, 1.1, 1.0), "drift phonk": (-1.0, 3.5, 70, .2, .1),
          "house": (-1.5, 3.5, 75, .3, .2), "deep house": (-2.0, 3.5, 75, .3, .2), "afro house": (-2.0, 3.5, 80, .4, .3), "tech house": (-1.5, 4.0, 85, .3, .2)}
MAIN = .7
CALM, STEP, LEAST = 56, 1.5, 2.0      # from this version: this much quieter (dB), but never closer to the beat than this (dB): it still has to be felt


def way(genre, style=""):
    return STYLES.get(style or "") or WAYS.get(genre) or WAYS["hip hop"]


def on(S):
    R = getattr(S, "replay", None) or {}
    return int(R.get("variety") or 1) >= (60 if (R.get("follow") or {}).get("like") else SINCE) and not getattr(S, "remix", False)   # (a beat like a song from 60 on)


def no_box(S):
    """The kick without its box, as far as this beat's version goes."""
    v = int(S.replay.get("variety") or 1)
    if v < 57:
        return {}
    return {"most": BOX_57, "softer": SOFTER} if v >= 58 and (getattr(S, "feel", None) or {}).get("punch") != "hard" else {"most": BOX_57}


def calm(S):
    return on(S) and int(S.replay.get("variety") or 1) >= CALM


def fall(S, tight=1.0):
    """shape()'s tight and body for this beat."""
    return {"tight": tight * 1.3, "body": .8} if calm(S) else {"tight": tight}


def _style(S):
    return (getattr(S, "design", None) or {}).get("style") or ""


def level(S):
    """{part: gain}; a punch set in the Mixer moves it."""
    if not on(S):
        return {}
    db = way(S.genre, _style(S))[0] + random.Random(f"{S.seed or 1}:backbeat-level").uniform(-.4, .4)
    db += {"hard": 1.5, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0)
    if calm(S):
        db -= .7
    g = 10 ** (min(0.0, db) / 20)
    return {"snare": g, "clap": g}


def beside(S):
    """A clap on a snare: (gain, samples later). Mixing guides agree on 3 to 10 dB under it - as loud as the snare, the two smear into one wide hit. One fixed distance a beat."""
    r = random.Random(f"{S.seed or 1}:clap-under")
    ms = r.uniform(4, 9) if S.genre in ("phonk", "drill") else r.uniform(0, 3)
    return 10 ** (-r.uniform(3.5, 7.0) / 20), int(ms / 1000 * SR)


def _env(x, w):
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(3, [1200, 6000], "bandpass", fs=SR, output="sos"), np.pad(x, (512, 512)))[512:-512] ** 2
    return np.sqrt(np.convolve(y, np.ones(w) / w, "same")) + 1e-9


def shape(x, genre, style="", seed=1, part="snare", long=False, tight=1.0, body=.5):
    """The stroke, falling the way a real one does. long: a big room was put behind it on purpose, only the crack is freed.
    tight: how much faster than usual it falls (version 55: a beat that is warmed as a whole gets its snare's tail lifted a little, pressed.py).
    body: how much of that fall the drum's own low tone goes along with."""
    from scipy.signal import butter, sosfiltfilt
    x = np.asarray(x, np.float32)
    if x.ndim > 1 or len(x) < 2000 or not np.abs(x).max() > 0:
        return x
    _, drop, fall, _, _ = way(genre, style)
    r = random.Random(f"{seed or 1}:{part}:backbeat-shape")
    drop, fall = drop * r.uniform(.8, 1.25), 0.0 if long else tight * fall * r.uniform(.85, 1.2)
    e = 20 * np.log10(_env(x, int(.005 * SR)))
    early = e[: int(.035 * SR)]
    top = float(early.max())
    at = int(np.argmax(early))
    if part == "clap":                                                        # several hands: the fall starts after the last of them
        at = int(np.flatnonzero(early > top - 3)[-1])
    t = np.maximum(0.0, (np.arange(len(x)) - at) / SR - .006)
    most = top - drop * (1 - np.exp(-t / .010)) - fall * t
    g = np.clip(most - e, -26.0, 0.0)
    w = int(.006 * SR)
    g = np.convolve(np.pad(g, (w, w), mode="edge"), np.ones(w) / w, "same")[w:-w]
    low = sosfiltfilt(butter(1, 500, "lp", fs=SR, output="sos"), x)          # the drum's own tone goes along part of the way: it stays a drum
    return ((x - low) * 10 ** (g / 20) + low * 10 ** (body * g / 20)).astype(np.float32)


#  the kick's middle (150-900 Hz) against its own deep thump, dB. Official instrumentals: -6 in the finished mix (15 songs of four genres), the studio's stood at -1: a hand on a box.
BOX, BOX_MOST = {"phonk": -8.0, "rage": -8.0, "pop": -8.0}, 10.0
BOX_NOW = {"phonk": -8.0, "rage": -8.0, "drill": -8.0}   # version 57 (official pop: -3 to -8.5 with the whole band on top)
SOFTER = 2.0       # version 58: the bass took its place beside the kick and the thump gives way a little: so does the middle, or the hit would sound harder
BOX_57 = 24.0      # version 57: 10 dB left one kick in eight boxy, nearly all of them made with a woody shell


def box(x):
    """How boxy a kick is: the hardest 10 ms of its middle against the hardest 10 ms of its thump, dB."""
    from scipy.signal import butter, sosfiltfilt
    w = int(.01 * SR)
    x = np.pad(np.asarray(x, np.float64), (w * 4, w * 4))
    e = [(sosfiltfilt(butter(3, hz, "bandpass", fs=SR, output="sos"), x)[: len(x) // w * w].reshape(-1, w) ** 2).mean(1).max() for hz in ((150, 900), (40, 120))]
    return float(10 * np.log10((e[0] + 1e-12) / (e[1] + 1e-12)))


LATE, LATE_AIM = .022, .012      # s: official instrumentals' thump comes 5-30 ms after the hit (23 songs, eight genres); some of the studio's came 50-70 ms late: "tock", then "boom"


def late(x):
    """How long after a kick's middle its thump arrives, seconds (each at half of its power)."""
    from scipy.signal import butter, sosfiltfilt
    w = int(.0025 * SR)
    x = np.pad(np.asarray(x, np.float64), (4410, 4410))
    a, b = (((sosfiltfilt(butter(3, hz, "bandpass", fs=SR, output="sos"), x)[: len(x) // w * w].reshape(-1, w) ** 2).mean(1)) for hz in ((150, 900), (40, 120)))
    first = lambda e: int(np.argmax(np.convolve(e, np.ones(4) / 4, "same") >= .5 * np.convolve(e, np.ones(4) / 4, "same").max()))
    return (first(b) - first(a)) * w / SR


def together(x):
    """Version 57: a thump that lags behind its own hit is moved up to it. The sound stays, only the wait goes."""
    from scipy.signal import butter, sosfiltfilt
    y = x
    for _ in range(3):
        gap = late(y)
        if gap <= LATE:
            break
        low = sosfiltfilt(butter(2, 130, "lp", fs=SR, output="sos"), np.pad(y, (4410, 4410)))[4410:-4410].astype(np.float32)
        cut, a = int((gap - LATE_AIM) * SR), int(.006 * SR)
        up = low[cut:].copy()
        if len(up) < 4 * a:
            break
        up[:a] *= (.5 - .5 * np.cos(np.linspace(0, np.pi, a))).astype(np.float32)
        y = y - low + np.concatenate([up, np.zeros(cut, np.float32)])
    return y.astype(np.float32)


def unbox(x, genre, seed=1, most=BOX_MOST, softer=0.0):
    """Version 56: the kick's hollow middle comes down to where records have it; thump and click stay. Each beat lands somewhere else, so kicks stay different."""
    from scipy.signal import butter, sosfiltfilt
    x = np.asarray(x, np.float32)
    if most > BOX_MOST and x.ndim == 1 and len(x) >= 2000 and np.abs(x).max() > 0:
        x = together(x)
    if x.ndim > 1 or len(x) < 2000 or not np.abs(x).max() > 0:
        return x
    aim = (BOX if most <= BOX_MOST else BOX_NOW).get(genre, -10.0) + random.Random(f"{seed or 1}:kick-box").uniform(-2.0, 2.0) - softer
    if box(x) <= aim:
        return x
    n, edges = (1, (190, 750)) if most <= BOX_MOST else (2, (165, 850))
    mid = sosfiltfilt(butter(n, edges, "bandpass", fs=SR, output="sos"), np.pad(x, (512, 512)))[512:-512].astype(np.float32)
    lo, hi = 0.0, most
    for _ in range(7):
        db = (lo + hi) / 2
        lo, hi = (db, hi) if box(x - mid * (1 - 10 ** (-db / 20))) > aim else (lo, db)
    y = x - mid * (1 - 10 ** (-hi / 20))
    a = min(len(y), 44)
    y[:a] *= np.linspace(0, 1, a, dtype=np.float32) if abs(x[0]) < 1e-3 else 1
    return y.astype(np.float32)


#  how far the hit on 2 and 4 stands over the whole beat (dB, its hardest 4 ms): official instrumentals measured 2-8; r&b, lo-fi, plugg and house go by their neighbours
STANDS = {"boom bap": 6.3, "g-funk": 6.3, "hip hop": 7.0, "lo-fi": 5.8, "r&b": 6.3, "pop": 5.8, "trap": 4.5, "drill": 4.5, "phonk": 3.0, "rage": 5.0, "plugg": 5.0}


EAR = 1.0       # version 72, modern g-funk: how far the snare and clap may be heard over the beat before finishing (K-weighted, over 250 Hz, 50 ms), dB. Seven finished instrumentals: 2.8


HEARD_DONE = 5.4   # ... and in the finished mix, everything over 250 Hz at those hits: 18 beats agree with the split drums (.98); the seven stand at about 5.4, the loudest at 6.5


def _ear_done(x, sr, hits):
    """How loud the hit on 2 and 4 is heard in a finished mix, dB over the whole beat."""
    from composer import _k_weight
    from scipy.signal import butter, sosfilt
    k, w = _k_weight(x.mean(1)), int(.01 * sr)
    e, y = ((v[: len(v) // w * w].reshape(-1, w) ** 2).mean(1) for v in (k, sosfilt(butter(4, 250, "hp", fs=sr, output="sos"), k)))
    c = np.convolve(y, np.ones(5) / 5, "valid")
    v = [c[max(0, i - 1): i + 4].max() for i in (int(t * sr / w) for t in hits) if i + 9 < len(c)]
    return float(10 * np.log10(np.median(v) / e[e > 1e-3 * e.mean()].mean() + 1e-9)) if len(v) > 5 and e.any() else -99.0


def _by_ear(S, drums, rest, hits, by_hand):
    """How far down (dB) the backbeat has to come to sound as loud as on the records of today. seat() reads the first crack; a snare that rings long and bright stood 5 dB over
    the others with the same crack."""
    import aims
    if not aims.heard(S)[0]:
        return 0.0
    from composer import _k_weight
    from scipy.signal import butter, sosfilt
    n, w = min(len(drums), len(rest)), int(.05 * SR)
    own = sosfilt(butter(4, 250, "hp", fs=SR, output="sos"), np.asarray(drums[:n], np.float32), axis=0)
    e = lambda x: np.convolve(_k_weight(np.asarray(x, np.float32).mean(1)) ** 2, np.ones(w) / w, "valid")[::w // 5]
    d, m = e(own), e(np.asarray(drums[:n], np.float32) + np.asarray(rest[:n], np.float32))
    at = [i for i in (int(t * SR / (w // 5)) for t in hits) if i + 6 < len(d)]
    if len(at) < 6 or not m.any():
        return 0.0
    now = 10 * np.log10(np.median([d[max(0, i - 1): i + 5].max() for i in at]) / m[m > 1e-3 * m.mean()].mean() + 1e-9)
    most = EAR + {"hard": 2.0, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0) + 20 * np.log10(max(by_hand, .05))
    return float(np.clip(most - now, -7.0, 0.0))


def seat(S, drums, rest, by_hand=1.0):
    """The gain that brings the backbeat to its place in the finished balance: only around those hits, only down, 5 dB at most. None: it sits already.
    (Turned down earlier it came back up: the mix sets every other part by the loudness of the drums.) by_hand: the snare's own volume from the Mixer stays on top."""
    hits = sorted(h[0] for h in S.drums if h[1] in ("snare", "clap") and h[2] > MAIN)
    kicks = np.array(sorted(h[0] for h in S.drums if h[1] == "kick") or [-9.0])
    if hits and np.mean([np.abs(kicks - t).min() < .04 for t in hits]) > .4:  # the foot plays there too (pop, house): it must not limp on every second beat
        return None
    n = len(drums)
    m = np.asarray(drums, np.float32).mean(1) + np.asarray(rest, np.float32)[:n].mean(1)
    w = int(.004 * SR)
    e = (m[: len(m) // w * w].reshape(-1, w) ** 2).mean(1)
    own = np.asarray(drums, np.float32).mean(1)
    d = (own[: len(own) // w * w].reshape(-1, w) ** 2).mean(1)
    at = [int(t * SR / w) for t in hits if int(t * SR / w) + 14 < len(e)]
    if len(at) < 6 or not e.any():
        return None
    whole = float(e[e > 1e-3 * e.mean()].mean())
    top = np.array([e[max(0, i - 2): i + 12].max() for i in at])
    mine = np.array([d[max(0, i - 2): i + 12].max() for i in at])
    now = 10 * np.log10(np.median(top) / whole + 1e-9)
    most = STANDS.get(S.genre, 6.0) + {"hard": 2.0, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0) + 20 * np.log10(max(by_hand, .05))
    ear = _by_ear(S, drums, rest, hits, by_hand)
    if (now <= most + .2 or np.median(mine) < .3 * np.median(top)) and ear > -.3:   # (what stands out there isn't the drum)
        return None
    db = min(ear, max(-5.0, 1.15 * (most - now)) if now > most + .2 and np.median(mine) >= .3 * np.median(top) else 0.0)   # (the parts that sound with it don't move)
    S.design["seated"] = round(float(db), 1)
    return (10 ** (db * _bump(hits, n, SR) / 20)).astype(np.float32)[:, None]


def _bump(hits, n, sr):
    a, h, r = int(.004 * sr), int(.13 * sr), int(.07 * sr)
    b, g = np.concatenate([np.linspace(0, 1, a), np.ones(h), np.linspace(1, 0, r)]).astype(np.float32), np.zeros(n, np.float32)
    for t in hits:
        i = int(t * sr) - 2 * a
        lo, hi = max(0, i), min(n, i + len(b))
        if hi > lo:
            np.maximum(g[lo:hi], b[lo - i: hi - i], out=g[lo:hi])
    return g


def after_mix(S, lanes, mix, read, write, by_hand=1.0):
    """Version 54. The instruments' own compressors, after the composer's balance, lifted the backbeat by 2-3 dB again in every beat. The finished mix is read once more and the
    drums come down around those hits until it stands where it belongs (6 dB at most). lanes: [drums, bass, melody] files. mix(lanes) -> the mixed file.
    -> (before dB, after dB, turned down dB) or None"""
    hits = sorted(h[0] for h in S.drums if h[1] in ("snare", "clap") and h[2] > MAIN)
    kicks = np.array(sorted(h[0] for h in S.drums if h[1] == "kick") or [-9.0])
    if len(hits) < 6 or np.mean([np.abs(kicks - t).min() < .04 for t in hits]) > .4:
        return None
    most = STANDS.get(S.genre, 6.0) + {"hard": 2.0, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0) + 20 * np.log10(max(by_hand, .05))

    def stands(path):
        x, sr = read(path)
        m, w = x.mean(1), int(.004 * sr)
        e = (m[: len(m) // w * w].reshape(-1, w) ** 2).mean(1)
        at = [int(t * sr / w) for t in hits if int(t * sr / w) + 14 < len(e)]
        if len(at) < 6 or not e.any():
            return None
        return float(10 * np.log10(np.median([e[max(0, i - 2): i + 12].max() for i in at]) / e[e > 1e-3 * e.mean()].mean() + 1e-9))
    import aims
    today, over = aims.heard(S)[0] < 0, [0.0]                                 # version 72, modern g-funk: the whole hit counts, not its first crack alone
    ear_most = HEARD_DONE + {"hard": 2.0, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0) + 20 * np.log10(max(by_hand, .05))

    def listen(path):                                                         # (the ear decides: a sharp crack on a hit that is heard softly may stay)
        if not today:
            return stands(path)
        over[0] = _ear_done(*read(path), hits) - ear_most
        return min(stands(path) or 0.0, most + max(0.0, over[0] + 1.0))
    first = now = listen(mix(lanes))
    if calm(S) and now is not None and not today:                             # a step down from wherever it stands
        most = min(most - STEP, max(now - STEP, LEAST))
    if now is None or max(now - most, over[0]) <= .4:
        return None
    x, sr = read(lanes[0])
    g, db, far = _bump(hits, len(x), sr), 0.0, 10.0 if calm(S) else 6.0        # (r&b's quiet chords: the hit stood 14 dB out, 6 weren't enough)
    for _ in range(3):
        db = max(-far, db - 1.2 * max(now - most, over[0]))
        now = listen(mix([write(x * (10 ** (db * g / 20))[:, None], sr)] + list(lanes[1:])))
        if max(now - most, over[0]) <= .4 or db <= .05 - far:
            break
    return round(first, 1), round(now, 1), round(db, 1)


LOUDEST = 6.5      # version 72, every genre: no hit on 2 and 4 is heard further over the beat than on the loudest record measured (dB, _ear_done)


def last_look(S, kit, others, sr, by_hand=1.0):
    """Version 72. Making room for the drums turns the kick down and leaves the snare where it was: over the quieter beat it stood up to 2.6 dB higher again, after everything that had
    set it. So the ear has the last word, while the drums still lie beside the rest. The thump under the hit stays (a clap often lies on a kick). -> (drums, before dB, after dB) or None"""
    import aims
    from scipy.signal import butter, sosfiltfilt
    if not on(S) or int(S.replay.get("variety") or 1) < 72 or S.replay.get("era") or by_hand <= 0 or sr != SR:
        return None
    hits = sorted(h[0] for h in S.drums if h[1] in ("snare", "clap") and h[2] > MAIN)
    most = (HEARD_DONE if aims.heard(S)[0] < 0 else LOUDEST) + {"hard": 2.0, "soft": -1.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0) + 20 * np.log10(max(by_hand, .05))
    first = now = _ear_done(kit + others, sr, hits)
    if now <= most + .2:
        return None
    top = sosfiltfilt(butter(2, 180, "hp", fs=sr, output="sos"), kit, axis=0).astype(np.float32) * _bump(hits, len(kit), sr)[:, None]
    db, new = 0.0, kit
    for _ in range(4):
        db = max(-6.0, db - 1.3 * (now - most))
        new = kit - top * (1 - 10 ** (db / 20))
        now = _ear_done(new + others, sr, hits)
        if now <= most + .2 or db <= -5.95:
            break
    return (new, round(first, 1), round(now, 1)) if now < first - .1 else None    # (else it isn't the drum that is heard there)


FINAL, FINAL_MOST = -5.0, 9.0         # box() in the finished mix (dB), and how far the drums' middle may come down for it


def unknock(S, lanes, mix, read, write):
    """Version 56. The mix lifts a kick's middle and takes its deep end down again to keep the low end right: the box came back by 5 dB. The finished mix is read at the kicks,
    and the drums' middle (never the click, never the thump) comes down there. -> (before dB, after dB, turned down dB) or None"""
    from scipy.signal import butter, sosfiltfilt
    big = np.array(sorted(h[0] for h in S.drums if h[1] in ("snare", "clap")) or [-9.0])
    kicks = sorted(h[0] for h in S.drums if h[1] == "kick" and h[2] > .5 and np.abs(big - h[0]).min() > .09)
    if len(kicks) < 6:
        return None
    aim = FINAL + random.Random(f"{S.seed or 1}:kick-box").uniform(-1.5, 1.5)

    def boxy(path):
        x, sr = read(path)
        m, w = x.mean(1).astype(np.float64), int(.01 * sr)
        n = len(m) // w * w
        K, L = ((sosfiltfilt(butter(3, hz, "bandpass", fs=sr, output="sos"), m)[:n].reshape(-1, w) ** 2).mean(1) + 1e-12 for hz in ((150, 900), (40, 120)))
        at = [int(t * sr / w) for t in kicks if int(t * sr / w) + 8 < len(K)]
        return float(np.median([10 * np.log10(K[i: i + 4].max() / L[i: i + 7].max()) for i in at])) if len(at) > 5 else None
    first = now = boxy(mix(lanes))
    if now is None or now <= aim + .5:
        return None
    x, sr = read(lanes[0])
    mid = sosfiltfilt(butter(1, (190, 750), "bandpass", fs=sr, output="sos"), x, axis=0).astype(np.float32) * _bump(kicks, len(x), sr)[:, None]
    db = best = 0.0
    for _ in range(3):
        db = min(FINAL_MOST, db + 1.3 * (now - aim))
        new = boxy(mix([write(x - mid * (1 - 10 ** (-db / 20)), sr)] + list(lanes[1:])))
        if new > now - .3:                                                    # it isn't the drum that sounds there (a bass, a chord): no further
            mix([write(x - mid * (1 - 10 ** (-best / 20)), sr)] + list(lanes[1:]))
            break
        now, best = new, db
        if now <= aim + .5 or db >= FINAL_MOST - .05:
            break
    return (round(first, 1), round(now, 1), round(best, 1)) if best else None


#  Version 59. How far a hit stands over the whole music between 250 and 2500 Hz, where a hand on a box or a table sounds: dB in 250-500, 500-1000, 1000-2500 Hz (its hardest
#  10 ms against the music's average over 100 Hz). Finished songs split into their parts, 2 to 5 of each genre: (their middle, their upper quarter). Kick, then snare and clap.
KNOCK_HZ = ((250, 500), (500, 1000), (1000, 2500))
KNOCK = {
    "pop": (((-3.3, -7.0, -10.9), (-3.2, -3.7, -8.0)), ((-3.0, -4.1, -5.8), (-3.0, -3.9, -2.8))),
    "dance pop": (((-1.8, -7.0, -12.5), (-1.3, -5.9, -8.0)), ((-1.9, -5.2, -4.3), (-0.7, -4.0, -4.2))),
    "house": (((-6.5, -13.7, -15.7), (-4.9, -12.0, -14.6)), ((-4.3, -9.8, -5.3), (-3.3, -7.6, -4.0))),
    "deep house": (((-0.7, -10.1, -12.3), (0.4, -5.1, -9.4)), ((-0.2, -6.1, -2.0), (1.2, -2.1, -1.2))),
    "hip hop": (((-1.1, -11.1, -13.5), (-0.7, -10.9, -13.1)), ((2.3, -1.3, -0.7), (2.8, -0.6, 0.6))),
    "trap": (((-1.7, -12.0, -18.7), (-0.5, -7.6, -17.7)), ((-1.9, 0.4, 4.6), (1.1, 2.0, 6.0))),
    "g-funk": (((-2.2, -14.0, -13.5), (-1.8, -3.1, -6.4)), ((5.1, 1.4, 3.3), (5.9, 2.3, 6.3))),
    "drill": (((4.2, 0.3, -8.4), (5.2, 0.6, -5.8)), ((-6.7, -5.0, -3.2), (4.1, 1.3, -1.3))),
    "boom bap": (((-4.6, -12.5, -13.9), (-4.1, -9.9, -9.1)), ((-1.0, -4.9, -1.9), (-0.6, -3.3, -0.8))),
    "r&b": (((-7.4, -16.6, -17.8), (-4.9, -10.7, -16.1)), ((-5.5, -10.8, -3.0), (-4.7, 0.5, -2.0))),
    "phonk": (((-4.2, -6.4, -8.2), (-1.1, -3.6, -7.7)), ((-4.1, -7.5, -1.4), (-0.6, -6.2, 2.1))),
    "lo-fi": (((-2.7, -10.9, -22.0), (0.7, -9.7, -20.0)), ((3.6, 3.2, -0.3), (5.0, 4.1, 4.1)))}
KNOCK.update({
    "tech house": (((0.0, -5.2, -8.0), (1.6, -4.0, -5.0)), ((-1.7, -6.1, -4.2), (1.1, -4.9, -2.2))),
    "afro house": (((0.5, -4.6, -9.7), (3.8, -3.0, -6.4)), ((0.6, -3.2, -4.1), (2.6, -2.1, -0.6))),
    "plugg": (KNOCK["trap"][0], ((-7.0, -4.2, 0.4), (-5.0, -2.4, 1.0)))})
KNOCK_AS = {"rage": "trap"}
UNDER = 1.0                                                    # a step under the middle song: a hit that comes back every bar is noticed sooner than one in a mix by hand
CLICK_MOST = 22.0                                              # version 71: a kick's click, 1000-2500 Hz, may come down further: plugg kicks stayed 0-6 dB under the music, real ones are 14-23 dB under it (8 songs)
KNOCK_MOST, RINGS = 12.0, {"boom bap": .11, "lo-fi": .11}      # dB a band may come down; s until a hit has fallen 15 dB (songs: 20-70 ms, boom bap up to 150)


def no_knock(S):
    """{"kick" / "back": (three aims, dB)} for this beat, or {}: older beats, remixes, sounds of one's own and kits picked in the Mixer stay."""
    if not on(S) or int(S.replay.get("variety") or 1) < 59:
        return {}
    own, r = getattr(S, "own_drums", None) or {}, random.Random(f"{S.seed or 1}:knock")
    row = KNOCK.get(KNOCK_AS.get(_style(S), _style(S))) or KNOCK.get(KNOCK_AS.get(S.genre, S.genre)) or KNOCK["hip hop"]
    more = {"hard": 3.0, "soft": -1.5}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0)
    out = {}
    for name, mine, (mid, _) in zip(("kick", "back"), ({"kick"}, {"snare", "clap"}), row):
        if not mine & set(own):                                               # (the upper quarter is what the tests hold a finished beat to)
            out[name] = tuple(round(a - UNDER + more + r.uniform(-.7, .7), 1) for a in mid)
    return out


def knocks(S):
    """When what is struck: {"kick": [...], "back": [...]}. A kick under a clap belongs to the clap, and a rim or a conga has no more room than a snare."""
    back = sorted({round(h[0], 3) for h in S.drums if h[1] in ("snare", "clap", "rim", "perc") and h[2] > .45})
    b = np.array(back or [-9.0])
    return {"back": back, "kick": sorted({round(h[0], 3) for h in S.drums if h[1] == "kick" and h[2] > .4 and np.abs(b - h[0]).min() > .05})}


def _tail(hits, n, sr):
    """How far into its ring a hit is: 0 for its first 30 ms, 1 from 80 ms on, back to 0 before the next can come."""
    a = np.concatenate([np.zeros(int(.03 * sr)), np.linspace(0, 1, int(.05 * sr)), np.ones(int(.1 * sr)), np.linspace(1, 0, int(.05 * sr))]).astype(np.float32)
    g, at = np.zeros(n, np.float32), [int(t * sr) for t in hits]
    for j, i in enumerate(at):
        hi = min(n, i + len(a), at[j + 1] if j + 1 < len(at) else n)
        if hi > i >= 0:
            g[i:hi] = a[:hi - i]
    return g


def stand_back(S, lanes, mix, alone, read, write):
    """Version 59: no hit knocks. Every hit is held against the finished music in the three bands of a hand on a box, and only that band of the drums, only around those hits, comes
    down to where the genre's songs have it; a hit that rings on is let go sooner. The crack over 2500 Hz and the thump stay. Before, the backbeat was left as it was wherever a kick
    lands with it (pop, house), and a kick was only held against its own thump. mix(lanes) / alone(drums): the finished mix / its drums only.
    -> {"kick" / "back": (dB over before, after), ...} or None"""
    from scipy.signal import butter, sosfiltfilt
    aims, at = no_knock(S), knocks(S)
    aims = {k: a for k, a in aims.items() if len(at[k]) >= 6}
    if not aims:
        return None
    x, sr = read(mix(lanes))
    m = x.mean(1).astype(np.float64)
    whole = float(np.mean(sosfiltfilt(butter(2, 100, "hp", fs=sr, output="sos"), m) ** 2)) + 1e-12
    w = int(.01 * sr)
    bands = [butter(3, b, "bandpass", fs=sr, output="sos") for b in KNOCK_HZ]

    def over(path):
        y = read(path)[0].mean(1).astype(np.float64)
        n = len(y) // w * w
        E = np.array([(sosfiltfilt(s, y)[:n].reshape(-1, w) ** 2).mean(1) for s in bands]) + 1e-12
        got = {}
        for k in aims:
            i_ = [int(t * sr / w) for t in at[k]]
            i_ = [i for i in i_ if 1 <= i < E.shape[1] - 32]
            top = np.array([[e[i - 1:i + 5].max() for i in i_] for e in E])
            full = E.sum(0)
            ring = [next((j * .01 for j in range(1, 30) if full[i + p + j] < full[i + p] * 10 ** -1.5), .3) for i in i_ for p in [int(np.argmax(full[i:i + 5]))] if i + p + 30 < len(full)]
            got[k] = 10 * np.log10(np.median(top, axis=1) / whole), float(np.median(ring)) if ring else 0.0
        return got
    first = now = over(alone(lanes[0]))
    d, sr = read(lanes[0])
    split = [sosfiltfilt(butter(2, b, "bandpass", fs=sr, output="sos"), d, axis=0).astype(np.float32) for b in KNOCK_HZ]
    where, ring = {k: _bump(at[k], len(d), sr) for k in aims}, {k: _tail(at[k], len(d), sr) for k in aims}
    cut = {k: np.zeros(3) for k in aims}
    long = {k: 12.0 * (now[k][1] > RINGS.get(S.genre, .08)) for k in aims}
    if all((now[k][0] <= np.array(aims[k]) + .7).all() and not long[k] for k in aims):
        mix(lanes)
        return None
    new = None
    far = int(S.replay.get("variety") or 1) >= 71
    most = {k: np.array([KNOCK_MOST, KNOCK_MOST, CLICK_MOST if far and k == "kick" else KNOCK_MOST]) for k in aims}
    for _ in range(5 if far else 3):
        y = d.copy()
        for j, part in enumerate(split):
            db = sum(np.minimum(where[k] * cut[k][j] - ring[k] * long[k], 0.0) for k in aims)
            y += part * (10 ** (np.maximum(db, -24.0) / 20) - 1)[:, None]
        new = write(y, sr)
        now = over(alone(new))
        off = {k: np.array(aims[k]) - now[k][0] for k in aims}
        step = {k: np.clip(cut[k] + 1.15 * np.where(off[k] < -.7, off[k], np.where(cut[k] < 0, np.maximum(0, off[k]), 0)), -most[k], 0.0) for k in aims}
        if all(np.abs(step[k] - cut[k]).max() < .4 for k in aims):
            break
        cut = step
    mix([new] + list(lanes[1:]))
    return {k: ([round(float(q), 1) for q in first[k][0]], [round(float(q), 1) for q in now[k][0]], round(first[k][1] * 1000), round(now[k][1] * 1000)) for k in aims}


def tap_gain(S, y, sr):
    """Version 59: a soft tap stays soft. Written 12 to 16 dB under the snare, the taps between the big hits came out as loud as those: the drums' glue holds down only what is
    loud, and seat() and stand_back() turn down only the big hits. Every tap is held against the big hits as they sound now, a rim or a conga stays 3 dB under them.
    y: the drums, mono. -> (gain for each sample, how many were too loud, how much in the middle dB) or None"""
    from scipy.signal import butter, sosfiltfilt
    if not no_knock(S).get("back"):
        return None
    y = np.asarray(y, np.float64)
    w = int(.004 * sr)
    e = (sosfiltfilt(butter(2, (250, 5000), "bandpass", fs=sr, output="sos"), y)[:len(y) // w * w].reshape(-1, w) ** 2).mean(1) + 1e-12
    lev = lambda t: 10 * np.log10(e[max(0, int(t * sr / w) - 1): int(t * sr / w) + 12].max()) if int(t * sr / w) + 13 < len(e) else None
    big = [(h[0], h[2]) for h in S.drums if h[1] in ("snare", "clap") and h[2] > MAIN]
    main = [x for x in (lev(t) for t, _ in big) if x is not None]
    if len(main) < 6:
        return None
    main, hard = float(np.median(main)), float(np.median([v for _, v in big]))
    loud = np.array(sorted([t for t, _ in big] + [h[0] for h in S.drums if h[1] == "kick" and h[2] > .4]))
    g, much, a, r = np.zeros(len(y), np.float32), [], int(.004 * sr), int(.03 * sr)
    for t, part, v in S.drums:
        if part in ("snare", "clap") and v < .6:
            most = main + max(-16.0, 18 * np.log10(max(v, .05) / hard))
        elif part in ("rim", "perc"):
            most = main - 3
        else:
            continue
        if np.abs(np.array([q for q, _ in big]) - t).min() < .06 or lev(t) is None:   # (a flam belongs to its hit)
            continue
        over = lev(t) - most
        if over < .7:
            continue
        nxt = loud[loud > t + .01]
        i, j = max(0, int(t * sr) - 2 * a), min(len(y), int(min(t + .2, (nxt[0] - .004) if len(nxt) else 1e9) * sr))
        if j - i < a + r:
            continue
        s = np.ones(j - i, np.float32)
        s[:a], s[-r:] = np.linspace(0, 1, a), np.linspace(1, 0, r)
        g[i:j] = np.minimum(g[i:j], -min(24.0, over) * s)
        much.append(over)
    return (10 ** (g / 20), len(much), float(np.median(much))) if much else None


def softer_taps(S, x, sr, heard=None):
    """The drums (stereo) with their taps back where they were written; a kick's thump and the hats' top under a tap stay. heard: the same drums as they come out of the mix."""
    from scipy.signal import butter, sosfiltfilt
    got = tap_gain(S, np.asarray(x if heard is None else heard, np.float32).mean(1), sr)
    if not got:
        return None
    n = min(len(x), len(got[0]))
    mid = sosfiltfilt(butter(1, (200, 5500), "bandpass", fs=sr, output="sos"), x, axis=0).astype(np.float32)
    y = np.array(x, np.float32)
    y[:n] -= mid[:n] * (1 - got[0][:n, None])
    return y, got[1], got[2]


def human(S, seed):
    """The strength of the big hits, bar by bar. Every hook gets the same hand."""
    _, _, _, vary, two = way(S.genre, _style(S))
    kinds = {"tight": .4, "loose": 1.5}
    k = kinds.get(getattr(S, "player_mode", "natural"), 1.0)
    pf, s16, n = max(1, int(round(S.bpm / S.felt))), S.bar_s / 16, 0
    starts = [(b0 * S.bar_s - .06, (b0 + nb) * S.bar_s - .06, "hook" if nm.startswith("hook") else nm) for nm, b0, nb in S.sections]
    out = []
    for h in S.drums:
        t, p, v = h[:3]
        if p in ("snare", "clap") and v > MAIN:
            a, _, nm = next((q for q in starts if q[0] <= t < q[1]), (0.0, 0.0, ""))
            q = int(round((t - a - .06) / s16))
            bar, place = q // (16 * pf), q % (16 * pf)
            r = random.Random(f"{seed}:{nm}:{q}:hand")
            db = max(-2.2 * vary, min(0.0, r.gauss(-vary, .6 * vary)))        # a hand is under its best most of the time
            db -= two * (place < 8 * pf) + .3 * vary * (bar % 4 != 3)
            nv = max(MAIN + .04, v * 10 ** (db * k / 20))
            if nv < v:
                h, n = (t, p, nv) + tuple(h[3:]), n + 1
        out.append(h)
    S.drums = out
    S.design["backhand"] = {"vary": vary, "two": two}
    return n


def say(S):
    b = (getattr(S, "design", None) or {}).get("backhand")
    return "" if not b else f"the backbeat sits in the beat ({way(S.genre, _style(S))[0]:g} dB), cracks and falls away quickly, and no two bars are struck alike"
