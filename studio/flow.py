"""A beat that flows (version 53): verses of one length, and a groove that is not stopped again and again.

A boom bap beat had verses of 8, 12 and 16 bars and lost its drums five times, twice in the middle of one verse: every part was right by itself, together it stumbled. Each of
the studio's ways to make a verse move (movement.py, rests.py, drum_ways.py, story.py) works without knowing of the others. This file comes last and sees them all.

Arrangement guides (MuseLift, Beats To Rap On, MusicProductionWiki) agree: 16 bars of verse and 8 of hook are where a beat starts, a fill or a drop belongs where a section
changes, and small variations keep the rest alive. So a drop in the middle of a verse is an event: one in a beat, two where the drums themselves are the show."""
import random

SINCE = 53
SHOW = {"trap", "drill", "rage", "plugg", "phonk"}
SIZES = (8, 12, 16)


def even(secs, fb, duration, seed):
    """The same sections, all verses as long as each other (a short last one after the last hook may stay short). secs: [(name, bars you count)]"""
    vs = [i for i, (n, _) in enumerate(secs) if n.startswith("verse")]
    hooks = [i for i, (n, _) in enumerate(secs) if n.startswith("hook")]
    if len(vs) < 2 or not hooks:
        return secs
    tail = vs[-1] if vs[-1] > hooks[-1] and secs[vs[-1]][1] <= 8 else None
    main = [i for i in vs if i != tail]
    had = [secs[i][1] for i in main]
    if len(set(had)) < 2:
        return secs
    r, best = random.Random(f"{seed}:even"), None
    for n in sorted(set(SIZES) | set(had)):
        if not min(had) <= n <= max(had):
            continue
        for j, more in [(None, 0)] + [(i, d) for i in main[1:] for d in (-4, 4) if n + d >= 8]:   # (one verse four bars longer or shorter, when the song's length asks for it)
            out = [(k, n + (more if i == j else 0) if i in main else m) for i, (k, m) in enumerate(secs)]
            first, off = sum(m for _, m in out[:hooks[0]]) * fb, abs(sum(m for _, m in out) * fb - duration)
            cost = off + (300 if off > 18 else 0) + (40 if first < 30 else 0) + (10 if first > 62 else 0) + (14 if n % 8 else 0) + (30 if more else 0) + r.random() * 14
            if best is None or cost < best[0]:
                best = (cost, out)
    return best[1] if best else secs


def holes(S):
    """Where the kick and the snare leave inside a verse: [(first bar, bars, does it lead out of the verse?)]"""
    T, n = S.bar_s, S.n_bars
    pf = max(1, int(round(S.bpm / S.felt)))
    hit = [0] * (n + 1)
    for x in S.drums:
        b = int((x[0] + .03) / T)
        if x[1] in ("kick", "snare", "clap", "rim") and 0 <= b <= n:
            hit[b] += 1
    out = []
    for name, b0, nb in S.sections:
        if not name.startswith("verse") or nb < 4:
            continue
        usual, run = sorted(hit[b0:b0 + nb])[nb // 2], None
        for b in range(b0, b0 + nb + 1):
            gone = b < b0 + nb and hit[b] < .45 * usual
            if gone and run is None:
                run = b
            elif not gone and run is not None:
                out.append((run, b - run, b > b0 + nb - pf))
                run = None
    return out


def mend(S, seed, busy=False):
    """More than a beat can carry: the drums (and the bass that left with them) play on. What stays is the drop at the end of a phrase, far from the others."""
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    for name, b0, nb in S.sections:                                            # a verse of eight bars has no time to lose its kick for two of them
        if name.startswith("verse") and nb <= 8 * pf:
            of = lambda b: [x for x in S.drums if x[1] == "kick" and b * T - .03 <= x[0] < (b + 1) * T - .03]
            for b in range(b0 + 4 * pf, b0 + nb - pf):
                src = of(b - 4 * pf)
                if src and not of(b):
                    S.drums = sorted(S.drums + [(x[0] + 4 * pf * T,) + tuple(x[1:]) for x in src], key=lambda x: x[0])
    all_ = holes(S)
    mid = [h for h in all_ if not h[2]]
    most = 2 if busy else 1
    starts = {b0: (b0, nb) for _, b0, nb in S.sections}
    sec = lambda b: max(x for x in starts if x <= b)
    lead = [h for h in all_ if h[2]]
    r = random.Random(f"{seed}:mend")
    good = lambda h: (sec(h[0]) in {sec(q[0]) for q in lead}, h[1] > 2 * pf, (h[0] + h[1] - sec(h[0])) // pf % 8 != 0, (h[0] + h[1] - sec(h[0])) // pf % 4 != 0, r.random())
    keep, had = [], set()
    for h in sorted(mid, key=good):
        if len(keep) < most and sec(h[0]) not in had and not (sec(h[0]) in {sec(q[0]) for q in lead} and not busy):   # (never two in one verse)
            keep.append(h)
            had.add(sec(h[0]))
    bad = {b for h in mid if h not in keep for b in range(h[0], h[0] + h[1])}
    empty = {b for h in all_ for b in range(h[0], h[0] + h[1])}
    done = 0
    for b in sorted(bad):
        b0, nb = starts[sec(b)]
        last = b0 + nb - pf                                                    # (the last bar turns to the next section: not one to copy)
        can = [q for q in range(b0, last) if q not in empty]
        if not can:
            continue
        src = min(can, key=lambda q: ((q - b) % (2 * pf) != 0, abs(q - b)))
        a, e, go = src * T - .03, (src + 1) * T - .03, (b - src) * T
        here = lambda x: b * T - .03 <= x[0] < (b + 1) * T - .03
        S.drums = sorted([x for x in S.drums if not here(x)] + [(x[0] + go,) + tuple(x[1:]) for x in S.drums if a <= x[0] < e], key=lambda x: x[0])
        bass = S.notes.get("bass") or []
        same = [q for q in can if S.chords[q] == S.chords[b]] if b < len(S.chords) else []
        if same and sum(here(x) for x in bass) * 2 < sum(a <= x[0] < e for x in bass):
            q = min(same, key=lambda q: ((q - b) % (2 * pf) != 0, abs(q - b)))
            S.notes["bass"] = sorted([(x[0], x[1], min(x[2], b * T - x[0] - .01), x[3]) + tuple(x[4:]) if x[0] < b * T - .03 < x[0] + x[2] else x for x in bass if not here(x)]
                                     + [(x[0] + (b - q) * T,) + tuple(x[1:]) for x in bass if q * T - .03 <= x[0] < (q + 1) * T - .03], key=lambda x: x[0])
        done += 1
    S.design["mended"] = done
    return f"the groove runs through where it would have stopped once too often ({done})" if done else ""
