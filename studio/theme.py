"""Version 68 - the beat remembers its own tune.

Counted before, on beats of every genre: each verse said the same first half of the hook's tune, note for note, so the second verse knew nothing the first had not said.
Songs work with memory: a listener who has heard something twice expects it a third time, and enjoys both getting it and, once, not getting it (D. Huron, "Sweet Anticipation", 2006;
L. B. Meyer, "Emotion and Meaning in Music", 1956). A theme is kept alive by developing it - the same words, one thing changed (A. Schoenberg, "Fundamentals of Musical Composition").

develop()    verse 1 hints at the tune; every later verse takes the same words somewhere: a new ending, a lower place, longer notes, the whole line, or another instrument answers.
             The hooks stay what they are, note for note, and the last words of the beat are the tune as it was.
surprise()   once in a beat, after everything was heard at least twice, one thing happens that nobody expects - and it always belongs to what was heard before.
How much of it a genre wants is not the same: a drill or rage loop turns its last note, a soul line goes for a walk."""
import random

E = .03
#            new ending  lower  longer  whole  other instrument
WAYS = {"":         {"turn": 3, "lower": 2, "longer": 2, "whole": 2, "other": 3},
        "drill":    {"turn": 4, "lower": 2, "longer": 1, "whole": 1, "other": 2},
        "rage":     {"turn": 4, "lower": 1, "longer": 1, "whole": 2, "other": 2},
        "phonk":    {"turn": 4, "lower": 2, "longer": 0, "whole": 1, "other": 2},
        "trap":     {"turn": 4, "lower": 2, "longer": 2, "whole": 1, "other": 3},
        "plugg":    {"turn": 3, "lower": 1, "longer": 3, "whole": 1, "other": 3},
        "boom bap": {"turn": 3, "lower": 2, "longer": 1, "whole": 2, "other": 3},
        "lo-fi":    {"turn": 3, "lower": 2, "longer": 3, "whole": 2, "other": 3},
        "r&b":      {"turn": 2, "lower": 2, "longer": 3, "whole": 3, "other": 3},
        "jazzhop":  {"turn": 3, "lower": 2, "longer": 2, "whole": 3, "other": 3},
        "pop":      {"turn": 3, "lower": 2, "longer": 2, "whole": 3, "other": 2}}
#            the answer comes late / the line climbs past its top / the bass goes under the chord / the hook's first words come early
ONCE = {"":         {"late": 3, "climb": 2, "under": 3, "early": 2},
        "drill":    {"late": 3, "climb": 0, "under": 3, "early": 2},
        "rage":     {"late": 2, "climb": 1, "under": 2, "early": 4},
        "phonk":    {"late": 2, "climb": 0, "under": 1, "early": 4},
        "r&b":      {"late": 3, "climb": 4, "under": 4, "early": 1},
        "jazzhop":  {"late": 3, "climb": 3, "under": 4, "early": 1},
        "pop":      {"late": 1, "climb": 4, "under": 3, "early": 3}}
LOOPS = {"drill", "rage", "phonk", "trap", "plugg", "boom bap", "hip hop"}      # the loop is the song: every second line stays as it was
SAYS = {"turn": "a new ending", "lower": "the same words lower down", "longer": "the same words, slower", "whole": "the whole line", "other": "another instrument says them"}
WHAT = {"late": "the answer everybody waits for comes a beat late", "climb": "the line climbs past its highest note", "under": "the bass goes to a new place under the same chord",
        "early": "the first words of the hook are heard before it starts"}


def _in(ns, a, b):
    return [n for n in ns or [] if a - E <= n[0] < b - E]


def _pcs(S, t):
    return {y[1] % 12 for k in ("chords", "pad") for y in S.notes.get(k) or [] if y[0] <= t + E < y[0] + y[2]}


def _scale(S, t):
    d, sc = S.chords[max(0, min(int((t + E) / S.bar_s), len(S.chords) - 1))]
    return sorted({(S.tonic + x) % 12 for x in sc[:7]})


def _fits(S, t, m, long_):
    """The nearest note that may stand here: a long one belongs to the chord, a short one to the scale; none rubs."""
    ch, sc = _pcs(S, t), _scale(S, t)
    good = ch if long_ and ch else {p for p in sc if not any((p - q) % 12 in (1, 11) for q in ch - {p})} or set(sc)
    return min((m + k for k in (0, -1, 1, -2, 2, -3, 3, -4, 4) if (m + k) % 12 in good), key=lambda z: abs(z - m), default=m)


