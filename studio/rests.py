"""24 Dec, variety 29 (MooNxShaDoOW on a g-funk beat: "was that drums that was playing constantly ?"): the drums rest and come back.

Measured: in 48% of 264 beats, in every genre, the hats ran more than a minute without one empty bar (g-funk 148 s), the kick two minutes.
What several sources agree on (the same ones as carry.py, and the CUNY study of form in hip-hop): sections are made by taking parts away and
bringing them back, most often the hats, every 4 or 8 bars, and just before a new section.

A rest is one or two bars you count; the snare always stays, so the beat never falls apart. The first four bars of a verse and the start of a hook
are never touched, and a hook's rest is the same in every hook (same_hooks runs after this)."""
import random

HAT = ("hat", "ohat")
#         longest hat run (s), chance of a rest in a verse, two bars instead of one, chance the kick leaves before a hook
WAY = {"trap": (36, .85, .5, .45), "drill": (36, .85, .5, .4), "phonk": (32, .85, .5, .5), "rage": (32, .8, .4, .5), "plugg": (40, .8, .5, .3),
       "hip hop": (40, .75, .35, .35), "boom bap": (44, .7, .25, .35), "pop": (34, .85, .5, .5), "r&b": (42, .75, .4, .25), "lo-fi": (48, .6, .25, .15),
       "g-funk": (44, .7, .2, .2)}


def _run(S, bars):
    """The longest stretch of bars with hats: (first, count)."""
    best, a = (0, 0), None
    for b in range(S.n_bars + 1):
        if b in bars and b < S.n_bars:
            a = b if a is None else a
        elif a is not None:
            if b - a > best[1]:
                best = (a, b - a)
            a = None
    return best


