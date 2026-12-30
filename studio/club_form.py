"""Club forms for house (version 48), from research: what a DJ gets. Drums first, the bass around bar 17, no tune and no full chords in the intro, kick and
bass out in the breakdown, the drop with everything, one new thing in the second drop, and an outro of drums. Something changes every 8 bars.

The short form stays the usual one. The club form comes in about 3 of 10 house beats, and always when the request says so (extended, club mix, DJ, DJ-friendly).
It never overrules a length, a number of hooks or a verse length somebody set.

choose()   the sections, or None              arrange()  who plays where, on the finished notes
plan_of()  the form that was meant, for every judge          review()   the producer's checks of a club form
Sources: https://www.edmprod.com/how-to-make-house-music/, https://www.edmprod.com/how-to-make-tech-house/, https://www.zynthion.com/guides/house-track-structure,
https://veena.studio/make/house, https://www.borntoproduce.com/blogs/blog/how-to-make-afro-house, https://beatkey.app/how-to-make-afro-house-music"""
import json
import random
import re

SHARE_71 = {"afro house": .5}                                                 # version 71: a short intro is what its guides warn of (beatkey.app, nameonthebeat.com)
SHARE = .3                                                                    # how many house beats get the club form by themselves
USUAL = 210.0                                                                 # the length nobody asked for
LEAST = 200.0                                                                 # a length asked for below this: never a club form
MOST = 300.0                                                                  # past this a beat has no hooks (story.HOOKS_UNTIL): the drops are open sections then
# (section, bars) - hook: the drop, bridge: the breakdown, verse: the groove
SHORT = {
    "house": [[("intro", 16), ("verse", 16), ("bridge", 16), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)],
              [("intro", 16), ("verse", 24), ("bridge", 8), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)]],
    "deep house": [[("intro", 16), ("verse", 16), ("bridge", 16), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)]],
    "tech house": [[("intro", 16), ("verse", 24), ("bridge", 8), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)],
                   [("intro", 16), ("verse", 16), ("bridge", 16), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)]],
    "afro house": [[("intro", 16), ("verse", 24), ("bridge", 8), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)],
                   [("intro", 16), ("verse", 16), ("bridge", 16), ("hook", 16), ("verse", 16), ("bridge", 8), ("hook", 16), ("outro", 16)]],
}
FULL = [("intro", 32), ("bridge", 16), ("verse", 32), ("bridge", 24), ("verse", 32), ("outro", 32)]   # (its drops: the verses)
AGAIN = [("bridge", 16), ("verse", 32)]                                       # one more round for a very long one
GROW = {"intro": 32, "verse": 32, "bridge": 24, "hook": 16, "outro": 32}      # how long a part may get when a longer beat is asked for ...
SHRINK = {"intro": 16, "verse": 16, "bridge": 16, "hook": 16, "outro": 16}    # ... and how short
# who joins in the intro, 8 bars at a time. An intro of 16 bars has the first two steps, with the open hats already in the second (tech house: and a hint of the bass)
JOIN = {
    "house": [("kick", "clap"), ("hats", "perc"), ("open", "bass"), ("hint",)],
    "deep house": [("kick", "hats"), ("perc", "clap"), ("open", "bass"), ("hint",)],
    "tech house": [("kick", "perc"), ("hats", "clap"), ("open", "half bass"), ("bass",)],
    "afro house": [("kick", "perc"), ("hats", "clap"), ("open", "bass"), ("hint",)],
}
LEAVE = {                                                                     # ... and who has gone in the outro, step by step; the last step is the end of the beat
    "house": [(), ("bass",), ("open",), ("hats",)],
    "deep house": [(), ("bass",), ("open",), ("perc",)],
    "tech house": [("bass",), ("open",), ("clap",), ("hats",)],
    "afro house": [("bass",), ("open",), ("clap",), ("hats",)],
}
GROUP = {"kick": "kick", "clap": "clap", "snare": "clap", "hat": "hats", "ohat": "open", "perc": "perc", "rim": "perc"}
MEL = ("chords", "lead", "counter", "pad", "double", "arp")
WORDS = re.compile(r"(?i)\b(?:extended|club[\s-]+(?:mix|version|edit|form)|dj[\s-]*(?:friendly|mix|version|edit|tool|set|sets|use|intro|ready)|(?:for|as)\s+(?:an?\s+|the\s+|my\s+)?djs?(?=\s*(?:$|[,.;!?]|to\b|and\b|set))|djs?(?=\s*(?:$|[,.;!?])))")
NOT = re.compile(r"(?i)\b(?:no|not|without|never|isn'?t|don'?t)\s+(?:an?\s+|the\s+|any\s+|make\s+it\s+)?(?:extended|club|dj)")


