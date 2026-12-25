"""Trap, rage, plugg and the styles inside them (version 41), from research held against our own songs.

The tempos, kick lines, hats and the team's ranges are numbers: they live in tuning.json. Here is only what a single number cannot say:
  speeds       Detroit, Milwaukee and jerk records come in two speeds, not in one range with a middle nobody plays. The usual one comes most often.
  company      four verse bars in ten had the chords alone over drums and bass. A second, quiet part of the beat's own joins them; it never makes a third
               where two already play, one phrase of a long verse may still be bare, and the bar that leads into a hook stays as it is.
  moves        in rage four phrases in ten were the phrase before again. Something small now comes or goes: a soft part, the open hat, everybody but the
               melody for one beat. Nothing gets louder.
  kick runs    Jersey club: three kicks that grow into the next eight bars, at most once in eight counted bars.
  hats         a line that loses or gains one 16th at random limps. Rage and crunk play whole eighths (or whole sixteenths), a Detroit hook one steady line.
  backbeat     a clap alone, a bare snare or both, once a beat (how often is our choice); soft hits beside it never carry the clap. No two within 0.14 s
               outside a turn. Milwaukee's four claps are two strong and two softer ones.
  turns        how a phrase ends is the genre's own: TURNS. The common list (stutters, rim fills, shifted kicks) is not played here.
  glide        a joined pluggnb lead slides over in 19 ms.
Works on the finished notes. composer.py calls play() before the hooks are made equal, so a change in hook 1 is a change in every hook.
Sources: https://www.native-instruments.com/blogs/blog/jersey-club, https://beatstorapon.com/blog/how-to-make-a-jersey-club-beat/, https://tiger-sounds.com/how-to-make-a-detroit-type-beat/,
https://thesoundatlas.org/discover/lowend, https://musicproductionwiki.com/articles/how-to-make-rage-beats"""
import random

GENRES = ("trap", "rage", "plugg")
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
SOFT = ("pad", "double", "arp", "counter")
E = .03
#  (slowest, fastest, how often). dna.bpm in tuning.json holds both together; a range set by hand cuts these down with it
SPEEDS = {"detroit": ((176, 200, .75), (144, 172, .25)), "milwaukee": ((184, 212, .75), (150, 176, .25)), "jerk": ((142, 165, .67), (166, 190, .33))}
#  after how many phrases of four real bars without a newcomer something has to move, and how often everybody stops for a beat
RESTLESS = {"rage": (1, .8), "crunk": (2, .5), "detroit": (2, .4), "milwaukee": (2, .4), "jersey club": (2, .25), "trap": (2, .35), "jerk": (2, .3)}
#  how a phrase may end, and after how many phrases of four counted bars. Jersey club has its kick runs. Which genre gets which is our choice; the kinds are known ones
TURNS = {"trap": (("hat roll", "no kick", "soft snares"), 1), "rage": (("everybody stops", "hat roll", "soft crash"), 2), "plugg": (("everybody stops", "hat roll", "soft crash"), 2),
         "crunk": (("snare roll",), 2), "detroit": (("a missing beat", "a clap less"), 2), "milwaukee": (("a missing beat", "a clap less"), 2), "jersey club": ((), 2)}
STRAIGHT = ("rage", "crunk", "detroit", "milwaukee", "jersey club")           # no lone 16th in their hats
FULL = ("rage", "crunk")                                                      # ... and no hole in them either
CLOSE = .14                                                                   # s: two snares nearer than this are heard as a roll
NO_GHOSTS = ("crunk", "detroit", "milwaukee")
BACKBEAT = {"crunk": ("clap", .75), "milwaukee": ("clap", .75), "plugg": ("clap", .75), "pluggnb": ("clap", .75), "dark plugg": ("clap", .75), "detroit": ("snare", .7)}
GLIDE_MS = {"pluggnb": (19, ("synth_lead",))}
NOT_LEAD = ("glock", "xylo")                                                  # small struck metal and wood: never the studio's own choice for the tune
RUNS = ((36, 40, 44), (36, 42, 45))                                           # 48ths of a bar: a triplet, or two eighths with a push


def mine(genre, variety, plan=None):
    return genre in GENRES and variety >= 41 and not plan


