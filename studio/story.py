"""24 Dec, variety 31 - the beat tells a story (MooNxShaDoOW: "research how producer make hooks 1-2", and "making a strict rule about beat duration
might ... morph the beat to match duration and ... feel a bit unnatural am i right?" - he was).

Measured on 264 beats: exactly 3:30 gave 23% of them a verse of 9, 13, 17 or 21 bars, 60% of the bridges an odd length, and 86% stopped in the middle
of a bar under a fade. A verse had 3.3 parts, a hook 3.7, and in 38% of the hooks nothing was new.

What several sources agree on (beat guides for trap, drill, boom bap and pop; E. Gomez-Peck's dissertation on form in hip-hop; Van Balen et al. 2013,
features of the chorus in the Billboard corpus):
  a chorus is brighter and more varied in sound, NOT louder on average            -> the hook gets a sound of its own, his level rule stays
  the verse makes the hook: parts are taken out of it                             -> verses start thinner and fill up
  something drops out in the last bar or beats before it                          -> and each hook of a beat is led into its own way
  hook 2: pop guides want it bigger, rap records often repeat it as it was        -> his rule: every hook is the same hook; what changes is the way in"""
import itertools
import random

SOFT = ("pad", "double", "arp", "counter")
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
# ways into a hook: only the melody left / the drums alone / everything stops for a moment / the drop the beat already has
INTO = {"trap": ("alone", "stop", "drop", "drop"), "drill": ("alone", "stop", "drop", "drop"), "rage": ("stop", "drums", "alone", "drop"), "phonk": ("stop", "drums", "alone", "drop"),
        "plugg": ("alone", "alone", "drop", "stop"), "pop": ("drums", "stop", "alone", "drop"), "hip hop": ("stop", "alone", "drums", "drop"), "boom bap": ("stop", "drums", "alone", "drop"),
        "g-funk": ("drums", "alone", "drop", "stop"), "r&b": ("alone", "drop", "alone", "stop"), "lo-fi": ("alone", "drop", "alone", "drop")}
SAYS = {"alone": "the melody alone", "drums": "the drums alone", "stop": "a short stop", "drop": "a drop"}


