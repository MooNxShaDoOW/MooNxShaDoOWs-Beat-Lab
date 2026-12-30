"""Version 68 - a mood is in the music, not only in the touch.

Counted before: fourteen moods on the same beats gave the same key, the same chords, the same tune, the same speed and the same instruments; only the touch moved by a few percent.
What listeners go by (listening studies agree): major or minor first, then the speed, then how high it lies, how loud and how it is said; brightness is the weakest of all. Most of these
genres are minor anyway, so there sad and dark need the other levers: sad has richer chords, a piano or a guitar, room and quiet drums; dark has one or two bare chords, half steps, a low
line, bells and strings (producer guides agree on both).

A mood only chooses among what the genre itself does. What the genre never gives up stays (its speed where the speed is the genre, lo-fi's dull top, g-funk's bass, whistle and backbeat), a mood
that does not live in a genre becomes the nearest one that does, and everything somebody set in the Mixer or named in the request wins."""
import random
import re

WORDS = {"sad": "sad", "emotional": "sad", "melancholic": "sad", "dark": "dark", "gritty": "dark", "aggressive": "force", "hard": "force", "energetic": "energy", "hype": "energy", "chill": "ease",
         "smooth": "ease", "happy": "happy", "uplifting": "happy", "bouncy": "bounce", "dreamy": "air", "ambient": "air", "epic": "big", "cinematic": "big", "romantic": "love", "melodic": "tune"}