def settle(D, style, seed):
    """The genre's DNA for this one beat: which of the style's speeds it has, no choir of the studio's own (one that is asked for plays), and for some dark plugg beats a
    dirtier 808."""
    r = random.Random(f"{seed or 1}:speed")
    lo, hi = D["bpm"]
    can = [(max(lo, a), min(hi, b), w) for a, b, w in SPEEDS.get(style, ()) if max(lo, a) < min(hi, b)]
    if can:
        D = dict(D, bpm=r.choices([(a, b) for a, b, _ in can], [w for _, _, w in can])[0])
    D = dict(D, not_inst=list(dict.fromkeys(list(D.get("not_inst") or ()) + ["choir", "choir_aah"])))
    if style == "dark plugg" and random.Random(f"{seed or 1}:dirt").random() < .3:
        D = dict(D, bass=dict(D.get("bass") or {}, distort=True))
    return D


def no_lead(weights):
    """What may not lead unless the Mixer or the request asks for it."""
    import composer as C
    return {x for x in NOT_LEAD if C._wnum((weights or {}).get(x, 1)) <= 1}


def groove(G, style, genre, feel=None):
    """This beat's groove in the family's hand: whole hat lines, rolls only at the end of a phrase, and no fill from the common list (turns() writes them)."""
    import grooves as GV
    F, me = feel or {}, style or genre
    G = dict(G, fill="none")
    if me in FULL or genre == "trap" and not style and G["way"] == "sixteenths":
        G["hats"] = GV.WAYS[G["way"]]
        if G["way"] == "sixteenths":
            G["acc"] = "level"                                                # (else the soft ones behind the loud ones are taken for echoes)
    if F.get("hat_rolls") != "on" and F.get("drums") != "wild":
        if me == "rage":
            G["rolls"] = [[3, 42 if at >= 36 else 36, 2] for _, at, _r in G["rolls"][:1]]
        elif me == "crunk":
            G["rolls"] = []
    return G


def snares(sn, style, genre, main, bpm):
    """This beat's own snare hits without those that make a roll with the backbeat or with each other. main: the backbeat of both bars, in 48ths."""
    if (style or genre) in NO_GHOSTS:
        return {"name": "plain", "adds": {}}
    near, adds = CLOSE / (240.0 / bpm) * 48, {}
    for b, hits in (sn.get("adds") or {}).items():
        keep = []
        for s, v in hits:
            if all(abs(s - m) > near for m in main[b % 2]) and all(abs(s - x) > near for x, _ in keep):
                keep.append((s, v))
        if keep:
            adds[b] = keep
    return dict(sn, adds=adds, **({} if adds else {"name": "plain"}))


# ---------------------------------------------------------------- who plays where
def _in(ns, t0, t1):
    return [n for n in ns or [] if t0 - E <= n[0] < t1 - E]


def _rings(S, p, t0, t1):
    return any(n[0] < t1 - .05 and n[0] + n[2] > t0 + .05 for n in S.notes.get(p) or [])


def _cut(S, p, t0, t1):
    """The part rests from t0 to t1; what rings into it lets go."""
    S.notes[p] = [(n[0], n[1], max(.08, t0 - n[0]), n[3]) + tuple(n[4:]) if n[0] < t0 - E and n[0] + n[2] > t0 + .05 else n
                  for n in S.notes.get(p) or [] if not t0 - E <= n[0] < t1 - E]


def _phrase(S, b0, b1):
    """Everybody heard in these bars, the drums by name."""
    t0, t1 = b0 * S.bar_s, b1 * S.bar_s
    return frozenset([p for p in MEL + ("bass",) if _rings(S, p, t0, t1)] + ["d:" + p for t, p, _ in S.drums if t0 - E <= t < t1 - E])


# ---------------------------------------------------------------- a second part in the verses
def _bed(S, p, a, b, vel):
    """Part p holds the chords from bar a to bar b: its own notes from elsewhere in the beat where it has them, else the upper notes of the chord player."""
    import instrument_book as IB
    T, out = S.bar_s, []
    has, chord = {}, {}
    for i in range(min(S.n_bars, len(S.chords))):
        k = str(S.chords[i])
        for d, q in ((has, p), (chord, "chords")):
            g = _in(S.notes.get(q), i * T, (i + 1) * T) if k not in d else None
            if g:
                d[k] = (i, g)
    e = IB.entry(S.inst.get(p)) or {}
    lo, hi = e.get("lo", 48), e.get("hi", 84)
    free = a
    for i in range(a, b):
        k = str(S.chords[i])
        if i < free and k == str(S.chords[i - 1]):
            continue
        end = next((j for j in range(i + 1, b) if str(S.chords[j]) != k), b)
        if k in has:
            src, g = has[k]
            new = [(n[0] + (i - src) * T, n[1], min(n[2], end * T - n[0] - (i - src) * T), min(n[3], vel)) + tuple(n[4:]) for n in g]
            new = [n for n in new if n[2] > .05]
        elif k in chord:
            ps = sorted({n[1] for n in chord[k][1]})[-3:]
            up = min((12 * o for o in range(-2, 4)), key=lambda x: (sum(not lo <= q + x <= hi for q in ps), abs(x)))
            new = [(i * T + .01, q + up, (end - i) * T * .97, vel) for q in ps if lo <= q + up <= hi]
        else:
            new = []
        out += new
        if new:
            free = i + max(1, int(max(n[0] + n[2] for n in new) / T - i + .1))
    return out


