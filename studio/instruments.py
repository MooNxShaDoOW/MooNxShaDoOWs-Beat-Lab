"""Playable instruments for the composer: every free pack + the studio's own sounds, as sample-based instruments.

Each instrument is a folder pattern under samples/. The note of each file is read from its NAME, and the pack's
octave numbering is CALIBRATED by measuring the real pitch of a few files (packs disagree: VCSL / VSCO / Weresax
call middle C 'C3', Karoryfer basses call it 'C4'). The result is cached in samples/_index/<name>.json.

Instrument.render(midi, velocity, seconds) -> mono or stereo float32 audio of one played note."""
import os
import re
import glob
import json
import random
import subprocess
import zlib
import numpy as np

SR = 44100
NOTE_RE = re.compile(r"(?:^|[_\-\s])([A-Ga-g])(#|b|s)?(-?\d)(?=[_\-\s.]|$)")
STEP = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
DYN = {"ppp": 0.05, "pp": 0.15, "p": 0.3, "mp": 0.45, "mf": 0.6, "f": 0.75, "ff": 0.9, "fff": 1.0,
       "quiet": 0.3, "soft": 0.3, "medium": 0.6, "loud": 0.9}
SKIP = re.compile(r"(?i)release|_rel_|_rel\.|noise|mute|perc_|fingering|pickrest|_fx_|gliss|blower|fall|buzz|harmon(?!ica)|straightm|ghost|fake")

