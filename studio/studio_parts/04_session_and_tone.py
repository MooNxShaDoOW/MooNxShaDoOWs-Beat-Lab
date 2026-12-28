"""MooNxShaDoOW's Beat Lab - studio part 04: tone targets, hook arrangement and the stopwatch.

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


def _tone_targets(b, h, ref, mix=False):
    """(low dB, high dB) EQ moves. With a reference: move toward ITS tone (a dark heavy song stays dark and heavy).
    Without: MooNxShaDoOW's taste - heavy is fine, only extremes are fixed; dull only when really dull, harsh when too bright."""
    def gain(cur, tgt, lo, hi):
        cur = min(max(cur, 1e-4), 0.999)
        return max(lo, min(hi, 10 * np.log10((tgt / (1 - tgt)) * ((1 - cur) / cur))))
    if ref:
        tb = min(RELEASE_RANGE["bass_max"], max(0.40, float(ref.get("bass", 0.6))))
        th = min(0.07, max(0.004 if ref.get("real_top") else RELEASE_RANGE["high_min"], float(ref.get("high", 0.03))))
        if ref.get("real_top"):   # aimed at a real record of the genre (24 Dec): its own top end counts, dark or bright, half of the way
            g_low = gain(b, tb, -10.0, 2.0) if (b > tb + 0.05 or b < tb - 0.10) else 0.0
            return g_low, 0.5 * gain(h, th, -6.0, 5.0) if not 0.67 * th <= h <= 1.5 * th else 0.0
        g_low = gain(b, tb, -10.0, 2.0) if (b > tb + 0.05 or b < tb - 0.10) else 0.0
        if h > max(2.2 * th, 0.09):   # only real harshness - releases sit at ~4-8% highs, a crisp top is not a fault
            g_high = gain(h, max(th * 1.5, 0.06), -4.0, 0.0)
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


def _tone_fix(wav: str, apply: bool = True, ref=None):
    """Measure the played beat before mastering and EQ it toward a balanced tone.
    Works on the WAV in place, before splitting/mastering, so there is no extra MP3 generation loss."""
    try:
        r = _tc.analyze_track(wav, None, FFMPEG, FFPROBE)
        b, h = float(r.get("bass_share", 0.4)), float(r.get("high_share", 0.05))
        g_low, g_high = _tone_targets(b, h, ref)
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

_ADAPT = {}   # how this take is mixed and mastered (filled by _composed_beat_run, emptied after every job)


def _tmark(label: str) -> None:
    """Stopwatch: the time since the previous mark is booked under `label` (shown as 'Time:' in the report)."""
    try:
        _STAGE.setdefault("t_marks", [("start", time.time())]).append((label, time.time()))
    except Exception:
        pass
