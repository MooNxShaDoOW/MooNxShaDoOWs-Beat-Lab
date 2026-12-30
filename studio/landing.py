"""Version 67: a hook lands, it doesn't jump.

Crash, kick, bass and every melodic part start together on a hook's first beat, right after a bar that had thinned out: in eight finished beats of eight genres that beat came
4 to 14 dB over the bar before it, and the hook itself 2 to 3 dB over the verse (a hook is fuller, not louder).
Nothing is squeezed here: the volume is set lower where the hook starts and comes back within a bar, the way a hand on a fader does it. Every hook of a beat gets the same move.

    gain(S, mix, weigh) -> (gain over time (n,) or None, what was done)"""
import numpy as np

SR = 44100
FIRST = 2.0        # dB: the first beat over the first beats of the hook's other bars, before the master (it takes about half of that; 1.0 left the hook's start weaker than its other bars)
OVER = 2.0         # dB: the hook over the verses
FIRST_68 = 1.5     # dB: from version 68 on. In a gentle genre the master takes nothing of it: an r&b hook came out 1.9 dB over, too much in one ear
STEP = 4.0         # dB: the first beat over the loudest first beat of the four bars before it (a bar left empty before a drop is no measure)
MOST = 4.0         # dB: never more than this


def _db(p):
    return 10 * np.log10(np.maximum(p, 1e-12))


def _struck(S, i) -> bool:
    """Does a kick land on this bar's first beat?"""
    t = i * S.bar_s
    return any(h[1] == "kick" and -.03 < h[0] - t < .06 * S.bar_s for h in getattr(S, "drums", None) or [])


def read(S, mix, weigh):
    """-> [{at, bars, first, over, step}] for every hook, dB; each ear by itself, the louder one counts (somebody listens with one earpiece)."""
    bar = S.bar_s * SR
    pw = np.stack([np.square(np.asarray(weigh(mix[:, c]), np.float64)) for c in (0, 1)], 1)
    sums = np.concatenate([np.zeros((1, 2)), np.cumsum(pw, axis=0)])
    n = len(mix)

    def lv(a, b):
        a, b = max(0, int(a)), min(n, int(b))
        return _db((sums[b] - sums[a]) / (b - a)) if b - a > 400 else np.full(2, -99.0)
    beat = lambda i: lv(i * bar, (i + .25) * bar)
    verse = [lv(b * bar, (b + k) * bar) for name, b, k in S.sections if name.startswith("verse")]
    out = []
    prev = ""
    for name, b, k in S.sections:
        was, prev = prev, name
        if not name.startswith("hook") or k < 4 or (b + 2) * bar > n:
            continue
        like = range(1, k)
        if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71 and _struck(S, b):   # like with like: where the kick skips every other bar the empty ones were the
            like = [i for i in like if _struck(S, b + i)] or like                              # measure, and a pluggnb hook 1 dB over its other hits was set 6 dB lower
            like = like if len(like) >= 3 else range(1, k)
        one, rest = beat(b), np.median([beat(b + i) for i in like], axis=0)
        before = [beat(b - i) for i in range(1, 5) if b - i >= 0] if was.startswith(("verse", "hook")) else []   # (out of a quiet intro or a break it is meant to open up)
        before = [q for q in before if q.max() > -45]
        out.append({"at": b, "bars": k, "first": float((one - rest).max()), "over": float((lv(b * bar, (b + k) * bar) - np.mean(verse, axis=0)).max()) if verse else 0.0,
                    "step": float((one - np.max(before, axis=0)).max()) if before else 0.0})
    return out


MOST_68 = 6.0      # dB: a lo-fi hook began 5.5 dB over its other bars and 4 dB was not enough; it only ever comes down to level with them


OVER_71 = 1.5      # dB: the last limiter lifts a hook by up to .8 dB more than the verses
MOST_71 = 7.5      # dB: a jazz rap hook still began 2 dB over its other bars with 6 dB off


FIRST_72 = 1.2     # dB: a phonk hook set to 1.5 came out of the master at 1.9
MOST_72 = 9.0      # dB: ... it began 9 dB over its other bars, and 7.5 off left it there


def gain(S, mix, weigh):
    H = read(S, mix, weigh)
    if not H:
        return None, {}
    mid = lambda k: float(np.median([h[k] for h in H]))
    v71 = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71
    down = float(np.clip(mid("over") - (OVER_71 if v71 else OVER), 0.0, 2.0))                       # the whole hook
    first, most = (FIRST_68, MOST_68) if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 68 else (FIRST, MOST)
    most = MOST_71 if v71 else most
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 72 and not S.replay.get("era"):
        first, most = FIRST_72, MOST_72
    soft = float(np.clip(max(mid("first") - first, mid("step") - down - STEP), 0.0, most - down))
    if down < .2 and soft < .2:
        return None, {}
    n, bar = len(mix), S.bar_s * SR
    g = np.zeros(n)
    for h in H:
        a, b = int(h["at"] * bar), min(n, int((h["at"] + h["bars"]) * bar))
        g[a:b] = -down
        w = min(int(bar), b - a)
        q = int(bar / 4)                                                      # the first beat stays down, then it comes back by the end of the bar
        curve = np.ones(w)
        curve[q:] = .5 + .5 * np.cos(np.linspace(0, np.pi, max(1, w - q)))
        g[a:a + w] -= soft * curve[:w]
    w = int(.012 * SR)
    c = np.cumsum(np.concatenate([[0.0], np.pad(g, (w - 1, 0), "edge")]))
    ahead = int(.014 * SR)                                                    # (down before the first hit is there)
    g = np.append(((c[w:] - c[:-w]) / w)[ahead:], np.full(min(ahead, n), g[-1]))[:n]
    return (10 ** (g / 20)).astype(np.float32), {"first": round(soft, 1), "hook": round(down, 1)}