# name: (folder globs under samples/, kind, release seconds, keep-file regex or None, default gain dB)
# kind: "sustain" (held as long as the note) or "decay" (rings out on its own: piano, guitar, pluck, mallets)
SPECS = {
    # pianos / keys
    "piano":          (["_packs/VCSL_Keys/Upright Piano, Y/Sustains/*"], "decay", 0.25, None, 0),
    "grand_piano":    (["_packs/VCSL_Keys/Grand Piano, K/Sustains/*", "_packs/VCSL_Keys/Grand Piano, K/*"], "decay", 0.25, r"(?i)sus", 0),
    "epiano":         (["studio_built/rhodes/*"], "decay", 0.3, None, 0),
    "epiano_soft":    (["studio_built/rhodes_soft/*"], "decay", 0.3, None, 0),
    "epiano_bell":    (["studio_built/rhodes_bell/*"], "decay", 0.3, None, 0),
    "epiano_trem":    (["studio_built/rhodes_trem/*"], "decay", 0.3, None, 0),   # Rhodes through the suitcase tremolo
    # MooNxShaDoOW 18 Dec: more CC0 instruments from VCSL (get_more_samples.bat -> _packs/VCSL_More)
    "vibraphone":     (["_packs/VCSL_More/*/*/Vibraphone/Soft Mallets"], "decay", 0.4, None, 0),
    "tenor_sax":      (["_packs/VCSL_More/*/*/Tenor Saxophone/Vibrato"], "sustain", 0.15, None, 0),
    "kalimba":        (["_packs/VCSL_More/*/*/Kalimba*"], "decay", 0.25, None, 0),
    "tubular_bells":  (["_packs/VCSL_More/*/*/Tubular Bells 1"], "decay", 0.6, None, -3),
    "hand_chimes":    (["_packs/VCSL_More/*/*/Hand Chimes"], "decay", 0.5, None, -2),
    "fm_piano":       (["_packs/VCSL_More/*/*/FM Piano"], "decay", 0.3, None, 0),
    # 19 Dec: "add any instruments if available and good quality" (VCSL, CC0) - checked: clean noise floor, clear pitch
    "ocarina":        (["_packs/VCSL_More/*/*/Ocarina, Typical/Sustains/Sus"], "sustain", 0.2, None, 0),
    "pipe_organ":     (["_packs/VCSL_More/*/*/Pipe Organ/Quiet"], "sustain", 0.4, None, -2),
    "saxello":        (["_packs/VCSL_More/*/*/Saxello/Vibrato"], "sustain", 0.2, None, 0),
    "balafon":        (["_packs/VCSL_More/*/*/Balafon/Soft Mallet"], "decay", 0.25, None, 0),
    "psaltery":       (["_packs/VCSL_More/*/*/Psaltery*/Pluck"], "decay", 0.25, None, -2),
    "wurli":          (["studio_built/wurli_reed/*"], "decay", 0.25, None, 0),
    "organ":          (["studio_built/organ_tonewheel/*"], "sustain", 0.12, None, -2),
    "organ_soft":     (["studio_built/organ_tonewheel_soft/*"], "sustain", 0.12, None, -2),
    # synths (studio-made)
    "supersaw_lead":  (["studio_built/supersaw_lead/*"], "sustain", 0.2, None, -2),
    "supersaw_pad":   (["studio_built/supersaw_pad/*"], "sustain", 0.8, None, -2),
    "synth_pad":      (["studio_built/synth2_pad/*"], "sustain", 0.8, None, -2),
    "pluck":          (["studio_built/synth2_pluck/*"], "decay", 0.15, None, 0),
    "bell":           (["studio_built/synth2_bell/*"], "decay", 0.4, None, 0),
    "synth_lead":     (["studio_built/synth2_lead/*"], "sustain", 0.15, None, -2),
    "dark_keys":      (["studio_built/synth2_dark_keys/*"], "decay", 0.3, None, 0),
    "brass_stab":     (["studio_built/synth2_brass/*"], "decay", 0.15, None, 0),
    "choir":          (["studio_built/choir2_ooh/*"], "sustain", 0.6, None, -2),
    "choir_aah":      (["studio_built/choir2_aah/*"], "sustain", 0.6, None, -2),
    # v3 (19 Dec): modelled in code (studio_synth.INSTR_V3) - legally clean, nothing sampled from anyone
    "nylon_guitar":   (["studio_built/nylon_guitar/*"], "decay", 0.15, None, 0),
    "banjo":          (["studio_built/banjo/*"], "decay", 0.12, None, 0),
    "harpsichord":    (["_packs/VCSL_More/*/*/Harpsichord, Flemish/Sustains/Low"], "decay", 0.15, None, -2),   # real; the modelled one until it's here
    "clavinet":       (["studio_built/clavinet/*"], "decay", 0.1, None, -2),
    "koto":           (["studio_built/koto/*"], "decay", 0.2, None, 0),
    "sitar":          (["studio_built/sitar/*"], "decay", 0.25, None, 0),
    "oud":            (["studio_built/oud/*"], "decay", 0.15, None, 0),
    "qanun":          (["studio_built/qanun/*"], "decay", 0.2, None, 0),
    "balalaika":      (["studio_built/balalaika/*"], "decay", 0.12, None, 0),
    "music_box":      (["studio_built/music_box/*"], "decay", 0.4, None, -2),
    "celesta":        (["studio_built/celesta/*"], "decay", 0.4, None, -1),
    "toy_piano":      (["studio_built/toy_piano/*"], "decay", 0.3, None, -1),
    "steel_drum":     (["studio_built/steel_drum/*"], "decay", 0.3, None, 0),
    "hang_drum":      (["studio_built/hang_drum/*"], "decay", 0.5, None, 0),
    "accordion":      (["studio_built/accordion/*"], "sustain", 0.15, None, -2),
    "harmonica":      (["studio_built/harmonica/*"], "sustain", 0.12, None, -2),
    "ney":            (["studio_built/ney/*"], "sustain", 0.2, None, -1),
    "duduk":          (["studio_built/duduk/*"], "sustain", 0.2, None, -1),
    "pan_flute":      (["studio_built/pan_flute/*"], "sustain", 0.2, None, -2),
    "theremin":       (["studio_built/theremin/*"], "sustain", 0.25, None, -2),
    "square_lead":    (["studio_built/square_lead/*"], "sustain", 0.1, None, -3),
    "analog_pad":     (["studio_built/analog_pad/*"], "sustain", 0.8, None, -2),
    "glass_pad":      (["studio_built/glass_pad/*"], "sustain", 0.8, None, -2),
    # orchestra (VSCO 2 CE)
    "strings":        (["_packs/VSCO2_CE/*/Strings/Violin Section/sus*", "_packs/VSCO2_CE/*/Strings/Viola Section/sus*",
                        "_packs/VSCO2_CE/*/Strings/Cello Section/sus*"], "sustain", 0.5, None, 0),
    "strings_pizz":   (["_packs/VSCO2_CE/*/Strings/Violin Section/[Pp]izz*", "_packs/VSCO2_CE/*/Strings/Viola Section/[Pp]izz*",
                        "_packs/VSCO2_CE/*/Strings/Cello Section/[Pp]izz*"], "decay", 0.15, None, 0),
    "strings_stac":   (["_packs/VSCO2_CE/*/Strings/Violin Section/[Ss]pic*", "_packs/VSCO2_CE/*/Strings/Viola Section/[Ss]pic*",
                        "_packs/VSCO2_CE/*/Strings/Cello Section/[Ss]pic*"], "decay", 0.12, None, 0),
    "harp":           (["_packs/VSCO2_CE/*/Strings/Harp"], "decay", 0.3, None, 0),
    "trumpet":        (["_packs/VSCO2_CE/*/Brass/Trumpet/sus"], "sustain", 0.2, None, 0),
    "horn":           (["_packs/VSCO2_CE/*/Brass/F Horn/sus"], "sustain", 0.3, None, 0),
    "trombone":       (["_packs/VSCO2_CE/*/Brass/Tenor Trombone/sus"], "sustain", 0.25, None, 0),
    "brass_stac":     (["_packs/VSCO2_CE/*/Brass/Trumpet/stac", "_packs/VSCO2_CE/*/Brass/F Horn/stac",
                        "_packs/VSCO2_CE/*/Brass/Tenor Trombone/stac"], "decay", 0.12, None, 0),
    "flute":          (["_packs/VSCO2_CE/*/Woodwinds/Flute/**"], "sustain", 0.2, None, 0),
    "clarinet":       (["_packs/VSCO2_CE/*/Woodwinds/Clarinet/**"], "sustain", 0.2, None, 0),
    "glock":          (["_packs/VSCO2_CE/*/Percussion/Glock"], "decay", 0.5, None, -4),
    "marimba":        (["_packs/VSCO2_CE/*/Percussion/Marimba"], "decay", 0.3, None, 0),
    "xylo":           (["_packs/VSCO2_CE/*/Percussion/Xylo"], "decay", 0.3, None, -2),
    # guitars / basses / saxes (Karoryfer)
    "guitar":         (["_packs/Karoryfer_Shinyguitar/*/Samples/electric"], "decay", 0.15, None, 0),
    "guitar_acoustic": (["_packs/Karoryfer_Shinyguitar/*/Samples/acoustic"], "decay", 0.15, None, 0),
    "guitar_hollow":  (["_packs/Karoryfer_Black_And_Green_Guitars/*/green/ord", "_packs/Karoryfer_Black_And_Green_Guitars/Samples/green/ord"],
                       "decay", 0.15, None, 0),
    # 22 Dec: the same hollow-body guitar's HAMMER-ONS (the note sounded by the fretting finger, no pick) - the Session
    # Player's slurs; an articulation of guitar_hollow, never offered as an instrument of its own
    "guitar_hollow_hammer": (["_packs/Karoryfer_Black_And_Green_Guitars/*/green/hammer", "_packs/Karoryfer_Black_And_Green_Guitars/Samples/green/hammer"],
                       "decay", 0.15, None, 0),
    "guitar_rock":    (["_packs/Karoryfer_Emilyguitar/*/notes"], "decay", 0.12, None, 0),
    "piano_knight":   (["_packs/VCSL_Keys/Upright Piano, Knight/Sustains"], "decay", 0.25, None, 0),          # (see UPGRADE)
    "tenor_sax_nv":   (["_packs/VCSL_More/*/*/Tenor Saxophone/Non-Vibrato"], "sustain", 0.15, None, 0),       # (see UPGRADE)
    "bass_guitar":    (["_packs/Karoryfer_Fashionbass/*/notes"], "decay", 0.08, None, 0),
    "bass_pick":      (["_packs/Karoryfer_Black_And_Blue_Basses/*/babyblue/reg", "_packs/Karoryfer_Black_And_Blue_Basses/Samples/babyblue/reg"],
                       "decay", 0.08, None, 0),
    "upright_bass":   (["_packs/Karoryfer_Meatbass/*/Samples/pizz"], "decay", 0.1, None, 0),
    # 19 Dec: more real CC0 recordings already on every PC (VSCO 2 CE, VS Upright Nr. 1) - never offered before
    "trumpet_muted":  (["_packs/VSCO2_CE/*/Brass/Trumpet/harmonM-sus"], "sustain", 0.2, r"harmonM", 0),
    "horn_muted":     (["_packs/VSCO2_CE/*/Brass/F Horn/mute"], "sustain", 0.25, None, 0),
    "tuba":           (["_packs/VSCO2_CE/*/Brass/Tuba/sus"], "sustain", 0.25, None, -1),
    "strings_trem":   (["_packs/VSCO2_CE/*/Strings/Cello Section/trem"], "sustain", 0.4, None, 0),
    "bass_bowed":     (["_packs/VSCO2_CE/*/Strings/Solo Contrabass/SusVib"], "sustain", 0.35, None, 0),
    "upright_piano":  (["_packs/VSCO2_CE/*/Keys/Upright Nr1"], "decay", 0.25, None, 0),
    "alto_sax":       (["_packs/Karoryfer_Weresax/*/Samples/alto"], "sustain", 0.15, r"_dnm", 0),
    "bari_sax":       (["_packs/Karoryfer_Bear_Sax/*/Samples", "_packs/Karoryfer_Bear_Sax/Samples"], "sustain", 0.15, r"(?i)close", 0),
}
# 22 Dec (variety 7, MooNxShaDoOW: "rebuild coded instruments to a higher quality ... so they sound how they are supposed
# to"): the studio's modelled instruments rebuilt from how the real ones make their sound (studio_synth v7 - the sources
# are written there). Hidden ids, reached through UPGRADE7 for new beats; old beats keep the old models.
SPECS.update({
    "epiano7":       (["studio_built/rhodes7/*"], "decay", 0.3, None, 0),
    "epiano7_soft":  (["studio_built/rhodes7_soft/*"], "decay", 0.3, None, 0),
    "epiano7_bell":  (["studio_built/rhodes7_bell/*"], "decay", 0.3, None, 0),
    "epiano7_trem":  (["studio_built/rhodes7_trem/*"], "decay", 0.3, None, 0),
    "wurli7":        (["studio_built/wurli7/*"], "decay", 0.25, None, 0),
    "organ7":        (["studio_built/organ7/*"], "sustain", 0.12, None, -2),
    "organ7_soft":   (["studio_built/organ7_soft/*"], "sustain", 0.12, None, -2),
    "music_box7":    (["studio_built/music_box7/*"], "decay", 0.4, None, -2),
    "celesta7":      (["studio_built/celesta7/*"], "decay", 0.4, None, -1),
    "toy_piano7":    (["studio_built/toy_piano7/*"], "decay", 0.3, None, -1),
    "choir7":        (["studio_built/choir7_ooh/*"], "sustain", 0.6, None, -2),
    "choir7_aah":    (["studio_built/choir7_aah/*"], "sustain", 0.6, None, -2),
    "accordion7":    (["studio_built/accordion7/*"], "sustain", 0.15, None, -2),
    "harmonica7":    (["studio_built/harmonica7/*"], "sustain", 0.12, None, -2),
    "steel_drum7":   (["studio_built/steel_drum7/*"], "decay", 0.3, None, 0),
    "hang_drum7":    (["studio_built/hang_drum7/*"], "decay", 0.5, None, 0),
})
# 25 Dec (version 41): four winds that never sounded like themselves, measured note by note. Hidden ids, reached through UPGRADE41:
# old beats keep the old ones, so they replay exactly.
#   baritone sax -> "close" in this pack is the key pads closing, not a close microphone: it played clicks. Now the held notes
#   clarinet     -> its octave was measured wrong and it sounded one to two octaves too high
#   French horn  -> the same fault the other way: an octave too low, down in the bass
#   flute, clarinet -> held notes were often played with the short (staccato) recordings and stopped after a fifth of a second
SPECS.update({
    "bari_sax41":    (["_packs/Karoryfer_Bear_Sax/*/Samples", "_packs/Karoryfer_Bear_Sax/Samples"], "sustain", 0.15, r"(?i)_looped_[pf]\.", 0),
    "clarinet41":    (["_packs/VSCO2_CE/*/Woodwinds/Clarinet/susLong"], "sustain", 0.2, None, 0),
    "horn41":        (["_packs/VSCO2_CE/*/Brass/F Horn/sus"], "sustain", 0.3, None, 0),
    "flute41":       (["_packs/VSCO2_CE/*/Woodwinds/Flute/susNV"], "sustain", 0.2, None, 0),
    #   kalimba, xylophone, hand chimes -> they sounded an octave above the note that was written; the kalimba was fine-tuned around the
    #                                      wrong octave too, so its keys were out of tune
    #   choir        -> the model's mouth was so narrow that an "aah" had no ground tone and an "ooh" was almost a whistle (studio_synth.choir41)
    "kalimba41":     SPECS["kalimba"],
    "xylo41":        SPECS["xylo"],
    "hand_chimes41": SPECS["hand_chimes"],
    "choir41":       (["studio_built/choir41_ooh/*"], "sustain", 0.6, None, -2),
    "choir41_aah":   (["studio_built/choir41_aah/*"], "sustain", 0.6, None, -2),
})
# Version 43: recordings that are a little out of tune, each file read on its own (true_pitch): the harp and the upright bass flat on some strings, the glockenspiel
# and the xylophone 10 to 17 cents sharp. Hidden ids, reached through UPGRADE43.
SPECS.update({"harp43": SPECS["harp"], "upright_bass43": SPECS["upright_bass"], "glock43": SPECS["glock"], "xylo43": SPECS["xylo"]})
BUILT_ONLY = {k for k, v in SPECS.items() if all(g.startswith("studio_built/") for g in v[0])}


