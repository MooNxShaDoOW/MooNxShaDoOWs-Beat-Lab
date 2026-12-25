"""25 Dec, variety 41 - boom bap, hip hop, lo-fi and their styles: a loop that stays the loop and still moves.

Measured before, 24 beats each: in 31-46% of the verse bars fewer than two melodic parts were sounding - room for a voice, but no groove under it. And in hip hop 30%
of the phrases had exactly the players of the phrase before (up to 16 bars in a row), in lo-fi 24%.

What the sources agree on: one short loop, changed every 4 or 8 bars by taking parts out and bringing them back; a phrase ends by dropping the hats or the kick, not by a
busy fill; in lo-fi a layer leaves instead of a fill; bounce has a breakdown and a roll back in. Which part, and when, is the studio's own choice.

  1. a hook's second four bars get one more quiet part, and under a voice at least two melodic parts go on: the chords and one soft part, which takes turns with another one every four bars
  2. the chord loop is cut now and then, the way a sampler's pads do it: struck again, or let go
  3. once or twice a beat the drums are silent for a bar and come back
Works on the finished notes, before the way into each hook is written and before every hook becomes hook 1."""
import random

HOME = ("boom bap", "hip hop", "lo-fi")
SOFT = ("pad", "double", "arp")
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
#          how often a beat cuts its chords, how often its drums leave for a bar
MOVES = {"boom bap": (.75, .55), "jazz rap": (.35, .45), "hip hop": (.7, .6), "modern west coast": (.45, .55), "new orleans bounce": (.45, 1), "lo-fi": (.4, .35), "jazzhop": (.2, .3)}
CUTS = ((0, 6, 10), (0, 3, 8), (0, 8, 11), (0, 6, 8), (0, 10, 12), (0, 7, 10))   # where a cut chord is struck again (16ths)


def _at(ns, t0, t1):
    return [n for n in ns or [] if t0 - .03 <= n[0] < t1 - .03]


def _cut(S, p, t0, t1):
    S.notes[p] = [n for n in S.notes[p] if not t0 - .03 <= n[0] < t1 - .03]


def _bars_of(S, p):
    """One bar of this part for every chord of the song; a hook's first."""
    T, have = S.bar_s, {}
    hooks = [b for k, b0, nb in S.sections if k.startswith("hook") for b in range(b0, b0 + nb)]
    for b in hooks + [b for b in range(S.n_bars) if b not in set(hooks)]:
        g = _at(S.notes.get(p), b * T, (b + 1) * T)
        if g and str(S.chords[b]) not in have:
            have[str(S.chords[b])] = (b, g)
    return have


def _bed(S, p, b):
    """Two or three notes of the bar's chord, held softly - for a part that has nothing to copy."""
    import instrument_book as IB
    T, e = S.bar_s, IB.entry(S.inst.get(p)) or {}
    lo, hi = max(50, e.get("lo", 50)), min(76, e.get("hi", 76))
    up = sorted({n[1] for n in _at(S.notes.get("chords"), b * T, (b + 1) * T)})[-3:]
    put = []
    for m in up:
        while m > hi:
            m -= 12
        while m < lo:
            m += 12
        if m <= hi and m not in put:
            put.append(m)
    return [(b * T + .008 * i, m, T * .94, .42) for i, m in enumerate(sorted(put)[:3 if e.get("poly", 4) > 2 else 1])]


def _lay(S, p, b0, b1, have, soft):
    """The part plays bars b0..b1 again, from the bars that have the same chord. -> how many bars it has"""
    T, n_, art = S.bar_s, 0, S.art.setdefault(p, {}) if isinstance(getattr(S, "art", None), dict) else {}
    for b in range(b0, b1):
        src = have.get(str(S.chords[b]))
        if src:
            dt = (b - src[0]) * T
            new = []
            for n in src[1]:
                x = (max(0.0, n[0] + dt), n[1], min(n[2], (b + 1) * T - n[0] - dt + .05), n[3] * soft) + tuple(n[4:])
                a = art.get(round(n[0], 3))
                if a:
                    art[round(x[0], 3)] = dict(a, cut=min(a["cut"], x[2] + .05)) if "cut" in a else a
                new.append(x)
        else:
            new = _bed(S, p, b)
        S.notes[p] = (S.notes.get(p) or []) + new
        n_ += bool(new)
    S.notes[p].sort(key=lambda n: n[0])
    return n_


