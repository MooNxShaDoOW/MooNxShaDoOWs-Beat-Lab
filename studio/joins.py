"""Version 71 - one section hands over to the next.

Counted on eight finished beats of version 70, 61 joins: at 46 of them a part that had just played (the hook's tune, its strings, the verse's guitar) stopped dead at the line, 74 parts
in all, and 11 of 24 hooks and returning drums came with nothing leading into them, after up to three beats in which nobody struck anything.

What guides for hip hop, pop and dance music agree on: something of the old section reaches over the line (a last note, a tail), and the new tune starts a beat or two early - best
heard in the gap where the others are silent - or a short fill, or a bass step, leads into the first beat. A small change needs a small sign; the big effects are for big moments.
Sources: https://www.musicradar.com/tuition/tech/10-steps-to-more-effective-transitions-605656, https://loopcloud.com/cloud/blog/4953-Essential-Music-Production-Transition-Techniques,
https://www.edmprod.com/turnarounds/

  over()   out of a hook, an intro, a bridge: the tune that leaves says its last word on the new section's first beat, and one soft part lets a chord ring there.
           Into a hook, which stays the same hook every time: the leaving part's last note rings on a little, where it fits.
  into()   a hook or a groove that nothing led into: this beat's own pickup, in the tune, in the bass or on the drums.
Works last, on the finished notes. Nothing is taken away and nothing is louder than what stands around it; no new instrument, no crash, no riser."""
import random

import theme as TH

SINCE, E = 71, .03
LINE, BED = ("lead", "counter", "arp"), ("pad", "double")
#        who leads in, as often as named here
WAYS = {"trap": ("tune", "tune", "drums", "bass"), "drill": ("tune", "bass", "bass", "drums"), "rage": ("tune", "tune", "drums"), "phonk": ("drums", "drums", "tune"), "plugg": ("tune", "tune", "bass"),
        "hip hop": ("tune", "bass", "drums"), "boom bap": ("drums", "drums", "bass", "tune"), "lo-fi": ("tune", "bass"), "g-funk": ("bass", "bass", "tune"), "r&b": ("tune", "tune", "bass"),
        "pop": ("tune", "drums", "bass"), "house": ("drums", "tune", "bass")}
TUNES = ((4, 2), (2,), (6, 4, 2), (4,), (6, 2))                                # 16ths before the line: even eighths, no swing to miss
STEPS = ((-2, -1), (2, 1), (-1,), (1,), (-3, -2, -1), (3, 2, 1), (-4, -1))     # places of the scale away from the first note of what comes
LOWS = ((2,), (4, 2), (4,))
FILLS = (((2, .4),), ((3, .28), (1, .42)), ((4, .44), (1, .3)), ((6, .26), (3, .34), (1, .42)), ((4, .3), (2, .42)), ((3, .38),))


def _in(ns, a, b):
    return [n for n in ns or [] if a - E <= n[0] < b - E]


def _rubs(S, p, t, end, m):
    """Would m lie a semitone from a note of another part for more than a tenth of a second?"""
    return any((n[1] - m) % 12 in (1, 11) and min(end, n[0] + n[2]) - max(t, n[0]) > .1 for q in S.notes if q != p for n in S.notes[q] or [])


def _keys(S, p, t, end, ms):
    """These notes, each on the nearest one that belongs to the chord at t and lies a semitone from nothing that sounds until end."""
    lo, hi = TH._reach(S, p)
    good = {m for m in TH._pcs(S, t + .1) or {x % 12 for x in ms} if not _rubs(S, p, t, end, m)}
    near = [min((m + k for k in range(-5, 6) if (m + k) % 12 in good and lo <= m + k <= hi), key=lambda x: (abs(x - m), x), default=None) for m in ms]
    return [m for m in dict.fromkeys(near) if m is not None]