#   feel: what the Mixer has for it (only where nothing is set there)      pace: which part of the genre's own tempos      up: the tune this much higher      play: instruments that say it
FEEL = {
    "sad": {"scale": ("minor", "dorian"), "feel": {"chords": "7ths", "melody": "sparse", "space": "big", "hat_rolls": "off", "notes_lead": "long", "touch_chords": "soft"}, "pace": (0, .4), "up": -2,
            "play": ("piano", "upright_piano", "grand_piano", "guitar_acoustic", "guitar_hollow", "guitar", "strings", "epiano", "epiano_soft", "tenor_sax", "alto_sax", "synth_pad", "organ_soft")},
    "dark": {"scale": ("phrygian", "harmonic", "minor"), "feel": {"chords": "simple", "melody": "sparse", "tone": "dark"}, "pace": None, "up": -5,
             "play": ("dark_keys", "bell", "strings", "strings_pizz", "strings_stac", "synth_pad", "horn", "organ", "cowbell808", "upright_piano", "talkbox", "synth_lead", "gfunk_whistle")},
    "force": {"scale": ("minor", "phrygian", "harmonic"), "feel": {"chords": "simple", "punch": "hard", "space": "dry", "notes_lead": "short"}, "pace": (.5, 1), "up": 0,
              "play": ("brass_stac", "strings_stac", "dark_keys", "synth_lead", "dist_lead", "supersaw_lead", "square_lead", "horn", "cowbell808", "piano", "supersaw_pad", "organ", "trumpet")},
    "energy": {"scale": None, "feel": {"melody": "busy", "punch": "hard", "notes_chords": "short"}, "pace": (.62, 1), "up": 2,
               "play": ("synth_lead", "supersaw_lead", "pluck", "brass_stac", "chip_lead", "square_lead", "talkbox", "trumpet", "piano", "organ", "guitar", "supersaw_pad")},
    "ease": {"scale": ("dorian", "major", "minor"), "feel": {"chords": "9ths", "melody": "sparse", "tone": "warm", "punch": "soft", "touch_chords": "soft", "touch_lead": "soft"}, "pace": (0, .45), "up": -1,
             "play": ("epiano", "epiano_soft", "wurli", "epiano_trem", "fm_piano", "guitar_hollow", "guitar_acoustic", "analog_pad", "synth_pad", "flute", "tenor_sax", "organ_soft", "glock")},
    "happy": {"scale": ("major", "mixolydian", "dorian", "minor"), "feel": {"tone": "bright", "melody": "normal"}, "pace": (.5, 1), "up": 4,
              "play": ("pluck", "bell", "glock", "piano", "guitar", "chip_lead", "synth_lead", "organ", "epiano", "trumpet", "marimba", "brass_stac", "wurli", "talkbox", "flute")},
    "bounce": {"scale": None, "feel": {"swing": "light", "notes_chords": "short", "notes_lead": "short"}, "pace": (.5, 1), "up": 2,
               "play": ("pluck", "clavinet", "organ", "piano", "bell", "synth_lead", "epiano", "guitar", "marimba", "brass_stac", "chip_lead")},
    "air": {"scale": ("major", "dorian", "minor"), "feel": {"chords": "9ths", "melody": "sparse", "space": "big", "notes_lead": "long", "notes_chords": "long", "touch_lead": "soft", "touch_chords": "soft", "width": "wide"}, "pace": (0, .5), "up": 3,
            "play": ("synth_pad", "analog_pad", "bell", "glock", "epiano_soft", "epiano", "flute", "pluck", "strings", "fm_piano", "guitar_hollow", "supersaw_pad")},
    "big": {"scale": ("minor", "harmonic"), "feel": {"chords": "simple", "space": "big", "width": "wide"}, "pace": None, "up": 0,
            "play": ("strings", "brass_stac", "horn", "strings_stac", "bell", "piano", "grand_piano", "synth_pad", "supersaw_pad", "supersaw_lead", "trumpet", "organ")},
    "love": {"scale": ("major", "dorian", "minor"), "feel": {"chords": "9ths", "tone": "warm", "melody": "sparse", "touch_chords": "soft", "touch_lead": "soft", "hat_rolls": "off"}, "pace": (0, .35), "up": 0,
             "play": ("epiano", "epiano_trem", "fm_piano", "wurli", "guitar_hollow", "guitar_acoustic", "tenor_sax", "strings", "piano", "epiano_soft", "synth_pad", "talkbox", "organ_soft")},
    # happy and sad together are one feeling, bittersweet, and it has two known ways (listeners hear both feelings in either): a light step under minor chords, or a slow one under warm chords
    "sweet": {"scale": ("minor", "dorian"), "feel": {"chords": "7ths", "melody": "normal"}, "pace": (.55, 1), "up": 2,
              "play": ("piano", "epiano", "pluck", "bell", "guitar", "guitar_acoustic", "glock", "organ", "wurli", "flute", "synth_lead", "strings")},
    "bitter": {"scale": ("major", "dorian", "minor"), "feel": {"chords": "7ths", "melody": "sparse", "space": "big", "touch_chords": "soft"}, "pace": (0, .4), "up": 0,
               "play": ("piano", "epiano", "epiano_soft", "guitar_acoustic", "guitar_hollow", "strings", "wurli", "flute", "tenor_sax", "synth_pad", "organ_soft", "grand_piano")},
    "tune": {"scale": None, "feel": {"melody": "busy", "voice": "less"}, "pace": None, "up": 1, "play": ()},
}
#   a mood that does not live there -> the nearest one that does (from the research, genre by genre)
NEAR = {"lo-fi": {"force": "dark", "energy": "bounce", "big": "air"}, "jazzhop": {"force": "bounce", "energy": "bounce", "big": "air", "dark": "sad"}, "trap soul": {"force": "dark", "energy": "tune", "happy": "love", "bounce": "love"},
        "plugg": {"force": "tune", "dark": "air", "big": "air", "energy": "tune"}, "pluggnb": {"force": "tune", "dark": "sad", "energy": "tune", "big": "air"},
        "dark plugg": {"happy": "dark", "ease": "dark", "sad": "dark", "love": "dark", "tune": "dark", "bounce": "dark"}, "phonk": {"happy": "dark", "love": "dark", "bounce": "dark", "tune": "dark"},
        "drift phonk": {"happy": "energy", "love": "dark", "bounce": "energy"}, "memphis rap": {"happy": "dark", "love": "dark"}, "chicago drill": {"happy": "big", "ease": "sad", "love": "sad", "bounce": "energy"},
        "uk drill": {"happy": "bounce"}, "ny drill": {"ease": "love"}, "jersey drill": {"ease": "love", "air": "love", "sad": "tune"}, "drill": {"happy": "tune", "ease": "love"},
        "milwaukee": {"sad": "dark", "ease": "bounce", "air": "bounce"}, "jerk": {"sad": "air", "love": "air", "ease": "air", "big": "energy"}, "detroit": {"air": "sad", "love": "ease"}, "rage": {"ease": "air", "love": "air"},
        "crunk": {"sad": "dark", "ease": "love", "happy": "energy", "air": "dark"}, "new orleans bounce": {"dark": "force", "sad": "tune", "ease": "bounce", "love": "bounce", "air": "bounce"},
        "g-funk": {"big": "dark", "air": "ease"}, "jersey club": {"ease": "tune", "air": "tune"}, "tech house": {"sad": "dark", "ease": "bounce", "air": "dark", "love": "bounce", "big": "energy", "tune": "bounce"},
        "deep house": {"force": "dark", "big": "air", "energy": "bounce"}, "neo soul": {"force": "bounce", "energy": "bounce", "big": "air"}, "new jack swing": {"dark": "energy", "sad": "love", "air": "love", "big": "energy", "ease": "love"},
        "dance pop": {"ease": "love", "air": "love", "force": "energy"}, "r&b": {"force": "dark", "big": "sad"}}