def _step(S, t, m, n):
    """n places along the scale from m."""
    sc = _scale(S, t)
    lad = [p for p in range(m - 20, m + 21) if p % 12 in sc]
    at = min(range(len(lad)), key=lambda i: abs(lad[i] - m))
    return lad[max(0, min(len(lad) - 1, at + n))]


def _reach(S, part):
    """How low and high this part may be written: the octave its instrument is played in counts too."""
    import instrument_book as IB
    e, o = IB.entry(S.inst.get(part)) or {}, ((S.design or {}).get("oct") or {}).get(part, 0)
    return e.get("lo", 36) - o, e.get("hi", 96) - o


def _long(S, n):
    return n[2] > .3 * S.bar_s / 4


def _words(S, sec, ph):
    """What the melody says in a section, phrase by phrase: [(first bar of the phrase, its notes)]"""
    _, b0, nb = sec
    T, out = S.bar_s, []
    for k in range(0, nb, ph):
        g = sorted(_in(S.notes.get(_voice(S)), (b0 + k) * T, (b0 + min(nb, k + ph)) * T))
        if g:
            out.append((b0 + k, min(ph, nb - k), g))
    return out


def _same_scale(S, a, b):
    """A line of one melody note at a time?"""
    return all(y[0] - x[0] > .02 for x, y in zip(a, b))


def _put(S, part, old, new):
    gone = {id(n) for n in old}
    S.notes[part] = sorted([n for n in S.notes.get(part) or [] if id(n) not in gone] + new, key=lambda n: n[0])


def _way(S, way, g, end, r, whole):
    """The phrase g said another way, or None where that is not possible. end: when the phrase is over."""
    if len(g) < 2 or not _same_scale(S, g, g[1:]):
        return None
    lo, hi = _reach(S, _voice(S))
    ok = lambda ns: ns if ns and all(lo <= n[1] <= hi for n in ns) and [(n[0], n[1]) for n in ns] != [(n[0], n[1]) for n in g] else None
    at = lambda n, m: (n[0], _fits(S, n[0], m, _long(S, n)), n[2]) + tuple(n[3:])
    if way == "turn":                                                         # the last note goes the other way: a statement becomes a question
        up = 1 if g[-1][1] <= g[-2][1] else -1
        for k in (2, 1, 3, 4):
            m = _fits(S, g[-1][0], _step(S, g[-1][0], g[-1][1], up * k), True)
            if m != g[-1][1] and abs(m - g[-2][1]) <= 9:
                return ok(g[:-1] + [(g[-1][0], m) + tuple(g[-1][2:])])
        return None
    if way == "lower":                                                        # a third or a fourth down, the shape stays
        for k in (-2, -3):
            new = [at(n, _step(S, n[0], n[1], k)) for n in g]
            if len({n[1] for n in new}) >= min(2, len({n[1] for n in g})) and ok(new):
                return new
        return None
    if way == "longer":                                                       # every second word, and it rings
        keep = g[::2] if len(g) > 2 else g[:1]
        nx = [n[0] for n in keep[1:]] + [end]
        new = [(n[0], _fits(S, n[0], n[1], True), max(n[2], min(q - n[0] - .02, 1.6 * S.bar_s))) + tuple(n[3:]) for n, q in zip(keep, nx)]
        return ok(new) if len(keep) < len(g) else None
    if way == "whole":                                                        # what the first verse kept back
        if len(whole) <= len(g) or not _same_scale(S, whole, whole[1:]):
            return None
        v = sum(n[3] for n in g) / len(g)
        return ok([(n[0], _fits(S, n[0], n[1], _long(S, n)), min(n[2], end - n[0]), v) for n in whole if n[0] < end - .1])
    return None


def _speaker(S, g):
    """Another instrument that could say these words: one that is silent here, or only accompanies."""
    t0, t1 = g[0][0], g[-1][0] + g[-1][2]
    for p in ("counter", "arp", "double"):
        x = S.inst.get(p)
        if not x or p == _voice(S) or x == S.inst.get(_voice(S)) or _in(S.notes.get(p), t0 - .1, t1) or p == (S.design or {}).get("hook_sound"):
            continue
        if getattr(S, "gf", False) or p == "arp" and (S.design or {}).get("figure"):
            continue
        lo, hi = _reach(S, p)
        for o in (0, -12, 12):
            if all(lo <= n[1] + o <= hi for n in g):
                return p, o
    return None


def _phrase(S):
    pf = max(1, int(round(S.bpm / S.felt)))
    return 2 * max(pf, getattr(S, "tune_bars", 0) or 0)


def _pick(r, table, last):
    """Ways in this beat's own order; what the last beats did comes later."""
    w = {k: v * (.35 if k in last else 1) for k, v in table.items() if v}
    out = []
    while w:
        k = r.choices(sorted(w), [w[x] for x in sorted(w)])[0]
        out.append(k)
        del w[k]
    return out