# VCSL names notes with C3 = middle C (measured on its vibraphone and tenor sax: +12). The kalimba's and tubular bells'
# overtones fool the pitch measure (it read the kalimba 3 octaves low), so all VCSL_More packs use the known +12.
FIXED_OCTAVE = {"vibraphone": 12, "tenor_sax": 12, "tubular_bells": 12, "kalimba": 0,
                "ocarina": 12, "pipe_organ": 12, "saxello": 12, "balafon": 12, "psaltery": 12,
                "trumpet_muted": 12, "horn_muted": 12, "tenor_sax_nv": 12, "piano_knight": 12, "tuba": 12, "strings_trem": 12, "bass_bowed": 12, "upright_piano": 0,
                "bari_sax41": 12, "clarinet41": 12, "horn41": 12, "flute41": 12, "kalimba41": 12, "xylo41": 12, "xylo43": 12, "hand_chimes41": 12}   # measured 19 Dec   # (fm_piano: measured as usual)
FINE_TUNE = {"kalimba", "kalimba41"}   # a Kenyan mbira is tuned its own way (~half a semitone flat): each file's real pitch is used


def fine_pitch(path, nominal, ffmpeg="ffmpeg"):
    """The file's real pitch (fractional midi): the strongest peak within a semitone of its nominal note, in the
    ringing part (0.3-1.5 s). The nominal note if nothing clear is there."""
    try:
        x = _decode(path, ffmpeg).mean(axis=1)[int(0.3 * SR): int(1.5 * SR)]
        if len(x) < SR // 4:
            return nominal
        sp = np.abs(np.fft.rfft(x * np.hanning(len(x))))
        fr = np.fft.rfftfreq(len(x), 1 / SR)
        lo, hi = 440 * 2 ** ((nominal - 1 - 69) / 12), 440 * 2 ** ((nominal + 1 - 69) / 12)
        band = (fr >= lo) & (fr <= hi)
        if not band.any() or sp[band].max() < 0.05 * sp.max():
            return nominal
        f = fr[band][np.argmax(sp[band])]
        return float(69 + 12 * np.log2(f / 440.0))
    except Exception:
        return nominal

def true_pitch(path, nominal, ffmpeg="ffmpeg"):
    """Version 43: the file's real pitch by two ways that must agree. Its first four partials, the strong ones counting most; and, where the note is low enough for
    it, the period of the wave itself. (fine_pitch looks at one peak, on a grid too coarse for a bass.) The nominal note when they don't agree."""
    try:
        x = _decode(path, ffmpeg).mean(axis=1).astype(float)
        on = int(np.argmax(np.abs(x) > 0.1 * np.abs(x).max()))
        a = x[on + SR // 10: on + 9 * SR // 10]
        if len(a) < SR // 5:
            return nominal
        a, f0, n = a - a.mean(), 440 * 2 ** ((nominal - 69) / 12), 1 << 18
        F = np.abs(np.fft.rfft(a * np.hanning(len(a)), n))
        got = []
        for h in (1, 2, 3, 4):
            i0, i1 = (int(h * f0 * 2 ** (c / 1200) * n / SR) for c in (-70, 70))
            if i1 >= len(F) - 2:
                break
            j = i0 + int(np.argmax(F[i0:i1 + 1]))
            if i0 < j < i1:
                p, q, r = np.log(F[j - 1:j + 2] + 1e-12)
                got.append((1200 * np.log2((j + 0.5 * (p - r) / (p - 2 * q + r)) * SR / n / (h * f0)), F[j] / h))
        if not got:
            return nominal
        got.sort()
        w = np.cumsum([v for _, v in got])
        c = got[int(np.searchsorted(w, w[-1] / 2))][0]
        if f0 < 260:
            from scipy.signal import butter, sosfiltfilt
            y = sosfiltfilt(butter(2, 4.5 * f0, "lp", fs=SR, output="sos"), a)
            k = max(1, round(0.045 * f0))
            T = k * SR / f0
            lo, hi = int(T * 2 ** (-60 / 1200)), int(T * 2 ** (60 / 1200)) + 2
            m = len(y) - hi - 1
            s = np.array([2 * np.dot(y[:m], y[l:l + m]) / (np.dot(y[:m], y[:m]) + np.dot(y[l:l + m], y[l:l + m]) + 1e-12) for l in range(lo, hi + 1)])
            i = int(np.argmax(s))
            if i in (0, len(s) - 1) or s[i] < 0.6:
                return nominal
            c2 = -1200 * np.log2((lo + i + 0.5 * (s[i - 1] - s[i + 1]) / (s[i - 1] - 2 * s[i] + s[i + 1])) / T)
            if abs(c - c2) > 15:
                return nominal
            c = (c + c2) / 2
        return float(nominal + c / 100)
    except Exception:
        return nominal


FALLBACK = {   # 19 Dec: the real (VCSL) harpsichord; the studio's modelled one plays until it is downloaded
    "harpsichord": ["studio_built/harpsichord/*"],
    # MooNxShaDoOW 18 Dec: the keys/organ/choir were remade (studio_synth v2, new folders); until those are built on a PC
    "epiano": ["studio_built/epiano_classic/*"], "epiano_soft": ["studio_built/epiano_soft/*"],   # the old ones play
    "epiano_bell": ["studio_built/epiano_bell/*"], "wurli": ["studio_built/wurli/*"],
    "organ": ["studio_built/organ_gospel/*"], "organ_soft": ["studio_built/organ_soft/*"],
    "choir": ["studio_built/choir_ooh/*"], "epiano_trem": ["studio_built/epiano_classic/*"],
    "synth_pad": ["studio_built/synth_pad/*"], "pluck": ["studio_built/synth_pluck/*"], "bell": ["studio_built/synth_bell/*"],
    "synth_lead": ["studio_built/synth_lead/*"], "dark_keys": ["studio_built/synth_dark_keys/*"],
    "brass_stab": ["studio_built/synth_brass_stab/*"],   # (18 Dec: the SoundCraft synths, remade as code - synth2_*) "choir_aah": ["studio_built/choir_aah/*"],
}

def parse_note(name: str):
    """Note number + dynamic (0..1, None) from a sample file name, in the FILE's own octave numbering."""
    base = os.path.splitext(os.path.basename(name))[0]
    m = NOTE_RE.search(base)
    if not m:
        return None, None
    acc = {"#": 1, "s": 1, "b": -1}.get(m.group(2) or "", 0)
    midi = 12 * (int(m.group(3)) + 1) + STEP[m.group(1).lower()] + acc
    dyn = None
    for tok in re.split(r"[_\-\s.]", base.lower()):
        if tok in DYN:
            dyn = DYN[tok]
        mv = re.fullmatch(r"(?:vl|v|dyn)(\d)", tok)
        if mv:
            dyn = int(mv.group(1)) / 10.0   # rescaled per instrument below
    return midi, dyn


def _decode(path: str, ffmpeg: str = "ffmpeg"):
    """Float32 (n, ch) at 44.1 kHz. soundfile first (wav/flac), ffmpeg as the fallback."""
    try:
        import soundfile as sf
        x, sr = sf.read(path, dtype="float32", always_2d=True)
        if sr != SR:
            n = int(round(len(x) * SR / sr))
            idx = np.linspace(0, len(x) - 1, n)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1).astype(np.float32)
        return x
    except Exception:
        b = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                           capture_output=True, check=True).stdout
        return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def measure_midi(x) -> float:
    """Played pitch of a sample (harmonic product spectrum on 0.15-0.75 s): float MIDI, or None."""
    m = x.mean(axis=1) if x.ndim > 1 else x
    seg = m[int(0.15 * SR):int(0.75 * SR)]
    if len(seg) < int(0.2 * SR) or float(np.abs(seg).max()) < 1e-4:
        return None
    seg = seg - seg.mean()
    n = len(seg)
    S = np.abs(np.fft.rfft(seg * np.hanning(n), 4 * n))
    f = np.fft.rfftfreq(4 * n, 1 / SR)
    hps = S.copy()
    for h in (2, 3, 4):
        d = S[::h]
        hps[:len(d)] *= d
    msk = (f > 25) & (f < 2500)
    fr = float(f[msk][np.argmax(hps[msk])])
    return 69 + 12 * np.log2(fr / 440.0) if fr > 0 else None


