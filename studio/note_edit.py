"""Change the notes of one beat by hand (Mixer > Edit a beat > Notes): what the editor shows, what it sends back, and how a part sounds alone.

view()   one part, section by section: every note as it is heard, the instrument's range, the key of every bar.
apply()  the changes into the song: {section: {"sum", "set": [[i, t, m, d]], "del": [i], "add": [[t, m, d]]}}. A note that wasn't touched keeps its
         exact time, strength and touch, so the rest of the beat plays as before. A change in one hook goes into every hook: hooks are the same.
play()   the part alone, played by its own instrument.
Times in a section are seconds from its start; pitches are the ones heard (this beat's octave of the lead / counter included)."""
import bisect
import random
import zlib

import numpy as np

PARTS = ("lead", "counter", "arp", "double", "chords", "pad", "bass")
MAX_NOTES = 3000                                                              # of one section
CHANGED = "This beat isn't the one you opened. Open its notes again."
BAD = "Those notes don't fit this beat. Open its notes again."
EMPTY = "A part needs at least one note. Mute it in the Mixer instead."
SAYS = (CHANGED, BAD, EMPTY)


class NoteError(Exception):
    """A sentence for people."""


def _tol(S) -> float:
    return S.bar_s / 32                                                       # a player is early by a hair: that note still belongs to the bar


def _span(S, k):
    _n, b0, nb = S.sections[k]
    return b0 * S.bar_s, nb * S.bar_s


def _in(S, part, k) -> list:
    """The places in S.notes[part] of one section's notes, in the order the editor counts them."""
    a, ln = _span(S, k)
    e, ns = _tol(S), S.notes.get(part) or []
    last = k == len(S.sections) - 1
    return sorted((i for i, n in enumerate(ns) if a - e <= n[0] < a + ln - (0 if last else e)), key=lambda i: (ns[i][0], ns[i][1], i))


def _sum(S, part, k) -> int:
    ns = S.notes[part]
    return zlib.crc32(repr([(round(float(ns[i][0]), 4), int(ns[i][1]), round(float(ns[i][2]), 4)) for i in _in(S, part, k)]).encode())


def twins(S, k) -> list:
    """The sections a change in this one goes to: every hook, or just itself."""
    return [i for i, s in enumerate(S.sections) if str(s[0]).startswith("hook")] if str(S.sections[k][0]).startswith("hook") else [k]


class Reach:
    """Where a part's instrument plays, and how a written note is heard (render() folds what its recordings don't have)."""

    def __init__(self, S, part, inst=None):
        import instrument_book as IB
        ns = [int(n[1]) for n in S.notes.get(part) or []]
        self.oct = int(((getattr(S, "design", None) or {}).get("oct") or {}).get(part, 0)) if part in ("lead", "counter") else 0
        self.rec = tuple(int(x) for x in inst.range()) if inst is not None and part != "bass" else None
        self.fold = 2 if getattr(S, "v6", False) and self.rec and self.rec[1] - self.rec[0] >= 14 else 7
        e = IB.entry(S.inst.get(part))
        self.mono = part == "bass" or bool(e and e["voices"] == 1)
        lo, hi = (e["lo"], e["hi"]) if e else self.rec or ((min(ns) - 5, max(ns) + 5) if ns else (48, 84))
        h = [self.heard(m) for m in ns]
        lo, hi = min([lo] + h), max([hi] + h)
        self.lo, self.hi = (max(lo, self.rec[0] - self.fold), min(hi, self.rec[1] + self.fold)) if self.rec else (lo, hi)

    def heard(self, m) -> int:
        m = int(m)
        if self.rec:
            lo, hi = self.rec
            while m < lo - self.fold:
                m += 12
            while m > hi + self.fold:
                m -= 12
            return m + self.oct if lo <= m + self.oct <= hi else m
        return m + self.oct

    def written(self, x) -> int:
        """The note to write so that x is heard."""
        for m in (x - self.oct, x, x - 12, x + 12, x - 24, x + 24):
            if self.heard(m) == x:
                return m
        raise NoteError(BAD)