def under_the_voice(S, r, named=()):
    """1. Never one lonely part under a verse, and the soft one changes."""
    import carry
    pf, T = max(1, int(round(S.bpm / S.felt))), S.bar_s
    step, own = 4 * pf, (S.design or {}).get("hook_sound")
    shown = {S.inst.get(own)} if own else set()
    can = [p for p in SOFT if p != own and S.inst.get(p) and S.inst[p] not in shown and S.inst[p] != S.inst.get("chords")]
    if not can or not S.notes.get("chords"):
        return 0
    have = {p: _bars_of(S, p) for p in can}
    r.shuffle(can)
    can.sort(key=lambda p: not have[p])                                       # what the song has already comes before something new
    hook = next(((b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("hook")), None)
    most = max(2, min(carry._most(S), (sum(bool(_at(S.notes.get(p), *hook)) for p in MEL) - 1) if hook else 3))
    soft, turn, n_ = {p: r.uniform(.68, .82) for p in can}, 0, 0
    free = lambda p: str(S.inst[p]).rstrip("7") not in named
    for name, s0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        before = None
        for a in range(s0, s0 + nb, step):
            b = min(s0 + nb, a + step)
            t = (a * T, b * T)
            full = lambda p: sum(bool(_at(S.notes.get(p), q * T, (q + 1) * T)) or any(n[0] < q * T and n[0] + n[2] > (q + .6) * T for n in S.notes.get(p) or []) for q in range(a, b)) >= .7 * (b - a)
            on = [p for p in MEL if _at(S.notes.get(p), *t)]
            beds = [p for p in on if p in SOFT and full(p)]
            want = next((p for p in can[turn % len(can):] + can[:turn % len(can)] if p != before), can[0])
            if beds and set(beds) != {before}:                                # somebody new is there already
                before = beds[0]
                turn += 1
                continue
            if beds and len(can) > 1 and free(beds[0]) and want != beds[0]:   # the same one as last time: it hands over
                _cut(S, beds[0], *t)
                on.remove(beds[0])
            elif beds:
                continue
            for p in [q for q in ("arp", "double", "pad", "counter", "lead") if q in on and q != want and (q == "lead" or free(q))]:
                if len(on) + (want not in on) <= most:
                    break
                _cut(S, p, *t)
                on.remove(p)
            if want in on:
                _cut(S, want, *t)
            n_ += bool(_lay(S, want, a, b, have[want], soft[want]))
            before, turn = want, turn + 1
    return n_


def hook_joins(S, r):
    """A hook of eight bars or more is not the same four bars again: a quiet part joins every second four. Every hook gets it (they are all hook 1)."""
    import team_room as TR
    pf, T = max(1, int(round(S.bpm / S.felt))), S.bar_s
    h = next(((b0, nb) for k, b0, nb in S.sections if k.startswith("hook")), None)
    if not h or h[1] < 8 * pf:
        return ""
    top = int(TR.expert(S.genre)["hook"][1])
    on = [p for p in MEL if _at(S.notes.get(p), h[0] * T, sum(h) * T)]
    can = [p for p in SOFT if p not in on and S.inst.get(p) and S.inst[p] not in {S.inst.get(q) for q in on}]
    if len(on) >= top or not can:
        return ""
    p = r.choice(can)
    have, soft = _bars_of(S, p), r.uniform(.6, .72)
    for a in range(h[0] + 4 * pf, sum(h), 8 * pf):
        _lay(S, p, a, min(sum(h), a + 4 * pf), have, soft)
    return p


def chop(S, r, style=""):
    """2. At the end of a phrase the loop is cut: one strike comes again, or everybody lets go."""
    import composer as C
    T, pf, n_ = S.bar_s, max(1, int(round(S.bpm / S.felt))), 0
    s16, held = T / 16, C._held(S.inst.get("chords"))
    ways = ["gap"] if held or S.genre == "lo-fi" else r.sample(["again", "again", "gap"], 2)
    line, art = r.sample(CUTS, 2), (getattr(S, "art", None) or {}).get("chords") or {}
    every = r.choice((4, 8, 8))
    for name, s0, nb in S.sections:
        k = name.rstrip("0123456789")
        if k not in ("verse", "hook"):
            continue
        for i, e in enumerate(range(every * pf, nb + 1, every * pf)):
            b = s0 + e - 1
            g = _at(S.notes.get("chords"), b * T, (b + 1) * T)
            if not g or e == nb and k == "verse":                             # (the way into the hook is its own thing)
                continue
            first = [n for n in g if n[0] - g[0][0] < .05]
            if ways[i % len(ways)] == "again" and len(first) >= 2 and g[0][0] < b * T + .1:
                _cut(S, "chords", b * T, (b + 1) * T)
                at = line[i % 2]
                for j, p in enumerate(at):
                    t = p * s16
                    ln = min((at[j + 1] if j + 1 < len(at) else 15) - p - .3, 2.6 if j + 1 < len(at) else 4) * s16
                    for n in first:
                        x = (n[0] + t, n[1], ln, n[3] * (1, .86, .94)[j]) + tuple(n[4:])
                        a = art.get(round(n[0], 3))
                        if a:
                            art[round(x[0], 3)] = dict(a, **({"cut": ln + .04} if "cut" in a else {}))
                        S.notes["chords"].append(x)
                S.notes["chords"].sort(key=lambda n: n[0])
            else:
                q = b * T + (12 if held else 11) * s16
                S.notes["chords"] = [n if n[0] + n[2] <= q or n[0] >= (b + 1) * T - .03 or n[0] < b * T - .03 else (n[0], n[1], max(.1, q - n[0]), n[3]) + tuple(n[4:])
                                     for n in S.notes["chords"] if not q - .03 <= n[0] < (b + 1) * T - .03]
            n_ += 1
    return n_


def drums_out(S, r, style=""):
    """3. The drums are silent for a bar in the middle of a verse and come back; bounce rolls back in."""
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    s16, spots = T / 16, []
    rest = set((S.design.get("rests") or {}).get("hats") or ()) | set((S.design.get("rests") or {}).get("kick") or ())
    for name, s0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        for e in range(4 * pf, nb - pf, 4 * pf):
            b = s0 + e - pf
            if e >= (8 if name == "verse1" else 4) * pf and not any(q in rest for q in range(b - pf, b + 2 * pf)) and sum(b * T <= d[0] < (b + pf) * T for d in S.drums) >= 4 \
                    and sum(any(n[0] < (b + pf) * T and n[0] + n[2] > b * T + .1 for n in S.notes.get(p) or []) for p in MEL) >= 2:
                spots.append(b)
    if not spots:
        return []
    out = sorted(r.sample(spots, min(len(spots), 2 if len(spots) > 3 and r.random() < .35 else 1)))
    for b in out:
        half = style != "new orleans bounce" and r.random() < .4              # only the second half of the bar
        t0, t1 = (b + (pf / 2 if half else 0)) * T, (b + pf) * T
        S.drums = [d for d in S.drums if not t0 - .03 <= d[0] < t1 - .03]
        if style == "new orleans bounce":
            S.drums += [(t1 - (4 - j) * s16, "snare", v) for j, v in enumerate((.26, .34, .43, .55))]
        elif not half and r.random() < .5 and style != "modern west coast":                                    # one soft stroke leads back
            S.drums.append((t1 - 2 * s16, "snare", .34))
    S.drums.sort(key=lambda d: d[0])
    return out


def play(S, seed, feel=None, named=()):
    if S.genre not in HOME:
        return []
    F, style = feel or {}, (S.design or {}).get("style") or ""
    r, (cut, gone) = random.Random(f"{seed}:movement"), MOVES.get(style) or MOVES[S.genre]
    said = []
    n = under_the_voice(S, r, named)
    if n:
        said.append(f"a soft part under the voice, taking turns ({n})")
    p = hook_joins(S, r)
    if p:
        import composer as C
        said.append(f"the {C.NAMES_EN.get(S.inst[p], str(S.inst[p]).replace('_', ' '))} joins every second four bars of a hook")
    if ((S.design or {}).get("keys") or {}).get("way") in ("comp", "line", "eighths"):   # (hands that already answer the voice are not cut like a sampler)
        cut = 0
    if r.random() < cut and str(S.inst.get("chords")).rstrip("7") not in named:
        n = chop(S, r, style)
        if n:
            said.append(f"the chord loop is cut at the end of {n} phrases")
    if r.random() < gone and F.get("drums") != "strict" and F.get("drum_variety") != "same":
        out = drums_out(S, r, style)
        if out:
            S.design["drums_out"] = out
            said.append(f"the drums leave for a bar {'twice' if len(out) > 1 else 'once'} and come back")
    return said
