"""Drill and phonk, true to themselves (tuning version 41). Read only by beats of version 41 and later: older beats never come here.

What was wrong, measured against the stored songs: uk drill marched 0 4 12 16 in every beat (no song and no guide does), ny drill never left four fixed places, drift
phonk had a different hat on every sixteenth although its songs only play between the kicks, brazilian phonk never had a kick on every beat although half of its songs
do, four verse bars of ten had one melody part or none, and drill stood still for longer than any other genre.

    kicks()   this beat's own kick line: drawn from how often a kick falls on each place in the style's songs, away from the lines of the last beats
    bell()    the cowbell's sound for this beat: lower, rounder and shorter than the bare 808 circuit, which rings like struck metal
    move()    works on the finished notes: verses keep two melody parts, and no picture stands still for longer than eight bars

Places are sixteenths of the two real bars a slow-counted bar is made of, 0 to 31."""
import random

SR = 44100
GENRES = ("drill", "phonk")
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
SOFT = ("pad", "double", "arp", "counter")

# how likely a kick is on each place, and how many a line has. "always" is the style's skeleton. A place next to the snare is left out when the line is drawn.
WANT = {
    "drill":         dict(always=(0,), n=(5, 6), w={6: .6, 10: .35, 14: .4, 16: .4, 19: .3, 20: .4, 22: .55, 24: .6, 26: .4, 30: .45, 3: .15}),
    "uk drill":      dict(always=(0,), n=(4, 5), w={6: .7, 14: .5, 16: .5, 19: .5, 22: .7, 24: .7, 30: .6, 10: .25, 26: .25, 4: .08, 12: .08}),
    "ny drill":      dict(always=(0, 24), n=(4, 5), w={6: .6, 22: .4, 26: .4, 14: .4, 18: .3, 19: .3, 10: .3, 30: .35}),
    "chicago drill": dict(always=(0,), n=(5, 7), w={12: .9, 6: .8, 30: .55, 10: .5, 20: .5, 16: .5, 26: .35, 22: .3, 7: .2}),
    "memphis rap":   dict(always=(0,), n=(5, 7), w={14: .9, 20: .9, 18: .7, 4: .5, 26: .5, 6: .45, 12: .4, 30: .3, 16: .3, 10: .25}),
}
#  version 42: half from where the kicks of seven measured drill songs fall, half from the guides. They gather round the second bar's snare (20, 22, 24, 26);
#  the first bar has little after its sixth step, and most of them have four or five kicks in two bars
WANT42 = {"drill": dict(always=(0,), n=(4, 6), w={6: .75, 20: .5, 22: .55, 24: .75, 26: .45, 16: .35, 28: .25, 30: .35, 18: .2, 19: .2, 14: .2, 10: .15})}
#  version 43: uk drill, half from eight measured songs, half from the guides. The songs' most common kick after the one is beat 3 of the second bar, where the snare is
#  missing; the guides' are the one of the second bar and the pickup before it (14), then the 3+3+2 places. New York (above) stays barer: never a kick on 16
WANT43 = {"uk drill": dict(always=(0,), n=(4, 6), w={24: .9, 16: .75, 6: .6, 22: .6, 14: .55, 30: .5, 19: .35, 20: .3, 10: .2, 26: .2})}
FLOOR = (0, 4, 8, 12, 16, 20, 24, 28)
# a kick on every beat, and what a beat may add to it
OVER = {"drift phonk": ((), (), (30,), (14,), (22,), (14, 30), (6,), (10, 26)), "brazilian phonk": ((10,), (30,), (10, 26), (14, 30), (26,), (14,), ())}
# the funk beat, the other half of brazilian phonk
FUNK = ((0, 8, 11, 14, 16, 24, 27, 30), (0, 8, 11, 16, 24, 27, 30), (0, 8, 11, 14, 16, 24, 27), (0, 8, 10, 14, 16, 24, 26, 30), (0, 6, 8, 11, 16, 22, 24, 30), (0, 8, 11, 16, 22, 24, 30))
# 4-4-3-3-2 is what makes it Jersey: bar one always says it, bar two may answer with one hit less or one more
JERSEY1 = (0, 4, 8, 11, 14)
JERSEY2 = ((16, 20, 24, 27, 30), (16, 20, 24, 27), (16, 24, 27, 30), (16, 20, 27, 30), (16, 20, 24, 30), (16, 20, 24, 27, 29), (16, 20, 22, 24, 27, 30))