def _beds(S, r, named):
    d = S.design or {}
    his = {S.inst.get("chords"), S.inst.get("lead")}
    can = [p for p in ("pad", "double", "arp") if S.inst.get(p) and S.inst[p] not in his and p != d.get("hook_sound")
           and (p != "arp" or S.notes.get("arp")) and not (p == "arp" and d.get("figure"))]
    r.shuffle(can)
    return can


def company(S, seed, named=()):
    """-> how many verse phrases got a second part."""
    r = random.Random(f"{seed or 1}:company")
    T, pf, n_ = S.bar_s, max(1, int(round(S.bpm / S.felt))), 0
    beds = _beds(S, r, named)
    if not beds:
        return 0
    thin, top = lambda b: len(_heard(S, b, b + 1)) < 2, _most(S)
    for j, sec in enumerate([x for x in S.sections if x[0].startswith("verse")]):
        name, b0, nb = sec
        i_ = S.sections.index((name, b0, nb))
        hook = i_ + 1 < len(S.sections) and S.sections[i_ + 1][0].startswith("hook")
        end = b0 + nb - (pf if hook and nb > 2 * pf else 0)
        blocks = [(a, min(end, a + 2 * pf)) for a in range(b0, end, 2 * pf)]
        bare = [x for x in blocks if sum(thin(b) for b in range(*x)) * 4 >= x[1] - x[0]]
        if len(blocks) >= 5 and len(bare) > 1 and r.random() < .7:            # one phrase with the chords alone: that is a verse breathing
            bare.remove(r.choice(bare[1:]))
        bed = beds[j % len(beds)]
        for a, b in bare:
            on = _heard(S, *_window(S, sec, a))
            can = [p for p in [bed] + beds if not _rings(S, p, a * T, b * T) and len(on | {p}) <= top]
            if not can:
                if "lead" not in on or len(on) > top:
                    continue
                can = [bed] if not _rings(S, bed, a * T, b * T) else beds[:1]  # (the melody answers in these bars and rests in the others: company there is no fourth part)
            p = next((x for x in can if x in on), can[0])                     # (the one these bars know already)
            if _rings(S, p, a * T, b * T):
                continue
            new = _bed(S, p, a, b, .3)
            if new:
                S.notes[p] = sorted((S.notes.get(p) or []) + new, key=lambda n: n[0])
                n_ += 1
    return n_


def _window(S, sec, a):
    """The eight real bars of the section that bar a falls in."""
    _, b0, nb = sec
    w = b0 + (a - b0) // 8 * 8
    return w, min(b0 + nb, w + 8)


def _heard(S, a, b):
    return {p for p in MEL if _rings(S, p, a * S.bar_s, b * S.bar_s)}


def _most(S):
    """How many parts eight bars of a verse may have: never more than the hook, never more than three."""
    h = next((x for x in S.sections if x[0].startswith("hook")), None)
    if not h:
        return 3
    n = [len(_heard(S, a, min(h[1] + h[2], a + 8))) for a in range(h[1], h[1] + h[2], 8)]
    return max(2, min(3, int(sum(n) / len(n) + .3)))


def fuller(S, seed, named=()):
    """A hook has one part more than its verses: another soft part joins it, quieter than the rest - more to hear, not louder."""
    n = {k: [len(_heard(S, a, min(b0 + nb, a + 8))) for x, b0, nb in S.sections if x.startswith(k) for a in range(b0, b0 + nb, 8)] for k in ("verse", "hook")}
    if not n["hook"] or not n["verse"] or sum(n["hook"]) / len(n["hook"]) >= sum(n["verse"]) / len(n["verse"]) + .5:
        return None
    hooks = [x for x in S.sections if x[0].startswith("hook")]
    on = _heard(S, hooks[0][1], hooks[0][1] + hooks[0][2])
    for p in _beds(S, random.Random(f"{seed or 1}:fuller"), named):
        if p not in on:
            for _, b0, nb in hooks:
                S.notes[p] = sorted((S.notes.get(p) or []) + _bed(S, p, b0, b0 + nb, .26), key=lambda n: n[0])
            return p
    return None