# ---------------------------------------------------------------- 1. a natural length
def natural(secs, fb, duration, slack=16.0, longest=None):
    """Sections in counted bars with lengths people play: verses 8 / 12 / 16 / 20, bridges 2 / 4 / 8, outros 2 / 4 - as close to `duration` as that gets."""
    near4 = lambda n, top: sorted({max(4, n // 4 * 4), min(top, max(4, -(-n // 4) * 4)), min(top, max(4, n // 4 * 4 + 4)), max(4, n // 4 * 4 - 4)})
    vmax = max(8, int(48.0 / fb) // 4 * 4)
    opts = []
    for nm, n in secs:
        k = nm.rstrip("0123456789")
        if k == "verse":
            opts.append([x for x in near4(n, max(vmax, n // 4 * 4)) if x >= min(8, n) and x <= (longest or x)] or [longest or 8])   # (longest: from 120 BPM on 48 seconds were 24 bars)
        elif k == "bridge":
            opts.append([x for x in (2, 4, 8) if x * fb <= 23.0 and abs(x - n) <= 4] or [4])
        elif k == "outro":
            opts.append([x for x in (2, 4) if x * fb <= 17.0] or [2])
        elif k == "intro":
            opts.append(sorted({n + n % 2} if (n + n % 2) * fb <= 16.0 else {max(2, n - n % 2)}))
        else:
            opts.append([n])
    at = lambda c, which: sum(c[:which]) * fb
    hooks = [i for i, (nm, _) in enumerate(secs) if nm.startswith("hook")]
    best = None
    for c in itertools.product(*opts):
        if hooks and at(c, hooks[0]) < 30.0 - 0.01:
            continue
        if len(hooks) > 1 and at(c, hooks[1]) - at(c, hooks[0]) < 40.0 - 0.01:
            continue
        off = abs(sum(c) * fb - duration)
        cost = off + 1.5 * sum(abs(x - n) for x, (_, n) in zip(c, secs)) + (6.0 if hooks and at(c, hooks[0]) > 62.0 else 0.0) + (30.0 if off > slack else 0.0)
        if best is None or cost < best[0]:
            best = (cost, c)
    return [(nm, x) for (nm, _), x in zip(secs, best[1])] if best else secs


TAIL_S = 2.4                                                                  # the last chord rings out
LONGEST, HOOKS_UNTIL = 600.0, 300.0                                          # seconds: the longest beat; past the second number a beat has no hooks


def _whole(secs, fb):
    """Many sections (a long beat): each one to the nearest length people play."""
    near = {"verse": (4, 8, 12, 16, 20, 24), "bridge": (2, 4, 8), "outro": (2, 4), "intro": (2, 4, 6, 8)}
    return [(nm, min(near[k], key=lambda x: (abs(x - n), x)) if (k := nm.rstrip("0123456789")) in near else n) for nm, n in secs]


def around(secs, fb, duration, longest=None, bridge=None):
    """Version 47: a length somebody asks for is a mark to land near, not one to hit (about a tenth either way). Lengths people play come first; only
    when a short song would run far over do its hooks and verses take their next smaller size, all hooks alike, and then a bridge may go (never one that was asked for)."""
    kinds = [nm.rstrip("0123456789") for nm, _ in secs]
    secs = [(nm, min((4, 8, 12, 16, 20, 24), key=lambda s: (abs(s - n), s)) if nm.startswith("hook") else n) for nm, n in secs]   # (no hook of 10 bars)
    out = natural(secs, fb, duration, longest=longest) if len(secs) <= 10 else _whole(secs, fb)
    room = max(8.0, 0.1 * duration)
    if sum(n for _, n in out) * fb - duration <= room or "hook" not in kinds or len(secs) > 10:
        return out
    first, gap = (30.0, 40.0) if duration >= 150 else (24.0, 28.0)            # (two minutes: the hook comes sooner and comes back sooner)
    hk = next(n for (_, n), k in zip(out, kinds) if k == "hook")
    best = None
    for h in sorted({hk, 12 if hk > 12 else hk, 8 if hk > 8 else hk}, reverse=True):
        if h * fb < 14.0:
            continue
        opts = [[h] if k == "hook" else sorted({x for x in (8, 12, 16, 20) if x <= max(8, n)} | ({n} if n < 8 else set()) | ({4} if "hook" in kinds[:i] and 4 * fb >= 14.0 and duration < 150 else set())) if k == "verse" else [x for x in (2, 4, 8) if x <= max(2, n)] + ([0] if k == "bridge" and duration < 150 and not bridge else [])
                for i, ((_, n), k) in enumerate(zip(out, kinds))]
        for c in itertools.product(*opts):
            at = [sum(c[:i]) * fb for i, k in enumerate(kinds) if k == "hook"]
            if at[0] < first - .01 or any(b - a < gap - .01 for a, b in zip(at, at[1:])):
                continue
            off = abs(sum(c) * fb - duration)
            cost = max(0.0, off - room / 2) * 2 + off * .2 + sum(abs(x - n) for x, (_, n) in zip(c, out)) + 6.0 * (hk - h) / 4 + sum(4 for x, k in zip(c, kinds) if k == "bridge" and not x)
            if best is None or cost < best[0]:
                best = (cost, c)
    return [(nm, x) for (nm, _), x in zip(out, best[1]) if x] if best else out


USUAL = 210.0                                                                 # seconds: what a beat gets when nobody asks for a length


def land(secs, fb, want, verse=None, bridge=None, tail=TAIL_S, intro=None, more=False):
    """Version 64: a length that was asked for is the length it gets, give or take a few seconds (a trap soul beat of 180 came out at 148). Whole phrases only: the ending,
    the start and the breaks move first, then all verses alike, then all hooks alike; a break is added where there is room, and where every verse has its fixed length a beat may begin without its intro.
    more (version 65): up to three more verses with a break between them, for a long beat of short verses (new jack swing, 4:02 where 4:23 was asked for). verse: the bars every verse was asked to have."""
    kind = lambda nm: nm.rstrip("0123456789")
    base = [(kind(nm), int(verse) if verse and kind(nm) == "verse" else n) for nm, n in secs]
    goal, near_ = float(want) - tail, max(4.0, 1.1 * fb)
    if abs(sum(n for _, n in base) * fb - goal) <= near_:
        return _numbered(base)
    cap = lambda s: max(2, int(s / fb) // 2 * 2)
    first = lambda L: next((sum(n for _, n in L[:i]) * fb for i, (k, _) in enumerate(L) if k == "hook"), 0.0)
    latest = first(base) + 4.0 if verse else max(62.0, first(base))           # (a hook that was asked for early stays early)
    body = [i for i, (k, _) in enumerate(base) if k in ("verse", "hook")]
    shapes = [(0, base)]
    if bridge is not False and len(body) > 1:
        spots = [i for i in body[1:] if base[i - 1][0] != "bridge"]           # (never two breaks in a row)
        last, mid = spots[-1:], spots[: max(0, len(spots) - 1)][len(spots) // 2 - 1:][:1]
        for add in ([last] if last else []) + ([sorted(last + mid)] if mid else []):
            L = list(base)
            for i in reversed(add):
                L.insert(i, ("bridge", 4))
            shapes.append((3 * len(add), L))
    v_ = int(verse) if verse else next((n for k, n in reversed(base) if k == "verse"), 8)
    at = body[-1] + 1 if body else len(base)
    shapes += [(c + 4, L[:len(L) - (len(base) - at)] + [("verse", v_)] + L[len(L) - (len(base) - at):]) for c, L in list(shapes)]
    if more:
        gap = [("bridge", 4)] if bridge is not False else []
        shapes += [(c + 4 * k, L[:at_] + [("verse", v_)] + (gap + [("verse", v_)]) * (k - 1) + L[at_:]) for c, L in shapes[:len(shapes) // 2] for at_ in [len(L) - (len(base) - at)] for k in (2, 3)]
    best = None
    for c0, L in shapes:
        ends = lambda k, s: sorted({n for q, n in L if q == k} | set(range(2, cap(s) + 1, 2))) if any(q == k for q, _ in L) else [0]
        for i, o, b, v, h in itertools.product(ends("intro", 16.0) + ([0] if verse and intro is not True and len(L) > 1 and L[0][0] == "intro" and L[1][0] == "verse" else []), ends("outro", 17.4), (-4, -2, 0, 2, 4), (0,) if verse else (-4, 0, 4), (-4, 0, 4)):
            C = [(k, i if k == "intro" else o if k == "outro" else max(2, min(max(n, cap(20.5)), n + b)) if k == "bridge" else max(min(n, 8), n + v) if k == "verse" else max(min(n, 8), n + h)) for k, n in L]
            c1 = 6 if not i and any(q == "intro" for q, _ in L) else 0
            if any(k == "verse" and n * fb > 62.0 and not verse for k, n in C) or first(C) > latest or any(k == "hook" and not 13.0 <= n * fb <= 42.0 for k, n in C) and h:
                continue
            off = abs(sum(n for _, n in C) * fb - goal)
            cost = c0 + c1 + off + 3 * max(0.0, off - near_) + sum(abs(n - m) * (.25 if k in ("intro", "outro", "bridge") else .5 if k == "verse" else 1.0) for (k, n), (_, m) in zip(C, L))
            if best is None or cost < best[0]:
                best = (cost, C)
    return _numbered([x for x in (best[1] if best else base) if x[1]])


def fits(secs, fb, want, tail=TAIL_S, *how) -> list:
    """Version 66: land(), and when the hooks and verses that were asked for would run far over the length that was asked for, the last verse goes together with its hook until it is close
    (16 bar verses and 4 hooks in a slow drill beat: 6:34 where 2:00 was asked for). One verse and one hook always stay."""
    kind = lambda nm: nm.rstrip("0123456789")
    late = lambda L: sum(n for _, n in L) * fb + tail - float(want)
    best = now = land(secs, fb, want, *how[:2], tail, *how[2:])
    while late(now) > max(20.0, .15 * float(want)):
        at = lambda k, end: [i for i, (nm, _) in enumerate(secs[:end]) if kind(nm) == k]
        hooks, verses = at("hook", None), at("verse", None)
        if len(verses) < 2:
            break
        b = hooks[-1] if len(hooks) > 1 else verses[-1]                       # (one hook left: a verse goes on its own)
        a = (at("verse", b) or [b])[-1] if len(hooks) > 1 else b
        a -= 1 if a and kind(secs[a - 1][0]) == "bridge" and a - 1 > 0 else 0
        gone = [x for x in secs[a:b + 1] if kind(x[0]) == "bridge"]
        secs = list(secs[:a]) + list(secs[b + 1:])
        if how[1] is True and gone and not at("bridge", None):                # (a break that was asked for stays: it leads into the last hook)
            secs.insert((at("hook", None) or at("verse", None))[-1], gone[0])
        now = land(secs, fb, want, *how[:2], tail, *how[2:])
        if abs(late(now)) < abs(late(best)):
            best = now
    return best


NO_HOOKS_SAYS = "Over 5:00 a beat plays without hooks - hooks don't work in a beat this long."   # (the Mixer's own words, mixer.js)


def length_says(got, asked) -> str:
    t = lambda s: f"{int(round(s)) // 60}:{int(round(s)) % 60:02d}"
    return f"The beat is {t(got)} long, not {t(asked)} - the hooks and verse lengths that were asked for don't fit in that."


def hooks_say(got, asked, length) -> str:
    return f"Hooks: {int(got)}, not {int(asked)} - more don't fit in {int(round(length)) // 60}:{int(round(length)) % 60:02d} with verses this long."


def _numbered(L):
    n, out = {}, []
    for k, x in L:
        if k in ("verse", "hook"):
            n[k] = n.get(k, 0) + 1
        out.append((f"{k}{n[k]}" if k in n else k, int(x)))
    return out


# ---------------------------------------------------------------- 2. the hook's own sound, verses that fill up
def _on(S, p, t0, t1):
    return any(t0 - .03 <= n[0] < t1 - .03 for n in S.notes.get(p) or [])


def _cut(S, p, t0, t1):
    S.notes[p] = [n for n in S.notes[p] if not t0 - .03 <= n[0] < t1 - .03]


def own_sound(S, seed, named=()):
    """The part nobody hears before the hook. Never an instrument he named (that one he wants to hear all the way)."""
    T = S.bar_s
    h = next(((b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("hook")), None)
    if not h or not any(k.startswith("verse") for k, _, _ in S.sections):
        return None
    r = random.Random(f"{seed or 1}:own-sound")
    bed = ((S.design or {}).get("carry") or {}).get("bed")
    can = [p for p in SOFT if not (p == "arp" and (S.design or {}).get("figure")) and _on(S, p, *h) and S.inst.get(p) and str(S.inst[p]).rstrip("7") not in named and sum(_on(S, q, *h) for q in MEL) >= 3
           and S.inst.get(p) not in {S.inst.get(q) for q in MEL if q != p}]    # (the same instrument in another part would give it away)
    if not can:
        return None
    free = [p for p in can if p != bed] or can
    p = r.choice(sorted(free, key=lambda q: q not in ("counter", "arp", "double"))[:2])
    S.design["hook_sound"] = p
    return p


def keep_own(S):
    p = (S.design or {}).get("hook_sound")
    if not p:
        return
    for k, b, n in S.sections:
        if not k.startswith("hook"):
            _cut(S, p, b * S.bar_s, (b + n) * S.bar_s)


def fill_up(S):
    """A verse never has more going on at its start than right before the hook, and begins one part lighter where it can."""
    pf = max(1, int(round(S.bpm / S.felt)))
    T, step, out = S.bar_s, 4 * pf, 0
    for k, b0, nb in S.sections:
        if not k.startswith("verse") or nb < 2 * step:
            continue
        blocks = [(a * T, min(b0 + nb, a + step) * T) for a in range(b0, b0 + nb, step)]
        on = lambda t: [p for p in MEL if _on(S, p, *t)]
        last = len(on(blocks[-1]))
        for i, t in enumerate(blocks[:-1]):
            here = on(t)
            top = max(2, last - (1 if i < len(blocks) / 2 else 0))
            for p in ("arp", "counter", "double", "pad", "lead"):
                if len(here) <= top:
                    break
                if p in here and not (k == "verse1" and i == 0 and p in (((S.design or {}).get("carry") or {}).get("bed"), "lead")):   # (the intro's loop goes on)
                    _cut(S, p, *t)
                    here.remove(p)
                    out += 1
    return out


# ---------------------------------------------------------------- 3. every hook is led into its own way
def lead_in(S, seed, strict=False, hook_drop=None):
    if hook_drop == "off":                                                                   # his Mixer: no drop before the hook
        return []
    r = random.Random(f"{seed or 1}:into")
    pf = max(1, int(round(S.bpm / S.felt)))
    T = S.bar_s
    ways = [w for w in INTO.get(S.genre) or INTO["hip hop"] if not (hook_drop == "on" and w == "drums")]   # ("on" = the drums do stop)
    r.shuffle(ways)
    order = list(dict.fromkeys(ways))
    import tuning
    if tuning.now() >= 53 and hook_drop != "on" and S.genre not in ("trap", "drill", "rage", "plugg", "phonk"):   # two ways a beat, and only one of them a full stop: three different tricks in three minutes were a show, not a song
        order = [w for i, w in enumerate(order) if w not in ("stop", "alone") or not any(q in ("stop", "alone") for q in order[:i])][:2]
    said, i = [], 0
    for j, (k, b0, nb) in enumerate(S.sections):
        if not k.startswith("hook") or not j or S.sections[j - 1][0].startswith(("intro", "hook")) or S.sections[j - 1][2] < 4 * pf:
            continue
        way, i = order[i % len(order)], i + 1
        t1 = b0 * T
        t0 = t1 - pf * T                                                      # the last bar you count
        if strict and way != "drop":
            way = "drop"
        if way == "alone":
            S.drums = [n for n in S.drums if not t0 - .03 <= n[0] < t1 - .03]
            S.notes["bass"] = _short(S.notes.get("bass"), t0, t1)
            if not any(_on(S, p, t0, t1) for p in ("chords", "lead", "pad")):
                way = "drop"
        elif way == "drums":
            half = t1 - pf * T / 2
            if sum(half - .03 <= n[0] < t1 - .03 for n in S.drums) < 2:         # nobody there to carry it: the snare and the hats of the bar before
                src = [n for n in S.drums if t0 - pf * T / 2 - .03 <= n[0] < t0 - .03 and n[1] in ("snare", "clap", "hat", "rim")]
                new = [(n[0] + pf * T,) + tuple(n[1:]) for n in src if n[0] + pf * T < t1 - .03]
                S.drums = sorted(S.drums + [n for n in new if not any(abs(n[0] - x[0]) < .06 for x in S.drums)], key=lambda n: n[0])
            for p in MEL:
                S.notes[p] = _short(S.notes.get(p), half, t1)
        elif way == "stop":
            q = t1 - min(pf * T / 4, 1.1)                                     # one beat you count
            S.drums = [n for n in S.drums if not q - .03 <= n[0] < t1 - .03]
            for p in MEL + ("bass",):
                S.notes[p] = _short(S.notes.get(p), q, t1)
        said.append(way)
    S.design["into"] = said
    return said


def no_air(S):
    """With fewer parts a verse or a bridge could fall silent for a second: the chord before it rings on instead."""
    beat, T = 60.0 / S.bpm, S.bar_s
    a0, a1 = S.sections[1][1] * T if len(S.sections) > 1 else 0.0, S.sections[-1][1] * T
    hooks = [(b * T, (b + n) * T) for k, b, n in S.sections if k.startswith("hook")]
    for _ in range(2):
        iv = sorted([(d[0], d[0] + .15) for d in S.drums] + [(n[0], n[0] + n[2]) for p in S.notes for n in S.notes[p] or []])
        reach, holes = None, []
        for a, b in iv:
            if reach is not None and a - reach > 2.0 * beat and a0 <= reach < a1 and not any(abs(a - h) < .05 or h <= reach < e - .05 for h, e in hooks):
                holes.append((reach, a))
            reach = b if reach is None else max(reach, b)
        for r0, r1 in holes:
            for p in ("chords", "pad", "lead", "counter", "bass"):
                before = [n for n in S.notes.get(p) or [] if n[0] < r0 + .02 and n[0] > r0 - 8 * beat]
                if before:
                    t = max(n[0] for n in before)
                    S.notes[p] = [(n[0], n[1], max(n[2], r1 - n[0] - .15 * beat), n[3]) + tuple(n[4:]) if n[0] > t - .08 and n[0] <= t else n for n in S.notes[p]]
                    break


def _short(ns, t0, t1):
    """Nothing starts in t0..t1, and what rings into it is let go."""
    out = []
    for n in ns or []:
        if t0 - .03 <= n[0] < t1 - .03:
            continue
        if n[0] < t0 and n[0] + n[2] > t0 + .05:
            n = (n[0], n[1], max(.08, t0 - n[0]), n[3]) + tuple(n[4:])
        out.append(n)
    return out


# ---------------------------------------------------------------- 4. an ending, not a cut
TAIL = TAIL_S


def ending(S):
    """The last bar is played to its end, and the first chord closes the song."""
    end = S.n_bars * S.bar_s
    for p in list(S.notes):
        S.notes[p] = [n for n in S.notes[p] if n[0] < end - .03]
    S.drums = [n for n in S.drums if n[0] < end - .03]
    ns = sorted(S.notes.get("chords") or [])
    if ns:
        t, ch = ns[0][0], {}
        for n in ns:                                                          # (a broken chord: its notes together, once)
            if n[0] < t + S.bar_s * .98:
                ch.setdefault(n[1], n)
        ch = sorted(ch.values(), key=lambda n: n[1])[:4]
        long_ = min(TAIL - .4, max(n[2] for n in ns))                         # (an instrument played short ends short)
        S.notes["chords"] = ns + [(end + .012 * i, n[1], long_, round(n[3] * .9, 3)) + tuple(n[4:]) for i, n in enumerate(ch)]
    S.design["ends"] = True


def drift(S, seed, named=()):
    """Version 47: a long beat (background music, no hooks) keeps moving. From one verse to the next one or two parts rest and others come back, never the
    same set twice in a row; the chords, the bass and the drums carry on, and an instrument somebody named rests only when nothing else can."""
    if S.duration <= HOOKS_UNTIL or any(k.startswith("hook") for k, _, _ in S.sections):
        return 0
    r, T, before, used, out = random.Random(f"{seed or 1}:drift"), S.bar_s, None, {}, 0
    for i, (k, b, n) in enumerate([s for s in S.sections if s[0].startswith("verse")]):
        t = (b * T, (b + n) * T)
        here = [p for p in MEL if _on(S, p, *t)]
        ways = [()]
        if len(here) >= 2:
            rest = [p for p in here if p != "chords"]
            most = min(2, len(here) - (1 if "chords" in here and len(here) == 2 else 2))   # (two parts at least, or the chords by themselves)
            ways += [c for m in range(1, most + 1) for c in itertools.combinations(rest, m)]
        def cost(c):
            left = tuple(p for p in here if p not in c)
            return (left == before) * 50 + used.get(left, 0) * 6 + (3 if i % 3 == 0 else 1) * len(c) + 8 * sum(str(S.inst.get(p)).rstrip("7") in named for p in c) + r.random()
        c = ways[0] if i == 0 else min(ways, key=cost)                        # (the first verse plays it all: what the beat is made of)
        for p in c:
            _cut(S, p, *t)
            out += 1
        before = tuple(p for p in here if p not in c)
        used[before] = used.get(before, 0) + 1
    if out:
        S.design["drift"] = out
    return out


def stops_at(mix, sr, end, L):
    """Version 44: where the file ends, in samples - a quarter second after the last chord has died away (50 dB under the loudest moment), not after a fixed time:
    a piano that is played short left up to two seconds of nothing. Never before the last bar is over, never later than L."""
    import numpy as np
    a, peak = int(end * sr), float(np.abs(mix[:L]).max()) + 1e-9
    on = np.flatnonzero(np.abs(mix[a:L]).max(1) > peak * 10 ** (-50 / 20)) if L > a else []
    last = a + (int(on[-1]) if len(on) else 0)
    return min(L, max(a + int(.4 * sr), last + int(.25 * sr)))


def say(S):
    d, b = S.design or {}, []
    if d.get("hook_sound"):
        import composer as C
        b.append(f"the {C.NAMES_EN.get(S.inst.get(d['hook_sound']), str(S.inst.get(d['hook_sound'])).replace('_', ' '))} is only heard in the hooks")
    if d.get("into"):
        b.append("into the hooks: " + ", ".join(SAYS[w] for w in d["into"]))
    if d.get("drift"):
        b.append("a long beat without hooks: instruments rest and come back from verse to verse")
    if d.get("ends"):
        b.append(f"{int(S.duration) // 60}:{int(S.duration) % 60:02d} long, every section at its natural length")
    return "the story: " + "; ".join(b) if b else ""
