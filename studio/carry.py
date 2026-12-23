"""24 Dec (MooNxShaDoOW on a boom bap: "intro was dope but beat changed after producer tag was it intentional?" ... "how real producers do it in each
genre research it"): the verse goes on with the intro's loop, the drums and the bass drop in under it.

Measured before: the melody left at the first verse in 440 of 440 beats, the soft layer in 85%, and in 38% the chord player changed his figure
at the same moment - one beat in three was a different beat after the tag.

Only what several sources agree on (or the study says) is used here:
  the loop goes on, sections are made by muting and adding     E. Gomez-Peck, form in hip-hop (CUNY dissertation 2023): most of the beat stays the same
                                                               between sections, intros build up layer by layer; audio.com (drill), output.com and
                                                               tiger-sounds.com (plugg), beatstorapon.com (boom bap, phonk), tchnbeats.com (rage)
  the verse has fewer layers than the hook                     all of the above, violetrecording.com and audeobox.com (r&b), native-instruments.com
  one small change every 4 or 8 bars, by taking away           beatstorapon.com (boom bap, phonk, drill), tchnbeats.com
Not used, because only one guide says it: holding the bass back in a trap verse."""
import random

# how often the melody comes back in a verse as a short, quiet answer: every phrase where the loop IS the melody, else every second one
EVERY = {"drill": 1, "rage": 1, "phonk": 1, "g-funk": 1}
# how long the intro's soft layer stays under the verse (part of the first verse)
STAYS = {"lo-fi": 1.0, "r&b": 1.0, "phonk": 1.0, "plugg": 1.0}
SWITCH = 0.12                                                                  # a few beats still turn the page on purpose


def first(S):
    """(intro, first verse) when the beat goes straight from one into the other."""
    if len(S.sections) > 1 and S.sections[0][0].startswith("intro") and S.sections[1][0].startswith("verse"):
        return S.sections[0], S.sections[1]
    return None, None


def plan(S, seed):
    r = random.Random(f"{seed or 1}:carry")
    a, v = first(S)
    if not a:
        return None
    return {"way": "switch" if r.random() < SWITCH else "carry", "answers": r.random() < 0.8}


def _at(ns, t0, t1):
    return [n for n in ns or [] if t0 - 0.03 <= n[0] < t1 - 0.03]