#   its speed is the genre / major lives there although its own page of chords has none / its keys stay as they are
SPEED = {"jersey club", "jersey drill", "tech house", "dance pop", "deep house", "house", "afro house", "milwaukee", "new orleans bounce"}
MAJOR = {"trap", "hip hop", "boom bap", "milwaukee", "jerk", "jersey drill", "new orleans bounce", "modern west coast", "rage", "jazz rap", "plugg", "jersey club", "dance pop", "synth-pop", "house"}
KEEP = {"lo-fi": ("tone", "punch"), "g-funk": ("chords", "swing", "width", "melody", "notes_lead", "voice"), "phonk": ("tone",), "drift phonk": ("tone", "melody"), "rage": ("chords", "space"), "drill": ("chords", "swing"), "uk drill": ("chords", "swing"),
        "ny drill": ("chords", "swing"), "chicago drill": ("chords",), "jersey drill": ("chords", "swing"), "detroit": ("chords",), "milwaukee": ("chords",), "neo soul": ("chords", "swing"), "jazzhop": ("chords",), "trap soul": ("chords",),
        "pluggnb": ("chords",), "new jack swing": ("swing",), "dance pop": ("punch",), "deep house": ("chords", "punch"), "tech house": ("chords", "punch"), "house": ("punch",)}
BRIGHT = ("I V vi IV", "I vi IV V", "IV V vi I", "I IV vi V", "I I IV V", "I IV I V", "IV I V vi", "I iii IV V")
SHOWN = {"sad": "minor, room and quiet drums", "dark": "bare chords, half steps, a low line", "force": "short, hard and dry", "energy": "quicker, a busier line", "ease": "slower, round chords, a soft hand",
         "happy": "brighter chords, a higher tune", "bounce": "short notes, a lighter step", "air": "wide, long notes, much room", "big": "strings and brass, wide", "love": "slow, warm, rich chords", "tune": "the melody leads",
         "sweet": "bittersweet: a light step under minor chords", "bitter": "bittersweet: a slow step under warm chords"}
#   these two cancel each other: a beat can't be both, so the first one said counts
APART = [{"ease", "force"}, {"ease", "energy"}, {"love", "force"}]


def apart(a, b):
    return {WORDS.get(a), WORDS.get(b)} in APART


def opposites():
    """{mood: the moods it doesn't go with}, for the panel and for AI apps"""
    return {a: [b for b in WORDS if apart(a, b)] for a in WORDS if any(apart(a, b) for b in WORDS)}


def guests():
    """{genre or style: the moods that don't live there}: the beat gets the nearest one that does"""
    return {g: [m for m, f in WORDS.items() if f in x] for g, x in NEAR.items()}


