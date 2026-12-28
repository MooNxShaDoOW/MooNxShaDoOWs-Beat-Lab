"""How the chords are played (version 41): who sits at which keys, and what his hands do there.

Every chord of every beat used to be one of four things: held from beat 1, stabs, two half notes ("pulse"), or climbing a 16th per note ("broken") - whatever the
instrument and whatever the genre. Counted on 24 beats a style, neo soul, jazzhop, lo-fi and pluggnb struck every single chord on beat 1, choirs were chopped into
stabs, and a quarter of the neo soul chords lay in the mud. What real players do, from players, teachers and producers (in short: MusicRadar on Chicago house
piano, deep house ninths, Glasper, organ and clavinet; Attack Magazine on Kerri Chandler and parallel chords; Yamaha on electric piano and organ; Berklee and
Sound on Sound on strings; Red Bull Music Academy with Teddy Riley, Scott Storch, Mannie Fresh and Kerri Chandler; Splice on pluggnb and Memphis):

  comp      r&b, neo soul and jazz hands: one to three strikes a bar, the places change from bar to bar, the next chord sometimes comes early
  line      drill, Memphis, crunk, west coast: one note at a time over a low one, with rests longer than the phrase - not block chords
  stabs     as short as they are played (house: a sixteenth), even, never the same two bars all song; with the swing the drums have
  pulse     real eighths in the hook, quarters in the verse
  held      bows, voices and pads are held. A choir breathes
The bass has the root, so the hands leave it out where the players do; nothing thick below C3; strings are a few lines, not a keyboard chord."""
import random

KEYS = {"piano", "grand_piano", "upright_piano", "piano_knight", "dark_keys", "epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli", "fm_piano"}
ORGANS = {"organ", "organ_soft"}
MALLETS = {"pluck", "bell", "vibraphone", "celesta", "music_box", "glock", "kalimba", "marimba", "toy_piano", "hang_drum", "strings_pizz", "xylo", "hand_chimes"}
VOICES = {"choir", "choir_aah"}
BOWED = {"strings", "strings_trem"}
PADS = {"synth_pad", "analog_pad", "supersaw_pad", "glass_pad"}
CHOPPED = {"clavinet", "wah_guitar"}
BLOWN = ("horn", "trumpet", "trombone", "flute", "clarinet")

#  how often the chord player comps instead of holding, and how busily (2 = up to three strikes a bar)
COMP = {"neo soul": (.9, 2), "jazzhop": (.9, 2), "jazz rap": (.85, 2), "r&b": (.7, 1), "lo-fi": (.6, 1), "pluggnb": (.65, 1), "boom bap": (.55, 1), "deep house": (.35, 1),
        "jerk": (.3, 1)}
#  version 55: how often held chords are struck instead - a loop cut from a record and played on pads (hip hop: 35 of 48 beats lay on held chords and leaned to r&b)
HIT = {"hip hop": .85}
#  ... and a chop rings until the next one cuts it off: short ones left holes, and the drums ticked out of the silence
RINGS = {"hip hop"}
#  strikes in one counted bar (16ths). 14 = the next chord comes early. The first list is for calm hands
CALM = ((0,), (0, 10), (0,), (0, 6), (0, 11), (0, 14), (0, 7))
BUSY = ((0, 10), (0, 7), (2, 10), (0, 3, 10), (0, 14), (0, 6, 11), (3, 10), (0, 11), (0, 6, 14), (2, 9))
#  who plays a line where the others play chords: the 16ths of two real bars, lowest and highest note, how hard, octaves
FAR = ((0, 6, 12, 16, 22), (0, 3, 6, 16, 22), (0, 3, 6, 11), (0, 6, 10, 16), (4, 7, 10, 20), (0, 4, 10, 16), (0, 6, 9, 16, 25), (0, 3, 8, 16))
CELL = ((0, 4, 8, 12, 16, 20, 24), (0, 4, 8, 16, 20, 24), (0, 4, 6, 12, 16, 20, 22), (0, 2, 4, 8, 16, 18, 20))
RIFF = ((0, 3, 6, 16, 19, 22), (0, 3, 6, 10, 16, 19, 22, 26), (0, 6, 10, 16, 22, 26), (2, 6, 10, 18, 22, 26), (0, 4, 7, 16, 20, 23))
LINE = {"drill": (FAR, 60, 79, .8, False), "uk drill": (FAR, 60, 79, .8, False), "ny drill": (FAR, 60, 79, .85, False), "chicago drill": (FAR, 64, 81, .95, False),
        "jersey drill": (RIFF, 60, 79, .85, False), "memphis rap": (CELL, 48, 67, .9, False), "phonk": (CELL, 52, 72, .85, False), "drift phonk": (FAR, 52, 72, .8, False),
        "crunk": (RIFF, 50, 67, 1.1, True), "modern west coast": (RIFF, 58, 74, 1.0, True), "trap": (FAR, 57, 76, .85, False), "plugg": (FAR, 62, 81, .75, False),
        "dark plugg": (FAR, 50, 69, .8, False), "milwaukee": (RIFF, 60, 79, .95, False)}
