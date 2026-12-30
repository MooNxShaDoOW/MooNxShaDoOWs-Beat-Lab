"""Ways of eight genres that are their own (version 49), from research (RESEARCH_V49.md): each comes in a share of the beats only, as often as the sources support.

  drift phonk     the cowbell is the tune, without rest in the hooks; in some beats parts of the song have no chords
  detroit         some beats have no hook: long verses, a short intro
  trap, hip hop   some beats start with the hook
  r&b, neo soul   some loops have one chord from outside the key; the bass and the tune go with it
  deep house      in some beats one minor seventh or ninth shape is moved along whole
  uk drill        rarely one short tense note, a half step from where it goes
  trap soul, uk drill   which of their chord sounds come more often (BED)
  phonk, drift phonk    the whole mix goes through a worn tape, its deep bass doesn't (tape())
  r&b, drill      a short bright snare or clap, not an old loop's (recordings()); in some beats the backbeat is a clap alone (clapped())
  all of these    the hook's tune is written for the lines the hook really has

What somebody set or asked for always wins. Never in a remix or a beat like a song. Read only by beats of version 49 and later.

who()     which of these a beat is, or None                 draw()      one dice for all drafts of a beat
form()    the sections of a hook-first or hookless beat     outside() / planing()   the chords
bare()    takes the chords out of a part of the song        tense()     the UK drill note
plan_of() what was meant, for every judge                   review()    the producer's checks of it"""
import json
import math
import random
import re

FROM = 49
WHO = {("phonk", "drift phonk"): "drift phonk", ("trap", "detroit"): "detroit", ("trap", ""): "trap", ("hip hop", ""): "hip hop", ("r&b", ""): "r&b", ("r&b", "neo soul"): "neo soul",
       ("pop", "deep house"): "deep house", ("drill", "uk drill"): "uk drill"}
# how many beats of each
RIFF_NOTES = (5, 7)                                                           # in a counted bar (version 61): six real songs strike 0.9 to 1.7 times a beat, every sixth time right after the last one
COWBELL = .92                                                                 # most: every guide calls it the tune of the genre
BARE = .4                                                                     # some: guides move a beat along by taking layers out of one loop
NO_HOOK = .25                                                                 # some: well described for Detroit, never counted
HOOK_FIRST = .4                                                               # some: 73 to 86 % of hip hop's 2017 top tens went from the intro into the chorus - charts, not all rap
OUTSIDE = {"neo soul": .35, "r&b": .3}
SHAPE = .5
TENSE = .15                                                                   # rare: the sources agree on the tension, not on how often
USUAL = 210.0
MOST = 300.0                                                                  # past this a beat has no hooks
MEL = ("chords", "lead", "counter", "arp", "double", "pad")
SHAPES = {"no hook": "no hook, long verses with a short break between them", "hook first": "the hook comes first, right after a short intro, then the verses"}

FIRST = re.compile(r"(?i)\b(?:(?:start|open|begin)(?:s|ing)?\s+(?:it\s+)?(?:with|on)\s+(?:the\s+|a\s+)?(?:hook|chorus)|(?:hook|chorus)[\s-]+(?:first|at\s+the\s+start))\b")
HOOKS = re.compile(r"(?i)\b(?:hooks?|chorus(?:es)?)\b")
NOT_FIRST = re.compile(r"(?i)\b(?:verse[\s-]+first|(?:long|slow)\s+(?:intro|build)|(?:start|open|begin)(?:s|ing)?\s+with\s+(?:the\s+|a\s+)?verse)\b")


def who(variety, genre, style="", plan=None, follow=None):
    if (variety or 1) < FROM or plan or follow:
        return None
    return WHO.get((genre, style or ""))


def mine(S):
    R = getattr(S, "replay", None) or {}
    return None if getattr(S, "remix", False) else who(R.get("variety"), getattr(S, "genre", ""), R.get("style"), None, R.get("follow"))


def key_of(seed, recent):
    """Every draft of one beat draws the same: what a beat is gets decided once, not by which way the drafts' judge likes."""
    return json.dumps(list(recent)[:2], sort_keys=True, default=str) if recent else str(seed or 1)


def draw(key, me, what, share):
    return random.Random(f"{key}:{me}:{what}").random() < share


# ---------------------------------------------------------------- the form
def _named(secs):
    out, n = [], {}
    for k, b in secs:
        if b:
            n[k] = n.get(k, 0) + 1
            out.append((k if k in ("intro", "outro", "bridge") else f"{k}{n[k]}", b))
    return out


def _near(cands, want, fb, r, asked=False):
    """One of the forms that come closest to the length. None: nothing comes near it."""
    room = max(22.0, .1 * want) if asked else max(10.0, .08 * want)           # (somebody asked for this form: a few seconds more are fine)
    ok = [(abs(sum(b for _, b in c) * fb - want), i) for i, c in enumerate(cands)]
    ok = [x for x in ok if x[0] <= room]
    if not ok:
        return None
    least = min(ok)[0]
    return cands[r.choice([i for d, i in ok if d <= least + 5.0])]


def _hookless(want, fb, r):
    secs = lambda i, vs, br, o: [("intro", i)] + [x for j, v in enumerate(vs) for x in ([("bridge", br)] if j else []) + [("verse", v)]] + [("outro", o)]
    size = [v for v in (16, 20, 24, 28, 32) if v * fb <= 84.0]
    ends = [x for x in (2, 4) if x * fb <= 14.0] or [2]
    out = [secs(i, vs, br, o) for i in ends for o in ends for br in ends
           for vs in [(a, b) for a in size for b in size if b <= a] + [(a, b, c) for a in size for b in size for c in size if a >= b >= c and a - c <= 8]]
    return _near(out, want, fb, r)


