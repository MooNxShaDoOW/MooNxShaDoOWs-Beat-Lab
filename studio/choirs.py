"""Version 43 - the choir plays where a genre needs it, and nowhere else by itself.

A choir is not a carpet for any beat that lacks one. Dark rap uses it in two ways: as one long distant bed (the phonk family, dark plugg), or as the thing that makes the
hook bigger (drill, trap, modern west coast; far back in trap soul). Everywhere else it plays when it is asked for or turned up in the Mixer. It sings held notes in the background
part, never the tune, never stabs, and it breathes."""
import random

VOICES = ("choir", "choir_aah")                                               # ooh, aah
#  who: (how many beats have one, where it sings). Styles stand for themselves: a style that is not here has none, whatever its genre does
WHERE = {"drill": (.25, "hook"), "uk drill": (.30, "hook"), "ny drill": (.25, "hook"), "chicago drill": (.30, "hook"), "jersey drill": (.20, "hook"),
         "phonk": (.25, "bed"), "drift phonk": (.25, "bed"), "memphis rap": (.25, "bed"), "dark plugg": (.25, "bed"),
         "trap": (.12, "hook"), "trap soul": (.15, "soft"), "modern west coast": (.12, "hook")}
LOUDER = {"hook": 8.0, "bed": 5.0, "soft": 3.0}                                           # dB over an ordinary background
BREATH = .2                                                                   # s


def sings(genre, style, seed, recent=(), weights=None):
    """("choir" or "choir_aah", "bed" or "hook") for a beat that has one, else ("", "")."""
    share, where = WHERE.get(style or genre, (0, ""))
    r = random.Random(f"{seed or 1}:{style or genre}:choir")
    if r.random() >= share:
        return "", ""
    if any(set(VOICES) & set(((x or {}).get("inst") or {}).values()) for x in list(recent or ())[:2]):   # not beat after beat
        return "", ""
    w = {k: float(v) if isinstance(v, (int, float)) else 1.0 for k, v in (weights or {}).items()}
    if any(v > 1 for v in w.values()):                                        # another background is wanted
        return "", ""
    can = [v for v in VOICES if w.get(v, 1) > 0]
    if not can:
        return "", ""
    first = "choir_aah" if where != "bed" else "choir"                       # open mouths lift a hook, closed ones lie further back
    return (first if first in can and r.random() < .7 else r.choice(can)), where


def settle(S) -> str:
    """The choir's notes: in the hooks only where that is its job (a part that would be left alone keeps it), and a breath every second bar. -> a line for the report."""
    where = getattr(S, "choir", "") or ""
    if not where or S.inst.get("pad") not in VOICES or not S.notes.get("pad"):
        return ""
    bar, notes = S.bar_s, S.notes["pad"]
    if where != "bed":
        keep = []
        for name, a, long in S.sections:
            b = a + long
            mine = [n for n in notes if a * bar - .05 <= n[0] < b * bar - .05]
            others = sum(any(a * bar - .05 <= n[0] < b * bar - .05 for n in S.notes.get(p) or ()) for p in ("chords", "lead", "counter", "double", "arp"))
            if name.startswith("hook") or others < 2:
                keep += mine
        notes = keep
    out = []
    for n in notes:
        end = (n[0] + n[2]) / bar
        near = round(end / 2) * 2
        if n[2] > 1.2 and abs(end - near) * bar < .3:                         # the phrase ends here: air
            n = (*n[:2], max(.6, near * bar - BREATH - n[0]), *n[3:])
        out.append(n)
    S.notes["pad"] = out
    if not out:
        return ""
    return "a quiet choir far behind" if where == "bed" else "a choir lifts the hooks"
