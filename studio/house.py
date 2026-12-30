"""House (25 Dec 2026), from research.

What every guide says, and no rap or pop groove here did by itself: the kick is on every beat and never thins out in a verse, the open hat sits exactly between
the kicks, the clap is on 2 and 4, the sixteenths swing, and the bass plays AROUND the kick instead of on it. The four styles differ in the rest:
  house        bright piano / organ stabs, an off-beat bass, big swing                    (115-130)
  deep house   slower and warmer: jazz chords, a round bass that leaves holes
  tech house   the bass IS the tune: short rolling sixteenths; hardly any chords
  afro house   congas and shakers in threes over the straight kick, a long rolling bass
Works on the finished notes (composer.py calls it after bass and kick were locked together: here they are meant to miss each other).
Sources: https://www.musicradar.com/news/beat-building-how-to-make-classic-house, https://www.musicradar.com/how-to/how-to-program-6-different-four-to-the-floor-grooves,
https://www.attackmagazine.com/technique/beat-dissected/90s-house/, https://www.attackmagazine.com/technique/beat-dissected/dusted-deep-house/,
https://blog.native-instruments.com/afro-house-production-101/, https://orphiq.com/resources/what-is-afro-house, https://violetrecording.com/types-of-house-music/"""
import random

#  The numbers (swing, bass lines, hand drums, open hats, the leading kick) are in styles.py, each style's own, so the fix tool reaches them:
#  on_beat (version 41, tuning.json): how strong the closed hat on the beat is, next to what it was. In 22 of 28 real songs (all 8 house,
#  4 of 6 deep, all 7 tech, 3 of 7 afro) the hats between the kicks are the strong ones, on the beat there is often a third of that or nothing. Ours were the other way
#  round: the closed hat with the kick was written stronger than the open one beside it - four even strikes a second and more, a ticking.
#     python details.py --show "deep house" house        python details.py --set style.sixteenths "house" 0.2-0.35
STYLES = ("house", "deep house", "tech house", "afro house")


#  Afro house, version 60: a group, not one conga player. Low toms, tuned to the key, sit between the kicks (never on one, never on 2 and 4: they would fight the low end and the clap),
#  and a second hand drum answers at the end of a phrase. Figures: 16ths of two bars (step, strength, which tom).
#  Sources: https://soundbridge.io/en/how-to-build-driving-tom-rhythms-in-afro-house, https://www.musicradar.com/how-to/how-to-integrate-tom-toms-into-a-house-style-beat,
#  https://orphiq.com/resources/what-is-afro-house, https://www.productionmusiclive.com/blogs/news/4-levels-of-percussive-afro-tech
TOMS = (((7, .7, "low"), (10, .55, "mid"), (23, .7, "low"), (26, .55, "mid"), (30, .5, "low")), ((3, .6, "low"), (6, .7, "low"), (14, .5, "mid"), (19, .6, "low"), (22, .7, "low")),
        ((11, .7, "low"), (14, .55, "mid"), (27, .7, "low"), (29, .45, "mid"), (30, .6, "mid")), ((2, .55, "mid"), (7, .7, "low"), (18, .55, "mid"), (23, .7, "low"), (25, .45, "mid")),
        ((6, .7, "low"), (9, .5, "mid"), (22, .7, "low"), (25, .5, "mid"), (27, .6, "low")))
ANSWERS = ((17, 18, 21, 22), (21, 22, 25, 26), (18, 21, 25, 29), (22, 25, 29, 31), (17, 21, 23, 29))
SECOND = {"conga": ("darbuka", "bongos"), "bongos": ("conga", "darbuka")}


def group(seed, hand, first):
    """Who else drums in this afro house beat: {"toms": {step: (strength, which)}, "answer": {step: strength}, "second": drum, "from": where the toms come in}."""
    r = random.Random(f"{seed or 1}:afro-group")
    toms = {s: (v, k) for s, v, k in r.choice(TOMS)}
    taken = set(toms) | {s for s, _ in hand}
    return {"toms": toms, "answer": {s: round(r.uniform(.4, .6), 2) for s in r.choice(ANSWERS) if s not in taken}, "second": r.choice(SECOND.get(first, ("darbuka",))),
            "from": r.choice(("verse", "verse", "hook")), "every": r.choice((4, 4, 8))}