# ---------------------------------------------------------------- something small comes or goes
def _open(S, a, b, r):
    """The hat opens softly at the end of every second bar."""
    T, at = S.bar_s, r.choice((42, 42, 30))
    H = [t for t, p, _ in S.drums if p in ("hat", "ohat") and a * T - E <= t < b * T - E]
    new = [((i + at / 48) * T, "ohat", .3) for i in range(a + 1, b, 2) if any(i * T <= t < (i + 1) * T for t in H)]
    if not new:
        return False
    S.drums = sorted([n for n in S.drums if not (n[1] == "hat" and any(abs(n[0] - x[0]) < .04 for x in new))] + new, key=lambda n: n[0])
    return True


def _stop(S, b):
    """Everybody but the melody lets go for the last beat of bar b."""
    t0, t1 = (b + .75) * S.bar_s, (b + 1) * S.bar_s
    lead = "lead" if _rings(S, "lead", t0, t1) else None
    S.drums = [n for n in S.drums if not t0 - E <= n[0] < t1 - E]
    for p in MEL + ("bass",):
        if p != lead:
            _cut(S, p, t0, t1)


def _carries(S, sec, b, frm):
    """Enough kicks are left when bar b loses its own from there on: the kick carries the verse, a line of few kicks keeps them."""
    T, (_, b0, nb) = S.bar_s, sec
    K = [t for t, p, _ in S.drums if p == "kick" and b0 * T - E <= t < (b0 + nb) * T - E]
    return len([t for t in K if not (b + frm) * T - E <= t < (b + 1) * T - E]) >= 1.8 * nb


