"""What g-funk is, in one place (25 Dec 2026). The composer, the voices, the session player, the producer, the judge and the report all read these numbers.

Measured on 9 real songs (logs/style_library.json: Dre, Snoop, Warren G, Ice Cube, 2Pac, Coolio): 6 of 9 at 92-97 BPM; hats are plain eighths in 8 of 9 with a light
16th now and then, close to straight; a kick on beat 3 is as normal as the push before it; snare on 2 and 4. Only what several songs share is used, never one song's pattern.
From the guides: one high gliding mono lead (Moog kind), short bass figures with rests, space between the parts.
Everything here is for beats of version SINCE and later: older beats replay as they were."""
SINCE = 41
LEADS = ("gfunk_whistle", "talkbox", "synth_lead")          # the genre IS these; they take turns
WHISTLE_MID = (72, 84)                                      # C5-C6: where the middle of its tune lies (midi)
WHISTLE_RANGE = (67, 89)                                    # no written note outside this
GLIDE_MS = (45, 95)                                         # one glide time a beat, like a knob that was set once
KICKS_BAR = (2.6, 4.5)                                      # verse and hook together
BASS_TODAY = 0.74                                           # ... in the g-funk of today (seven instrumentals: 35 to 70 %)
BASS_SOUNDS = (0.30, 0.62)                                  # share of the time the bass sounds: it rests
TEMPO = (91, 98)
VERSE_PARTS = 3                                             # melodic parts under a voice, at most

# ---- version 48: the same music in more of its real forms (RESEARCH_V48_GFUNK_HOUSE.md, part A and C3). What is planned is written down in S.design, and the check reads it there
WIDER = 48
TEMPO48 = (86, 102)                                         # six of nine songs sit at 92-96, the others at 82, 87 and 105: the edges are rare (gfunk_play.TEMPOS)
SIGNATURE = LEADS + ("square_lead",)                        # one of these is heard in every beat; the hollow or low synth sits under the whistle's place
LOW_SYNTH = ("square_lead", "synth_lead")
#  who plays in a new g-funk beat, the most frequent first: what the Mixer's page shows (test_gfunk_48.py counts it on real beats)
PLAYERS = {"chords": ("epiano", "wurli", "epiano_soft", "clavinet", "organ", "organ_soft", "synth_pad", "analog_pad", "strings"),
           "lead": ("gfunk_whistle", "talkbox", "guitar", "synth_lead", "square_lead", "epiano", "organ", "wurli"),
           "counter": ("talkbox", "organ_soft", "organ", "square_lead", "epiano", "wurli", "gfunk_whistle", "synth_lead", "alto_sax", "flute", "guitar"),
           "pad": ("synth_pad", "strings", "analog_pad", "organ_soft"),
           "double": ("organ", "epiano_soft", "organ_soft", "synth_pad", "strings", "analog_pad"),
           "arp": ("guitar", "wah_guitar", "clavinet"), "bass": ("moog_bass", "bass_guitar")}
LOW_MID = 74                                                # D5: the middle of a low synth's tune stays under it, or it is a second whistle
GUESTS = ("epiano", "wurli", "organ", "guitar")             # may carry the hook when that was planned and one of the signature sounds plays elsewhere in the beat
WINDS = ("flute", "alto_sax")                               # on two albums of the genre: a phrase in the bridge or an answer, never the hook
SOFT_BEDS = ("strings", "synth_pad", "analog_pad")          # chords that lie still: then somebody else has to keep the figure going
STABS = "clavinet"                                          # chords as short strokes over a quiet pad: the strokes are the figure
LONG_BASS = 0.80                                            # one long root a bar, only where that way was planned
CORE48 = {**dict.fromkeys(("square_lead", "wurli", "epiano", "organ", "guitar"), 1.0), **dict.fromkeys(SOFT_BEDS + (STABS, "wah_guitar", "epiano_soft", "organ_soft"), 0.95), **dict.fromkeys(WINDS, 0.8)}   # how much each belongs (team_room.measure)
INTRO48 = (8, 22.5)                                         # bars and seconds: the guides' eight bars


def on(genre, version, plan=None, style=""):
    """Does the g-funk knowledge count for this beat?"""
    return genre == "g-funk" and int(version or 1) >= SINCE and not plan and not style