SAME = {"ny drill", "memphis rap", "crunk", "modern west coast", "phonk"}     # the cell is never varied: that is the style
ONE_HAND = {"memphis rap", "crunk", "modern west coast", "phonk"}
HARD8 = {"detroit"}                                                           # eighths: one low note, two above
ROOTLESS = {"neo soul", "jazz rap", "jazzhop", "r&b", "lo-fi", "pluggnb", "deep house", "trap soul", "new jack swing", "hip hop"}
DARK = {"detroit", "memphis rap", "dark plugg"}                               # may play an octave down, with two notes
PAD_STABS = {"jersey club", "dance pop", "house", "deep house", "tech house", "synth-pop", "milwaukee", "new orleans bounce", "brazilian phonk"}
SNAP = {"house": 1.0, "deep house": 1.3, "tech house": .9, "afro house": 1.3, "dance pop": 1.3, "jersey club": 1.2, "milwaukee": 1.0, "new jack swing": 1.4, "detroit": 1.4,
        "brazilian phonk": 1.0, "new orleans bounce": 1.4, "synth-pop": 1.4}   # how long a stab is, in 16ths (others 2)
EVEN = {"house", "deep house", "tech house", "afro house", "dance pop", "new jack swing", "jersey club"}
SLIPS = {"neo soul": .1, "r&b": .08, "pluggnb": .06, "jazz rap": .07, "jazzhop": .08, "trap soul": .04}
PARALLEL = {"house": .45, "deep house": .5, "tech house": .7}                 # one shape moved whole: every chord has the same colour, like a sampled chord on other keys
#  the clavinet's figures: (16th, strength); under .4 it is a touch between the notes, hardly a sound
CLAV = (((0, 1.0), (3, .72), (6, .88), (10, .66), (13, .55)), ((0, 1.0), (2, .3), (3, .8), (7, .85), (10, .9), (13, .3), (14, .6)),
        ((0, .95), (4, .3), (6, .9), (7, .3), (9, .75), (12, .85), (15, .3)), ((2, .8), (3, .35), (6, 1.0), (10, .85), (11, .3), (14, .75)),
        ((0, 1.0), (1, .3), (5, .8), (8, .7), (11, .9), (13, .35), (15, .55)), ((0, .9), (3, .85), (5, .3), (8, 1.0), (11, .8), (12, .3), (14, .65)))
NOT_CHORDS = {"harp": (), "clavinet": ("g-funk", "r&b", "new jack swing"), "pipe_organ": ("phonk", "drill")}   # the bed of a beat only there
SAWS_OUT = {"plugg", "pluggnb", "dark plugg", "jerk", "house", "deep house", "afro house", "trap soul", "drill", "uk drill", "ny drill"}
HOUSES = {"house", "deep house", "tech house", "afro house"}


def base(x):
    x = str(x or "")
    return x[:-1] if x.endswith("7") else x.replace("7_", "_")