def over(S, kinds=(LINE, BED)):
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    bar, beat, done = T * pf, T * pf / 4, 0
    house = S.form == "club"
    for _, (name, b1, nb) in zip(S.sections, S.sections[1:]):
        if nb < pf or house and name.startswith(("intro", "outro")):          # (a club form's outro is drums, for the DJ)
            continue
        t, hook = b1 * T, name.startswith("hook")
        talks = any(_in(S.notes.get(p), t, t + 2 * beat) for p in ("lead", "counter"))
        for who in kinds:
            for p in who:
                if p == (S.design or {}).get("hook_sound") and not hook:       # (heard in the hooks only)
                    continue
                ns = S.notes.get(p) or []
                g = _in(ns, t - 2 * bar, t)
                if not g or _in(ns, t, t + 2 * bar) or p in ("lead", "counter") and talks and not hook:   # (somebody else has the word there already)
                    continue
                last = [n for n in g if n[0] > max(x[0] for x in g) - .06]
                end = max(n[0] + n[2] for n in last)
                if not t - beat < end <= t + .25 * beat:                      # it had finished before, or rings already
                    continue
                if hook:
                    if end < t - .3 * beat:                                   # (a stop before the hook stays a stop)
                        continue
                    art = ((getattr(S, "art", None) or {}).get(p) or {})
                    go = [n for n in last if _keys(S, p, t, t + .8 * beat, [n[1]]) == [n[1]]]
                    S.notes[p] = [(n[0], n[1], t + .8 * beat - n[0]) + tuple(n[3:]) if any(n is x for x in go) else n for n in ns]
                    for n in go:
                        a = art.get(round(n[0], 3))
                        if a and "cut" in a:
                            art[round(n[0], 3)] = dict(a, cut=max(a["cut"], t + .8 * beat - n[0]))
                    done += bool(go)
                else:
                    soft = p in BED
                    v = sum(n[3] for n in last) / len(last) * (.72 if soft else .8)
                    top, longest = sorted(n[1] for n in last)[-3 if soft else -1:], min((.92 * bar if soft else 1.8 * beat), T * .95, max(max(n[2] for n in g), beat))
                    ln, ms = next(((x, m) for x in (longest, min(longest, 1.2 * beat)) for m in [_keys(S, p, t, t + x, top)] if m), (0, []))
                    if not ms:
                        continue
                    S.notes[p] = sorted(ns + [(t, m, ln, round(v, 3)) + tuple(last[0][4:]) for m in ms], key=lambda n: n[0])
                    done += 1
                break                                                         # one of each kind: more would be a chord nobody asked for
    return done


def _bare(S, t, beat):
    """Nothing leads over this line: no tune, no bass, no stroke beside the usual backbeat."""
    if any(_in(S.notes.get(p), t - 1.5 * beat, t) for p in LINE + ("double",)) or _in(S.notes.get("bass"), t - 1.1 * beat, t):
        return False
    s16 = beat / 4
    return not any(d[1] in ("snare", "clap", "rim", "perc") and abs((t - d[0]) / s16 - 4) > .5 for d in _in(S.drums, t - 1.5 * beat, t))


def _tune(S, r0, t, beat):
    p = next((p for p in LINE if S.inst.get(p) and _in(S.notes.get(p), t, t + 1.1 * beat)), None)   # whoever sings first in what comes
    if not p:
        return False
    r = random.Random(r0)
    g = _in(S.notes[p], t, t + 1.1 * beat)
    one = max((n for n in g if n[0] < g[0][0] + .05), key=lambda n: n[1])
    lo, hi = TH._reach(S, p)
    at = [t - s * beat / 4 for s in r.choice(TUNES)]
    ways = [w for w in STEPS if len(w) == len(at)] or [(-1,)]
    r.shuffle(ways)
    for w in ways:
        ms = [TH._fits(S, x, TH._step(S, x, one[1], k), False) for x, k in zip(at, w)]
        if ms[-1] != one[1] and len(set(ms)) == len(ms) and all(lo <= m <= hi for m in ms) and not any(_rubs(S, p, x, e, m) for x, m, e in zip(at, ms, at[1:] + [t])):
            break
    else:
        return False
    new = [(x, m, (e - x) * .96, round(one[3] * q, 3)) + tuple(one[4:]) for x, m, e, q in zip(at, ms, at[1:] + [t], (.66, .74, .82)[-len(at):])]
    old = [(n[0], n[1], min(n[2], max(.08, at[0] - n[0]))) + tuple(n[3:]) if n[0] < at[0] < n[0] + n[2] and n[0] > t - 4 * beat else n for n in S.notes[p]]   # one player: his held note makes room
    S.notes[p] = sorted(old + new, key=lambda n: n[0])
    return True


