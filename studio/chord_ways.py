"""How a beat's chords are held, where, when, for how long and through what (version 52).

Counted on 45 beats in a row, of every genre: the chords lay on nearly the same ten keys (56 to 66), in the same close grip, struck on beat 1 and held to the end,
and two of five came from the same two electric pianos. The chords themselves were different, the SOUND of a chord was not: that is what was heard again and again.

Every beat now gets a way of its own, made of five choices:
  grip     close, open (the second note from the top an octave down), spread (a tenth), shell (third and seventh), block (the top note doubled below)
  centre   where on the keyboard: from dark (54) to high (68)
  when     on the one; the upper notes later; struck again; an eighth ahead of the bar; behind the beat
  len      how much of its room a chord fills: a chord that ends leaves air, one that rings doesn't
  look     what the player's sound went through: played clean, sampled high and slowed down (dusty), sampled low and sped up (chip), phaser, chorus, tremolo, a pushed amp,
           a closed filter
Many are drawn, with what suits the genre and the instrument more likely; the one least like the last beats of ALL genres stays. Nothing changes a chord's notes, only where they
lie. What the user set by hand (a part's tone, a named playing) stays. Whether a way goes with the rest of the beat counts as well (misfit), and every style leans its
own way (LEANS). The numbers are knobs: chord.ideas, chord.fit, chord.far, chord.looks (tuning.py)."""
import math
import random

import numpy as np

import keys as K
import tuning

SINCE = 52
TOP = 77                                                                       # above it the tune and the voice live
EP = {"epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli", "fm_piano"}
GRIPS = ("close", "open", "spread", "shell", "block")
CENTRES = (54, 57, 60, 63, 66, 68)
WHENS = ("one", "split", "again", "push", "late")
LOOKS = ("clean", "dusty", "chip", "phaser", "chorus", "tremolo", "amp", "filter", "echo")
OLD = {"grip": "close", "centre": 61, "when": "one", "len": 1.0, "look": "clean"}          # what every beat before this version did
SOFT = {"neo soul", "r&b", "jazz rap", "jazzhop", "lo-fi", "boom bap", "deep house", "trap soul", "pluggnb", "new jack swing", "hip hop"}
DARK = {"trap", "drill", "uk drill", "ny drill", "chicago drill", "jersey drill", "jerk drill", "brazilian phonk", "milwaukee", "phonk", "drift phonk", "memphis rap", "detroit", "dark plugg", "rage", "crunk"}
CLUB = {"house", "deep house", "tech house", "afro house", "dance pop", "jersey club"}
SAMPLED = {"boom bap", "jazz rap", "jazzhop", "lo-fi", "phonk", "drift phonk", "memphis rap", "hip hop"}   # chords off a record: played there, turned slower here
FAMILY = {"ep": dict(clean=2, dusty=1.6, phaser=2, chorus=1.8, tremolo=1.8, amp=1.2, filter=.8, echo=.7), "piano": dict(clean=3, dusty=2.6, chip=.8, chorus=.4, filter=1.4, echo=.9),
          "organ": dict(clean=2, dusty=1, chorus=1, tremolo=2, amp=2, filter=.8), "pad": dict(clean=2, phaser=1.8, chorus=1, filter=1.8, tremolo=.7, echo=.3),
          "guitar": dict(clean=3, dusty=1.8, phaser=1, chorus=1.8, tremolo=1, echo=1), "other": dict(clean=3.5, dusty=2, chip=.4, filter=1.2, echo=.6)}
