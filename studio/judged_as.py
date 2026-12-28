"""A style is judged as itself (version 48). The listening model knows eleven genre words and no style's name: a jersey club beat was asked whether it sounds like trap,
"heard" as plugg and got 5/10. Here the ear is the style's own real songs (logs/style_library.json): is the beat about as close to them as to the songs of any other genre?

Measured on the library itself: of 167 real songs held against their own style (the song itself left out) 3 % fall under FAR and 10 % under NEAR; held against the styles of
another genre 82 % fall under FAR and 94 % under NEAR. A style with fewer than FEW songs isn't compared at all.

A main genre is held against its records without their singers and, except for lo-fi and house, against official instrumentals too
(genre_ears.json: numbers, no sound), and only against the other main genres: next to whole songs every
instrumental leans to the styles nobody sings on. The genre words named 34 of 91 such records right. Here 7 % of 153 records fall under the first of MAIN and 3 % under
the second; held against a wrong genre 72 % and 57 % do.

A style is heard with two ears, half and half. One is its own songs; they have a singer and a beat has none, so every beat leaned to the styles nobody sings on (25 of 36
beats marked down were "jazzhop"): those songs are moved half of the way from the records with a singer to the ones without. The other is its main genre's records
without their singers. Of the real records without a singer 82 % (one ear: 55 %) are taken for a style of their own genre, 17 % (13 %) for one of another genre.
Deep house and afro house were counted among the songs nobody sings on, but most of theirs have a singer: 151 of 153 records of other genres are still told apart from them."""
import json
import os

import numpy as np

FEW = 5                                                                       # real songs a style needs before anybody is measured against them
TOP = 3                                                                       # the three closest songs speak for a style
MAIN = (-.066, -.097)
EARS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "genre_ears.json")
_MAIN = {}
NOBODY_SINGS = {"jazzhop", "house", "tech house", "lo-fi", "drift phonk", "brazilian phonk", "synth-pop"}   # little or no voice in these songs as it is
BARE = .5                                                                     # how far the other styles' songs are moved
NEAR, FAR = -.06, -.12                                                        # how much closer another genre may be: fine down to the first, "not quite" down to the second