# Turns at the end of a phrase and moments inside a beat: what a genre allows (agreed: gap, roll, snare pickup; which genre gets which is our choice).
# (moments: composer.drum_moves, fills: grooves.fill). A genre or style that is not here keeps the common list.
TURNS = {"drill": (("stop", "kickless", "hats32"), ("hats", "hole", "snare2", "drag", "none")), "jersey drill": (("hats32",), ("kicks", "none")),
         "phonk": (("stop", "hats32"), ("hats", "hole", "none")), "drift phonk": (("stop",), ("hole", "none"))}
ONLY_808 = ("uk drill", "ny drill", "memphis rap")                             # our choice: no Moog, reese or FM bass here unless it is asked for
RUN = .14                                                                      # snares closer than this (seconds) are a run


def on(variety, genre, plan=None, follow=None) -> bool:
    return variety >= 41 and genre in GENRES and not plan and not (follow or {}).get("like")


def mine(S) -> bool:
    """Is this finished beat one of ours?"""
    R = getattr(S, "replay", None) or {}
    return on(R.get("variety") or 1, getattr(S, "genre", ""), None, R.get("follow")) and not getattr(S, "remix", False)


def _turns(genre, style):
    return TURNS.get(style or "") or TURNS[genre]


def moments(S, catalog):
    """The drum moments this beat may have: no rim and side drum taking turns, no rattling snare, no kick pushed off its place."""
    if not mine(S):
        return catalog
    can = _turns(S.genre, (S.replay or {}).get("style"))[0]
    return [c for c in catalog if c in can] or ["stop"]


def voices(style, genre) -> set:
    """Sounds the studio never picks here by itself: the choir. (Set for the genre or style in the settings of this version or later, it counts as asked for.)"""
    import tuning
    mine = {x for c in tuning.data()["changes"] if 41 <= c["since"] <= tuning.now() and c["who"] in (style, genre) and c["key"].startswith("dna.") and isinstance(c["value"], list) for x in c["value"] if isinstance(x, str)}
    return {"choir", "choir_aah"} - mine


# ---------------------------------------------------------------- 1. the kick
def _by_hand(style, genre) -> bool:
    """A kick line somebody set in the settings for this version or a later one stays as it was set."""
    import tuning
    return any(c["key"] in ("style.kick", "style.beat") and c["who"] == (style or genre) and 41 <= c["since"] <= tuning.now() and c["value"] for c in tuning.data()["changes"])