#  what a style leans to, beside its instrument (1 = as likely as anywhere; what isn't here is 1)
LEANS = {"neo soul": dict(phaser=1.6, tremolo=1.6, push=1.5, open=1.3, echo=.4), "r&b": dict(chorus=1.3, push=1.2, echo=.7), "trap soul": dict(filter=2, chorus=1.4, late=1.4, amp=.4, echo=1.4),
         "new jack swing": dict(chorus=1.8, block=3, clean=1.5, dusty=.2, late=.3), "synth-pop": dict(chorus=2.5, dusty=.1, late=.2, echo=1.5, close=1.4), "dance pop": dict(block=1.6, filter=1.5, dusty=.2, late=.2),
         "pop": dict(clean=1.6, dusty=.25, spread=1.4, late=.4), "house": dict(filter=1.5, clean=1.4, echo=1.3, late=.2, block=1.5), "deep house": dict(filter=1.8, echo=2, chorus=1.3, late=.5, amp=.3),
         "tech house": dict(filter=2.5, echo=2, late=.1, phaser=.6), "afro house": dict(filter=1.5, echo=2, late=.4, open=1.3), "jersey club": dict(chip=1.5, clean=1.4, late=.2),
         "boom bap": dict(dusty=1.5, filter=1.5, late=1.3, chorus=.3, echo=.3, phaser=.6), "jazz rap": dict(dusty=1.6, open=1.4, shell=1.4, late=1.4, chorus=.3, echo=.3), "jazzhop": dict(dusty=1.6, shell=1.4, tremolo=1.4, late=1.4, chorus=.5),
         "lo-fi": dict(dusty=1.8, filter=1.6, late=1.5, tremolo=1.3, amp=.6), "hip hop": dict(dusty=1.2, filter=1.3), "g-funk": dict(phaser=1.4, amp=1.2, late=.4, echo=.3, tremolo=1.3),
         "modern west coast": dict(clean=2.5, phaser=.3, late=.2, push=.5), "phonk": dict(dusty=1.6, filter=1.5, amp=1.3, chorus=.4), "memphis rap": dict(dusty=2.2, filter=1.6, amp=1.3, chorus=.2, phaser=.3, close=1.4),
         "drift phonk": dict(amp=1.6, dusty=1.4, chorus=.5), "brazilian phonk": dict(amp=1.8, dusty=1.3, late=.2), "detroit": dict(clean=2.5, amp=1.5, echo=.2, late=.2, chorus=.2), "milwaukee": dict(clean=2, late=.2, echo=.4),
         "crunk": dict(clean=1.8, amp=1.8, late=.2, echo=.3), "new orleans bounce": dict(clean=1.8, amp=1.5, late=.2), "drill": dict(clean=1.3, filter=1.4, echo=1.5), "uk drill": dict(filter=1.5, echo=1.6), "ny drill": dict(filter=1.4, echo=1.4),
         "jersey drill": dict(clean=1.6, chip=1.4, late=.2), "jerk drill": dict(clean=1.6, filter=1.3, late=.3), "chicago drill": dict(clean=2, late=.2, echo=.6), "trap": dict(filter=1.4, echo=1.5, clean=1.2), "rage": dict(phaser=1.4, chorus=1.5, dusty=.2, late=.2, amp=1.4), "plugg": dict(chorus=1.4, echo=1.5, amp=.3),
         "pluggnb": dict(chorus=1.6, phaser=1.3, push=1.4, echo=1.3, amp=.3), "dark plugg": dict(filter=1.8, echo=1.5, dusty=1.3), "jerk": dict(clean=1.8, late=.2, echo=.8)}
WEIGH = {"grip": 1.0, "centre": 1.0, "when": .8, "len": .4, "look": 1.3}
AGO = (1.0, .85, .7, .55, .45, .35, .28, .22, .16, .1)                         # how much a beat that long ago still counts


def family(x):
    x = K.base(x)
    return "ep" if x in EP else "piano" if x in K.KEYS else "organ" if x in K.ORGANS | {"pipe_organ"} else "pad" if x in K.PADS else "guitar" if x.startswith(("guitar", "nylon")) else "other"


def seen(beats):
    """What the last beats' chords were, newest first, small enough to be kept with a beat (the beat must be played again the same way years later)."""
    out = []
    for q in list(beats or [])[:len(AGO)]:
        w = (q.get("design") or {}).get("chord_way") if isinstance(q, dict) else None
        out.append({**OLD, **{k: w[k] for k in OLD if k in (w or {})}, "on": str((q.get("inst") or {}).get("chords") or "")})
    return out


def tired(x, last):
    """How much a chord instrument is left out because the last beats, of any genre, had it (1 = not at all)."""
    k = 1.0
    for q, same, kin in zip(last or (), (.3, .45, .6, .75), (.6, .75, .85, .95)):
        k *= same if q["on"] == x else kin if q["on"] and family(q["on"]) == family(x) and family(x) in ("ep", "piano") else 1.0
    return k