def said(words):
    """The mood words that count: two at most, in the order they were said, none that cancels the first."""
    w = re.sub(r"(?i)\bdark (plugg|trap)\b|\bhard(?:style|core)\b|\bmelodic drill\b", " ", str(words or "").lower())
    out = []
    for m in sorted((m for m in WORDS if re.search(rf"\b{m}\b", w)), key=lambda m: re.search(rf"\b{m}\b", w).start()):
        if len(out) < 2 and not any(apart(m, x) for x in out):
            out.append(m)
    return out


def of(words, genre, style=""):
    """The moods in the request as this genre knows them, two at most: ["sad", "tune"]"""
    out = []
    for m in said(words):
        f = WORDS[m]
        f = (NEAR.get(style) or {}).get(f, f) if style in NEAR else (NEAR.get(genre) or {}).get(f, f)
        if f not in out:
            out.append(f)
    if set(out) == {"happy", "sad"}:
        return ["sweet" if out[0] == "happy" else "bitter"]
    return out


#   what would say the opposite
NOT = {"happy": {"dark_keys", "strings", "strings_stac", "horn", "dist_lead"}, "bounce": {"strings", "synth_pad", "dark_keys"}, "energy": {"epiano_soft", "guitar_acoustic", "flute"},
       "dark": {"glock", "marimba", "chip_lead", "guitar_acoustic", "epiano_soft", "pluck", "flute", "clavinet"}, "sad": {"brass_stac", "chip_lead", "square_lead", "marimba", "trumpet", "dist_lead", "supersaw_lead", "clavinet"},
       "ease": {"brass_stac", "strings_stac", "dist_lead", "supersaw_lead", "trumpet", "square_lead"}, "love": {"brass_stac", "strings_stac", "dist_lead", "supersaw_lead", "square_lead", "chip_lead", "dark_keys"},
       "air": {"brass_stac", "strings_stac", "dist_lead", "trumpet", "clavinet"}, "force": {"glock", "flute", "epiano_soft", "marimba", "guitar_acoustic", "epiano", "music_box"}, "big": {"chip_lead", "marimba", "epiano_soft", "clavinet"}}


def _pages(genre, style):
    import progressions as PG
    import tuning
    own = tuning.over("chords", style, PG.STYLE_BOOK.get(style)) if style else None
    return own or tuning.over("chords", genre, PG.BOOK.get(genre)) or {}


def feel(moods, F, genre, style, seed, key=""):
    """The Mixer's settings, the empty ones filled from the moods."""
    if not moods:
        return F
    me = style or genre
    keep, out = set(KEEP.get(me, KEEP.get(genre, ()) if not style else ())), dict(F)
    for m in moods:                                                           # (the first mood said is the first to choose)
        for k, v in FEEL[m]["feel"].items():
            if k not in out and k not in keep:
                out[k] = v
    if "scale" not in F and not key:
        have = set(_pages(genre, style)) | ({"major"} if me in MAJOR else set())
        if "minor" in have:
            have |= {"harmonic"} if genre in ("drill", "trap", "rage") else set()
        r = random.Random(f"{seed or 1}:mood-scale")
        own_ = set(_pages(genre, style))
        for m in moods:
            can = [s for s in FEEL[m]["scale"] or () if s in have and (m == "happy" or s != "major" or "major" in own_)]   # (only a happy beat may be major where the genre rarely is)
            if can:
                own = _pages(genre, style)
                first = can[0] if m in ("happy", "sad", "sweet", "bitter") and (can[0] == "major" or len(own.get(can[0]) or ()) >= 3) else ""   # (a page with one or two loops: the next scale takes turns with it)
                out["scale"] = first or r.choices(can, [3, 2, 1, 1][:len(can)])[0]
                break
    return out


def pace(moods, lo, hi, genre, style=""):
    """The part of the genre's own tempos this mood lives in."""
    p = next((FEEL[m]["pace"] for m in moods if FEEL[m]["pace"]), None)
    if not p or (style or genre) in SPEED or hi - lo < 4:
        return lo, hi
    a, b = lo + (hi - lo) * p[0], lo + (hi - lo) * p[1]
    return (int(round(a)), int(round(b))) if isinstance(lo, int) and isinstance(hi, int) else (a, b)


