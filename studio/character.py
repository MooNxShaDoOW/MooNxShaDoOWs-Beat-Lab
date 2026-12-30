"""The producer's character of a beat (version 49; Mixer - Sound & feel): minimal, hard, melodic or old-school. Off = nothing here is used.

It only leans on choices a genre has anyway: how full the arrangement is, how long the tune, which of the genre's own kick lines, sounds and song shapes come
more often. It brings no new sound, tempo or pattern, and a genre whose own data gives a character nothing to work with doesn't offer it (basis()).
What somebody sets in the Mixer wins over all of it."""
import random

FROM = 49
NAMES = {"minimal": "minimal", "hard": "hard", "melodic": "melodic", "oldschool": "old-school"}
SAYS = {"minimal": "few parts, a short tune, a light kick", "hard": "punchier drums, a fuller kick, the harder ones of the genre's own sounds",
        "melodic": "a longer tune and more parts around it", "oldschool": "the older sounds and habits this music has"}
WHY = {"full": "its songs are full and dense", "short": "its melodies are short on purpose", "soft": "this music hits softly",
       "already": "this music is old-school already", "new": "we know no older sound of it"}
# from what genre_dna.py and styles.py say about them ("soft", "laid-back", "smooth"; "one simple riff", "stabs instead of a long melody")
SOFT = ("r&b", "neo soul", "trap soul", "lo-fi", "jazzhop", "jazz rap", "g-funk", "pluggnb", "deep house", "afro house", "pop", "synth-pop")
SHORT = ("jersey club", "new orleans bounce", "brazilian phonk")
ALREADY = ("g-funk", "crunk", "new jack swing", "memphis rap")
# older sounds out of the genre's own palette (instrument_book.py: "90s r&b"; genre_dna.py: "sampled-feeling jazz/soul keys")
_SAMPLED = ("piano", "upright_piano", "epiano", "wurli", "organ", "organ_soft", "trumpet", "trumpet_muted", "trombone", "horn", "guitar_hollow", "upright_bass", "bass_guitar")
OLD = {"r&b": ("fm_piano", "epiano_bell", "tenor_sax", "alto_sax", "fm_bass"), "hip hop": _SAMPLED, "boom bap": _SAMPLED, "jazz rap": _SAMPLED, "jazzhop": _SAMPLED,
       "phonk": ("organ", "organ_soft", "dark_keys", "piano", "strings")}
FORMS = {"hard": ("double-hook",), "melodic": ("late-bridge",), "oldschool": ("three-verse",)}   # song shapes that come more often (composer.FORM_SHAPES)
EXCUSED = {"minimal": (-1, ("hook", "verse", "lead", "kicks", "hats", "bass", "evolve")), "hard": (1, ("kicks", "bass")), "melodic": (1, ("lead", "hook", "verse"))}


def _allowed(genre, style):
    import composer as C
    import styles as STY
    own = (STY.at(style, genre) or {}).get("dens") or C.DENSITY
    return [k for k in C.DENSITY if k in own]


def basis(genre, style="") -> dict:
    """{character: "" when it is offered here, else why not}"""
    import styles as STY
    style = "" if style in STY.OLD else style
    me, D, full = style or genre, STY.dna(genre, style or ""), _allowed(genre, style)
    return {"minimal": "" if full[0] in ("sparse", "light") else WHY["full"], "hard": WHY["soft"] if me in SOFT else "",
            "melodic": "" if "full" in full and (D.get("motif_notes") or {"hook": (0, 9)})["hook"][1] >= 6 and me not in SHORT else WHY["short"],
            "oldschool": "" if me in OLD else WHY["already" if me in ALREADY else "new"]}


def of(asked, variety, genre, style="", plan=None, follow=None):
    """-> (the character of this beat or "", why the one asked for isn't used)"""
    if asked not in NAMES or (variety or 1) < FROM or plan or follow:
        return "", ""
    why = basis(genre, style)[asked]
    return ("", why) if why else (asked, "")


def feel(me, F):
    """The Mixer's own choices this character stands on, under what somebody chose himself."""
    return {"punch": "hard", **F} if me == "hard" else F


def layers(me, genre, style, seed):
    """How full: the lower or the upper end of what the genre allows; None = as always."""
    if me not in ("minimal", "melodic"):
        return None
    k = _allowed(genre, style)[::1 if me == "minimal" else -1]
    return random.Random(f"{seed or 1}:character").choice(k[:1] * 2 + k[1:2] if len(k) > 2 else k[:1])


def notes(me, lo_hi):
    """How many notes the tune has: the lower or the upper third of the genre's range."""
    lo, hi = lo_hi
    return (lo, lo + (hi - lo) // 3) if me == "minimal" else (hi - (hi - lo) // 3, hi) if me == "melodic" else (lo, hi)


def likes(me, genre, style, x):
    """How much likelier one of the genre's own sounds is."""
    if me == "hard":
        import genre_instruments as GI
        w = (GI.FEEL.get(x) or "").split()
        return 2.5 if "hard" in w else .6 if "soft" in w else 1.0
    return 4.0 if me == "oldschool" and x in OLD.get(style or genre, ()) else 1.0


def drums(me, G):
    """The genre's two kick lines, the hook's and the lighter one of the verse: a hard beat has the first one everywhere, a minimal beat the second."""
    a, b = (("kick_verse", "kick"), ("verse_turn", "kick_turn")) if me == "hard" else (("kick", "kick_verse"), ("kick_turn", "verse_turn"))
    if me not in ("hard", "minimal") or not G.get("kick_verse"):
        return G
    G = {**G, a[0]: G[a[1]], **({b[0]: G[b[1]]} if G.get(b[1]) else {})}
    if me == "minimal":
        G.update(rolls=list(G.get("rolls") or ())[:1], fill_every=4)
    return G


def share(me, what, base):
    """The share of beats with a form of their own (genre_ways.py)."""
    return min(1.0, base * 1.5) if (me, what) in (("minimal", "no hook"), ("hard", "hook first")) else base


def excused(S, marks, measured, ranges):
    """The team's marks: few parts are what a minimal beat is, more tune what a melodic one is. Too much of the opposite still counts."""
    way, what = EXCUSED.get(getattr(S, "character", ""), (0, ()))
    for k in what:
        if k in marks and (k not in ranges or (measured[k] < ranges[k][0] if way < 0 else measured[k] > ranges[k][1])):
            marks[k] = max(marks[k], .8)
    return marks


def say(me):
    return f"producer character: {NAMES[me]} - {SAYS[me]}"