# ---- the check (25 Dec 2026: "make it believable"): every new g-funk beat is held against the numbers above before he hears it
GLIDERS = ("gfunk_whistle", "talkbox", "supersaw_lead", "supersaw_pad")   # voices that slide: two at once and neither is the lead
MELODIC = ("lead", "counter", "arp", "chords", "double", "pad")
BACKBEAT = 0.90                                             # share of the bars with a snare or clap on 2 and on 4
SAYS = "G-funk check: "
NAMES = {"lead": "the lead", "height": "the whistle's height", "gliders": "one gliding voice", "kicks": "kicks", "backbeat": "the snare on 2 and 4", "hats": "eighth hats",
         "bass": "the bass rests", "tempo": "tempo", "verse": "few parts in the verses", "voice": "room for a voice",
         "figure": "the funk figure", "bed": "keys under it", "loop": "few chords", "bare": "a groove under the voice"}
SOUNDS = {"gfunk_whistle": "whistle", "talkbox": "talk box", "synth_lead": "synth lead", "supersaw_lead": "supersaw", "supersaw_pad": "supersaw pad"}


def wider(S):
    """A beat of version 48 or later?"""
    return int((getattr(S, "replay", None) or {}).get("variety") or 1) >= WIDER


def knows(lines):
    """What the team says it knows, with the numbers of version 48 (team_room.say)."""
    return (lines[0].replace(f"{TEMPO[0]}-{TEMPO[1]} BPM", f"{TEMPO48[0]}-{TEMPO48[1]} BPM, most at {TEMPO[0]}-{TEMPO[1]}"),
            "a lead played with one hand and often a second one that takes turns with it, a bass that lets go, few soft chords, a small funk figure", 
            "the whistle (around C5-C6), the talk box or a low synth is in every beat; smooth and roomy, a dark trap mood is wrong")


def intro_ok(S, seconds):
    """Version 48: this music may take eight bars to open (composer.producer_review)."""
    return counts(S) and wider(S) and S.sections[0][2] <= INTRO48[0] and seconds <= INTRO48[1]


def counts(S):
    """Is this beat held against the check? New g-funk only: not a style, a remix or a beat after a song."""
    R = getattr(S, "replay", None) or {}
    style = (getattr(S, "design", None) or {}).get("style") or R.get("style") or ""
    return on(getattr(S, "genre", ""), R.get("variety"), getattr(S, "remix", False), style) and not R.get("follow")


def _union(spans, a, b):
    """How long something sounds between a and b, and the longest silence in there."""
    at = a
    total = rest = 0.0
    for x, y in sorted(spans):
        x, y = max(a, x), min(b, y)
        if y > x:
            rest = max(rest, x - at)
            total += max(0.0, y - max(x, at))
            at = max(at, y)
    return total, max(rest, b - at)


def _bars(S):
    """[(start, "hook" or "verse")] of every bar he counts in the hooks and verses; all bars when the beat has neither."""
    bar = float(getattr(S, "bar_s", 0) or 0)
    if bar <= 0:
        return [], 1.0
    fb = bar * max(1, int(round((getattr(S, "bpm", 0) or 1) / (getattr(S, "felt", 0) or getattr(S, "bpm", 0) or 1))))
    secs = [(n.rstrip("0123456789"), b0 * bar, nb * bar) for n, b0, nb in getattr(S, "sections", None) or []]
    secs = [x for x in secs if x[0] in ("hook", "verse")]
    if not secs:
        end = max([x[0] for x in getattr(S, "drums", None) or []] + [x[0] + x[2] for ns in (getattr(S, "notes", None) or {}).values() for x in ns or []] + [0.0])
        secs = [("verse", 0.0, end)]
    return [(a + i * fb, k) for k, a, d in secs for i in range(int(d / fb + 0.05))], fb


def _his(S):
    """What he chose himself: (is this part's sound his?, is this part muted?). His choices are never a fault."""
    import composer as C
    R, pf = getattr(S, "replay", None) or {}, getattr(S, "prefs", None) or {}
    named = set(C.asked_instruments(R.get("words") or getattr(S, "words", "") or "", set(C.INS.SPECS) | set(C.INS.SYNTHS)))
    inst = getattr(S, "inst", None) or {}
    gains = C.mix_gains(S)
    mine = lambda p: inst.get(p) in named or C.his_pick(S, p, inst.get(p)) or any(C._wnum(w) != 1 for w in ((pf.get("inst") or {}).get(p) or {}).values())
    return mine, lambda p: gains.get(p, 1.0) <= 0.0


