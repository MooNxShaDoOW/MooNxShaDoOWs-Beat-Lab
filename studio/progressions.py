"""24 Dec, variety 33 - the chords (MooNxShaDoOW: "we should iron basics first like chord").

Measured before: phonk, plugg and g-funk had three chord loops each, the others four to seven, and every beat changed its chord every bar. Producers'
guides, song databases and studies agree on something else: most beats of these genres sit on two or three chords, and a chord often stays for two bars.
So each genre has its own book of loops, written the way musicians write them, one name for each bar the listener counts ("i i VI VI": two bars each).
The core of every page is what several guides name for the genre (i - VI, i - iv, i - VI - VII, i - VII - VI, the i - bII of drill and phonk, the dorian
i - IV of funk, ii - V - I and IV - iii - ii of R&B, I - V - vi - IV of pop); the rest are the studio's own orders of the same chords, for his ears to judge.

  i iv v VII ...  the chords of the scale; a big V in minor is the one with the raised seventh, which pulls home
  bII bvii        phrygian: a half-step over home
A beat keeps away from its genre's last beats: another loop, and rather another first move."""
import random

DEG = {"i": 0, "bii": 1, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6, "bvii": 6}
BOOK = {
    "drill": {"minor": ["i i VI VI", "i i iv iv", "i VI V V", "i VII VI VI", "i i VI V", "i v VI VI", "i iv VII III", "i v iv VII", "i VI iv V", "i VI iv iv", "VI VI i i", "i iv VI V"],
              "phrygian": ["i i bII bII", "i bII i i", "i i VI bII", "i bII i bvii"]},
    "trap": {"minor": ["i i VI VI", "i i VI VII", "i VI VII VII", "i VI i VI", "i VII VI VII", "i iv V iv", "i VI v i", "i i iv iv", "i VI III VII", "i III VI VII", "i iv VI V", "i v iv iv", "VI VII i i",
                       "i i VI V"],
             "phrygian": ["i i bII bII", "i bII i i", "i bII i bvii", "i i VI bII"]},
    "phonk": {"minor": ["i i VI VII", "i VI VII VII", "i VII VI VI", "i VII VI V", "i VII VI VII", "i iv VI V", "i i i i", "i i VI VI", "i i i VII"],
              "phrygian": ["i i bII bII", "i bII i i", "i bII i bvii", "i VI iv bII", "i i i bII"]},
    "rage": {"minor": ["i i i i", "i i VI i", "i i VII i", "i i VI VI", "i i VI VII", "i VI i VII", "i VII VI VII", "i VI III VII", "i i VII VI", "i i iv iv", "VI VI VII i"]},
    "plugg": {"major": ["I V vi IV", "vi IV I V", "I vi IV V", "IV iii vi vi", "IV iii ii I", "IV V iii vi", "IV IV iii vi", "I I IV IV", "ii V I I", "IV V vi vi"],
              "minor": ["i VI III VII", "i VI iv v", "VI VII i i", "VI v i i", "i i VI VI", "iv v VI VI", "i VII VI VII", "VI VI v i"]},
    "g-funk": {"dorian": ["i IV i IV", "i i IV IV", "i i i IV", "i VII IV IV", "i ii i ii", "i III IV IV", "i i ii v", "i VII i IV"],
               "minor": ["i i iv iv", "i iv i V", "i VII VI VII", "i i VI V", "i iv i iv", "i VI i V", "iv iv i i", "i VII VI V"]},
    "boom bap": {"minor": ["i i iv iv", "i iv i iv", "i VII VI VII", "i VII VI V", "i iv VII III", "i VI iv V", "i i VI V", "i i iv V", "i VI i VI", "i i VII VII", "VI V i i"],
                 "dorian": ["i i IV IV", "i VII i VII", "i IV i IV", "i ii i ii", "i III IV IV", "i i i IV", "ii ii i i"]},
    "lo-fi": {"major": ["ii V I I", "I vi ii V", "IV iii ii I", "IV iii vi vi", "I I IV IV", "ii V I vi", "I iii IV IV", "IV IV iii vi", "IV I IV I", "ii ii I I"],
              "minor": ["ii V i i", "i VII VI V", "i i iv iv", "VI v i i", "iv VII III VI", "VI VI i i", "i iv i iv", "iv v i i"],
              "dorian": ["i i IV IV", "i IV i IV", "ii ii i i", "i ii III ii", "i VII IV IV", "i i ii ii"]},
    "hip hop": {"minor": ["i VI III VII", "i VI iv V", "i iv i V", "i VII VI V", "i III VI VII", "i VI v i", "i i iv iv", "i i VI VI", "i VII VI VII", "i iv VI V", "i i VI V", "VI VII i i"],
                "dorian": ["i i IV IV", "i VII IV IV", "i III IV IV", "i IV i IV", "i VII i VII", "i i i IV"]},
    "r&b": {"major": ["ii V I vi", "I vi ii V", "IV iii ii I", "IV iii vi vi", "IV iii vi V", "ii V I I", "IV V iii vi", "vi ii V I", "IV iii ii V", "I I IV IV", "ii ii V V", "ii iii IV IV"],
            "minor": ["i VI III VII", "iv VII III VI", "VI v i i", "i iv i v", "VI VII i i", "iv v i i", "i VII VI V", "i i iv V"],
            "dorian": ["i i IV IV", "i IV i IV", "i ii III ii", "i VII IV IV", "i III IV IV", "ii ii i i"]},
    "pop": {"major": ["I V vi IV", "vi IV I V", "IV I V vi", "IV V vi I", "I vi IV V", "vi V IV V", "I IV vi V", "IV IV vi V", "I iii IV V", "I vi ii V", "vi IV V V"],
            "minor": ["i VI III VII", "VI VII i i", "VI III VII i", "i VII VI VII", "VI VII i III", "i VI VII VII", "i III VII VI", "i iv VI VII", "VI VI VII i", "i VI iv V"]},
}
# 24 Dec, variety 36 - the styles' own pages. Every style read its genre's page, so pluggnB sat on plugg's four chords and jazz rap on boom bap's. The first scale of a
# page is the style's home. (UK drill: i - v - VI, i - VII - VI and the half-step up are what guides name; New York: bare minor, one or two chords; Detroit and Memphis:
# a short dark loop that hardly moves; pluggnB, neo soul, jazz rap, jazzhop: ii - V - I and IV - iii - vi with their sevenths and ninths; dance and synth-pop: four-chord turns)
STYLE_BOOK = {
    "uk drill": {"minor": ["i v VI VI", "i VII VI VI", "i v iv VII", "i iv VII III", "i i VI V", "i VI iv V", "i VII VI V", "VI VI v i", "i v VI iv"], "phrygian": ["i bII i i", "i i VI bII", "i bII VI bII"]},
    "ny drill": {"minor": ["i i VI VI", "i i i i", "i i iv iv", "i i i V", "i i VI V", "i i i VI", "VI VI i i", "i i V V"], "phrygian": ["i i bII bII", "i i i bII"]},
    "chicago drill": {"minor": ["i i VI VII", "i i VI VI", "i VI VII i", "i i i VI", "i VI iv V", "i i VII VI", "VI VII i i"]},
    "jersey drill": {"minor": ["i i VI VI", "i VI VII VII", "i i iv V", "i VI i VI", "VI VII i i", "i i VI V"], "phrygian": ["i i bII bII", "i bII i i"]},
    "jerk drill": {"minor": ["i i VI VI", "i VI v v", "i i VII VI", "VI VI v i", "i i iv iv"], "phrygian": ["i bII i i", "i i VI bII"]},
    "jersey club": {"minor": ["VI VII i i", "i VI III VII", "VI VII v i", "i i VI VII", "iv VI i VII", "i VII VI VII"], "major": ["IV V vi vi", "IV IV vi V", "vi V IV IV", "IV V iii vi"]},
    "detroit": {"minor": ["i i i i", "i i VI V", "i VI i V", "i i i V", "i iv i V", "i i VI VI", "i i iv V", "i VI iv V"]},
    "milwaukee": {"minor": ["i i VI VII", "i i i i", "VI VII i i", "i VII VI VII", "i i iv v", "i VI i VII"]},
    "crunk": {"minor": ["i i i i", "i i i VI", "i i VI V", "i i i V"], "phrygian": ["i i i bII", "i bII i i", "i i bII bII"]},
    "jerk": {"major": ["IV IV iii vi", "IV V vi vi", "vi IV I V", "IV iii ii I", "I I IV IV", "IV IV V vi"], "minor": ["VI VII i i", "i VI III VII", "VI VI v i", "i VII VI VII"]},
    "pluggnb": {"major": ["IV iii vi vi", "IV iii ii I", "ii V I vi", "IV V iii vi", "ii V iii vi", "IV iii ii V", "I vi ii V", "IV iii vi V"], "minor": ["iv VII III VI", "VI v i i", "iv v i i", "VI VII v i"]},
    "dark plugg": {"minor": ["i i VI VI", "i i i i", "i i iv iv", "i VI v v", "VI VI i i", "i i VI V"], "phrygian": ["i bII i i", "i i bII bII", "i i VI bII"]},
    "memphis rap": {"minor": ["i i i i", "i i i VII", "i i VI V", "i VI i V", "i i VII VI", "i iv i V"], "phrygian": ["i bII i i", "i i i bII", "i i bII bII"]},
    "drift phonk": {"phrygian": ["i i bII bII", "i bII i bvii", "i VI iv bII", "i bII i i"], "minor": ["i VI VII VII", "i VII VI VII", "i VII VI V", "i i VI VII", "i iv VI V"]},
    "brazilian phonk": {"minor": ["i i i i", "i i VI VII", "i VII VI VII", "i i i VII", "VI VII i i"], "phrygian": ["i i i bII", "i i bII bII"]},
    "modern west coast": {"minor": ["i i i i", "i i VI VI", "i i iv iv", "i i VI VII", "i VII i VII", "i i i VII"], "dorian": ["i i IV IV", "i i i IV"]},
    "new orleans bounce": {"minor": ["i i i i", "i i VII VII", "i VII VI VII", "i i iv iv", "i i VI VII", "i VII i VII"]},
    "jazz rap": {"dorian": ["i i IV IV", "ii ii i i", "i ii i ii", "i ii III ii", "i IV i IV", "i i ii ii"], "minor": ["ii V i i", "iv VII III VI", "iv v i i", "i iv ii V", "VI v i i", "i VI ii V"],
                 "major": ["ii V I I", "ii V I vi", "I vi ii V", "IV iii ii I"]},
    "jazzhop": {"major": ["ii V I vi", "IV iii ii I", "iii vi ii V", "I vi ii V", "ii V iii vi", "IV V iii vi", "ii ii V I"], "minor": ["ii V i i", "iv VII III VI", "i VI ii V", "iv ii V i"],
                "dorian": ["i ii III ii", "i IV i IV", "ii ii i i"]},
    "neo soul": {"dorian": ["i i IV IV", "i IV i IV", "i ii III ii", "ii ii i i", "i III IV IV"], "major": ["ii iii IV IV", "IV iii ii V", "ii V I vi", "IV iii vi vi", "ii ii V V", "iii vi ii V"],
                 "minor": ["iv v i i", "VI v i i", "iv VII III VI"]},
    "trap soul": {"minor": ["VI v i i", "VI VII i i", "iv v i i", "i i VI VI", "VI VI v i", "i VI iv v", "iv iv i i"], "major": ["IV iii vi vi", "IV IV vi vi", "IV V vi vi"]},
    "new jack swing": {"minor": ["i VII i VII", "VI VII i i", "i VII VI VII", "iv v i i", "i i VI VII"], "dorian": ["i i IV IV", "i VII IV IV", "i i i IV", "i VII i VII"],
                       "major": ["IV V iii vi", "ii iii IV V", "IV iii ii V"]},
    "synth-pop": {"minor": ["VI VII i i", "i VI III VII", "i VII VI VI", "VI VII i III", "i III VII VI", "i VI VII VII", "iv VI i VII"], "major": ["I V ii IV", "I iii IV V", "vi IV I V", "IV V vi iii", "I IV vi V"]},
    "dance pop": {"minor": ["i VII VI VII", "iv VII i VI", "VI VII i i", "i VI VII v", "iv i VII VI", "i III VII iv", "iv VII III VI"], "major": ["vi IV I V", "IV V vi I", "vi V IV V", "ii vi IV V", "IV I V vi"]},
    # house: two or four chords that turn for minutes; minor sevenths moving in parallel; deep house: jazz turns; tech house: one chord; afro house: a minor pair
    "house": {"minor": ["i VII VI VII", "i i iv iv", "VI VII i i", "i iv VII III", "iv v i i", "i VI iv v", "i VII i iv"], "major": ["IV V iii vi", "ii V I vi", "IV iii ii V", "vi IV I V"], "dorian": ["i IV i IV", "i i IV IV"]},
    "deep house": {"minor": ["i iv i iv", "iv v i i", "VI v i i", "i i iv v", "iv VII III VI", "i VI iv v"], "dorian": ["i ii i ii", "i i IV IV", "ii ii i i", "i ii III ii"], "major": ["ii iii IV IV", "IV iii vi vi", "ii V I vi"]},
    "tech house": {"minor": ["i i i i", "i i i VII", "i i VI VII", "i i iv i"], "phrygian": ["i i i bII"]},
    "afro house": {"minor": ["i i VI VI", "i i iv iv", "i VII VI VI", "VI VII i i", "i i VI VII", "i iv i v"], "dorian": ["i i IV IV", "i VII IV IV"]},
}
# Version 48, g-funk: how often each loop comes. Several sources name it: 3; one chord: 2; no source: .7; one source only: .5. The same circle is counted once.
FEW48 = {"dorian": {"i IV i IV": 3, "i i IV IV": 3, "i i i IV": 3, "i i i i": 2, "i VII IV IV": .7, "i VII i IV": .7, "i ii i ii": .5, "i i ii v": .5, "i III IV IV": .5},
         "minor": {"i i iv iv": 3, "iv iv i i": 3, "i iv i iv": 3, "i i i i": 2, "i iv i V": .7, "i VII VI VII": .7, "i i VI V": .7, "i VI i V": .7, "i i iv v": .5, "i iv v v": .5, "i i VI VII": .5,
                   "i VI VII VII": .5, "i VII iv i": .5, "i VII iv iv": .5},
         "major": {"I I IV IV": .5, "I IV I IV": .5, "vi IV I I": .3}}