def unfit(role, x, genre, style):
    """An instrument nobody in this genre gives this job (what the user turned up is never asked)."""
    x, who = base(x), style or genre
    if role == "chords":
        if x in NOT_CHORDS and not {who, genre} & set(NOT_CHORDS[x]):
            return True
        return genre == "rage" and x in ("brass_stab", "organ_soft")
    if role in ("pad", "double") and x == "supersaw_pad":
        return who in SAWS_OUT
    return role == "arp" and who in HOUSES and x.startswith(("guitar", "nylon", "wah"))


def no_sting(v, pcs, root, low=48):
    """Version 43: two held notes a minor ninth apart (C over the B an octave below) sting. The upper one goes under the chord; is there no room, the lower one takes the
    nearest other note of the chord. A ninth over the chord's own root is meant (a dominant) and stays."""
    v = sorted(set(v))
    for _ in range(3):
        hit = next(((a, a + 13) for a in v if a + 13 in v and a % 12 != root % 12), None)
        if hit is None:
            break
        a, b = hit
        others = [m for m in v if m != b]
        if b - 24 >= low and not any(abs(b - 24 - m) in (1, 13) for m in others):
            v = sorted(others + [b - 24])
            continue
        others = [m for m in v if m != a]
        can = [m for m in range(max(low, a - 5), a + 6) if m % 12 in {p % 12 for p in pcs} and m not in v and not any(abs(m - q) in (1, 13) for q in others)]
        v = sorted(others + ([min(can, key=lambda m: (abs(m - a), m))] if can else []))
    return v