def like(a, b):
    """0 to 1: how much two ways sound the same."""
    s = {"grip": a["grip"] == b["grip"], "centre": max(0.0, 1 - abs(a["centre"] - b["centre"]) / 7), "when": a["when"] == b["when"],
         "len": max(0.0, 1 - abs(a["len"] - b["len"]) / .4), "look": a["look"] == b["look"]}
    return sum(WEIGH[k] * float(v) for k, v in s.items()) / sum(WEIGH.values())


def suits(who, x):
    """What is likely here: {choice: {value: weight}}."""
    fam, dark, soft, club = family(x), who in DARK, who in SOFT, who in CLUB
    grip = dict(close=1.2, open=2 if not dark else 1.4, spread=1.4, shell=2 if soft or who == "g-funk" else 1.2 if dark else .5, block=1.2 if club or who in ("pop", "synth-pop") else .3)
    cen = {54: 1.6 if dark else .8, 57: 1.5 if dark else 1.1, 60: 1, 63: 1, 66: .5 if dark else 1.2, 68: .3 if dark else .9}
    if fam in ("pad", "organ"):                                                # a held sound up there covers the voice
        cen[66], cen[68] = .4, 0
    when = dict(one=1.2, split=1.4 if fam in ("ep", "piano", "guitar") else .4, again=1.5 if fam in ("ep", "piano", "organ", "guitar") else 0,
                push=1.2 if soft or club or who == "g-funk" else .4, late=.9 if soft else .4)
    look = dict(FAMILY[fam])
    if tuning.now() >= 53 and fam == "guitar":                                 # wood and nylon are recorded as they are; an electric one may swirl
        look = dict(clean=3, dusty=2, filter=1) if x != "guitar" and "hollow" not in x else dict(look, tremolo=.5)
    for k, on, much in (("dusty", who in SAMPLED, 2.2), ("dusty", who in ("pop", "synth-pop", "g-funk", "rage") or club, .3), ("phaser", who in ("g-funk", "neo soul", "r&b"), 1.8),
                        ("chorus", who in ("r&b", "pop", "synth-pop", "new jack swing", "trap soul"), 1.8), ("chip", not (club or who in ("boom bap", "hip hop")), 0),
                        ("amp", who in ("g-funk", "crunk", "boom bap"), 1.4), ("filter", club or who in ("trap", "hip hop"), 1.4)):
        if on and k in look:
            look[k] *= much
    for q in (grip, when, look):
        for k in q:
            q[k] *= LEANS.get(who, {}).get(k, 1)
    return {"grip": grip, "centre": cen, "when": when, "look": look}


def _draw(r, w):
    w = {k: v for k, v in w.items() if v > 0}
    return r.choices(list(w), weights=list(w.values()))[0]


def around(S):
    """The rest of this beat, as far as the chords have to live with it: where the tune lies, how much is going on, where snare, kick and bass land, how quick it is."""
    T, st = S.bar_s, S.bar_s / 16
    ns = lambda p: S.notes.get(p) or []
    places = lambda ts: [int(round(t / st)) % 16 for t in ts]
    share = lambda q: {k: q.count(k) / max(1, S.n_bars) for k in set(q)}
    tune = [n[1] + (((S.design or {}).get("oct") or {}).get("lead", 0) if tuning.now() >= 53 else 0) for n in ns("lead")]   # (where it is heard, not where it is written)
    tone = (S.design or {}).get("tone") or {}
    return {"dark": sum(tone.get(p) in ("dark", "warm") for p in ("lead", "arp", "double", "counter") if ns(p)), "tune": float(np.median(tune)) if tune else None, "busy": sum(len({round(n[0] / st) for n in ns(p)}) for p in ("lead", "counter", "arp")) / max(1, S.n_bars),
            "low": share(places(sorted({round(n[0], 2) for n in ns("bass")} | {round(x[0], 2) for x in S.drums if x[1] == "kick"}))),
            "snare": {k for k, v in share(places([x[0] for x in S.drums if x[1] in ("snare", "clap") and x[2] > .5])).items() if v > .4}, "felt": float(S.felt), "pf": max(1, int(round(S.bpm / S.felt))),
            "lies": {p: float(np.median([n[1] for n in ns(p)])) for p in ("pad", "double") if ns(p)}}


