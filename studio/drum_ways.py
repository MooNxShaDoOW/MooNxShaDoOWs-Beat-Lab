"""25 Dec, variety 41 - what a drummer (or a sampler) of boom bap, hip hop, lo-fi and their styles does around the main beat. One table; a genre that is not in it plays as before.

Measured before, 12 beats each: the soft snares came at other places in every bar, West Coast and bounce had them too, one soft snare before the 1 was in 98-100% of boom bap's
bar pairs, no clap ever lay on a snare, and every genre shared one list of fills (a rim and a drum taking turns, a snare in 64ths, half time, a kick shifted by a 16th).

What the sources agree on: a ghost snare is about as soft as the hat and sits between the eighths; a section turns by a gap, a crash, a roll or a snare pickup; West Coast's clap
leads on 2 and 4 over an empty clean beat; bounce lives from claps, from snare rolls by hand at the end of 4 or 8 bars, and from a breakdown where the claps go on.
The studio's own choice: which places, how strong, how often, and which turn belongs to which genre. Places are 48ths of a bar (3 = a 16th)."""
import random

ROOTS = ("boom bap", "hip hop", "lo-fi")
G1, G2 = ((21,), (27,), (45,), (33,), (9,)), ((21, 27), (21, 45), (9, 27), (27, 45), (21, 33))
#  none / one / two: how many beats have no ghost, one place, two   fill: ends of a verse's phrase   end: last bar of a section   move: the few special moments
#  clap: (in which share of the beats, where, clap, what the snare keeps, ms after it)
WAYS = {
    "boom bap":           dict(ghost=(0, 5, 4), fill=("snare2", "hole", "kicks", "none"), end=("lead", "drag", "lift"), move=("drop", "pickup", "kick", "stop", "kickless")),
    "jazz rap":           dict(ghost=(0, 5, 4), fill=("snare2", "hole", "none"), end=("lead", "drag", "lift"), move=("drop", "pickup", "kick", "flam")),
    "hip hop":            dict(ghost=(2, 6, 2), fill=("snare2", "hole", "kicks", "none"), end=("lead", "lift"), move=("drop", "pickup", "kick", "stop", "kickless"), clap=(.5, "hook", .5, 1, 4)),
    "modern west coast":  dict(ghost=(1, 0, 0), fill=("hole", "none"), end=("lift",), move=("nokick", "lift", "flam", "kickless"), clap=(1, "all", .9, .8, 0)),
    "new orleans bounce": dict(ghost=(1, 0, 0), fill=("snare4", "hole", "none"), end=("lead",), move=("roll", "stop", "drop"), clap=(1, "hook", .75, .95, 2)),
    "lo-fi":              dict(ghost=(1, 6, 2), fill=("hole", "none", "none"), end=("lift",), move=("kick", "flam", "lift")),
    "jazzhop":            dict(ghost=(1, 5, 3), fill=("hole", "none", "none"), end=("lift", "drag"), move=("kick", "flam", "lift")),
}
# bounce's hands in the hook: eighths with accents, or a figure (16ths of a bar: strength); 4 and 12 are the main ones and lie on the snare
HANDS = ({0: .34, 2: .3, 6: .42, 8: .34, 10: .3, 14: .42}, {2: .32, 6: .44, 10: .32, 14: .44}, {6: .42, 7: .3, 14: .42}, {0: .3, 6: .44, 10: .4}, {3: .36, 6: .44, 11: .36, 14: .42})
SAYS = {"drop": "the drums stop for a beat", "pickup": "two soft snares lead over", "kick": "one more kick", "kickless": "the kick and the bass wait half a phrase", "nokick": "a kick is left out", "lift": "a soft open hat",
        "flam": "a flam", "roll": "a snare roll", "stop": "everybody stops for a beat"}


def pick(genre, style="", seed=1, feel=None, last=()):
    """This beat's way: {"ghosts": {bar of four: [(place, strength)]}, "clap", "hands", "fill", "end", "move"}; None for a genre that is not in the table."""
    W = WAYS.get(style) if style else None
    if genre not in ROOTS:
        return None
    W = W or WAYS[genre]
    r, strict = random.Random(f"{seed}:drum-ways"), (feel or {}).get("drums") == "strict"
    lately = [tuple(x.get("places") or ()) for x in list(last or ())[:3] if x]
    many = 0 if strict else r.choices((0, 1, 2), W["ghost"])[0]
    pool = {0: ((),), 1: G1, 2: G2}[many]
    at = r.choice([x for x in pool if x not in lately] or pool)
    rest, v = r.choice((None, 3, 3, 2)), {p: round(r.uniform(.15, .23), 2) for p in at}   # the same places in every bar, one bar of four without
    ghosts = {b: [(p, v[p]) for p in at if p != 45 or b % 2] for b in range(4) if b != rest}   # (the one before the 1 only leads over every second bar)
    c = W.get("clap")
    clap = list(c[1:]) if c and r.random() < c[0] else None
    return {"places": list(at), "ghosts": ghosts, "clap": clap, "hands": r.choice(HANDS) if style == "new orleans bounce" and not strict and r.random() < .6 else None,
            "fill": "none" if strict else r.choice(W["fill"]), "end": list(W["end"]), "move": list(W["move"])}