class Hands:
    """One beat's chord player. compose() calls chord() at every chord change."""

    def __init__(self, S, seed, genre, style, how, seventh=0):
        self.S, self.g, self.style, self.who, self.x = S, genre, style, style or genre, base(S.inst.get("chords"))
        self.r = r = random.Random(f"{seed or 1}:keys")
        self.T, self.st = S.bar_s, S.bar_s / 16
        self.pf = max(1, int(round(S.bpm / S.felt)))
        self.way = self._way(how)
        self.root_out = self.who in ROOTLESS and (self.x in KEYS or self.x in ORGANS or self.x == "vibraphone") and r.random() < .8
        self.down = self.who in DARK and self.x in KEYS and self.way != "line" and r.random() < .4
        import tuning
        self.high = self.who in HARD8 and tuning.now() >= 50                  # Detroit's piano is a high one: it never drops, and its low note leaves the bottom to the 808
        self.down = self.down and not self.high
        self.par = self.who in PARALLEL and self.way == "stabs" and self.x not in BOWED | VOICES and r.random() < PARALLEL[self.who]
        self.quality = (0, 3, 7) if self.who == "tech house" or not seventh else (0, 3, 7, 10, 14) if self.who == "deep house" and r.random() < .5 else (0, 3, 7, 10)
        if "planing" in (S.design or {}):                                     # version 49: decided with the chords, so the bass and the tune go along
            self.par = bool(S.design["planing"]) and self.x not in BOWED | VOICES
        self.rings = self.who in RINGS and tuning.now() >= 55
        self.prev_pad = self.prev_top = self.last = None
        a, b, c = r.sample(BUSY if COMP.get(self.who, (0, 1))[1] == 2 else CALM, 3)
        if len(a) == len(b) == 1:
            b = (0, 10)
        self.figs = (a, b, a, c)
        L = LINE.get(self.who) or LINE.get(genre) or LINE["trap"]
        self.line = dict(on=r.choice(L[0]), lo=L[1], hi=L[2], vel=L[3], octaves=L[4], walk=self._walk(r), low=self.who not in ONE_HAND)
        self.push = self.who in ("house", "deep house", "dance pop") and r.random() < .6
        self.answer, self.edit = r.randrange(1, 8), r.choice((-2, -1, 1, 2, 0))   # what the second bar of the stabs changes
        self.two_hands = self.x in KEYS and self.who in ("house", "dance pop") and r.random() < .8
        S.design["chords"] = {"eighths": "pulse"}.get(self.way, self.way)
        S.design["oct"] = dict(S.design.get("oct") or {}, chords=-12 if self.down else 0)
        S.design["keys"] = {"way": self.way, "clav": r.randrange(len(CLAV)), "parallel": self.par}
        S.key_rolls = []

    def _way(self, how):
        x, who, r = self.x, self.who, self.r
        if x in CHOPPED or x in VOICES or x in BOWED or x == "pipe_organ":    # (the clavinet's chop is written later, out of a held chord)
            return "held"
        if who == "tech house":                                               # one mark on the loop; a held progression is another music
            return "stabs"
        if who == "dance pop" and how == "pulse" and r.random() < .35 or who == "jersey club" and how == "pulse" and r.random() < .6:
            how = "stabs"
        import tuning
        if who in HIT and tuning.now() >= 55 and how in ("held", "broken") and x not in PADS and r.random() < (1.0 if tuning.now() >= 60 else HIT[who]):   # (60: a held one is the r&b way, always)
            how = "stabs" if x in ORGANS or r.random() < .6 else "pulse"
        if x in PADS:
            if how in ("stabs", "pulse") and (who in PAD_STABS or (self.S.design or {}).get("pop")):   # (pop from version 49: wide synths that pulse)
                return "held" if who == "synth-pop" and r.random() < .6 else how
            return "held"
        if x in ORGANS:
            return "stabs" if how == "stabs" else "held"
        if x in KEYS or x in MALLETS:
            if who in HARD8 and x in KEYS:
                return "eighths" if r.random() < .75 else "stabs"
            lines = who in LINE or not self.style and self.g in LINE
            if lines and (how in ("broken", "pulse") or r.random() < (.55 if self.g in ("drill", "phonk") else .3)):
                return "line"
            if x in KEYS and (how in ("held", "broken") or who in ("neo soul", "jazzhop", "jazz rap")) and r.random() < COMP.get(who, (0, 1))[0]:
                return "comp"
            if how == "broken":
                return "line" if x in MALLETS else "held"
        return how

    @staticmethod
    def _walk(r):
        """The line's steps over the notes of the chord: a few pitches, one of them said again, never up and down a ladder."""
        a = r.choice(((2, 1, 0), (0, 1, 0), (2, 2, 1), (1, 2, 0), (2, 0, 1), (3, 2, 0), (0, 0, 1), (1, 0, 2)))
        b = r.choice(((1, 0), (0, 1), (2, 1), (0, 0), (1, 1), (2, 0)))
        return a + b + a[:2] + (r.choice((0, 1)),)

    # ------------------------------------------------------------ which notes
    def pcs(self, pcs, root):
        """The chord's notes; where one shape is moved whole, that shape's."""
        return [(root + q) % 12 for q in self.quality] if self.par else pcs

    def grip(self, v, root, bass):
        """What the hands take of a voicing: no root where the bass has it, nothing thick down low."""
        import tuning
        v = sorted(set(v))
        if self.par:                                                          # the same shape on another key, whichever way is nearest
            self.last = min((root % 12 + 12 * o for o in (4, 5)), key=lambda m: abs(m - (self.last if self.last is not None else 56)))
            return [self.last + i for i in (self.quality[1:] if len(self.quality) > 4 and bass else self.quality)]
        if self.root_out and bass and len({m % 12 for m in v}) >= 4:
            v = [m for m in v if m % 12 != root % 12]
        if self.who in LINE and self.who not in ("trap", "plugg") and self.way == "stabs" and self.x in KEYS | MALLETS and len(v) > 2:
            v = v[-2:]
        if self.down:
            up = [m for m in v if (m - root) % 12 in (3, 4, 7)][:1] or v[-1:]
            low = root % 12 + (48 if root % 12 < 4 else 36)
            return sorted({low, up[0] if up[0] - low <= 24 else up[0] - 12})
        for _ in range(5):
            thick = next((i for i in range(len(v) - 1) if v[i + 1] - v[i] < 7 and v[i] < 48), None)
            if thick is None:
                break
            v = sorted(set(v[:thick] + v[thick + 1:] + [v[thick] + 12]))
        if tuning.now() >= 43 and len(v) > 2 and any(m - v[0] == 13 for m in v):   # two neighbours an octave apart (E under F) sting; the lower one goes up instead: a seventh
            v = sorted(set(v[1:] + [v[0] + 12]))
        return no_sting(v, v, root) if tuning.now() >= 43 else v

    # ------------------------------------------------------------ the strikes
    def _put(self, t, v, d, vel, roll=False):
        self.S.notes["chords"] += [(t, m, d, vel) for m in v]
        if roll:
            self.S.key_rolls.append(t)

    def _swing(self, st):
        return self.S.swing * self.st * .5 if int(st) % 2 == 1 else 0.0

    def _early(self, t0, steps):
        """The next chord comes before its bar: what still rings lets go."""
        t = t0 - steps * self.st
        self.S.notes["chords"] = [(n[0], n[1], max(.06, t - n[0] - .01), n[3]) + tuple(n[4:]) if n[0] < t - .02 < n[0] + n[2] else n
                                  for n in self.S.notes["chords"] if not t - .02 <= n[0] < t0 - .02]
        return t

    def chord(self, b, sec, kind, v, root, bars, vel, stabs, bass=True):
        """The chord that begins in bar b and lasts so many bars -> the notes he took. sec: (first bar, bars) of its section; v: a voicing; stabs: this beat's places in a bar."""
        st, way, T, t0, first, full = self.st, self.way, self.T, b * self.T, b == sec[0], v
        slow = bool(((self.S.design or {}).get("pop") or {}).get("grow"))     # a slow pop song: the chords ring until the hook
        if slow and kind != "hook":
            way = "held"
        v = self.grip(v, root, bass)
        if way == "comp":
            self._comp(b, sec, v, bars, vel)
        elif way == "line":
            self._line(b, sec, bars, full, root, vel, bass)
        elif way in ("pulse", "eighths"):
            n = 8 if way == "eighths" or kind == "hook" and self.who in ("synth-pop", "dance pop", "pop", "hip hop", "house") and not slow else 4
            k_ = (1.0, .7, .85, .7) if n == 8 else (1.0, .8, .9, .78)
            step = T / n
            hand = v[-2:] if way == "eighths" else v
            low = [root % 12 + (48 if self.high or root % 12 < 4 else 36)] if way == "eighths" and not self.down else []
            for k in range(bars * n):
                if not (way == "eighths" and k % 16 == 15):                   # (a breath at the end of two bars)
                    self._put(t0 + k * step, sorted(set(hand + (low if k % 4 == 0 else []))), step * (.5 if way == "eighths" else .94 if self.rings else .58), vel * k_[k % 4])
        elif way == "stabs":
            self._stabs(b, sec, bars, v, root, vel, stabs)
        elif way == "broken":                                                 # a guitar or a harp picks its chord
            for j, m in enumerate(sorted(v)):
                self._put(t0 + j * st, [m], max(.2, bars * T * .98 - j * st), vel * (1 - .06 * j))
        else:
            gap = self.r.uniform(.15, .3) if self.x in VOICES and bars * T > 1.5 else .02 * bars * T
            self._put(t0 + self.r.uniform(0, .008), v, bars * T - gap, vel, roll=first and self.x in KEYS)
        return v

    def _comp(self, b, sec, v, bars, vel):
        fbars, fst, first, t0 = max(1, bars // self.pf), self.st * self.pf, b == sec[0], b * self.T
        n0, hits = (b - sec[0]) // self.pf, []
        for i in range(fbars):
            for s in self.figs[(n0 + i) % 4]:
                if s == 14:                                                   # (early only where the chord changes: the next chord writes it)
                    s = 10 if i < fbars - 1 else None
                if s is not None:
                    hits.append(i * 16 + s)
        if not first and 14 in self.figs[(n0 - 1) % 4]:
            hits = [h for h in hits if h >= 4]
            self._put(self._early(t0, 2 * self.pf), v, ((hits[0] if hits else fbars * 16) + 2) * fst * .94, vel * .95)
            lead = False
        else:
            lead = True
            if first and hits[0]:
                hits = [0] + hits                                             # a section begins together
        for j, s in enumerate(hits):
            d = ((hits[j + 1] if j + 1 < len(hits) else fbars * 16) - s) * fst
            again = j > 0 or not lead
            if again and self.r.random() < .4:
                d = min(d, self.r.choice((2, 3, 4)) * fst)
            w = v[1:] if again and len(v) > 3 and self.r.random() < .5 else v   # (the second strike is a lighter hand)
            self._put(t0 + s * fst + (self._swing(s) if self.pf == 1 else 0), w, d * .96, vel * (.8 if again else 1.0), roll=first and not j)

    def _stabs(self, b, sec, bars, v, root, vel, stabs):
        st, T = self.st, self.T
        places = sorted(set(stabs or (0, 6, 12)))
        two = list(places)
        if len(two) > 1:                                                      # the second bar answers: one stab somewhere else, or one less
            q = two.pop(1 + self.answer % (len(two) - 1))
            if self.edit and 0 < q + self.edit < 16 and q + self.edit not in two:
                two = sorted(two + [q + self.edit])
        long_ = SNAP.get(self.who, 2.0)
        early = self.push and b > sec[0]
        if early:                                                             # the next chord's stab, an eighth ahead
            self._put(self._early(b * T, 2), v, long_ * st, vel * .92)
        for k in range(bars):
            n = b - sec[0] + k
            now = two if n % 2 else places
            if n % 8 == 7 and len(now) > 2:
                now = now[:-1]                                                # (every eighth bar leaves a hole)
            for i, s in enumerate(now):
                if early and k == 0 and s == 0:
                    continue
                w = (1.0 if s % 4 == 2 or i == 0 else .9) if self.who in EVEN else 1.0 - .11 * min(i, 3)
                d = long_ * st * (2.2 if self.who in HOUSES and n % 2 and i == len(now) - 1 else 1.0)
                if self.rings:
                    d = max(d, ((now[i + 1] if i + 1 < len(now) else 16) - s) * st * .94)
                t = (b + k) * T + s * st + self._swing(s)
                self._put(t, v, d, vel * w)
                if self.two_hands and i % 2 == 0:
                    self._put(t, [root % 12 + (48 if root % 12 < 5 else 36)], d, vel * w * .8)

    def _line(self, b, sec, bars, v, root, vel, bass):
        st, T, L = self.st, self.T, self.line
        tones = sorted({m + 12 * o for m in v for o in range(-3, 4) if L["lo"] <= m + 12 * o <= L["hi"] and (m - root) % 12 in (0, 3, 4, 6, 7, 8)})
        if len(tones) < 2:
            return self._put(b * T, v, bars * T * .95, vel)
        mid = (L["lo"] + L["hi"]) / 2 if self.last is None else self.last
        i0 = max(0, min(len(tones) - 4, min(range(len(tones)), key=lambda i: abs(tones[i] - mid)) - 1))
        self.last = tones[min(len(tones) - 1, i0 + 1)]
        if L["low"]:                                                          # what holds the harmony under the line: a third or a fifth, the root where no bass plays
            third = next((m for m in tones if (m - root) % 12 in (3, 4)), tones[0]) % 12 + 48
            fifth = (root + 7) % 12 + 48
            low = [m for m in ([third] if third >= 52 else []) + [fifth if bass else root % 12 + 48] if m < L["lo"]][:1] or [root % 12 + 48]
            self._put(b * T, low, bars * T * .96, vel * .72)
        for k in range(0, bars, 2):
            n = (b - sec[0] + k) // 2
            on = [s for s in L["on"] if s < 16 * (bars - k)]
            for j, s in enumerate(on):
                w = L["walk"][j % len(L["walk"])]
                if j == len(on) - 1 and n % 4 == 3 and self.who not in SAME:
                    w += 1                                                    # the fourth time round ends elsewhere
                i = min(len(tones) - 1, i0 + w)
                d = min((on[j + 1] if j + 1 < len(on) else s + 6) - s, 6) * st * (.55 if L["octaves"] else .92)
                x = vel * L["vel"] * (1.0 if j == 0 else .82 if s % 4 else .92)
                t = (b + k) * T + s * st + self._swing(s)
                self._put(t, [tones[i]], d, x)
                if L["octaves"]:
                    self._put(t, [tones[i] - 12], d, x * .85)
                elif not L["low"] and j == 0 and i > 0:                       # one hand: the first strike has two notes
                    self._put(t, [tones[i - 1]], d, x * .8)

    # ------------------------------------------------------------ the parts beside them
    def pad(self, b, pcs, root, bars, vel, keys, lo, hi):
        """Three voices that move as little as they can, on other keys than the chord player's."""
        import composer as C
        x, T = base(self.S.inst.get("pad")), self.T
        v = C.voice([p for p in pcs if len(pcs) < 4 or p != root % 12][:4], self.prev_pad, lo, hi)
        w = [m for m in v if m not in keys]
        if len(w) < 2:                                                        # they share a place: the pad goes round it
            w = sorted({m + 12 if m in keys and m + 12 <= hi + 9 else m for m in v})
        w = w[:3]
        if x in BOWED and len(w) == 3 and w[2] - w[0] < 12 and w[1] + 12 <= hi + 12:
            import tuning
            w = sorted((w[1], w[2], w[0] + 12) if tuning.now() >= 43 and w[1] - w[0] == 1 else (w[0], w[2], w[1] + 12))   # strings lie open
        import tuning
        if tuning.now() >= 43:
            w = no_sting(w, pcs, root)
        self.prev_pad = w
        gap = self.r.uniform(.15, .3) if x in VOICES and bars * T > 1.5 else .02 * bars * T
        self.S.notes["pad"] += [(b * T, m, bars * T - gap, vel) for m in w]

    def double(self, b, kind, pcs, root, bars, vel, lo, hi):
        """Beside the chords: one long upper line for bows, voices and horns; a pianist only marks the hook's changes."""
        x, T = base(self.S.inst.get("double")), self.T
        can = [m for m in range(lo + 4, hi + 1) if m % 12 in set(pcs) - ({root % 12} if len(pcs) > 3 else set())]
        if not can:
            return
        top = min(can, key=lambda m: (abs(m - (self.prev_top if self.prev_top is not None else (lo + hi) / 2 + 2)), m))
        self.prev_top = top
        under = [m for m in can if 3 <= top - m <= 9][-1:]
        if x in KEYS | MALLETS:
            if kind == "hook" or (b // max(1, bars)) % 2 == 0:
                self.S.notes["double"] += [(b * T + .01, m, min(bars * T * .9, 2.5), vel) for m in [top] + under]
            return
        gap = self.r.uniform(.15, .3) if x in VOICES and bars * T > 1.5 else .03 * bars * T
        self.S.notes["double"] += [(b * T + .01, m, bars * T - gap, vel) for m in ([top] if x in BOWED | VOICES or x.startswith(BLOWN) else under + [top])]


def holes(S, seed):
    """An arpeggio is a figure with holes, not a stream: the same steps rest in every bar, and the last bar of four fills one."""
    ns = sorted(S.notes.get("arp") or [])
    if len(ns) < 16 or not (S.design or {}).get("keys"):
        return 0
    T, r = S.bar_s, random.Random(f"{seed or 1}:holes")
    gaps = sorted(b[0] - a[0] for a, b in zip(ns, ns[1:]) if b[0] - a[0] > .02)
    per = max(1, round(T / gaps[len(gaps) // 2])) if gaps else 1
    if per < 6:
        return 0
    rest = set(r.sample(range(1, per), max(1, min(5, round(per * r.uniform(.16, .32))))))
    fill = r.choice(sorted(rest))
    short = r.uniform(.5, .8) if base(S.inst.get("arp")) in ("pluck", "synth_lead", "square_lead", "chip_lead", "synth_pad", "analog_pad") else 1.0
    out = []
    for n in ns:
        b = int((n[0] + .02) / T)
        k = round((n[0] - b * T) / T * per) % per
        if k not in rest or k == fill and b % 4 == 3:
            out.append((n[0], n[1], n[2] * short, n[3]) + tuple(n[4:]))
    S.notes["arp"] = out
    return len(ns) - len(out)


def _place(S, t):
    """Where in its kind of section a moment lies: every hook gets the same dice."""
    b = int((t + .06) / S.bar_s)
    n, b0 = next(((n, b0) for n, b0, nb in S.sections if b0 <= b < b0 + nb), ("", 0))
    return f"{n if not n.startswith('hook') else 'hook'}:{round((t - b0 * S.bar_s) / S.bar_s * 16)}"


def finish(S, seed):
    """The last touch of the hands, on the finished notes: an arriving chord is rolled from low to high (12 to 22 ms a note), and now and then the note below slips into a chord note."""
    if not (getattr(S, "design", None) or {}).get("keys") or not S.notes.get("chords"):
        return 0
    import composer as C
    x, who, slips = base(S.inst.get("chords")), (S.replay or {}).get("style") or S.genre, 0
    rolls = getattr(S, "key_rolls", None) or []
    if x == "harp" or x in KEYS and rolls:
        out, art = [], dict((getattr(S, "art", None) or {}).get("chords") or {})
        for t, g in sorted(C._chord_groups(S.notes["chords"]).items()):
            r = random.Random(f"{seed}:roll:{_place(S, t)}")
            step = r.uniform(.025, .045) if x == "harp" else r.uniform(.012, .022) if any(abs(t - q) < .07 for q in rolls) else 0
            for j, n in enumerate(sorted(g, key=lambda n: n[1])):
                a = art.get(round(n[0], 3))
                n = (n[0] + j * step, n[1], max(.06, n[2] - j * step), n[3]) + tuple(n[4:]) if step else n
                if a and step:                                                # (what he does with a note goes where the note goes)
                    art.setdefault(round(n[0], 3), a)
                out.append(n)
        S.notes["chords"] = sorted(out, key=lambda n: n[0])
        S.art = dict(getattr(S, "art", None) or {}, chords=art)
    if x in KEYS | ORGANS and SLIPS.get(who):
        add, last, here = [], -9.0, None
        for t, g in sorted(C._chord_groups(S.notes["chords"]).items()):
            b = int((t + .06) / S.bar_s)
            sec = next(((n, b0) for n, b0, nb in S.sections if b0 <= b < b0 + nb), None)
            if sec != here:                                                   # (each hook begins anew, whatever came before it)
                here, last = sec, -9.0
            if not sec or len(g) < 3 or b >= len(S.chords) or t - last < 3.0:
                continue
            r = random.Random(f"{seed}:slip:{_place(S, t)}")
            if r.random() > 2.2 * SLIPS[who]:
                continue
            deg, sc = S.chords[b]
            root = S.tonic + sc[deg % 7]
            up = sorted(g, key=lambda n: n[1])
            n = next((n for n in up if (n[1] - root) % 12 in (3, 4)), None) or next((n for n in up if (n[1] - root) % 12 == 7), None)
            if not n or n[1] < 52:
                continue
            m = n[1] - (1 if x in ORGANS or (n[1] - 2 - S.tonic) % 12 not in {q % 12 for q in sc} else 2)
            lead = r.uniform(.04, .065)
            if m in {q[1] for q in g} or t - lead < 0:
                continue
            add.append((n[0] - lead, m, lead + .008, n[3] * .55))
            last, slips = t, slips + 1
        S.notes["chords"] = sorted(S.notes["chords"] + add, key=lambda n: n[0])
    return slips