class Instrument:
    def __init__(self, name, samples_dir, ffmpeg="ffmpeg"):
        self.name = name
        self.root = samples_dir
        self.ffmpeg = ffmpeg
        globs, self.kind, self.release, keep, self.gain_db = SPECS[name]
        self.zones = self._index(globs, keep)
        self.cache = {}

    # ---------- index (cached) ----------
    def _files(self, globs, keep):
        out = []
        for g in globs:
            for d in glob.glob(os.path.join(self.root, g), recursive=True):
                cands = [d] if os.path.isfile(d) else glob.glob(os.path.join(d, "*.*"))
                for p in cands:
                    b_ = os.path.basename(p)                                # a keep pattern beats SKIP (the muted trumpet's 'harmonM' files)
                    if p.lower().endswith((".wav", ".flac")) and ".part." not in p and (not SKIP.search(b_) or (keep and re.search(keep, b_))):
                        if keep is None or re.search(keep, os.path.basename(p)):
                            out.append(p)
        return sorted(set(out))

    def _index(self, globs, keep):
        files = self._files(globs, keep)
        if not files and self.name in FALLBACK:                         # v2 sound not built yet: the old one meanwhile
            files = self._files(FALLBACK[self.name], keep)
        if not files:
            return []
        idx_dir = os.path.join(self.root, "_index")
        idx_p = os.path.join(idx_dir, f"{self.name}.json")
        stamp = f"{len(files)}:{os.path.basename(files[0])}:{os.path.basename(files[-1])}"
        try:
            with open(idx_p, encoding="utf-8") as fh:
                c = json.load(fh)
            if c.get("stamp") == stamp and not (self.name.endswith("41") and self.name in FIXED_OCTAVE and f" {FIXED_OCTAVE[self.name]:+d} " not in c.get("calibration", "")):
                here = [z for z in c["zones"] if os.path.exists(z["file"])]
                if len(here) == len(c["zones"]):
                    return here                                         # (else the studio was moved: the list is made again for this place)
        except Exception:
            pass
        zones = []
        for p in files:
            midi, dyn = parse_note(p)
            if midi is not None:
                zones.append({"file": p, "midi": midi, "dyn": dyn})
        if not zones:
            return []
        dyns = sorted({z["dyn"] for z in zones if z["dyn"] is not None})   # dynamics -> 0..1 within this instrument
        for z in zones:
            z["dyn"] = 0.6 if z["dyn"] is None or len(dyns) < 2 else (dyns.index(z["dyn"]) / (len(dyns) - 1))
        offset, how = 0, "studio-made (exact names)"
        if self.name in FIXED_OCTAVE:     # packs whose numbering is known (bell-like sounds fool the pitch measure)
            offset = FIXED_OCTAVE[self.name]
            how = f"known numbering -> names {'+' if offset >= 0 else ''}{offset} semitones"
        elif self.name not in BUILT_ONLY:   # calibrate the pack's octave numbering by measuring real pitch
            deltas = []
            mids = sorted(zones, key=lambda z: (abs(z["dyn"] - 0.6), z["midi"]))
            pick = sorted(mids[:40], key=lambda z: z["midi"])
            for z in pick[len(pick) // 4: len(pick) // 4 + 6] or pick[:6]:
                try:
                    mm = measure_midi(_decode(z["file"], self.ffmpeg))
                    if mm is not None:
                        deltas.append(mm - z["midi"])
                except Exception:
                    continue
            if deltas:
                octs = [12 * round(d / 12.0) for d in deltas]
                offset = max(set(octs), key=octs.count)   # the octave most files agree on (one odd reading can't win)
                how = f"measured {len(deltas)} files -> names {'+' if offset >= 0 else ''}{offset} semitones"
        for z in zones:
            z["midi"] += offset
        if self.name in UPGRADE43.values():
            for z in zones:
                z["note"], z["midi"] = z["midi"], round(true_pitch(z["file"], z["midi"], self.ffmpeg), 2)
            how += " + each file's own tuning"
        if self.name in FINE_TUNE:
            for z in zones:
                z["midi"] = round(fine_pitch(z["file"], z["midi"], self.ffmpeg), 2)
            how += " + each file's own tuning"
        try:
            os.makedirs(idx_dir, exist_ok=True)
            with open(idx_p + ".tmp", "w", encoding="utf-8") as fh:
                json.dump({"stamp": stamp, "calibration": how, "zones": zones}, fh)
            os.replace(idx_p + ".tmp", idx_p)
        except Exception:
            pass
        return zones

    @property
    def ok(self):
        return bool(self.zones)

    @property
    def layers(self) -> int:
        """How many recorded strengths (velocity layers) this instrument has."""
        return len({round(z["dyn"], 3) for z in self.zones})

    def release_note(self, midi: float, vel: float, rng=random):
        """The key-release sound for this note (None when the instrument has none): the nearest recorded release, at the
        same loudness scale as its notes (scaled by the note's own sustain sample) and a little softer for soft notes."""
        if self.name not in RELEASES or not self.zones:
            return None
        if not hasattr(self, "_rel"):
            rel_ = []                                                   # built aside, then set in one step: two beats
            try:                                                        # played side by side never see half a list
                off = 0
                z0 = self.zones[0]
                pm, _ = parse_note(z0["file"])
                off = int(round(z0["midi"] - pm)) if pm is not None else 0     # the same octave numbering as its notes
                for g in RELEASES[self.name]:
                    for p in sorted(glob.glob(os.path.join(self.root, g, "*.*"))):
                        if p.lower().endswith((".wav", ".flac")):
                            m_, _ = parse_note(p)
                            if m_ is not None:
                                rel_.append({"file": p, "midi": m_ + off})
            except Exception:
                rel_ = []
            self._rel = rel_
        if not self._rel:
            return None
        dmin = min(abs(z["midi"] - midi) for z in self._rel)
        z = rng.choice([z for z in self._rel if abs(z["midi"] - midi) <= dmin + 1e-6])
        key = ("rel", z["file"])
        if key not in self.cache:
            try:
                x = _decode(z["file"], self.ffmpeg)
            except Exception:
                return None
            if x.shape[1] == 1:
                x = np.repeat(x, 2, axis=1)
            # the same gain its notes got: the nearest sustain sample's normalisation
            zs = min(self.zones, key=lambda q: (abs(q["midi"] - z["midi"]), abs(q["dyn"] - 0.6)))
            raw = _decode(zs["file"], self.ffmpeg)
            r = float(np.sqrt(np.mean(raw[: int(0.6 * SR)] ** 2))) + 1e-9
            self.cache[key] = (x[:, :2] * (0.1 / r)).astype(np.float32)
        y = self.cache[key]
        ratio = 2 ** ((midi - z["midi"]) / 12.0)
        if abs(ratio - 1.0) > 1e-4:
            pos = np.arange(0, len(y) - 1, ratio)
            y = np.stack([np.interp(pos, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1).astype(np.float32)
        return (y * (0.5 + 0.5 * float(min(1.0, max(0.05, vel))))).astype(np.float32)

    def range(self):
        ms = [z.get("note", z["midi"]) for z in self.zones]
        return (min(ms), max(ms)) if ms else (0, 0)

    # ---------- playing ----------
    near = False

    def _layer(self, midi, vel):
        """The recordings of the strength that fits best. Version 72 (closest()): only one that has something near this key, else the next strength. A harp with two loud strings,
        one very low and one very high, played every loud note from them, up to four octaves away; two of three flute notes and half of the horn's were stretched like that."""
        off = lambda z: abs(z["dyn"] - vel)
        if self.near:
            far = lambda z: abs(z.get("note", z["midi"]) - midi)
            most = max(3, min(map(far, self.zones)) + 1)
            for q in sorted({round(off(z), 6) for z in self.zones}):
                layer = [z for z in self.zones if abs(off(z) - q) <= 1e-5]
                if min(map(far, layer)) <= most:
                    return layer
        best = min(map(off, self.zones))
        return [z for z in self.zones if off(z) <= best + 1e-6]

    def _load(self, path):
        if path not in self.cache:
            x = _decode(path, self.ffmpeg)
            if x.shape[1] == 1:
                x = np.repeat(x, 2, axis=1)
            x = x[:, :2]
            body = x[: int(0.6 * SR)]
            r = float(np.sqrt(np.mean(body ** 2))) + 1e-9
            self.cache[path] = (x * (0.1 / r)).astype(np.float32)   # every sample at the same loudness
        return self.cache[path]

    def render(self, midi: float, vel: float, seconds: float, rng=random):
        """One note: nearest recorded note (same dynamic layer), resampled to the exact pitch, held `seconds`
        (sustain instruments) or left to ring (decay instruments), then a click-free release."""
        if not self.zones:
            return None
        vel = float(min(1.0, max(0.05, vel)))
        layer = self._layer(midi, vel)
        near = lambda z: abs(z.get("note", z["midi"]) - midi)                 # (by the written note: every take of a key keeps its turn, whatever its tuning)
        dmin = min(near(z) for z in layer)
        cands = [z for z in layer if near(z) <= dmin + 1e-6]
        z = rng.choice(cands)                                          # round-robins: a different take each hit
        return self._play(z, self._load(z["file"]), z["file"], midi, vel, seconds)

    def _play(self, z, x, key, midi, vel, seconds):
        ratio = 2 ** ((midi - z["midi"]) / 12.0)
        rel = int(self.release * SR)
        want = int(seconds * SR) + rel
        if self.kind == "decay":
            want = max(want, int(min(len(x) / max(ratio, 1e-3), (seconds + 2.5) * SR)))
        n_src = min(len(x) - 2, int(want * ratio) + 2)
        if n_src < 64:
            return None
        if abs(ratio - 1.0) > 1e-4:
            ck_ = (key, ratio, n_src)                                   # 22 Dec (speed): the same note at the same length is
            y = _RS_CACHE.get(ck_)                                      # resampled once per session, then copied
            if y is None:
                pos = np.arange(0, n_src, ratio)
                y = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
                _rs_put(ck_, y)
            y = y.copy()
        else:
            y = x[:n_src].copy()
        hold = min(len(y), int(seconds * SR))
        if self.kind == "sustain" and len(y) > hold:
            r_ = min(rel, len(y) - hold)
            y = y[: hold + r_]
            y[hold:] *= np.linspace(1, 0, len(y) - hold)[:, None] ** 2
        elif self.kind == "decay" and len(y) > hold + rel:
            y = y[: hold + rel]                                      # note-off: the string is damped
            y[hold:] *= np.linspace(1, 0, rel)[:, None] ** 2
        f = min(len(y), 64)
        y[:f] *= np.linspace(0, 1, f)[:, None]
        g = (0.25 + 0.75 * vel) ** 1.6 * 10 ** (self.gain_db / 20.0)
        return (y * g).astype(np.float32)

    # ---------- played by somebody (version 43)
    def _speech(self, path):
        """How this recording speaks: (seconds until half its loudness is there, until 80% is there, the last moment it is still held)."""
        key = ("speech", path)
        if key not in self.cache:
            k = 132                                                    # 3 ms
            e = np.abs(self._load(path)).max(axis=1)
            e = e[: max(1, len(e) // k) * k].reshape(-1, k).max(axis=1)
            e = np.convolve(e, np.ones(3) / 3, "same")
            top = e[: int(0.6 * SR / k)].max() + 1e-9
            slow = np.convolve(e, np.ones(17) / 17, "same")            # 50 ms
            mid = np.median(slow[len(slow) // 10: max(len(slow) // 10 + 1, len(slow) * 7 // 10)])
            held = np.nonzero(slow >= 0.7 * mid)[0]
            self.cache[key] = (float(np.argmax(e >= 0.5 * top)) * k / SR, float(np.argmax(e >= 0.8 * top)) * k / SR, float(held[-1] if len(held) else len(e)) * k / SR)
        return self.cache[key]

    def _held_on(self, path, need):
        """The recording, held for `need` samples: its middle comes round again, laid over itself where the waves meet."""
        x, end = self._load(path), int(self._speech(path)[2] * SR)
        a = max(int(0.35 * end), min(int(0.6 * SR), end // 2))
        xf = min(int(0.25 * SR), (end - a) // 3)
        if xf < 1024:
            return x, ""
        tail, best, w = x[end - xf:end].mean(axis=1), (-9.0, a), np.linspace(0, np.pi / 2, xf)[:, None]
        for s in range(a, min(a + int(0.03 * SR), end - 2 * xf), 8):   # (30 ms: a whole wave of the lowest note)
            q = x[s:s + xf].mean(axis=1)
            best = max(best, (float(np.dot(tail, q) / (np.sqrt(np.dot(tail, tail) * np.dot(q, q)) + 1e-9)), s))
        c, a = best
        times = 1 + max(0, int(np.ceil((need - end) / max(1, end - a - xf))))
        key = ("held", path, times)
        if key not in self.cache:
            join = (x[end - xf:end] * np.cos(w) + x[a:a + xf] * np.sin(w)) / np.sqrt(np.maximum(0.3, 1 + 2 * c * np.cos(w) * np.sin(w)))
            again = np.concatenate([x[a + xf:end - xf], join.astype(np.float32)])
            self.cache[key] = np.concatenate([x[:end - xf], join.astype(np.float32)] + [again] * (times - 1) + [x[a + xf:]])
        return self.cache[key], f"+{times}"

    def perform(self, midi, vel, seconds, rng=random, last=None, slur=False, ahead=True):
        """One note as its player times it -> (audio, how much earlier it starts, the take). The bow, the reed and the pipe speak late, so the player starts
        early (ahead); a slurred note has no attack of its own; a held note lasts as long as it is held; never the same take twice in a row (last)."""
        if not self.zones:
            return None, 0.0, None
        vel = float(min(1.0, max(0.05, vel)))
        layer = self._layer(midi, vel)
        far = lambda z: abs(z.get("note", z["midi"]) - midi)
        dmin = min(map(far, layer))
        cands = [z for z in layer if far(z) <= dmin + 1e-6]
        if last and any(z["file"] == last for z in cands):
            cands = [z for z in cands if z["file"] != last] or (self.name in TWO_HANDS and [z for z in layer if dmin < far(z) <= 2.1]) or cands
        z = rng.choice(cands)
        path, tag = z["file"], ""
        x, ratio = self._load(path), 2 ** ((midi - z["midi"]) / 12.0)
        half, full, end = self._speech(path)
        lead = min(0.12, max(0.0, half / ratio - 0.005)) if ahead else 0.0
        off = 0
        if slur and self.kind == "sustain":
            off = int(min(full, 0.2, 0.3 * len(x) / SR) * SR)
            lead = 0.012
        if self.kind == "sustain" and (seconds + lead) * SR * ratio + off > end * SR:
            x, tag = self._held_on(path, int((seconds + lead) * SR * ratio) + off)
        y = self._play(z, x[off:] if off else x, (path, tag, off) if tag or off else path, midi, vel, seconds + lead)
        if y is not None and off:
            k = min(len(y), int(0.028 * SR))
            y[:k] *= np.linspace(0, 1, k, dtype=np.float32)[:, None]
        return y, lead, path


TWO_HANDS = ("marimba", "xylo41", "xylo43", "balafon", "glock", "glock43", "strings_stac", "strings_pizz")   # recorded once per note: a repeated note takes the neighbour's bar or string every other time


CLOSE = 72                                       # the version from which a note is played from a recording near its key
NOT_ITSELF = {"kalimba41": r"_B4_k15_"}          # a file that isn't the note it is named after: it sounds an octave lower, between other tongues


def closest(inst, S):
    """The instrument as this beat plays it: from version 72 on every note comes from a recording near its key."""
    if not isinstance(inst, Instrument) or int((getattr(S, "replay", None) or {}).get("variety") or 1) < CLOSE:
        return inst
    if getattr(inst, "_closest", None) is None:
        import copy
        c = copy.copy(inst)
        c.near = True
        if inst.name in NOT_ITSELF:
            c.zones = [z for z in inst.zones if not re.search(NOT_ITSELF[inst.name], os.path.basename(z["file"]))] or inst.zones
        inst._closest = c
    return inst._closest


import threading as _th
_RS_CACHE = {}                 # (file, pitch ratio, length) -> resampled note (exactly what np.interp gives - same sound)
_RS_LOCK = _th.Lock()
_RS_MAX_BYTES = 300 * 2 ** 20  # at most ~300 MB; the oldest notes leave first
_RS_BYTES = [0]


def _rs_put(key, y):
    with _RS_LOCK:
        if key in _RS_CACHE or y.nbytes > _RS_MAX_BYTES // 8:
            return
        _RS_CACHE[key] = y
        _RS_BYTES[0] += y.nbytes
        while _RS_BYTES[0] > _RS_MAX_BYTES and _RS_CACHE:
            _RS_BYTES[0] -= _RS_CACHE.pop(next(iter(_RS_CACHE))).nbytes


_SYN_CACHE = {}   # (synth, note, length, velocity, the note it slides from) -> audio; 18 Dec: hooks repeat exactly


class _Synth:
    """Studio-made voices a genre needs that no free pack has (the genre's signature sound)."""
    ok = True
    kind = "decay"
    steady = False                                                      # version 43: the same note is the same sound in every session (Python's hash changes with every start)
    patch = None                                                        # this beat's own knobs (gfunk_play.bass_patch); None: as it always was

    def __init__(self, name):
        self.name = name
        self.last = None                                                # for the whistle's portamento

    def range(self):
        return {"cowbell808": (62, 90), "gfunk_whistle": (72, 96), "talkbox": (55, 79), "chip_lead": (64, 91), "fm_bass": (28, 55), "moog_bass": (28, 55), "reese": (26, 52),
                "dist_lead": (55, 88)}.get(self.name, (40, 90))

    def render(self, midi: float, vel: float, seconds: float, rng=random):
        vel = float(min(1.0, max(0.05, vel)))
        key = (self.name, round(float(midi), 2), round(float(seconds), 3), round(vel, 2), self.last) + ((tuple(sorted(self.patch.items())),) if self.patch else ()) + (("steady",) if self.steady else ())
        hit = _SYN_CACHE.get(key)
        if hit is not None:                                             # the same note again (hooks repeat): reuse it
            self.last = midi
            return hit.copy()
        y = self._render(midi, vel, seconds, random.Random(zlib.crc32(repr(key).encode()) if self.steady else hash(key) & 0xFFFFFFFF))   # its own dice: cached = fresh
        if y is not None:
            with _RS_LOCK:                                              # (renders may run side by side)
                if len(_SYN_CACHE) >= 160:
                    _SYN_CACHE.pop(next(iter(_SYN_CACHE)))              # oldest out - memory stays small
                _SYN_CACHE[key] = y
            return y.copy()
        return y

    def _render(self, midi, vel, seconds, rng):
        if self.name == "cowbell808":
            # the TR-808 cowbell: two square waves a fifth-ish apart (540/800 Hz at its native pitch), band-passed,
            # a fast decay - here pitched to the note so it can play the phonk melody
            f1 = 440.0 * 2 ** ((midi - 69) / 12.0)
            f2 = f1 * 1.48
            n = int((min(seconds, 0.45) + 0.25) * SR)
            t = np.arange(n) / SR
            sq = np.sign(np.sin(2 * np.pi * f1 * t)) + 0.8 * np.sign(np.sin(2 * np.pi * f2 * t))
            # band-pass around the partials: a smoothed difference of two one-pole low-passes
            def lp(x, fc):
                a = np.exp(-2 * np.pi * fc / SR)
                try:
                    from scipy.signal import lfilter
                    return lfilter([1 - a], [1, -a], x)
                except Exception:
                    k = max(1, int(SR / fc / 2))
                    return np.convolve(x, np.ones(k) / k, "same")
            y = lp(lp(sq, min(4500.0, f2 * 2.2)), min(6000.0, f2 * 3)) - lp(sq, f1 * 0.6)   # darker: less ping
            env = np.exp(-t / 0.06) * 0.75 + np.exp(-t / 0.28) * 0.25
            y = y * env
            y[:66] *= np.linspace(0, 1, 66)                                 # 1.5 ms soft start (no click)
        elif self.name == "gfunk_whistle":
            y = self._whine(midi, seconds, vel, rng)
        elif self.name == "talkbox":
            y = self._talkbox(midi, seconds, vel, rng)
        elif self.name == "chip_lead":
            y = self._chip(midi, seconds, vel, rng)
        elif self.name == "fm_bass":
            y = self._fm_bass(midi, seconds, vel, rng)
        elif self.name in ("moog_bass", "reese", "dist_lead"):
            y = self._moog(midi, seconds, self.patch) if self.patch and self.name == "moog_bass" else self._analog(midi, seconds)
        else:
            return None
        y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.25
        g = (0.25 + 0.75 * vel) ** 1.6
        return np.stack([y, y], 1).astype(np.float32) * g



    def _glide_pitch(self, midi, n, max_jump, glide_s):
        """Pitch (midi, per sample) gliding from the previous note when it was near - like a mono synth's portamento."""
        t = np.arange(n) / SR
        last, self.last = self.last, midi
        if last is None or not (0 < abs(last - midi) <= max_jump):
            return np.full(n, float(midi)), t
        k = 1.0 - np.exp(-t / (glide_s / 3.0))                         # exponential slide, settles in ~glide_s
        return last + (midi - last) * k, t

    @staticmethod
    def _additive(pitch, amp_fn, fmax=16000.0, hop=64):
        """Band-limited additive voice: harmonics 1..K of the (time-varying) pitch, each weighted by
        amp_fn(k, freq_k, idx). The weights change slowly, so they are worked out every `hop` samples (idx = those
        sample positions; amp_fn reads its own time curves at idx) and ramped linearly in between, block by block.
        Harmonic k is z**k (one complex multiply per sample, not a sin()). 18 Dec: ~3x faster, same sound."""
        f = 440.0 * 2 ** ((pitch - 69) / 12.0)
        n = len(f)
        nb = -(-n // hop)                                               # blocks of `hop` samples
        N = nb * hop
        fp = np.concatenate((f, np.full(N - n, f[-1]))) if N > n else f
        ph = 2 * np.pi * np.cumsum(fp) / SR
        idx = np.minimum(np.arange(nb + 1) * hop, n - 1)                # control points: block edges
        fc_ = f[idx]
        ramp = (np.arange(hop) / hop)[None, :]
        y = np.zeros((nb, hop))
        z = np.exp(1j * ph)
        zk = np.ones(N, dtype=np.complex128)
        for k in range(1, int(fmax / max(f.max(), 20.0)) + 1):
            zk *= z
            w = amp_fn(k, k * fc_, idx)
            if np.isscalar(w):
                if w == 0:
                    continue
                y += w * zk.imag.reshape(nb, hop)
            else:
                w = np.asarray(w, dtype=np.float64)
                y += (w[:-1, None] + (w[1:] - w[:-1])[:, None] * ramp) * zk.imag.reshape(nb, hop)
        return y.reshape(-1)[:n]

    def _whine(self, midi, seconds, vel, rng):
        """The G-funk 'whine' (MooNxShaDoOW 18 Dec: 'dr dre snoop 90s west coast'): a Minimoog lead - triangle + a little
        saw through a 24 dB low-pass that opens on the attack, portamento only into NEAR notes, vibrato that comes in
        late on held notes like a hand on the mod wheel, a hair of analog drift. Not a sine."""
        n = int((seconds + 0.16) * SR)
        pitch, t = self._glide_pitch(midi, n, 7, 0.11)
        late = np.clip((t - 0.28) / 0.45, 0.0, 1.0)
        drift = 0.03 * np.sin(2 * np.pi * (0.31 + 0.2 * rng.random()) * t + rng.random() * 6.28)
        pitch = pitch + 0.075 * np.sin(2 * np.pi * 5.6 * t) * late + drift   # vibrato depth ~7.5 cents
        f0 = 440.0 * 2 ** ((pitch - 69) / 12.0)
        fc = f0 * (2.2 + 2.6 * vel * np.exp(-t / 0.09))                  # filter: bright pluck, settles warm
        def amp(k, fk, idx):
            tri = (1.0 / k ** 2) * (1 if k % 4 == 1 else -1) if k % 2 else 0.0
            saw = 0.22 / k
            return (0.9 * tri + saw) / np.sqrt(1.0 + (fk / fc[idx]) ** 8)
        y = self._additive(pitch, amp, 12000.0)
        a = np.minimum(1.0, t / 0.006)
        r = np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / 0.16)) ** 2
        return y * a * r

    VOWELS = {"oo": (300, 870, 2240), "oh": (500, 900, 2400), "ah": (730, 1090, 2440), "eh": (530, 1840, 2480),
              "ee": (300, 2200, 2900), "ow": (600, 1000, 2400)}

    def _talkbox(self, midi, seconds, vel, rng):
        """Talk box (Zapp / Roger Troutman, 90s West Coast): a bright synth whose harmonics are shaped by a moving
        mouth - each note opens from 'oo' into a vowel and closes back to 'oo' at the end ('wow', 'yeah')."""
        n = int((seconds + 0.14) * SR)
        pitch, t = self._glide_pitch(midi, n, 5, 0.07)
        pitch = pitch + 0.06 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.3) / 0.4, 0.0, 1.0)
        v = rng.choice(["ah", "ah", "eh", "oh", "ow", "ee"])
        a_, b_ = np.array(self.VOWELS["oo"], float), np.array(self.VOWELS[v], float)
        open_ = np.minimum(1.0, t / 0.09) * np.where(t < max(seconds - 0.08, 0.05), 1.0,
                                                       np.clip(1 - (t - max(seconds - 0.08, 0.05)) / 0.12, 0, 1))
        F = a_[:, None] + (b_ - a_)[:, None] * open_[None, :]           # 3 formants over time
        B = np.array([90.0, 120.0, 180.0])[:, None]
        G = np.array([1.0, 0.7, 0.35])[:, None]
        def amp(k, fk, idx):
            src = 1.0 / k                                               # a saw-like source (the synth in the tube)
            res = (G / (1.0 + ((fk[None, :] - F[:, idx]) / B) ** 2)).sum(0)
            return src * res
        y = self._additive(pitch, amp, 7000.0)
        a = np.minimum(1.0, t / 0.01)
        r = np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / 0.12))
        return y * a * r

    def _chip(self, midi, seconds, vel, rng):
        """Plugg's 'video-game' lead: a band-limited pulse wave (25% duty, the NES-style square), instant attack,
        a slight drop to sustain, quick vibrato that only arrives on held notes."""
        n = int((seconds + 0.07) * SR)
        t = np.arange(n) / SR
        pitch = midi + 0.12 * np.sin(2 * np.pi * 6.2 * t) * np.clip((t - 0.22) / 0.2, 0.0, 1.0)
        duty = 0.25
        def amp(k, fk, idx):
            return np.sin(np.pi * k * duty) / k / np.sqrt(1.0 + (fk / 9000.0) ** 4)
        y = self._additive(pitch, amp, 14000.0)
        a = np.minimum(1.0, t / 0.002) * (0.78 + 0.22 * np.exp(-t / 0.12))
        r = np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / 0.06))
        return y * a * r

    def _fm_bass(self, midi, seconds, vel, rng):
        """The 90s R&B / new-jack FM bass (the Yamaha TX81Z 'slap' sound): a sine carrier modulated at 1:1 with
        a bright index that snaps shut - the pluck - then a round, deep body."""
        n = int((seconds + 0.09) * SR)
        t = np.arange(n) / SR
        f = 440.0 * 2 ** ((midi - 69) / 12.0)
        idx = 0.7 + (1.6 + 2.2 * vel) * np.exp(-t / 0.07)
        mod = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t))   # a touch of 'feedback' grit
        y = np.sin(2 * np.pi * f * t + idx * mod)
        y += 0.35 * np.sin(2 * np.pi * f * 0.5 * t) * (midi > 36)               # sub weight under the higher notes
        a = np.minimum(1.0, t / 0.002) * (0.65 + 0.35 * np.exp(-t / 0.25))
        r = np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / 0.08))
        return y * a * r

    def _moog(self, midi, seconds, p):
        """The synth bass with this beat's knobs: a wave, a quieter lower voice, a filter that opens and shuts on every note, some drive, and a thin middle that small speakers can play."""
        from scipy.signal import lfilter
        f = 440.0 * 2 ** ((midi - 69) / 12.0)
        last, self.last = self.last, midi
        n = int((seconds + .03) * SR)
        t = np.arange(n) / SR
        f0 = 440.0 * 2 ** ((last - 69) / 12.0) if last is not None and 0 < abs(last - midi) <= 12 else f
        ph = np.cumsum(f * (f0 / f) ** np.maximum(0.0, 1 - t / p["glide"])) / SR
        saw = lambda x: 2 * (x % 1.0) - 1
        x = np.tanh(6 * np.sin(2 * np.pi * ph)) if p["wave"] == "square" else .6 * (saw(ph * 1.0025) + saw(ph * .9975 + .3)) if p["wave"] == "two" else saw(ph)
        x = x + p["sub"] * np.tanh(6 * np.sin(2 * np.pi * ph * (.5 if f > 49 else 1.0)))   # (an octave under G1 nobody hears)

        def lp(x_, fc, times=1):
            a = np.exp(-2 * np.pi * fc / SR)
            for _ in range(times):
                x_ = lfilter([1 - a], [1, -a], x_)
            return x_
        shut = np.exp(-t / p["shut"])
        dark, bright = (lp(x, fc, 4) + p["ring"] * (lp(x, fc * 1.3, 2) - lp(x, fc * .7, 2)) for fc in (p["rest"], p["peak"]))
        y = np.tanh(p["drive"] * (dark + shut * (bright - dark))) + .10 * (lp(x, 1800.0, 2) - lp(x, 350.0, 2))
        return y * np.minimum(1.0, t / .004) * np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / .03))

    def _analog(self, midi, seconds):
        """Studio-made analog voices (MooNxShaDoOW 16 Dec: 'add the missing instruments'):
        moog_bass - G-funk's rubbery Minimoog bass: saw + square an octave down, a 24 dB-ish low-pass with a short
                    filter 'pluck', gliding from the previous note
        reese     - two detuned saws (+-9 cents) through a low-pass: the slow beating/phasing bass of phonk & DnB
        dist_lead - a bright saw lead driven into clipping: rage / phonk 'distorted synth'"""
        from scipy.signal import lfilter
        f = 440.0 * 2 ** ((midi - 69) / 12.0)
        glide_from = self.last if (self.name == "moog_bass" and self.last is not None and abs(self.last - midi) <= 7) else None
        self.last = midi
        rel = {"moog_bass": 0.06, "reese": 0.12, "dist_lead": 0.08}[self.name]
        n = int((seconds + rel) * SR)
        t = np.arange(n) / SR
        if glide_from is not None:
            f0 = 440.0 * 2 ** ((glide_from - 69) / 12.0)
            fr = f0 + (f - f0) * np.minimum(1.0, t / 0.05)
        else:
            fr = np.full(n, f)

        def saw(freq, ph0=0.0):
            ph = (np.cumsum(freq) / SR + ph0) % 1.0
            return 2 * ph - 1

        def lp(x, fc):   # one-pole, cascaded by the caller for steeper slopes
            a = np.exp(-2 * np.pi * np.clip(fc, 20, 18000) / SR)
            return lfilter([1 - a], [1, -a], x)
        if self.name == "moog_bass":
            x = saw(fr) + 0.6 * np.sign(np.sin(2 * np.pi * np.cumsum(fr / 2) / SR))
            def lp4(x_, fc):
                for _ in range(4):
                    x_ = lp(x_, fc)
                return x_
            dark, bright = lp4(x, 230.0), lp4(x, 1700.0)
            y = dark + np.exp(-t / 0.09) * (bright - dark)             # the filter 'pluck' on every note
            y = np.tanh(1.6 * y)
        elif self.name == "reese":
            d = 2 ** (9 / 1200.0)
            x = saw(fr * d) + saw(fr / d, 0.37) + 0.5 * np.sin(2 * np.pi * np.cumsum(fr / 2) / SR)
            y = lp(lp(x, 520.0), 520.0)
            y = np.tanh(1.3 * y)
        else:   # dist_lead
            d = 2 ** (6 / 1200.0)
            x = saw(fr * d) + saw(fr / d, 0.21)
            y = lp(x, 5200.0)
            y = np.clip(3.2 * y, -1, 1) * 0.6 + 0.4 * np.tanh(5 * y)    # hard clip + saturation: blown-out
            y = lp(y, 7500.0)
        env = np.minimum(1.0, t / 0.004) * np.where(t < seconds, 1.0, np.maximum(0.0, 1 - (t - seconds) / rel))
        return y * env