def _bass(S, r0, t, beat):
    g = _in(S.notes.get("bass"), t, t + .3 * beat)
    if not g:
        return False
    r = random.Random(r0)
    one, (lo, hi) = g[0], TH._reach(S, "bass")
    at = [t - s * beat / 4 for s in r.choice(LOWS)]
    for w in r.sample(((-2, -1), (2, 1), (-4, -1), (-1, -1), (4, 1)), 5):
        ms = [TH._fits(S, x, TH._step(S, x, one[1], k), False) for x, k in zip(at, w[-len(at):])]
        if ms[-1] != one[1] and all(lo <= m <= hi for m in ms) and not any(_rubs(S, "bass", x, e, m) for x, m, e in zip(at, ms, at[1:] + [t])):
            break
    else:
        return False
    new = [(x, m, (e - x) * .92, round(one[3] * .8, 3)) + ((None,) if len(one) > 4 else ()) for x, m, e in zip(at, ms, at[1:] + [t])]
    old = [(n[0], n[1], max(.08, at[0] - n[0])) + tuple(n[3:]) if n[0] < at[0] < n[0] + n[2] else n for n in S.notes["bass"]]
    S.notes["bass"] = sorted(old + new, key=lambda n: n[0])
    return True


def _drums(S, r0, t, beat):
    r, have = random.Random(r0), {d[1] for d in S.drums}
    can = [p for p in ("snare", "snare", "rim", "perc") if p in have] or [p for p in ("clap",) if p in have]
    if not can or not _in(S.drums, t, t + beat):
        return False
    p, line, s16 = r.choice(can), r.choice(FILLS), beat / 4
    own = sorted(d[2] for d in S.drums if d[1] == p)
    top = own[int(.8 * (len(own) - 1))]
    new = [(t - s * s16, p, round(min(v, .75 * top), 3)) for s, v in line]
    S.drums = sorted(S.drums + [n for n in new if not any(abs(n[0] - d[0]) < .06 and d[1] not in ("hat", "ohat") for d in S.drums)], key=lambda d: d[0])
    return True


def into(S, seed, feel=None):
    F, r = feel or {}, random.Random(f"{seed}:into the next")
    beat = S.bar_s * max(1, int(round(S.bpm / S.felt))) / 4
    kind = "house" if "house" in str((S.design or {}).get("style") or "") else S.genre
    pool, order = list(WAYS.get(kind) or WAYS["hip hop"]), []
    while pool:
        x = r.choice(pool)
        order.append(x)
        pool = [q for q in pool if q != x]
    order += [x for x in ("tune", "bass", "drums") if x not in order]
    if F.get("drums") == "strict" or F.get("drum_variety") == "same" or F.get("hook_drop") == "on" or "snare" in (getattr(S, "own_drums", None) or {}):   # the Mixer's word on the drums
        order.remove("drums")
    do, said = {"tune": _tune, "bass": _bass, "drums": _drums}, []
    for (was, _, _), (name, b1, _) in zip(S.sections, S.sections[1:]):
        t = b1 * S.bar_s
        back = len(_in(S.drums, t, t + 4 * beat)) > 3 and not _in(S.drums, t - 1.1 * beat, t)
        if was.startswith("hook") or not (name.startswith("hook") or back and not name.startswith("outro")) or not _bare(S, t, beat):
            continue
        way = next((w for w in order if do[w](S, f"{seed}:pickup {w}", t, beat)), None)   # (the same pickup every time: it belongs to this beat)
        if way:
            said.append(way)
    return said


def play(S, seed, feel=None):
    """-> what was done, in words. Older beats, remixes and beats like a song stay as they are."""
    R = getattr(S, "replay", None) or {}
    if (R.get("variety") or 1) < SINCE or getattr(S, "remix", False) or (R.get("follow") or {}).get("like") or len(S.sections) < 2:
        return ""
    import copy
    import composer as C
    faults = lambda: sum(not ok for ok, _ in C.producer_review(S))
    was, had = faults(), (S.notes, S.drums, copy.deepcopy(getattr(S, "art", None)))
    for who in ((LINE, BED), (LINE,), ()):                                    # the genre's own rules come first: where a last chord breaks one, less of it
        S.notes, S.drums, S.art = {p: list(ns or []) for p, ns in had[0].items()}, list(had[1]), copy.deepcopy(had[2])
        led, n = into(S, seed, feel), over(S, who)
        if faults() <= was:
            break
    else:
        S.notes, S.drums, S.art = had
        return ""
    S.design["joins"] = {"over": n, "into": led}
    says = {"tune": "the tune starts a little early", "bass": "the bass steps in", "drums": "a few soft strokes"}
    b = ([f"a last note reaches over the line ({n})"] if n else []) + ([" / ".join(says[w] for w in dict.fromkeys(led)) + f" before the next part ({len(led)})"] if led else [])
    return "from one part to the next: " + "; ".join(b) if b else ""