def _voice(S):
    """The part that speaks in the verses: the lead, or in g-funk its second lead, which answers there. None: a riff that goes round without rest stays as it is."""
    d = S.design or {}
    if d.get("riff"):
        return None
    if not getattr(S, "gf", False) and not d.get("lead_plan"):
        return "lead"
    says = lambda p: sum(1 for s in S.sections if s[0].startswith("verse") for n in _in(S.notes.get(p), s[1] * S.bar_s, (s[1] + s[2]) * S.bar_s))
    return "counter" if says("counter") > says("lead") else "lead"


def develop(S, seed, recent=(), style=""):
    if not S.notes.get(_voice(S)):
        return []
    r, T, ph = random.Random(f"{seed or 1}:theme"), S.bar_s, _phrase(S)
    h = next((s for s in S.sections if s[0].startswith("hook")), None)
    verses = [s for s in S.sections if s[0].startswith("verse")][1:] + [s for s in S.sections if s[0] == "bridge"]
    order = _pick(r, WAYS.get(style) or WAYS.get(S.genre) or WAYS[""], [x for q in recent if q for x in q.get("ways") or ()])
    said, i, loop = [], 0, S.genre in LOOPS
    for sec in verses:
        words = _words(S, sec, ph)
        done, last = None, None
        for j, (b, n, g) in enumerate(words):
            if j % 4 == 0 and j:
                i, last = i + 1, None                                         # a long verse goes on developing
            if len(words) > 1 and (j % 2 == 0 if loop else j == 0 and sec is verses[0]):   # first what is known, then what became of it
                continue
            end = min((b + n) * T, (sec[1] + sec[2]) * T)
            whole = []
            if h:
                src = h[1] + (b - sec[1]) % max(ph, h[2] // ph * ph)
                whole = [(x[0] + (b - src) * T,) + tuple(x[1:]) for x in sorted(_in(S.notes[_voice(S)], src * T, (src + n) * T))]
                whole = [x for x in whole if x[0] >= g[0][0] - E]
            for way in ([last] if last else []) + [order[(i + k) % len(order)] for k in range(len(order))]:
                if way == "other":
                    who = _speaker(S, g)
                    if not who:
                        continue
                    p, o = who
                    _put(S, _voice(S), g, [])
                    _put(S, p, [], [(x[0], x[1] + o, x[2], max(.4, x[3] * .95)) for x in g])
                else:
                    new = _way(S, way, g, end, r, whole)
                    if not new:
                        continue
                    _put(S, _voice(S), g, new)
                done = last = way
                if not said or said[-1][1:] != (way,) or said[-1][0] != sec[0]:
                    said.append((sec[0], way))
                break
        i += 1
    S.design["theme"] = {"ways": list(dict.fromkeys(w for _, w in said)), "said": said}
    return said


def _where(S):
    """Late in the beat, never in a hook and never in a first verse: the sections a surprise may happen in, the best one first."""
    out = [s for i, s in enumerate(S.sections) if s[0].startswith(("verse", "bridge")) and s[0] != "verse1" and s[2] >= _phrase(S)]
    end = S.sections[-1][1] + S.sections[-1][2]
    return sorted(out, key=lambda s: abs((s[1] + s[2] / 2) / end - .66))


def surprise(S, seed, recent=(), style=""):
    r, T, ph = random.Random(f"{seed or 1}:once"), S.bar_s, _phrase(S)
    pf = max(1, int(round(S.bpm / S.felt)))
    beat = pf * T / 4
    table = dict(ONCE.get(style) or ONCE.get(S.genre) or ONCE[""])
    if not S.notes.get(_voice(S)):
        table = {"under": table["under"]}
    elif getattr(S, "gf", False):                                             # (its hook opens with the lead alone: nothing may give that away)
        table.pop("early", None)
    if (S.design or {}).get("own_bass") or (S.design or {}).get("figure") or (S.design or {}).get("bass_riff"):
        table.pop("under", None)
    for way in _pick(r, table, [q.get("way") for q in recent if q]):
        for sec in _where(S):
            t0, t1 = sec[1] * T, (sec[1] + sec[2]) * T
            words = _words(S, sec, ph)
            if way == "late":                                                 # one beat later, once: the ear is already there
                for b, n, g in words[1:][::-1]:
                    room = min([x[0] for x in S.notes[_voice(S)] if x[0] > g[-1][0] + E] + [t1])
                    if g[-1][0] + beat + min(g[-1][2], beat / 2) > room - .05:
                        continue
                    new = [(x[0] + beat, _fits(S, x[0] + beat, x[1], _long(S, x)), min(x[2], room - x[0] - beat - .02)) + tuple(x[3:]) for x in g]
                    _put(S, _voice(S), g, new)
                    return _told(S, way, new[0][0])
            elif way == "climb":                                              # the high point of the beat is said once
                top = max((x[1] for x in S.notes[_voice(S)]), default=0)
                hi = _reach(S, _voice(S))[1]
                for b, n, g in words[::-1]:
                    j = max(range(len(g)), key=lambda k: g[k][1])
                    m = next((q for q in range(max(top + 1, g[j][1] + 2), g[j][1] + 13) if q <= hi and q % 12 in _pcs(S, g[j][0])), None)
                    if m is None or m - top > 5 or not _long(S, g[j]):
                        continue
                    _put(S, _voice(S), [g[j]], [(g[j][0], m, g[j][2], g[j][3] * .92) + tuple(g[j][4:])])
                    return _told(S, way, g[j][0])
            elif way == "under":                                              # the bass a third under the root: the same chord means something else
                for b in range(sec[1] + sec[2] - ph, sec[1] + ph - 1, -1):
                    if (b - sec[1]) % (4 * pf) != 3 * pf:
                        continue
                    g = _in(S.notes.get("bass"), b * T, (b + pf) * T)
                    deg, sc = S.chords[min(b, len(S.chords) - 1)]
                    root, new = (S.tonic + sc[deg % 7]) % 12, (S.tonic + sc[(deg - 2) % 7]) % 12
                    fifth = (S.tonic + sc[(deg + 2) % 7]) % 12
                    if not g or any(n[1] % 12 != root for n in g) or (fifth - new) % 12 != 7 or S.chords[min(b, len(S.chords) - 1)][0] != S.chords[min(b + pf - 1, len(S.chords) - 1)][0]:
                        continue
                    down = (root - new) % 12
                    lo = min(x[1] for x in S.notes["bass"])
                    k = -down if min(x[1] for x in g) - down >= min(lo, 28) else 12 - down
                    _put(S, "bass", g, [(x[0], x[1] + k) + tuple(x[2:]) for x in g])
                    S.under = (b, b + pf)
                    return _told(S, way, b * T)
            elif way == "early":                                              # the last bar before a hook: its first words, softly, and then it really comes
                i = S.sections.index(sec)
                if i + 1 >= len(S.sections) or not S.sections[i + 1][0].startswith("hook"):
                    continue
                h0 = S.sections[i + 1][1] * T
                src = sorted(_in(S.notes[_voice(S)], h0, h0 + ph * T))
                if len(src) < 3 or not _same_scale(S, src, src[1:]):
                    continue
                cut = src[:3 if src[2][0] - src[0][0] < 1.6 * beat else 2]
                go = h0 - 2 * beat
                span = cut[-1][0] - cut[0][0]
                if span > 1.4 * beat or _in(S.notes[_voice(S)], go - beat / 2, h0) or not any(d[0] < h0 for d in S.drums):
                    continue
                new = [(go + x[0] - cut[0][0], _fits(S, go + x[0] - cut[0][0], x[1], _long(S, x)), min(x[2], h0 - go - (x[0] - cut[0][0]) - .04), x[3] * .75) + tuple(x[4:]) for x in cut]
                _put(S, _voice(S), [], new)
                return _told(S, way, go)
    S.design["once"] = {"way": ""}
    return ""


def _told(S, way, t):
    S.design["once"] = {"way": way, "at": round(float(t), 2)}
    return way


def play(S, seed, recent=(), style=""):
    """Both, on the finished notes, just before the hooks are made equal. recent: the designs of the last beats."""
    develop(S, seed, [q.get("theme") for q in recent if q], style)
    import tuning
    if random.Random(f"{seed or 1}:once?").random() < float(tuning.get("tune.surprise", style, S.genre)):   # (not every beat: that would be a habit too)
        surprise(S, seed, [q.get("once") for q in recent if q][:3], style)
    return say(S)


def say(S):
    d = S.design or {}
    said = (d.get("theme") or {}).get("said") or []
    out = []
    if said:
        by = {}
        for s, w in said:
            by.setdefault(s, []).append(SAYS[w])
        out.append("the hook's tune comes back changed: " + "; ".join(f"{k.replace('verse', 'verse ')} with {', then '.join(dict.fromkeys(v))}" for k, v in by.items()))
    o = d.get("once") or {}
    if o.get("way"):
        out.append(f"once, at {int(o['at'] // 60)}:{int(o['at'] % 60):02d}, {WHAT[o['way']]}")
    return "; ".join(out)