def asked(text) -> bool:
    """Does a request ask for the long form a DJ plays?"""
    t = re.sub(r"https?://\S+", " ", str(text or ""))
    return bool(WORDS.search(t)) and not NOT.search(t)


def _named(secs):
    out, n = [], {}
    for k, b in secs:
        n[k] = n.get(k, 0) + 1
        out.append((k if k in ("intro", "outro", "bridge") else f"{k}{n[k]}", b))
    return out


def _fit(secs, bars, kinds=("verse", "bridge", "intro", "outro")):
    """The form brought near a length somebody asked for, 8 bars at a time, inside what these parts may be."""
    secs = [list(x) for x in secs]
    for _ in range(60):
        off = bars - sum(b for _, b in secs)
        if abs(off) < 8:
            break
        step, lim = (8, GROW) if off > 0 else (-8, SHRINK)
        can = [x for k in kinds for x in secs if x[0] == k and (x[1] < lim[k] if step > 0 else x[1] > lim[k])]
        if not can:
            break
        x = min(can, key=lambda s: s[1] * step)
        x[1] += step
    return [tuple(x) for x in secs]


def choose(style, seed, words, duration, verse_bars, rules, bar, recent=(), hist=None):
    """-> [(name, bars)] of this beat's club form, or None: the short form. rules: the song rules somebody set (the request's words on top)."""
    if style not in SHORT:
        return None
    R = rules or {}
    if verse_bars is not None or R.get("verse_bars") or R.get("hooks") not in (None, 2) or any(R.get(k) is False for k in ("intro", "outro", "bridge")):
        return None                                                           # what somebody set wins
    want = R.get("length") or (duration if abs(float(duration) - USUAL) > .5 else None)
    want = float(want) if want else None
    if want and want < LEAST:
        return None
    if want and want > MOST and R.get("hooks"):
        return None
    word = bool(R.get("club")) or asked(words)
    # every draft of one beat draws the same way: the form is decided once, not by which form the drafts' judge likes
    key = json.dumps([list(recent)[:2], hist], sort_keys=True, default=str) if recent else str(seed or 1)
    if not word and random.Random(f"{key}:{style}:club").random() >= (SHARE_71.get(style, SHARE) if __import__("tuning").now() >= 71 else SHARE):
        return None
    r = random.Random(f"{seed or 1}:{style}:club form")
    if want and want > MOST + .5:
        secs, bars = list(FULL), int(round(want / bar / 8)) * 8
        while bars - sum(b for _, b in secs) >= 40:
            secs = secs[:-1] + AGAIN + secs[-1:]
        secs = _fit(secs, bars, ("bridge", "intro", "outro"))                  # (its drops stay alike)
    else:
        secs = list(r.choice(SHORT[style]))
        if want and want >= sum(b for _, b in secs) * bar + 8 * bar:
            secs = _fit(secs, int(want / bar / 8) * 8)
    long_ = sum(b for _, b in secs) * bar
    if want and long_ > want + max(10.0, .05 * want):                          # longer than what was asked for: the short form keeps the promise
        return None
    if long_ > MOST and any(k == "hook" for k, _ in secs):                    # (a very slow one)
        return None
    return _named(secs)


