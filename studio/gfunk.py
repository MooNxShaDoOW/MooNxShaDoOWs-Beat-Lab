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
BASS_SOUNDS = (0.30, 0.62)                                  # share of the time the bass sounds: it rests
TEMPO = (91, 98)
VERSE_PARTS = 3                                             # melodic parts under a voice, at most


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

    def heard(p):
        """The notes of a part as they sound: with this beat's octave, when the instrument has it."""
        o, e = (design.get("oct") or {}).get(p, 0) if p in ("lead", "counter") else 0, IB.entry(inst.get(p)) or {}
        return [(x[0], x[1] + (o if e.get("lo", 0) <= x[1] + o <= e.get("hi", 127) else 0), x[2], x[3]) for x in notes[p]]

    # 1. who leads
    if not mine("lead") and not muted("lead"):
        x = inst.get("lead") if notes.get("lead") else None
        say(x in LEADS, "lead", f"the {name(x)} leads" if x in LEADS else f"{'the ' + name(x) + ' leads' if x else 'nobody leads'}: it should be the whistle, the talk box or the synth lead")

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
        ok = BASS_SOUNDS[0] <= share <= BASS_SOUNDS[1] and rests >= 0.5
        say(ok, "bass", "no bass plays" if not got else f"the bass sounds {100 * share:.0f}% of the time and lets go in {100 * rests:.0f}% of its bars"
            + ("" if ok else f": it should sound {100 * BASS_SOUNDS[0]:.0f} to {100 * BASS_SOUNDS[1]:.0f}% and really rest"))

    # 8. the tempo
    if not (R.get("bpm") or R.get("felt_bpm") or ((getattr(S, "prefs", None) or {}).get("rules") or {}).get("bpm")):
        t = float(getattr(S, "felt", 0) or getattr(S, "bpm", 0) or 0)
        ok = TEMPO[0] - 0.05 <= t <= TEMPO[1] + 0.05
        say(ok, "tempo", f"{t:g} BPM" + ("" if ok else f": it should be {TEMPO[0]} to {TEMPO[1]}"))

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
    if hooks and not mine("arp") and not muted("arp") and F.get("density", "normal") == "normal":
        on = [sorted({round((x[0] - a) / fb * 16) % 16 for x in notes.get("arp") or [] if a - .03 <= x[0] < a + fb - .03}) for a in hooks]
        play = [q for q in on if q]
        hole = [max(z - y for y, z in zip(q, q[1:] + [q[0] + 16])) >= 4 and len(q) <= 7 for q in play]
        ok = len(play) >= .45 * len(hooks) and sum(hole) >= .9 * len(hole)
        say(ok, "figure", f"the {name(inst.get('arp'))} keeps a small figure going in {100 * len(play) / len(hooks):.0f}% of the hooks" if ok else "nobody plays a funk figure in the hooks" if not play
            else "the funk figure comes and goes: it should be there in the hooks" if len(play) < .45 * len(hooks) else "the figure never stops for breath: it needs a hole in every bar")
    if notes.get("chords") and not mine("chords"):
        ok = inst.get("chords") in GP.KEYS
        say(ok, "bed", f"the {name(inst.get('chords'))} lies under it" if ok else f"the {name(inst.get('chords'))} plays the chords: it should be an electric piano or an organ")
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
