"""MooNxShaDoOW's Beat Lab - studio part 04: tone targets, hook arrangement, lessons, pre-production and the session report.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
ORIENTAL_FC = "[0:a]highpass=f=35,equalizer=f=75:t=q:w=1.2:g=1.5,equalizer=f=4200:t=q:w=1.4:g=1.8,acompressor=threshold=-17dB:ratio=2.2:attack=12:release=85:makeup=1.2[drums];[1:a]pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,highpass=f=32,lowpass=f=280,equalizer=f=75:t=q:w=1.2:g=1.8[bass];[2:a]highpass=f=85,equalizer=f=240:t=q:w=1.2:g=2.4,equalizer=f=3200:t=q:w=1.3:g=1.4,stereotools=mlev=1.0:slev=1.20[melody];[drums][bass][melody]amix=inputs=3:weights=1.0 1.0 1.22:normalize=0,loudnorm=I=-10.5:TP=-0.8:LRA=7.5,alimiter=limit=0.86:level=false[out]"
ORIENTAL_TRAP_FC = "[0:a]highpass=f=30,equalizer=f=62:t=q:w=1.2:g=2.0,equalizer=f=4200:t=q:w=1.4:g=1.6,acompressor=threshold=-15dB:ratio=2.8:attack=9:release=80:makeup=1.4[drums];[1:a]pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,highpass=f=26,lowpass=f=220,equalizer=f=55:t=q:w=1.2:g=2.4[bass];[2:a]highpass=f=90,equalizer=f=240:t=q:w=1.2:g=2.0,equalizer=f=3200:t=q:w=1.3:g=1.4,stereotools=mlev=1.0:slev=1.20[melody];[drums][bass][melody]amix=inputs=3:weights=1.10 1.12 1.18:normalize=0,loudnorm=I=-10.0:TP=-0.8:LRA=6.5,alimiter=limit=0.86:level=false[out]"
TRAP_FC = "[0:a]highpass=f=30,equalizer=f=62:t=q:w=1.2:g=2.1,equalizer=f=9200:t=q:w=1.3:g=1.7,acompressor=threshold=-14dB:ratio=3.0:attack=8:release=75:makeup=1.5[drums];[1:a]pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,highpass=f=26,lowpass=f=210,equalizer=f=54:t=q:w=1.2:g=2.6[bass];[2:a]highpass=f=95,equalizer=f=360:t=q:w=1.3:g=1.7,equalizer=f=1850:t=q:w=1.3:g=1.6,stereotools=mlev=1.0:slev=1.22[melody];[drums][bass][melody]amix=inputs=3:weights=1.12 1.15 1.10:normalize=0,loudnorm=I=-9.8:TP=-0.8:LRA=6.0,alimiter=limit=0.86:level=false[out]"
DEFAULT_FC = "[0:a]highpass=f=30,equalizer=f=60:t=q:w=1.2:g=1.8,equalizer=f=3800:t=q:w=1.5:g=1.4,acompressor=threshold=-15dB:ratio=2.8:attack=9:release=80:makeup=1.4[drums];[1:a]pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1,highpass=f=28,lowpass=f=220,equalizer=f=60:t=q:w=1.2:g=2.2[bass];[2:a]highpass=f=110,equalizer=f=300:t=q:w=1.5:g=-1.5,equalizer=f=8500:t=q:w=1.2:g=1.6,stereotools=mlev=1.0:slev=1.20[melody];[drums][bass][melody]amix=inputs=3:weights=1.08 1.08 1.05:normalize=0,loudnorm=I=-10.0:TP=-0.8:LRA=6.5,alimiter=limit=0.86:level=false[out]"

def _punch(fc: str) -> str:
    """Punchier drums for every mastering preset (the critic flagged weak drums in 65% of takes):
    - punch compression: slow attack (28 ms) lets each hit's transient through, only the tail is compressed
    - 808/bass ducks under the kick (sidechain keyed by the drums' low end) so the kick cuts through"""
    fc = re.sub(r"(\[0:a\][^;]*?)acompressor=[^\[;]*\[drums\]",
                r"\1acompressor=threshold=-20dB:ratio=3.5:attack=28:release=110:makeup=2.0,asplit=2[drums][dkey]", fc, count=1)
    fc = re.sub(r"(\[1:a\][^;]*?)\[bass\];",
                r"\1[bass0];[dkey]lowpass=f=150,lowpass=f=150[kick];"
                r"[bass0][kick]sidechaincompress=threshold=0.06:ratio=5:attack=3:release=110:makeup=1[bass];", fc, count=1)
    def _louder_drums(m):   # drums ~1.5 dB up in the mix
        w = [float(x) for x in m.group(1).split()]
        w[0] = round(w[0] * 1.19, 3)
        return "amix=inputs=3:weights=" + " ".join(str(x) for x in w)
    fc = re.sub(r"amix=inputs=3:weights=([\d. ]+)", _louder_drums, fc, count=1)
    return fc

TONE_TARGET = {"bass": 0.55, "high": 0.035}   # heavy hip-hop low ends are normal; only tame extremes   # share of energy under 120 Hz / above 4 kHz in a balanced mix

_TONE_REF = {}      # the reference song's mix profile for the take being made (Mode 1 with a link)
_TONE_ACTIVE = {}


# What 13 real releases measured (MooNxShaDoOW's linked songs, 2026-12): highs 2.5-7% (typ. 3%), bass 27-70% (typ. 50%).
# A YouTube upload can be darker/heavier than any release - follow its character, never past what releases do,
# or the beat comes out muffled.
RELEASE_RANGE = {"bass_max": 0.85, "high_min": 0.028}   # bass cap loose: 808-heavy trap is legitimately heavy
_REF_CLAMP = {"note": ""}
_REF_FOR_BAR = {"path": None}
_RP_SRC = {"label": "the link"}
_GUIDE = {"on": False, "label": ""}   # a genre guide song (no link) - it guides sound/groove, the critic doesn't judge 'like the link'   # where the take's sound target comes from: the link, or the genre's sweet spot   # the linked song, so the section scan's bar is 'at least as clean as the upload' too


def _release_safe(prof: dict) -> dict:
    if not prof:
        return prof
    p = dict(prof)
    b0, h0 = float(p.get("bass", 0.5)), float(p.get("high", 0.03))
    p["bass"], p["high"] = min(b0, RELEASE_RANGE["bass_max"]), max(h0, RELEASE_RANGE["high_min"])
    if p.get("width") is not None:
        p["width"] = max(float(p["width"]), 0.22)   # never narrower than a typical release, whatever the upload does
    if (p["bass"], p["high"]) != (b0, h0):
        _REF_CLAMP["note"] = (f"the upload is {'heavier' if p['bass'] < b0 else ''}{' and ' if p['bass'] < b0 and p['high'] > h0 else ''}"
                               f"{'darker' if p['high'] > h0 else ''} than real releases ({b0 * 100:.0f}% bass, {h0 * 100:.1f}% highs) - "
                               f"following its character within release range ({p['bass'] * 100:.0f}% / {p['high'] * 100:.1f}%)")
    return p


def _tone_targets(b, h, ref, mix=False, strong=False):
    """(low dB, high dB) EQ moves. With a reference: move toward ITS tone (a dark heavy song stays dark and heavy).
    Without: MooNxShaDoOW's taste - heavy is fine, only extremes are fixed; dull only when really dull, harsh when too bright."""
    def gain(cur, tgt, lo, hi):
        cur = min(max(cur, 1e-4), 0.999)
        return max(lo, min(hi, 10 * np.log10((tgt / (1 - tgt)) * ((1 - cur) / cur))))
    if ref:
        tb = min(RELEASE_RANGE["bass_max"], max(0.40, float(ref.get("bass", 0.6))))
        th = min(0.07, max(RELEASE_RANGE["high_min"], float(ref.get("high", 0.03))))
        g_low = gain(b, tb, -10.0, 2.0) if (b > tb + 0.05 or b < tb - 0.10) else 0.0
        if h > max(2.2 * th, 0.09):   # only real harshness - releases sit at ~4-8% highs, a crisp top is not a fault
            g_high = gain(h, max(th * 1.5, 0.06), -4.0, 0.0)
        elif strong and h < 0.6 * th:
            # 22 Dec (variety 8; every beat today measured 0.5-1.6% highs vs ~5% in the genre's references, and the old
            # cap of +2.4 dB could never get there): composed beats go most of the way - to 80% of the reference's air
            g_high = gain(h, 0.8 * th, 0.0, 8.0)
        elif h < 0.4 * th:
            g_high = 0.6 * gain(h, th, 0.0, 4.0)
        else:
            g_high = 0.0
        return g_low, g_high
    if mix:
        g_low = gain(b, 0.70, -10.0, 2.0) if (b > 0.78 or b < 0.15) else 0.0
    else:
        g_low = gain(b, TONE_TARGET["bass"], -9.0, 2.0) if (b > 0.80 or b < 0.15) else 0.0
    g_high = 0.6 * gain(h, 0.03, 0.0, 4.0) if h < 0.015 else gain(h, 0.05, -2.0, 0.0) if h > 0.08 else 0.0
    return g_low, g_high


def _tone_fix(wav: str, apply: bool = True, ref=None, strong: bool = False):
    """Measure the raw generation and EQ it toward a balanced tone (ACE-Step tends to be bass-heavy and dull).
    Works on the WAV in place, before splitting/mastering, so there is no extra MP3 generation loss."""
    try:
        r = _tc.analyze_track(wav, None, FFMPEG, FFPROBE)
        b, h = float(r.get("bass_share", 0.4)), float(r.get("high_share", 0.05))
        g_low, g_high = _tone_targets(b, h, ref, strong=strong)
        if abs(g_low) < 0.5 and abs(g_high) < 0.5:
            return "" if apply else (0.0, 0.0)
        if not apply:   # the caller applies it per stem
            _STAGE["tone_fix"] = {"low_db": round(g_low, 1), "high_db": round(g_high, 1), "raw_bass": b, "raw_high": h,
                                  "where": "bass+melody lows, melody+drums highs (kick untouched)"}
            return (g_low, g_high)
        fixed = wav[:-4] + "_tone.wav"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav, "-af",
                        f"bass=g={g_low:.1f}:f=110:w=0.7,treble=g={g_high:.1f}:f=6000:w=0.6", fixed],
                       check=True, capture_output=True)
        os.replace(fixed, wav)
        note = f"tone fix: low {g_low:+.1f} dB, highs {g_high:+.1f} dB (raw bass {b * 100:.0f}%, highs {h * 100:.1f}%)"
        _STAGE["tone_fix"] = {"low_db": round(g_low, 1), "high_db": round(g_high, 1), "raw_bass": b, "raw_high": h}
        try:
            with open(os.path.join(LOG_DIR, "generation_log.txt"), "a", encoding="utf-8") as fh:
                fh.write(f"{_stamp()}   {note}\n")
        except Exception:
            pass
        return note
    except Exception:
        return ""