def strokes(S, instruments, samples_dir, ffmpeg, kit):
    """The group's sounds: {"low"/"mid": tom, "second": [strokes]}; the toms turned to the beat's key (its root or fifth, at most 3 semitones away)."""
    import os
    import numpy as np
    out = {"second": instruments.hand_perc((S.design.get("group") or {}).get("second"), samples_dir, ffmpeg)}
    for k in ("low", "mid"):
        f = next((p for p in (os.path.join(samples_dir, "studio_built", "toms", f"tom_{k}_{n}.wav") for n in (kit, "deep", "classic")) if os.path.exists(p)), None)
        if not f:
            continue
        x = np.asarray(instruments._decode(f, ffmpeg), np.float32)
        x = x.mean(axis=1) if x.ndim > 1 else x
        short = lambda x: x[:int(.32 * instruments.SR)] * np.exp(-np.maximum(0, np.arange(min(len(x), int(.32 * instruments.SR))) / instruments.SR - .1) / .06)   # a long one covers the bass
        hz = np.fft.rfftfreq(65536, 1 / instruments.SR)
        on = (hz > 55) & (hz < 260)
        heard = lambda x: 69 + 12 * np.log2(hz[on][np.abs(np.fft.rfft(short(x), 65536))[on].argmax()] / 440)   # (as it will be heard: a tom falls while it rings)
        turned = lambda q: np.interp(np.arange(0, len(x) - 1, 2 ** (q / 12)), np.arange(len(x)), x)
        now = heard(x)
        to = min((S.tonic + q + 12 * o for q in (0, 7) for o in range(0, 8)), key=lambda m: abs(m - now))
        q = to - now
        for _ in range(3):                                                    # (turned, another part of its fall is the loudest: look again)
            q += max(-1.0, min(1.0, to - heard(turned(q))))
        x = short(turned(max(-3.5, min(3.5, q))))
        out[k] = (x / (np.abs(x).max() + 1e-9)).astype(np.float32)
    return out


def who(S, t):
    """Which of the group struck at this moment: "low", "mid", "second" or None (the first hand drum)."""
    g = S.design.get("group")
    if not g:
        return None
    s = int(round((t + .004) / (S.bar_s / 16) - .12)) % 32
    return "second" if str(s) in g["answer"] else (g["toms"].get(str(s)) or (0, None))[1]


#  Version 71. Two afro house beats, the same group written into both: where the hand drums played 16 to 19 dB under the music (above 200 Hz) they were not heard, at 13 dB they were.
#  They carry this style, so they never lie deeper than that; where they already do more, nothing is touched.
HEARD = {"afro house": -13.0}
#  Its shaker was at -31 to -33 dB, nobody hears that: it has its place among the high sounds alone (above 5 kHz), dB under all of them together
SHAKES, HIGH = -6.0, 5000.0


def hands_wanted(S):
    """How far under the music the hand drums may lie at most in this beat, dB; None: not this style, an older beat, a remix, a beat like a song, or their volume was set by hand."""
    R = getattr(S, "replay", None) or {}
    if (R.get("variety") or 1) < 71 or getattr(S, "remix", False) or (R.get("follow") or {}).get("like"):
        return None
    return HEARD.get((getattr(S, "design", None) or {}).get("style") or "")


def hands_up(hands, drums, mix, want, most=7.0, hz=200.0):
    """-> (what is added to the drums so the hand drums are heard, or None; how far under the music they were, dB). hands: what they played, before the kit went through the mix."""
    import numpy as np
    import composer as C
    over = lambda x: (x - C._onepole(C._onepole(x, hz, "lp"), hz, "lp")).astype(np.float64)
    h, d, m, w = over(hands), over(drums), over(mix), 2 * C.SR
    n = len(h) // w
    if n < 2:
        return None, None
    each = lambda a, b: (a[:n * w] * b[:n * w]).sum(axis=1).reshape(n, w).sum(axis=1)
    hh = each(h, h)
    on = hh > .1 * np.percentile(hh, 90)                                      # (where they play)
    if hh.max() <= 1e-9 or not on.any():
        return None, None
    now = float(np.clip(each(h, d)[on].sum() / hh[on].sum(), .05, 4.0))       # what the mix left of them: the part of the finished drums that is theirs
    under = 10 * np.log10(now ** 2 * hh[on].sum() / max(1e-12, each(m, m)[on].sum()))
    up = float(np.clip(want - under, 0.0, most))
    return (None if up < .3 else (hands * (now * (10 ** (up / 20) - 1))).astype(np.float32)), round(float(under), 1)


#  Version 71, afro house: the shaker runs in sixteenths and its strength moves (nameonthebeat.com, beatkey.app, orphiq.com); a rule meant for pop had left it eighths, 4 strokes a bar.
#  How strong the strokes between the eighths are, for two beats of the bar: each beat has its own.
ACCENTS = ((.62, .8, .55, .9), (.8, .55, .85, .6), (.55, .9, .6, .75), (.7, .6, .9, .55), (.85, .7, .55, .8))