def _first(want, fb, r, hooks, asked=False):
    ends = [x for x in (2, 4) if x * fb <= 15.0] or [2]
    out = []
    for h in (8, 12):
        if h * fb > 36.0:
            continue
        for v in (8, 12, 16, 20) if want < 170 else (12, 16, 20):
            if v * fb > 62.0:
                continue
            for w in (8, 12, 16, 20) if want < 170 else (12, 16, 20):
                if w > v or (h + w) * fb < 40.0:
                    continue
                for i in ends:
                    for o in ends:
                        for br in (0, 2, 4):
                            a = [("intro", i), ("hook", h), ("verse", v), ("hook", h), ("verse", w)]
                            out.append(a + ([("bridge", br), ("hook", h)] if hooks == 3 else [("bridge", br), ("verse", w)] if br else []) + [("outro", o)])
                            if hooks == 3 and want > 230 or want > 270:       # a long one: another verse, or a third hook after all
                                out.append(a + [("bridge", br), ("hook", h), ("verse", w), ("outro", o)])
    return _near(out, want, fb, r, asked)


def form(me, key, seed, words, duration, verse_bars, rules, fb, hooks=2, character=""):
    """-> (name, [(section, counted bars)]) of a form of its own, or None: the usual one. verse_bars 0 is the request "hook first"."""
    if me not in ("detroit", "trap", "hip hop"):
        return None
    R, text = rules or {}, str(words or "")
    ask = verse_bars == 0 or bool(FIRST.search(text)) and not re.search(r"(?i)\b(?:not|don'?t|never)\s+(?:start|open|begin)", text)
    if verse_bars or R.get("verse_bars") or any(R.get(k) is not None for k in ("intro", "outro", "bridge")):
        return None                                                           # what somebody set wins
    want = float(R.get("length") or duration or USUAL)
    if want > MOST + .5:
        return None
    r = random.Random(f"{seed or 1}:{me}:form49")
    from character import share
    if me == "detroit":
        if ask or R.get("hooks") is not None or HOOKS.search(text) or not draw(key, me, "form", share(character, "no hook", NO_HOOK)):
            return None
        got = _hookless(want, fb, r)
        return ("no hook", _named(got)) if got else None
    n = R.get("hooks")
    if n not in (None, 2, 3) or not ask and (n is not None or NOT_FIRST.search(text) or not draw(key, me, "form", share(character, "hook first", HOOK_FIRST))):
        return None
    got = _first(want, fb, r, n or hooks, ask)
    return ("hook first", _named(got)) if got else None


# ---------------------------------------------------------------- the chords
MAJ, MIN, MIX, DOR = [0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10], [0, 2, 4, 5, 7, 9, 10], [0, 2, 3, 5, 7, 9, 10]
# (name, its degree, the seven notes while it sounds, which chords may follow, whose place it takes)
#  a V of the next chord: neo soul guides; a chord of the parallel key: r&b guides and the theory of borrowed chords
CHORDS = {
    "major": [("II7", 1, [0, 2, 4, 6, 7, 9, 11], (4,), (1, 3, 5)), ("VI7", 5, [1, 2, 4, 5, 7, 9, 11], (1,), (5, 0, 2)), ("III7", 2, [0, 2, 4, 6, 8, 9, 11], (5,), (2, 0, 4)),
              ("I7", 0, MIX, (3,), (0, 2, 4)), ("iv", 3, MIN, (0, 2), (3, 1, 4)), ("bVII", 6, MIX, (0,), (4,)), ("bVI", 5, MIN, (4, 0), (5, 3))],
    "minor": [("I7", 0, [0, 2, 4, 5, 7, 8, 10], (3,), (0, 6, 2)), ("III7", 2, [0, 1, 3, 5, 7, 8, 10], (5,), (2, 0, 6)), ("IV7", 3, DOR, (6, 0), (3,)),
              ("II7", 1, [0, 2, 4, 6, 7, 9, 10], (4,), (1, 5, 3))],
    "dorian": [("I7", 0, MIX, (3,), (0, 6)), ("VI7", 5, [1, 2, 4, 5, 7, 9, 11], (1,), (5, 0)), ("bVI", 5, MIN, (0, 4, 6), (5, 3, 6)), ("iv", 3, MIN, (0,), (3, 1)),
               ("II7", 1, [0, 2, 4, 6, 7, 9, 10], (4,), (1,))],
}
WHAT = {"iv": "borrowed from the minor key", "bVII": "borrowed from the minor key", "bVI": "borrowed from the minor key", "IV7": "borrowed from the dorian scale"}