def view(S, part, inst=None) -> dict:
    if part not in PARTS or not S.notes.get(part) or not getattr(S, "sections", None):
        raise NoteError(BAD)
    R, out, seen = Reach(S, part, inst), [], set()
    for k, (name, b0, nb) in enumerate(S.sections):
        tw = twins(S, k)
        k = max(tw, key=lambda i: (S.sections[i][2], len(_in(S, part, i)), -i)) if len(tw) > 1 else k   # the hooks are shown once (the fullest, should an old beat's differ)
        if k in seen:
            continue
        seen.add(k)
        a, _ln = _span(S, k)
        b0, nb = S.sections[k][1:3]
        out.append({"i": k, "name": str(S.sections[k][0]), "at": round(a, 3), "bars": int(nb), "hooks": len(tw) if str(name).startswith("hook") else 0, "sum": _sum(S, part, k),
                    "keys": [_scale(S, b0 + b) for b in range(int(nb))],
                    "notes": [[round(float(n[0]) - a, 5), R.heard(n[1]), round(float(n[2]), 5)] for n in (S.notes[part][i] for i in _in(S, part, k))]})
    return {"part": part, "inst": S.inst.get(part), "key": S.key, "lo": R.lo, "hi": R.hi, "mono": R.mono, "bar": S.bar_s, "swing": float(getattr(S, "swing", 0.0) or 0.0),
            "felt": max(1, int(round(float(S.bpm) / float(getattr(S, "felt", None) or S.bpm)))), "sections": out}


def _scale(S, bar) -> list:
    ch = getattr(S, "chords", None) or []
    sc = ch[min(bar, len(ch) - 1)][1] if ch else None
    if not sc:
        sc = [0, 2, 3, 5, 7, 8, 10] if str(S.key).endswith("m") else [0, 2, 4, 5, 7, 9, 11]
    return sorted({int((S.tonic + d) % 12) for d in sc})


# ---------------------------------------------------------------- the changes
def _nums(row, n) -> list:
    if not isinstance(row, (list, tuple)) or len(row) != n or any(isinstance(x, bool) or not isinstance(x, (int, float)) or not abs(x) < 1e6 for x in row):
        raise NoteError(BAD)
    return list(row)


def _same(n, a, t, m, d, R) -> bool:
    return abs(a + t - float(n[0])) < 2e-5 and abs(d - float(n[2])) < 2e-5 and m == R.heard(n[1])   # (the page's times are rounded)


def _read(S, part, k, ops, R) -> dict:
    """One section's changes, checked: {"set": {place: (t, m, d)}, "del": {place}, "add": [(t, m, d)]}; m is still the pitch heard."""
    if not isinstance(ops, dict) or ops.get("sum") != _sum(S, part, k):
        raise NoteError(CHANGED)
    at, (_a, ln) = _in(S, part, k), _span(S, k)
    rows = {q: ops.get(q) or [] for q in ("set", "del", "add")}
    if any(not isinstance(v, list) for v in rows.values()) or len(at) + len(rows["add"]) > MAX_NOTES or len(rows["set"]) + len(rows["del"]) > len(at):
        raise NoteError(BAD)

    def place(i):
        if i != int(i) or not 0 <= i < len(at):
            raise NoteError(BAD)
        return at[int(i)]

    def note(t, m, d, was=None):
        if m != int(m) or not -_tol(S) <= t < ln or not 0 < d <= ln + 1 or not (R.lo <= m <= R.hi or m == was):
            raise NoteError(BAD)
        return float(t), int(m), float(d) if was is not None else max(0.03, min(float(d), ln - t))
    out = {"set": {}, "del": set(), "add": []}
    for r in rows["set"]:
        i, t, m, d = _nums(r, 4)
        p = place(i)
        if _same(S.notes[part][p], _a, t, m, d, R):
            continue
        out["set"][p] = note(t, m, d, R.heard(S.notes[part][p][1]))
    for i in rows["del"]:
        out["del"].add(place(_nums([i], 1)[0]))
    out["add"] = [note(*_nums(r, 3)) for r in rows["add"]]
    if out["del"] & set(out["set"]):
        raise NoteError(BAD)
    return out


def _over(S, part, k, ops, k2) -> dict:
    """The changes of one hook, for another hook: its own notes are found by place and pitch."""
    ns, (a, _l), (a2, ln2) = S.notes[part], _span(S, k), _span(S, k2)
    free, pair = _in(S, part, k2), {}
    for p in _in(S, part, k):
        near = [q for q in free if ns[q][1] == ns[p][1] and abs((ns[q][0] - a2) - (ns[p][0] - a)) < 0.035]
        if near:
            q = min(near, key=lambda q: abs((ns[q][0] - a2) - (ns[p][0] - a)))
            free.remove(q)
            pair[p] = q
    fits = lambda t, d: d if ln2 >= _l else min(d, max(.03, ln2 - t))         # a shorter hook: nothing is held on into the part after it
    out = {"set": {}, "del": {pair[p] for p in ops["del"] if p in pair}, "add": [(t, m, fits(t, d)) for t, m, d in ops["add"] if t < ln2 - _tol(S)]}
    for p, (t, m, d) in ops["set"].items():
        if p in pair and t < ln2 - _tol(S):                                   # what wasn't moved stays exactly where this hook had it
            q = pair[p]
            t2, d2 = float(ns[q][0]) - a2 + (t - (float(ns[p][0]) - a)), float(ns[q][2]) + d - float(ns[p][2])
            out["set"][q] = (t2, m, fits(t2, d2) if t2 + d2 > float(ns[q][0]) - a2 + float(ns[q][2]) + 1e-6 else d2)   # (one that already rang over stays as it was)
        elif p in pair:
            out["del"].add(pair[p])
        elif t < ln2 - _tol(S):                                               # (this hook hadn't got that note: now it has)
            out["add"].append((t, m, fits(t, d)))
    return out