MAJOR48 = .12                                                                 # and never when one of the last six was major: under one beat in ten
# version 48, house from research: tech house stays on one chord most of the time (guides, and all 8 songs that could be read); afro house has a few more turns, each named
# by one source only, so they come in rarely
HOME48 = {"tech house": ("i i i i", "minor", .6)}
RARE48 = {"afro house": ({"dorian": ["i IV i IV"], "minor": ["i VII VI VII", "i i i i"]}, .2)}
FLAT2 = {"drill": .22}                                                        # how often a genre that is not phrygian by itself goes there
RAISED = [0, 2, 3, 5, 7, 8, 11]                                               # harmonic minor: the big V of a minor beat


def degrees(loop):
    return [DEG[x.lower()] for x in loop.split()]


def raised(loop, minor=True):
    """Which bars play the scale with the raised seventh."""
    return [minor and x == "V" for x in loop.split()]


def _key(loop):
    """The loop as a circle: the same chords started somewhere else are the same loop."""
    d = loop.split()
    return min(tuple(d[i:] + d[:i]) for i in range(len(d)))


def like(a, b):
    """How alike two loops sound, 0-1."""
    if _key(a) == _key(b):
        return 1.0
    x, y = degrees(a), degrees(b)
    here = sum(p == q for p, q in zip(x, y)) / max(len(x), len(y))
    return .7 * here + .2 * (set(x) == set(y)) + .1 * (x[:2] == y[:2])