def moves(S, rng, freedom):
    """The few special moments of a beat (composer.drum_moves for the genres above): each at the end of a phrase, never into a hook - that way has its own."""
    if freedom <= 0:
        return []
    T, pf, sw = S.bar_s, max(1, int(round(S.bpm / S.felt))), float(getattr(S, "swing", 0) or 0)
    s16, spots = T / 16, []
    hooks = {b0 for k, b0, _ in S.sections if k.startswith("hook")}
    for name, b0, nb in S.sections:
        if name.startswith(("verse", "hook")):
            spots += [(name, a, a + 4 * pf) for a in range(b0, b0 + nb - 4 * pf + 1, 4 * pf) if a + 4 * pf not in hooks and not (name == "verse1" and a == b0)]
    rng.shuffle(spots)
    left, said = list(S.design["drum_ways"]["move"]), []
    import tuning
    after = tuning.now() >= 43                                                # (before, a stop also took every bass note after it away)
    rng.shuffle(left)
    for (name, a, e), m in zip(spots[:rng.randint(1, 2) if freedom == 1 else rng.randint(3, 5)], left * 3):
        at = lambda st, b=e - 1: b * T + st * s16 + (sw * s16 * .5 if st % 2 else 0)
        cut = lambda t0, t1, *ps: [d for d in S.drums if not (t0 - .02 <= d[0] < t1 - .02 and (not ps or d[1] in ps))]
        near = lambda p, t: any(d[1] == p and abs(d[0] - t) < 1.4 * s16 for d in S.drums)
        end = e * T
        if m == "kickless" and name.startswith("hook"):
            m = "drop"
        if m in ("drop", "stop"):
            S.drums = cut(at(12), end)
            if m == "stop":
                S.notes["bass"] = [n if n[0] + n[2] <= at(12) or after and n[0] >= end - .03 else tuple(n[:2]) + (at(12) - n[0], n[3]) + ((None,) if len(n) > 4 else ()) for n in S.notes["bass"] if not at(12) - .03 <= n[0] < end - .03]
        elif m == "pickup":
            S.drums = cut(at(13), end, "hat", "ohat", "snare") + [(at(13), "snare", .34), (at(15), "snare", .52)]
        elif m == "kick":
            t = next((at(x) for x in (15, 14, 7, 9) if not near("kick", at(x))), None)
            if t is None:
                continue
            S.drums.append((t, "kick", .68))
        elif m == "nokick":
            ks = [d for d in S.drums if d[1] == "kick" and at(5) <= d[0] < end - .02]
            if not ks:
                continue
            S.drums.remove(ks[-1])
        elif m == "lift":
            S.drums = cut(at(14), end, "hat", "ohat") + [(at(14), "ohat", .34)]
        elif m == "flam":
            sn = [d for d in S.drums if d[1] == "snare" and d[2] > .6 and abs(d[0] - at(12)) < s16]
            if not sn:
                continue
            S.drums.append((sn[0][0] - .028, "snare", .34 * sn[0][2]))
        elif m == "roll":                                                     # by hand: straight 16ths that grow, not quite even
            S.drums = cut(at(12), end, "hat", "ohat", "snare") + [(at(12 + i) + rng.uniform(-.004, .004), "snare", v) for i, v in enumerate((.62, .38, .5, .66))]
        elif m == "kickless":
            half = (a + 2 * pf) * T
            S.drums = cut(a * T, half, "kick")
            S.notes["bass"] = [n for n in S.notes["bass"] if not a * T - .03 <= n[0] < half - .03]
        said.append(f"{SAYS[m]} at {a * T if m == 'kickless' else end - T / 4:.0f}s")
    S.drums.sort(key=lambda d: d[0])
    return said


def claps(S):
    """The clap lies on the snare of 2 and 4, a few ms after it; bounce's hands play on in the hook, and through the bar where its drums leave."""
    W = (S.design or {}).get("drum_ways") or {}
    if not W.get("clap"):
        return ""
    where, v, keep, ms = W["clap"]
    T, out, n = S.bar_s, [], 0
    hook = [(b0, b0 + nb) for k, b0, nb in S.sections if k.startswith("hook")]
    inside = lambda b: any(x <= b < y for x, y in hook)
    for t, p, x in S.drums:
        b = int(t / T + .02)
        if p == "snare" and x > .6 and min(abs((t / T - b) * 16 - q) for q in (4, 12)) < .6 and (where == "all" or inside(b)):
            out += [(t, p, x * keep), (t + ms / 1000, "clap", v)]
            n += 1
        else:
            out.append((t, p, x))
    here = sorted(t for t, p, x in out if p in ("snare", "clap"))
    if W.get("hands"):
        for x, y in hook:
            for b in range(x, y):
                if any(b * T - .03 <= t < (b + 1) * T - .03 for t, p, _ in S.drums if p == "kick"):
                    out += [(b * T + q * T / 16, "clap", z) for q, z in W["hands"].items() if not any(abs(b * T + q * T / 16 - h) < .05 for h in here)]
    if (S.design or {}).get("style") == "new orleans bounce":
        for b in S.design.get("drums_out") or ():
            out += [(b * T + q * T / 16, "clap", z) for q, z in {4: .7, 10: .42, 12: .7}.items() if not any(abs(b * T + q * T / 16 - h) < .05 for h in here)]
    S.drums = sorted(out, key=lambda d: d[0])
    return f"a clap lies on the snare{'' if where == 'all' else ' in the hooks'}" + (", and hands play on around it" if W.get("hands") else "") if n else ""