def _fade_out(wav: str, seconds: float = 4.0) -> None:
    try:
        d = float(sf.info(wav).duration)
        if d > seconds * 3:
            tmp = wav[:-4] + "_fade.wav"
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav, "-af", f"afade=t=out:st={d - seconds:.2f}:d={seconds:.2f}", tmp],
                           check=True, capture_output=True)
            os.replace(tmp, wav)
    except Exception:
        pass

def _hook_sections(h1, h2, bpm, end):
    bar = 240.0 / float(bpm)
    length = (16 if bar < 2.0 else 8) * bar          # an 8-bar hook (16 bars at fast tempos)
    # one hook (the Mixer's rule) arrives as (h1, h1): the same hook twice would be lifted twice
    return [(float(h), min(float(h) + length, end - 1.0)) for h in dict.fromkeys((float(h1), float(h2)))], bar

def _arrange_hooks(ffmpeg, drums, bass, melody, h1, h2, bpm, end):
    """Give the hooks their own feel, like a producer arranges a beat. Click-free: the verse sound and the hook
    sound are two versions of the melody that CROSSFADE (no filters switched on/off mid-signal).
    verses: melody quieter + darker so a voice has room; drums/bass lighter
    hooks: melody full, bright, wider; drums and bass up
    transition: drums and bass drop out for the last 2 beats before each hook, then hit on the hook's first beat."""
    secs, bar = _hook_sections(h1, h2, bpm, end)
    ramp = 0.08
    def win(a, b):   # 1 inside [a,b] with 80 ms edges, 0 outside
        return f"(clip((t-{a:.3f})/{ramp},0,1)*clip(({b:.3f}-t)/{ramp},0,1))"
    hook = "+".join(win(a, b) for a, b in secs)
    gap = "+".join(win(a - bar / 2, a) for a, _ in secs)
    mel_hook = "+".join(win(a - bar / 2, b) for a, b in secs)   # melody opens up already in the gap
    # the melody stem holds the LEAD instruments (oud, qanun, strings, keys...): in melodic genres they ARE the beat.
    # Ducking them -7 dB AND the bus -4 dB on top left them 'a whisper, a glimpse' (MooNxShaDoOW, khaleeji 12/15) -> floor.
    fam_ = _gs_fam(_CUR_GENRE.get("name") or "")
    v_mel = max(float(_ADAPT.get("verse_mel", 0.45)), MEL_VERSE_MIN_MELODIC if fam_ in MELODIC_FAMILIES else MEL_VERSE_MIN)
    side_h = float(min(1.35, 1.0 + 2.0 * (float(_mix_profile().get("side", (1.15, 1.2))[0]) - 1.0)))   # hook width per genre
    _STAGE["arr_levels"] = {"verse_mel_db": round(20 * np.log10(v_mel), 1), "hook_width": round(side_h, 2)}
    mel_fc = (f"[0:a]asetnsamples=n=128,asplit=2[v][h];"
              f"[v]lowpass=f={_ADAPT.get('verse_lp', 10000)}"
              + (",equalizer=f=1800:t=q:w=1.0:g=-4" if _ADAPT.get("pocket") else "")   # singer/rapper: a pocket for the voice
              + f",volume='{v_mel:.2f}*(1-({mel_hook}))':eval=frame[vv];"
              f"[h]extrastereo=m={side_h:.2f},volume='1.20*({mel_hook})':eval=frame[hh];"
              f"[vv][hh]amix=inputs=2:normalize=0[out]")
    subprocess.run([ffmpeg, "-y", "-v", "error", "-i", melody, "-filter_complex", mel_fc, "-map", "[out]",
                    "-c:a", "pcm_f32le", melody[:-4] + "_arr.wav"], check=True, capture_output=True)
    os.replace(melody[:-4] + "_arr.wav", melody)
    for path, af in ((drums, f"asetnsamples=n=128,volume='(0.78+0.37*({hook}))*(1-({gap}))':eval=frame"),
                     (bass, f"asetnsamples=n=128,volume='(0.82+0.28*({hook}))*(1-0.85*({gap}))':eval=frame")):
        tmp = path[:-4] + "_arr.wav"
        subprocess.run([ffmpeg, "-y", "-v", "error", "-i", path, "-af", af, "-c:a", "pcm_f32le", tmp], check=True, capture_output=True)
        os.replace(tmp, path)
    return secs