def scratch(seconds=0.5, rng=random, sr=SR):
    """A record scratch made in the studio: a vocal-ish 'ahh' tone (noise through formant band-passes) played back
    and forth like a baby scratch - the platter speed swings positive/negative, pitch and brightness follow it."""
    from scipy.signal import lfilter
    n = int(seconds * sr)
    t = np.arange(n) / sr
    strokes = rng.choice([2, 3, 4])
    speed = np.sin(np.pi * strokes * t / seconds) * (1 + 0.3 * np.sin(2 * np.pi * 23 * t))
    base = 180 * (0.4 + np.abs(speed) * 1.6)
    ph = np.cumsum(base) / sr
    src = (2 * (ph % 1.0) - 1) + 0.6 * np.random.default_rng(int(rng.random() * 1e6)).standard_normal(n)
    y = np.zeros(n)
    for fc, g in ((700, 1.0), (1150, 0.7), (2600, 0.35)):            # 'ah' formants
        w = 2 * np.pi * fc / sr
        r = 0.97
        y += g * lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], src)
    y *= np.abs(speed) ** 0.8                                          # loud when the record moves fast
    y = np.tanh(2.0 * y / (np.abs(y).max() + 1e-9))
    y[:64] *= np.linspace(0, 1, 64)
    y[-256:] *= np.linspace(1, 0, 256)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