def _put(S, part, todo, R) -> int:
    """All changes of one part, [(section, changes)], into S.notes[part] and S.art[part]. Returns how many notes changed."""
    ns = [tuple(n) for n in S.notes[part]]
    arts = getattr(S, "art", None)
    art = dict((arts or {}).get(part) or {})
    was = sorted(ns, key=lambda n: n[0])
    dead = set().union(*(o["del"] for _k, o in todo))
    touched, new_art, gone, new_on = [], {}, {round(float(ns[p][0]), 3) for p in dead}, set()
    out = {i: n for i, n in enumerate(ns) if i not in dead}
    for a, p, (t, m, d) in [(_span(S, k)[0], p, x) for k, o in todo for p, x in o["set"].items()]:
        n = ns[p]
        t2 = n[0] if abs(a + t - float(n[0])) < 2e-5 else a + t               # (the page's times are rounded)
        d2 = n[2] if abs(d - float(n[2])) < 2e-5 else d
        m2 = n[1] if m == R.heard(n[1]) else R.written(m)
        if (t2, m2, d2) == (n[0], n[1], n[2]):
            continue
        rest = list(n[3:])
        if part == "bass" and len(n) > 4 and n[4] is not None:                # it still slides as far, or still into the next note
            nx = next((x for x in was if x[0] > n[0] + 1e-6), None)
            rest[1] = "next" if nx is not None and nx[1] == n[4] else int(n[4]) + m2 - int(n[1])
        out[p] = (t2, m2, d2) + tuple(rest)
        touched.append(p)
        k0, k1 = round(float(n[0]), 3), round(float(t2), 3)
        x = art.get(k0)
        alone = sum(1 for q in ns if round(float(q[0]), 3) == k0) == 1
        gone.add(k0)
        if x and (alone or k1 != k0):
            x = {q: v for q, v in x.items() if q not in ("glide", "h", "slur", "fall")}   # made for the old way from note to note
            if "cut" in x and d2 != n[2]:
                x["cut"] = max(0.05, float(x["cut"]) + float(d2) - float(n[2]))
            new_art[k1] = x
    for k, o in todo:
        a, vel = _span(S, k)[0], float(np.median([ns[i][3] for i in _in(S, part, k)] or [n[3] for n in ns]))   # as strong as the notes around it
        for t, m, d in o["add"]:
            i = len(ns) + len(touched)
            out[i] = (a + t, R.written(m), d, vel) + ((None,) if part == "bass" else ())
            touched.append(i)
            new_on.add(round(a + t, 3))
    changed = len(touched) + len(dead)
    if not changed:
        return 0
    if R.mono:                                                                # one note at a time: the changed one wins, the one before it lets go
        for i in sorted(touched, key=lambda i: out[i][0]):
            if i not in out:
                continue
            t, d = out[i][0], out[i][2]
            for q in [q for q in out if q != i and abs(out[q][0] - t) < 0.03]:
                gone.add(round(float(out[q][0]), 3))
                del out[q]
            for q, n in list(out.items()):
                if q != i and n[0] < t < n[0] + n[2]:
                    out[q] = n[:2] + (max(0.03, t - n[0]),) + n[3:]
                elif q != i and t < n[0] < t + out[i][2]:
                    out[i] = out[i][:2] + (n[0] - t,) + out[i][3:]
    line = [n for _i, n in sorted(out.items(), key=lambda x: x[0])]           # the old order; new notes find their place below
    if touched:
        line.sort(key=lambda n: n[0])
    if part == "bass":
        ts = [n[0] for n in line]
        for i, n in enumerate(line):
            if n[4] == "next":
                j = bisect.bisect_right(ts, n[0] + 1e-6)
                to = line[j][1] if j < len(line) else None
                line[i] = n[:4] + (to if to is not None and to != n[1] else None,)
    S.notes[part] = line
    if art or new_art:
        on = {round(float(n[0]), 3) for n in line}
        for k0 in gone:
            if k0 not in on:
                art.pop(k0, None)
        for k1, x in new_art.items():
            if k1 not in art or k1 in gone:
                art[k1] = x
        ts = sorted(on)
        for k0 in gone | set(new_art) | new_on:   # the note after it came from another place, too
            j = bisect.bisect_right(ts, k0)
            if j < len(ts) and any(q in (art.get(ts[j]) or {}) for q in ("glide", "h", "slur")):
                art[ts[j]] = {q: v for q, v in art[ts[j]].items() if q not in ("glide", "h", "slur")}
        S.art = dict(arts or {})
        S.art[part] = art
    return changed