def misfit(w, a):
    """0 = made for this beat. What a producer hears when he tries a chord sound under a finished groove."""
    c = 0.0
    if a["tune"] is not None:                                                  # the chords' upper notes in the tune's own place hide it
        c += .5 * max(0.0, 1 - abs(a["tune"] - (w["centre"] + 4)) / 7)
    if w["when"] in ("split", "again", "late", "push"):
        q = (w["at"] if w["when"] != "push" else 14) * a["pf"] % 16
        if (q - 1) % 16 in a["snare"]:                                         # right behind the snare: one long "daah"
            c += .8
        elif q in a["snare"]:
            c += .2
        c += -.12 if a["low"].get(q, 0) > .3 else .15 if max(a["low"].get((q + 1) % 16, 0), a["low"].get((q - 1) % 16, 0)) > .4 else 0   # with the low end, or stumbling beside it
    if a["busy"] > 12:                                                         # much going on: few notes, that end
        c += .2 * (w["when"] == "again") + .15 * (w["grip"] == "block") + .15 * (w["len"] > .9) + .2 * (w["look"] in ("echo", "chorus"))
    elif a["busy"] < 5:                                                        # little else: the chords carry it
        c += .25 * (w["len"] < .7) + .12 * (w["grip"] == "shell")
    if a.get("dark", 0) >= 2:                                                  # the others are dark already: somebody has to have a top
        c += {"filter": .5, "dusty": .25}.get(w["look"], 0)
    if a["felt"] > 115:
        c += .2 * (w["when"] in ("late", "split")) + .1 * (w["look"] == "tremolo")
    elif a["felt"] < 80:
        c += .15 * (w["len"] < .6)
    return c


def choose(seed, who, x, last=(), beat=None):
    """This beat's way. last: seen(); beat: around(), what it has to go with."""
    r, W = random.Random(f"{seed}:chord-way"), suits(who, x)
    best = None
    for _ in range(max(1, int(tuning.get("chord.ideas", who)))):
        w = {k: _draw(r, W[k]) for k in ("grip", "centre", "when", "look")}
        w["len"] = r.choice((.55, .7, .85, 1.0, 1.0) if family(x) != "pad" else (.8, 1.0, 1.0))
        w["at"] = r.choice((2, 3, 6, 8) if w["when"] == "split" else (7, 8, 10, 11) if w["when"] == "again" else (1, 2) if w["when"] == "late" else (1, 2, 2))
        cost = (misfit(w, beat) * tuning.get("chord.fit", who) if beat else 0) + sum(a * like(w, q) for a, q in zip(AGO, last or ())) * tuning.get("chord.far", who) + r.random() * .4
        if best is None or cost < best[0]:
            best = (cost, w)
    w = best[1]
    if r.random() > tuning.get("chord.looks", who):
        w["look"] = "clean"
    u = lambda a, b, n=2: round(r.uniform(a, b), n)
    w["how"] = {"dusty": lambda: {"turn": r.choice((3, 4, 5)), "top": u(3800, 6200, 0)}, "chip": lambda: {"turn": -r.choice((2, 3))}, "phaser": lambda: {"hz": u(.12, .55), "mix": u(.35, .6), "low": u(280, 520, 0), "wide": u(1.6, 2.6)},
                "chorus": lambda: {"hz": u(.35, 1.1), "mix": u(.3, .5), "ms": u(9, 16, 1), "deep": u(1.2, 2.6)}, "tremolo": lambda: {"per": r.choice((2, 4, 4, 8)), "deep": u(.18, .4) if tuning.now() < 53 else u(.14, .28), **({"hz": u(3.6, 6.2, 1)} if tuning.now() >= 53 else {}), "pan": r.random() < .6},
                "amp": lambda: {"push": u(.35, .7), "top": u(4200, 7000, 0)}, "filter": lambda: {"top": u(1800, 3200, 0), "open": u(.15, .3)}, "echo": lambda: {"steps": r.choice((3, 3, 4, 6)), "mix": u(.16, .3), "top": u(1800, 3200, 0)}, "clean": dict}[w["look"]]()
    return w


