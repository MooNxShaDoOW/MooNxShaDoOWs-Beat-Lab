"""Parts that were left out (version 63). The song is written for the whole band; with some of it silent, whole stretches had nothing at all (a drill beat that only
kept its strings began after 55 seconds). Here the parts that are left carry the song: where none of them plays, one of them goes on with what it plays over the same
chord elsewhere, a little softer. And the bass, balanced for the whole band, makes room for what is left."""
MELODIC = ("pad", "chords", "arp", "double", "lead", "counter")
SOFTER = .9
DRUMS = {"kick", "snare", "hats", "perc", "crash"}
NEARLY_ALL = 2                                                                # this few parts left of what the beat had: hardly a beat any more


def muted(S) -> set:
    import composer as C
    return {p for p, g in C.mix_gains(S).items() if g == 0.0}


def left(S, off=None) -> list:
    """The parts of this beat that still sound."""
    import composer as C
    off = muted(S) if off is None else off
    out = [p for p in MELODIC + ("bass",) if p not in off and S.notes.get(p)]
    return out + sorted({C.DRUM_GROUP.get(p, "perc") for _, p, v in S.drums if v > 0} - off)


def _spans(S, off):
    import composer as C
    return sorted([(n[0], n[0] + n[2]) for p in S.notes if p not in off for n in S.notes[p]]
                  + [(t, t + .15) for t, p, v in S.drums if v > 0 and C.DRUM_GROUP.get(p, "perc") not in off])


def silent_bars(S, off=None) -> list:
    """The bars in which nothing that is left makes a sound, the last bar (it rings out) aside."""
    sp, out = _spans(S, muted(S) if off is None else off), []
    for k in range(S.n_bars - 1):
        a, b = k * S.bar_s, (k + 1) * S.bar_s
        if not any(x < b - .05 and y > a + .05 for x, y in sp):
            out.append(k)
    return out


def _source(S, has, k, last):
    """The bar to take over: the one after the bar taken last, else the nearest with the same chord at the same place in the phrase."""
    same = [j for j in has if S.chords[j] == S.chords[k]] if len(S.chords) >= S.n_bars else list(has)
    if last is not None and last + 1 in same:
        return last + 1
    return min(same, key=lambda j: ((j - k) % 4 != 0, abs(j - k)), default=None)


def keep_one(S) -> str:
    """Everything this beat has was left out (the one part that should stay isn't in it): one part stays all the same. -> which"""
    off = muted(S)
    p = next((p for p in ("chords", "pad", "lead", "arp", "bass") if S.notes.get(p)), None)
    if not off or p is None or left(S, off):
        return ""
    S.prefs = {**(getattr(S, "prefs", None) or {}), "mute": sorted(off - {p})}
    return p


def fill(S) -> int:
    """How many silent bars were filled. Nothing left out, nothing to do."""
    import composer as C
    off = muted(S)
    if not off or not left(S, off):
        return 0
    n0 = len(silent_bars(S, off))
    if not n0:
        return 0
    bar = lambda t: int((t + .03) / S.bar_s)
    for p in MELODIC + ("bass",):
        gone = silent_bars(S, off)
        ns = S.notes.get(p) or []
        if p in off or not ns or not gone:
            continue
        by = {}
        for n in ns:
            if bar(n[0]) < S.n_bars:                                          # (a last chord may ring after the last bar: no bar to copy)
                by.setdefault(bar(n[0]), []).append(n)
        add, last, prev = [], None, None
        for k in gone:
            j = _source(S, by, k, last if prev == k - 1 else None)
            if j is None:
                last = None
                continue
            stop = next((g for g in range(k, S.n_bars) if g not in gone), S.n_bars) * S.bar_s
            for n in by[j]:
                t = n[0] + (k - j) * S.bar_s
                add.append((t, n[1], max(.05, min(n[2], stop - t)), n[3] * SOFTER) + tuple(n[4:]))
            last, prev = j, k
        S.notes[p] = sorted(ns + add, key=lambda n: n[0])
    gone = silent_bars(S, off)
    if gone:                                                                  # only drums are left
        by = {}
        for t, p, v in S.drums:
            if v > 0 and C.DRUM_GROUP.get(p, "perc") not in off:
                by.setdefault(bar(t), []).append((t, p, v))
        add = []
        for k in gone if by else ():
            j = min(by, key=lambda j: ((j - k) % 4 != 0, abs(j - k)))
            add += [(t + (k - j) * S.bar_s, p, v * SOFTER) for t, p, v in by[j]]
        S.drums = sorted(list(S.drums) + add, key=lambda x: x[0])
    return n0 - len(silent_bars(S, off))


def seconds_silent(S) -> float:
    """The longest stretch without a sound, in seconds."""
    most = run = 0
    prev = None
    for k in silent_bars(S):
        run = run + 1 if prev == k - 1 else 1
        most, prev = max(most, run), k
    return round(most * S.bar_s, 1)


def heard(S) -> dict:
    """What the judges are told: which parts are left, and how long nothing plays. {} when everything is in."""
    off = muted(S)
    return {"left": left(S, off), "silent": seconds_silent(S)} if off else {}


def judge(h) -> list:
    """[(tag, text)] - leaving parts out is a choice, but what is left has to be a beat."""
    out = []
    if not h:
        return out
    if h["silent"] >= 8:
        out.append(("silent", f"SILENT - nothing plays for {h['silent']:.0f} seconds."))
    if len(h["left"]) <= NEARLY_ALL:
        out.append(("nearly_empty" if len(h["left"]) < NEARLY_ALL else "bare", f"NEARLY EMPTY - all that is left: {' and '.join(h['left']) or 'nothing'}. The other parts were left out."))
    return out


def share(S) -> float:
    """The low end this beat may have: its record's."""
    return min(.7, max(.42, float((getattr(S, "own_aim", None) or {}).get("bass") or .6)))


def master_aim(S):
    """Version 64: the low end the finished mix is brought back to when parts were left out and no level was set by hand, else None. Without it the master
    lifted the bass again after bass_room (a jersey club beat without its tune: 61% wanted, 92% in the end)."""
    import composer as C
    g = C.mix_gains(S)
    if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) < 64 or getattr(S, "remix", False) or not any(v == 0.0 for v in g.values()):
        return None
    if g.get("bass", 1.0) == 0.0 or any(v not in (0.0, 1.0) for v in g.values()) or not any(p in MELODIC for p in left(S)):
        return None
    return share(S)


def bass_room(S, drums, bass, melody, read) -> float:
    """The gain that brings the bass back to its share of what is left (1.0: nothing to do, or a level somebody set)."""
    off = muted(S)
    vol = {**((getattr(S, "prefs", None) or {}).get("volume") or {}), **((getattr(S, "mix_edit", None) or {}).get("volume") or {})}
    if not off or "bass" in off or vol.get("bass") or float(abs(melody).max()) < 1e-4:
        return 1.0
    most = share(S)
    if off >= DRUMS:                                                          # without drums the master lifts the bass alone (.10 to .15 more of the sound)
        most = max(.36, most - .12)
    for db in range(0, 15):
        g = 10 ** (-db / 20)
        if read(drums, bass * g, melody, only="bass")["bass"] <= most:
            break
    return g
