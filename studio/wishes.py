"""What a sentence leaves out or fixes (23 Dec 2026): "no drums", "without hooks", "no piano", "2 minutes long", "no tag".

Found by testing the studio like a stranger: these words were ignored - and "no piano" even ADDED a piano, because the word was there.
Each wish becomes the same setting the Mixer has, for this request only (his saved Mixer settings stay as they are)."""
import re

DRUMS = ["crash", "hats", "kick", "perc", "snare"]
PARTS = [(r"drums?|percussion and drums|beat drums", DRUMS, "no drums"),
         (r"hi-?\s?hats?|hats?", ["hats"], "no hi-hats"), (r"kicks?|kick drums?", ["kick"], "no kick"), (r"snares?|claps?", ["snare"], "no snare"),
         (r"percussion|percs?", ["perc"], "no percussion"), (r"cymbals?|crash(?:es)?", ["crash"], "no cymbals"),
         (r"bass(?:es)?|bassline|bass line", ["bass"], "no bass"),
         (r"melody|melodies|lead|lead melody", ["counter", "lead"], "no melody"), (r"pads?", ["pad"], "no pad"),
         (r"arps?|arpeggios?|arpeggio", ["arp"], "no arp"), (r"chords?", ["chords", "double"], "no chords")]
FAMILY = {"piano": ("piano", "grand_piano", "upright_piano", "dark_keys", "fm_piano", "toy_piano"), "guitar": ("guitar", "guitar_acoustic", "nylon_guitar", "guitar_hollow", "guitar_rock", "wah_guitar"),
          "strings": ("strings", "strings_stac", "strings_trem", "strings_pizz"), "organ": ("organ", "organ_soft", "pipe_organ"),
          "brass_stac": ("brass_stac", "brass_stab", "trumpet", "trumpet_muted", "trombone", "horn", "tuba"),
          "alto_sax": ("alto_sax", "tenor_sax", "bari_sax", "saxello"), "epiano": ("epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli"),
          "choir": ("choir", "choir_aah"), "bell": ("bell", "tubular_bells", "hand_chimes", "glock", "music_box", "celesta"),
          "flute": ("flute", "pan_flute", "ney", "ocarina"), "synth_lead": ("synth_lead", "square_lead", "supersaw_lead", "dist_lead", "chip_lead"),
          "supersaw_lead": ("supersaw_lead", "supersaw_pad")}
NO = r"(?:without|with no|with zero|no|minus|remove|leave out|skip)"
LINK = r"(\s*(?:,|and|or|nor|&|\+)\s*(?:no\s+|without\s+|any\s+|a\s+|an\s+|the\s+)*)"
NUM = {"one": 1, "a": 1, "single": 1, "two": 2, "three": 3, "four": 4, "half": 0.5}
MIN_LEN, MAX_LEN = 120.0, 600.0
ROLES = ("chords", "lead", "counter", "pad", "double", "arp")


def _things(words) -> list:
    """[(pattern, what it does)], the longest names first."""
    out = [(rx, ("mute", ps, say)) for rx, ps, say in PARTS]
    out += [(r"808s?|808 bass", ("no808", None, "no 808 (a bass guitar plays instead)")),
            (r"hooks?|chorus(?:es)?", ("rule", {"hooks": 0}, "no hooks")), (r"intro", ("rule", {"intro": False}, "no intro")),
            (r"outro", ("rule", {"outro": False}, "no outro")), (r"bridges?", ("rule", {"bridge": False}, "no bridge")),
            (r"(?:producer\s+|voice\s+)?tags?", ("tag", None, "no producer tag"))]
    for w, inst in (words or {}).items():
        if w not in ("pad", "vocal", "synth pad"):
            out.append((re.escape(w) + ("" if w.endswith("s") else "s?"), ("inst", inst, f"no {w}")))
    return sorted(out, key=lambda x: -len(x[0]))