_ADAPT = {}   # what this take changes because of LESSONS learned from earlier beats of the same genre family


def _lessons_for(family: str, has_ref: bool) -> tuple:
    """Learn from itself: read the last kept beats of this genre family from logs/critique_log.jsonl and turn
    repeated complaints into setting changes for the next beat. Corrections STICK and ADD UP: each row stores the
    correction that was used, so a fix that worked stays on (instead of switching off once the complaint stops)
    and a fix that wasn't enough gets stronger. Returns (adjustments, notes for the user)."""
    adj, notes = {}, []
    rows = []
    try:
        with open(os.path.join(LOG_DIR, "critique_log.jsonl"), encoding="utf-8") as fh:
            for l in fh.read().splitlines()[-600:]:
                try:
                    rows.append(_json.loads(l))
                except Exception:
                    continue   # one broken line must not switch learning off
    except Exception:
        return adj, notes
    rows = [x for x in rows if x.get("mode") == "beat" and x.get("kept") and x.get("family") == family][-8:]
    if len(rows) < 3:
        return adj, notes
    prev = dict(rows[-1].get("adapt") or {})   # what the last beat of this family already used
    for k in ("high_db", "low_db", "verse_gain", "lock_plus", "auditions_plus", "verse_mel"):
        if k in prev:
            adj[k] = prev[k]
    def n(pred):
        return sum(1 for x in rows[-4:] if pred(x))   # recent beats decide whether to push further
    mixw = lambda w: (lambda x: w in str(x.get("mix_notes") or ""))
    tags = lambda t: (lambda x: t in (x.get("problems") or []))
    last_note = str(rows[-1].get("mix_notes") or "")
    def steer(key, too_much, too_little, label):
        """1 dB steps, capped at +-3 dB; if the LAST beat overshot the other way, step halfway back at once."""
        cur = adj.get(key, 0.0)
        if (too_much in last_note and cur > 0) or (too_little in last_note and cur < 0):
            adj[key] = round(cur / 2, 1)
            notes.append(f"{family}: the last {label} correction overshot -> eased to {adj[key]:+.1f} dB")
        elif n(mixw(too_much)) >= 2:
            adj[key] = max(-3.0, cur - 1.0)
            notes.append(f"{family} {label} comes out too strong -> {adj[key]:+.1f} dB")
        elif n(mixw(too_little)) >= 2:
            adj[key] = min(3.0, cur + 1.0)
            notes.append(f"{family} {label} comes out too weak -> {adj[key]:+.1f} dB")
    steer("high_db", "brighter", "darker", "top end")
    steer("low_db", "heavier low end", "lighter low end", "bass")
    lifts = [x.get("hook_lift_db") for x in rows[-4:] if x.get("hook_lift_db") is not None]
    if n(tags("flat_hooks")) >= 2 or (len(lifts) >= 3 and float(np.median(lifts)) < 3.0):
        adj["verse_gain"] = max(0.60, adj.get("verse_gain", 0.76) - 0.06)
        notes.append(f"{family} hooks don't lift enough -> verses at {adj['verse_gain']:.2f}")
    if n(tags("loose")) >= 2:
        adj["caption"] = ["tight steady quantized drums"]
        notes.append(f"{family} grooves come out loose -> asks for tighter drums")
    if has_ref and n(tags("vibe")) >= 2:
        adj["lock_plus"] = min(0.10, adj.get("lock_plus", 0.0) + 0.05)
        notes.append(f"{family} beats drift from the link -> lock +{adj['lock_plus']:.2f}")
    if n(lambda x: bool({"clarity", "mix"} & set(x.get("problems") or []))) >= 2:
        adj["auditions_plus"] = 1
        notes.append(f"{family} beats often sound smeared -> one more audition")
    kept = [k for k in prev if k in adj and adj[k] == prev[k]]
    if kept and not notes:
        notes.append(f"keeps what worked for {family}: " + ", ".join(f"{k}={prev[k]}" for k in kept))
    return adj, notes