class _Wah:
    """Wah funk guitar (MooNxShaDoOW 18 Dec, G-funk / 90s West Coast): the recorded guitar through an envelope wah - the
    pedal snaps open on every pick attack and closes again (the funk 'quack'), a little dry guitar underneath."""
    ok = True

    def __init__(self, base):
        self.base, self.kind = base, getattr(base, "kind", "decay")

    def range(self):
        return self.base.range()

    def render(self, midi, vel, seconds, rng=random):
        y = self.base.render(midi, vel, min(seconds, 0.5), rng)            # funk guitar: short, choked notes
        if y is None:
            return None
        from scipy.signal import lfilter
        n = len(y)
        t = np.arange(n) / SR
        fc = 450.0 + 1700.0 * (1 - np.exp(-t / 0.025)) * np.exp(-t / (0.16 + 0.1 * rng.random()))
        out = np.zeros_like(y)
        zi = np.zeros((2, 2))                                           # (filter order, channels)
        blk, q = 128, 4.0
        for i in range(0, n, blk):                                      # a band-pass that moves every 3 ms
            w = 2 * np.pi * fc[min(i + blk // 2, n - 1)] / SR
            al = np.sin(w) / (2 * q)
            b = np.array([al, 0.0, -al]) / (1 + al)
            a = np.array([1.0, -2 * np.cos(w) / (1 + al), (1 - al) / (1 + al)])
            out[i:i + blk], zi = lfilter(b, a, y[i:i + blk], axis=0, zi=zi)   # both channels in one call
        out = out * 2.6 + y * 0.25
        return out.astype(np.float32)


SYNTHS = ("cowbell808", "gfunk_whistle", "moog_bass", "reese", "dist_lead", "talkbox", "chip_lead", "fm_bass")
_POOL = {}


def _mine_stamp(samples_dir):
    try:
        return os.path.getmtime(os.path.join(samples_dir, "_mine", "sounds.json"))
    except OSError:
        return 0


def _get_mine(name, samples_dir, ffmpeg):
    """The user's own sounds (my_sounds.py): a recipe variant of a studio sound, or his imported files."""
    import my_sounds as _ms
    key = (name, samples_dir, _mine_stamp(samples_dir))
    if key in _POOL:
        return _POOL[key]
    s = _ms.load(samples_dir)["sounds"].get(name)
    inst = None
    try:
        if s and s.get("type") == "variant" and not str(s.get("base", "")).startswith("my_"):
            inst = _ms.variant(name, samples_dir, lambda b: get(b, samples_dir, ffmpeg))
        elif s and s.get("type") == "import":
            _ms.register(samples_dir, SPECS, FIXED_OCTAVE)
            i_ = Instrument(name, samples_dir, ffmpeg)
            inst = i_ if i_.ok else None
    except Exception:
        inst = None
    _POOL[key] = inst
    return inst


def mine(samples_dir) -> dict:
    """id -> name of the user's own sounds that play on this PC."""
    try:
        import my_sounds as _ms
        return {k: v for k, v in _ms.names(samples_dir).items() if get(k, samples_dir) is not None}
    except Exception:
        return {}


def look_again():
    """New sounds were just built: what was missing, or only half there, is looked up again (a first session kept playing without them)."""
    for k, i in list(_POOL.items()):
        if i is None or any("studio_built" in str(z.get("file")) for z in getattr(i, "zones", None) or ()):
            _POOL.pop(k, None)


def get(name, samples_dir, ffmpeg="ffmpeg"):
    """Cached instrument (None if its pack isn't downloaded)."""
    if str(name).startswith("my_"):
        return _get_mine(name, samples_dir, ffmpeg)
    if name in SYNTHS:
        return _Synth(name)
    if name == "wah_guitar":                                            # the recorded guitar + a funk wah
        b_ = get("guitar", samples_dir, ffmpeg)
        return _Wah(b_) if b_ is not None else None
    key = (name, samples_dir)
    if key not in _POOL:
        try:
            inst = Instrument(name, samples_dir, ffmpeg)
            _POOL[key] = inst if inst.ok else None
        except Exception:
            _POOL[key] = None
    return _POOL[key]


ARTICULATIONS = ("guitar_hollow_hammer",)
# 22 Dec: the pianos' own RELEASE recordings (the felt dampers coming down as a key is let go) - the Session Player
# plays them when he lifts the pedal, so a chord change sounds like a real piano, not a sample being cut
RELEASES = {"piano": ["_packs/VCSL_Keys/Upright Piano, Y/Releases"], "grand_piano": ["_packs/VCSL_Keys/Grand Piano, K/Releases"],
            "piano_knight": ["_packs/VCSL_Keys/Upright Piano, Knight/Releases"]}
# 22 Dec (variety 6, MooNxShaDoOW: "make the instruments sound real and better"): the same instrument from a BETTER
# recording already on this PC - new beats play these (old beats keep theirs, so they re-play exactly):
#   piano / upright piano -> the Knight upright: a sample every 2 semitones (was 7: every note was stretched up to
#                            3.5 semitones and sounded dull and boxy), 2 strengths, its own key-release recordings
#   tenor sax             -> the non-vibrato recordings (46 files, was 19 with a baked-in vibrato on every note): the
#                            Session Player adds vibrato only where a player would - long notes, after they've rung
UPGRADE = {"piano": "piano_knight", "upright_piano": "piano_knight", "tenor_sax": "tenor_sax_nv"}
ARTICULATIONS = ARTICULATIONS + tuple(UPGRADE.values())                  # hidden: reached through their instrument
UPGRADE7 = {"epiano": "epiano7", "epiano_soft": "epiano7_soft", "epiano_bell": "epiano7_bell", "epiano_trem": "epiano7_trem",
            "wurli": "wurli7", "organ": "organ7", "organ_soft": "organ7_soft", "music_box": "music_box7", "celesta": "celesta7",
            "toy_piano": "toy_piano7", "choir": "choir7", "choir_aah": "choir7_aah", "accordion": "accordion7",
            "harmonica": "harmonica7", "steel_drum": "steel_drum7", "hang_drum": "hang_drum7"}
ARTICULATIONS = ARTICULATIONS + tuple(UPGRADE7.values())
UPGRADE41 = {"bari_sax": "bari_sax41", "clarinet": "clarinet41", "horn": "horn41", "flute": "flute41", "kalimba": "kalimba41", "xylo": "xylo41",
             "hand_chimes": "hand_chimes41", "choir": "choir41", "choir_aah": "choir41_aah"}
ARTICULATIONS = ARTICULATIONS + tuple(UPGRADE41.values())
UPGRADE43 = {"harp": "harp43", "upright_bass": "upright_bass43", "glock": "glock43", "xylo": "xylo43"}
ARTICULATIONS = ARTICULATIONS + tuple(UPGRADE43.values())


def available(samples_dir, ffmpeg="ffmpeg"):
    return [n for n in SPECS if not n.startswith("my_") and n not in ARTICULATIONS and get(n, samples_dir, ffmpeg) is not None] + list(SYNTHS) \
        + (["wah_guitar"] if get("guitar", samples_dir, ffmpeg) is not None else []) + list(mine(samples_dir))


HAND_PERC = {   # MooNxShaDoOW 18 Dec: real hand percussion (VCSL, CC0) for the groove layer's 'perc' hits - they used to be rim ticks
    "conga": ("Conga", r"(?i)^(conga|quinto)_hitn_"), "bongos": ("Bongos", r"(?i)_hit1_"),   # open tones - no rolls,
    "shaker": ("Shaker, Small", r"(?i)shakerdouble"), "tambourine": ("Tambourine 1", r"(?i)_hit_"),     # no mutes
    "darbuka": ("Darbuka", r"(?i)_hit_"),
}


def hand_perc(kind, samples_dir, ffmpeg="ffmpeg", n=6):
    """Up to n round-robin hits of one hand-percussion sound, mono, peak 1.0 ([] if the pack isn't downloaded)."""
    if kind not in HAND_PERC:
        return []
    folder, keep = HAND_PERC[kind]
    fs = sorted(glob.glob(os.path.join(samples_dir, "_packs", "VCSL_More", "*", "*", folder, "*.wav")) +
                glob.glob(os.path.join(samples_dir, "_packs", "VCSL_More", "*", "*", folder, "*.flac")))   # (slim_studio: FLAC)
    if keep:
        fs = [f for f in fs if re.search(keep, os.path.basename(f))] or fs
    mid = [f for f in fs if re.search(r"(?i)_v(l)?2", os.path.basename(f))]   # the middle dynamic: not a slap, not a whisper
    out = []
    for f in (mid or fs)[:n]:
        try:
            x = _decode(f, ffmpeg).mean(axis=1)
            x = x[: int(0.6 * SR)]
            x = x / (np.abs(x).max() + 1e-9)
            x[-256:] *= np.linspace(1, 0, 256)
            out.append(x.astype(np.float32))
        except Exception:
            pass
    return out