def carry(S, seed, window):
    """Works on the written notes, before the players get them. window: (way, a, b) - the half of a phrase the melody may use."""
    p_ = S.design["carry"] = plan(S, seed)
    if not p_ or p_["way"] == "switch":
        return
    (_, i0, inb), (_, v0, vnb) = first(S)
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    four = min(vnb, 4 * pf)
    # 1. the soft layer the intro had goes on, quieter; a part nobody has heard yet waits for the second four bars
    bed = next((p for p in ("pad", "double") if _at(S.notes.get(p), i0 * T, (i0 + inb) * T)), None)
    if bed and not _at(S.notes.get(bed), v0 * T, (v0 + four) * T):
        until = max(four, int(round(vnb * STAYS.get(S.genre, 0.5) / four)) * four)
        have = {}                                                              # one bar of it for every chord of the song
        for b in range(len(S.chords)):
            g = _at(S.notes[bed], b * T, (b + 1) * T)
            if g:
                have.setdefault(str(S.chords[b]), (b, g))
        new = []
        for b in range(v0, min(v0 + until, v0 + vnb)):
            src = have.get(str(S.chords[b]))
            if src and (b == v0 or str(S.chords[b]) != str(S.chords[b - 1]) or (b - v0) % max(1, 2 * pf) == 0):
                new += [(n[0] + (b - src[0]) * T, n[1], n[2], n[3] * 0.8) + tuple(n[4:]) for n in src[1]]
        if new:
            t0, t1 = v0 * T, (v0 + until) * T
            S.notes[bed] = sorted([n for n in S.notes[bed] if not t0 - 0.03 <= n[0] < t1 - 0.03] + new, key=lambda n: n[0])
            p_["bed"] = bed
            for p in ("arp", "double", "pad", "counter"):                      # not one layer more than before: the new ones take turns with it
                if p != bed and _at(S.notes.get(p), v0 * T, (v0 + four) * T) and not _at(S.notes.get(p), i0 * T, (i0 + inb) * T):
                    S.notes[p] = [n for n in S.notes[p] if not v0 * T - 0.03 <= n[0] < (v0 + (until if until < vnb else four)) * T - 0.03]
                    p_["waits"] = p
    _room(S, p_, bed)
    # 2. the melody answers: the intro's own words, short and quiet, in the half the voice leaves free
    way, a, b_ = window
    L = _at(S.notes.get("lead"), i0 * T, (i0 + inb) * T)
    if not p_["answers"] or way == "off" or not L:
        return
    ph = 2 * pf
    lines = []                                                                 # what it says in that half of each intro phrase
    for k in range(0, inb - ph + 1, ph):
        w0, w1 = (i0 + k + a * ph) * T, (i0 + k + b_ * ph) * T
        g = _at(L, w0, w1)
        if g:
            lines.append((i0 + k, [(n[0], n[1], min(n[2], w1 - n[0]), n[3]) + tuple(n[4:]) for n in g]))
    if not lines:
        return
    said = 0
    for name, s0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        for j, k in enumerate(range(0, nb - ph + 1, ph)):
            if (j + 1) % EVERY.get(S.genre, 2) or _at(S.notes["lead"], (s0 + k) * T, (s0 + k + ph) * T) or _at(S.notes.get("counter"), (s0 + k) * T, (s0 + k + ph) * T):
                continue
            src, g = lines[(j // max(1, EVERY.get(S.genre, 2))) % len(lines)]
            for n in g:
                t = n[0] + (s0 + k - src) * T
                pcs = {m[1] % 12 for m in S.notes.get("chords") or [] if m[0] - 0.05 <= t < m[0] + m[2]}
                m_ = n[1]
                if pcs and m_ % 12 not in pcs and (n[2] > 0.45 * T / 4 or any((m_ - q) % 12 in (1, 11) for q in pcs)):
                    m_ = min((m_ + x for x in (1, -1, 2, -2, 3, -3) if (m_ + x) % 12 in pcs), key=lambda z: abs(z - m_), default=m_)
                S.notes["lead"].append((t, m_, n[2], n[3] * 0.72) + tuple(n[4:]))
                said += 1
    S.notes["lead"].sort(key=lambda n: n[0])
    p_["answered"] = said
    _room(S, p_, bed)


def _most(S):
    """How many parts this genre (or style) has under a voice - the same number composer.open_verses goes by."""
    import team_room as TR
    most = int((TR.EXPERT.get(S.genre) or TR.EXPERT["hip hop"])["verse"][1])
    if (S.replay or {}).get("style"):
        import styles as STY
        most = int((STY.STYLES.get(S.replay["style"]) or {}).get("expert", {}).get("verse", (1, most))[1])
    return max(2, most)


def _room(S, p_, bed):
    """A verse never gets fuller than its genre allows under a voice: what is new steps out first, then the soft layer; the chords stay."""
    most, pf = _most(S), max(1, int(round(S.bpm / S.felt)))
    for name, s0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        for k in range(0, nb, 2 * pf):
            t0, t1 = (s0 + k) * S.bar_s, (s0 + min(nb, k + 2 * pf)) * S.bar_s
            on = [p for p in ("chords", "lead", "counter", "arp", "double", "pad") if _at(S.notes.get(p), t0, t1)]
            for p in [q for q in ("arp", "counter", "double", "pad") if q != bed] + [bed, "lead"]:
                if len(on) <= most:
                    break
                if p in on:
                    S.notes[p] = [n for n in S.notes[p] if not t0 - 0.03 <= n[0] < t1 - 0.03]
                    on.remove(p)


def trim(S):
    """... and on average not either, by the team's own count (it counts the bass too). The last places give way first, the way out of the intro last.
    Called again when the players are done: a turn or a held note may have carried a part into the next phrase."""
    import team_room as TR
    p_ = (getattr(S, "design", None) or {}).get("carry")
    if not p_ or p_["way"] == "switch":
        return
    bed, pf = p_.get("bed"), max(1, int(round(S.bpm / S.felt)))
    m = TR.measure(S)
    top = min(_most(S) + (0.8 if getattr(S, "density", None) == "lush" else 0.4), m["hook"] - 0.4)
    _, (_, v0, vnb) = first(S)
    spots = [(s0 + k, min(s0 + nb, s0 + k + 2 * pf)) for name, s0, nb in S.sections if name.startswith("verse") for k in range(0, nb, 2 * pf)][::-1]
    for keep in (True, False):                                                 # only when nothing else helps, the first verse gives too
        for p in [q for q in ("arp", "counter", "double", "pad") if q != bed] + [bed, "lead"]:
            for a, b in spots:
                if m["verse"] <= top:
                    return
                t0, t1 = a * S.bar_s, b * S.bar_s
                on = [q for q in ("chords", "lead", "counter", "arp", "double", "pad") if _at(S.notes.get(q), t0, t1)]
                if p in on and len(on) > 2 and not (keep and p in (bed, "lead") and v0 <= a < v0 + 4 * pf):
                    S.notes[p] = [n for n in S.notes[p] if not t0 - 0.03 <= n[0] < t1 - 0.03]
                    m = TR.measure(S)


def keeps(S, b):
    """Does the chord player keep his whole figure in this bar? The first eight counted bars after the intro (touch.comp plays less under a verse)."""
    p_ = (getattr(S, "design", None) or {}).get("carry")
    if not p_ or p_["way"] == "switch":
        return False
    _, (_, v0, vnb) = first(S)
    pf = max(1, int(round(S.bpm / S.felt)))
    return v0 <= b < v0 + min(vnb, 8 * pf)


def say(S):
    p_ = (getattr(S, "design", None) or {}).get("carry")
    if not p_:
        return ""
    if p_["way"] == "switch":
        return "the beat turns the page after the intro, on purpose"
    return "the intro's loop goes on under the first verse" + (f", its {p_['bed']} stays in quietly" if p_.get("bed") else "") + \
        (", the melody answers between the lines" if p_.get("answered") else "")