def read(text, words=None) -> dict:
    """{"prefs": the Mixer settings these words mean, "text": the sentence without them, "said": what was understood}"""
    t = str(text or "")
    links = re.findall(r"https?://\S+", t)
    for i, u in enumerate(links):
        t = t.replace(u, f"\x00{i}\x00", 1)
    pf, said, th = {"inst": {}, "mute": [], "rules": {}}, [], _things(words)

    def take(act):
        kind, what, say = act
        if kind == "mute":
            pf["mute"] = sorted(set(pf["mute"]) | set(what))
        elif kind == "rule":
            pf["rules"].update(what)
        elif kind == "tag":
            pf["no_tag"] = True
        elif kind == "no808":
            pf["inst"]["bass"] = {"808": 0.0, "bass_guitar": 3.0}
        else:
            for role in ROLES:
                pf["inst"].setdefault(role, {}).update({x: 0.0 for x in FAMILY.get(what, (what,))})
        if say not in said:
            said.append(say)

    def one(s):
        """The thing named at the start of s -> (its length, what it does)."""
        for rx, act in th:
            m = re.match(rf"(?i)(?:{rx})(?![\w-])", s)
            if m:
                return m.end(), act
        return 0, None
    if re.search(r"(?i)\bdrumless\b", t):
        take(("mute", DRUMS, "no drums"))
        t = re.sub(r"(?i)\bdrumless\b", " ", t)
    if re.search(r"(?i)\bhookless\b", t):
        take(("rule", {"hooks": 0}, "no hooks"))
        t = re.sub(r"(?i)\bhookless\b", " ", t)
    pos = 0
    while True:
        m = re.compile(rf"(?i)(?<![\w-]){NO}\s+(?:any\s+|a\s+|an\s+|the\s+)?").search(t, pos)
        if not m:
            break
        n, act = one(t[m.end():])
        if not act:
            pos = m.end()
            continue
        take(act)
        end = m.end() + n
        while True:                                                           # "no drums, bass or piano"
            j = re.match("(?i)" + LINK, t[end:])
            # a comma alone starts something new ("no drums, piano"): the next thing is left out only after or / nor / no / without
            if not j or not re.search(r"(?i)\b(?:or|nor|no|without)\b", j.group(0)) and not re.search(r"(?i)^[^.;]*\bor\b", t[end:]):
                break
            n, act = one(t[end + j.end():])
            if not act:
                break
            take(act)
            end += j.end() + n
        t = t[:m.start()] + " " + t[end:]
        pos = m.start()
    m = re.search(r"(?i)(?<![\w-])(one|two|three|four|[1-4]|single)\s+(?:hooks?|chorus(?:es)?)\b", t)
    if m and "hooks" not in pf["rules"]:
        pf["rules"]["hooks"] = int(NUM.get(m.group(1).lower()) or m.group(1))
        said.append(f"{pf['rules']['hooks']} hook{'s' if pf['rules']['hooks'] > 1 else ''}")
        t = t[:m.start()] + " " + t[m.end():]
    t = re.sub(r"(?i)\b(\d+|one|two|three|four)\s+and\s+a\s+half\s+(?=min)", lambda h: f"{float(NUM.get(h.group(1).lower()) or h.group(1)) + 0.5} ", t)
    ln, m = None, re.search(r"(?i)(?<![\w:.@-])(?<!\bin )(?<!\bat )(?<!\bafter )(?<!\bfirst )(?<!\blast )(?<!\bevery )(\d{1,2}:[0-5]\d|\d+(?:\.\d+)?|one|two|three|four)[\s-]*"
                            r"(minutes?|mins?|seconds?|secs?|long)\b(?:\s+(?:and\s+)?(a half|\d{1,2}\s*(?:seconds?|secs?)))?(?:[\s-]*long)?", t)
    if m:
        a, unit, more = m.group(1).lower(), m.group(2).lower(), (m.group(3) or "").lower()
        if ":" in a:
            ln = int(a.split(":")[0]) * 60 + int(a.split(":")[1])
        elif unit != "long":
            ln = float(NUM.get(a) or a) * (60 if unit.startswith("min") else 1) + (30 if "half" in more else int(re.match(r"\d+", more).group(0)) if more else 0)
        if ln and 1 <= ln <= 7200:
            use = max(MIN_LEN, min(MAX_LEN, ln))
            pf["rules"]["length"] = use
            said.append(f"{int(use) // 60}:{int(use) % 60:02d} long" + ("" if use == ln else f" (you asked for {int(ln) // 60}:{int(ln) % 60:02d}; beats go from 2:00 to 10:00)"))
            t = t[:m.start()] + " " + t[m.end():]
    if not said:
        return {"prefs": {}, "text": str(text or ""), "said": []}
    for i, u in enumerate(links):
        t = t.replace(f"\x00{i}\x00", u)
    t = re.sub(r"\s+([,.;])", r"\1", re.sub(r"\s+", " ", t))
    t = re.sub(r"(?:\s*,)+", ",", t).strip(" ,;")
    t = re.sub(r"(?i)\s*\b(?:and|but|with|or|,)\s*$", "", t).strip(" ,;")
    return {"prefs": {k: v for k, v in pf.items() if v}, "text": t, "said": said}


def onto(prefs, wish) -> dict:
    """A sentence's wishes on top of the saved Mixer settings (the sentence wins)."""
    if not wish:
        return prefs
    out = {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in (prefs or {}).items()}
    for k in ("inst", "volume", "rules", "feel"):
        out.setdefault(k, {})
    out["inst"] = {r: dict(w) for r, w in out["inst"].items()}
    for r, w in (wish.get("inst") or {}).items():
        out["inst"].setdefault(r, {}).update(w)
    out["mute"] = sorted(set(out.get("mute") or []) | set(wish.get("mute") or []))
    out["rules"].update(wish.get("rules") or {})
    if wish.get("no_tag"):
        out["no_tag"] = True
    return out
