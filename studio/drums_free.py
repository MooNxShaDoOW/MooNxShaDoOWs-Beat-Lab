"""Version 67: drums that play freely.

Every kick used to land at the same height: one compressor over the whole kit, a clipper behind it, a step that made the kit denser, and the master's ceiling on top. In g-funk and
boom bap kicks played 3.2 dB apart came out 0.1 dB apart (real songs: 3 dB, 22 songs), and a hard kick held everything else down with it.
Now each drum is shaped by itself, every hit against its OWN height: the hardest hit fits under the limit, a softer one stays as much softer as it was played, and no drum moves another.
The limit is the genre's: how far the hits of its livelier songs stand out, measured on 5 to 24 songs each with the voice taken out (MOST).

loose()   instead of the compressor and the clipper      calmer()   not further out than the genre      under()   room below the master's ceiling, made in the last mix and not by a limiter"""
import numpy as np

SR, SINCE = 44100, 67
NEAR = .0015                                                                  # s: only the tip itself is shaped (over 6 ms the kick lost its body with it: 5 dB quieter)
LOOK = None                                                                   # (a measuring tool may put a dict here: the kit as it was played)
#  peak over average in a quarter of a second, dB: the upper quarter of the genre's songs, beats only
MOST = {"uk drill": 11.1, "ny drill": 12.5, "pluggnb": 10.3, "jazz rap": 13.2, "jazzhop": 10.3, "synth-pop": 12.9, "dance pop": 11.0, "memphis rap": 12.4, "neo soul": 11.4,
        "modern west coast": 9.3, "trap soul": 10.9, "new jack swing": 12.2, "new orleans bounce": 12.1, "chicago drill": 9.8, "crunk": 10.9, "detroit": 10.7, "jerk": 8.4,
        "jersey drill": 8.7, "milwaukee": 9.7, "brazilian phonk": 6.8, "drift phonk": 7.7, "jersey club": 8.2, "dark plugg": 9.8, "g-funk": 12.1, "trap": 8.4, "drill": 10.8,
        "rage": 8.0, "plugg": 9.5, "house": 12.2, "deep house": 10.3, "tech house": 10.1, "afro house": 10.7, "phonk": 7.5, "boom bap": 12.6, "hip hop": 10.8, "r&b": 11.1,
        "lo-fi": 12.2, "pop": 9.8}
HITS = ("kick", "snare", "clap")


def on(S) -> bool:
    return int((getattr(S, "replay", None) or {}).get("variety") or 1) >= SINCE and not getattr(S, "remix", False)


def most(S) -> float:
    return MOST.get((getattr(S, "design", None) or {}).get("style") or "", MOST.get(getattr(S, "genre", ""), 10.5))


def _top(x, w):
    """The highest value within w samples around each one."""
    from scipy.ndimage import maximum_filter1d
    return maximum_filter1d(np.abs(x).max(axis=1) if x.ndim > 1 else np.abs(x), int(w))


