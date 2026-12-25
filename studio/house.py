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
    lead = r.choice((14, 15, 11))
    push = (lead,) if r.random() < X["push"] else ()                            # a soft extra kick that leads into the next two bars
    S.design["house"] = {"bass": v, "hook": h, "swing": sw, "push": list(push), "hands": r.choice(X["hand_sounds"])}
    at = lambda b, s: (b + s / 16) * bar + (sw * s16 if s % 2 else 0)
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
                        if s // 16 == i % 2 and free(at(b, s % 16)):
                            drums.append((at(b, s % 16), "perc", vv * (1 if kind == "hook" else .8) * r.uniform(.9, 1.08)))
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
    S.notes["bass"] = bass
    if soft is not None:
        return (f"house: a kick on every beat, open hats between them, {'a soft closed one with the kick' if soft else 'nothing but the kick on the beat'}, "
                f"{['a straight', 'a light', 'a deep'][(sw > .1) + (sw > .2)]} swing, the bass plays around the kick")
    return f"house: a kick on every beat, open hats between them, {['a straight', 'a light', 'a deep'][(sw > .1) + (sw > .2)]} swing, the bass plays around the kick"