def grip(ms, how, centre, root, lo, hi, last=None):
    """The same chord as other fingers hold it: its notes round `centre`, inside the instrument."""
    import composer as C
    pcs = sorted({m % 12 for m in ms}, key=lambda p: (p - root) % 12)
    if len(pcs) < 3:
        return sorted(set(ms))
    if how == "shell":                                                         # the third and the seventh say it all; a plain triad keeps its root and third
        deg = {(p - root) % 12: p for p in pcs}
        third = next((deg[d] for d in (3, 4, 5, 2) if d in deg), None)
        other = next((deg[d] for d in (10, 11, 9) if d in deg), deg.get(7, deg.get(0)))
        colour = next((deg[d] for d in (2, 5) if d in deg and deg[d] != third), None) if len(pcs) > 3 else None
        pcs = [p for p in (third, other, colour) if p is not None]
        if len(set(pcs)) < 2:
            return sorted(set(ms))
    v = sorted(C.voice(pcs, last, centre - 8, centre + 8))
    if how == "open" and len(v) >= 3:
        v = sorted([m for m in v if m != v[-2]] + [v[-2] - 12])
        if v[-1] + 12 <= hi and sum(v) / len(v) < centre - 5:
            v = sorted(v[1:] + [v[0] + 12]) if len(v) > 3 else v
    elif how == "spread" and len(v) >= 3:
        v = sorted([v[0]] + v[2:] + [v[1] + 12])
    elif how == "block" and len(v) >= 3:
        v = sorted(set(v + [v[-1] - 12]))
    for _ in range(6):                                                         # nothing thick down low, nothing the instrument hasn't got
        i = next((i for i in range(len(v) - 1) if v[i + 1] - v[i] < 7 and v[i] < 48), None)
        out = next((m for m in v if m < max(lo, 40)), None) if i is None else v[i]
        if out is None:
            break
        v = sorted({m if m != out else m + 12 for m in v})
    v = sorted({m - 12 * max(0, math.ceil((m - hi) / 12)) for m in v})
    return C.no_sting(v, v, root) if hasattr(C, "no_sting") else K.no_sting(v, v, root)


def _root(S, t):
    b = max(0, min(len(S.chords) - 1, int((t + .06) / S.bar_s)))
    deg, sc = S.chords[b]
    return (S.tonic + sc[int(deg) % len(sc)]) % 12