def shaker(S, seed, sw, quiet=(), free=lambda t: True):
    """The strokes between the eighths, wherever the shaker plays its line already (it still rests where it rested). -> how many"""
    r = random.Random(f"{seed or 1}:afro-shaker")
    acc, bar, s16 = r.choice(ACCENTS), S.bar_s, S.bar_s / 16
    mine, taken = {}, set()
    for t, p, v in S.drums:
        k = int(round((t - .3 * sw * s16) / s16))
        if p == "hat":
            mine.setdefault(k // 16, []).append(v)
        if p in ("hat", "ohat"):
            taken.add(k)
    new = []
    for b, vs in mine.items():
        if b in quiet or len(vs) < 2:
            continue
        top = max(vs)
        for i in range(8):
            t = b * bar + (2 * i + 1 + sw) * s16
            if b * 16 + 2 * i + 1 not in taken and free(t):
                new.append((t, "hat", round(top * acc[i % 4] * r.uniform(.9, 1.08), 3)))
    S.drums = sorted(S.drums + new, key=lambda d: d[0])
    return len(new)


def _only_beats(drums, S, s16):
    """The bars whose hats play on the beats alone, with no open hat between them (the drummer's quiet verses)."""
    bars = {}
    for t, p, _ in drums:
        if p in ("hat", "ohat"):
            k = round(t / s16)
            bars.setdefault(k // 16, set()).add(k % 4)
    return {b for b, on in bars.items() if on == {0}}


def play(S, seed, style, last=()):
    """The whole beat becomes a house beat: feet, hats, hands and bass. -> what was done, in words."""
    import composer as C
    import styles as SY
    import tuning
    X = SY.at(style, S.genre)
    BASS, HANDS = X["basslines"], X["hands"]
    r = random.Random(f"{seed or 1}:{style}")
    bar, s16 = S.bar_s, S.bar_s / 16
    old = [((x or {}).get("house") or {}).get("bass") for x in list(last or ())[:2]]
    n = len(BASS)
    v = r.choice([i for i in range(n) if i not in old] or list(range(n)))
    h = r.choice([i for i in range(n) if i != v] or [v])
    hand = r.choice(HANDS) if HANDS else ()
    sw = round(r.uniform(*X["sixteenths"]), 3)
    told = (getattr(S, "feel", None) or {}).get("swing")
    if told and tuning.now() >= 48:                                           # set in the Mixer: here it is these sixteenths that swing
        sw = {"none": 0.0, "light": .1, "heavy": .28}.get(told, sw)
    lead = r.choice((14, 15, 11))
    push = (lead,) if r.random() < X["push"] else ()                            # a soft extra kick that leads into the next two bars
    S.design["house"] = {"bass": v, "hook": h, "swing": sw, "push": list(push), "hands": r.choice(X["hand_sounds"])}
    at = lambda b, s: (b + s / 16) * bar + (sw * s16 if s % 2 else 0)
    grp = group(seed, hand, S.design["house"]["hands"]) if style == "afro house" and tuning.now() >= 60 and hand else None
    if grp:                                                                   # (text keys: the beat is kept as JSON too)
        S.design["group"] = dict(grp, toms={str(k): q for k, q in grp["toms"].items()}, answer={str(k): q for k, q in grp["answer"].items()})
        hand = [(s, q) for s, q in hand if s not in grp["toms"] and s not in grp["answer"]]
    drums, bass = [d for d in S.drums if d[1] not in ("kick", "ohat")], []
    old_k = [d[0] for d in S.drums if d[1] == "kick"]
    old_b = sorted(S.notes.get("bass") or [], key=lambda x: x[0])
    gaps = [(b0 * bar - bar / 2, b0 * bar) for name, b0, _ in S.sections if name.startswith("hook") and b0 > 0]   # the breath before a hook stays
    free = lambda t: not any(a - .02 <= t < b - .02 for a, b in gaps)
    skip = {"ohat": set(), "hat": set()}
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        for i in range(nb):
            b = b0 + i
            t0, t1 = b * bar, (b + 1) * bar
            feet = [t for t in old_k if t0 - .03 <= t < t1 - .03]
            if feet or kind in ("hook", "verse"):                             # where the foot plays at all it plays every beat
                for s in (0, 4, 8, 12, *(push if i % 2 else ())):
                    if free(at(b, s)):
                        drums.append((at(b, s), "kick", .95 if s in (0, 8) else .9 if s % 4 == 0 else .5))
                if kind == "hook" or (kind == "verse" and i >= min(4, nb // 2)):
                    for s in X["open_at"]:                                  # between the kicks: the sound of the genre
                        if free(at(b, s)):
                            drums.append((at(b, s), "ohat", X["open_level"] * (1 if kind == "hook" else .78) * r.uniform(.93, 1.05)))
                            skip["hat"].add(round(at(b, s) / s16))
                if hand and (kind == "hook" or (style == "afro house" and kind == "verse") or i >= nb // 2):
                    for s, vv in hand:
                        if s // 16 == (b if grp else i) % 2 and free(at(b, s % 16)):
                            drums.append((at(b, s % 16), "perc", vv * (1 if kind == "hook" else .8) * r.uniform(.9, 1.08)))
            if grp and (kind == "hook" or kind == "verse" and grp["from"] == "verse"):
                for s, (vv, _) in grp["toms"].items():
                    if s // 16 == b % 2 and free(at(b, s % 16)):
                        drums.append((at(b, s % 16), "perc", vv * (1 if kind == "hook" else .8) * r.uniform(.92, 1.06)))
                for s, vv in grp["answer"].items():                           # ... at the end of a phrase, then it rests
                    if s // 16 == b % 2 and i % grp["every"] >= grp["every"] - 2 and free(at(b, s % 16)):
                        drums.append((at(b, s % 16), "perc", vv * r.uniform(.9, 1.08)))
            mine = [x for x in old_b if t0 - .03 <= x[0] < t1 - .03] or [x for x in old_b if x[0] < t0 < x[0] + x[2] - .1]
            if mine:
                cd, csc = S.chords[min(b, S.n_bars - 1)]
                root = C.chord_notes(csc, S.tonic, cd, False)[1] % 12
                base = root + 36 if root + 36 <= 43 else root + 24            # one octave for the whole beat: C2 up to G2, the rest below
                line = BASS[h if kind == "hook" else v]
                if i % 4 == 3 and len(line) > 3 and r.random() < .6:          # every fourth bar leaves a hole
                    line = line[:-1]
                for s, iv, ln, vv in line:
                    if free(at(b, s)):
                        bass.append((at(b, s), base + iv, max(.07, ln * s16 * .92), vv * r.uniform(.95, 1.04), None))
    out, soft, moved = [], None, set()
    if X.get("on_beat"):                                                      # version 41: who strikes with the kick, and how softly
        soft = r.uniform(*X["on_beat"])
        S.design["house"]["on_beat"] = soft = round(soft, 2) if soft >= .15 else 0
        moved = _only_beats(drums, S, s16)
    for d in drums:
        if d[1] == "hat":
            k = round(d[0] / s16)
            if soft is not None and k % 4 == 0:
                if k // 16 in moved:                                          # a bar that kept only the beats keeps what lies between them
                    d, k = (d[0] + 2 * s16, "hat", .8 * d[2]), k + 2
                    if not free(d[0]):
                        continue
                elif soft:
                    d = (d[0], "hat", soft * d[2])
                else:
                    continue
            if k in skip["hat"]:
                continue                                                      # one pair of cymbals: open or closed
            if k % 2 and abs(d[0] - k * s16) < .3 * s16:
                d = (k * s16 + sw * s16,) + tuple(d[1:])
        out.append(d)
    S.drums, seen = [], {}
    for d in sorted(out, key=lambda d: d[0]):                                 # a fill on top of the hand drums: one hand strikes once
        if d[0] - seen.get(d[1], -9) >= .5 * s16:
            S.drums.append(d)
            seen[d[1]] = d[0]
    if style == "afro house" and tuning.now() >= 71 and (S.design.get("timekeeper") or {}).get("kind") == "shaker" and (getattr(S, "feel", None) or {}).get("drum_variety") != "same":
        shaker(S, seed, sw, moved, free)
    glide = {"few": 1, "many": 3}.get((getattr(S, "feel", None) or {}).get("slides"), 0) if tuning.now() >= 48 else 0
    ends = {int(x[0] / bar + .03): i for i, x in enumerate(bass)}
    for b, i in ends.items() if glide else ():                                # slides asked for in the Mixer: the last note of a bar glides into the next one
        if b % 8 in (3, 7, 5)[:glide]:
            x, to = bass[i], bass[i + 1][1] if i + 1 < len(bass) else 0
            bass[i] = (*x[:4], to if to and to != x[1] else x[1] + 12)
    S.notes["bass"] = bass
    if soft is not None:
        return (f"house: a kick on every beat, open hats between them, {'a soft closed one with the kick' if soft else 'nothing but the kick on the beat'}, "
                f"{['a straight', 'a light', 'a deep'][(sw > .1) + (sw > .2)]} swing, the bass plays around the kick")
    return f"house: a kick on every beat, open hats between them, {['a straight', 'a light', 'a deep'][(sw > .1) + (sw > .2)]} swing, the bass plays around the kick"