def _draw(r, W, snare):
    k = set(W["always"])
    n = r.randint(*W["n"])
    bars = lambda: [sum(x // 16 == b for x in k) for b in (0, 1)]
    for _ in range(40):
        if len(k) >= n and min(bars()) >= 2:                                  # (both real bars have two: the kick carries the beat)
            break
        can = {x: w for x, w in W["w"].items() if x not in k and x not in snare and not {(x + 1) % 32, (x - 1) % 32} & k}
        if len(k) >= n - 1:                                                   # the last ones go where they are missing
            can = {x: w for x, w in can.items() if bars()[x // 16] < 2} or can
        if not can:
            break
        k.add(r.choices(list(can), [w * w for w in can.values()])[0])         # (squared: what most songs have comes first)
    return tuple(sorted(k))


def _line(r, genre, style, snare):
    """-> (hook, verse, the hook's fourth bar, the verse's fourth bar)"""
    if style == "jersey drill":
        b = r.choice(JERSEY2)
        k = tuple(JERSEY1 + b)
        import tuning
        less = (20, 27) if tuning.now() < 71 else (r.choice([x for x in (20, 27) if x in b]),)   # version 71: one hit lighter, not two: its songs keep both
        verse = JERSEY1 + tuple(x for x in b if x not in less)
        end = r.choice([x for x in JERSEY2 if x != b])
        return k, verse, tuple(JERSEY1 + end), verse
    if style in OVER and (style == "drift phonk" or r.random() < .5):
        more = r.choice(OVER[style])
        k = tuple(sorted(FLOOR + more))
        extra = r.choice([x for x in ((30,), (22, 30), (27,), (14, 30)) if not set(x) <= set(more)])
        return k, FLOOR, tuple(sorted(set(k) | {x for x in extra if not {x - 1, x + 1} & set(k)})), FLOOR + (30,)
    if style == "brazilian phonk":
        k = r.choice(FUNK)
        W = {x: .5 for x in range(32)}
    else:
        import tuning
        W = (WANT43.get(style or genre) if tuning.now() >= 43 else None) or (WANT42.get(style or genre) if tuning.now() >= 42 else None) or WANT[style or genre]
        k = _draw(r, W, snare)
        W = {**W["w"], **{x: 9 for x in W["always"]}}
    # the verse: the same line, one hit easier; it never loses the ones that carry it
    verse = set(k)
    loose = [x for x in verse if x not in (0, 8, 24) and sum(y // 16 == x // 16 for y in verse) > 2]
    if len(k) > 3 and loose:
        verse.discard(min(loose, key=lambda x: W.get(x, .2) * r.uniform(.6, 1.4)))
    # the fourth bar: a pickup into the next line, or its last hit left out
    turn = set(k)
    pick = [x for x in (30, 29, 27, 22) if x not in turn and x not in snare and not {x - 1, (x + 1) % 32} & turn]
    if pick and (len(k) < 7 or r.random() < .5 or sum(x > 15 for x in turn) < 3):
        new = pick[0] if r.random() < .6 else r.choice(pick)
        turn.add(new)
    else:
        new = None
        if sum(x > 15 for x in turn) > 2:
            turn.discard(max(turn))
    vturn = set(verse) | ({new} if new is not None and r.random() < .5 else set())
    return k, tuple(sorted(verse)), tuple(sorted(turn)), tuple(sorted(vturn))


def kicks(G, genre, style, seed, snare, last=(), strict=False):
    """This beat's own line in its groove. Of six drawn lines the one least like the last beats' is played."""
    G = dict(G)
    fills = _turns(genre, style)[1]
    if not strict and G.get("fill") and G["fill"] not in fills:
        G["fill"] = random.Random(f"{seed or 1}:turn41").choice(fills)
    if style and style not in WANT and style not in OVER and style != "jersey drill" or not style and genre not in WANT or _by_hand(style, genre):
        return G
    old = [set(((x or {}).get("groove") or {}).get("kick") or ()) for x in list(last or ())[:8]]
    best = None
    for i in range(6 if any(old) else 1):
        L = _line(random.Random(f"{seed or 1}:{style or genre}:kick{i}"), genre, style, snare)
        k = set(L[0])
        near = max([len(k & o) / len(k | o) * .9 ** j for j, o in enumerate(old) if o] or [0.0])
        if best is None or near < best[0] - 1e-9:
            best = (near, L)
    k, verse, turn, vturn = best[1]
    G = dict(G, kick=k, kick_verse=k if strict else verse)
    if strict:                                                                # "strict" drums: one line all the way
        G.pop("kick_turn", None)
        G.pop("verse_turn", None)
    else:
        G.update(kick_turn=turn, verse_turn=vturn)
    return G


# ---------------------------------------------------------------- 2. the cowbell
def bell(seed) -> dict:
    """This beat's cowbell. The two tones of the circuit clash at 1.48; the upper one is held back, the buzz above it is rolled off, a quiet octave below gives it a
    body and it stops sooner. Each beat turns the knobs a little differently."""
    r = random.Random(f"{seed or 1}:bell")
    return {"upper": round(r.uniform(.38, .55), 2), "top": round(r.uniform(1500, 2100)), "body": round(r.uniform(.25, .45), 2), "tail": round(r.uniform(.09, .14), 3), "start": round(r.uniform(3.5, 6), 1)}


OFTEN = 0.85                                                                   # how often it leads a phonk or drift phonk beat; less right after a beat that had it
def _tone(k, midi, seconds):
    """Two square tones, the upper one held back, the buzz rolled off, a quiet octave below, a soft start and a short tail."""
    import numpy as np
    from scipy.signal import butter, sosfilt
    f1 = 440.0 * 2 ** ((midi - 69) / 12.0)
    n = int((min(seconds, .4) + .2) * SR)
    t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * f1 * t)) + k["upper"] * np.sign(np.sin(2 * np.pi * f1 * 1.48 * t))
    y = sosfilt(butter(1, f1 * .6, "high", fs=SR, output="sos"), x)
    y = sosfilt(butter(3, max(k["top"], f1 * 1.9), fs=SR, output="sos"), y) + k["body"] * np.sin(np.pi * f1 * t)
    y = y * (np.exp(-t / .055) * .6 + np.exp(-t / k["tail"]) * .4)
    a, z = max(2, int(k["start"] / 1000 * SR)), int(.03 * SR)
    y[:a] *= np.linspace(0, 1, a)
    y[-z:] *= np.linspace(1, 0, z)
    return y


class Bell:
    """The cowbell as an instrument of this beat: played like the ones in instruments.py."""
    ok, kind, name = True, "decay", "cowbell808"

    def __init__(self, seed):
        self.k, self.had = bell(seed), {}

    def range(self):
        return 58, 84

    def render(self, midi, vel, seconds, rng=None):
        import numpy as np
        vel = float(min(1.0, max(.05, vel)))
        key = (round(float(midi), 2), round(float(seconds), 3))
        if key not in self.had:
            y = _tone(self.k, midi, seconds)
            self.had[key] = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .25
        y = self.had[key] * (.25 + .75 * vel) ** 1.6
        return np.stack([y, y], 1).astype(np.float32)


def tick(seed):
    """The cowbell as a drum: the same tone, one note, shorter still."""
    import numpy as np
    k = dict(bell(f"{seed}:tick"), tail=.07)
    y = _tone(k, random.Random(f"{seed or 1}:tick-note").choice((69, 71, 72, 74)), .1)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def alone(bare, main, made=None):
    """The snare without the clap that lies on the backbeat: for ghosts and pickups. Built the way this beat's main snare was."""
    import numpy as np
    if made:
        import maker_drums as MD
        bare = MD.snare(made, bare)
    bare = np.asarray(bare, np.float32)
    return bare / (np.abs(bare).max() + 1e-9) * float(np.abs(np.asarray(main)).max())


BELL_REG = (60, 76)                                                            # where its tune is written: it used to reach 92


# ---------------------------------------------------------------- 3. the finished notes
def _has(S, p, b0, b1):
    a, e = b0 * S.bar_s, b1 * S.bar_s
    return any(n[0] < e - .05 and n[0] + n[2] > a + .05 for n in S.notes.get(p) or [])


def _picture(S, b0, b1):
    """Everything that is heard in these bars."""
    a, e = b0 * S.bar_s - .03, b1 * S.bar_s - .03
    return frozenset([p for p in MEL + ("bass",) if _has(S, p, b0, b1)] + [d[1] for d in S.drums if a <= d[0] < e])


def _cut(S, p, b0, b1):
    a, e = b0 * S.bar_s - .03, b1 * S.bar_s - .03
    out = []
    for n in S.notes.get(p) or []:
        if a <= n[0] < e:
            continue
        if n[0] < a and n[0] + n[2] > a + .08:                                # a held note is let go where the part steps out
            n = (n[0], n[1], a - n[0]) + tuple(n[3:])
        out.append(n)
    S.notes[p] = out


# (sixteenth, which note of the chord) in the two real bars of a counted one
FIGURES = (((0, 0), (6, 2), (12, 1)), ((0, 2), (6, 1))), (((0, 0), (4, 1), (8, 2)), ((4, 1), (8, 0))), (((0, 2), (8, 1)), ((0, 0), (6, 1), (12, 2))), (((2, 0), (6, 1), (10, 2)), ((2, 2), (6, 1)))


class _Band:
    """What every soft part has played so far, by chord: a part that comes in plays its own words, not new ones."""
    def __init__(self, S, phrase):
        self.S, self.ph, self.own = S, phrase, {}
        T = S.bar_s
        for p in MEL:
            for n in S.notes.get(p) or []:
                b = int((n[0] + .03) / T)
                if b < len(S.chords):
                    self.own.setdefault(p, {}).setdefault(str(S.chords[b]), {}).setdefault(b, []).append(n)
        up = ((S.design or {}).get("oct") or {}).get("lead", 0)
        L = sorted(n[1] + up for n in S.notes.get("lead") or [])
        self.floor = max((55, 60, 67), key=lambda x: min(abs(x + 5 - L[len(L) // 2]), 8)) if L else 60   # a figure without words of its own keeps away from the tune
        self.sec = {b: b - b0 for _, b0, nb in S.sections for b in range(b0, b0 + nb)}

    def words(self, p, b):
        """Notes for bar b, or None. The second voice only repeats itself in the same place of a phrase: the other half is the singer's."""
        S = self.S
        have = (self.own.get(p) or {}).get(str(S.chords[b])) or {}
        if p in ("counter", "lead"):
            have = {x: v for x, v in have.items() if self.sec.get(x, 0) % self.ph == self.sec.get(b, 0) % self.ph}
        if have:
            src = min(have, key=lambda x: (self.sec.get(x, 0) % 2 != self.sec.get(b, 0) % 2, abs(x - b)))
            return [(n[0] + (b - src) * S.bar_s, n[1], min(n[2], 2 * S.bar_s), round(n[3] * .75, 3)) + tuple(n[4:]) for n in have[src]]
        return None

    def holds(self, p):
        """Can this part lie under a verse as two held notes?"""
        import composer as C
        x = self.S.inst.get(p)
        return p in ("pad", "double") and bool(x) and (x in C.PAD_SOUNDS or x == "horn")

    def held(self, b, pf, p):
        """A soft part that never met this chord: two of its notes, held for the counted bar, where the part plays anyway."""
        import composer as C
        S = self.S
        if self.sec.get(b, 0) % pf:
            return []
        d, sc = S.chords[b]
        pcs, _ = C.chord_notes(sc, S.tonic, d, 0)
        mine = [n[1] for v in (self.own.get(p) or {}).values() for ns in v.values() for n in ns]
        low = 55 if not mine else min(max(min(mine), 52), 62)
        two = sorted(low + (x - low) % 12 for x in (pcs[1], pcs[2]))
        same = pf if b + pf - 1 < len(S.chords) and str(S.chords[b + pf - 1]) == str(S.chords[b]) else 1
        out = [(b * S.bar_s, m, same * S.bar_s * .97, .42) for m in two]
        if same == 1 and b + 1 < len(S.chords) and pf > 1:
            d, sc = S.chords[b + 1]
            pcs, _ = C.chord_notes(sc, S.tonic, d, 0)
            out += [((b + 1) * S.bar_s, low + (x - low) % 12, S.bar_s * .97, .42) for x in (pcs[1], pcs[2])]
        return out

    def broken(self, b, p):
        """A plucked or struck part without words of its own: the chord, one soft note after the other, the same small figure all through the beat."""
        import composer as C
        S = self.S
        d, sc = S.chords[b]
        pcs, _ = C.chord_notes(sc, S.tonic, d, 0)
        fig = FIGURES[(S.seed or 0) // 7 % len(FIGURES)][self.sec.get(b, 0) % 2]
        mine = [n[1] for v in (self.own.get(p) or {}).values() for ns in v.values() for n in ns]
        low = self.floor if not mine else min(max(min(mine), 55), 67)
        import instrument_book as IB
        e = IB.entry(S.inst.get(p)) or {}
        while low < e.get("lo", 0) and low + 23 <= e.get("hi", 127):             # (a music box has no low octave)
            low += 12
        return [(b * S.bar_s + s / 16 * S.bar_s, low + (pcs[i] - low) % 12, S.bar_s * .22, .42 if s % 8 == 0 else .36) for s, i in fig]

    def enter(self, p, b0, b1, pf, dry=False):
        """Plays part p in bars b0 .. b1 where it is silent. -> how many bars got something"""
        S, new, got = self.S, [], 0
        for b in range(b0, b1):
            if _has(S, p, b, b + 1):
                got += 1
                continue
            w = self.words(p, b)
            if w is None and self.holds(p):
                w = self.held(b, pf, p)
            elif w is None and p in ("double", "arp") and S.inst.get(p):
                w = self.broken(b, p)
                got += 1
            elif w:
                got += 1
            new += w or []
        if not dry and new:
            end = b1 * S.bar_s
            new = [(n[0], n[1], max(.08, min(n[2], end - n[0]))) + tuple(n[3:]) for n in new]
            S.notes[p] = sorted((S.notes.get(p) or []) + new, key=lambda n: n[0])
        return got


def _spare(S, band, b0, b1, pf, skip=()):
    """Soft parts that could come in here and be heard as another player."""
    here = {S.inst.get(p) for p in MEL if _has(S, p, b0, b1)}
    return [p for p in SOFT if p not in skip and S.inst.get(p) and S.inst.get(p) not in here and not _has(S, p, b0, b1) and band.enter(p, b0, b1, pf, dry=True) >= max(1, (b1 - b0) // 2)]


def _drum(S, r, b0, b1, pf, feel):
    """One small, soft drum idea for these bars only: an open hat that breathes out, or an answer after the snare. -> its name, or None"""
    T, s16 = S.bar_s, S.bar_s / 16
    inside = [d for d in S.drums if b0 * T - .03 <= d[0] < b1 * T - .03]
    parts = {d[1] for d in inside}
    can = []
    if "ohat" not in parts and sum(d[1] == "hat" for d in inside) >= 2 * (b1 - b0):
        can.append("ohat")
    if feel.get("groove") != "off" and not parts & {"rim", "perc", "cowbell"} and "hat" in parts:
        can.append("perc")
    if not can:
        return None
    p = r.choice(can)
    if p == "ohat":
        at = r.choice(((30,), (30,), (14,), (22,)))
    else:
        at = r.choice(((30,), (22, 30), (14, 30), (19, 22)))
    snare = [d[0] for d in S.drums if d[1] in ("snare", "clap")]
    new = []
    for b in range(b0, b1 - pf + 1, pf):
        for i, s in enumerate(at):
            t = b * T + s * s16 + r.uniform(-.003, .004)
            if any(abs(t - x) < .09 for x in snare):
                continue
            new.append((t, p, round((.27 if p == "ohat" else .3) * r.uniform(.9, 1.05), 3)))
    if not new:
        return None
    S.drums = sorted([d for d in S.drums if not (p == "ohat" and d[1] == "hat" and any(abs(d[0] - n[0]) < .05 for n in new))] + new, key=lambda d: d[0])
    return p


def _low_bell(S):
    """The whole tune is moved by octaves until its middle is low, and the second bell an octave above it goes."""
    at = lambda t: round(t, 2)
    L = sorted(S.notes.get("lead") or [])
    have = {(at(n[0]), n[1]) for n in L}
    L = [n for n in L if (at(n[0]), n[1] - 12) not in have]
    if not L:
        return
    m = sorted(n[1] for n in L)[len(L) // 2]
    k = 12 * round((sum(BELL_REG) / 2 - m) / 12)
    while max(n[1] for n in L) + k > BELL_REG[1] + 4 and m + k > BELL_REG[0] + 2:
        k -= 12
    if k and getattr(S, "art", None) and (S.art or {}).get("lead"):           # (a bell has no slides or pedals to move along)
        S.art = dict(S.art, lead={})
    S.notes["lead"] = [(n[0], n[1] + k) + tuple(n[2:]) for n in L]
    S.design["oct"] = dict((S.design or {}).get("oct") or {}, lead=0)


def _drift_hats(S, pf):
    """The hat answers the kick: 2 6 10 14 in every bar that has its kicks, nothing on them and nothing between."""
    x = lambda t: int(round((t % S.bar_s) / S.bar_s * 16)) % 16
    T, s16 = S.bar_s, S.bar_s / 16
    S.drums = [d for d in S.drums if d[1] not in ("hat", "ohat") or x(d[0]) % 4 == 2]
    K = {round(d[0] / s16) for d in S.drums if d[1] == "kick"}
    have = {round(d[0] / s16) for d in S.drums if d[1] in ("hat", "ohat", "crash")}
    r = random.Random(f"{S.seed or 1}:drift-hat")
    for name, b0, nb in S.sections:
        if name.startswith(("verse", "hook")):
            for b in range(b0, b0 + nb):
                for p in (2, 6, 10, 14):
                    q = b * 16 + p
                    if q not in have and (q - 2 in K):                        # (where the drums stop, the hat stops)
                        S.drums.append((b * T + p * s16 + r.uniform(-.002, .003), "hat", round((.46 if name.startswith("hook") else .36) * r.uniform(.93, 1.05), 3)))
    S.drums.sort(key=lambda d: d[0])


def _snare_runs(S, pf):
    """No clap beside the backbeat, and at most one short run of soft snares in eight bars, where the phrase ends."""
    T, step = S.bar_s, S.bar_s / 48
    main = {b: [x for x in (((S.dna or {}).get("snare") or {}).get(b) or [])] for b in ("bar1", "bar2")}
    first = {b: b0 for _, b0, nb in S.sections for b in range(b0, b0 + nb)}
    def back(t):
        b = int(t / T + .02)
        return any(abs(t - b * T - x * step) < 1.6 * step for x in main["bar2" if (b - first.get(b, 0)) % 2 else "bar1"])
    S.drums = sorted(d for d in S.drums if d[1] != "clap" or back(d[0]))
    sn = [d for d in S.drums if d[1] == "snare"]
    runs, used, out = [], set(), set()
    for d in sn:
        if runs and d[0] - runs[-1][-1][0] < RUN:
            runs[-1].append(d)
        else:
            runs.append([d])
    for R in runs:
        if len(R) < 2:
            continue
        b = int(R[0][0] / T + .02)
        i = b - first.get(b, 0)
        if i % (4 * pf) >= 3 * pf and i // 8 not in used and len(R) <= 4:
            used.add(i // 8)
            continue
        best = next((d for d in R if back(d[0])), max(R, key=lambda d: d[2]))
        out |= {id(d) for d in R if d is not best}
    S.drums = [d for d in S.drums if id(d) not in out]


def move(S, seed, feel=None, asked=()):
    """Verses keep two melody parts, and something small changes at least every eight bars. Hook 1 is worked on, the others are copies of it."""
    feel = feel or {}
    r = random.Random(f"{seed or 1}:move")
    pf = max(1, int(round(S.bpm / S.felt)))
    ph = 2 * max(pf, getattr(S, "tune_bars", 0) or 0)
    own = (S.design or {}).get("hook_sound")
    keep = {p for p in MEL if str(S.inst.get(p)).rstrip("7") in {str(x).rstrip("7") for x in asked or ()}}   # an instrument that was asked for is never taken out
    strict = feel.get("drums") == "strict"
    if S.inst.get("lead") == "cowbell808":
        _low_bell(S)
    size = lambda k: [sum(_has(S, p, b, b + 1) for p in MEL) for q, b0, nb in S.sections if q.startswith(k) for b in range(b0, b0 + nb)]
    band, said, last, hook = _Band(S, ph), {"bed": 0, "out": 0, "in": 0, "swap": 0, "drums": 0}, None, False
    if feel.get("cowbell") is None and any(S.inst.get(p) == "cowbell808" and S.notes.get(p) for p in MEL):
        S.drums = [d for d in S.drums if d[1] != "cowbell"]                   # one cowbell at a time: the one with the tune
    _snare_runs(S, pf)
    if (S.replay or {}).get("style") == "drift phonk" and not feel.get("keeper"):
        _drift_hats(S, pf)
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        if kind not in ("verse", "hook") or kind == "hook" and hook:
            continue
        hook = hook or kind == "hook"
        blocks = [(a, min(b0 + nb, a + 4)) for a in range(b0, b0 + nb, 4)]
        verse = kind == "verse"
        if verse:                                                             # 1. the bed: two melody parts nearly all the time
            thin = lambda t: sum(sum(_has(S, p, b, b + 1) for p in MEL) < 2 for b in range(*t))
            rest = r.randrange(len(blocks)) if len(blocks) >= 6 and r.random() < .4 else None   # (a long verse may have one bare moment)
            now = None
            for i, t in enumerate(blocks):
                if i == rest or thin(t) == 0:
                    continue
                part = [p for p in SOFT if p != own and _has(S, p, *t) and S.inst.get(p)]
                can = [p for p in part if p != "counter" and band.enter(p, *t, pf, dry=True) > t[1] - t[0] - thin(t)] or _spare(S, band, *t, pf, {own, "counter"}) or _spare(S, band, *t, pf, {own})
                if not can:
                    continue
                if now not in can or i % 2 == 0:
                    now = r.choice([p for p in can if p != now] or can)
                band.enter(now, *t, pf)
                said["bed"] += 1
        elif size("verse"):                                                   # a hook is fuller than the verses, also in a beat with few parts
            v = size("verse")
            for p in sorted(_spare(S, band, b0, b0 + nb, pf) + [q for q in SOFT[:3] if S.inst.get(q) and _has(S, q, b0, b0 + nb)], key=lambda q: q == own):
                if sum(size(name)) / nb >= max(2.6, sum(v) / len(v) + .5):
                    break
                band.enter(p, b0, b0 + nb, pf)
        still = 0
        for i in range(1, len(blocks)):                                       # 2. the same picture for a third time never happens, a second time not always
            P0, P1 = _picture(S, *blocks[i - 1]), _picture(S, *blocks[i])
            if P0 != P1:
                still = 0
                continue
            still += 1
            if still < 2 and r.random() < .45:
                continue
            t = blocks[i]
            on_ = [p for p in MEL if _has(S, p, *t)]
            gone = [p for p in on_ if p in SOFT and p != own and p not in keep]
            spare = _spare(S, band, *t, pf, {own})
            late = i >= len(blocks) / 2
            ways = []
            if gone and len(on_) >= (3 if verse else 4) and not (kind == "hook" and i == len(blocks) - 1):
                ways += ["out"] * (1 if late else 2)
            if spare and len(on_) < (3 if verse and sum(size(name)) / nb < 2.35 else 2 if verse else 5):
                ways += ["in"] * 2
            if spare and gone and len(on_) >= 2:
                ways += ["swap"] * 2
            if not strict:
                ways += ["drums"] * 2
            for w in sorted(dict.fromkeys(r.sample(ways, len(ways))), key=lambda w: w == last):   # (not the same trick twice in a row)
                if w == "drums":
                    if not _drum(S, r, *t, pf, feel):
                        continue
                if w in ("out", "swap"):
                    _cut(S, r.choice(gone), *t)
                if w in ("in", "swap"):
                    band.enter(r.choice(spare), *t, pf)
                if _picture(S, *t) == P0:
                    continue
                said[w] += 1
                last, still = w, 0
                break
    import team_room as TR
    spots = [(a, min(b0 + nb, a + 4), b0, b0 + nb) for q, b0, nb in S.sections if q.startswith("verse") for a in range(b0, b0 + nb, 4)]
    r.shuffle(spots)
    for a, b, lo, hi in spots:                                                # 3. ... and a verse never gets so full that a voice has no place
        if TR.measure(S)["verse"] <= 3.4:
            break
        on_ = [p for p in ("lead",) + SOFT if _has(S, p, a, b) and p not in keep]   # (the tune's answers step back first)
        near = [_picture(S, x, x + 4) for x in (a - 4, b) if lo <= x < hi]
        for p in on_:
            if sum(_has(S, q, a, b) for q in MEL) > 2 and _picture(S, a, b) - {p} not in near and all(sum(_has(S, q, x, x + 1) for q in MEL if q != p) > 1 for x in range(a, b)):
                _cut(S, p, a, b)
                break
    S.design["moves41"] = said
    return said


def _not_alone(S):
    """A small sound never keeps a bar company all by itself: no hat, no rim and no low drum there either."""
    bar = lambda t: int(t / S.bar_s + .02)
    hats = {bar(d[0]) for d in S.drums if d[1] in ("hat", "ohat")}
    S.drums = [d for d in S.drums if d[1] not in ("rim", "perc") or bar(d[0]) in hats]


def say(S):
    d = (S.design or {}).get("moves41") or {}
    b = [f"{d[k]} {t}" for k, t in (("out", "times a part steps out for four bars"), ("in", "times one comes in"), ("swap", "times two parts change places"), ("drums", "times the drums answer")) if d.get(k)]
    return "it keeps moving: " + ", ".join(b) if b else ""