def play(S, who, last=()):
    """Write this beat's chords again in its own way. Before the hooks are copied, so they stay the same."""
    import composer as C
    import instrument_book as IB
    d, x = S.design, K.base(S.inst.get("chords"))
    ns = S.notes.get("chords") or []
    if not ns or not x:
        return ""
    e = IB.entry(S.inst.get("chords")) or {}
    lo, hi = e.get("lo", 40), min(e.get("hi", 88), TOP)
    hands = d.get("keys") or {}
    way = hands.get("way") or d.get("chords")
    chopped = x in K.CHOPPED or bool(d.get("clav")) and x == "clavinet"
    fixed = bool(hands.get("parallel")) or bool((d.get("oct") or {}).get("chords")) or way == "line" or chopped or x in K.VOICES
    w = choose(f"{S.seed}:{getattr(S, 'alt', 0) or 0}", who, x, last, around(S))
    if fixed:                                                                  # his hands have a place of their own there (a moved shape, a dark octave, a figure)
        w = dict(w, grip="close", centre=61, when="one", len=1.0)
    if tuning.now() >= 53 and way == "broken":                                 # a picked chord rings until the next one: cut short it hiccups
        w["len"] = 1.0
    d["chord_way"] = w
    if fixed:
        return say(w)
    T, st, pf = S.bar_s, S.bar_s / 16, max(1, int(round(S.bpm / S.felt)))
    starts = {b0 for _, b0, _ in S.sections}
    ends = {b0: b0 + nb for _, b0, nb in S.sections}
    held, out, prev, was, did, moved = way in ("held", "comp", None), [], None, None, 0, 0
    groups = sorted(C._chord_groups(ns).items())
    for i, (t, g) in enumerate(groups):
        ms, sec = {n[1] for n in g}, max((b for b in starts if b * T <= t + .06), default=0)
        if sec != was:
            was, prev = sec, None                                              # (each hook begins from the same place)
        full, at_one = max(n[2] for n in g), abs((t + .02) % (T * pf) - .02) < .05
        vel = float(np.mean([n[3] for n in g]))
        rest = tuple(g[0][4:])
        v = sorted(ms)
        if len({m % 12 for m in ms}) >= 3:
            v = grip(ms, w["grip"], w["centre"], _root(S, t), lo, hi, prev)
            prev, moved = v, moved + 1
        elif len(ms) == 2 and abs(sum(ms) / 2 - w["centre"]) > 7:
            up = 12 if sum(ms) / 2 < w["centre"] else -12
            v = sorted(m + up for m in ms) if lo <= min(ms) + up and max(ms) + up <= hi and min(ms) + up >= 45 else v
        ln = full * (w["len"] if full > 1.2 * st else 1.0)
        dt = t - g[0][0]
        long_ = held and full >= .7 * T * pf and at_one
        first = abs(t - sec * T) < .06
        did += long_
        if long_ and w["when"] == "split" and len(v) > 2:                      # the left hand, then the right
            q = w["at"] * st * pf
            out += [(t, m, ln, vel) + rest for m in v[:-2]] + [(t + q, m, max(.1, ln - q), vel * .92) + rest for m in v[-2:]]
        elif long_ and w["when"] == "again":
            q = w["at"] * st * pf
            out += [(t, m, min(ln, q * .94), vel) + rest for m in v] + [(t + q, m, max(.12, min(full - q, ln * .6)), vel * .78) + rest for m in (v[1:] if len(v) > 2 else v)]
        elif long_ and w["when"] == "push" and not first:                      # ahead of the bar: what rang before lets go
            q = 2 * st * pf
            out = [(n[0], n[1], max(.06, t - q - n[0] - .01), n[3]) + tuple(n[4:]) if n[0] < t - q < n[0] + n[2] else n for n in out if not t - q - .02 <= n[0] < t - .02]
            out += [(t - q, m, ln + q, vel * .96) + rest for m in v]
        elif long_ and w["when"] == "late" and not first:
            q = w["at"] * st * pf
            out += [(t + q, m, max(.1, ln - q), vel) + rest for m in v]
        else:
            out += [(t - dt, m, ln, vel) + rest for m in v]
        if long_:                                                              # nothing rings over the end of its section
            end = ends.get(sec, S.n_bars) * T
            out = [(n[0], n[1], max(.06, min(n[2], end - n[0] - .01)), n[3]) + tuple(n[4:]) if n[0] >= t - T and n[0] < end else n for n in out]
    S.notes["chords"] = sorted(out, key=lambda n: (n[0], n[1]))
    if not did:                                                                # stabs and strummed chords keep their own places: the memory and the report say so
        w["when"] = "one"
    if not moved:
        w["grip"], w["centre"] = "close", int(np.median([n[1] for n in out]))
    _make_room(S, IB)
    return say(w)


def _make_room(S, IB):
    """The bed under the chords and the layer over them make room: never three parts on the same ten keys."""
    mid = float(np.median([n[1] for n in S.notes["chords"]]))
    for p, side in (("pad", -1), ("double", 1)):
        ns = S.notes.get(p) or []
        if not ns:
            continue
        e, m = IB.entry(S.inst.get(p)) or {}, float(np.median([n[1] for n in ns]))
        if abs(m - mid) >= 5:
            continue
        up = 12 if side > 0 or mid < 57 else -12
        lo, hi = e.get("lo", 40), e.get("hi", 88)
        low, high = min(n[1] for n in ns) + up, max(n[1] for n in ns) + up
        if low >= max(lo, 43) and high <= min(hi, 79):
            S.notes[p] = [(n[0], n[1] + up) + tuple(n[2:]) for n in ns]


SAYS = {"close": "close together", "open": "an open grip", "spread": "spread wide", "shell": "only the notes that matter", "block": "the top note doubled",
        "one": "on the one", "split": "left hand first", "again": "struck again in the bar", "push": "just ahead of the bar", "late": "a little behind",
        "clean": "played clean", "dusty": "like off an old record, slowed down", "chip": "sped up", "phaser": "through a phaser", "chorus": "through a chorus", "tremolo": "with a tremolo",
        "amp": "through a pushed amp", "filter": "behind a closed filter", "echo": "with an echo in time"}


def say(w):
    return f"the chords: {SAYS[w['grip']]}, {'low' if w['centre'] < 58 else 'high' if w['centre'] > 64 else 'in the middle'}, {SAYS[w['when']]}, {SAYS[w['look']]}"