def play(S, seed, feel=None):
    F = feel or {}
    if F.get("drums") == "strict" or F.get("drum_variety") == "same":         # his choice: the drums stay as they are
        return []
    r = random.Random(f"{seed or 1}:rests")
    limit, chance, two, drop = WAY.get(S.genre) or WAY["hip hop"]
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    ear = lambda t: int(t / T + 0.03)
    said, out, soft = [], set(), set()                                        # bars without hats; ... whose last beat leads back in
    has = lambda: {ear(t) for t, p, _ in S.drums if p in HAT} - out
    secs = [(n.rstrip("0123456789"), b0, nb) for n, b0, nb in S.sections]
    for i, (k, b0, nb) in enumerate(secs):
        n = nb // pf                                                          # bars you count
        if k != "verse" or n < 6 or r.random() > chance:
            continue
        w = 2 if n >= 8 and r.random() < two else 1
        to_hook = i + 1 < len(secs) and secs[i + 1][1] == b0 + nb and secs[i + 1][0] == "hook"
        ways = [4 * j for j in range(1, n // 4)] + ([n - w] if to_hook else []) # where a new four starts, or right before the hook
        at = r.choice(ways or [n - w])
        rest = set(range(b0 + at * pf, min(b0 + nb, b0 + (at + w) * pf)))
        near = set(range(min(rest) - pf, max(rest) + pf + 1))
        if not (near - rest) & set(range(S.n_bars)) <= has() | (set(range(b0 + nb, b0 + nb + pf)) if to_hook else set()) or not rest & has():
            continue                                                          # (he already rests here: two gaps in a row is a hole)
        out |= rest
        if len(rest) > 1 and r.random() < 0.6:
            soft.add(max(rest))
        said.append("hats out before the hook" if at == n - w and to_hook else "hats out in the verse")
    hook1 = next(((b0, nb) for k, b0, nb in secs if k == "hook"), None)
    for _ in range(12):                                                       # still too long a stretch: one bar, at the end of a four
        a, m = _run(S, has())
        if m * T <= limit:
            break
        spots = []
        for k, b0, nb in secs:
            if k in ("hook", "verse", "bridge") and (k != "hook" or not hook1 or b0 == hook1[0]):
                for j in range(4, nb // pf + 1, 4):
                    b = b0 + (j - 1) * pf
                    if a < b < a + m - pf and b not in out:
                        spots.append(b)
        if not spots and hook1 and a >= sum(hook1):                           # the run lives in a later hook: its place in the first one
            for k, b0, nb in secs:
                if k == "hook" and b0 < a + m and b0 + nb > a:
                    spots = [hook1[0] + j * pf - pf for j in range(4, min(nb, hook1[1]) // pf + 1, 4) if a < b0 + j * pf - pf < a + m - pf and hook1[0] + j * pf - pf not in out]
                    if spots:
                        break
        if not spots:                                                         # (the run lives in a later hook: rest in the first one, they are the same)
            if hook1 and hook1[1] // pf >= 4 and not any(hook1[0] <= b < sum(hook1) for b in out):
                spots = [hook1[0] + (min(hook1[1] // pf, 4) - 1) * pf]
            else:
                break
        mid = a + m / 2
        b = min(spots, key=lambda x: abs(x - mid) + r.random() * 2 * pf)
        new = set(range(b, b + pf))
        if hook1 and hook1[0] <= b < sum(hook1):                              # every hook gets it
            for k, b0, nb in secs:
                if k == "hook":
                    new |= {b0 + (x - hook1[0]) for x in new if hook1[0] <= x < sum(hook1) and x - hook1[0] < nb}
        out |= new
        said.append("a bar without hats at the end of a four")
    keep = lambda t, p, v: not ((p in HAT or p in ("rim", "perc") and v < 0.5) and ear(t) in out and not (ear(t) in soft and t - ear(t) * T > 0.74 * T))
    S.drums = [n for n in S.drums if keep(*n[:3])]                            # (a soft rim alone, without the hats around it, sounds like a mistake)
    kicks = set()
    vs = {b for k, b0, nb in secs if k == "verse" for b in range(b0, b0 + nb)}
    per = {}
    for t, p, _ in S.drums:
        if p == "kick":
            per[ear(t)] = per.get(ear(t), 0) + 1
    room = lambda: sum(per.get(b, 0) <= 1 or b in {x for x, _ in kicks} for b in vs) < 0.17 * len(vs)   # the kick carries the verse: no more than that
    for i, (k, b0, nb) in enumerate(secs[:-1]):                               # the floor goes for a moment, so the hook lands
        if k in ("verse", "bridge") and secs[i + 1][0] == "hook" and nb >= 4 * pf and r.random() < drop and room():
            kicks.add((b0 + nb - 1, 0.45 if pf == 1 else 0.0))
    for b in sorted(out):                                                     # now and then the whole kit but the snare goes with the hats
        if room() and b - pf not in out and not any(b0 <= b < b0 + nb for k, b0, nb in secs if k == "hook") and r.random() < drop:
            kicks |= {(b + j, 0.0) for j in range(pf) if b + j in out}
    held = lambda: {ear(t) for t, p, _ in S.drums if p == "kick"} - {b for b, _ in kicks}
    for _ in range(4):                                                        # two minutes of kick without a breath: half a bar, at the end of a four
        a, m = _run(S, held())
        spots = [b0 + j * pf - 1 for k, b0, nb in secs if k in ("verse", "bridge") for j in range(4, nb // pf + 1, 4) if a < b0 + j * pf - 1 < a + m - 1]
        if m * T <= 1.8 * limit or not spots or not room():
            break
        kicks.add((min(spots, key=lambda x: abs(x - a - m / 2)), 0.45 if pf == 1 else 0.0))
        said.append("the kick breathes at the end of a four")
    if kicks:
        gone = lambda t: any(b == ear(t) and t - b * T >= x * T - 0.03 for b, x in kicks)
        S.drums = [n for n in S.drums if not (n[1] == "kick" and gone(n[0]))]
        said.append("the kick leaves right before a hook")
    S.design["rests"] = {"hats": sorted(out), "kick": sorted(b for b, _ in kicks), "longest": round(_run(S, has())[1] * T)}
    return list(dict.fromkeys(said))


def say(S, said):
    return f"drums rest and return: {', '.join(said)}" if said else ""


# 2/4  This file is mostly silence. It is the best player in the room.
#      The next note is where a finger decides how hard to press.