def apply(S, changes: dict, get=lambda part: None) -> dict:
    """{part: {section: changes}} into the song. get(part) = its instrument (for the range of its recordings). -> {part: how many notes changed}; nothing is
    changed when anything doesn't fit."""
    if not isinstance(changes, dict) or not changes or len(changes) > len(PARTS):
        raise NoteError(BAD)
    todo, done = [], {}
    for part, secs in changes.items():
        if part not in PARTS or not S.notes.get(part) or not isinstance(secs, dict) or not 0 < len(secs) <= len(S.sections):
            raise NoteError(BAD)
        R, seen = Reach(S, part, get(part)), set()
        for k, ops in secs.items():
            if not str(k).isdecimal() or int(k) >= len(S.sections) or int(k) in seen:
                raise NoteError(BAD)
            k = int(k)
            o = _read(S, part, k, ops, R)
            for k2 in twins(S, k):
                if k2 in seen:
                    raise NoteError(BAD)
                seen.add(k2)
                todo.append((part, k2, o if k2 == k else _over(S, part, k, o, k2), R))
    before = {p: S.notes[p] for p in changes}
    was = getattr(S, "art", None)
    try:
        for part in changes:
            done[part] = _put(S, part, [x[1:3] for x in todo if x[0] == part], next(x[3] for x in todo if x[0] == part))
            if not S.notes[part]:
                raise NoteError(EMPTY)
    except Exception:
        S.notes.update(before)
        S.art = was
        raise
    return {p: n for p, n in done.items() if n}


# ---------------------------------------------------------------- hearing it
def player(S, part, INS, samples, ffmpeg):
    """The instrument that plays this part in this beat (a beat keeps the recordings of the version it was made with, as in composer.render)."""
    name = S.inst.get(part)
    if not name or name == "808":
        return None
    inst = INS.get(name, samples, ffmpeg)
    for flag, more in (("v6", "UPGRADE"), ("v7", "UPGRADE7"), ("v41", "UPGRADE41"), ("v43", "UPGRADE43")):
        if inst is not None and getattr(S, flag, False) and name in getattr(INS, more, {}):
            inst = INS.get(getattr(INS, more)[name], samples, ffmpeg) or inst
    return INS.closest(inst, S) if hasattr(INS, "closest") else inst


def play(S, part, k, comp, INS, samples, ffmpeg, lib=None, variant=None, a=0.0, secs=30.0):
    """The part alone in one section, by its own instrument, without the mix around it. -> stereo sound, or None."""
    SR = comp.SR
    at, ln = _span(S, k)
    lo_, hi_ = at + a - _tol(S), at + min(ln, a + secs) - _tol(S)
    ns = [n for n in S.notes[part] if lo_ <= n[0] < hi_]
    buf, rng = np.zeros((int((min(ln - a, secs) + 1.5) * SR), 2), np.float32), random.Random(1)
    t0 = at + a - 0.05
    name = S.inst.get(part)
    if name == "808" and part == "bass":
        own = comp.own_drum_choice(S, samples) if lib else {}
        made, hold = comp.made_808(S, own), comp._holds(S)
        if made:
            import maker_808 as M8
        for t, m, d, v, slide in ns:
            if made:
                y = M8.note(made, m, d, v, slide, hold.get(round(t, 3)))
            else:
                y = lib.bass808((variant or {}).get("808") or "warm", int(m), SR) if lib else None
                if y is None:
                    continue
                y = np.asarray(y[:int((d + 0.03) * SR)], np.float32).copy()
                f = min(len(y), int(0.03 * SR))
                y[len(y) - f:] *= np.linspace(1, 0, f)
            comp._place(buf, np.repeat(np.asarray(y, np.float32)[:, None], 2, 1) * v, t - t0)
    else:
        inst = player(S, part, INS, samples, ffmpeg)
        if inst is None:
            return None
        R = Reach(S, part, inst)
        art = (getattr(S, "art", None) or {}).get(part) or {}
        for n in ns:
            y = inst.render(R.heard(n[1]), n[3], n[2], rng)
            x = art.get(round(n[0], 3))
            if y is not None:
                comp._place(buf, comp._articulate(y, x) if x else y, n[0] - t0)
    pk = float(np.abs(buf).max())
    if pk < 1e-6:
        return None
    f = int(0.05 * SR)
    buf[-f:] *= np.linspace(1, 0, f)[:, None]
    return buf * (0.7 / pk)