def spots(S, chord_len, size):
    """The place in the loop of every bar (compose() counts the same way: every hook starts the loop from the top)."""
    out = []
    for b in range(S.n_bars):
        h = next((b0 for n, b0, nb in S.sections if n.startswith("hook") and b0 <= b < b0 + nb), None)
        out.append(((b - h) if h is not None else b) // chord_len % size)
    return out


def outside(S, me, key, seed, loop, home, chord_len, feel=None):
    """One chord of the loop from outside the key, the same one every time round. Works on S.chords before anything is written over them: everybody reads the same chord."""
    F = feel or {}
    if me not in OUTSIDE or F.get("scale") or F.get("chords") == "simple" or home not in CHORDS or not draw(key, me, "outside", OUTSIDE[me]):
        return None
    import progressions as PG
    names = (loop or "").split()
    degs = PG.degrees(loop) if loop else []
    if len(degs) < 3 or any(PG.raised(loop, home == "minor")):                # (a raised V is that chord already)
        return None
    can = []
    for p in range(1, len(degs)):
        after = degs[(p + 1) % len(degs)]
        if degs[p] == 0 and degs.count(0) == 1:
            continue                                                          # home is said once: it stays
        for c in CHORDS[home]:
            if after in c[3] and degs[p] in c[4] and after != degs[p]:
                can.append((3 if degs[p] == degs[p - 1] or degs[p] == c[1] else 1, p, c))
    if not can:
        return None
    _, p, (name, deg, scale, _, _) = random.Random(f"{seed or 1}:outside").choices(can, weights=[x[0] for x in can])[0]
    bars = [b for b, q in enumerate(spots(S, chord_len, len(degs))) if q == p]
    for b in bars:
        S.chords[b] = (deg, list(scale))
    goes = names[(p + 1) % len(names)]
    return {"chord": name, "place": p + 1, "instead": names[p], "to": goes,
            "say": f"one chord from outside the key: {name} for {names[p]}, {WHAT.get(name) or 'which pulls to the ' + goes}; the bass and the tune go with it"}


def planing(S, me, key, home, feel=None):
    """Deep house: the same minor chord on every root of the loop. Each bar gets the seven notes that belong to it, letter by letter, so the tune keeps its shape."""
    F = feel or {}
    if me != "deep house" or F.get("scale") or F.get("chords") == "simple" or home not in ("minor", "dorian") or len({d % 7 for d, _ in S.chords}) < 2 or not draw(key, me, "shape", SHAPE):
        return False
    for b, (d, sc) in enumerate(S.chords):
        d, new = d % 7, [0] * 7
        for j in range(7):
            new[(d + j) % 7] = sc[d] + DOR[j] - (12 if d + j >= 7 else 0)
        S.chords[b] = (d, new)
    return True


def _in(ns, a, b):
    return [n for n in ns or [] if a - .03 <= n[0] < b - .03]


def off_chord(S, beats=.5):
    """Held notes that don't belong to the seven notes their bar has, in the bars with a chord from outside: [(part, seconds, note)]."""
    d, T, out = S.design or {}, S.bar_s, []
    if not d.get("outside") and not d.get("planing"):
        return out
    import composer as C
    home = {(S.tonic + x) % 12 for x in C.SCALES.get(S.scale_name, MIN)}
    for p in ("chords", "pad", "double", "arp", "lead", "counter", "bass"):
        for n in S.notes.get(p) or []:
            b = int((n[0] + .06) / T)                                         # (a hand or a pickup that comes early belongs to what it opens)
            if b >= len(S.chords) or n[2] < beats * T / 4:
                continue
            ok = {(S.tonic + x) % 12 for x in S.chords[b][1]}
            nx = {(S.tonic + x) % 12 for x in S.chords[min(b + 1, len(S.chords) - 1)][1]}
            if ok != home and n[1] % 12 not in ok and not ((b + 1) * T - n[0] < T / 4 and n[1] % 12 in nx):
                out.append((p, round(n[0], 2), n[1]))
    return out


def fit(S):
    """A line brought over from another place (the intro's words in a verse) or moved away from a rub can miss the chord from outside: it takes the nearest note that belongs."""
    T, n = S.bar_s, 0
    for p, t, _ in off_chord(S, .28):
        if p not in ("lead", "counter"):
            continue
        for i, x in enumerate(S.notes[p]):
            if round(x[0], 2) == t and x[1] == _:
                ok = {(S.tonic + q) % 12 for q in S.chords[min(int((x[0] + .06) / T), len(S.chords) - 1)][1]}
                on = {y[1] % 12 for k in ("chords", "pad") for y in S.notes.get(k) or [] if y[0] <= x[0] + .03 < y[0] + y[2]}
                S.notes[p][i] = (x[0], min((x[1] + d for d in (-1, 1, -2, 2, -3, 3, -4, 4) if (x[1] + d) % 12 in ((ok & on) or ok)), key=lambda z: abs(z - x[1]), default=x[1])) + tuple(x[2:])
                n += 1
    return n


# ---------------------------------------------------------------- drift phonk
def bell(me, key, asked=(), variety=0):
    """Does the cowbell have the tune? None: decided the usual way (another genre, or somebody named an instrument)."""
    return None if me != "drift phonk" or asked else variety >= 61 or draw(key, me, "bell", COWBELL)   # (from 61 always: without it nobody calls it drift phonk)


def riff(S, me, feel=None):
    """The cowbell riff goes round without rest. Room for a voice, or how busy the melody is: what somebody set there wins."""
    F = feel or {}
    return me == "drift phonk" and S.inst.get("lead") == "cowbell808" and not F.get("voice") and not F.get("melody")


def bare(S, me, key, seed, named=()):
    """Drums, bass and the cowbell alone for a part of the song. After the hooks were made equal, the same part of every hook."""
    named = {str(x).rstrip("7") for x in named or ()}
    rest = [p for p in MEL if p != "lead" and S.notes.get(p)]
    if {"bass", "lead", "kick"} & set((getattr(S, "prefs", None) or {}).get("mute") or ()) or S.duration > MOST and not any(k.startswith("hook") for k, _, _ in S.sections):
        return None                                                           # (nobody there to carry it / a long beat without hooks moves in its own way: story.drift)
    if not riff(S, me, getattr(S, "feel", None)) or not draw(key, me, "bare", BARE) or not S.notes.get("bass") or not S.drums \
            or any(str(S.inst.get(p)).rstrip("7") in named for p in rest):
        return None
    way = random.Random(f"{key}:bare way").choice(("hook", "verse", "both"))
    T, pf, spans = S.bar_s, max(1, int(round(S.bpm / S.felt))), []
    for name, b0, nb in S.sections:
        k, step = name.rstrip("0123456789"), 4 * pf
        if k == "hook" and way != "verse" and nb >= 2 * step:
            spans.append((b0, nb // 2 // step * step))
        elif k == "verse" and way != "hook":
            spans += [(a, step) for a in range(b0 + step, b0 + nb - step + 1, 2 * step)][:2]   # (where the cowbell answers)
    has = lambda p, b: bool(_in(S.notes.get(p), b * T, (b + 1) * T)) if p != "kick" else any(d[1] == "kick" and b * T - .03 <= d[0] < (b + 1) * T - .03 for d in S.drums)
    hooks = [s for s in spans if any(k.startswith("hook") and b == s[0] for k, b, _ in S.sections)]
    def whole(s):                                                             # the cowbell, the kick and the bass are all there, or the part stays as it is
        return all(any(has("lead", x) for x in range(b, min(b + pf, s[0] + s[1]))) for b in range(s[0], s[0] + s[1], pf)) and \
            sum(has("kick", b) for b in range(s[0], s[0] + s[1])) >= s[1] - 1 and sum(has("bass", b) for b in range(s[0], s[0] + s[1])) >= .7 * s[1]
    if hooks and not all(whole(s) for s in hooks):
        spans = [s for s in spans if s not in hooks]                          # (all hooks or none)
    spans = [s for s in spans if s in hooks or whole(s)]
    for b, n in spans:
        t0, t1 = b * T, (b + n) * T
        for p in rest:
            S.notes[p] = [(x[0], x[1], max(.08, t0 - x[0]), x[3]) + tuple(x[4:]) if x[0] < t0 - .03 and x[0] + x[2] > t0 + .05 else x for x in S.notes[p] if not t0 - .06 <= x[0] < t1 - .06]
    if not spans:
        return None
    S.design["bare"] = {"way": way, "spans": [list(s) for s in spans]}
    return S.design["bare"]


#  version 71, hip hop: in 50 of 50 beats the chords played in every bar of every verse. Guides and producers: the verse is thin, the hook is the fullest part
#  (https://violetrecording.com/how-to-make-a-beat-for-a-rapper/, https://hiphopmakers.com/how-to-make-beats-song-arrangements, https://www.musicradar.com/tuition/tech/24-hip-hop-tips-for-better-beats-and-vocals-537314)
THIN = .6
THIN_WAYS = {"opens": ((0, 4),), "answers": ((6, 2),), "turns": ((4, 2),), "middle": ((4, 4),)}   # of every 8 counted bars: where the drums and the bass have it alone
THIN_SAYS = {"opens": "every verse starts on drums and bass alone, then the chords come in", "answers": "the last two bars of every eight in the verses belong to the drums and the bass",
             "turns": "the chords step out for two bars in the middle of the verses", "middle": "half of the verse belongs to the drums and the bass"}


def thin(S, me, key, named=()):
    """Bars of the verses for drums and bass alone. -> in words, or None"""
    F, P = getattr(S, "feel", None) or {}, getattr(S, "prefs", None) or {}
    named = {str(x).rstrip("7") for x in named or ()}
    rest = [p for p in MEL if S.notes.get(p)]
    if me != "hip hop" or not draw(key, me, "thin", THIN) or not S.notes.get("bass") or F.get("melody") == "busy" or {"bass", "kick", "chords"} & set(P.get("mute") or ()) \
            or any(str(S.inst.get(p)).rstrip("7") in named for p in rest if p != "chords"):
        return None
    way = random.Random(f"{key}:thin way").choice(sorted(THIN_WAYS))
    T, pf, spans = S.bar_s, max(1, int(round(S.bpm / S.felt))), []
    kick, bass = {int(d[0] / T + .02) for d in S.drums if d[1] == "kick"}, {b for n in S.notes["bass"] for b in range(int(n[0] / T + .02), int((n[0] + n[2] - .05) / T) + 1)}
    for name, b0, nb in S.sections:
        if not name.startswith("verse") or nb < 8 * pf:
            continue
        for a in range(b0, b0 + nb - 8 * pf + 1, 8 * pf if way != "opens" else 10 ** 6):
            for off, n in THIN_WAYS[way]:
                bars = range(a + off * pf, a + (off + n) * pf)
                if sum(b in kick for b in bars) >= .7 * len(bars) and sum(b in bass for b in bars) >= .7 * len(bars):
                    spans.append((bars[0], len(bars)))
    for b, n in spans:
        t0, t1 = b * T, (b + n) * T
        for p in rest:
            S.notes[p] = [(x[0], x[1], max(.08, min(x[2], t0 + .3 - x[0])), x[3]) + tuple(x[4:]) if x[0] < t0 - .06 else x for x in S.notes[p] if not t0 - .06 <= x[0] < t1 - .06]   # (what rings goes out by itself, just after the line)
    if not spans:
        return None
    S.design["thin"] = {"way": way, "spans": [list(s) for s in spans]}
    return THIN_SAYS[way]


def carried(S):
    """Share of the hooks' counted bars where the cowbell plays (a beat without hooks: it answers in its verses, and rests in some of them)."""
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    bars = [b for k, b0, nb in S.sections if k.startswith("hook") for b in range(b0, b0 + nb, pf)]
    if not bars:
        bars = [b for k, b0, nb in S.sections if k.startswith("verse") for b in range(b0, b0 + nb, pf)]
        return min(1.0, sum(bool(_in(S.notes.get("lead"), b * T, (b + pf) * T)) for b in bars) / max(1.0, .25 * len(bars)))
    return sum(bool(_in(S.notes.get("lead"), b * T, (b + pf) * T)) for b in bars) / max(1, len(bars))


# ---------------------------------------------------------------- uk drill
def tense(S, me, key, seed):
    """One short note a half step over (or under) the tune's next one, outside the scale, in hook 1: every hook gets the same. It lies where the tune plays anyway."""
    if me != "uk drill" or (getattr(S, "feel", None) or {}).get("scale") or not draw(key, me, "tense", TENSE):
        return None
    h = next(((b, n) for k, b, n in S.sections if k.startswith("hook")), None)
    L = sorted(S.notes.get("lead") or [])
    if not h or len(L) < 4:
        return None
    import instrument_book as IB
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    step, e = T / 16 * (1 if T / 16 >= .1 else pf), IB.entry(S.inst.get("lead")) or {}
    up8 = ((S.design or {}).get("oct") or {}).get("lead", 0) or 0
    can = []
    for a, b in zip(L, L[1:]):
        i = min(int((b[0] + .03) / T), len(S.chords) - 1)
        if not h[0] * T + T <= b[0] < (h[0] + h[1]) * T - .03 or not 1.9 * step <= b[0] - a[0] <= T * pf or sum(abs(n[0] - b[0]) < .02 for n in L) > 1:
            continue
        deg, sc = S.chords[i]
        scale = {(S.tonic + x) % 12 for x in sc}
        chord = {(S.tonic + sc[(deg + x) % 7]) % 12 for x in (0, 2, 4)}
        if b[1] % 12 not in chord:                                            # (it goes to a note of the chord: that is what makes it pass)
            continue
        for d in (1, -1):
            m = b[1] + d
            if m % 12 not in scale and m != a[1] and e.get("lo", 0) <= m + up8 <= e.get("hi", 127):
                can.append((a, b, m))
    if not can:
        return None
    a, b, m = random.Random(f"{seed or 1}:tense").choice(can)
    t, d = b[0] - step, min(step * .95, .29 * T / 4 if step * .95 > .3 * T / 4 and pf == 1 else step * .95)
    L[L.index(a)] = (a[0], a[1], min(a[2], max(.08, t - a[0] - .01)), a[3]) + tuple(a[4:])
    S.notes["lead"] = sorted(L + [(t, m, round(d, 4), round(b[3] * .85, 3)) + tuple(b[4:])], key=lambda n: n[0])
    S.design["tense"] = {"at": round(t - h[0] * T, 3), "note": m, "to": b[1]}
    return S.design["tense"]


def tense_ok(S):
    """Is the tense note what it was meant to be: short, a half step from the note right after it, once in every hook?"""
    x, T = (S.design or {}).get("tense"), S.bar_s
    if not x:
        return True
    for k, b, n in S.sections:
        if k.startswith("hook"):
            L = _in(S.notes.get("lead"), b * T, (b + n) * T)
            i = next((i for i, q in enumerate(L) if abs(q[0] - b * T - x["at"]) < .04 and q[1] == x["note"]), None)
            if i is None or i + 1 >= len(L) or L[i][2] > .6 * T / 4 or abs(L[i + 1][1] - L[i][1]) != 1 or L[i + 1][0] - L[i][0] > .6 * T / 4:
                return False
    return True


# ---------------------------------------------------------------- r&b and drill: what is inside the snare and the clap
#  Every beat builds its own snare and clap around a recording of its kit. Guides: drill has a short hard snare or clap, smooth r&b claps, snaps and small dry snares.
#  Measured, 12 whole beats: a short bright recording that is most of the sound brought 10 nearer to their style, a clap alone 11. Pop, new jack swing and detroit gained nothing
SHORT_ONES = ("r&b", "neo soul", "trap soul", "drill", "uk drill", "ny drill")
SHORT = {"snare": ("bright", "bright", "punchy_short"), "clap": ("punchy_short", "trap_hard", "bright")}
MOSTLY = .85                                                                  # how much of the sound is the recording, at least
CLAPPED = {"r&b": .5, "neo soul": .5, "trap soul": .5, "uk drill": .5, "drill": .3}


def recordings(S):
    """{"snare": kit, "clap": kit}: whose recordings this beat's snare and clap are built around, {} = its own kit's."""
    R = getattr(S, "replay", None) or {}
    if getattr(S, "remix", False) or (R.get("variety") or 1) < FROM or (R.get("follow") or {}).get("like") or (R.get("style") or getattr(S, "genre", "")) not in SHORT_ONES:
        return {}
    r = random.Random(f"{getattr(S, 'seed', 0) or 1}:recordings")
    return {p: r.choice(k) for p, k in SHORT.items()}


def clapped(S, hits):
    """The drum hits of a beat whose backbeat is a clap alone: its strong snares on a beat become claps, ghosts and rolls stay snares. The notes say snare either way."""
    page = (getattr(S, "replay", None) or {}).get("style") or getattr(S, "genre", "")
    if not draw(getattr(S, "seed", 0) or 1, page, "clapped", CLAPPED.get(page, 0)):
        return hits
    q = S.bar_s / 4
    main = {h[0] for h in hits if h[1] == "snare" and h[2] >= .6 and abs(h[0] / q - round(h[0] / q)) < .06}
    return sorted([(h[0], "clap", *h[2:]) if h[1] == "snare" and h[0] in main else h for h in hits if not (h[1] == "clap" and any(abs(h[0] - t) < .05 for t in main))], key=lambda h: h[0])


#  Guides: trap soul is pads, strings and voices over trap drums; uk drill is piano and orchestral strings. Measured on 9 beats, one chord sound against another in the same
#  beat: the FM piano of 80s ballads took every trap soul beat away from its songs, strings brought most of both nearer. How much likelier, of the studio's own picks
BED = {"trap soul": {"fm_piano": .15, "strings": 10.0}, "uk drill": {"strings": 2.5, "dark_keys": .5}}
#  version 50: Detroit is a short, high piano over the 808. A held bed of strings pulled two beats of three away from official Detroit instrumentals, and its piano was allowed
#  to drop an octave; with chords and tune an octave up they came nearer
BED_50 = {"detroit": {"strings": .04, "strings_trem": .04}}
HIGH = {"detroit": {"chord_reg": (60, 80), "lead_reg": (71, 89)}}
#  Its tune is a piano's or a bell's. Six beats, each with its own lead, a piano and a bell: the one led by brass was furthest from the records and came nearest with a
#  piano, on the others it changed little. How likely every other lead still is
TUNE_50 = {"detroit": ({"piano": 1.0, "keys": 1.0, "bell": .4, "celesta": .2, "music_box": .2, "pizz": .4}, .1)}
STRUCK = ("piano", "keys", "bell", "vibraphone", "marimba", "music_box", "celesta", "kalimba", "glock", "pluck", "pizz")   # what may play up there


#  version 55: hip hop. Guides: its weight is on the drums and on a short loop, chopped or struck; r&b is rich chords, pads and soft drums. 48 beats against the records: an
#  electric piano or held strings under the beat pulled it to r&b, a Moog bass to g-funk; a piano, a guitar, chopped chords (keys.HIT) and drums in front brought it nearer
BED_55 = {"hip hop": {"piano": 2.0, "epiano": .3, "epiano_soft": .3, "wurli": .5, "strings": .3, "strings_stac": 1.5, "synth_pad": .3, "guitar_acoustic": 1.8, "guitar_hollow": 1.8}}
#  the other parts: the loop's piano is the chords, so another piano doesn't lead over it; an organ or horns behind it, not a carpet of strings; an upright bass is boom bap's
PART_55 = {"hip hop": {"lead": {"piano": .4, "epiano": .5, "guitar_hollow": 1.8, "trumpet": 1.3}, "pad": {"strings": .4, "organ": 1.6}, "double": {"strings": 1.8, "synth_pad": .6},
                       "arp": {"guitar_hollow": 1.5, "guitar_acoustic": 1.5, "epiano": .4}}}
#  version 64: 23 drafts heard next to real songs. NY drill led by the plain synth lead came out .14 under them, by a piano, pluck or bell .10; jerk .08 against .05, and its chords
#  are nearer on an electric piano; rage on the supersaw or synth pad .10, on the glass or analog one .08. Likely, not certain: every beat still picks its own.
PART_64 = {"ny drill": {"lead": {"synth_lead": .2, "piano": 1.4, "bell": 1.4}, "chords": {"synth_pad": .3, "piano": 1.5}},
           "chicago drill": {"chords": {"dark_keys": .25}},                    # (strings, choir and brass are its own; on dark keys it came out as another genre)
           "jerk": {"lead": {"synth_lead": .3}, "chords": {"epiano": 1.6, "epiano_soft": 1.6}},
           "rage": {"chords": {"glass_pad": 1.6, "analog_pad": 1.5, "synth_pad": .6}}}
#  version 71: brass led 7 of 12 jersey drill beats and a piano none, guides name distorted or plain dark synths and pianos; long and plucked strings lay behind 9 of 11 ny drill
#  beats, whose records are bare
PART_71 = {"jersey drill": {"lead": {"brass_stab": .35, "brass_stac": .35, "piano": 3.0, "dist_lead": 2.5}},
           "ny drill": {**PART_64["ny drill"], "double": {"strings": .08, "strings_pizz": .1}},
           "brazilian phonk": {"lead": {"cowbell808": 3.0, "pluck": .35}}}     # (brazilianfunk.com, klexxer.com, underowl.net, Wikipedia: the 808 cowbell carries the tune; five new beats had it once)
BASS_55 = {"hip hop": {"808": 1.3, "moog_bass": .3, "upright_bass": .5}}
BACK_55 = {"hip hop": 1.5}                                                    # dB the instruments stand further behind the drums


#  version 60: hip hop beats whose chords lay on bowed strings, an organ or a pad came out as r&b (.10 to .11 under it; struck ones .04 to .07, as real songs): these lie under the
#  chords as pad and double, the chords themselves are struck
BED_60 = {"hip hop": {"strings": 0, "organ": 0, "organ_soft": 0, "synth_pad": 0, "analog_pad": 0, "glass_pad": 0, "strings_stac": 2.2}}


#  version 71: 34 of 60 hip hop beats stood on the same soft piano. The same beat with chopped strings in its place, everything else as it was: energy +.14, clarity +.25 on
#  average (played harder: nothing); real records are at .63 and .83. The piano stays the likeliest single one, no longer more than all others together
#  Plugg moved Zaytoven's airy style from played instruments to synthetic ones (en.wikipedia.org/wiki/Plugg, reasonstudios.com/news/post/how-to-make-plugg-beats): 26 of 40 beats stood on a
#  piano, an organ or an electric piano and leaned to g-funk or r&b. Pluggnb keeps its electric keys (splice.com/blog/what-is-pluggnb); the 808 is the bass of all three
BED_71 = {"hip hop": {"piano": 1.0, "strings_stac": 5.0, "guitar_acoustic": 1.0, "guitar_hollow": 1.8},
          "plugg": {"piano": .15, "organ_soft": .1, "organ": .1, "epiano": .5, "epiano_soft": .6, "epiano_bell": 2.5, "synth_pad": 1.6, "glass_pad": 1.6}}
BASS_71 = {k: {"moog_bass": .1, "fm_bass": .1, "bass_guitar": 0, "upright_bass": 0} for k in ("plugg", "pluggnb", "dark plugg")}


def bed(style, variety, genre=""):
    return {**BED.get(style, {}), **(BED_50.get(style, {}) if variety >= 50 else {}), **(BED_55.get(style or genre, {}) if variety >= 55 else {}), **(BED_60.get(style or genre, {}) if variety >= 60 else {}), **(BED_71.get(style or genre, {}) if variety >= 71 else {})}


def part(role, style, variety, genre, x):
    """How likely an instrument plays this part, of the studio's own picks."""
    P = {**(PART_55 if variety >= 55 else {}), **(PART_64 if variety >= 64 else {}), **(PART_71 if variety >= 71 else {})}
    return P.get(style or genre, {}).get(role, {}).get(x, 1.0)


def low(style, variety, genre):
    """How likely each bass is next to the genre's usual weights."""
    return {**(BASS_55.get(style or genre, {}) if variety >= 55 else {}), **(BASS_71.get(style or genre, {}) if variety >= 71 else {})}


#  version 64: house stood on its chords, which made r&b of it; in real house the kick and the bass lead
BACK_64 = {"deep house": 3.0, "afro house": 3.0, "tech house": 2.0, "house": 1.5}


def behind(S):
    """The instruments' level next to the drums (1 = as before)."""
    R = getattr(S, "replay", None) or {}
    on = (R.get("variety") or 1) >= 55 and not getattr(S, "remix", False) and not (R.get("follow") or {}).get("like")
    me = R.get("style") or getattr(S, "genre", "")
    return 10 ** (-(BACK_64 if (R.get("variety") or 1) >= 64 and me in BACK_64 else BACK_55).get(me, 0) / 20) if on else 1.0


def tune(style, variety, x):
    """How likely an instrument leads this style, of the studio's own picks."""
    own, guest = TUNE_50.get(style, ({}, 1.0)) if variety >= 50 else ({}, 1.0)
    return next((v for w, v in own.items() if w in str(x)), guest)


def height(P, me, variety, inst):
    """The page with this style's own place on the keyboard, for the instruments that sound short up there: a high trumpet or synth would only be shrill."""
    if variety < 50 or me not in HIGH:
        return P
    return dict(P, **{k: v for k, v in HIGH[me].items() if any(w in str((inst or {}).get("chords" if k == "chord_reg" else "lead") or "") for w in STRUCK)})


# ---------------------------------------------------------------- a mix that was copied from tape to tape
#  Guides call the genre lo-fi, with a lot of distortion and saturation, and warn of a master that only clips. Measured on 12 beats against its records: every one came nearer
#  with the whole mix driven, part by part it did far less - and pop, r&b, trap soul or house went away from theirs, so they never get that much
TAPED = {("phonk", ""), ("phonk", "drift phonk")}
TAPE = (3.0, 4.5)                                                             # how far the loud moments go into the curve
#  version 50: a light touch of the same holds pop together. 7 of 7 finished pop beats came nearer to the records and 6 of 7 to official instrumentals (which are dense and
#  full of energy); more than this takes them away again, and synth-pop, dense by itself, gains nothing
GLUED = {("pop", ""): (1.6, 2.4)}
#  version 65: the records of these two are pushed hard. Four finished beats of each came .02 nearer; trap, rage and hip hop gained nothing and g-funk lost .03, so they stay free
GLUED_65 = {("drill", "ny drill"): (2.7, 3.3), ("trap", "jersey club"): (2.7, 3.3)}


def tape(S):
    """How hard this beat's mix is driven, or 0. The Mixer's 808 drive has the last word: clean is clean, dirty is more."""
    R, his = getattr(S, "replay", None) or {}, (getattr(S, "feel", None) or {}).get("drive")
    v, who = R.get("variety") or 1, (S.genre, R.get("style") or "")
    much = TAPE if who in TAPED else {**GLUED, **(GLUED_65 if v >= 65 else {})}.get(who) if v >= 50 else None
    if v < FROM or getattr(S, "remix", False) or R.get("follow") or not much or his == "clean":
        return 0.0
    return round(random.Random(f"{S.seed}:tape").uniform(*much) + (1.0 if his == "dirty" and who in TAPED else 0.0), 2)


#  version 50: Detroit's snare is small and its hats are few, and ours stood in front of the 808 and the piano. On 3 of 3 beats both turned down brought it nearer to
#  official Detroit instrumentals; the snare alone did it on every one too, the hats alone on two
SOFTER = {("trap", "detroit"): {"snare": -5.0, "clap": -5.0, "hat": -6.0, "ohat": -6.0}}


def drum_gain(S):
    """{drum: how much of its level is left} for a style whose drums stand further back than its parent's. Volumes set in the Mixer come on top."""
    R = getattr(S, "replay", None) or {}
    if (R.get("variety") or 1) < 50 or getattr(S, "remix", False) or R.get("follow"):
        return {}
    return {k: 10 ** (v / 20) for k, v in SOFTER.get((S.genre, R.get("style") or ""), {}).items()}


# ---------------------------------------------------------------- the tune, for the lines a hook has
def lines_for(tune, slots):
    """A hook with room for two or three of the four lines: the opening and the one with the high point (and the ending) - in that order, so the best is heard."""
    P, F = tune["parts"], tune["form"]
    if slots >= 4 or slots < 1 or len(P) != 4:
        return tune
    top = max(n[2] for p in P for n in p)
    best = next(i for i, p in enumerate(P) if any(n[2] == top for n in p))
    keep = [best] if slots == 1 else [0, best if best else 3] if slots == 2 else [0, best if best in (1, 2) else 1, 3]
    order = [keep[i % len(keep)] for i in range(4)]
    return dict(tune, parts=[P[i] for i in order], form=tuple(F[i] for i in order), lines=slots)


# ---------------------------------------------------------------- what was meant, for the judges
def plan_of(S, P):
    """The form the judges read (club_form.plan_of), with what is special here."""
    P, me, T = dict(P or {}), mine(S), S.bar_s
    if not me:
        return P
    if getattr(S, "form", "") in SHAPES:
        P["kind"] = S.form
    pf = max(1, int(round(S.bpm / S.felt)))
    v = next(((b, n) for k, b, n in S.sections if k.startswith("verse")), None)
    if v:
        P["verse_bars"], P["verse_at"] = v[1] // pf, [round(v[0] * T, 2), round((v[0] + v[1]) * T, 2)]
    P["verses"] = [[b, n] for k, b, n in S.sections if k.startswith("verse")]
    if (S.design or {}).get("bare") or (S.design or {}).get("thin"):
        P["bare"] = (S.design.get("bare") or S.design["thin"])["spans"]
    if (S.design or {}).get("riff"):
        P["riff"] = True
    return P


def kind(r):
    """The form of its own a check sheet (or a beat) has: "no hook", "hook first" or ""."""
    p = (r.get("form_plan") if isinstance(r, dict) else getattr(r, "form_plan", None)) or {}
    return p.get("kind") if p.get("kind") in SHAPES else ""


def hooks_ok(r, h1, h2):
    """Hook first: hook 1 before 0:30 after a short intro, the next one 40 seconds later or more."""
    return kind(r) == "hook first" and 2 <= h1 < 30 and h2 - h1 >= 40


def voice_room(S, a=0.0):
    """Drift phonk's riff: the room for a voice is in the verses. -> how much of them the cowbell leaves free (1 = half or more)"""
    T, pf = S.bar_s, max(1, int(round(S.bpm / S.felt)))
    bars = [b for k, b0, nb in S.sections if k.startswith("verse") for b in range(b0, b0 + nb, pf)]
    free = sum(not _in(S.notes.get("lead"), b * T, (b + pf) * T) for b in bars) / max(1, len(bars))
    return min(1.0, free / .5)


def _long(S):
    pf = max(1, int(round(S.bpm / S.felt)))
    return [nb // pf for k, _, nb in S.sections if k.startswith("verse")]


def review(S):
    """The producer's checks of a form of its own: [(ok, text)]; [] for every other beat."""
    k, T = kind(S), S.bar_s
    if not k:
        return []
    names = [n for n, _, _ in S.sections]
    intro = S.sections[0][2] * T if names[0].startswith("intro") else 0.0
    hooks = [b * T for n, b, _ in S.sections if n.startswith("hook")]
    if k == "no hook":
        v = _long(S)
        return [(not hooks and len(v) >= 2 and min(v) >= 16, f"no hook, on purpose: {len(v)} long verses ({', '.join(map(str, v))} bars)"),
                (0 < intro <= 16.0, f"a short intro ({intro:.0f}s), then the verse")]
    mm = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"
    return [(names[:2] == ["intro", "hook1"] and hooks[0] < 30 and intro <= 16.0, f"the hook comes first, on purpose: Hook 1 at {mm(hooks[0]) if hooks else '-'}, after an intro of {intro:.0f}s"),
            (len(hooks) >= 2 and all(b - a >= 40 for a, b in zip(hooks, hooks[1:])), f"{len(hooks)} hooks, 40 s or more apart")]


def checks(S):
    """What else version 49 did here, checked on the finished notes: [(ok, text)]."""
    d, out = S.design or {}, []
    if d.get("outside"):
        bad = off_chord(S)
        out.append((not bad, d["outside"]["say"] if not bad else f"the chord from outside the key ({d['outside']['chord']}) clashes with the {bad[0][0]} at {bad[0][1]:.0f}s"))
    if d.get("planing"):
        bad = off_chord(S)
        out.append((not bad, "one minor chord moved along whole, the bass and the tune go with it" if not bad else f"the moved chord clashes with the {bad[0][0]} at {bad[0][1]:.0f}s"))
    if d.get("tense"):
        ok = tense_ok(S)
        out.append((ok, "one short tense note in the hook, a half step from where it goes" if ok else "the tense note of the hook doesn't resolve"))
    if d.get("bare"):
        w, T = d["bare"]["way"], S.bar_s
        bad = [b for b, n in d["bare"]["spans"] if any(_in(S.notes.get(p), b * T, (b + n) * T) for p in MEL if p != "lead") or not _in(S.notes.get("lead"), b * T, (b + n) * T)
               or not _in(S.notes.get("bass"), b * T, (b + n) * T)]
        out.append((not bad, f"the part without chords at {bad[0] * T:.0f}s isn't cowbell, bass and drums" if bad else "parts without chords, on purpose: only the cowbell, the bass and the drums " + {"hook": "when the hooks begin", "verse": "in parts of the verses", "both": "when the hooks begin and in parts of the verses"}[w]))
    return out


def knows(S) -> str:
    """What the report says a form of its own is built on ('' for every other beat)."""
    k = kind(S)
    if k == "no hook":
        return """HOW A BEAT WITHOUT A HOOK IS BUILT (many Detroit records are: this beat follows this, not the rule of two or three hooks)
- A short intro, then the verse: rappers go straight in and often trade lines.
- Long verses. A break of a few bars between them, where the tune plays alone.
- The tune answers inside the verses, because no hook carries it. Parts take turns, so a long verse keeps moving."""
    if k == "hook first":
        return """HOW A SONG THAT STARTS WITH ITS HOOK IS BUILT (this beat follows this, not the rule "Hook 1 between 0:30 and 1:00")
- A short intro, then the hook at once: the part people know again comes in the first half minute.
- Hook 8, verse 12 to 16, hook 8, verse, and the last hook. All hooks are the same hook.
- The verses have fewer parts than the hooks, so a voice has room."""
    return ""
