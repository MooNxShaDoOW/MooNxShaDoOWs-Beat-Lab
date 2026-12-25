"""The last touch (23 Dec 2026, variety 22). MooNxShaDoOW: "Refine everything take time insure quality and human feel".

What was measured on new beats before this file: every kick was as strong as the last one (6% apart), hats and bass played 85-90% of their bars as exact
copies, each player wandered off the beat on his own with random slips, and the drums didn't wander at all. People don't play like that:
  - time DRIFTS: a slip carries on into the next notes for seconds. Listeners prefer that kind of drift to random slips (Hennig et al. 2011, below)
  - a band drifts TOGETHER. The foot and the bass are one; the snare has its place (a hair late when it's laid back); each player adds a little of his own
  - a foot has weight: the one is the strongest, the hit that leads into another is lighter
  - somebody who plays a loop for three minutes turns its end around now and then - the bass goes home another way, the hat hand skips or doubles a stroke
How much is the genre's: trap, drill, rage and dance music are programmed, so they stay tight (about 1 ms); lo-fi and boom bap lean. The Mixer's
Human feel (tight / natural / loose) scales it. Hook 1 is touched once and the other hooks are its copies, so every hook is still the same hook.
Sources: https://doi.org/10.1371/journal.pone.0026457 (drift), https://pmc.ncbi.nlm.nih.gov/articles/PMC4454559/ (hi-hat strength drifts too),
https://www.musicradar.com/tuition/tech/how-to-program-realistic-drum-parts-humanising-and-variation-607733 (accents, push and pull)."""
import bisect
import math
import random

#  (the band's drift, each player's own drift: ms, one standard deviation), (how late the snare may sit, ms)
FEEL = {"trap": (.9, .6, (0, 2)), "drill": (.9, .6, (0, 2)), "rage": (.7, .5, (0, 1)), "phonk": (1.0, .7, (0, 2)), "plugg": (1.6, 1.0, (0, 4)), "pop": (1.2, .9, (0, 3)),
        "g-funk": (2.4, 1.5, (2, 7)), "hip hop": (2.2, 1.5, (2, 7)), "r&b": (2.4, 1.6, (3, 9)), "boom bap": (2.8, 1.9, (3, 9)), "lo-fi": (3.8, 2.4, (4, 12))}
STYLE_FEEL = {"dance pop": (.6, .4, (0, 1)), "synth-pop": (.7, .5, (0, 1)), "neo soul": (3.2, 2.2, (5, 12)), "jazz rap": (3.0, 2.2, (4, 10)), "jazzhop": (4.0, 2.6, (5, 12)),
              "trap soul": (1.4, 1.0, (1, 4)), "drift phonk": (.6, .4, (0, 1)), "new jack swing": (1.4, 1.0, (0, 3)), "modern west coast": (1.2, .8, (0, 3)), "new orleans bounce": (1.2, .8, (0, 2)),
              "house": (.6, .5, (0, 3)), "deep house": (.8, .7, (1, 5)), "tech house": (.5, .4, (0, 1)), "afro house": (.7, 1.0, (0, 2))}
FOOT, HANDS, STICK = ("kick",), ("snare", "clap", "rim", "crash"), ("hat", "ohat")


def pink(r, n):
    """n steps of 1/f drift, mean 0, deviation 1: slow swings with smaller, quicker ones on top."""
    rows, x = [r.gauss(0, 1) for _ in range(9)], []
    for i in range(n):
        for k in range(9):
            if i % (1 << k) == 0:
                rows[k] = r.gauss(0, 1)
        x.append(sum(rows))
    m = sum(x) / max(1, n)
    s = math.sqrt(sum((v - m) ** 2 for v in x) / max(1, n)) or 1.0
    return [max(-2.2, min(2.2, (v - m) / s)) for v in x]