def moves(S, seed, style="", last=(), named=(), drums=True):
    r = random.Random(f"{seed or 1}:moves41")
    wait, stop = RESTLESS.get(style or S.genre, (2, .2))
    T, said = S.bar_s, []
    old = [((x or {}).get("family") or {}).get("moves") or [] for x in list(last or ())[:2]]
    own = (S.design or {}).get("hook_sound")
    keep = {p for p in SOFT if str(S.inst.get(p) or "").rstrip("7") in named}
    beds = [p for p in _beds(S, r, named) if p != "arp"]
    hook1 = next((x for x in S.sections if x[0].startswith("hook")), None)
    for sec in S.sections:
        name, b0, nb = sec
        hook = name.startswith("hook")
        if not (name.startswith("verse") or sec == hook1):
            continue
        still = 0
        for a in range(b0 + 4, b0 + nb - 3, 4):
            here = _phrase(S, a, a + 4)
            still = still + 1 if here == _phrase(S, a - 4, a) else 0
            if still < wait or still == 1 and wait == 1 and r.random() < .4:  # (rage may say a phrase twice, never three times)
                continue
            on = [p for p in MEL if p in here]
            can = []
            out = [p for p in SOFT if p in on and p not in keep and not (hook and p == own)
                   and (hook or sum(len(_heard(S, b, b + 1) - {p}) < 2 for b in range(a, a + 4)) < 2)]   # (never a verse with the chords alone again)
            if out and len(on) >= (4 if hook else 3):
                can.append("a part steps out")
            if not hook and (a - b0) % 8 == 0 and [p for p in out if p in beds] and [p for p in beds if p not in on]:   # (for eight bars, so they never pile up)
                can.append("two parts change places")
            if drums and "d:hat" in here:
                can.append("the open hat rests" if "d:ohat" in here else "the hat opens")
            fresh = [w for w in can if w not in said[-1:] and not all(w in o for o in old)] or can
            if not fresh:
                continue
            way = r.choice(fresh)
            t0, t1 = a * T, (a + 4) * T
            if way == "a part steps out":
                _cut(S, r.choice(out), t0, t1)
            elif way == "two parts change places":
                p, q, e = r.choice([p for p in out if p in beds]), r.choice([p for p in beds if p not in on]), min(a + 8, b0 + nb)
                new = [n for n in _bed(S, q, a, e, .3) if not _rings(S, q, n[0], n[0] + n[2])]
                if not new:
                    continue
                _cut(S, p, t0, e * T)
                S.notes[q] = sorted((S.notes.get(q) or []) + new, key=lambda n: n[0])
            elif way == "the open hat rests":
                S.drums = [n for n in S.drums if not (n[1] == "ohat" and t0 - E <= n[0] < t1 - E)]
            elif not _open(S, a, a + 4, r):
                continue
            said.append(way)
            still = 0
        if drums and nb >= 16 and r.random() < stop:                          # in the middle of the section, never where a hook is led in
            b = b0 + 8 * r.randint(1, nb // 8 - 1) - 1
            if _carries(S, sec, b, .75):
                _stop(S, b)
                said.append("everybody stops for a beat")
    return said


def lighter(S, named=()):
    """Eight bars of a verse with more going on than the hook: the soft part heard least there leaves. -> how many left"""
    top, n_ = _most(S), 0
    for sec in S.sections:
        if sec[0].startswith("verse"):
            for w in range(sec[1], sec[1] + sec[2], 8):
                a, b = _window(S, sec, w)
                here = lambda p: sum(_rings(S, p, i * S.bar_s, (i + 1) * S.bar_s) for i in range(a, b))
                while len(_heard(S, a, b)) > top:
                    can = [p for p in SOFT if here(p) and str(S.inst.get(p) or "").rstrip("7") not in named]
                    if not can:
                        break
                    _cut(S, min(can, key=here), a * S.bar_s, b * S.bar_s)
                    n_ += 1
    return n_


def kick_runs(S, seed):
    """Three kicks, soft to louder, over the last beat before a new eight bars."""
    r = random.Random(f"{seed or 1}:kick-runs")
    T, n_, run = S.bar_s, 0, r.choice(RUNS)
    hook1 = next((x for x in S.sections if x[0].startswith("hook")), None)
    for sec in S.sections:
        name, b0, nb = sec
        if not (sec == hook1 or name.startswith("verse")) or nb < 16 or r.random() > .8:
            continue
        b = b0 + (7 if nb < 24 else 15)
        t0, t1 = (b + .75) * T, (b + 1) * T
        if sum(t0 - T - E <= t < t0 - E for t, p, _ in S.drums if p == "kick") < 2:
            continue                                                          # the kick rests here
        S.drums = sorted([n for n in S.drums if not (t0 - .06 <= n[0] < t1 - E and n[1] in ("kick", "hat", "ohat"))]
                         + [((b + s / 48) * T, "kick", v) for s, v in zip(run, (.5, .64, .78))], key=lambda n: n[0])
        n_ += 1
    return n_


# ---------------------------------------------------------------- the drums in the genre's own hand
def _bar(S, b, *parts):
    """The bar's hits of these parts: [(place in 48ths, hit)]"""
    T = S.bar_s
    return [((n[0] - b * T) / T * 48, n) for n in S.drums if n[1] in parts and b * T - E <= n[0] < (b + 1) * T - E]


def _snare_places(S):
    d = (getattr(S, "dna", None) or {}).get("snare") or {}
    return [tuple(d.get(k) or (12, 36)) for k in ("bar1", "bar2")]


def _backbeat(S, t, main):
    """Is a snare at t one of the genre's own?"""
    x = t / S.bar_s
    b = int(x + .02)
    return any(abs((x - b) * 48 - m) < 1.4 for m in main[b % 2])


def backbeat(S, seed, style=""):
    """What the backbeat is played on in this beat. The render reads it; the notes say snare either way."""
    kind, often = BACKBEAT.get(style or S.genre, ("both", 1))
    return {"kind": kind if random.Random(f"{seed or 1}:backbeat").random() < often else "both", "main": [list(m) for m in _snare_places(S)]}


def is_main(S, t, v, how):
    return v >= .6 and _backbeat(S, t, how["main"])


def match(ref, x, weigh):
    """How much louder x must be played to be as loud as ref, 4 dB at most: a clap alone lay 2 dB under clap and snare together, a bare snare 2 dB over."""
    e = [float((weigh(y) ** 2).sum()) for y in (ref, x)]
    return min(1.58, max(.63, (e[0] / e[1]) ** .5)) if min(e) > 0 else 1.0


def lone_snares(S):
    """Two snares that near are a roll: the one beside the backbeat goes, of two soft ones the softer. -> how many went"""
    main, n_ = _snare_places(S), 0
    out = []
    for n in sorted(S.drums):
        if n[1] in ("snare", "clap"):
            j = next((i for i in range(len(out) - 1, -1, -1) if out[i][1] in ("snare", "clap")), None)
            if j is not None and .03 < n[0] - out[j][0] < CLOSE:
                n_ += 1
                a = (_backbeat(S, out[j][0], main), out[j][2])
                if (_backbeat(S, n[0], main), n[2]) <= a:
                    continue
                out.pop(j)
        out.append(n)
    S.drums = out
    return n_


def claps(S, seed):
    """Milwaukee: a clap on every beat, strong on two and four, softer on one and three. Four equal ones are a machine gun."""
    r = random.Random(f"{seed or 1}:claps")
    soft = r.uniform(.67, .78)
    def v(n):
        q = round((n[0] / S.bar_s % 1) * 4) % 4
        return (n[0], n[1], round((soft if q % 2 == 0 else .95) + r.uniform(-.02, .02), 3))
    S.drums = [v(n) if n[1] in ("snare", "clap") and abs((n[0] / S.bar_s * 4 + .5) % 1 - .5) < .12 else n for n in S.drums]


def steady_hats(S, style=""):
    """The time hand without a limp: no 16th alone between eighths, and where the genre's line is whole, no hole in it. Rolls, rests and the open hat stay."""
    me = style or S.genre
    way = ((S.design or {}).get("groove") or {}).get("way")
    whole16 = way == "sixteenths" and (me == "rage" or S.genre == "trap" and not style)
    if me not in STRAIGHT and not whole16:
        return
    T = S.bar_s
    for name, b0, nb in S.sections:
        hook = name.startswith("hook")
        for b in range(b0, b0 + nb):
            H = _bar(S, b, "hat", "ohat")
            q = sorted(x for x, _ in H)
            if len(q) < 3:
                continue
            fast = [x for x, y in zip(q, q[1:]) if y - x < 2.6]
            roll = (fast[0] - .5, fast[-1] + 3.5) if fast else (99, 99)
            free = lambda x: not roll[0] <= x <= roll[1]
            at = lambda x: any(abs(x - y) < 1 for y in q)
            odd = [(x, n) for x, n in H if n[1] == "hat" and free(x) and abs(x % 6 - 3) < 1.2]
            if whole16 and hook and len(odd) >= 4:                            # sixteenths, all of them
                step, places = 3, range(0, 48, 3)
            else:
                bad = {id(n) for _, n in odd}
                S.drums = [n for n in S.drums if id(n) not in bad]
                q = [x for x in q if not any(abs(x - y) < .01 for y, _ in odd)]
                step, places = 6, range(0, 48, 6)
            line = me in FULL and len(q) >= 5 or whole16 and len(q) >= 5 or me == "detroit" and hook
            if not line or not q:
                continue
            V = sorted(n[2] for x, n in H if n[1] == "hat" and free(x))
            v = V[len(V) // 2] if V else .3
            first, last, more = min(q), max(q), 6.5 if me == "detroit" else 0
            busy = [x for x, _ in _bar(S, b, "crash", "ohat")]
            off = [n[0] - (b * T + round(x / 6) * T / 8) for x, n in H if abs(x - round(x / 6) * 6) < .6]
            late = sorted(off)[len(off) // 2] if off else 0.0
            add = [(max(0.0, b * T + x * T / 48 + late), "hat", round(v * (1.06 if x % 12 == 0 else .88 if x % 6 == 0 else .62), 3)) for x in places
                   if free(x) and first - more < x < last + more and not at(x) and not any(abs(x - y) < 1.5 for y in busy)]
            S.drums = sorted(S.drums + add, key=lambda n: n[0])


def turns(S, seed, style="", feel=None):
    """The last bar of a phrase, turned the way the genre turns it. -> which ways, in order"""
    F, r = feel or {}, random.Random(f"{seed or 1}:turns41")
    ways, every = TURNS.get(style or S.genre) or TURNS[S.genre]
    ways = [w for w in ways if not (w == "hat roll" and F.get("hat_rolls") == "off")
            and not (w == "soft crash" and ((S.design or {}).get("groove") or {}).get("crash") == "none")]
    if not ways:
        return []
    r.shuffle(ways)
    T, pf, said, i = S.bar_s, max(1, int(round(S.bpm / S.felt))), [], 0
    hook1 = next((x for x in S.sections if x[0].startswith("hook")), None)
    main = _snare_places(S)
    if F.get("drums") == "wild":
        every = 1
    for j, sec in enumerate(S.sections):
        name, b0, nb = sec
        if not (name.startswith("verse") or sec == hook1):
            continue
        n_ph = nb // (4 * pf)
        into_hook = j + 1 < len(S.sections) and S.sections[j + 1][0].startswith("hook")
        for k in range(1, n_ph + 1):
            end = k == n_ph
            if end and into_hook or not end and (k % every or every == 1 and r.random() < .3):   # (the way into a hook is written already)
                continue
            b = b0 + 4 * pf * k - 1
            tail = [n for x, n in _bar(S, b, "kick", "hat", "ohat", "snare", "clap") if x > 35]
            if not tail:                                                      # somebody stopped here already
                continue
            for way in ways[i % len(ways):] + ways[:i % len(ways)]:
                if _turn(S, sec, b, way, main, r):
                    said.append(way)
                    i = ways.index(way) + 1
                    break
    return said


def _turn(S, sec, b, way, main, r):
    T = S.bar_s
    at = lambda x: (b + x / 48) * T
    def cut(x0, *parts):
        S.drums = [n for n in S.drums if not (n[1] in parts and at(x0) - E <= n[0] < at(48) - E)]
    def add(*hits):
        S.drums = sorted(S.drums + [(at(x), p, round(v, 3)) for x, p, v in hits], key=lambda n: n[0])
    if way == "everybody stops":
        if not _carries(S, sec, b, .75):
            return False
        _stop(S, b)
    elif way == "hat roll":
        if len(_bar(S, b, "hat", "ohat")) < 3:
            return False
        x0, step = r.choice(((36, 3), (36, 2), (42, 2)))
        n = (48 - x0) // step
        cut(x0, "hat", "ohat")
        add(*[(x0 + i * step, "hat", (.3 + .16 * i / max(1, n - 1)) * (1 if i % 2 == 0 else .85)) for i in range(n)])
    elif way in ("no kick", "a missing beat"):
        frm = .5 if way == "no kick" else .75
        K = [n[0] for x, n in _bar(S, b, "kick") if x > frm * 48 - 1]
        if not K or not _carries(S, sec, b, frm):
            return False
        cut(frm * 48, "kick", *(("hat", "ohat") if way == "a missing beat" else ()))
        S.notes["bass"] = [n for n in S.notes.get("bass") or [] if not any(abs(n[0] - t) < .05 for t in K)]
    elif way == "soft snares":
        if any(x > 36 for x, _ in _bar(S, b, "snare", "clap")):
            return False
        add((42, "snare", .24), (45, "snare", .33))
    elif way == "snare roll":
        cut(35, "hat", "ohat", "snare", "clap", "rim", "perc")
        add(*[(x, "snare", v) for x, v in ((36, .42), (39, .46), (42, .52), (45, .58))])
    elif way == "a clap less":
        m = max(main[b % 2])
        if not any(abs(x - m) < 1.5 for x, _ in _bar(S, b, "snare", "clap")):
            return False
        S.drums = [n for n in S.drums if not (n[1] in ("snare", "clap") and abs(n[0] - at(m)) < .04)]
    elif way == "soft crash":
        if b + 1 >= S.n_bars or any(abs(n[0] - at(48)) < .1 for n in S.drums if n[1] == "crash"):
            return False
        add((48, "crash", .3))
    return True


def even_bass(S):
    """The 808 of a hook carries hardly more than a verse's (0.3 dB as written; some more comes with the notes that ring longer): where its notes ring longer they are played softer, and the verse's a little firmer.
    (Detroit and Milwaukee hooks lay 2 to 2.6 dB over their verses, all of it bass: no level of the melody could make up for it.) -> dB taken"""
    import math
    B = S.notes.get("bass") or []
    def power(kind):
        X = [(b0 * S.bar_s, (b0 + nb) * S.bar_s) for n, b0, nb in S.sections if n.startswith(kind)]
        return sum(n[3] ** 2 * min(n[2], 1.2) for n in B if any(a - E <= n[0] < b - E for a, b in X)) / max(1e-9, sum(b - a for a, b in X))
    v, h = power("verse"), power("hook")
    over = 10 * math.log10(h / v) - .3 if v > 0 and h > 0 else 0
    if over <= 0:
        return 0.0
    over = min(over, 5.0)
    k = {"hook": 10 ** (-.6 * over / 20), "vers": 10 ** (.4 * over / 20)}
    where = [(b0 * S.bar_s - E, (b0 + nb) * S.bar_s - E, k[n[:4]]) for n, b0, nb in S.sections if n[:4] in k]
    S.notes["bass"] = [(n[0], n[1], n[2], min(1.0, n[3] * next((f for a, b, f in where if a <= n[0] < b), 1.0))) + tuple(n[4:]) for n in B]
    return round(over, 1)


def hook_level(S, drums, bass, melody, weigh, sr, most):
    """A hook whose drums and bass alone lie more than `most` dB over the verses: the whole mix steps back there, the balance stays. -> a gain for every sample, or None
    (the melody's own level can't do it: it would have to vanish)."""
    import numpy as np
    n = min(len(drums), len(bass), len(melody))
    x = weigh((drums[:n] + bass[:n] + melody[:n]).mean(1)) ** 2
    spans = {k: [(int(b0 * S.bar_s * sr), min(n, int((b0 + nb) * S.bar_s * sr))) for name, b0, nb in S.sections if name.startswith(k) and int(b0 * S.bar_s * sr) < n] for k in ("hook", "verse")}   # (a beat may be made in part)
    if not all(spans.values()):
        return None
    loud = {k: 10 * np.log10(np.concatenate([x[a:b] for a, b in v]).mean() + 1e-12) for k, v in spans.items()}
    over = min(3.0, loud["hook"] - loud["verse"] - most)
    if over < .03:
        return None
    g, r = np.ones(max(len(drums), len(bass), len(melody)), np.float32), int(.06 * sr)
    for a, b in spans["hook"]:
        g[a:b] = 10 ** (-over / 20)
        a0, b1 = max(0, a - r), min(len(g), b + r)
        g[a0:a] = np.linspace(1, 10 ** (-over / 20), a - a0)
        g[b:b1] = np.linspace(10 ** (-over / 20), 1, b1 - b)
    return g


def glide(S, style=""):
    """Joined notes of the lead slide over; a new phrase starts clean. -> how many"""
    ms, who = GLIDE_MS.get(style, (0, ()))
    if S.inst.get("lead") not in who:
        return 0
    at = {}
    for n in S.notes.get("lead") or []:                                       # (a tune in octaves moves as one)
        at.setdefault(round(n[0], 3), []).append(n)
    ns = [max(at[k], key=lambda n: n[1]) for k in sorted(at)]
    art = dict((getattr(S, "art", None) or {}).get("lead") or {})
    n_, starts = 0, [x[1] * S.bar_s - E for x in S.sections]
    later = [(b0 * S.bar_s - E, (b0 + nb) * S.bar_s - E) for n, b0, nb in S.sections if n.startswith("hook")][1:]   # (they take hook 1's notes and touch)
    for a, b in zip(ns, ns[1:]):
        if any(x <= b[0] < y for x, y in later):
            continue
        if any(a[0] < t <= b[0] for t in starts):                             # (a section starts clean: every hook is hook 1)
            continue
        if a[0] + a[2] >= b[0] - .02 and b[0] - a[0] > .03 and 0 < abs(a[1] - b[1]) <= 12:
            k = round(b[0], 3)
            art[k] = dict(art.get(k) or {}, glide=(a[1] - b[1], ms))
            n_ += 1
    S.art = dict(getattr(S, "art", None) or {}, lead=art)
    return n_


def play(S, seed, style="", last=(), feel=None, named=()):
    """-> what was done, in words."""
    F = feel or {}
    drums = F.get("drums") != "strict" and F.get("drum_variety") != "same"
    named = {str(x).rstrip("7") for x in named or ()}
    n = company(S, seed, named)
    said = moves(S, seed, style, last, named, drums)
    lighter(S, named)
    more = fuller(S, seed, named)
    lone_snares(S)
    steady_hats(S, style)
    ends = turns(S, seed, style, F) if drums else []
    runs = kick_runs(S, seed) if drums and style == "jersey club" else 0
    if style == "milwaukee":
        claps(S, seed)
    S.design["backbeat"] = backbeat(S, seed, style)
    glide(S, style)
    even_bass(S)
    import grooves as GV
    GV.hands(S)
    S.design["family"] = {"company": n, "moves": said, "runs": runs, "hook": more, "turns": ends}
    out = (["a second soft part keeps the chords company in the verses"] if n else []) + list(dict.fromkeys(said)) + (["the kick runs into the next eight bars"] if runs else [])
    out += ["phrases end with: " + ", ".join(dict.fromkeys(ends))] if ends else []
    return "small changes: " + "; ".join(out) if out else ""