def _smooth(g, w):
    c = np.cumsum(np.concatenate([[0.0], np.pad(np.asarray(g, np.float64), (w // 2, w - w // 2 - 1), "edge")]))
    return (c[w:] - c[:-w]) / w


def times(S, parts, n) -> np.ndarray:
    """Where these drums hit, in samples; two that fall together are one."""
    t = sorted(int(h[0] * SR) for h in S.drums if h[1] in parts and h[2] > 0 and 0 <= h[0] * SR < n - 400)
    out = []
    for i in t:
        if not out or i - out[-1] > .03 * SR:
            out.append(i)
    return np.array(out, int)


def heights(top, at) -> np.ndarray:
    """How high each hit goes: its first 70 ms, or up to the next hit."""
    ends = np.minimum(np.append(at[1:], len(top)) - 150, at + int(.07 * SR))
    return np.array([top[max(0, a - 60):max(e, a + 200)].max() for a, e in zip(at, ends)], np.float64)


def ease(x, at, depth, top=None, high=None):
    """-> gain over time (n,): the tip of every hit comes down by depth dB, measured against that hit's own height. What lies below the tip isn't touched."""
    if depth <= .05 or not len(at):
        return None
    top = _top(x, NEAR * SR) if top is None else top
    high = heights(top, at) if high is None else high
    own = np.repeat(np.maximum(high, 1e-9), np.diff(np.append(np.maximum(at - 150, 0), len(top))))
    own = np.concatenate([np.full(len(top) - len(own), 1e9), own])            # (before the first hit: nothing to do)
    r = top / (own * 10 ** (-depth / 20))
    knee = .75
    g = np.where(r > knee, (knee + (1 - knee) * np.tanh((r - knee) / (1 - knee))) / np.maximum(r, 1e-9), 1.0)
    return np.minimum(1.0, _smooth(g, int(.001 * SR))).astype(np.float32)


def _hard(high):
    return high >= np.percentile(high, 80)


def _body(x, at):
    w = int(.15 * SR)
    m = x.mean(axis=1) if x.ndim > 1 else x
    return np.array([np.sqrt(np.mean(np.square(m[a:a + w], dtype=np.float64)) + 1e-18) for a in at])


def loose(S, buses, held):
    """buses: {"kick", "snare" (with the clap), "rest" (hats and all the small ones)}: each as it was played. held: what the compressor and the clipper would have done to the kit, a gain over
    time (n,). Each drum gets the level and the tip its HARD hits would have had, and keeps everything else. -> {bus: gain (n,) or a number}"""
    out = {}
    for k, parts in (("kick", ("kick",)), ("snare", ("snare", "clap"))):
        x = buses[k]
        at = times(S, parts, len(x))
        if len(at) < 4 or float(np.abs(x).max()) < 1e-6:
            out[k] = 1.0
            continue
        top = _top(x, NEAR * SR)
        high = heights(top, at)
        hard = at[_hard(high)]
        y = x * held[:, None]
        lost = lambda f: float(np.median(20 * np.log10((f(x) + 1e-12) / (f(y) + 1e-12))))
        tip, body = lost(lambda v: heights(_top(v, NEAR * SR), at)[_hard(high)]), lost(lambda v: _body(v, hard))
        g = ease(x, at, float(np.clip(tip - body, 0.0, 6.0)), top, high)
        g = np.ones(len(x), np.float32) if g is None else g
        less = lost(lambda v: _body(v, hard)) + float(np.median(20 * np.log10((_body(x * g[:, None], hard) + 1e-12) / (_body(x, hard) + 1e-12))))
        out[k] = g * np.float32(10 ** (-max(-1.0, less) / 20))
    r = buses["rest"]                                                         # the small ones: their usual level, never a dip because a kick was hard
    e = np.square(r, dtype=np.float64).mean(axis=1)
    out["rest"] = float(np.sqrt(((e * held.astype(np.float64) ** 2).sum() + 1e-18) / (e.sum() + 1e-18))) if e.sum() > 1e-9 else 1.0
    return out


def _low(x, hz=5000.0):
    from composer import _onepole
    return _onepole(_onepole(x, hz, "lp"), hz, "lp").astype(np.float32)


def _deep(x):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(2, 120.0, "lp", fs=SR, output="sos"), x, axis=0).astype(np.float32)


def calmer(S, drums, others, target, read):
    """The kit's hits not further out than the genre's livelier songs: every hit gives the same share of its tip. read(drums) -> punch of the whole beat, dB."""
    now, at, took = read(drums), times(S, HITS, len(drums)), 0.0
    if now <= target + .3 or len(at) < 8:
        return drums, 0.0
    body = _low(drums)                                                        # (hats lie above it: a kick's tip is eased, the hat on top of it isn't)
    top = _top(body, NEAR * SR)
    high, best = heights(top, at), drums
    for d in (1.0, 2.0, 3.0):
        g = ease(body, at, d, top, high)
        new = (drums + body * (g[:, None] - 1)).astype(np.float32)
        got = read(new)
        if now - got < .2:                                                    # (it is the music that stands out here, not the drums: left as they are)
            break
        now, best, took = got, new, d
        if now <= target + .3:
            break
    return best, took


def steady(drums, squeezed) -> float:
    """One gain instead of a compressor over the kit, dB: as loud as it made the hits, and every hit keeps its place."""
    w = SR // 10
    n = min(len(drums), len(squeezed)) // w * w
    a, b = (np.sqrt(np.square(x[:n], dtype=np.float64).mean(axis=1).reshape(-1, w).mean(axis=1) + 1e-18) for x in (drums, squeezed))
    on = a > .25 * np.percentile(a, 95)
    return float(np.clip(np.median(20 * np.log10(b[on] / a[on])), -6.0, 9.0)) if on.sum() > 5 else 0.0


def loudness(x, weigh) -> float:
    """LUFS, near enough: weighted, the quiet passages left out."""
    w = int(.4 * SR)
    y = np.stack([np.asarray(weigh(x[:, c]), np.float64) for c in (0, 1)], 1)
    e = np.square(y[: len(y) // w * w]).reshape(-1, w, 2).mean(axis=1).sum(axis=1) + 1e-12
    e = e[e > 1e-7 * max(1e-3, e.max())]
    return float(-.691 + 10 * np.log10(e[e > .1 * e.mean()].mean()))


THIN = .08                                                                    # version 71: how much of the beat's low end this may cost at most
SOFTER = 2.0                                                                  # ... and how far under the ceiling the softer kicks stay, dB: with all of it given back 8 of 39 beats had every kick at one height again


def under(S, drums, others, weigh, level=-14.0, ceiling=-2.6, deep=-6.0, tip=9.0, down=2.0, sink=3.0, softer=SOFTER):
    """The beat is finished at one loudness under one ceiling, and its deep end (under 120 Hz) under a lower one of its own. What the kick's hard hits stand over them is taken here, the same
    from every hit: first the deep end's own volume (sink dB at most), then the tips (tip), then the drum's volume (down). So the master has nothing left to flatten: a hard hit ends where
    the limiter would have put it, a softer one stays softer. -> (drums, {drum: [deep, tip, volume]})"""
    took = {}
    both, kicks = times(S, HITS, len(drums)), times(S, ("kick",), len(drums))
    peak = lambda x, at: float(np.percentile(heights(_top(x, .001 * SR), at), 85))
    o_deep = _deep(others)
    for k, at in (("kick", kicks),):                                          # (a snare keeps its life without this: six beats measured. More off the deep end left the kick thin)
        if len(at) < 6:
            continue
        mine = np.zeros(len(drums), np.float32)                               # this drum's time: from its hit to the next one of the other drum
        ends = np.append(both, len(drums))
        for a in at:
            mine[max(0, a - 150): max(a, ends[np.searchsorted(ends, a + int(.031 * SR))] - 150)] = 1.0
        mine = _smooth(mine, int(.006 * SR)).astype(np.float32)[:, None]
        roof = 10 ** ((ceiling - (level - loudness(drums + others, weigh))) / 20)
        whole = drums
        low, room, d = _deep(drums), roof * 10 ** ((deep - ceiling) / 20), 0.0
        alone = peak(o_deep, at)
        while d < sink and peak(o_deep + low * (1 + (10 ** (-d / 20) - 1) * mine), at) > max(room, 1.12 * alone):
            d += .5                                                           # (a bass that fills the deep end by itself is no reason to turn a drum down)
        drums = (drums + low * ((10 ** (-d / 20) - 1) * mine)).astype(np.float32)
        body = _low(drums)
        top = _top(body, NEAR * SR)
        high, best, t, v = heights(top, at), drums, 0.0, 0.0
        for _ in range(4):
            mix = best + others
            over = 20 * np.log10(peak(mix, at) / 10 ** ((ceiling - (level - loudness(mix, weigh))) / 20))
            if over < .3 or t >= tip and v >= down:
                break
            more = min(tip - t, over)
            t, v = t + more, min(down, v + (over - more) * 1.1)
            g = ease(body, at, t, top, high)
            g = (np.ones(len(body), np.float32) if g is None else g) * 10 ** (-v / 20)
            best = (drums + body * ((g - 1)[:, None] * mine)).astype(np.float32)
        if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71:    # a kick that IS the low end is no tip to be taken off: one afro house beat ended at 37% low end, its aim 63%
            share = lambda x: (lambda q: float(np.square(_deep(q), dtype=np.float64).sum() / (np.square(q, dtype=np.float64).sum() + 1e-12)))(x + others)
            was = share(whole)
            h0 = heights(_top(whole, NEAR * SR), at)
            high0 = 20 * np.log10((np.percentile(h0, 85) + 1e-9) / (np.percentile(h0, 15) + 1e-9))
            low_hits = lambda x: float(np.percentile(heights(_top(x, .001 * SR), at), 15))
            alike = high0 < 1.0                                               # (kicks played all alike have no soft ones to press)
            fits = lambda x: alike or 20 * np.log10(low_hits(x) / 10 ** ((ceiling - (level - loudness(x, weigh))) / 20) + 1e-9) <= -softer
            while was - share(best) > THIN and (t > 1.5 or d > .5):           # give back, step by step, first what was taken off the tips
                t_d = (t, d, v)
                if t > 1.5:
                    t, v = t - 1.5, v / 2
                else:
                    d -= .5
                    drums = (whole + low * ((10 ** (-d / 20) - 1) * mine)).astype(np.float32)
                    body = _low(drums)
                    top = _top(body, NEAR * SR)
                    high = heights(top, at)
                g = ease(body, at, t, top, high)
                g = (np.ones(len(body), np.float32) if g is None else g) * 10 ** (-v / 20)
                kept, best = (best, t_d), (drums + body * ((g - 1)[:, None] * mine)).astype(np.float32)
                if not fits(best + others):                                   # (the master would press the soft ones to the hard ones' height: one step back, and there it stays)
                    best, (t, d, v) = kept
                    break
        drums = best
        if d or t or v:
            took[k] = [round(float(q), 1) for q in (d, t, v)]
    return drums, took