def height(moods, genre, gf=False):
    """The tune this many notes higher or lower; two moods meet in the middle."""
    if not moods:
        return 0
    n = sum(FEEL[m]["up"] for m in moods) / len(moods)
    return int(round(n / (2 if gf else 1)))


def likes(moods, x):
    """How much rather this instrument of the genre is taken (its own sounds stay the choice, in another order)."""
    k = 1.0
    for m in moods:
        k *= 3.0 if x in FEEL[m]["play"] else .15 if x in NOT.get(m, ()) else 1.0
    return k


def speed(moods, draw, seed):
    """A genre that draws its own tempos: a few draws, the slowest or the quickest of them."""
    p = next((FEEL[m]["pace"] for m in moods if FEEL[m]["pace"]), None)
    ts = [draw(seed + 104729 * k) for k in range(4 if p else 1)]
    return ts[0] if not p else min(ts) if sum(p) < 1 else max(ts)


def _score(loop, moods):
    d = loop.split()
    n, big = len(set(d)), sum(x.isupper() or x[0] in "b" and x[1:].isupper() for x in d) / len(d)
    home = sum(x in ("i", "I") for x in d) / len(d)
    out = 0.0
    for w, m in zip((1.0, .6), moods):
        out += w * {"happy": 2 * big + (d[0] in ("I", "IV", "III")), "sad": .9 * len({"VI", "iv", "III", "VII", "vi", "v"} & set(d)) - 2 * ("bII" in d) - .5 * ("V" in d), "dark": 2 * ("bII" in d) - .6 * n + home + .5 * ("V" in d),
                    "force": -.7 * n + home + ("bII" in d), "energy": .4 * n + ("VII" in d), "ease": 1.2 * bool({"ii", "IV", "iii"} & set(d)) + .2 * n, "bounce": .8 * big + (n <= 3),
                    "air": big + .8 * (any(a == b for a, b in zip(d, d[1:]))), "big": 1.0 * len({"VI", "VII", "III"} & set(d)) - ("bII" in d), "love": 1.2 * bool({"ii", "iii", "IV"} & set(d)) + big, "tune": .3 * n,
                    "sweet": len({"VI", "III", "VII", "IV"} & set(d)) - ("bII" in d) + home * .5, "bitter": 1.0 * len({"vi", "ii", "iii", "iv", "VI"} & set(d)) + ("I" in d or "IV" in d)}[m]
    return out


def loop(moods, pick, scale, seed, recent=()):
    """pick(seed) -> (loop, scale): the genre's own choice asked a few times, and the one that says the mood best."""
    if not moods:
        return pick(seed)
    can = {}
    for k in range(14):
        x = pick(seed + 7919 * k)
        if x:
            can.setdefault(x, k)
    if not can:
        if scale not in ("major", "mixolydian"):
            return None
        r = random.Random(f"{seed}:bright")
        ok = [x for x in BRIGHT if x not in list(recent)[:4]] or list(BRIGHT)
        return r.choice(ok), "major"
    r = random.Random(f"{seed}:mood-loop")
    can = list(can)
    late = list(recent)[:4]
    pts = [_score(x[0], moods) for x in can]
    lo, d = min(pts), max(max(pts) - min(pts), .5)
    return r.choices(can, weights=[6 ** ((p - lo) / d) * (.1 if x[0] in late else 1) for x, p in zip(can, pts)])[0]   # the ones that say it come most, never the same one every time


def band(moods, draw, seed, parts=("chords", "lead")):
    """A genre that puts its own band together is asked twice; the one that says the mood best is taken."""
    A = [draw(seed + 15485863 * k) for k in range(2)]
    says = lambda x: sum(likes(moods, v) for v in ([x.get(p) for p in parts] if isinstance(x, dict) else [x]) if v)
    return max(A, key=says)


def drums(S, moods):
    """A sad or a soft mood has fewer extra hits under it; the backbeat and the kick stay the genre's."""
    if not moods or moods[0] not in SOFT or S.genre in ("house",):
        return 0
    main = [d[0] for d in S.drums if d[1] in ("snare", "clap") and d[2] >= .5]
    n = len(S.drums)
    S.drums = [d for d in S.drums if not (d[1] in ("snare", "clap", "rim") and d[2] < .35 and all(abs(d[0] - m) > .04 for m in main))]
    return n - len(S.drums)