def _preproduction(genre_t, tags_t, bpm_t, ref_prof, ref_path, user_vb, lessons_notes, n_aud, no_fx, quality_on):
    """The TEAM MEETING before anything is generated: each member states what they need, from the request, the
    linked song's measured sound and what earlier beats taught. Returns (plan dict, [(role, what they asked for)])."""
    plan, say = {"caption": [], "adapt": {}}, []
    for n_ in _RESEARCH.get("notes") or []:
        say.append(("Researcher", n_))
    fams = {f for _, _, _, f in _style_match(f"{genre_t} {tags_t}")}
    is_hh = "hiphop" in fams
    felt = _tc.felt_bpm(bpm_t, is_hh)
    bar = 240.0 / float(felt)
    if ref_prof:
        say.append(("Producer", f"aim the sound at {_RP_SRC['label']}: " + _gs.production_from_profile(ref_prof)))
        if _REF_CLAMP.get("note"):
            say.append(("Engineer", _REF_CLAMP["note"]))
        if _RP_SRC["label"] == "the link":
            say.append(("Engineer", "the link sets the vibe - the quality aims ABOVE the upload: at least as clean as it and as a typical "
                                "release, never narrower than a release, mids matched to releases"))
        say.append(("Engineer", f"tone target from {_RP_SRC['label']}: {ref_prof['bass'] * 100:.0f}% bass, {ref_prof['high'] * 100:.1f}% highs, "
                                f"width {ref_prof['width']:.2f}; master to -11 LUFS"))
    else:
        say.append(("Producer", "no link - aim at a clean modern mix for the genre: solid low end, clear top, punchy drums"))
        say.append(("Engineer", "master to -11 LUFS, balanced tone (no extreme bass or harsh highs)"))
    # singer / rapper: is there room for a voice in this kind of sound?
    busy = None
    if ref_path and os.path.exists(str(ref_path)):
        try:
            busy = _tc.band_share(ref_path, 10, 40, ffmpeg=FFMPEG)
        except Exception:
            busy = None
    if busy is not None and busy > 0.65:
        plan["adapt"].update(pocket=True, verse_mel=0.38, verse_lp=7000)
        say.append(("Singer", f"the original's verses are busy in the vocal range ({busy * 100:.0f}%) - carve a vocal pocket from the start"))
    else:
        say.append(("Singer", "keep the verses open, put the fullness in the hooks" + (f" (original's verses: {busy * 100:.0f}% vocal range - fine)" if busy is not None else "")))
    # rapper + A&R: how many bars before the hook, and does the hook come early enough?
    vb = user_vb if user_vb is not None else (16 if is_hh else 8)
    hook_at = 4 + vb * bar
    if user_vb is None and hook_at > 60 and vb > 8:
        new_vb = max(8, int(56 / bar) // 4 * 4)
        say.append(("A&R", f"with {vb} bars the hook would land at ~{hook_at:.0f}s - too late for streaming; make verses {new_vb} bars"))
        vb = new_vb
        plan["verse_bars"] = vb
    else:
        say.append(("A&R", f"hook at ~{_mmss(hook_at)} - good"))
    say.append(("Rapper", f"{felt:.0f} BPM felt, {vb}-bar verses = {vb} lines before each hook" +
                ("; half-time drums so there's space between kicks" if is_hh else "")))
    hh_ = bool(re.search(r"(?i)\b(trap|drill|hip\s*hop|rap|808|plugg|rage|phonk|boom\s*bap|g-funk|grime|jersey)\b", f"{genre_t} {tags_t}"))
    say.append(("DJ", "no effects, as asked" if no_fx else "a build into each hook (pre-hook dip on a clean take, riser on a rebuilt one) + sub impact, an intro to mix in on and a clean outro"
                + (", hi-hat roll in each pre-hook drop" if hh_ else "")))
    if hh_:
        say.append(("Producer", "808 tuned to the melody and given harmonics so it's heard on phones"))
    say.append(("Listener", f"try {n_aud} takes and keep the one that sounds best" + (" (best-quality engine)" if quality_on else "")
                + " - more (up to 4) if none is release-clean"))
    say.append(("Engineer", "scan the kept take in 10 s stretches and re-render any smeared part; de-smear the melody's top if it comes "
                            "out harsh; master with mono bass and wider air"))
    for n_ in lessons_notes:
        say.append(("Critic", "from earlier beats: " + n_))
    return plan, say


def _tmark(label: str) -> None:
    """Stopwatch: the time since the previous mark is booked under `label` (shown as 'Time:' in the report)."""
    try:
        _STAGE.setdefault("t_marks", [("start", time.time())]).append((label, time.time()))
    except Exception:
        pass


def _session_report(said, ev, chk, h1, vb_used, ref_prof, n_aud, no_fx) -> str:
    """The full write-up of the team's work on one beat: meeting -> build -> review -> plan vs result -> final panel."""
    L = ["=== STUDIO SESSION REPORT ==="]
    L.append("1) TEAM MEETING - what each member planned BEFORE generation")
    L += [f"   {r_} ({'looked up' if r_ == 'Researcher' else 'plans'}): {x_}" for r_, x_ in said] or ["   (no meeting)"]
    L.append("2) BUILD")
    tm_ = _STAGE.get("t_marks") or []
    if len(tm_) >= 2:   # WHERE THE TIME WENT - so speed-ups go where they matter (MooNxShaDoOW: quality AND fast)
        tm_ = tm_ + [("team review + report", time.time())]
        parts_ = [(lb, tm_[i + 1][1] - tm_[i][1]) for i, (lb, _) in enumerate(tm_[:-1])]
        parts_ = [(tm_[i + 1][0], d) for i, (_, d) in enumerate(parts_)]
        L.append("   Time: " + " | ".join(f"{lb} {int(d // 60)}:{int(d % 60):02d}" for lb, d in parts_ if d >= 1)
                 + f" | total {int((tm_[-1][1] - tm_[0][1]) // 60)}:{int((tm_[-1][1] - tm_[0][1]) % 60):02d}")
    au = _STAGE.get("auditions")
    if au:
        cl_ = au.get("clarity")
        L.append(f"   Listener (did): auditioned {au['n']} takes, scores {', '.join(f'{x:.2f}' for x in au['scores'])} -> kept take #{au['kept']}"
                 + (f" (clarity {', '.join(f'{x:.2f}' for x in cl_)}; release-clean bar {au['bar']:.2f})" if cl_ else "")
                 + (" - none was clean, so only the clearest takes competed" if _STAGE.get("aud_clear_pick") else ""))
    else:
        L.append("   single take (no auditions)")
    tp_ = _STAGE.get("tone_pen")
    if tp_:
        L.append("   Listener (weighed): tone vs the target counted in the auditions (score taken off for being too dull/bright "
                 "or heavy/light: " + ", ".join(f"{x:.2f}" for x in tp_) + ")")
    ah_ = _STAGE.get("auto_hq")
    if ah_:
        L.append(f"   Listener (decided): the fast takes stayed smeared (best clarity {ah_['fast_best']:.2f}, clean bar {ah_['bar']:.2f}) "
                 "- the next auditions used the best-quality engine")
    for rp_ in _STAGE.get("repaint") or []:   # repairs are listed for every take (a remake has no auditions)
        L.append("   " + rp_)
    for ar_ in _STAGE.get("arranger") or []:
        L.append("   " + ar_)
    cf_ = _GENRE_CONFUSED.get(_CUR_GENRE.get("name") or "")
    if cf_:
        L.append(f"   Producer (checked): the ear confuses {', '.join(cf_)} with {_CUR_GENRE['name']}'s own sound (its reference "
                 "songs sound just as much like it) - not judged as off-genre, so no false alarms or wasted re-renders")
    for iq_ in _STAGE.get("instr_quality") or []:
        L.append("   Engineer (listened per instrument): " + iq_)
    if _STAGE.get("stemless_why"):
        L.append("   Engineer (decided): " + _STAGE["stemless_why"])
    if _STAGE.get("hook_pad"):
        L.append(f"   Producer (did): the drop came before 0:30 - added {_STAGE['hook_pad']['sec']:.0f}s of build-up so Hook 1 lands on it")
    if _STAGE.get("intro_cut_sec"):
        L.append(f"   Producer (did): cut a {_STAGE['intro_cut_sec']:.0f}s slow intro down to a 2-bar lead-in")
    if _STAGE.get("dj_fx"):
        L.append("   DJ (did): added " + ", ".join(_STAGE["dj_fx"]))
    if _STAGE.get("groove"):
        L.append(f"   Producer (planned): the genre's groove stated in the prompt - '{_STAGE['groove']}'")
    if _STAGE.get("stemless"):
        mp_ = _mix_profile()
        L.append(f"   Engineer (adapted): {mp_['genre'] or 'this genre'} finishing - side lift up to x{mp_['side'][0]:.2f}, hooks +{mp_['lift']:.1f} dB, "
                 f"{'riser' if mp_['build'] == 'riser' else 'pre-hook dip' if mp_['build'] == 'dip' else 'no build'} into the hooks, "
                 f"{'sub impact' if mp_['impact'] else 'no sub impact'}, {mp_['lufs']:g} LUFS")
    gn_ = _GUIDE.get("novox") if _GUIDE.get("on") else None
    if gn_:
        L.append("   Researcher (did): the guide song's singer removed - only its instruments and groove guide the beat"
                 + (" (cleaned version reused)" if gn_ == "reused" else ""))
    bl_ = _STAGE.get("balance")
    if bl_:
        L.append(f"   {'MISSED' if bl_['boost_db'] else 'OK    '} Engineer (balance): lead instruments vs drums {bl_['rel_db']:+.1f} dB "
                 f"(buried below {MEL_REL_MIN_DB:g})"
                 + (f" -> rebuilt from the parts with the lead raised {bl_['boost_db']:+.1f} dB" if bl_['boost_db'] else " - present"))
    al_ = _STAGE.get("arr_levels")
    if al_ and not _STAGE.get("stemless"):
        L.append(f"   Producer (did): rebuilt from the instruments - lead instruments kept present in the verses "
                 f"({al_['verse_mel_db']:+.1f} dB, never a whisper), hooks fuller and {al_['hook_width']:.2f}x wider")
    wn_ = _STAGE.get("width_narrowed")
    if wn_:
        L.append(f"   Engineer (did): the take was very wide ({wn_[0]:.2f}) - its side is mostly reverb tails, so it was pulled in "
                 f"to {wn_[1] * 100:.0f}% side level (focus, instruments in place, less echo; no tone change)")
    ap_ = _STAGE.get("aes_aud")
    if ap_:
        L.append("   Head of Quality's second ear (voted): production quality per take " + ", ".join("-" if x is None else f"{x:.1f}" for x in ap_))
    lp_ = _STAGE.get("lift_plan")
    if lp_:
        L.append(f"   Producer (did): hooks sized to stand out - the take's own lift {lp_.get('take_db', 0):+.1f} dB, verses set "
                 f"{lp_.get('verse_db', 0):+.1f} dB for about +{float(_mix_profile().get('lift', HOOK_LIFT_TARGET)):.1f} dB"
                 + (f"; the first master landed {lp_['first_db']:+.1f} dB (the limiter ate some) -> re-mastered" if lp_.get("first_db") is not None else "")
                 + (f"; finished lift {lp_['after_db']:+.1f} dB" if lp_.get("after_db") is not None else ""))
    gm_ = _STAGE.get("gentle_master")
    if gm_:
        L.append(f"   Engineer (did): gentle master - {gm_['less_db']:.1f} dB less peak squashing to keep the take's clarity "
                 f"(at most {MASTER_MAX_GR:.0f} dB of limiting), {gm_['lufs']:.1f} LUFS")
    tf = _STAGE.get("mix_tone_fix")
    if tf:
        L.append(f"   Engineer (did): tone fix lows {tf['low_db']:+.1f} dB, highs {tf['high_db']:+.1f} dB")
    if _STAGE.get("bass_tune"):
        dt_ = _STAGE["bass_tune"]
        L.append(f"   Producer (did): 808 sat {abs(dt_):.0f} cents {'sharp' if dt_ > 0 else 'flat'} of the melody -> tuned it")
    if _STAGE.get("sat_808"):
        L.append("   Producer (did): 808 harmonics blended in (+~4 dB at 150-600 Hz) so the bass is heard on phones")
    if _STAGE.get("desmear"):
        L.append("   Engineer (did): de-smeared the melody's top end (AI hiss/ringing above 5.5 kHz); drums untouched")
    if _STAGE.get("punch_layer"):
        L.append(f"   Producer (did): real-drum click/crack layered under {_STAGE['punch_layer']} kicks and snares")
    if _STAGE.get("sample_variant") and (_STAGE.get("sample_drums") or _STAGE.get("sample_808")):
        L.append(f"   Producer (did): this beat's signature variant - {_STAGE['sample_variant']}")
    if _STAGE.get("sample_drums"):
        sd_ = _STAGE["sample_drums"]
        L.append(f"   Producer (did): signature kit '{sd_['kit']}' layered under {sd_['kicks']} kicks and {sd_['snares']} snares/claps")
    if _STAGE.get("sample_808"):
        s8_ = _STAGE["sample_808"]
        L.append(f"   Producer (did): signature 808 '{s8_['flavour']}' under {s8_['notes']} clear bass notes, in the song's tuning")
    elif _STAGE.get("sample_808_skipped"):
        L.append(f"   Producer: no signature 808 this time - {_STAGE['sample_808_skipped']}")
    if _STAGE.get("release_eq"):
        L.append("   Engineer (did): the melody's mids matched to typical releases ("
                 + ", ".join(f"{f / 1000:g}k {g:+.1f}" if f >= 1000 else f"{f} {g:+.1f}" for f, g in _STAGE["release_eq"].items())
                 + " dB) - on the melody only; drums and bass untouched")
    if _STAGE.get("guide_eased"):
        L.append(f"   Producer (did): followed the link's melody/groove at strength {_STAGE['guide_eased']:.2f} - less of the upload's sound texture")
    if _STAGE.get("stemless"):
        L.append("   Engineer (did): mastered straight from the take (no stem split) - tone, hook lift, mono bass, wider air")
    else:
        L.append("   Engineer (did): master with mono bass (<120 Hz) and slightly wider air (>6 kHz)")
    L.append("3) TEAM REVIEW BEFORE DELIVERY - who complained, and the fix")
    tr = _STAGE.get("team_revision")
    if tr:
        for c in tr["changes"]:
            who, _, rest = c.partition(": ")
            what, _, fix = rest.partition(" -> ")
            L.append(f"   {who} (complained): {what} -> fix: {fix}")
        L.append(f"   re-mastered -> team {tr['team_before']} -> {tr['team_after']}/10"
                 + (f", clarity {tr['clarity'][0]:.2f} -> {tr['clarity'][1]:.2f}" if tr.get("clarity") else "") + ": "
                 + ("delivered the REVISED mix" if tr["kept"] else
                    "the team liked it more, but the critic's overall listening score dropped - kept the first mix" if tr.get("critic_dropped") else
                    "the first mix was better - delivered that one"))
    elif _STAGE.get("review_skipped"):
        L.append("   asked for " + ", ".join(_STAGE["review_skipped"]) + " - tone moves a clean take never gets (no EQ across the "
                 "whole mix), so no re-master: the same beat would come back (saves 1-2 min)")
    else:
        L.append("   nobody asked for changes - delivered the first mix")
    tl_ = _STAGE.get("timeline") or []
    if tl_:
        bad_ = [x for x in tl_ if x[4] and not x[4][0].startswith("(DJ")]
        L.append(f"3b) DETAILED LISTEN - the finished beat, section by section ({len(tl_)} x 10 s): "
                 + ("every section passes every role" if not bad_ else f"{len(bad_)} section(s) with a note"))
        for t_, cl_, dr_, pal_, notes_ in tl_:
            if notes_ or t_ == tl_[0][0]:
                L.append(f"   {t_}  clarity {cl_:.2f}  drums {dr_:.2f}" + (f"  instruments {pal_ * 100:.0f}%" if pal_ is not None else "")
                         + ("  - " + "; ".join(notes_) if notes_ else ""))
    L.append("4) PLAN vs RESULT - each member's goal, checked by measurement")
    mix = ev.get("mix") or {}
    def mark(ok):
        return "OK    " if ok else "MISSED"
    if ref_prof and mix.get("bass") is not None:
        db, hr = mix["bass"] - ref_prof["bass"], (mix["high"] + 0.002) / (ref_prof["high"] + 0.002)
        L.append(f"   {mark(abs(db) < 0.08 and 0.5 < hr < 2 and mix['high'] >= 0.9 * RELEASE_RANGE['high_min'])} Engineer: tone - target "
                 f"{ref_prof['bass'] * 100:.0f}% bass / {ref_prof['high'] * 100:.1f}% highs, got {mix['bass'] * 100:.0f}% / {mix['high'] * 100:.1f}%"
                 f" (releases: at least {RELEASE_RANGE['high_min'] * 100:.1f}% highs)")
        w_t = min(float(ref_prof['width']), 0.45)   # releases sit ~0.2-0.45; an unusually wide upload isn't the bar
        if _STAGE.get("width_in") is not None:      # ...and only as wide as the take can go WITHOUT smear (gentle side lift)
            w_t = min(w_t, max(0.18, float(_STAGE["width_in"]) * MASTER_SIDE_MID_MAX))
        w_hi = max(w_t + 0.15, 0.38)
        if _STAGE.get("width_narrowed"):   # pulled in on purpose (echo): a little under the reference is fine
            w_t = min(w_t, 0.36)
        L.append(f"   {mark(w_t - 0.03 <= mix['width'] <= w_hi)} Producer: width - {w_t:.2f} to {w_hi:.2f} "
                 f"(wider = echoey, instruments out of place), got {mix['width']:.2f}")
    au_ = _STAGE.get("auditions") or {}
    fin_cl = (ev.get("aspects") or {}).get("clarity")
    if _STAGE.get("take_body_cl") is not None and _STAGE.get("beat_body_cl") is not None:
        L.append(f"   {mark(_STAGE['beat_body_cl'] >= _STAGE['take_body_cl'] - 0.08)} Engineer: the take's clarity survives the mix "
                 f"(the body, without the filtered intro/outro) - take {_STAGE['take_body_cl']:.2f}, finished beat {_STAGE['beat_body_cl']:.2f}")
        lm_ = _clarity_loss_map()
        if lm_ and _STAGE['beat_body_cl'] < _STAGE['take_body_cl'] - 0.08:
            hs_ = (_STAGE.get("hooks") or {}).get("sections") or []
            def _vtag(t):
                return "" if any(a_ - 5 <= t <= b_ - 5 for a_, b_ in hs_) or not hs_ else " verse, lowered"
            L.append("          where it was lost: " + ", ".join(f"{_mmss(t)} ({a:.2f} -> {b:.2f}{_vtag(t)})" for t, a, b in lm_))
        cc_ = _STAGE.get("control_body_cl")
        if cc_ is not None:
            tb_, bb_ = _STAGE['take_body_cl'], _STAGE['beat_body_cl']
            verdict_ = ("the listening model marks LOUDNESS itself as less clear - most of this 'loss' is not real damage"
                        if cc_ <= bb_ + 0.05 else
                        "the master itself costs clarity (the control kept it) - a mastering stage is to blame"
                        if cc_ >= tb_ - 0.04 else
                        "part loudness bias, part the master")
            L.append(f"          control (the take with only the master's level moves - same loudness, same quieter verses): {cc_:.2f} -> {verdict_}")
    elif au_.get("clarity") and fin_cl is not None:
        raw_cl = au_["clarity"][au_["kept"] - 1]
        L.append(f"   {mark(fin_cl >= raw_cl - 0.10)} Engineer: the take's clarity survives the mix - take {raw_cl:.2f}, finished beat {fin_cl:.2f}")
    ch_r = _STAGE.get("chokes")
    if ch_r:
        L.append(f"   {mark(ch_r['beat'] <= ch_r['take'] + 1)} Engineer: instruments keep their sustain - choked notes: take {ch_r['take']}, "
                 f"finished beat {ch_r['beat']}")
    tl_g = _STAGE.get("timeline_glitches")
    if tl_g is not None:
        L.append(f"   {mark(tl_g['total'] <= 2)} Engineer: glitch-free instruments - {tl_g['total']} glitch(es) left"
                 + (f" (at {', '.join(tl_g['where'][:4])})" if tl_g["where"] else ""))
    ic_ = _STAGE.get("instr_check") or {}
    if ic_.get("n"):
        L.append(f"   {mark(not ic_['missing'] and not ic_['outside'])} Producer: stays on the genre's instruments - heard "
                 + (', '.join(ic_['kept']) if ic_['kept'] else "none by name (the ear can't name this genre's instruments - "
                    "the balance check measures the lead instead)")
                 + (f"; missing {', '.join(ic_['missing'])}" if ic_["missing"] else "")
                 + (f"; doesn't belong in the genre: {', '.join(ic_['outside'])}" if ic_["outside"] else ""))
    lu = chk.get("lufs")
    if lu is not None:
        gm_t = (_STAGE.get("gentle_master") or {}).get("lufs")
        if gm_t is not None:   # the gentle master chose a slightly quieter level on purpose (to keep clarity)
            L.append(f"   {mark(abs(lu - gm_t) <= 0.6)} Engineer: loudness - gentle master target {gm_t:.1f} LUFS "
                     f"(kept clarity instead of forcing -11), got {lu:.1f}")
        else:
            lt_ = float(_mix_profile().get("lufs", -11.0))
            L.append(f"   {mark(abs(lu - lt_) <= 1.5)} Engineer: loudness - target {lt_:g} LUFS for {_mix_profile().get('genre') or 'this genre'}, got {lu:.1f}")
    if h1:
        L.append(f"   {mark(h1 <= 60)} A&R: hook by 1:00 - Hook 1 at {h1 // 60}:{h1 % 60:02d}")
    mv = mix.get("mid_verse")
    if mv is not None:
        L.append(f"   {mark(mv <= 0.72)} Singer: open verses - vocal range {mv * 100:.0f}% of the non-bass sound (busy above 72%)")
    lift = chk.get("hook_lift_db")
    if lift is not None:
        want_ = max(1.5, float(_mix_profile().get("lift", 3.5)) - 0.5)
        L.append(f"   {mark(lift >= want_ - 0.05)} Listener/DJ: hooks stand out - lift {lift:+.1f} dB (want +{want_:g} or more for {_mix_profile().get('genre') or 'this genre'})")
    L.append(f"   {mark(no_fx or bool(_STAGE.get('dj_fx')))} DJ: transitions " + ("off, as asked" if no_fx else "added" if _STAGE.get("dj_fx") else "not added"))
    m_ = re.search(r"_(\d{2,3})BPM_", str(ev.get("name") or ""))
    if vb_used is not None and h1 and m_:
        bpm_ = int(m_.group(1))
        felt_ = bpm_ / 2 if bpm_ >= 105 else bpm_
        bars = int(round((h1 - max(0.0, float(chk.get("intro_sec") or 0))) / (240.0 / felt_)))
        L.append(f"   {mark(abs(bars - vb_used) <= 4)} Rapper: {vb_used}-bar verse planned, verse 1 really has {bars} bars"
                 + ("" if abs(bars - vb_used) <= 4 else " (the intro took the rest)" if bars < vb_used else ""))
    sp_ = ev.get("specialists") or {}
    if sp_.get("lines"):
        L.append("4b) SPECIALISTS - Arranger, Instrument Specialist, Reference Matcher, Head of Quality")
        L += ["   " + x for x in sp_["lines"]]
    L.append("5) FINAL PANEL - what each member says about the delivered beat")
    word = {"+": "likes", "-": "problem", ">": "suggests"}
    for p_ in ev.get("panel") or []:
        L.append(f"   {p_[0]} {p_[1]}/10:")
        notes = [x for x in p_[3] if x[0] != "+"][:2] + [x for x in p_[3] if x[0] == "+"][:2]   # problems + tips first
        L += [f"      {word[k]}: {t_}" for k, t_ in notes]
    try:
        L.append("6) " + _cr._team_verdict(ev.get("panel") or []))
    except Exception:
        pass
    L.append("=== END OF REPORT ===")
    return "\n".join(L) + "\n"