def comp(S, seed):
    """The chord player listens to where he is in the song (variety 23). Measured 23 Dec: a piano played the same 12 notes in every bar of a beat, verse,
    hook and bridge - the biggest reason beats felt flat. Under a verse he now plays less and lets it ring; the hook has the whole figure."""
    ns = sorted(S.notes.get("chords") or [], key=lambda n: n[0])
    if not ns or ((getattr(S, "design", None) or {}).get("keys") or {}).get("way") in ("line", "comp"):   # (keys.py wrote where he plays)
        return []
    r, bar, s16 = random.Random(f"{seed or 1}:comp"), S.bar_s, S.bar_s / 16
    art = dict(((getattr(S, "art", None) or {}).get("chords")) or {})
    short = (getattr(S, "design", None) or {}).get("chords") == "stabs"
    keep = r.choice(((0,), (0, 6), (0, 10), (0, 8), (0, 7)))                  # where he still plays in a verse bar (16ths; the nearest strikes he has)
    late = r.random() < .6                                                    # from the second half of a verse he adds one again
    win = []
    for name, b0, nb in S.sections:
        k = name.rstrip("0123456789")
        if k in ("verse", "bridge"):
            win += [(b, k, (b - b0) >= nb / 2) for b in range(b0, b0 + nb)]
    out, n_, done = [], 0, set()
    carry_ = None
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 28:
        import carry as carry_
        if ((getattr(S, "design", None) or {}).get("carry") or {}).get("way", "switch") == "switch":
            carry_ = None
    bars = {}
    for x in ns:
        bars.setdefault(int((x[0] + .04) / bar), []).append(x)
    where = {b: (k, half) for b, k, half in win}
    for b, g in bars.items():
        if b not in where:
            out += g
            continue
        k, half = where[b]
        if carry_ and carry_.keeps(S, b):                                     # variety 28: after the intro its loop goes on
            out += g
            continue
        hits = []                                                             # the strikes of this bar: notes within 45 ms are one hand
        for x in g:
            if hits and x[0] - hits[-1][0][0] < .045:
                hits[-1].append(x)
            else:
                hits.append([x])
        end = max(b * bar + bar, max(x[0] + x[2] for x in g))
        if carry_ and len(hits) >= 3 and max(len(h) for h in hits) == 1:       # ... and a rolled figure stays a rolled figure, softer
            out += [(x[0], x[1], x[2], x[3] * .92) + tuple(x[4:]) for x in g]
            continue
        if len(hits) >= 3 and max(len(h) for h in hits) == 1 and len({x[1] for x in g}) == len(g):   # a chord broken note by note -> laid down at once
            if half and late:
                out += g
                continue
            t0 = hits[0][0][0]
            for i, x in enumerate(sorted(g, key=lambda n: n[1])):
                t = t0 + i * .011
                a = dict(art.get(round(x[0], 3)) or {})
                d = max(.2, end - t - .03)
                if a:
                    a.update({"cut": d + .05} if "cut" in a else {})
                    art[round(t, 3)] = a
                out.append((t, x[1], d, x[3] * .96) + tuple(x[4:]))
            n_ += 1
        elif len(hits) >= 3:
            want = keep + ((min(14, keep[-1] + 5),) if half and late else ())
            ks = sorted({min(range(len(hits)), key=lambda i: abs((hits[i][0][0] - b * bar) / s16 - w)) for w in want})
            if len(ks) >= len(hits):
                out += g
                continue
            for q, i in enumerate(ks):
                stop = hits[ks[q + 1]][0][0] if q + 1 < len(ks) else end
                for x in hits[i]:
                    d = x[2] if short else max(x[2], min(stop - x[0] - .03, x[2] * 4))
                    a = art.get(round(x[0], 3))
                    if a and "cut" in a:
                        art[round(x[0], 3)] = dict(a, cut=max(a["cut"], d + .03))
                    out.append((x[0], x[1], d, x[3]) + tuple(x[4:]))
            n_ += 1
        else:
            out += g
    if n_ < 4:
        return []
    S.notes["chords"] = sorted(out, key=lambda n: n[0])
    if art:
        S.art = dict(S.art, chords=art)
    return ["the chords play less under the verses and open up in the hook"]