def _records():
    """{main genre: its records' fingerprints}, read once."""
    if not _MAIN:
        import style_refs as SR
        try:
            with open(EARS, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            d = {}
        for g, v in d.items():
            L = [np.asarray(SR.unpack(x), dtype=np.float64) for x in v]
            _MAIN[g] = [e / (np.linalg.norm(e) + 1e-9) for e in L if e.size]
    return _MAIN


def _songs(name):
    import aims
    out = []
    for x in aims.style_refs(name):
        e = np.asarray(x.get("emb") or (), dtype=np.float64)
        if e.size:
            out.append(e / (np.linalg.norm(e) + 1e-9))
    return out


def _no_singer():
    """The way from a genre's songs with a singer to its records without one, the same in every genre (they agree .77 to .89)."""
    d = [np.mean(v, 0) - np.mean(w, 0) for g, v in _records().items() if g not in NOBODY_SINGS and len(v) >= FEW for w in [_songs(g)] if len(w) >= FEW]
    return np.mean(d, 0) if d else None


def _bare(name, way):
    """A style's songs as they would sound without the singer."""
    L = _songs(name)
    if way is None or name in NOBODY_SINGS:
        return L
    return [e / (np.linalg.norm(e) + 1e-9) for e in (x + BARE * way for x in L)]


def _names():
    import os
    import aims
    import style_refs as SR
    return [k for k, v in (SR.load(os.path.join(os.path.dirname(aims.LIB), "style_library.json")) or {}).items() if isinstance(v, dict)]


def _parent(name):
    import styles
    return (styles.STYLES.get(name) or {}).get("parent", name)


def near(emb, songs):
    """How close a beat is to a group of songs: its three closest."""
    e = np.asarray(emb, dtype=np.float64)
    e = e / (np.linalg.norm(e) + 1e-9)
    s = sorted((float(e @ x) for x in songs if len(x) == len(e)), reverse=True)[:TOP]
    return sum(s) / len(s) if len(s) == TOP else None


def closest(emb, leave_out=()):
    """[(main genre, how close)], the closest first: whose records an instrumental sounds like. Of 161 records held against all the others it names 107 right
    (house 8 of 8) and has the right one among its first two for 133; the listening model's own genre words named 34 of 91."""
    try:
        out = [(g, near(emb, v)) for g, v in _records().items() if g not in leave_out and len(v) >= FEW]
        return sorted([(g, c) for g, c in out if c is not None], key=lambda x: -x[1])
    except Exception:
        return []


def heard(emb, style):
    """{"gap": own closeness minus the closest other genre's, "own", "other", "name", "top", "lines"}, or None: nothing to compare with."""
    try:
        main = _records() if style in _records() and _parent(style) == style else {}   # (house lives in pop as a style: its own whole songs hear it better)
        way = None if main else _no_singer()
        mine = main.get(style) or _bare(style, way)
        if len(mine) < FEW:
            return None
        own, rest = near(emb, mine), {}
        for k in main or _names():
            if k != style if main else _parent(k) != _parent(style):          # (a style's genre and that genre's other styles are its family)
                L = main.get(k) or _bare(k, way)
                v = near(emb, L) if len(L) >= FEW else None
                if v is not None:
                    rest[k] = v
        if own is None or not rest:
            return None
        name = max(rest, key=rest.get)
        out = {"gap": own - rest[name], "own": own, "other": rest[name], "name": name, "lines": MAIN if main else (NEAR, FAR), "top": sorted([(style, own)] + list(rest.items()), key=lambda x: -x[1])[:3]}
        return out if main else _both(emb, style, out)
    except Exception:
        return None


def _both(emb, style, one):
    """The style's own ear and its main genre's, half and half; the words come from the one that is less sure."""
    g = "house" if "house" in style.split() else _parent(style)
    rec = _records()
    if g not in rec or len(rec[g]) < FEW:
        return one
    mine = near(emb, rec[g])
    rest = {k: v for k, v in ((k, near(emb, L)) for k, L in rec.items() if k != g and len(L) >= FEW) if v is not None}
    if mine is None or not rest:
        return one
    name = max(rest, key=rest.get)
    gap = (mine - rest[name]) * NEAR / MAIN[0]                                # in the style ear's measure
    words = {"own": mine, "other": rest[name], "name": name} if gap < one["gap"] else {}
    return {**one, **words, "gap": (one["gap"] + gap) / 2}


def asks(r, mode, state, ref_path=None) -> str:
    """The style or main genre this beat is judged as, or '' (an older beat, a remix, a beat like a song)."""
    if mode != "beat" or ref_path or int((r or {}).get("variety") or 0) < 48:
        return ""
    g = ((r or {}).get("dna") or {}).get("genre") or ""
    return state.get("style") or (g if g in _records() and _parent(g) == g else "")


def mark(h) -> float:
    """What the comparison is worth, in the place of the genre words' 0.5 - 1.3. Nothing to compare with: the middle."""
    if h is None:
        return .9
    zero = 1.5 * h["lines"][1]
    return .5 + .8 * float(np.clip((h["gap"] - zero) / -zero, 0, 1))


def say(h, style, problems, works, lines, tips):
    """The finding in the critic's own words. -> what the score loses for a near miss (share of the genre's weight)."""
    if h is None:
        return 0.0
    n = f"({style} {h['own'] * 100:.0f}% vs {h['name']} {h['other'] * 100:.0f}%)"
    if h["gap"] >= 0:
        works.append(f"it clearly sounds like {style}")
    elif h["gap"] >= h["lines"][0]:
        lines.append(f"asked for {style}: close {n}")
    elif h["gap"] >= h["lines"][1]:
        problems.append(("vibe_partial", f"NOT QUITE {style.upper()} - it leans towards {h['name']} {n}."))
        return .2
    else:
        problems.append(("vibe", f"WRONG VIBE - asked for {style}, but it sounds more like {h['name']} {n}."))
        tips.append(f"Change my last beat -> Another take, or set {style}'s signature instruments to Always in the Mixer")
    return 0.0
