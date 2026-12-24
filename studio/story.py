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
def natural(secs, fb, duration, slack=16.0):
    """Sections in counted bars with lengths people play: verses 8 / 12 / 16 / 20, bridges 2 / 4 / 8, outros 2 / 4 - as close to `duration` as that gets."""
    near4 = lambda n, top: sorted({max(4, n // 4 * 4), min(top, max(4, -(-n // 4) * 4)), min(top, max(4, n // 4 * 4 + 4)), max(4, n // 4 * 4 - 4)})
    vmax = max(8, int(48.0 / fb) // 4 * 4)
    opts = []
    for nm, n in secs:
        k = nm.rstrip("0123456789")
        if k == "verse":
            opts.append([x for x in near4(n, max(vmax, n // 4 * 4)) if x >= min(8, n)] or [8])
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
    can = [p for p in SOFT if _on(S, p, *h) and S.inst.get(p) and str(S.inst[p]).rstrip("7") not in named and sum(_on(S, q, *h) for q in MEL) >= 3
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
TAIL = 2.4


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


def say(S):
    d, b = S.design or {}, []
    if d.get("hook_sound"):
        import composer as C
        b.append(f"the {C.NAMES_EN.get(S.inst.get(d['hook_sound']), str(S.inst.get(d['hook_sound'])).replace('_', ' '))} is only heard in the hooks")
    if d.get("into"):
        b.append("into the hooks: " + ", ".join(SAYS[w] for w in d["into"]))
    if d.get("ends"):
        b.append(f"{int(S.duration) // 60}:{int(S.duration) % 60:02d} long, every section at its natural length")
    return "the story: " + "; ".join(b) if b else ""