def ground(S):
    """A bass guitar, upright or synth bass belongs under everyone (variety 23): lines written an octave too high left boom bap with half the low end of
    its records, whatever the mix did. The whole line goes down when it fits the instrument."""
    ns = S.notes.get("bass") or []
    if not ns or S.inst.get("bass") in (None, "808"):
        return False
    m = sorted(n[1] for n in ns)
    if m[len(m) // 2] <= 42 or sum(x - 12 >= 28 for x in m) < .75 * len(m):
        return False
    S.notes["bass"] = [(n[0], n[1] - 12 if n[1] - 12 >= 28 else n[1]) + tuple(n[2:4]) + tuple((None if q is None else q - 12 if q - 12 >= 28 else q) for q in n[4:5]) + tuple(n[5:]) for n in ns]
    return True


def turns(S, seed):
    """The ends of phrases: the bass and the hat hand don't play the same bar for three minutes. -> what was done, in words"""
    r = random.Random(f"{seed or 1}:turns")
    bar, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    ph, s16, said = 4 * pf, S.bar_s / 16, []
    half = 4 if pf > 1 and r.random() < .7 else ph                            # (slow-counted beats: 8 bars is a long time - most turn every 4)
    ends = [(b0 + e - 1, n.rstrip("0123456789"), e // half) for n, b0, nb in S.sections if n[:4] in ("vers", "hook") for e in range(half, nb + 1, half)]
    slot = lambda t: round((t % bar) / s16)
    shut = {b0 + nb - 1 for _, b0, nb in S.sections}                          # a section's last bar may hold the silence before a hook: nothing is added there
    bass = sorted(S.notes.get("bass") or [], key=lambda n: n[0])
    if bass and ends and not (getattr(S, "design", None) or {}).get("own_bass"):
        lo, hi = (24, 40) if S.inst.get("bass") == "808" else (28, 52)
        ways = r.sample(("octave", "rest", "walk", "double"), 2)
        n_, used = 0, set()
        for b, kind, k in ends:
            for way in [ways[k % 2], ways[(k + 1) % 2]] + [w for w in ("double", "walk", "octave") if w not in ways]:
                if way in ("double", "walk") and b in shut:
                    continue
                if _turn(S, bass, b, way, lo, hi):
                    n_ += 1
                    used.add(way)
                    break
        S.notes["bass"] = sorted(bass, key=lambda n: n[0])
        if n_:
            said.append(f"the bass turns around at the end of {n_} phrases ({' / '.join({'octave': 'an octave up', 'rest': 'a rest', 'walk': 'a step into the next chord', 'double': 'one more note'}[w] for w in sorted(used))})")
    # the hat hand
    ways, n_ = r.sample(("skip", "double", "early"), 2), 0
    if any(p == "hat" for _, p, _ in S.drums):
        D, sw = list(S.drums), float(getattr(S, "swing", 0) or 0)
        for b, kind, k in ends:
            h = sorted(x for x in D if x[1] == "hat" and b * bar - .02 <= x[0] < (b + 1) * bar - .02)
            other = [x[0] for x in D if x[1] in ("ohat", "crash", "rim", "perc") and b * bar <= x[0] < (b + 1) * bar]
            if len(h) < 3 or any(q[0] - p[0] < .8 * s16 for p, q in zip(h, h[1:])):     # few strokes, or a roll is there: leave it
                continue
            way = ways[(k + (kind == "hook")) % 2]
            last = h[-1]
            if way == "skip":
                D.remove(h[-1] if slot(last[0]) % 4 else h[-2])
            elif b in shut:
                continue
            else:
                st = 15 if way == "double" else 13
                t = b * bar + (st + sw * .5) * s16
                if any(abs(t - q) < .8 * s16 for q in other + [x[0] for x in h]):
                    continue
                D.append((t, "hat", last[2] * .62))
            n_ += 1
        S.drums = sorted(D, key=lambda n: n[0])
        if n_:
            said.append(f"the hat hand {' or '.join({'skip': 'leaves a stroke out', 'double': 'adds a soft pickup', 'early': 'adds a soft extra stroke'}[w] for w in ways)} at phrase ends ({n_})")
    return said


def _turn(S, bass, b, way, lo, hi):
    """One phrase end (bar b) played another way. -> True when it was possible"""
    bar, s16 = S.bar_s, S.bar_s / 16
    t0, t1 = b * bar - .03, (b + 1) * bar - .03
    i = [j for j, x in enumerate(bass) if t0 <= x[0] < t1]
    nx = next((x for x in bass if x[0] >= t1), None)
    if not i or nx is None or nx[0] - t1 > bar:
        return False
    j = i[-1]
    x = bass[j]
    slot = round((x[0] % bar) / s16) % 16
    if len(x) > 4 and x[4] is not None:                                       # it already slides into the next phrase
        return False
    if way == "octave" and slot >= 6 and lo <= x[1] + 12 <= hi:
        bass[j] = (x[0], x[1] + 12, min(x[2], 2.5 * s16), x[3] * .86) + tuple(x[4:])
        return True
    if way == "rest" and len(i) >= 3 and slot >= 8:
        bass.pop(j)
        y = bass[j - 1]
        if len(y) < 5 or y[4] is None:
            bass[j - 1] = y[:2] + (min(y[2] * 1.4, nx[0] - y[0] - s16),) + tuple(y[3:])
        return True
    if way in ("walk", "double") and b + 1 < S.n_bars:
        t = (b + 1) * bar - (2 if way == "walk" else 3) * s16
        deg = _step_to(S, nx[1], x[1]) if way == "walk" else x[1]
        if t - x[0] >= 1.6 * s16 and nx[0] - t > s16 and deg is not None and lo <= deg <= hi:
            bass[j] = x[:2] + (min(x[2], t - x[0] - .02),) + tuple(x[3:])
            bass.insert(j + 1, (t, deg, min(1.7 * s16, nx[0] - t - .02), x[3] * .8) + ((None,) if len(x) > 4 else ()))
            return True
    return False


def _step_to(S, target, here):
    """The scale note next to where the bass is going, on the side it comes from."""
    pcs = {n[1] % 12 for p in ("lead", "chords", "bass", "pad") for n in S.notes.get(p) or []}
    side = 1 if here > target else -1
    return next((target + side * d for d in (2, 1) if (target + side * d) % 12 in pcs), None)


def revoice(S, seed):
    """When the loop comes round again under a verse, the hands don't have to land on the same keys: the second time the top note goes under the others
    (darker, further from the voice); the hook gets the first way back."""
    ns = sorted(S.notes.get("chords") or [], key=lambda n: n[0])
    if not ns:
        return []
    import instrument_book as IB
    lo = max(48, (IB.entry(S.inst.get("chords")) or {}).get("lo", 48))
    r, pf = random.Random(f"{seed or 1}:revoice"), max(1, int(round(S.bpm / S.felt)))
    if r.random() < .25:
        return []
    blk, win, n_ = 8 if pf > 1 else 4, [], 0
    for name, b0, nb in S.sections:
        if name.startswith("verse"):
            win += [((b0 + a) * S.bar_s - .04, (b0 + min(nb, a + blk)) * S.bar_s - .04) for a in range(blk, nb, 2 * blk)]
    inside = lambda t: any(a <= t < b for a, b in win)
    groups, out = {}, []
    for x in ns:
        if inside(x[0]):
            t0 = next((t for t in groups if 0 <= x[0] - t < .05), None)
            groups.setdefault(x[0] if t0 is None else t0, []).append(x)
        else:
            out.append(x)
    for t, g in groups.items():
        top = max(g, key=lambda n: n[1])
        low = min(n[1] for n in g)
        if len({n[1] for n in g}) >= 3 and top[1] - 12 >= lo and top[1] - 12 not in [n[1] for n in g] and all(abs(top[1] - 12 - n[1]) > 2 for n in g) and low - (top[1] - 12) <= 9:
            g = [n if n is not top else (n[0], n[1] - 12) + tuple(n[2:]) for n in g]
            n_ += 1
        out += g
    S.notes["chords"] = sorted(out, key=lambda n: n[0])
    return [f"the chords change their voicing when the loop returns ({n_})"] if n_ >= 3 else []


def open_up(S, x, onepole, sr, much=1.0):
    """The producer's hand on the filter: chords, pads and lines start a verse darker and open toward the hook; the hook is wide open. More movement
    without getting louder (his rule: a hook lifts, it isn't loud). x: the part, float32 stereo."""
    import numpy as np
    r = random.Random(f"{getattr(S, 'seed', 1) or 1}:open")
    deep = much * r.uniform(.6, .9) * {"lo-fi": .7, "boom bap": .8, "r&b": .8}.get(S.genre, 1.0)
    way = r.choice(("long", "long", "late"))                                  # opens over the whole verse / only in its last bars
    pts = []
    for name, b0, nb in S.sections:
        k, a, b = name.rstrip("0123456789"), b0 * S.bar_s, (b0 + nb) * S.bar_s
        lead_in = min(4 * S.bar_s, (b - a) / 2)
        if k == "hook":
            pts += [(a, 1.0), (b - .05, 1.0)]
        elif k == "intro":
            pts += [(a, 1 - .7 * deep), (b - .05, 1 - .45 * deep)]
        elif k == "outro":
            pts += [(a, .9), (b, 1 - deep)]
        else:
            low = 1 - deep * (.85 if k == "verse" else 1.0)
            pts += [(a, low), (b - (lead_in if way == "late" else 0) - .06, low + (.0 if way == "late" else .6 * (1 - low))), (b - .05, low + .75 * (1 - low))]
    pts.sort()
    w = np.interp(np.arange(0, len(x), 64) / sr, [p[0] for p in pts], [p[1] for p in pts])
    w = np.interp(np.arange(len(x)), np.arange(0, len(x), 64), np.convolve(np.pad(w, 24, mode="edge"), np.ones(49) / 49, "valid")).astype(np.float32)[:, None]   # (70 ms: never a click)
    dark = onepole(onepole(x, 1000.0, "lp"), 1900.0, "lp")
    return (x * w + dark * (1 - w)).astype(np.float32)


def weight(S, r, k):
    """The foot. Same loudness over the beat, but not the same every time."""
    kick = sorted((n for n in S.drums if n[1] == "kick"), key=lambda n: n[0])
    if len(kick) < 8:
        return
    s16, dr = S.bar_s / 16, pink(r, len(kick))
    out = {}
    for i, (t, p, v) in enumerate(kick):
        q = round((t % S.bar_s) / s16) % 16
        w = 1.0 if q == 0 else .95 if q == 8 else .93 if q % 4 == 0 else .87
        if i + 1 < len(kick) and kick[i + 1][0] - t < 1.6 * s16 and q % 4:
            w *= .88                                                          # it leads into the next one
        out[i] = max(.05, v * (1 - (1 - w) * k) * (1 + .035 * k * dr[i]))
    e = math.sqrt(sum(n[2] ** 2 for n in kick) / max(1e-9, sum(v * v for v in out.values())))
    S.drums = sorted([n for n in S.drums if n[1] != "kick"] + [(n[0], "kick", min(1.0, out[i] * e)) for i, n in enumerate(kick)], key=lambda n: n[0])


def play(S, seed):
    """Drift, weight and the snare's place, for the whole band at once. Notes keep their techniques (S.art goes by the note's time)."""
    mode = getattr(S, "player_mode", "natural")
    k = {"tight": .4, "loose": 1.8}.get(mode, 1.0)
    band, own, snare = STYLE_FEEL.get((getattr(S, "design", None) or {}).get("style") or "") or FEEL.get(S.genre) or FEEL["hip hop"]
    r = random.Random(f"{seed or 1}:touch")
    s16 = S.bar_s / 16
    n = int(S.n_bars * 16) + 40
    def line(sd):
        x = pink(r, n)
        return lambda t: sd * k / 1000 * (lambda i, f: x[i] + (x[min(n - 1, i + 1)] - x[i]) * f)(min(n - 1, max(0, int(t / s16))), (t / s16) % 1.0)
    all_, foot, hands, stick = line(band), line(own * .5), line(own * .8), line(own)
    late = r.uniform(*snare) / 1000 * k
    own_l = {p: line(own) for p in ("lead", "counter", "arp", "chords", "double", "pad")}
    weight(S, r, min(1.3, k ** .5))
    kicks = sorted(t for t, p, _ in S.drums if p == "kick")
    def drum(t, p):
        g = round(t / (s16 / 4)) * s16 / 4                                    # what is hit together moves together
        return max(0.0, t + all_(g) + (foot(g) if p in FOOT else stick(g) if p in STICK else hands(g) + (late if p in ("snare", "clap") else 0.0)))
    S.drums = sorted(((drum(t, p), p, v) for t, p, v in S.drums), key=lambda x: x[0])
    S.art = {p: dict(a) for p, a in (getattr(S, "art", None) or {}).items()}
    for p in list(S.notes):
        ns = S.notes.get(p) or []
        if not ns:
            continue
        art, new, arts = S.art.get(p) or {}, [], {}
        for x in ns:
            t = x[0]
            if p == "bass":                                                   # the bass sits on the foot
                i = bisect.bisect_left(kicks, t)
                near = min((kicks[j] for j in (i - 1, i) if 0 <= j < len(kicks)), key=lambda q: abs(q - t), default=None)
                g = round((near if near is not None and abs(near - t) < .035 else t) / (s16 / 4)) * s16 / 4
                t2 = max(0.0, t + all_(g) + foot(g))
            else:
                g = round(t / s16) * s16                                      # a chord moves as one hand
                t2 = max(0.0, t + all_(g) + own_l[p](g)) if p in own_l else t
            a = art.get(round(t, 3))
            if a:
                arts[round(t2, 3)] = a
            new.append((t2,) + tuple(x[1:3]) + (min(1.0, x[3]),) + tuple(x[4:]))
        S.notes[p] = sorted(new, key=lambda x: x[0])
        if art:
            S.art[p] = arts
    S.touch = {"band_ms": round(band * k, 1), "snare_ms": round(late * 1000, 1), "turns": getattr(S, "turned", [])}


def carry_art(S, src, moves):
    """Hook 1's techniques for its copies: the pedal, the vibrato, the lifted finger. (Found 23 Dec: only 18% of the notes in hooks 2 and 3 had theirs.)
    src: (start, end) of hook 1; moves: [(seconds later, end of that hook)]"""
    for p, a in (getattr(S, "art", None) or {}).items():
        mine = [(n[0], a.get(round(n[0], 3))) for n in S.notes.get(p) or [] if src[0] <= n[0] < src[1]]
        for dt, end in moves:
            for t, x in mine:
                if x and t + dt < end:
                    a[round(t + dt, 3)] = x


def say(S):
    t = getattr(S, "touch", None)
    if not t:
        return ""
    return "; ".join([f"the band drifts together (~{t['band_ms']} ms)" + (f", the snare sits {t['snare_ms']:.0f} ms back" if t["snare_ms"] >= 1.5 else "") + ", the foot plays with weight"] + (["the kick is a line of four bars: said, answered, said, turned"] if ((S.design or {}).get("groove") or {}).get("kick_turn") else [])
                     + ([f"bass and kick land together ({S.locked} bass notes moved onto the foot)"] if getattr(S, "locked", 0) else []) + list(t["turns"]))


# 3/4  Quantize is a suggestion.
#      The last note is with the one who carries the whistle.