SOFT = ("sad", "ease", "love", "air", "bitter")                                         # quiet on purpose: "not much bite" is no fault of theirs


def set_by_hand(F, bpm, key, inst):
    """The settings of this beat that somebody chose: ["bpm", "key", "melody", ...]"""
    turned = any(v not in (1, 1.0, None) for r in ("lead", "chords") for v in ((inst or {}).get(r) or {}).values()) if isinstance(inst, dict) else False
    return sorted(set(F or ()) | ({"bpm"} if bpm else set()) | ({"key"} if key else set()) | ({"instruments"} if turned else set()))


def signs(S, moods=None):
    """What a listener goes by, read from the finished notes: [(sign, is it there)]. The listening model can't do this (a happy trap was "epic" to it, a sad g-funk "happy")."""
    out, own = [], set(getattr(S, "mood_set", None) or ())                     # (what was set by hand is no business of the mood's)
    ways = {sum(FEEL[m]["pace"]) < 1 for m in moods or getattr(S, "mood_is", None) or () if FEEL[m]["pace"]}
    for m in moods or getattr(S, "mood_is", None) or ():
        ch = [(sc[(d + 2) % 7] - sc[d % 7]) % 12 == 4 for d, sc in S.chords]
        big, minor = sum(ch) / max(1, len(ch)), str(S.key).endswith("m")
        if own & {"key", "scale"}:
            pass
        elif m in ("sad", "dark", "force"):
            out.append(("a minor key", minor))
        elif m == "happy":
            out.append(("a major key or bright chords", not minor or big >= .3))
        elif m in ("sweet", "bitter"):
            out.append(("bright and minor chords together", .2 <= big <= .85))
        lo_hi = getattr(S, "mood_pace", None)
        if lo_hi and "bpm" not in own and len(ways) == 1 and FEEL[m]["pace"]:
            mid = sum(lo_hi) / 2
            slow, at = sum(FEEL[m]["pace"]) < 1, S.felt if S.felt >= .8 * lo_hi[0] else S.bpm            # (some genres are written at the double count)
            out.append(("slower than the genre's middle" if slow else "quicker than the genre's middle", at <= mid + .6 if slow else at >= mid - .6))
        keep = KEEP.get((getattr(S, "design", None) or {}).get("style") or S.genre, KEEP.get(S.genre, ()))
        want = FEEL[m]["feel"].get("melody")
        L = S.notes.get("lead") or []
        if L and want in ("sparse", "busy") and "melody" not in keep and "melody" not in own and S.genre != "g-funk":
            per = len(L) / max(1e-6, S.duration) * 240.0 / S.felt             # notes in a bar people count
            out.append(("a tune with room" if want == "sparse" else "a tune that moves", per <= 2.6 if want == "sparse" else per >= 1.2))
        band_ = [S.inst.get(p) for p in ("chords", "lead", "counter", "pad") if S.inst.get(p)]
        if FEEL[m]["play"] and "instruments" not in own:
            out.append(("instruments that say it", any(x in FEEL[m]["play"] for x in band_) and not (S.inst.get("chords") in NOT.get(m, ()) and S.inst.get("lead") in NOT.get(m, ()))))
    return list(dict(out).items())


def heard(S):
    """(share of the signs that are there, the judges' words)"""
    s = signs(S)
    if not s:
        return 1.0, ""
    yes, no = [n for n, ok in s if ok], [n for n, ok in s if not ok]
    return len(yes) / len(s), f"the mood ({' and '.join(SHOWN[m] for m in S.mood_is)}): {len(yes)} of {len(s)} signs there: {', '.join(yes)}" + (f"; missing: {', '.join(no)}" if no else "") + (f"; kept as it was set: {', '.join(k.replace('_', ' ') for k in own)}" if (own := (getattr(S, "mood_set", None) or [])[:6]) else "")


def say(moods):
    return "the mood: " + " and ".join(SHOWN[m] for m in moods) if moods else ""