def pick(genre, scale, seed, recent=(), asked=False, style="", few=False):
    """-> (loop, scale) or None. asked: the scale is his (the key or his Mixer): only that one."""
    import tuning
    own = tuning.over("chords", style, STYLE_BOOK.get(style)) if style else None
    book = own or tuning.over("chords", genre, BOOK.get(genre))
    if not book:
        return None
    r = random.Random(f"{seed}:chords")
    want = {"harmonic": "minor", "mixolydian": None}.get(scale, scale)
    if own and tuning.now() >= 48 and not any(tuning.changed(f"chords.{k}", style) for k in own):   # (loops set by hand stay)
        r48 = random.Random(f"{seed}:chords48")
        home, scale_, share = HOME48.get(style, ("", "", 0))
        if home and (not asked or want == scale_):
            if r48.random() < share:
                return home, scale_ if not asked else scale
            own = {k: [x for x in v if x != home] for k, v in own.items()}
        rare, share = RARE48.get(style, ({}, 0))
        if rare and r48.random() < share:
            new = [(x, k) for k, v in rare.items() if not asked or k == want for x in v if x not in list(recent)[:3]]
            if new:
                x, k = r48.choice(new)
                return x, scale if asked else k
        book = own
    if own and not asked:                                                     # the style's own colour: its first scale most of the time
        ks = list(own)
        want = scale = r.choices(ks, [3.0] + [1.0] * (len(ks) - 1))[0]
    elif own and want not in own:
        book = BOOK.get(genre) or {}
    if not own and not asked and want == "minor" and r.random() < FLAT2.get(genre, 0):
        want = scale = "phrygian"
    pool = list(book.get(want) or ())
    if scale == "harmonic":                                                   # its own seventh is the raised one: chords that need the other one stay out
        pool = [x for x in pool if not {"VII", "III", "v"} & set(x.split())]
    if not pool:
        return None
    last = [x for x in recent if x][:6]
    def far(x):
        return max([like(x, y) * (1 - .1 * i) for i, y in enumerate(last)] or [0.0])
    if few and tuning.now() >= 48 and scale in FEW48 and not own:
        if not asked and few != "key" and r.random() < MAJOR48 and not any(x in FEW48["major"] for x in last):
            scale = "major"
        page = FEW48[scale]
        ok = [x for x in page if far(x) < .75] or list(page)
        ks = [_key(x) for x in ok]
        return r.choices(ok, [page[x] / ks.count(k) for x, k in zip(ok, ks)])[0], scale
    if few:                                                                   # g-funk from version 41: a groove that stays put. Of seven real songs two had one chord, three two, two three, none four
        pool += [x for x in ("i i i i",) if x not in pool]
        size = lambda x: len(set(x.split()))
        if tuning.now() >= 43:                                                # (and four chords never: a groove that stays put is the genre)
            pool = [x for x in pool if size(x) <= 3] or pool
        ok = [x for x in pool if far(x) < .75] or pool
        n_ = [size(x) for x in ok]
        return r.choices(ok, [{1: 2.0, 2: 5.0, 3: 2.0}.get(k, .5) / n_.count(k) for k in n_])[0], scale
    r.shuffle(pool)
    pool.sort(key=lambda x: round(far(x), 1))
    n = max(1, sum(far(x) < .75 for x in pool)) if last else len(pool)
    return r.choice(pool[:max(1, min(n, max(3, len(pool) // 2)))] if last else pool), scale


def say(loop, major):
    n = len(set(loop.split()))
    d = loop.split()
    slow = any(a == b for a, b in zip(d, d[1:]))
    return f"{' - '.join(d)} ({n} chord{'s' if n > 1 else ''}{', given time to ring' if slow and n > 1 else ', it stays home' if n == 1 else ''})"
