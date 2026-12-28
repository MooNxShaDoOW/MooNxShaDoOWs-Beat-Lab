"""Why a beat is the way it is: one or two sentences for its report, only from what was really used.

What isn't certain is left out: a beat without such a fact has no line. The app and the Word report know these sentences
in every language (i18n.js WHY_SAYS, report_to_word.py _TR), so a new one belongs there too."""
import club_form
import composer as C
import genre_instruments as GI
import genre_ways
import styles


def _form(S, name):
    """The reason for a form of its own; a form somebody asked for needs none."""
    R, words = C.clean_rules((getattr(S, "prefs", None) or {}).get("rules") or {}), getattr(S, "words", "") or ""
    k = getattr(S, "form", "")
    if k == "no hook" and R.get("hooks") is None:
        return f"No hook: many {name} songs have none."
    if k == "hook first" and (S.replay or {}).get("verse_bars") != 0 and not genre_ways.FIRST.search(words):
        return f"The hook comes first: many {name} songs start with it."
    if k == "club" and not R.get("club") and not club_form.asked(words):
        return f"Drums alone at the start and the end: a DJ can mix {name} in and out there."
    return ""


def _tempo(S, name, edited):
    R = S.replay or {}
    if R.get("bpm") or R.get("follow"):                                       # asked for, or the linked song's: the report says so already
        return ""
    if C.clean_rules((getattr(S, "prefs", None) or {}).get("rules") or {}).get("bpm"):
        return "" if edited else f"{S.bpm:.0f} BPM: the tempo you chose."
    lo, hi = styles.dna(S.genre, (S.design or {}).get("style") or "").get("bpm") or (0, 0)      # (the genre's whole range, not the half this beat drew from)
    return f"{S.bpm:.0f} BPM: the usual tempo of {name} is {lo:.0f} to {hi:.0f}." if lo <= round(S.bpm) <= hi else ""


def _tune(S, name):
    i = (S.inst or {}).get("lead")
    if not i or not S.notes.get("lead") or C.mix_gains(S).get("lead", 1) <= 0:
        return ""
    says = GI.NAMES.get(i) or {"cowbell808": "cowbell"}.get(i) or C.shown(i, False).replace("_", " ")
    if C.his_pick(S, "lead", i):
        return f"The tune: {says}, your choice."
    D = S.dna or {}
    own = list(D.get("lead_pref") or []) + [D.get("lead_force")]              # what the genre's research names; not everything its palette allows
    if (S.replay or {}).get("follow") or i in (D.get("not_inst") or ()) or i not in own and says not in GI.GENRE_INSTRUMENTS.get(S.genre, []):
        return ""
    return f"The tune: {says}, a typical sound of {name}."


def lines(S, edited=None) -> list:
    """The report's line, or nothing."""
    name = (getattr(S, "design", None) or {}).get("style") or S.genre
    said = [x for x in (_form(S, name), _tempo(S, name, edited), _tune(S, name)) if x][:2]
    return ["why: " + " ".join(said)] if said else []