# ---------------------------------------------------------------- who plays where
def _keep(ns, a, b, ok=lambda n: False):
    """The part without what starts in a..b (seconds), and nothing from before rings into it."""
    out = []
    for n in ns or []:
        if a - .03 <= n[0] < b - .03 and not ok(n):
            continue
        if n[0] < a - .03 and n[0] + n[2] > a + .05:
            n = (n[0], n[1], max(.08, a - n[0]), n[3]) + tuple(n[4:])
        out.append(n)
    return out


def _steps(kind, style, nb):
    """Who plays in each 8 bars of an intro or an outro."""
    n, out = max(1, nb // 8), []
    if kind == "intro":
        for i in range(n):
            who = {x for g in JOIN[style][:i + 1] for x in g}
            if n == 2 and i == 1:
                who |= {"open"} | ({"half bass"} if style == "tech house" else set())
            out.append(who)
        return out
    all_ = {"kick", "clap", "hats", "open", "perc", "bass"}
    for i in [0, 3] if n == 2 else [0, 2, 3] if n == 3 else [min(3, i) for i in range(n)]:
        out.append(all_ - {x for g in LEAVE[style][:i + 1] for x in g})
    return out


def drops(S):
    """[(first bar, bars)] of the drops: the hooks, or in a long beat without hooks the open sections."""
    h = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
    return h or [(b, n) for k, b, n in S.sections if k.startswith("verse")]


def arrange(S, seed, style):
    """The club form on the finished notes. Works after the hooks were made equal, so every drop stays the same drop."""
    r = random.Random(f"{seed or 1}:{style}:club parts")
    T, s16 = S.bar_s, S.bar_s / 16
    at = lambda n: int(n[0] / T + .03)
    first = next((b, n) for k, b, n in S.sections if k.startswith(("verse", "hook")))
    main = drops(S)
    D = {}
    for d in S.drums:
        D.setdefault(at(d), []).append(d)
    half = first[0] + (first[1] // 2 if first[1] >= 16 else 0)
    B = {}
    for n in S.notes.get("bass") or []:
        B.setdefault(at(n), []).append(n)
    C = {}
    for n in S.notes.get("chords") or []:
        C.setdefault(at(n), []).append(n)

    def beat(b, i, who):                                                      # one bar of the groove, only some of its players
        out, src = [], half + i % 8
        for t, p, v in D.get(src, ()):
            if GROUP.get(p) in who:
                out.append((t + (b - src) * T, p, min(1.0, v * r.uniform(.95, 1.04))))
        if "kick" in who and S.drums:                                         # the foot is what a DJ mixes on: all four, always
            for k in range(4):
                if not any(p == "kick" and abs(t - (b + k / 4) * T) < s16 for t, p, _ in out):
                    out.append(((b + k / 4) * T, "kick", .92 * r.uniform(.97, 1.02)))
        return out

    def like(b, part):                                                        # a bar of the first groove on the same chord
        for src in [first[0] + (b - first[0]) % 16, first[0] + b % 8] + list(range(first[0], first[0] + first[1])):
            if first[0] <= src < first[0] + first[1] and part.get(src) and S.chords[src] == S.chords[b]:
                return [(n[0] + (b - src) * T,) + tuple(n[1:]) for n in part[src]]
        return []

    played = {p for _, p, _ in S.drums}
    new, bass, hint, went = [], [], [], []
    clear = lambda a, b, parts: [S.notes.__setitem__(p, _keep(S.notes.get(p), a * T, b * T)) for p in parts]
    for si, (name, b0, nb) in enumerate(list(S.sections)):
        kind = name.rstrip("0123456789")
        if kind in ("intro", "outro"):
            clear(b0, b0 + nb, tuple(S.notes))
            went.append((b0, b0 + nb))
            steps = _steps(kind, style, nb)
            for i in range(nb):
                who = steps[min(i // 8, len(steps) - 1)]
                if kind == "outro" and nb <= 16 and i >= 4:                   # (a short outro: the bass leaves after four bars)
                    who = who - {"bass"}
                new += beat(b0 + i, i, who if GROUP.keys() & played else ())
                if "bass" in who or ("half bass" in who and i % 4 >= 2):
                    bass += like(b0 + i, B)
                if "hint" in who and i % 4 == 3:
                    hint += [(n[0], n[1], min(n[2], T / 4), round(n[3] * .8, 3)) + tuple(n[4:]) for n in like(b0 + i, C)]
        elif kind == "bridge":
            keep = ("perc", "hats") if style in ("afro house", "tech house") else ("hats",)
            clear(b0, b0 + nb, ("bass",))
            went.append((b0, b0 + nb - 2))
            build = style in ("house", "tech house")
            for b in range(b0, b0 + nb):
                left = b0 + nb - b
                for d in D.get(b, ()):                                        # (the last two bars are the way into the drop, as it was written)
                    if d[1] != "kick" and (left <= 2 or GROUP.get(d[1]) in keep):
                        new.append(d)
                if "perc" in keep and left > 2 and not any(d[1] in ("perc", "rim") for d in D.get(b, ())):
                    new += [(t, p, v * .85) for t, p, v in beat(b, b - b0, ("perc",))]
                if build and left in (3, 4) and played & {"clap", "snare"}:
                    p_ = "clap" if "clap" in played else "snare"
                    new += [((b + k / 4) * T, p_, .5 + .06 * (4 - left)) for k in (1, 3)]
            if style == "tech house":                                         # one stab, nothing around it
                clear(b0, b0 + nb, ("pad", "double", "arp", "counter"))
        else:
            for b in range(b0, b0 + nb):
                new += D.get(b, ())
            if (b0, nb) not in main and b0 < main[0][0]:                      # the first groove: the stab is hinted, then it comes in; the tune waits
                clear(b0, b0 + nb, ("lead", "counter"))
                clear(b0, b0 + 8, ("pad", "double", "arp"))
                S.notes["chords"] = [n for n in _keep(S.notes.get("chords"), b0 * T, (b0 + 8) * T, lambda n: (at(n) - b0) % 2 == 1)]
                S.notes["chords"] = [(n[0], n[1], min(n[2], T / 2)) + tuple(n[3:]) if b0 <= at(n) < b0 + 8 else n for n in S.notes["chords"]]
            elif (b0, nb) not in main:                                        # after a drop: a step back, then it fills up again
                clear(b0, b0 + 8, ("lead", "counter", "arp"))
            elif style == "tech house":                                       # the bass is the tune: a stab, and a short answer at the end of eight bars
                clear(b0, b0 + nb, ("pad", "double", "counter"))
                for a in range(b0, b0 + nb, 8):
                    clear(a, a + (8 if (a - b0) % 16 == 0 and nb >= 16 else 4), ("lead", "arp"))
    end = S.n_bars * T
    new += [d for b, ds in D.items() if b >= S.n_bars for d in ds]
    if played & {"kick"}:
        new.append((end, "kick", .9))                                         # the last bar lands
    S.drums = sorted(new, key=lambda d: d[0])
    for p, ns in (("bass", bass), ("chords", hint)):
        S.notes[p] = sorted((S.notes.get(p) or []) + ns, key=lambda n: n[0])
    _every_eight(S, style, [(b, n) for k, b, n in S.sections if k.startswith(("verse", "hook", "bridge"))])
    _second(S, r, style, main, played)
    S.moves = [m for m in getattr(S, "moves", None) or [] if not _inside(m, went, T)]
    S.design["ends"] = True
    import story as ST
    ST.no_air(S)


def _every_eight(S, style, secs):
    """Eight bars that would only repeat the eight before them: one part waits for the second half. The same part in every drop."""
    T = S.bar_s
    span = lambda ns, a: [n for n in ns or [] if a * T - .03 <= n[0] < (a + 8) * T - .03]

    def who(a):
        d = [x[1] for x in span(S.drums, a)]
        return {p for p in S.notes if len(span(S.notes[p], a)) > 1} | {p for p in set(d) if d.count(p) > 1}
    for b0, nb in secs:
        for a in reversed(range(b0, b0 + nb - 8, 8)):
            x = who(a)
            if x != who(a + 8):
                continue
            soft = [p for p in ("arp", "double", "counter", "pad") if p in x]
            if soft and len(x & set(MEL)) >= 3:
                S.notes[soft[0]] = _keep(S.notes[soft[0]], a * T, (a + 8) * T)
            else:
                p = next((p for p in (("ohat", "rim", "hat") if style == "afro house" else ("perc", "ohat", "rim", "hat")) if p in x), None)
                gone = {id(d) for d in span(S.drums, a) if d[1] == p}
                S.drums = [d for d in S.drums if id(d) not in gone]


def _second(S, r, style, main, played):
    """One new thing in every drop after the first: tech house a bass detail, the others a second hand on wood. Soft: the drop is not louder."""
    T, s16 = S.bar_s, S.bar_s / 16
    way = r.choice(((3, 11), (6, 14), (3, 10, 14), (7, 10)))
    swing = ((S.design.get("house") or {}).get("swing") or 0) * s16
    for b0, nb in main[1:]:
        if style == "tech house":
            low = sorted(n for n in S.notes.get("bass") or [] if b0 * T - .03 <= n[0] < (b0 + nb) * T - .03)
            add = []
            for i in range(1, nb, 2):
                mine = [n for n in low if int(n[0] / T + .03) == b0 + i]
                if not mine:
                    continue
                for s in (14, 11, 15):
                    t = (b0 + i + s / 16) * T + (swing if s % 2 else 0)
                    if not any(n[0] - s16 * .9 < t < n[0] + max(n[2], s16 * .9) for n in low):
                        add.append((t, mine[-1][1] + 12, s16 * .8, round(mine[-1][3] * .72, 3), None))
                        break
            S.notes["bass"] = sorted(S.notes["bass"] + add, key=lambda n: n[0])
            if add:
                continue
        if played:
            S.drums = sorted(S.drums + [((b0 + i + s / 16) * T + (swing if s % 2 else 0), "rim", round((.34 if i % 2 else .28) * r.uniform(.92, 1.06), 3))
                                        for i in range(nb) for s in way if not (i % 8 == 7 and s > 8)], key=lambda d: d[0])


def _inside(move, spans, T):
    m = re.search(r"(?:at |\s)(\d+)(?:-\d+)?s", move)
    return bool(m) and any(a * T <= float(m.group(1)) + .6 < b * T for a, b in spans)


# ---------------------------------------------------------------- the form that was meant, for every judge
def plan_of(S) -> dict:
    """{"kind": "club" or "song", "intro", "drop", "outro": bars, "drops": [(first bar, bars)], ...}. A club form's plan also says what really plays there:
    a judge gives a DJ intro credit only when it is one."""
    T, secs = S.bar_s, S.sections
    size = lambda k: next((n for x, _, n in secs if x.rstrip("0123456789") == k), 0)
    main = drops(S)
    P = {"kind": "club" if getattr(S, "form", "") == "club" else "song", "intro": size("intro"), "drop": main[0][1] if main else 0, "outro": size("outro"),
         "drops": [list(x) for x in main], "grooves": [[b, n] for k, b, n in secs if k.startswith("verse") and (b, n) not in main], "bar_s": round(T, 4)}
    if P["kind"] == "club":
        P["bass_leads"] = (S.design or {}).get("style") == "tech house"       # its drop is bass and drums: the bass is the part people know
        bars = {int(d[0] / T + .03) for d in S.drums if GROUP.get(d[1]) in ("kick", "perc")}
        P["intro_drums"] = sum(b in bars for b in range(P["intro"]))
        P["outro_drums"] = sum(b in bars for b in range(S.n_bars - P["outro"], S.n_bars))
        P["ok"] = {k: ok for k, ok, _ in lines(S, P)}
    return P


def _starts(S, p):
    return min((n[0] for n in S.notes.get(p) or []), default=1e9) / S.bar_s + .03


def lines(S, P=None):
    """[(what, right or wrong, in words)]: a club form held against what a club form is."""
    P, T = P or plan_of(S), S.bar_s
    on = lambda parts, a, b: any(a * T - .03 <= n[0] < b * T - .03 for p in parts for n in S.notes.get(p) or [])
    drums = {}
    for t, p, _ in S.drums:
        drums.setdefault(int(t / T + .03), []).append(p)
    muted = not S.drums                                                       # (somebody asked for no drums)
    bars = lambda a, b, who: sum(any(GROUP.get(p) in who for p in drums.get(x, ())) for x in range(a, b))
    kicks = lambda a, b: sum(p == "kick" for x in range(a, b) for p in drums.get(x, ())) / max(1, b - a)
    n0, n1 = P["intro"], P["outro"]
    chords = [n for n in S.notes.get("chords") or [] if n[0] < (n0 - .03) * T]
    full = len({int(n[0] / T + .03) for n in chords}) > n0 / 4 or on(("pad", "double"), 0, n0)
    intro = 16 <= n0 <= 32 and (muted or bars(0, n0, ("kick", "perc")) >= n0 - 1) and _starts(S, "lead") >= 16 and not on(("lead", "counter", "arp"), 0, n0) and not full \
        and _starts(S, "bass") >= 8
    z = S.n_bars
    outro = 16 <= n1 <= 32 and not on(MEL, z - 8, z) and not on(("lead",), z - n1, z) and (muted or bars(z - n1, z, ("kick", "perc")) >= n1 - 1)
    main = [tuple(x) for x in P["drops"]]
    has_kick = "kick" in {p for _, p, _ in S.drums}
    drop = len(main) >= 2 and all(n >= 16 for _, n in main) and (not has_kick or all(kicks(a, a + n) >= 3.4 for a, n in main)) \
        and (muted or has_kick or "kick" in ((getattr(S, "prefs", None) or {}).get("mute") or ())) and all(on(("bass",), a, a + 8) or not S.inst.get("bass") for a, n in main)
    down = [(b, n) for k, b, n in S.sections if k == "bridge"]
    calm = bool(down) and all(kicks(b, b + n) < .5 for b, n in down)
    mm = lambda b: f"{int(b * T) // 60}:{int(b * T) % 60:02d}"
    return [("intro", intro, f"club form: {n0} bars of drums first, no tune before the groove"),
            ("drops", drop, f"{len(main)} drops at {', '.join(mm(a) for a, _ in main)}, with kick and bass"),
            ("breakdown", calm, "the kick is out in the breakdown"),
            ("outro", outro, f"{n1} bars of drums to mix out on")]


def club(r) -> bool:
    """Was a club form meant? (r: a beat's check sheet, or the beat itself)"""
    p = r.get("form_plan") if isinstance(r, dict) else getattr(r, "form_plan", None)
    return (p or {}).get("kind") == "club"


def dj_intro(r) -> bool:
    """A club form whose intro is what a DJ needs: 16-32 bars, drums in them, nothing sung yet."""
    p = (r or {}).get("form_plan") or {}
    return club(r) and bool((p.get("ok") or {}).get("intro")) and p.get("intro_drums", 0) >= 15


def dj_outro(r) -> bool:
    p = (r or {}).get("form_plan") or {}
    return club(r) and bool((p.get("ok") or {}).get("outro")) and p.get("outro_drums", 0) >= 15


def review(S):
    """The producer's checks of a club form: [(ok, text)]."""
    return [(ok, t) for _, ok, t in lines(S)]


def knows(S) -> str:
    """What the report says a club form is built on ('' for every other beat: the producer's usual rules)."""
    if getattr(S, "form", "") != "club":
        return ""
    return """HOW A HOUSE RECORD FOR DJS IS BUILT (this beat follows this, not the rules of a rap or pop beat)
- Drums first, without a tune: the next record is mixed in over them. The bass joins about half way.
- Every 8 bars something comes in or goes out.
- Breakdown: the kick and the bass leave, the chords and the tune stay. The kick's return is the drop.
- Drops: all the same length and the same tune; the second one has one new layer.
- The end is drums again, for mixing out."""