def check(S):
    """The beat held against what g-funk is -> [(ok, key, plain words)]. What he set himself (named instruments, his Mixer, tempo, feel) is left out,
    and so is what can't be judged on this beat. Nothing at all for older beats, styles, remixes and beats after a song."""
    if not counts(S):
        return []
    import instrument_book as IB
    bars, fb = _bars(S)
    if not bars:
        return []
    mine, muted = _his(S)
    F, R = getattr(S, "feel", None) or {}, getattr(S, "replay", None) or {}
    inst, design = getattr(S, "inst", None) or {}, getattr(S, "design", None) or {}
    notes = {p: sorted(ns) for p, ns in (getattr(S, "notes", None) or {}).items() if ns and not muted(p)}
    drums = sorted(getattr(S, "drums", None) or [])
    name = lambda x: SOUNDS.get(x) or str(x or "nothing").replace("_", " ")
    out = []
    say = lambda ok, key, words: out.append((bool(ok), key, words))
    mel = [p for p in MELODIC if notes.get(p)]
    new = wider(S)
    leads = SIGNATURE if new else LEADS

    def heard(p):
        """The notes of a part as they sound: with this beat's octave, when the instrument has it."""
        o, e = (design.get("oct") or {}).get(p, 0) if p in ("lead", "counter") else 0, IB.entry(inst.get(p)) or {}
        return [(x[0], x[1] + (o if e.get("lo", 0) <= x[1] + o <= e.get("hi", 127) else 0), x[2], x[3]) for x in notes[p]]

    # 1. who leads
    if not mine("lead") and not muted("lead"):
        x = inst.get("lead") if notes.get("lead") else None
        also = next((inst[p] for p in mel if p != "lead" and inst.get(p) in leads and len(notes[p]) >= 3), None) if new else None
        if new and x in GUESTS and design.get("lead_role") == "guest":        # planned: the keys or the guitar have the hook, one of the signature sounds comes in elsewhere
            say(also, "lead", f"the {name(x)} leads, the {name(also)} takes its turns" if also else f"the {name(x)} leads and none of the sounds of this music is heard: the whistle, the talk box or the synth lead should take a turn")
        else:
            say(x in leads, "lead", f"the {name(x)} leads" if x in leads else f"{'the ' + name(x) + ' leads' if x else 'nobody leads'}: it should be the whistle, the talk box or the synth lead")
    hs_ = [(a, a + fb) for a, k in bars if k == "hook"]
    if new and inst.get("counter") in WINDS and notes.get("counter") and not mine("counter"):
        over = any(a - .03 <= x[0] < z - .03 for x in notes["counter"] for a, z in hs_)
        if over:
            say(False, "lead", f"the {name(inst['counter'])} plays in the hook: it is a guest for the bridge or an answer")

    # 2. where the whistle sings
    for p in mel:
        if inst.get(p) != "gfunk_whistle":
            continue
        ns, tune = heard(p), {}
        for x in ns:                                                          # the tune itself; a quiet double an octave up is counted in the range only
            k = round(x[0], 2)
            if k not in tune or x[3] > tune[k][3]:
                tune[k] = x
        hs = sorted(x[1] for x in tune.values())
        mid, lo, hi = hs[len(hs) // 2], min(x[1] for x in ns), max(x[1] for x in ns)
        n = lambda m: f"{('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B')[int(m) % 12]}{int(m) // 12 - 1}"
        wrong = ([] if WHISTLE_MID[0] <= mid <= WHISTLE_MID[1] else [f"its middle belongs between {n(WHISTLE_MID[0])} and {n(WHISTLE_MID[1])}"]) \
            + ([] if WHISTLE_RANGE[0] <= lo else [f"nothing below {n(WHISTLE_RANGE[0])}"]) + ([] if hi <= WHISTLE_RANGE[1] else [f"nothing above {n(WHISTLE_RANGE[1])}"])
        say(not wrong, "height", f"the whistle sings {n(lo)} to {n(hi)}, mostly around {n(mid)}" + (": " + ", ".join(wrong) if wrong else ""))
    if new and inst.get("lead") in LOW_SYNTH and notes.get("lead") and not mine("lead"):   # a low synth that climbs is a second whistle
        mid = sorted(x[1] for x in heard("lead"))[len(notes["lead"]) // 2]
        say(mid <= LOW_MID, "height", "the synth lead sits low, under the whistle's place" if mid <= LOW_MID else "the synth lead sits as high as a whistle: it belongs an octave lower")

    # 3. one gliding voice at a time (two that take turns are fine; a note that rings over the other's first is no duet)
    gl = [p for p in mel if inst.get(p) in GLIDERS]
    if gl:
        both = []
        for i, p in enumerate(gl):
            for q in gl[i + 1:]:
                a, b = ([(x[0], x[0] + x[2]) for x in notes[z]] for z in (p, q))
                sa, sb, s2 = (_union(z, 0.0, 1e9)[0] for z in (a, b, a + b))
                if sa + sb - s2 > 0.15 * min(sa, sb) and not mine(p) and not mine(q):
                    both.append(f"the {name(inst[p])} ({p}) and the {name(inst[q])} ({q})")
        say(not both, "gliders", f"{both[0]} glide at the same time: only one voice may slide" if both else "only one voice glides at a time")
    if new and design.get("second") and notes.get("lead") and notes.get("counter") and not mine("counter"):   # two leads take turns, they never talk at once
        a, b = ([(x[0], x[0] + x[2]) for x in notes[z]] for z in ("lead", "counter"))
        sa, sb, s2 = (_union(z, 0.0, 1e9)[0] for z in (a, b, a + b))
        if sa + sb - s2 > 0.15 * min(sa, sb):
            say(False, "gliders", f"the {name(inst.get('lead'))} and the {name(inst.get('counter'))} play at the same time: they should take turns")

    # 4. the kick
    beat_at = lambda parts, least=0.0: [[(t - a) / fb for t, p, v in drums if p in parts and v > least and a - 0.03 <= t < a + fb - 0.03] for a, _ in bars]
    if not muted("kick"):
        per = [len({round(x * 48) for x in b}) for b in beat_at(("kick",))]
        play = [(n_, k) for n_, (_, k) in zip(per, bars) if n_]               # (a stretch without a kick is a rest, not a thin pattern)
        avg = round(sum(n_ for n_, _ in play) / max(1, len(play)), 1)
        ok = KICKS_BAR[0] <= avg <= KICKS_BAR[1] and len(play) >= 0.5 * len(bars)
        by = [f"{sum(v) / len(v):.1f} in the {k}s" for k in ("hook", "verse") for v in [[n_ for n_, k_ in play if k_ == k]] if v]
        say(ok, "kicks", f"{avg:.1f} kicks a bar ({', '.join(by)})" if ok else "the kick is missing in most bars" if len(play) < 0.5 * len(bars)
            else f"{avg:.1f} kicks a bar ({', '.join(by)}): it should be {KICKS_BAR[0]:g} to {KICKS_BAR[1]:g}")

    # 5. the backbeat
    if not muted("snare") and F.get("drums") != "wild":
        hit = [all(any(abs(x - y) < 0.03 for x in b) for y in (0.25, 0.75)) for b in beat_at(("snare", "clap"), 0.3)]   # (ghost notes don't count)
        share = sum(hit) / len(hit)
        say(share >= BACKBEAT, "backbeat", f"snare or clap on 2 and 4 in {100 * share:.0f}% of the bars" + ("" if share >= BACKBEAT else f": it should be {100 * BACKBEAT:.0f}% or more"))

    # 6. the hats: eighths, with a light 16th now and then. Bars where they rest or keep only the beats are thinned on purpose (drummer._bars, rests.play): not looked at
    if not muted("hats") and F.get("hat_rolls") != "on":
        H = [(round((t - a) / fb * 16) % 16, v, i) for i, (a, _) in enumerate(bars) for t, p, v in drums if p in ("hat", "ohat") and a - 0.03 <= t < a + fb - 0.03]
        slots = {}
        for q, _, i in H:
            slots.setdefault(i, set()).add(q)
        plays = {i for i, qs in slots.items() if len(qs) > 2 and any(q % 4 for q in qs) and min(qs) < 12}
        any_, H = bool(H), [x for x in H if x[2] in plays]
        on8, off = [x for x in H if x[0] % 2 == 0], [x for x in H if x[0] % 2]
        mean = lambda xs: sum(x[1] for x in xs) / max(1, len(xs))
        full = len({(x[2], x[0]) for x in on8}) / max(1, len(plays))          # of the 8 eighths, where the hats play
        light = len(off) <= 0.5 * len(on8) or mean(off) <= 0.65 * mean(on8)
        say(light and full >= 4.5, "hats", "no hats keep the time" if not any_ else "the hats never play eighths, only the beats" if not H else
            f"the hats play {full:.1f} of the 8 eighths and {len(off) / max(1, len(plays)):.1f} 16ths in between"
            + ("" if light and full >= 4.5 else ": too many hard 16ths" if not light else ": they should be plain eighths"))

    # 7. the bass
    if not mine("bass") and not muted("bass"):
        cut = (getattr(S, "art", None) or {}).get("bass") or {}
        B = [(x[0], x[0] + min(x[2], (cut.get(round(x[0], 3)) or {}).get("cut", 9e9))) for x in notes.get("bass") or []]
        got = [_union([y for y in B if y[1] > a and y[0] < a + fb], a, a + fb) for a, _ in bars]
        got = [x for x in got if x[0] > 0]                                    # the bars it plays in
        share = round(sum(x[0] for x in got) / (fb * max(1, len(got))), 2)
        rests = sum(x[1] >= fb / 8 - 0.01 for x in got) / max(1, len(got))    # half a beat of silence, at least once in the bar
        top = LONG_BASS if new and (design.get("bass_riff") or {}).get("way") == "long" else BASS_SOUNDS[1]
        today = bool((getattr(S, "own_aim", None) or {}).get("modern")) # version 72: its notes run into each other, and one rest in two bars is enough
        top = max(top, BASS_TODAY) if today else top
        ok = BASS_SOUNDS[0] <= share <= top and rests >= (0.35 if today else 0.5)
        say(ok, "bass", "no bass plays" if not got else f"the bass sounds {100 * share:.0f}% of the time and lets go in {100 * rests:.0f}% of its bars"
            + ("" if ok else f": it should sound {100 * BASS_SOUNDS[0]:.0f} to {100 * top:.0f}% and really rest"))

    # 8. the tempo
    if not (R.get("bpm") or R.get("felt_bpm") or ((getattr(S, "prefs", None) or {}).get("rules") or {}).get("bpm")):
        t = float(getattr(S, "felt", 0) or getattr(S, "bpm", 0) or 0)
        lo, hi = TEMPO48 if new else TEMPO
        ok = lo - 0.05 <= t <= hi + 0.05
        say(ok, "tempo", f"{t:g} BPM" + ("" if ok else f": it should be {lo} to {hi}"))

    # 9. the verses stay open (instruments he asked for come on top)
    own = [p for p in mel if not mine(p)]
    vs = [a for a, k in bars if k == "verse"]
    if vs and own and F.get("density", "normal") == "normal":
        most, over = 0, 0
        spans = {p: [(x[0], x[0] + x[2]) for x in notes[p]] for p in own}
        for a in vs:
            here = {p: [s for s in spans[p] if s[1] > a and s[0] < a + fb] for p in own}
            for i in range(8):
                t = a + (i + 0.6) * fb / 8                                    # (between the beats: a tail that ends on one isn't counted)
                n_ = sum(any(s[0] <= t < s[1] for s in here[p]) for p in own)
                most, over = max(most, n_), over + (n_ > VERSE_PARTS)
        share = over / (8 * len(vs))
        say(share <= 0.1, "verse", f"at most {most} melodic parts at once in the verses" if not over else f"never more than {VERSE_PARTS} melodic parts at once in the verses for long" if share <= 0.1
            else f"up to {most} melodic parts at once in the verses, {100 * share:.0f}% of the time more than {VERSE_PARTS}: there's no room for a voice")

        bare = sum(sum(any(x[0] < a + fb - .05 and x[0] + x[2] > a + .05 for x in notes[p]) for p in mel) < 2 for a in vs) / len(vs)
        if share <= 0.1 and bare > .25 and not any(muted(p) for p in ("chords", "pad", "arp", "melody")):   # room for a voice, but still a beat to ride
            say(False, "bare", f"{100 * bare:.0f}% of the verse bars have one melodic part or none: there's too little under the voice")
        elif share <= 0.1:
            say(True, "bare", "the verses keep their groove under the voice")

    # 10. the band: one small figure with a hole in it, over an electric piano or an organ, on a loop of few chords
    import gfunk_play as GP
    hooks = [a for a, k in bars if k == "hook"]
    who = "chords" if new and inst.get("chords") == STABS and not mine("chords") else "arp"   # the clavinet's own strokes are the figure
    none = new and design.get("figure") == "none"                             # planned: no figure, then somebody has to answer in the hooks
    if hooks and none and not mine("arp") and not muted("arp") and F.get("density", "normal") == "normal":
        got = sum(any(a - .03 <= x[0] < a + fb - .03 for x in notes.get("counter") or []) for a in hooks)
        ok = got >= .2 * len(hooks) and inst.get("chords") in GP.KEYS
        say(ok or muted("counter"), "figure", f"no funk figure in this one: the {name(inst.get('counter'))} answers in the hooks" if ok else "no funk figure and nobody answers in the hooks: it is empty there")
    elif hooks and not mine("arp") and not muted(who) and F.get("density", "normal") == "normal":
        on = [sorted({round((x[0] - a) / fb * 16) % 16 for x in notes.get(who) or [] if a - .03 <= x[0] < a + fb - .03}) for a in hooks]
        play = [q for q in on if q]
        hole = [max(z - y for y, z in zip(q, q[1:] + [q[0] + 16])) >= 4 and len(q) <= 7 for q in play]
        ok = len(play) >= .45 * len(hooks) and sum(hole) >= .9 * len(hole)
        say(ok, "figure", f"the {name(inst.get(who))} keeps a small figure going in {100 * len(play) / len(hooks):.0f}% of the hooks" if ok else "nobody plays a funk figure in the hooks" if not play
            else "the funk figure comes and goes: it should be there in the hooks" if len(play) < .45 * len(hooks) else "the figure never stops for breath: it needs a hole in every bar")
    if notes.get("chords") and not mine("chords"):
        x, ok, why = inst.get("chords"), inst.get("chords") in GP.KEYS, "it should be an electric piano or an organ"
        if new and not ok:
            why = "it should be an electric piano, an organ, a soft pad or short clavinet strokes"
            if x in SOFT_BEDS:                                                # a bed that lies still needs a player on top
                ok, why = bool(notes.get("arp")) or mine("arp") or muted("arp"), "it lies still, so a funk figure has to play over it"
            elif x == STABS:
                short = sum(q[2] <= fb / 8 + .01 for q in notes["chords"]) >= .9 * len(notes["chords"])
                ok, why = short and (bool(notes.get("pad")) or muted("pad")), "it is played in short strokes, never held" if not short else "it needs a quiet pad under it"
        say(ok, "bed", f"the {name(x)} lies under it" if ok and x != STABS else f"the {name(x)} plays short strokes over a pad" if ok else f"the {name(x)} plays the chords: {why}")
    if design.get("loop"):
        n_ = len(set(str(design["loop"]).split()))
        say(n_ <= 3, "loop", f"{n_} chord{'s' if n_ > 1 else ''} in the loop" + ("" if n_ <= 3 else ": it should be one, two or three"))

    # 11. a voice has its place
    if F.get("voice") not in ("off", "less") and F.get("melody") != "busy":
        way = (getattr(S, "voice", None) or {}).get("way") or "off"
        L = [(x[0], x[0] + x[2]) for x in notes.get("lead") or []]
        full = sum(_union([y for y in L if y[1] > a and y[0] < a + fb], a, a + fb)[0] for a, _ in bars) / (fb * len(bars))
        ok = way != "off" and full <= 0.6
        say(ok, "voice", f"the lead leaves {100 * (1 - full):.0f}% of the hooks and verses to a voice" if way != "off" else "the melody never makes room for a voice")
        if not ok and way != "off":
            out[-1] = (False, "voice", out[-1][2] + ": it should be 40% or more")
    return out


def report(S):
    """The check for the team report, one line for what is right and one for each thing that is missing: [(ok, words)]."""
    F = check(S)
    good, bad = [w for ok, _, w in F if ok], [w for ok, _, w in F if not ok]
    head = "genre DNA - " + SAYS
    return ([(True, head + ("" if bad else "passed - ") + "; ".join(good))] if good else []) + [(False, head + w) for w in bad]


# 1/4  You read the rules of g-funk instead of just nodding to it. Respect.
#      The next note is hidden where the band learned to shut up.