# ---------------------------------------------------------------- the sound
def turn(S, part, notes, hi):
    """How many semitones higher (or lower) the part is played than it is heard: a chord sampled from another key, turned to this one."""
    if part != "chords" or not notes:
        return 0
    n = int((((S.design or {}).get("chord_way") or {}).get("how") or {}).get("turn", 0))
    while n > 0 and max(x[1] for x in notes) + n > hi:
        n -= 1
    return n


def turned(y, n):
    """The recording at another speed: n semitones lower and longer (n > 0), or higher and shorter."""
    q = 2 ** (n / 12.0)
    m = max(2, int(len(y) * q))
    at, i = np.arange(m, dtype=np.float64) / q, np.arange(len(y))
    y = np.asarray(y, np.float32)
    return np.stack([np.interp(at, i, y[:, c]) for c in range(y.shape[1])], 1).astype(np.float32) if y.ndim > 1 else np.interp(at, i, y).astype(np.float32)


def sound(S, x, sr, onepole):
    """The whole part through this beat's look, at the level it had."""
    w = (S.design or {}).get("chord_way") or {}
    look, h = w.get("look", "clean"), w.get("how") or {}
    r0 = float(np.sqrt(np.mean(x ** 2)))
    if look in ("clean", "chip") or r0 < 1e-7:
        return x
    t = np.arange(len(x), dtype=np.float32) / sr
    if look in ("dusty", "filter"):
        y = onepole(onepole(x, h["top"]), h["top"] * 1.3)
        y = y * (1 - h.get("open", 0)) + x * h.get("open", 0)                  # (a filter that shuts everything out makes the beat dull, not deep)
    elif look == "amp":
        pk = float(np.percentile(np.abs(x[::7]), 99.8)) + 1e-9
        k = 1 + 3 * h["push"]
        y = onepole((np.tanh(x / pk * k + .12) - math.tanh(.12)) / math.tanh(k) * pk, h["top"])
        y = y - np.mean(y, 0, keepdims=True)
    elif look == "tremolo":
        per = S.bar_s / max(1, round(h["hz"] * S.bar_s)) if "hz" in h else S.bar_s / h["per"]   # (a real amp's tremolo shivers 4 to 6 times a second; slower it pumps)
        a = np.sin(2 * np.pi * t / per)
        g = np.stack([1 - h["deep"] * (.5 + .5 * a), 1 - h["deep"] * (.5 + .5 * (-a if h["pan"] else a))], 1)
        y = x * g
    elif look == "echo":
        n, wet = int(h["steps"] * S.bar_s / 16 * sr), np.zeros_like(x)
        for k, much in enumerate((1.0, .45, .2), 1):
            if k * n < len(x):
                wet[k * n:] += x[:-k * n, ::-1 if k % 2 else 1] * much
        y = x + onepole(wet, h["top"]) * h["mix"]
    elif look == "chorus":
        y, i = np.empty_like(x), np.arange(len(x), dtype=np.float64)
        for c in range(x.shape[1]):
            at = i - sr / 1000.0 * (h["ms"] + h["deep"] * np.sin(2 * np.pi * h["hz"] * t + c * np.pi / 2))
            y[:, c] = x[:, c] * (1 - h["mix"] * .5) + np.interp(at, i, x[:, c], left=0.0) * h["mix"]
    else:                                                                      # phaser: a few settings of four all-passes, and a slow hand that goes from one to the next
        from hush import lfilter
        n, s = 7, (.5 + .5 * np.sin(2 * np.pi * h["hz"] * t)) * 6
        y = np.zeros_like(x)
        for j in range(n):
            tan = math.tan(math.pi * h["low"] * h["wide"] ** (j / (n - 1) * 2) / sr)
            c = (tan - 1) / (tan + 1)
            z = x
            for _ in range(4):
                z = lfilter([c, 1], [1, c], z, axis=0)
            y += (z * np.clip(1 - np.abs(s - j), 0, 1)[:, None]).astype(np.float32)
        y = x * (1 - h["mix"] / 2) + y * h["mix"]
    return (y * min(1.8, r0 / (float(np.sqrt(np.mean(y ** 2))) + 1e-9))).astype(np.float32)
