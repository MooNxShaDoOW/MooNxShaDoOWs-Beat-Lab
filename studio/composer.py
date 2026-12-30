"""THE STUDIO'S COMPOSER - writes a whole beat and plays it with real instruments (no AI audio, nothing morphs).

compose(genre, bpm, key, seed, ...) -> Song (sections, chords, every note of every part)
render(song, samples_dir, out_dir)  -> mix.wav + stems (drums / bass / melody) for the studio's own mastering

MooNxShaDoOW's rules built in: 3:30 beats, Hook 1 between 0:30 and ~1:00 (verse length in FELT bars, 16 for rap),
Hook 2 after the second verse, room for a voice in the verses, the hooks full; every note is the studio's own
(copyright-free); a reference song only sets tempo / key / energy - never its notes."""
import bisect
import copy
import hashlib
import math
import os
import re
import json
import random
import zlib
import numpy as np
import instruments as INS
import genre_dna as GD
from styles import OLD as STY_OLD
import tuning as TUNE_
import drillphonk as DP

SR = 44100
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
SCALES = {"minor": [0, 2, 3, 5, 7, 8, 10], "harmonic": [0, 2, 3, 5, 7, 8, 11], "dorian": [0, 2, 3, 5, 7, 9, 10],
          "phrygian": [0, 1, 3, 5, 7, 8, 10], "major": [0, 2, 4, 5, 7, 9, 11], "mixolydian": [0, 2, 4, 5, 7, 9, 10]}

def _as_it_was(fn):
    """compose() reads the numbers of the version it composes for (tuning.py), and leaves none of them behind."""
    import functools

    @functools.wraps(fn)
    def run(*a, **k):
        with TUNE_.as_of(None):
            return fn(*a, **k)
    return run


# ---------------------------------------------------------------- genre rules
# prog: scale degrees (0 = i); seventh: chords get 7ths; per: chord length in FELT bars; half: hip-hop half-time
# chords / lead / counter / pad: instrument choices in order of fit (missing packs are skipped)
GENRES = {
    "drill":   dict(bpm=(138, 146), half=True, scales=["harmonic", "minor"], seventh=False, per=1,
                    prog=[[0, 5, 3, 4], [0, 5, 2, 6], [0, 3, 5, 4], [0, 0, 5, 4], [0, 6, 5, 4], [5, 6, 0, 0]],
                    chords=["piano", "strings", "choir", "dark_keys"], lead=["piano", "strings_pizz", "bell", "flute", "glock", "pluck", "celesta"],
                    counter=["choir", "strings", "bell", "glock"], pad=["strings", "choir", "synth_pad"],
                    bass="808", slide=0.45, drums="drill", lead_reg=(67, 86), chord_reg=(52, 72), mel_density=0.5, swing=0.0),
    "trap":    dict(bpm=(130, 150), half=True, scales=["minor", "harmonic", "phrygian"], seventh=False, per=1,
                    # MooNxShaDoOW 17 Dec - trap measured as PLUGG (airy choir / flute / glock / pads, bright i-vi-iv-v):
                    # trap is DARK - minor loops that sit on i and VI, a bII / v pull; piano, bells, plucks, strings, brass
                    prog=[[0, 5, 0, 5], [0, 3, 5, 4], [0, 5, 3, 4], [0, 6, 5, 6], [0, 0, 5, 6], [0, 3, 0, 5], [0, 1, 0, 6]],
                    chords=["piano", "dark_keys", "strings", "grand_piano"], lead=["bell", "pluck", "piano", "dark_keys", "nylon_guitar", "music_box"],
                    counter=["strings_pizz", "brass_stac", "bell", "horn", "celesta"], pad=["strings", "horn"],
                    bass="808", slide=0.25, drums="trap", lead_reg=(67, 88), chord_reg=(50, 70), mel_density=0.55, swing=0.0),
    "phonk":   dict(bpm=(130, 150), half=True, scales=["phrygian", "minor"], seventh=False, per=1,
                    prog=[[0, 1, 0, 6], [0, 5, 6, 0], [0, 3, 0, 4]],
                    chords=["synth_pad", "choir", "organ_soft"], lead=["bell", "glock", "synth_lead", "pluck"],
                    counter=["choir", "bell"], pad=["synth_pad", "choir"],
                    bass="808", slide=0.3, drums="phonk", lead_reg=(64, 84), chord_reg=(50, 70), mel_density=0.6, swing=0.0),
    "rage":    dict(bpm=(140, 160), half=True, scales=["minor", "harmonic"], seventh=False, per=1,
                    prog=[[0, 5, 2, 6], [0, 6, 5, 4], [0, 3, 5, 6]],
                    chords=["supersaw_pad", "synth_pad"], lead=["supersaw_lead", "synth_lead", "bell"],
                    counter=["bell", "pluck", "square_lead"], pad=["supersaw_pad"],
                    bass="808", slide=0.2, drums="trap", lead_reg=(64, 84), chord_reg=(50, 70), mel_density=0.65, swing=0.0),
    "plugg":   dict(bpm=(140, 160), half=True, scales=["major", "minor"], seventh=True, per=1,
                    prog=[[0, 4, 5, 3], [5, 3, 0, 4], [0, 5, 3, 4]],
                    chords=["synth_pad", "epiano_soft", "epiano_bell"], lead=["bell", "pluck", "epiano_bell", "glock", "square_lead", "music_box", "ocarina"],
                    counter=["bell", "glock", "celesta"], pad=["synth_pad", "supersaw_pad"],
                    bass="808", slide=0.15, drums="plugg", lead_reg=(67, 88), chord_reg=(52, 72), mel_density=0.55, swing=0.0),
    "g-funk":  dict(bpm=(88, 100), half=False, scales=["dorian", "minor"], seventh=True, per=1,
                    prog=[[0, 3], [0, 3, 0, 4], [0, 6, 5, 6]],
                    chords=["wurli", "epiano", "organ_soft", "clavinet"], lead=["synth_lead", "supersaw_lead"],
                    counter=["synth_lead", "strings", "clavinet"], pad=["strings", "synth_pad"],
                    bass="moog_bass", slide=0.2, drums="gfunk", lead_reg=(64, 82), chord_reg=(52, 72), mel_density=0.5, swing=0.12),
    "boom bap": dict(bpm=(84, 96), half=False, scales=["minor", "dorian"], seventh=True, per=1,
                    prog=[[0, 3, 6, 2], [0, 5, 1, 4], [0, 0, 3, 4], [0, 6, 5, 4]],
                    chords=["piano", "epiano", "strings_pizz", "guitar", "clavinet", "upright_piano"], lead=["brass_stac", "piano", "strings_stac", "horn", "flute", "trumpet_muted"],
                    counter=["strings", "horn", "brass_stac"], pad=["strings"],
                    bass="bass_guitar", slide=0.0, drums="boombap", lead_reg=(60, 79), chord_reg=(50, 70), mel_density=0.45, swing=0.18),
    "lo-fi":   dict(bpm=(72, 88), half=False, scales=["dorian", "major", "minor"], seventh=True, per=1,
                    prog=[[1, 4, 0, 0], [0, 5, 1, 4], [3, 2, 1, 0], [0, 3, 6, 2]],
                    chords=["epiano_soft", "piano", "guitar", "wurli", "upright_piano"], lead=["epiano_bell", "guitar", "piano", "glock", "flute", "nylon_guitar", "music_box", "celesta", "trumpet_muted", "ocarina"],
                    counter=["glock", "guitar", "flute"], pad=["synth_pad", "strings", "analog_pad"],
                    bass="upright_bass", slide=0.0, drums="lofi", lead_reg=(62, 81), chord_reg=(50, 70), mel_density=0.4, swing=0.22,
                    texture=True),
    "hip hop": dict(bpm=(86, 98), half=False, scales=["minor", "dorian"], seventh=True, per=1,
                    prog=[[0, 5, 3, 4], [0, 3, 0, 4], [0, 6, 5, 4], [0, 5, 2, 6]],
                    chords=["piano", "strings", "epiano", "organ_soft"], lead=["piano", "strings_stac", "brass_stac", "bell", "flute"],
                    counter=["strings", "choir", "horn"], pad=["strings", "choir"],
                    bass="808", slide=0.1, drums="hiphop", lead_reg=(62, 82), chord_reg=(50, 70), mel_density=0.45, swing=0.08),
    "r&b":     dict(bpm=(70, 98), half=False, scales=["major", "minor", "dorian"], seventh=True, per=1,
                    prog=[[1, 4, 0, 5], [3, 2, 1, 0], [0, 3, 6, 2], [5, 3, 1, 4]],
                    chords=["epiano", "wurli", "guitar", "piano", "clavinet", "nylon_guitar"], lead=["epiano_bell", "guitar", "bell", "alto_sax", "flute", "trumpet_muted"],
                    counter=["strings", "choir", "guitar"], pad=["strings", "choir", "synth_pad", "glass_pad"],
                    bass="808", slide=0.1, drums="rnb", lead_reg=(62, 82), chord_reg=(52, 72), mel_density=0.45, swing=0.06),
    "pop":     dict(bpm=(96, 124), half=False, scales=["major", "minor"], seventh=False, per=1,
                    prog=[[0, 4, 5, 3], [5, 3, 0, 4], [0, 5, 3, 4], [3, 4, 5, 0]],
                    chords=["piano", "guitar_acoustic", "supersaw_pad", "synth_pad"], lead=["pluck", "bell", "piano", "synth_lead", "nylon_guitar"],
                    counter=["strings", "choir", "pluck"], pad=["supersaw_pad", "synth_pad", "strings", "glass_pad"],
                    bass="bass_guitar", slide=0.0, drums="pop", lead_reg=(64, 84), chord_reg=(52, 72), mel_density=0.55, swing=0.0),
}
ALIASES = {"uk drill": "drill", "ny drill": "drill", "hiphop": "hip hop", "rap": "hip hop", "boombap": "boom bap", "lofi": "lo-fi",
           "rnb": "r&b", "gfunk": "g-funk"}

# words MooNxShaDoOW may use -> instrument (his words win over the genre's defaults)
WORDS = {"piano": "piano", "grand": "grand_piano", "keys": "epiano", "rhodes": "epiano", "electric piano": "epiano", "wurli": "wurli",
         "organ": "organ", "string": "strings", "violin": "strings", "cello": "strings", "pizz": "strings_pizz", "harp": "harp",
         "trumpet": "trumpet", "horn": "horn", "brass": "brass_stac", "trombone": "trombone", "flute": "flute", "clarinet": "clarinet",
         "sax": "alto_sax", "saxophone": "alto_sax", "guitar": "guitar", "acoustic": "guitar_acoustic", "bell": "bell", "pluck": "pluck",
         "choir": "choir", "vocal": "choir", "glock": "glock", "marimba": "marimba", "xylophone": "xylo", "synth": "synth_lead", "synth pad": "synth_pad", "pad": "synth_pad", "e-piano": "epiano", "electric piano": "epiano",
         "supersaw": "supersaw_lead", "pad": "synth_pad",
         # the names the app's picker shows (genre_instruments.NAMES) - all must be understood here
         "grand piano": "grand_piano", "wurlitzer": "wurli", "pizzicato strings": "strings_pizz", "pizzicato": "strings_pizz",
         "acoustic guitar": "guitar_acoustic", "glockenspiel": "glock", "synth lead": "synth_lead", "bells": "bell",
         # MooNxShaDoOW 18 Dec: the new studio-built voices
         "whistle": "gfunk_whistle", "whine": "gfunk_whistle", "whistle lead": "gfunk_whistle", "whine lead": "gfunk_whistle",
         "talkbox": "talkbox", "talk box": "talkbox", "wah": "wah_guitar", "wah guitar": "wah_guitar", "funk guitar": "wah_guitar",
         "chip lead": "chip_lead", "chiptune": "chip_lead", "8-bit": "chip_lead", "8 bit": "chip_lead", "video game": "chip_lead",
         "vibraphone": "vibraphone", "vibes": "vibraphone", "tenor sax": "tenor_sax", "tenor saxophone": "tenor_sax",
         "kalimba": "kalimba", "mbira": "kalimba", "tubular bells": "tubular_bells", "chimes": "hand_chimes",
         "fm piano": "fm_piano", "dx piano": "fm_piano",
         # 19 Dec: sounds now offered by name, and the v3 modelled instruments
         "dark keys": "dark_keys", "synth brass": "brass_stab", "brass stab": "brass_stab", "choir aah": "choir_aah",
         "soft organ": "organ_soft", "soft electric piano": "epiano_soft", "bell electric piano": "epiano_bell",
         "tremolo electric piano": "epiano_trem", "supersaw pad": "supersaw_pad", "staccato strings": "strings_stac",
         "hollow guitar": "guitar_hollow", "jazz guitar": "guitar_hollow", "rock guitar": "guitar_rock",
         "baritone sax": "bari_sax", "bari sax": "bari_sax", "distorted lead": "dist_lead",
         "nylon guitar": "nylon_guitar", "classical guitar": "nylon_guitar", "spanish guitar": "nylon_guitar", "banjo": "banjo",
         "harpsichord": "harpsichord", "clavinet": "clavinet", "clav": "clavinet", "koto": "koto", "sitar": "sitar",
         "oud": "oud", "qanun": "qanun", "kanun": "qanun", "balalaika": "balalaika", "music box": "music_box",
         "celesta": "celesta", "celeste": "celesta", "toy piano": "toy_piano", "steel drum": "steel_drum",
         "steel drums": "steel_drum", "steelpan": "steel_drum", "hang drum": "hang_drum", "handpan": "hang_drum",
         "accordion": "accordion", "harmonica": "harmonica", "ney": "ney", "ney flute": "ney",
         "duduk": "duduk", "pan flute": "pan_flute", "panpipes": "pan_flute", "theremin": "theremin",
         "square lead": "square_lead", "analog pad": "analog_pad", "glass pad": "glass_pad",
         "muted trumpet": "trumpet_muted", "harmon trumpet": "trumpet_muted", "muted horn": "horn_muted", "tuba": "tuba",
         "tremolo strings": "strings_trem", "tremolo": "strings_trem", "bowed bass": "bass_bowed", "arco bass": "bass_bowed",
         "old upright piano": "upright_piano", "upright piano": "upright_piano", "old piano": "upright_piano",
         "ocarina": "ocarina", "church organ": "pipe_organ", "pipe organ": "pipe_organ", "soprano sax": "saxello",
         "saxello": "saxello", "balafon": "balafon", "psaltery": "psaltery"}


# 22 Dec: sounds that ring like struck metal (the FM bell: over half its sound is clanging overtones; tubular bells and
# hand chimes are real metal) - kept for anyone who picks them, never picked by the studio on its own
METAL_SOUNDS = ("bell", "tubular_bells", "hand_chimes")
# + 22 Dec (variety 3, MooNxShaDoOW: "make our instruments sound believable and natural as if a human played them as
# intended"): the harpsichord (a distant, buzzy plucked string - "was that supposed to be a piano? ... a guitar?") and the
# tremolo strings (a sampled bow-shake that, retriggered, buzzed "constantly through the whole beat") - his to pick, never ours
NOT_AUTO = METAL_SOUNDS + ("harpsichord", "strings_trem")
FALL_ROLES = {"counter": ["bell", "strings_pizz", "glock", "pluck", "choir", "flute"],   # a role whose genre sounds are used up
              "pad": ["synth_pad", "choir", "strings", "organ_soft", "supersaw_pad"],
              "double": ["strings", "choir", "organ_soft", "synth_pad", "epiano_soft"],
              "arp": ["pluck", "bell", "glock", "harp", "epiano_bell", "xylo"]}


# 22 Dec (beats in one genre sounded alike: each role drew from only its first 2-4 sounds): which sounds can take
# which job, so a role can reach the genre's WHOLE palette (genre_own) and still be the right kind of sound
PAD_SOUNDS = ("synth_pad", "analog_pad", "glass_pad", "supersaw_pad", "choir", "choir_aah", "organ_soft", "organ",
              "pipe_organ", "strings", "strings_trem", "accordion")
NOT_MELODY = ("synth_pad", "analog_pad", "glass_pad", "supersaw_pad", "choir", "choir_aah", "organ_soft", "strings_pizz",
              "bass_bowed", "tuba", "pipe_organ", "strings_trem")


SYNTH_LINES = ("synth_lead", "square_lead", "supersaw_lead", "dist_lead", "chip_lead", "gfunk_whistle", "talkbox", "cowbell808")   # made in a machine: may be layered with themselves


def own_job(x: str) -> str:
    """24 Dec (MooNxShaDoOW: "make sure every instrument we have plays like it was played by humans ... and used like it was used by a
    human"): the job an instrument has in a real band when it is asked for. One he named always got the CHORDS - also a trumpet, a flute
    or an oud, whose player has one note at a time. Now: who can play a chord gets the chords, the others the melody."""
    import instrument_book as IB
    e = IB.entry(x)
    if x in ("tuba", "bass_bowed"):
        return "counter"                                                       # a slow low line under the band
    if x == "strings_pizz":
        return "arp"
    if x in ("pluck", "banjo", "supersaw_lead") or e and e["voices"] <= 2:
        return "lead"
    return "chords"


def role_fits(x: str, role: str) -> bool:
    try:
        import genre_instruments as gi_
        fam = gi_.family_of(x)
    except Exception:
        fam = ""
    if role == "chords":
        return fam in ("Keys", "Strings", "Guitars & plucks", "Choir") and x not in ("strings_pizz", "bass_bowed", "pluck") \
            or x in ("synth_pad", "analog_pad", "glass_pad", "supersaw_pad", "brass_stab")
    if role in ("lead", "counter"):
        return x not in NOT_MELODY and fam != "Choir"
    if role == "pad":
        return x in PAD_SOUNDS
    return True


def genre_own(genre: str) -> list:
    """Every sound that belongs to a genre's own palette: what its composer reaches for (chords / lead / counter / pad,
    the DNA's preferred layers and arps, its signature lead) plus the genre's offered list (genre_instruments.py).
    Anything else is the user's choice from outside the genre (the pickers mark it, the review notes the drift)."""
    g = genre_of(genre) or genre
    if g not in GENRES:
        return []
    P = GENRES[g]
    try:
        D = GD.dna(g)
    except Exception:
        D = {}
    out = []
    for l_ in (P.get("chords"), P.get("lead"), P.get("counter"), P.get("pad"), D.get("chords_pref"), D.get("lead_pref"),
               D.get("double_pref"), D.get("arp_pref"), [D.get("lead_force")] if D.get("lead_force") else [],
               ["dist_lead"] if g in ("rage", "phonk") else [], *FALL_ROLES.values()):
        out += [x for x in (l_ or []) if x and x not in out and x not in (D.get("not_inst") or ())]
    try:
        import genre_instruments as gi_
        inv = {v: k for k, v in gi_.NAMES.items()}
        out += [inv[n] for n in gi_.GENRE_INSTRUMENTS.get(g, []) if n in inv and inv[n] not in out]
        import instrument_book as IB_
        out += [x for x in IB_.ALSO.get(g, ()) if x not in out and x not in (D.get("not_inst") or ())]
    except Exception:
        pass
    import choirs as CH_
    if g in CH_.WHERE and TUNE_.now() >= 43:
        out += [x for x in CH_.VOICES if x not in out]
    out += [REAL_FOR[x] for x in list(out) if x in REAL_FOR and REAL_FOR[x] not in out]   # the recorded stand-in (22 Dec)
    return [x for x in out if x not in BASS_SOUNDS]


def genre_of(text: str):
    import re as _re
    t = (text or "").lower()
    best = None   # the FIRST genre named wins (the user's word comes first; research adds words after it -
    for g in list(GENRES) + list(ALIASES):   # a 'lo-fi' request once became boom bap from 'boom bap drums' added later)
        m = _re.search(r"(?<![a-z])" + _re.escape(g) + r"(?![a-z])", t)   # whole words: 'trap' is not 'rap'
        if m and (best is None or m.start() < best[0] or (m.start() == best[0] and len(g) > best[1])):
            best = (m.start(), len(g), ALIASES.get(g, g))
    return best[2] if best else None


def parse_key(key: str, rng, major_fix: bool = False):
    """'D minor' / 'Dm' / 'F# major' / 'Bb' -> (tonic pc, is_minor).
    22 Dec: 'A# major' was read as A# MINOR (the 'm' of 'major' matched first) - every 'like' beat of a major song came
    out minor. major_fix (variety 9 / remixes) reads it right; older beats keep the old reading so they re-play exactly."""
    k = (key or "").strip()
    pat_ = r"(?i)\s*([A-G])([#b]?)\s*(maj(?:or)?|m(?:in(?:or)?)?)?" if major_fix else r"(?i)\s*([A-G])([#b]?)\s*(m(?:in(?:or)?)?|maj(?:or)?)?"
    m = __import__("re").match(pat_, k)
    if not m:
        return rng.randrange(12), True
    pc = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[m.group(1).upper()] + {"#": 1, "b": -1}.get(m.group(2), 0)
    q = (m.group(3) or "").lower()
    minor = q.startswith("m") and not q.startswith("maj")
    return pc % 12, minor


class Song:
    pass


# ---------------------------------------------------------------- harmony
def chord_notes(scale, tonic, deg, seventh):
    """seventh: False/0 = triad, True/7 = 7th chord, 9 = 9th chord (R&B / lo-fi colour), 90 = the same without the sour one."""
    idx = (0, 2, 4, 6, 8) if seventh in (9, 90) else (0, 2, 4, 6) if seventh else (0, 2, 4)
    pcs = [(tonic + scale[(deg + i) % 7]) % 12 for i in idx]
    if seventh == 11 and (pcs[1] - pcs[0]) % 12 == 3 and (tonic + scale[(deg + 3) % 7] - pcs[0]) % 12 == 5:   # version 48: a minor 11th, the fourth instead of the fifth
        pcs[2] = (tonic + scale[(deg + 3) % 7]) % 12
    if seventh == 90 and (pcs[4] - pcs[0]) % 12 == 1 and (pcs[1] - pcs[0]) % 12 == 3:
        pcs = pcs[:4]                                                         # version 41: a small ninth on a minor chord rubs against its root; no player takes it
    return pcs, (tonic + scale[deg % 7]) % 12


def voice(pcs, prev, lo, hi):
    """Voice-led voicing: the chord's notes in [lo, hi], as close as possible to the previous chord."""
    cands = []
    for base in range(lo - 12, hi + 1):
        if base % 12 != pcs[0] % 12:
            continue
        for inv in range(len(pcs)):
            order = pcs[inv:] + pcs[:inv]
            v, last = [], base - 1
            for pc in order:
                n = last + 1
                while n % 12 != pc:
                    n += 1
                v.append(n)
                last = n
            if v[0] >= lo and v[-1] <= hi:
                cands.append(v)
    if not cands:
        c = lo + ((pcs[0] - lo) % 12)
        return sorted(c + ((p - pcs[0]) % 12) for p in pcs)
    if not prev:
        mid = (lo + hi) / 2
        return min(cands, key=lambda v: abs(np.mean(v) - mid))
    return min(cands, key=lambda v: sum(min(abs(a - b) for b in prev) for a in v) + 0.3 * abs(np.mean(v) - np.mean(prev)))


# ---------------------------------------------------------------- melody
def make_motif(rng, steps, density, syncopation, dense=False, n_notes=None):
    """A rhythm (16th steps within `steps`) + a contour in SCALE degrees relative to the chord root.
    n_notes: the genre's motif size (genre_dna motif_notes) - drill is 2-4 notes, rage arps 6-10."""
    n = int(n_notes) if n_notes else max(3, int(round(steps / 16 * (4 + 6 * density) * (1.35 if dense else 1.0))))
    w = []
    for s in range(steps):
        p = 1.0 if s % 4 == 0 else (0.55 if s % 2 == 0 else 0.25 + 0.5 * syncopation)
        if s % 16 == 0:
            p *= 1.6
        w.append(p)
    w = np.array(w) / sum(w)
    pick_, tries = set(), 0
    while len(pick_) < min(n, steps) and tries < 50 * n:
        pick_.add(rng.choices(range(steps), weights=w, k=1)[0])
        tries += 1
    onsets = sorted(pick_)
    if 0 not in onsets and rng.random() < 0.7:
        onsets = [0] + onsets[:-1]
    deg, contour = rng.choice([0, 2, 4]), []
    for i, s in enumerate(onsets):
        strong = s % 4 == 0
        if i == 0:
            contour.append(deg)
            continue
        if strong and rng.random() < 0.6:
            deg = min((0, 2, 4, 7, -3), key=lambda d: abs(d - deg) + rng.random())   # land on a chord tone
        else:
            deg += rng.choice([-2, -1, -1, 1, 1, 2, 0])
        deg = max(-4, min(9, deg))
        contour.append(deg)
    durs = [((onsets[i + 1] if i + 1 < len(onsets) else steps) - s) for i, s in enumerate(onsets)]
    return list(zip(onsets, durs, contour))


def degree_to_midi(scale, tonic, chord_deg, rel_deg, reg):
    d = chord_deg + rel_deg
    octv, idx = divmod(d, 7)
    pc = tonic + scale[idx] + 12 * octv
    lo, hi = reg
    n = pc + 12 * ((lo + 6 - pc) // 12)
    while n < lo:
        n += 12
    while n > hi:
        n -= 12
    return n


# ---------------------------------------------------------------- the producer's knowledge
PRODUCER_KNOWLEDGE = """HOW A REAL BEAT IS BUILT (the studio's producer follows this; the report shows the checks)
STRUCTURE
- Everything moves in 4-bar phrases (counted in FELT bars: a 140 BPM drill beat feels like 70). Sections are 8 or 16 of them.
- Intro 2-4 bars: the melody alone (or melody + light hats) so the rapper hears the key; it ends on a fill or a drop.
- Verse 16 bars (rap) / 8 (other): drums + 808/bass carry it, the melody steps back (answer phrases only) - room for the voice.
- Hook 8 bars: everything in - full chords, the catchy lead motif repeated, pad, counter-melody, open hats, crash on beat 1.
- The last 2 beats before every hook: drums and 808 drop out, then the hook hits on beat 1.
- Hook 2 is bigger than hook 1 (an extra layer); verse 2 is not a copy of verse 1 (new hat pattern, a new layer).
- Bridge / switch-up 4 bars: strip it down (no kick, no 808), then build back into the last hook.
- Outro 2-4 bars: the melody with the drums thinning out - never dead air, never a long empty ending.
GROOVE
- The drums are a LOOP: a 2-bar kick pattern that repeats; small changes only at phrase ends (fills, rolls, a skipped kick).
- The kick speaks in four bars: said, answered, said again, turned (a pickup or one hit less). Boom bap and trap want 2-4 kicks a bar;
  the verse plays the same line with its smallest hits left out, never one lonely kick. Bass and kick land together, never a 16th apart.
- A drummer has two hands and two feet: never three sticks at once, and a section ends with a turn, not in the middle of the loop.
- Big hi-hat rolls go at the END of phrases (bar 4, bar 8). Drill/trap also close every 2nd bar with a quick roll -
  short ones are part of the groove; the long ones mark the phrase.
- Every 4 bars something changes (hat pattern, a layer in/out, a drum switch-up) so 16 bars never sound the same.
- 808s follow the kick (they hit together) and play the chord root; slides go into the next phrase or chord, not randomly.
- Drill: snare on beat 3 (half-time) + a late second snare every other bar, skippy triplet hats, and the 808 plays a
  LINE with glides between its notes (it is a lead voice, about as loud as the drums). Trap: 8th hats with rolls, clap+snare on 3, long 808s.
  Boom bap / lo-fi: snare on 2 and 4, swung hats, bass guitar, dusty and warm. R&B: 7th/9th chords, soft kit, space.
WHAT NOT TO MAKE
- No random new drum pattern every bar; no notes that rub against the chord on strong beats; no key changes mid-beat.
- No fixed layer count (22 Dec): each beat gets its own density - from sparse (a riff, drums and bass) to
  lush (5-6 layers in the hook) - hooks always fuller than verses; the layers in verses sit out of the vocal range.
- No 808 hitting between kicks in a way that fights them; no silence longer than 2 beats except the planned pre-hook drop.
- No identical 16-bar blocks; no 30-second outros; no intro longer than ~15 s before something happens."""


DRUM_LOOPS = {   # 16th-note steps in a 2-bar loop (0-31); the snare/clap spot is fixed per style
    "drill":  [[0, 11, 16, 23, 27], [0, 7, 14, 16, 26], [0, 10, 16, 19, 30], [0, 6, 11, 16, 22, 27]],
    "trap":   [[0, 10, 16, 26], [0, 7, 10, 16, 22, 29], [0, 11, 14, 16, 27], [0, 3, 10, 16, 19, 26]],
    "phonk":  [[0, 10, 16, 26], [0, 6, 10, 16, 22, 26]],
    "plugg":  [[0, 10, 16, 26], [0, 16, 22, 29]],
    "boombap": [[0, 7, 10, 16, 23, 26], [0, 6, 10, 16, 22, 25], [0, 10, 13, 16, 26, 29]],
    "lofi":   [[0, 7, 10, 16, 26], [0, 10, 16, 23, 26]],
    "hiphop": [[0, 7, 10, 16, 23, 26], [0, 10, 16, 26, 29]],
    "gfunk":  [[0, 7, 10, 16, 19, 26], [0, 10, 16, 22, 26]],
    "rnb":    [[0, 7, 16, 26], [0, 3, 10, 16, 19, 26], [0, 10, 16, 23]],
    "pop":    [[0, 4, 8, 12, 16, 20, 24, 28], [0, 8, 11, 16, 24, 27]],
}


def drum_plan(style, rng):
    """A section's groove: kick loop, hat feel - chosen ONCE and looped (real beats repeat)."""
    return {"kick": rng.choice(DRUM_LOOPS.get(style, DRUM_LOOPS["hiphop"])),
            "hat_alt": rng.random() < 0.5,
            "drop": set(rng.sample(range(6), rng.choice([1, 2]))),          # drill: tresillo hits left out (kept per section)
            "trip": rng.choice([[1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1], [1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1]]),
            "groove": rng.randrange(1000)}


# MooNxShaDoOW 17 Dec: 'don't we have another way to carry a beat than just hats?' - each genre's GROOVE LAYER: percussion that
# answers the kick and snare in its own pocket, looped per section like a player would. (part, 16th steps in a 2-bar loop, vel)
GROOVE = {
    "trap":  [[("rim", (7, 23, 26), 0.5)], [("rim", (11, 27), 0.5), ("perc", (30,), 0.4)], [("rim", (6, 14, 22, 30), 0.38)],
              [("perc", (3, 19), 0.45), ("rim", (13, 29), 0.45)]],
    "r&b":   [[("rim", (4, 12, 20, 28), 0.42), ("perc", (14, 30), 0.3)], [("rim", (4, 12, 20, 28), 0.42), ("perc", (7, 23), 0.3)],
              [("rim", (4, 12, 20, 28), 0.4), ("perc", (11, 15, 27), 0.28)]],
    "plugg": [[("rim", (10, 26), 0.42)], [("perc", (6, 22), 0.4)], [("rim", (3, 14, 19, 30), 0.35)]],
    "phonk": [[("rim", (6, 22), 0.45)], [("rim", (10, 14, 26, 30), 0.38)]],
    "g-funk": [[("rim", (6, 22), 0.4), ("perc", (14, 30), 0.3)], [("perc", (3, 11, 19, 27), 0.3)]],
}


STYLE_GENRE = {"drill": "drill", "trap": "trap", "phonk": "phonk", "plugg": "plugg", "boombap": "boom bap", "lofi": "lo-fi",
               "hiphop": "hip hop", "gfunk": "g-funk", "rnb": "r&b", "pop": "pop"}
TRESILLO = [0, 9, 18, 24, 33, 42]                                            # 16ths in 3+3+2, twice per bar


SMOOTH_GENRES = ("r&b", "lo-fi")   # genres whose hooks arrive gently (no slam)


GHOST_GENRES = ("boom bap", "hip hop", "lo-fi", "g-funk", "r&b")
GHOST_STEPS = [9, 21, 33, 45]          # the 16th before beat 2 / the 'a' of 2 / before beat 4 / the 'a' of 4 (48 steps a bar)


def drum_bar(style, rng, plan, bar_in_loop, phrase_pos, phrase_bars, section, density=2, genre=None, extras=None):
    """One 4/4 bar of hits [(part, step48, vel)] from the section's looped plan, following the genre's DNA
    (genre_dna.py): where the snare lands in bar 1 / bar 2 of the loop, the hat pattern, pickups and rolls.
    phrase_pos: bar index inside the 4-felt-bar phrase; the big fills/rolls only on the phrase's last bar."""
    D = plan.get("D") or GD.dna(genre or STYLE_GENRE.get(style, "trap"))
    XL = extras or extra_levels(genre or STYLE_GENRE.get(style, "trap"))   # the extras' levels (his Mixer choice)
    H = []
    last = phrase_pos == phrase_bars - 1
    odd = bar_in_loop % 2
    s16 = lambda s: s * 3
    for k in (plan["kick_turn"] if plan.get("kick_turn") and bar_in_loop % 4 == 3 else plan["kick"]):   # variety 24: every fourth bar turns the line
        if k // 16 == odd:
            H.append(("kick", s16(k % 16), 0.95 if k % 16 == 0 else 0.85))
    if style == "pop":
        H += [("clap", 12, 0.95), ("clap", 36, 0.95)]
    else:
        main = D["snare"]["bar2" if odd else "bar1"]
        for st in main:
            H.append(("snare", st, 1.0))
        for st, v_ in (plan.get("snares") or {}).get(bar_in_loop % 4, ()):      # this beat's own hits around the backbeat; every second bar in the verses
            if density >= 2 and (section.startswith("hook") or bar_in_loop % 4 == 3):
                H.append(("snare", st, v_))
        pk = D.get("pickups")
        if pk and not (plan.get("drummer") and pk["part"] == "rim"):
            for st in pk["steps"][odd]:
                if all(abs(st - m) > 2 for m in main):
                    H.append((pk["part"], st, pk["vel"]))
    hs = D.get("hats")
    G = plan.get("G")                                                         # variety 18: this beat's own groove (grooves.py)
    fill_ = False
    if G and (hs != "tresillo" or density == 1):
        import grooves as GV
        h_, fill_ = GV.bar(G, section, bar_in_loop, last, rng, density, bool(plan.get("hat16")), plan.get("hat_role", "normal"))
        H = [h for h in H if density >= 2 or h[0] != "kick"] + h_
    if G and density >= 1 and (hs != "tresillo" or density == 1):
        cb_ = XL.get("cowbell", "off") if density >= 2 else "off"
        if cb_ != "off":
            for s in {"less": (0,), "normal": (0, 18, 33), "more": (0, 9, 18, 24, 33, 42)}[cb_]:
                H.append(("cowbell", s, 0.35))
    elif density >= 2:
        if hs == "tresillo":
            # drill: 3+3+2 16ths, one or two hits left out (the same ones all section), alternating velocities,
            # a short roll into the main snare, a different roll closing bar 2, the big roll at the phrase end
            snare_at = D["snare"]["bar2" if odd else "bar1"][0]
            roll_end = 36 if last else (42 if odd else 48)
            dh_ = (G or {}).get("drill")                                       # variety 21: this beat's own 3+3+2 line (grooves.DRILL)
            if dh_:
                for i, h in enumerate(dh_["bars"][odd]):
                    if h < roll_end:
                        H.append(("hat", h, {"pairs": 0.7 if i % 2 == 0 else 0.4, "first": 0.72 if h in (0, 24) else 0.44, "level": 0.56}[dh_["acc"]] * (0.7 if h not in TRESILLO else 1.0)))
            for i, h in enumerate(TRESILLO):
                if h < roll_end and i not in plan["drop"] and not dh_:
                    H.append(("hat", h, 0.7 if i % 2 == 0 else 0.4))
            if rng.random() < (dh_["into"] if dh_ else 0.45) and plan.get("rolls", True):               # into the snare: 3 quick hits (16th triplets)
                for j, h in enumerate((snare_at - 6, snare_at - 4, snare_at - 2)):
                    if h >= 0 and not any(x[0] == "hat" and x[1] == h for x in H):
                        H.append(("hat", h, 0.4 + 0.12 * j))
            if roll_end < 48 and not last and rng.random() < 0.5:
                roll_end = 48                                                  # half the bar-2 rolls left out (less ticking)
            if roll_end < 48 and not plan.get("rolls", True):                 # his Mixer: no rolls
                H += [("hat", h, 0.5) for i, h in enumerate(TRESILLO) if h >= roll_end and i not in plan["drop"]]
            elif roll_end < 48:
                st_ = rng.choice([2, 1.5]) if not last else 2
                if dh_ and not last:
                    st_ = dh_["roll"]
                h, j = float(roll_end), 0
                while h < 47.5:
                    H.append(("hat", h, 0.42 + 0.4 * (h - roll_end) / (48 - roll_end)))
                    h += st_
            if G:
                if section.startswith("hook") and G["open"] and bar_in_loop % 4 in {0: (0, 2), 1: (1, 3), 3: (3,)}[G["open"][1]]:
                    H.append(("ohat", G["open"][0], 0.45))
            elif section.startswith("hook") and odd and rng.random() < 0.5:
                H.append(("ohat", 30, 0.45))                                   # one open-hat accent
        elif hs in ("trap_8ths", "trap_16ths", "sparse"):
            # MooNxShaDoOW 17 Dec: 'use the hats less, or when necessary' - the full 16ths are for the hooks; verses ride
            # mostly 8ths (a 16th now and then); rolls mainly at phrase ends; bursts rare
            sixteenths = hs == "trap_16ths" or plan.get("hat16")
            if sixteenths and not section.startswith("hook"):
                hats = list(range(0, 48, 6)) + [h for h in range(3, 48, 6) if rng.random() < 0.2]
            else:
                hats = list(range(0, 48, 3 if sixteenths else 6)) if hs != "sparse" else [0, 12, 24, 36]
            rolls = D.get("hat_rolls") or ""
            if last and (section.startswith("hook") or rng.random() < 0.5):   # the big roll: the phrase end
                at = rng.choice([36, 42])
                hats = [h for h in hats if h < at] + list(range(at, 48, rng.choice([3, 2, 4])))
            elif "every_2nd_bar" in rolls and odd and rng.random() < 0.3:     # now and then a quick roll closes bar 2
                at = 42
                hats = [h for h in hats if h < at] + list(range(at, 48, rng.choice([2, 3])))
            elif hs != "sparse" and rng.random() < 0.12:                      # a rare triplet burst inside the bar
                at = rng.choice([18, 30])
                hats = [h for h in hats if not (at <= h < at + 6)] + [at, at + 2, at + 4]
            role_ = plan.get("hat_role", "normal")
            if role_ != "normal" and not section.startswith("hook"):          # verses: the hats step back
                if role_ == "light":
                    hats = [h for h in hats if h % 12 == 0 or (last and h >= 36)]
                elif role_ == "soft8":                                        # quiet 8ths (velocity cut below)
                    hats = [h for h in hats if h % 6 == 0 or (last and h >= 36)]
            hats = sorted(set(hats))
            for i_, h in enumerate(hats):
                gap_ = (h - hats[i_ - 1]) if i_ else 6
                roll_ = gap_ < 3                                               # a roll hit (faster than 16ths)
                # a player's accents: the beat strong, the 8th off-beat medium, the 16ths in between soft
                acc_ = 0.8 if h % 12 == 0 else ((0.52 if section.startswith("hook") else 0.34) if h % 6 == 0 else 0.3)   # verses: softer off-beats
                H.append(("hat", h, acc_ * (0.9 if hs == "sparse" else 1.0) * (0.55 + 0.35 * (i_ % 2 == 0) if roll_ else 1.0)
                          * (0.75 if (role_ == "soft8" and not section.startswith("hook")) else 1.0)))
            if D.get("open_hat") and section.startswith("hook") and odd:
                H.append(("ohat", 42, 0.5))
        elif hs == "pop":
            for h in range(6, 48, 12):
                H.append(("ohat", h, 0.45))
            for h in range(0, 48, 6):
                H.append(("hat", h, 0.35))
        elif hs == "soft_space":                                               # r&b: space - verses only touch the
            hook_ = section.startswith("hook")                                 # off-beats, hooks soft 8ths
            for h in (range(0, 48, 6) if hook_ else (6, 18, 30, 42)):
                H.append(("hat", h, (0.42 if h % 12 == 0 else 0.3) if hook_ else 0.3))
            if hook_ and rng.random() < 0.25:
                H.append(("hat", 45, 0.22))                                    # a soft 16th pickup now and then
        else:                                                                  # swung_16ths / swung_8ths / soft_16ths
            step = 3 if (hs == "soft_16ths" or (hs == "swung_16ths" and section.startswith("hook"))) else 6   # g-funk: 16ths in hooks only
            top = 0.35 if hs == "soft_16ths" else 0.55
            for h in range(0, 48, step):
                H.append(("hat", h, top if h % 12 == 0 else (top * 0.75 if h % 6 == 0 else top * 0.5)))
        if section.startswith("hook") and phrase_pos % 2 == 1 and hs not in ("pop", "tresillo", "soft_space") and not D.get("open_hat"):
            H.append(("ohat", 42, 0.45))
        cb_ = XL.get("cowbell", "off")
        if cb_ != "off":                                                       # the cowbell ticks (phonk's own)
            for s in {"less": (0,), "normal": (0, 18, 33), "more": (0, 9, 18, 24, 33, 42)}[cb_]:
                H.append(("cowbell", s, 0.35))
    elif density == 1:                                                         # light: hats only on the beats
        H = [h for h in H if h[0] != "kick"] + [("hat", h, 0.4) for h in range(0, 48, 12)]
    if G:
        if fill_ or (hs == "tresillo" and last and section.startswith("verse") and ((bar_in_loop + 1) // phrase_bars) % max(1, G["fill_every"]) == 0 and G["fill"] in ("hole", "kicks", "drag")):
            import grooves as GV
            four_ = [h for h in H if h[0] in ("snare", "clap") and h[1] == 36] if G.get("keep4") else []
            H = GV.fill(G["fill"], H)
            H += [h for h in four_ if not any(x[0] == h[0] and x[1] == 36 for x in H)]   # 25 Dec: a g-funk fill never takes the snare off the 4
    elif last and section.startswith(("verse", "intro", "bridge")) and hs != "tresillo":
        H = [h for h in H if h[1] < 36] + [("snare", s, 0.45 + 0.12 * i) for i, s in enumerate((36, 39, 42, 45))]
    g_ = genre or STYLE_GENRE.get(style, "trap")
    gl_ = XL.get("groove", "off")
    gv_ = (GROOVE.get(g_) or GROOVE["trap"]) if gl_ != "off" else None       # turned on in a genre without one: trap's
    hook_ = section.startswith("hook")
    if gv_ and not plan.get("drummer") and density >= 2 and not section.startswith("intro") and (hook_ or gl_ != "less"):   # the groove layer
        pat_ = gv_[plan.get("groove", 0) % len(gv_)]                          # (verses lighter; 'less': hooks only)
        k_ = {"less": 0.75, "normal": 1.0, "more": 1.15}[gl_]
        for part_, steps_, vel_ in pat_:
            for st_ in steps_:
                if st_ // 16 == odd and not (last and st_ % 16 >= 12):
                    H.append((part_, s16(st_ % 16), min(1.0, vel_ * k_ * (1.0 if hook_ or gl_ == "more" else 0.8))))
    sc_ = XL.get("scratch", "off")
    if (g_ in EXTRA_HOME["scratch"] or sc_ != "off") and last and density == 2:
        r_ = rng.random()                                                     # (drawn even when off: the rest stays the same)
        if sc_ != "off" and r_ < {"less": 0.3, "normal": 0.6, "more": 1.0}[sc_]:
            H.append(("scratch", 36, 0.6))                                    # a DJ scratch into the next phrase
    ch_ = XL.get("chops", "off")
    if ch_ != "off" and hook_ and density == 2:                               # Memphis vocal chops, used as percussion
        for st in {"less": ((), (21,)), "normal": ((21,), (9, 33)), "more": ((9, 21, 33), (9, 21, 33, 45))}[ch_][odd]:
            H.append(("chop", st, 0.55))
    return H


# ---------------------------------------------------------------- the song
# ---------------------------------------------------------------- every beat its own (MooNxShaDoOW 17 Dec: 'each beat special,
# not similar to the last one or to the genre's earlier outputs'). A small history of finished beats: the next beat avoids
# their song shape, exact section layout, tempo, key and chord progression. No history file -> nothing is avoided.
HISTORY_FILE = os.path.join(os.environ.get("BEATLAB_DATA") or os.path.dirname(os.path.abspath(__file__)), "logs", "beat_history.json")   # (the tests have a folder of their own)
HISTORY_KEEP = 40


def recent_beats(genre=None, n=6):
    """The last n finished beats (newest first), of one genre or of all."""
    try:
        with open(HISTORY_FILE, encoding="utf-8") as fh:
            h = json.load(fh)
    except Exception:
        return []
    h = [x for x in h if isinstance(x, dict) and (genre is None or x.get("genre") == genre)]
    return h[::-1][:n]


# what a beat's design leaves for the next ones: whatever a chooser reads from past beats has to be in here, or it can't stay clear of them
REMEMBERED = ("chords", "arp", "space", "hats", "bass_line", "bass_kind", "hat_kind", "groove", "tune", "loop", "drumkit", "snares", "style", "aim", "oneoff",
              "enters", "whistle", "bass_riff", "lead_plan", "voices", "lick", "bass_patch", "figure", "drum_ways", "bass_way", "house",
              "lead_role", "second", "stay", "colour", "hand", "pop", "chord_way", "theme", "once", "course")


def remember(S):
    """Write a finished Mode 1 beat into the history (called once per beat, after the team picked the take)."""
    try:
        import safe_files as SF_
        h = [x for x in SF_.read(HISTORY_FILE, [], strict=True) if isinstance(x, dict)]   # (not readable right now: this beat is left out, the list stays)
        h.append({"genre": S.genre, "shape": getattr(S, "form", ""), "sig": _sig(S.sections, S.bar_s),
                  "bpm": round(float(S.bpm)), "key": S.key, "prog": getattr(S, "prog", None),
                  "inst": {k: v for k, v in (getattr(S, "inst", None) or {}).items() if k != "bass" and (getattr(S, "notes", None) or {k: 1}).get(k)},
                  "bass": (getattr(S, "inst", None) or {}).get("bass"),
                  "design": {k: (getattr(S, "design", None) or {}).get(k) for k in REMEMBERED}})
        SF_.write(HISTORY_FILE, h[-HISTORY_KEEP:])
    except Exception:
        pass


def _sig(sections, bar_s=None):
    """A section layout as text: 'intro4 verse8 hook8 ...' (kinds + lengths; seconds-free so tempo changes still match)."""
    return " ".join(f"{n.rstrip('0123456789')}{nb}" for n, *rest in sections for nb in [rest[-1]])


# MooNxShaDoOW 17 Dec: 'change each instrument and how it sounds each time, according to each beat' - every beat gets its own
# SOUND DESIGN: how the chords are played, how the arp moves, each part's octave, brightness, space and stereo place.
CHORD_STYLES = {   # name: (what it is, the genres it suits - empty = any)
    "held":   ("held chords", ()),
    "stabs":  ("short chord stabs on the off-beats", ("trap", "drill", "phonk", "rage", "plugg", "hip hop", "boom bap", "g-funk")),
    "pulse":  ("chords pulsing in 8ths", ("trap", "drill", "phonk", "rage", "plugg", "hip hop", "pop")),
    "broken": ("broken (rolled) chords, note by note", ("r&b", "lo-fi", "boom bap", "hip hop", "trap", "drill", "plugg", "g-funk")),
}
KEYS_SAY = {"comp": ("comped chords, the places change from bar to bar",), "line": ("a line of single notes in the chords' place",)}   # version 41 (keys.py)
ARP_MOVES = ("up-down", "up", "down", "pairs", "random")
# 22 Dec (variety 8, MooNxShaDoOW: "fix it" - every beat measured ~1% highs vs ~5% in the references): the hats stay quiet
# and soft as he asked (17-18 Dec), so the air comes from the INSTRUMENTS - their stacked low-passes (genre colour 5.5-9.5
# kHz, mood 6.5-8 kHz, the touch filter) had taken everything above ~5 kHz off them. New beats keep the top of each sound.
AIR_LP8 = 13000.0
AIR_LP8_MOOD = 9500.0
TONES = {"dark": 2400.0, "warm": 4200.0, "soft": 6500.0, "open": None}   # each part's brightness (a low-pass, or none)


def design_beat(S, rng, recent):
    """This beat's sound design - different from the genre's last beat where there is a choice."""
    g = S.genre
    last = (recent[0].get("design") or {}) if recent else {}
    styles = [k for k, (_, gs) in CHORD_STYLES.items() if not gs or g in gs]
    if INS.SPECS.get(S.inst.get("chords"), ("", "sustain"))[1] == "decay" and g in ("drill", "trap", "phonk", "plugg"):
        styles = [x for x in styles if x != "held"] or styles               # plucked/struck keys don't 'hold' in trap
    fresh = [x for x in styles if x != last.get("chords")] or styles
    d = {"chords": rng.choice(fresh)}
    fresh_a = [x for x in ARP_MOVES if x != last.get("arp")]
    d["arp"] = rng.choice(fresh_a)
    d["arp_rate"] = rng.choice((1.0, 1.0, 0.5, 2.0)) if g not in ("r&b", "lo-fi") else rng.choice((1.0, 2.0))
    d["oct"] = {"lead": rng.choice((0, 0, 12, -12)), "chords": rng.choice((0, 0, -12, 12)), "counter": rng.choice((0, 12, -12))}
    smooth = g in ("r&b", "lo-fi", "g-funk")
    d["tone"] = {p: rng.choice(("warm", "soft", "open") if p in ("lead", "arp") else (("dark", "warm", "soft") if smooth else ("dark", "warm", "soft", "open")))
                 for p in ("chords", "lead", "counter", "pad", "double", "arp")}
    d["space"] = rng.choice((0.7, 1.0, 1.3)) if g != "trap" else rng.choice((0.6, 0.8))   # the room (trap: small)
    # MooNxShaDoOW 17 Dec: 'the hats - a repetitive sound, unnecessary on every trap beat': the hats no longer carry the
    # verses. Each beat picks their role: only in the hooks / light quarter notes / only rolls into the phrases
    if g in ("trap", "plugg", "phonk"):
        roles = ["soft8"] if g == "trap" else ([x for x in ("light", "soft8") if x != last.get("hats")] or ["light"])   # (17 Dec: verses WITHOUT hats
        #  read as 'trap hi-hats missing' to the team's ear - his references keep them, quietly)
        d["hats"] = rng.choice(roles)
    else:
        d["hats"] = "normal"
    d["width"] = rng.choice((0.6, 1.0, 1.5)) if g != "trap" else rng.choice((0.35, 0.5))   # side parts (trap: near mono)
    d["swap_sides"] = rng.random() < 0.5                                       # counter / arp / double: which side
    return d


FORM_SHAPES = {   # how the song is laid out AFTER the rules every beat keeps (Hook 1 0:30-1:00, Hook 2 40 s+ later,
    # equal hooks, short outro). MooNxShaDoOW 17 Dec: 'structure almost the same - we need variations across all genres'
    "classic":      "intro, verse, hook, verse, hook, verse 3, bridge into hook 3 (max 3 hooks)",
    "breakdown":    "a short instrumental breakdown right after Hook 1, then verse 2",
    "short-long":   "a short first verse, a longer second verse",
    "long-short":   "a long first verse, a quick second verse",
    "double-hook":  "a bridge straight into the last hook",
    "three-verse":  "three full verses, no bridge - straight rap song",
    "late-bridge":  "verse 3 then a long bridge and one big final hook",
}
CLUB_SHAPE = "drums first, a breakdown before every drop, drums again at the end"   # (club_form.py: never drawn here)
FORM_WEIGHTS = {   # each genre leans its own way, but every shape can happen anywhere
    "trap": {"double-hook": 3, "breakdown": 2}, "drill": {"breakdown": 3, "short-long": 2}, "rage": {"double-hook": 3, "breakdown": 2},
    "plugg": {"double-hook": 2, "short-long": 2}, "phonk": {"breakdown": 3, "double-hook": 2}, "boom bap": {"three-verse": 3, "long-short": 2},
    "hip hop": {"three-verse": 2, "classic": 2}, "g-funk": {"late-bridge": 2, "long-short": 2}, "lo-fi": {"late-bridge": 2, "short-long": 2},
    "r&b": {"late-bridge": 3, "breakdown": 2}, "jazz": {"late-bridge": 2}, "pop": {"double-hook": 2}, "rock": {"late-bridge": 2},
}


def _form_history(genre) -> dict:
    """What the form picker avoids (the last shapes + layouts). Snapshotted into every beat's replay recipe, so the
    per-beat Mixer re-plays the SAME form even after more beats were made."""
    return {"all1": [x.get("shape") for x in recent_beats(None, 1)], "g3": [x.get("shape") for x in recent_beats(genre, 3)],
            "seen": sorted({str(x.get("sig")) for x in recent_beats(genre, 12)} | {str(x.get("sig")) for x in recent_beats(None, 3)})}


def _form(P, fb, duration, verse_bars, rng, genre="", force_shape=None, hist=None, more=()):
    """Sections in FELT bars filling the length exactly. Every beat keeps the rules (Hook 1 between 0:30 and ~1:00,
    Hook 2 at least 40 s later, all hooks the same length, an outro of at most ~16 s) but picks its OWN shape:
    intro length, verse lengths, where breakdowns go and how it ends (FORM_SHAPES), leaning on the genre."""
    fast = fb < 2.3
    total = int(round(duration / fb))
    if not getattr(_form, "_inner", False):                                  # pick a shape + layout NOT heard lately
        hist = hist if hist is not None else _form_history(genre)
        last_all, last_g, seen = list(hist["all1"]), list(hist["g3"]), set(hist["seen"])
        w0 = dict.fromkeys(FORM_SHAPES, 1.0)
        for k_, v_ in FORM_WEIGHTS.get(genre, {}).items():
            w0[k_] += v_
        for k_ in more:                                                       # (character.py)
            w0[k_] += 3.0
        for k_ in w0:
            if k_ in last_all or k_ in last_g:
                w0[k_] = 0.0
        if not any(w0.values()):
            w0 = dict.fromkeys(FORM_SHAPES, 1.0)
        best = None
        _form._inner = True
        try:
            for _try in range(16):
                sh_ = rng.choices(list(w0), weights=list(w0.values()))[0]
                out_ = _form(P, fb, duration, verse_bars, random.Random(rng.random()), genre, sh_)
                kinds_ = [nm.rstrip("0123456789") for nm, _ in out_]
                if sh_ == "double-hook" and not any(a_ == b_ == "hook" for a_, b_ in zip(kinds_, kinds_[1:])):
                    sh_ = "late-bridge"                                       # the report names what was really built
                if best is None or (best[1] in last_all + last_g and sh_ not in last_all + last_g):
                    best = (out_, sh_)
                if str(_sig(out_)) not in seen and sh_ not in last_all + last_g:
                    best = (out_, sh_)
                    break
        finally:
            _form._inner = False
        _form.shape = best[1]
        return best[0]
    shape = force_shape
    hk = 16 if fast else (12 if (12 * fb <= 33.0 and rng.random() < 0.3) else 8)
    vmax = max(8, int(45.0 / fb) // 4 * 4)                                   # a verse never drags past ~45 s
    bmax = max(2, int(20.5 / fb))                                             # a bridge never past ~20 s
    long_ok = P["half"] or fast or P["drums"] in ("boombap", "hiphop", "gfunk", "lofi")
    base = verse_bars if verse_bars is not None else (16 if long_ok else 8)
    if verse_bars is not None:
        v1 = v2 = base
    elif shape == "short-long":
        v1, v2 = 8, min(vmax, rng.choice((12, 16)))
    elif shape == "long-short":
        v1, v2 = min(vmax, rng.choice((12, 16))), 8
    else:
        v1 = rng.choice(sorted({8, base, 12})) if base > 8 else rng.choice((8, 8, 12))
        v2 = rng.choice((v1, 8, 12)) if verse_bars is None else v1
    if verse_bars is None:
        v1, v2 = min(v1, vmax), min(v2, vmax)
    intro = rng.choice((2, 4, 4, 6, 8))
    while intro * fb > 16.0 and intro > 2:
        intro -= 2
    for _ in range(20):                                                       # Hook 1 between 0:30 and ~1:00
        h1 = (intro + v1) * fb
        if h1 < 30.0:
            if (intro + 2) * fb <= 16.0:
                intro += 2
            else:
                v1 += 4
        elif h1 > 60.0 and verse_bars is None and v1 > 4:
            v1 -= 4
        elif h1 > 60.0 and intro > 2:
            intro -= 2
        else:
            break
    brk = 4 if 4 * fb <= 14.0 else 2
    u = 2 if fast else 1                                                      # fast felt tempos: phrases twice as many bars
    brk = min(brk * u, bmax)
    secs = [("intro", intro), ("verse1", v1), ("hook1", hk)]
    if shape == "breakdown":
        secs.append(("bridge", brk))
    while (sum(n for nm, n in secs if nm != "intro" and nm != "verse1" and nm != "hook1") + v2 + hk) * fb < 40.0 + 0.01 and v2 < 16:
        v2 += 4                                                               # Hook 2 at least 40 s after Hook 1
    secs += [("verse2", v2), ("hook2", hk)]
    ocap = max(2, min(4, int(16.5 / fb)))
    v8 = min(8 * u, vmax)
    tail = {"classic": [("verse3", v8), ("bridge", brk), ("hook3", hk)],   # max 3 hooks (MooNxShaDoOW 18 Dec: "four too much")
            "breakdown": [("verse3", v8), ("hook3", hk)],
            "short-long": [("verse3", v8), ("hook3", hk)],
            "long-short": [("bridge", brk), ("hook3", hk)],
            "double-hook": [("bridge", brk), ("hook3", hk)],
            "three-verse": [("verse3", min(vmax, rng.choice((8, 12)) * u)), ("hook3", hk)],
            "late-bridge": [("verse3", v8), ("bridge", min(2 * brk, bmax)), ("hook3", hk)]}[shape]
    def used(x):
        return sum(n for _, n in x)
    while tail and used(secs) + used(tail) + 2 > total:                       # too long: drop from the end, keep
        if tail[-1][0].startswith("hook") and len(tail) >= 2 and tail[-2][0] == "bridge":   # a bridge always leads
            tail = tail[:-2]                                                  # into a hook - drop them together
        else:
            tail = tail[:-1]
    if tail and tail[-1][0].startswith("verse"):
        tail = tail[:-1]
    secs += tail
    left = total - used(secs)
    outro = min(ocap, left) if left >= 2 else max(left, 0)
    left -= outro
    def last_hook():
        return max(i for i, (nm, _) in enumerate(secs) if nm.startswith("hook"))
    def n_hooks():
        return sum(1 for nm, _ in secs if nm.startswith("hook"))
    while left >= v8 + hk and shape != "double-hook" and n_hooks() < 3:      # room: one more verse + hook (never past 3 hooks)
        lh_ = last_hook()   # ...BEFORE the bridge that leads into the last hook (MooNxShaDoOW 18 Dec: g-funk went
        at_ = lh_ - 1 if lh_ > 0 and secs[lh_ - 1][0] == "bridge" else lh_ + 1   # bridge, hook 3, verse 3, hook 4)
        secs[at_:at_] = [("verse", v8), ("hook", hk)]
        left -= v8 + hk
    if left >= hk + 2 and n_hooks() < 3 and not any(nm == "bridge" for nm, _ in secs[last_hook() - 1:last_hook()]):
        b_ = left - hk                                                        # room for a bridge + one more hook
        v_ = (b_ - 4) // 4 * 4 if b_ > bmax else 0                            # (a long gap starts with a short verse)
        secs[last_hook() + 1:last_hook() + 1] = ([("verse", v_)] if v_ else []) + [("bridge", b_ - v_), ("hook", hk)]
        left = 0
    def grow(i, cap, step):                                                   # add up to `cap` total bars at secs[i]
        nonlocal left
        add = min(left, cap - secs[i][1])
        add = add // step * step if step > 1 and add >= step else (add if step == 1 or left < step else 0)
        if add > 0:
            secs[i] = (secs[i][0], secs[i][1] + add)
            left -= add
    def gap_free():                                                           # nothing (but the 1-bar rule) left
        return left <= 0
    lh = last_hook()
    if left >= 8 * u and n_hooks() >= 3 and not any(nm.startswith("verse") for nm, _ in secs[[i for i, (nm, _) in enumerate(secs) if nm.startswith("hook")][-2] + 1:lh]):
        v_ = min(left, vmax) // 4 * 4                                         # lots of room but no more hooks: a verse 3
        at_ = lh - 1 if secs[lh - 1][0] == "bridge" else lh                   # (no extra hook) before the bridge into the last hook
        secs.insert(at_, ("verse", v_))
        left -= v_
        lh = last_hook()
    if left > 0 and secs[lh - 1][0] == "bridge":                              # 1) the bridge before the last hook
        grow(lh - 1, bmax, 1)
    for i in [i for i, (nm, _) in enumerate(secs) if nm.startswith("verse") and nm != "verse1"][::-1]:
        if left >= 4:                                                         # 2) later verses, a phrase at a time
            grow(i, vmax, 4)
    if left > 0 and (outro + min(left, 2)) * fb <= 17.4:                      # 3) the outro (stays <= ~17 s)
        k_ = min(left, max(0, int(17.4 / fb) - outro))
        outro += k_
        left -= k_
    h1i = next(i for i, (nm, _) in enumerate(secs) if nm == "hook1")
    if left >= 2 and secs[h1i + 1][0] != "bridge":                            # 4) a short breakdown after Hook 1
        k_ = min(left, bmax)
        secs.insert(h1i + 1, ("bridge", k_))
        left -= k_
    lh = last_hook()
    if left >= 2 and secs[lh - 1][0] != "bridge":                             # 5) a bridge before the last hook
        k_ = min(left, bmax)
        secs.insert(lh, ("bridge", k_))
        left -= k_
    if left > 0 and (secs[0][1] + 2) * fb <= 16.0 and (secs[0][1] + secs[1][1] + 2) * fb <= 60.0:
        k_ = min(left, 2)                                                     # 6) a longer intro (Hook 1 stays <= 1:00)
        secs[0] = ("intro", secs[0][1] + k_)
        left -= k_
    if left > 0:                                                              # 7) whatever is left: the bridges
        bi = [i for i, (nm, _) in enumerate(secs) if nm == "bridge"]
        if bi:
            per_ = -(-left // len(bi))
            for i in bi:
                k_ = min(left, per_, max(0, bmax - secs[i][1]))            # a bridge never past ~20 s: the song ends a little sooner
                secs[i] = ("bridge", secs[i][1] + k_)
                left -= k_
            if left > 0 and (outro + left) * fb <= 17.4:                      # bars the capped bridges can't take: the outro,
                outro += left
            elif left > 0:                                                    # else the last verse (the song still fills exactly)
                vi_ = [i for i, (nm, _) in enumerate(secs) if nm.startswith("verse")]
                if vi_:
                    secs[vi_[-1]] = (secs[vi_[-1]][0], secs[vi_[-1]][1] + left)
                else:
                    secs[bi[-1]] = ("bridge", secs[bi[-1]][1] + left)
        elif (outro + left) * fb <= 17.4:
            outro += left
        else:                                                                 # no bridge yet: a short one before the last hook
            secs.insert(last_hook(), ("bridge", left))
        left = 0
    if outro > 0:
        secs.append(("outro", outro))
    elif secs and secs[-1][0] != "outro":
        secs.append(("outro", 2))
    S_ = []                                                                   # the verse/hook numbers in order
    nv = nh = 0
    for nm, n in secs:
        if nm.startswith("verse"):
            nv += 1; nm = f"verse{nv}"
        elif nm.startswith("hook"):
            nh += 1; nm = f"hook{nh}"
        S_.append((nm, n))
    _form.shape = shape
    return S_


# ---- Mode 2A swap (MooNxShaDoOW 17 Dec): every instrument the ORIGINAL plays gets a close replacement in the same job, so the
# remix revolves around the song like the real thing. Keys = what the critic's ear names (critic.INSTRUMENTS).
try:
    import genre_instruments as _gi
    NAMES_EN = dict(_gi.NAMES)
except Exception:
    NAMES_EN = {}
SOUND_KIT = {   # Mode 2A: a part of the original, by how it sounds -> the studio's sounds of the same kind, closest first
    ("struck", "mid"): ["piano", "epiano", "wurli", "fm_piano", "vibraphone", "guitar", "guitar_acoustic", "harp", "marimba", "grand_piano"],
    ("held", "mid"): ["strings", "synth_pad", "organ", "choir", "tenor_sax", "horn", "clarinet"],
    ("struck", "high"): ["pluck", "glock", "bell", "kalimba", "vibraphone", "xylo", "marimba", "tubular_bells", "harp", "strings_pizz"],
    ("held", "high"): ["strings", "flute", "synth_lead", "choir", "synth_pad"],
    ("held", "low"): ["synth_pad", "organ", "choir", "strings", "horn", "trombone"],
    ("struck", "low"): ["piano", "epiano", "guitar", "marimba"],
}
SWAP_ROLE = {   # the job that instrument does in the original
    "piano": "chords", "electric piano": "chords", "organ": "chords", "acoustic guitar": "chords", "clean electric guitar": "chords",
    "nylon guitar": "chords", "skank guitar": "chords", "accordion": "chords", "distorted guitar": "chords", "synth stabs": "chords",
    "vinyl samples": "chords", "harp": "arp",
    "synth pad": "pad", "strings": "pad", "choir": "pad", "supersaw": "pad", "pedal steel": "pad",
    "synth lead": "lead", "whistle synth": "lead", "saxophone": "lead", "flute": "lead", "violin": "lead", "distorted synth": "lead",
    "talkbox": "lead", "vocal chops": "lead", "ney": "lead", "mizmar": "lead", "clarinet": "lead", "fiddle": "lead", "cowbell": "lead",
    "arabic keyboard": "lead", "oud": "lead", "sitar": "lead", "twang guitar": "lead",
    "brass": "counter", "tuba": "counter", "banjo": "counter",
    "plucks": "arp", "bells": "arp", "marimba": "arp", "kalimba": "arp", "steel drums": "arp", "arpeggiator": "arp",
    "santur": "arp", "qanun": "arp", "balalaika": "arp",
    "vibraphone": "arp", "tubular bells": "arp", "wurlitzer": "chords", "wah guitar": "chords", "chiptune lead": "lead",
}
SWAP_CLOSE = {  # the closest sounds the studio plays, closest first; the same sound only as a last resort
    "piano": ["epiano", "wurli", "harp", "marimba", "grand_piano", "piano"], "electric piano": ["wurli", "fm_piano", "epiano_trem", "piano", "organ", "epiano"],
    "organ": ["synth_pad", "wurli", "choir", "epiano", "organ"], "acoustic guitar": ["harp", "guitar", "piano", "guitar_acoustic"],
    "clean electric guitar": ["guitar_acoustic", "wah_guitar", "epiano", "pluck", "guitar"], "nylon guitar": ["harp", "guitar", "guitar_acoustic", "nylon_guitar"],
    "skank guitar": ["pluck", "guitar", "epiano"], "accordion": ["organ", "clarinet", "harmonica", "harp", "accordion"], "distorted guitar": ["supersaw_lead", "brass_stac", "guitar"],
    "synth stabs": ["brass_stac", "pluck", "epiano"], "vinyl samples": ["epiano", "strings", "horn"], "harp": ["guitar_acoustic", "pluck", "piano", "harp"],
    "synth pad": ["strings", "choir", "organ", "synth_pad"], "strings": ["synth_pad", "choir", "strings_pizz", "horn", "strings"],
    "choir": ["synth_pad", "strings", "organ", "choir"], "supersaw": ["synth_lead", "brass_stac", "strings", "supersaw_lead"],
    "pedal steel": ["strings", "synth_lead", "guitar"],
    "synth lead": ["supersaw_lead", "chip_lead", "gfunk_whistle", "pluck", "synth_lead"], "whistle synth": ["synth_lead", "flute", "chip_lead", "gfunk_whistle"],
    "saxophone": ["tenor_sax", "clarinet", "trumpet", "flute", "alto_sax"], "flute": ["clarinet", "alto_sax", "synth_lead", "flute"],
    "violin": ["flute", "clarinet", "strings"], "distorted synth": ["supersaw_lead", "synth_lead", "brass_stac"], "talkbox": ["gfunk_whistle", "synth_lead", "flute", "talkbox"],
    "vocal chops": ["choir", "synth_lead", "flute"], "ney": ["flute", "duduk", "clarinet", "ney"], "mizmar": ["alto_sax", "trumpet", "clarinet"],
    "clarinet": ["flute", "alto_sax", "clarinet"], "fiddle": ["flute", "strings"], "cowbell": ["bell", "marimba"],
    "arabic keyboard": ["synth_lead", "flute"], "oud": ["guitar", "nylon_guitar", "harp", "pluck", "oud"], "sitar": ["guitar", "koto", "harp", "pluck", "sitar"],
    "twang guitar": ["guitar", "guitar_acoustic"],
    "brass": ["horn", "trombone", "alto_sax", "trumpet", "brass_stac"], "tuba": ["trombone", "horn", "tuba"], "banjo": ["guitar_acoustic", "pluck", "banjo"],
    "plucks": ["harp", "kalimba", "marimba", "guitar_acoustic", "pluck"], "bells": ["glock", "tubular_bells", "xylo", "marimba", "bell"], "marimba": ["xylo", "vibraphone", "kalimba", "marimba"],
    "kalimba": ["marimba", "vibraphone", "glock", "kalimba"], "steel drums": ["marimba", "kalimba", "vibraphone", "steel_drum"], "arpeggiator": ["pluck", "harp", "marimba"],
    "santur": ["harp", "marimba", "bell"], "qanun": ["harp", "guitar_acoustic", "pluck", "qanun"], "balalaika": ["guitar_acoustic", "harp", "balalaika"],
    "vibraphone": ["marimba", "epiano", "glock", "vibraphone"], "tubular bells": ["bell", "hand_chimes", "glock", "tubular_bells"],
    "wurlitzer": ["epiano", "fm_piano", "piano", "wurli"], "wah guitar": ["guitar", "pluck", "guitar_acoustic", "wah_guitar"],
    "chiptune lead": ["synth_lead", "pluck", "bell", "chip_lead"],
}


def asked_instruments(words: str, available=None) -> list:
    """The instruments the words name that the studio can actually play (whole words, plurals ok)."""
    return _asked(words, set(available or INS.SPECS))


MINE_WORDS = {}   # the user's own sounds: his name for it (lower case) -> "my_..." id; the studio fills it (my_sounds.py)


def _asked(words, avail):
    """Instrument names in the words, in the order written, longest name first ('electric piano' is not a 'piano'),
    whole words (plurals ok), only those the studio can play. His own sounds' names count too (they win a tie)."""
    t = (words or "").lower()
    taken, hits = [], []
    W_ = {**WORDS, **MINE_WORDS}
    for w in sorted(W_, key=len, reverse=True):
        for m in re.finditer(rf"\b{re.escape(w)}(s|es)?\b", t):
            if any(a < m.end() and m.start() < b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            hits.append((m.start(), W_[w]))
    return list(dict.fromkeys(v for _, v in sorted(hits) if v in avail))


# ---------------------------------------------------------------- the user's MIXER (18 Dec, MooNxShaDoOW: "advanced control
# for experts" - every genre's instruments, volumes and song rules are the user's to change; ours stay the default and
# "Restore our defaults" brings them back). logs/mixer.json: {"all": {...}, "genres": {"drill": {...}}, "styles": {"uk drill": {...}, "house": {...}}}
# - the narrower one wins: all < genre < style. House is a genre of its own here (all < house < deep house): its beats are made as a
# style of pop, but pop's settings don't reach them. It stands with the styles because older releases know only "all" and "genres". Each with
#   "inst":   {role: {instrument: weight}}   roles: chords lead counter pad double arp bass kit 808
#             weight 0 = never, 0.5 = less, 1 = normal, 2 = more, 100 = always (an instrument outside the genre's own
#             list joins it with a weight > 0 - the user's choice beats the genre's veto)
#   "volume": {part: dB}  parts: chords lead counter pad double arp bass kick snare hats perc crash; "mute": [parts]
#   "rules":  hooks (0-4), verse_bars, length (s), bpm (number or [lo, hi]), key ("C#m"), intro / outro / bridge (bool)
MIX_PARTS = ("chords", "lead", "counter", "pad", "double", "arp", "bass", "kick", "snare", "hats", "perc", "crash")
INST_ROLES = ("chords", "lead", "counter", "pad", "double", "arp", "bass")
DRUM_GROUP = {"kick": "kick", "snare": "snare", "clap": "snare", "hat": "hats", "ohat": "hats", "rim": "perc", "perc": "perc",
              "cowbell": "perc", "scratch": "perc", "chop": "perc", "crash": "crash"}
BASS_SOUNDS = ("808", "bass_guitar", "upright_bass", "bass_pick", "fm_bass")


# "Sound & feel" (19 Dec, MooNxShaDoOW: "more control so anyone can make it his taste") - the choices each one offers
FEEL_OPTS = {
    "scale": ("minor", "major", "harmonic", "phrygian", "dorian"),
    "chords": ("simple", "7ths", "9ths"),
    "melody": ("sparse", "normal", "busy"),
    "swing": ("none", "light", "heavy"),
    "slides": ("none", "few", "many"),
    "drums": ("strict", "normal", "wild"),
    "hat_rolls": ("on", "off"),
    "hook_drop": ("on", "off"),
    "dj": ("on", "off"),
    "skips": ("on", "off"),
    "tone": ("dark", "warm", "bright"),
    "space": ("dry", "normal", "big"),
    "width": ("narrow", "normal", "wide"),
    "punch": ("soft", "normal", "hard"),
    "drive": ("clean", "normal", "dirty"),
    "vinyl": ("off", "light", "heavy"),
    "drum_variety": ("same", "normal", "wide"),
    "chops": ("off", "less", "normal", "more"),
    "scratch": ("off", "less", "normal", "more"),
    "cowbell": ("off", "less", "normal", "more"),
    "groove": ("off", "less", "normal", "more"),
    "voice": ("off", "less", "normal", "more"),                               # 23 Dec: how much of every phrase the melody leaves to a singer
    "keeper": ("hat", "shaker", "brush", "tamb", "finger"),                   # ... and what keeps the time (Default: every beat its own)
    "player": ("tight", "natural", "loose"),                                  # 22 Dec: how the Session Player plays
    "pop_kind": ("disco", "electro", "band", "piano", "acoustic", "tropical"),   # plain pop only: which kind (rnbpop.KINDS)
    "character": ("off", "minimal", "hard", "melodic", "oldschool"),          # the producer's character (character.py)
}
# 22 Dec (the Mixer's sound controls): each melodic instrument's own tone, touch and note length, on top of the above.
# Default = the studio's own choice for every beat (it varies them).
SOUND_PARTS = ("chords", "lead", "counter", "pad")
SOUND_TONE = {"dark": "dark", "warm": "warm", "soft": "soft", "bright": "open"}
SOUND_TOUCH = {"punchy": 0.0, "normal": 0.004, "soft": 0.018}
SOUND_NOTES = {"short": 0.72, "normal": 1.0, "long": 1.35}
for _p in SOUND_PARTS:
    FEEL_OPTS["tone_" + _p] = tuple(SOUND_TONE)
    FEEL_OPTS["touch_" + _p] = tuple(SOUND_TOUCH)
    FEEL_OPTS["notes_" + _p] = tuple(SOUND_NOTES)


def apply_part_sound(design: dict, part: str, tone=None, touch=None, notes=None):
    """Puts one part's tone / touch / note length into a beat's design (used for his Mixer settings and per-beat edits)."""
    if tone in SOUND_TONE:
        design.setdefault("tone", {})[part] = SOUND_TONE[tone]
    if touch in SOUND_TOUCH or notes in SOUND_NOTES:
        sh = design.setdefault("shape", {}).setdefault(part, {"att": 0.0, "len": 1.0})
        if touch in SOUND_TOUCH:
            sh["att"] = SOUND_TOUCH[touch]
        if notes in SOUND_NOTES:
            sh["len"] = SOUND_NOTES[notes]

# 20 Dec (MooNxShaDoOW: "add a 'Vocal chops' row to the Mixer for every case like this ... default off too"): the
# EXTRAS - small sounds the studio used to add on its own in some genres, each now his choice in 'Sound & feel'.
# Level: off / less / normal / more. Default: chops off everywhere; the others play where the genre always had them.
# Turned on in another genre, they play there too (his choice beats the genre's habit).
EXTRAS = ("chops", "scratch", "cowbell", "groove")
EXTRA_HOME = {"chops": (), "scratch": ("g-funk", "boom bap", "phonk"), "cowbell": ("phonk",),
              "groove": ("trap", "r&b", "plugg", "phonk", "g-funk")}
VOICE_LIKE = ("talkbox", "choir", "choir_aah", "choir7", "choir7_aah")   # sounds that sing 'ooh / aah / wah' like a voice
EXTRA_NAMES = {"chops": "vocal chops", "scratch": "DJ scratches", "cowbell": "cowbell ticks", "groove": "groove percussion"}


def extra_default(genre, kind) -> str:
    return "normal" if (genre_of(genre) or "") in EXTRA_HOME.get(kind, ()) else "off"


def extra_levels(genre, F=None) -> dict:
    """Each extra's level for a beat: his 'Sound & feel' choice, or the genre's own default."""
    F = clean_feel(F)
    return {k: F.get(k) or extra_default(genre, k) for k in EXTRAS}


def clean_feel(F) -> dict:
    return {k: v for k, v in (F or {}).items() if k in FEEL_OPTS and v in FEEL_OPTS[k]} if isinstance(F, dict) else {}


def _style_feel(g, style) -> dict:
    """Where a style's 'Sound & feel' differs from its genre's."""
    import house as HOUSE_
    import progressions as PG
    import rnbpop as RP_
    import styles as STY
    P, D, A, own = GENRES[g], STY.dna(g, style), STY.at(style, g), STY.STYLES[style].get("dna") or {}
    mid = lambda v: sum(v) / len(v) if isinstance(v, (list, tuple)) else float(v or 0)
    house_ = style in HOUSE_.STYLES
    pockets = [mid(p["swing"]) for p in (RP_.POCKETS.get(style) or {}).values()]
    sw = 2 * mid(A["sixteenths"]) if house_ else mid(pockets) if pockets else mid(D.get("swing_range") or D.get("swing", P["swing"]))
    ext = 0 if own.get("chord_ext") == 0 else 9 if D.get("chord_ext") == 9 else 7 if P["seventh"] or D.get("chord_ext") == 7 else 0
    nsl = 0 if house_ else mid((D.get("bass") or {}).get("slides_per_8_bars"))
    dust = float(TUNE_.get("mix.dust", style, g))
    dust = dust if dust >= 0 else DUSTY[style][1] if style in DUSTY else float(P.get("texture") or 0)
    out = {"scale": " / ".join(TUNE_.over("chords", style, PG.STYLE_BOOK.get(style)) or P["scales"]), "chords": {0: "simple", 7: "7ths", 9: "9ths"}[ext],
           "swing": "none" if sw < 0.05 else "light" if sw < 0.15 else "heavy", "slides": "none" if nsl <= 0 else "few" if nsl <= 1 else "many",
           "skips": "on" if D.get("beat_skips") else "off", "drive": "dirty" if (D.get("bass") or {}).get("distort") or g == "trap" else "normal",
           "vinyl": "off" if dust <= 0 else "light" if dust < 0.9 else "heavy"}
    if A.get("ways") and not own.get("hat_rolls"):                            # (its hats move its own way: styles.groove takes the rolls out)
        out["hat_rolls"] = "off"
    return out


def feel_defaults(genre, style="") -> dict:
    """What each 'Sound & feel' Default IS for a genre or a style (the Mixer shows it next to the Default chip)."""
    g = genre_of(genre) or "trap"
    if style and style not in STY_OLD:
        return {**feel_defaults(g), **_style_feel(g, style)}
    P, D = GENRES[g], GD.dna(g)
    ext = 9 if D.get("chord_ext") == 9 else (7 if (P["seventh"] or D.get("chord_ext") == 7) else 0)
    sw = D.get("swing", P["swing"])
    nsl = int(((D.get("bass") or {}).get("slides_per_8_bars")) or 0)
    tx = float(P.get("texture") or 0.0)
    return {"scale": " / ".join(list(P["scales"]) + (["major"] if g == "g-funk" and "major" not in P["scales"] else [])), "chords": {0: "simple", 7: "7ths", 9: "9ths"}[ext],
            "melody": "normal", "swing": "none" if sw < 0.05 else ("light" if sw < 0.15 else "heavy"),
            "slides": "none" if nsl <= 0 else ("few" if nsl <= 1 else "many"), "drums": "normal",
            "hat_rolls": "on" if P["drums"] in ("trap", "drill", "phonk", "plugg", "hiphop") and g != "hip hop" else "off",
            "hook_drop": "off" if g in SMOOTH_GENRES else "on", "dj": "on", "skips": "on" if D.get("beat_skips") else "off",
            "tone": "varies", "space": "varies", "width": "varies", "punch": "normal",
            "drive": "dirty" if (D.get("bass") or {}).get("distort") or g == "trap" else "normal",
            "vinyl": "off" if tx <= 0 else ("light" if tx < 0.9 else "heavy"),
            "drum_variety": "normal", "player": "natural", "voice": "varies" if g == "g-funk" and style not in STY_OLD and TUNE_.now() >= 72 else "normal", "keeper": "varies", "pop_kind": "varies", "character": "off", **{k: extra_default(g, k) for k in EXTRAS},
            **{k_ + "_" + p_: "varies" for p_ in SOUND_PARTS for k_ in ("tone", "touch", "notes")}}


def prefs_file() -> str:
    try:
        import studio_paths as _sp
        return os.path.join(_sp.LOG_DIR, "mixer.json")
    except Exception:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", "mixer.json")


def _wnum(w) -> float:
    try:
        return max(0.0, float(w))
    except (TypeError, ValueError):
        return 1.0


def _num(v, lo, hi):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if lo <= x <= hi else None


def clean_rules(R) -> dict:
    """His song rules, checked: anything malformed is dropped (a broken settings file never breaks a beat)."""
    out = {}
    if not isinstance(R, dict):
        return out
    h = _num(R.get("hooks"), 0, 4)
    if h is not None:
        out["hooks"] = int(h)
    v = _num(R.get("verse_bars"), 4, 32)
    if v is not None:
        out["verse_bars"] = int(v) // 4 * 4 or 4
    ln = _num(R.get("length"), 60, 600)
    if ln is not None:
        out["length"] = ln
    b = R.get("bpm")
    if isinstance(b, (list, tuple)) and len(b) == 2:
        lo_, hi_ = _num(b[0], 50, 220), _num(b[1], 50, 220)
        if lo_ is not None and hi_ is not None:
            out["bpm"] = [int(min(lo_, hi_)), int(max(lo_, hi_))]
    elif b not in (None, "", 0):
        b_ = _num(b, 50, 220)
        if b_ is not None:
            out["bpm"] = b_
    k = str(R.get("key") or "").strip()
    if re.fullmatch(r"[A-G][#b]?m?", k):
        out["key"] = k
    for k_ in ("intro", "outro", "bridge"):
        if isinstance(R.get(k_), bool):
            out[k_] = R[k_]
    return out


def _clean_section(src) -> dict:
    """One 'all' / genre block of Mixer settings, checked - anything malformed or unknown is dropped."""
    out = {}
    if not isinstance(src, dict):
        return out
    inst = {}
    for role, w in (src.get("inst") or {}).items() if isinstance(src.get("inst"), dict) else ():
        if isinstance(w, dict) and len(str(role)) <= 24:
            w_ = {str(k)[:60]: _wnum(v) for k, v in list(w.items())[:40]}
            if w_:
                inst[str(role)] = w_
    vol = {}
    for k, v in (src.get("volume") or {}).items() if isinstance(src.get("volume"), dict) else ():
        v_ = _num(v, -60, 24)
        if k in MIX_PARTS and v_ is not None:
            vol[k] = v_
    mute = sorted({m for m in src.get("mute") or [] if m in MIX_PARTS}) if isinstance(src.get("mute"), list) else []
    for k, v in (("inst", inst), ("volume", vol), ("mute", mute), ("rules", clean_rules(src.get("rules"))),
                 ("feel", clean_feel(src.get("feel")))):
        if v:
            out[k] = v
    return out


def page_of(name) -> tuple:
    """A name in the Mixer -> the part of the file it stands in and its key: ("genres", "trap"), ("styles", "detroit"), ("styles", "house"); ("", "") = unknown."""
    import styles as STY
    n = str(name or "").strip().lower()
    if n in ("", "all"):
        return "all", ""
    if n in STY.STYLES:                                                       # (asked first: "uk drill" names its genre too)
        return "styles", n
    g = genre_of(n)
    return ("genres", g) if g else ("", "")


def pages_over(genre, style="") -> list:
    """Whose settings a beat follows, the widest first. A style of another genre counts as none (as in styles.dna)."""
    import styles as STY
    st = STY.STYLES.get(style or "")
    if not st or st["parent"] != genre:
        return [("genres", genre)] if genre else []
    top = STY.top(style)
    return [("styles", top) if top else ("genres", genre)] + ([("styles", style)] if style != top else [])


def clean_settings(d) -> dict:
    """A whole Mixer settings file (the live one or a shared one), checked: {'all': {..}, 'genres': {g: {..}}, 'styles': {s: {..}}}."""
    if not isinstance(d, dict):
        return {"genres": {}}
    out = {"genres": {}}
    a = _clean_section(d.get("all"))
    if a:
        out["all"] = a
    for g, v in (d.get("genres") or {}).items() if isinstance(d.get("genres"), dict) else ():
        g_ = genre_of(str(g))
        c = _clean_section(v)
        if g_ and c:
            out["genres"][g_] = c
    for s, v in (d.get("styles") or {}).items() if isinstance(d.get("styles"), dict) else ():
        box, n = page_of(s)
        c = _clean_section(v)
        if box == "styles" and c:
            out.setdefault("styles", {})[n] = c
    return out


WISHES = {}   # what THIS request leaves out or fixes in words ("no drums", "2 minutes") - set by the studio for one request (wishes.py)


def like_prefs() -> dict:
    """A beat like a song ignores the Mixer - but not what the same sentence says ("a beat like <link>, no drums")."""
    return {k: WISHES[k] for k in ("mute", "no_tag") if WISHES.get(k)}


def user_prefs(genre=None, style=None) -> dict:
    """The settings for this beat: the saved Mixer, with this request's own words on top. style: None = the one this request asks for, "" = none."""
    pf = _saved_prefs(genre, WISHES.get("style") if style is None else style)
    if WISHES:
        import wishes as _w
        pf = _w.onto(pf, WISHES)
    return pf


def _saved_prefs(genre=None, style="") -> dict:
    """The user's own settings for this genre and style ('all' first, the genre's own on top, then the style's). {} = the studio's defaults."""
    try:
        with open(prefs_file(), encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception:
        return {}
    out = {"inst": {}, "volume": {}, "mute": [], "rules": {}, "feel": {}}
    if not isinstance(d, dict):
        return {}
    box, g = page_of(genre)
    if box == "styles":                                                       # (a style's own name)
        import styles as STY
        g, style = STY.STYLES[g]["parent"], g
    at_ = lambda box, k: (d.get(box) if isinstance(d.get(box), dict) else {}).get(k) or {}
    for src in [d.get("all") or {}] + [at_(*p_) for p_ in pages_over(g, style)]:
        if not isinstance(src, dict):
            continue
        for role, w in (src.get("inst") or {}).items() if isinstance(src.get("inst"), dict) else ():
            if isinstance(w, dict):
                out["inst"].setdefault(str(role), {}).update({str(k): _wnum(v) for k, v in w.items()})
        for k, v in (src.get("volume") or {}).items() if isinstance(src.get("volume"), dict) else ():
            v_ = _num(v, -60, 24)
            if k in MIX_PARTS and v_ is not None:
                out["volume"][k] = v_
        if isinstance(src.get("mute"), list):
            out["mute"] = sorted(set(out["mute"]) | {m for m in src["mute"] if m in MIX_PARTS})
        out["rules"].update(clean_rules(src.get("rules")))
        out["feel"].update(clean_feel(src.get("feel")))
    return out if any(out.values()) else {}


def outside_instruments(S) -> list:
    """The melodic sounds of this beat that are NOT part of its genre's own palette (genre_own) - the studio never
    picks those by itself, so each one is the user's choice: a word he typed, a Mixer setting, or one of his own sounds."""
    own = set(genre_own(getattr(S, "genre", "") or ""))
    if ((getattr(S, "design", None) or {}).get("style")):                     # a style brings its own sounds (styles.py)
        own |= set((getattr(S, "dna", None) or {}).get("lead_pref") or ()) | set((getattr(S, "dna", None) or {}).get("chords_pref") or ())
        own |= {REAL_FOR[x] for x in list(own) if x in REAL_FOR}
    used = [v for k, v in (getattr(S, "inst", None) or {}).items() if k in INST_ROLES and k != "bass" and v]
    if getattr(S, "gf", False) and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 48:   # g-funk's low synth, its keys and guitar as leads, a rare wind: the studio's own picks
        import gfunk as GF_
        w_ = {x for r_ in ((getattr(S, "prefs", None) or {}).get("inst") or {}).values() if isinstance(r_, dict) for x, v in r_.items() if v}
        own |= set(GF_.SIGNATURE + GF_.GUESTS + GF_.WINDS + ("organ_soft",)) - w_
    if ((getattr(S, "design", None) or {}).get("pop")):                       # the kinds of pop bring their own (rnbpop.py)
        import rnbpop as RP49_
        w_ = {x for r_ in ((getattr(S, "prefs", None) or {}).get("inst") or {}).values() if isinstance(r_, dict) for x, v in r_.items() if v}
        own |= set(RP49_.CORE) - w_
    if getattr(S, "choir_is", ""):                                            # the studio's own choice where the style has one (choirs.py)
        own.add(S.choir_is)
    return [x for x in dict.fromkeys(used) if x not in own or str(x).startswith("my_")]


def shown(inst, tag: bool = True) -> str:
    """An instrument as the reports show it: his own sounds by the name he gave them ('meaow 2 (yours)')."""
    if str(inst).startswith("my_"):
        nm = next((k for k, v in MINE_WORDS.items() if v == inst), None) or str(inst)[3:].replace("_", " ")
        return f"{nm} (yours)" if tag else nm
    return str(inst)


def his_pick(S, role, inst) -> bool:
    """Is this part's sound HIS choice? One of his own sounds, a Mixer setting that brings it in, or a swap in Edit a beat."""
    if not inst:
        return False
    if str(inst).startswith("my_"):
        return True
    w = (((getattr(S, "prefs", None) or {}).get("inst") or {}).get(role) or {})
    try:
        if float(w.get(inst, 0)) > 0 and inst not in set(genre_own(getattr(S, "genre", "") or "")):
            return True
    except (TypeError, ValueError):
        pass
    return role in ((getattr(S, "mix_edit", None) or {}).get("swapped") or [])


def user_choices(S) -> dict:
    """What the user set on purpose in the Mixer, as {critic problem tag: why}. The judge reports these as his choice
    instead of counting them against the beat (MooNxShaDoOW 19 Dec: 'judging respects the user's Mixer settings')."""
    F = clean_feel(getattr(S, "feel", None))
    pf = getattr(S, "prefs", None) or {}
    ed = getattr(S, "mix_edit", None) or {}
    G = mix_gains(S)
    db = {p: (20 * np.log10(v) if v > 0 else -99.0) for p, v in G.items()}
    muted = [p for p, v in db.items() if v <= -98]
    melodic = [p for p in INST_ROLES if p != "bass"]
    out = {}

    def add(tag, why):
        out.setdefault(tag, why)
    if getattr(S, "character", "") == "minimal":
        for tag in ("energy", "empty"):
            add(tag, "character: minimal")
    if F.get("width") == "narrow":
        add("narrow", "width: narrow")
    if F.get("width") == "wide":
        add("phase", "width: wide")
    if F.get("tone") == "dark" or db["bass"] >= 2 or db["kick"] >= 3:
        add("muddy", "tone dark" if F.get("tone") == "dark" else "bass/kick turned up")
    if F.get("tone") == "bright" or db["bass"] <= -3:
        add("thin", "tone bright" if F.get("tone") == "bright" else "bass turned down")
    sound_ = [k for k in ("tone", "space", "width", "punch", "drive", "vinyl") if k in F]
    if sound_ or muted or any(abs(v) >= 2 for v in db.values() if v > -98):
        by_mood = getattr(S, "mood_is", None) and sound_ and not any(k in (getattr(S, "mood_set", None) or []) for k in sound_)
        add("mix_ref", "the mood that was asked for" if by_mood else "your sound settings" if sound_ else "your volumes")
    if db["hats"] >= 2 or db["perc"] >= 2 or F.get("vinyl") == "heavy" or F.get("drive") == "dirty":
        add("clicky", "hats/perc up" if db["hats"] >= 2 or db["perc"] >= 2 else f"{'vinyl heavy' if F.get('vinyl') == 'heavy' else 'drive dirty'}")
    if F.get("melody") == "sparse" or F.get("drums") == "strict" or any(p in muted for p in melodic + ["kick", "snare", "hats"]) \
            or any(db[p] <= -3 for p in melodic):
        add("energy", "sparser / quieter parts")
    calm_ = [m_ for m_ in getattr(S, "moods", None) or [] if m_ in ("chill", "smooth", "dreamy", "ambient", "sad", "emotional")]
    if calm_:                                                                 # 23 Dec: a chill beat was marked down for not being exciting
        add("energy", f"a {calm_[0]} beat")
    if F.get("swing") in ("light", "heavy") or F.get("drums") == "wild" or F.get("skips") == "on" or any(p in muted for p in ("kick", "snare", "hats")):
        add("groove", "swing / drum feel")
        add("loose", "swing / drum feel")
    R = dict(pf.get("rules") or {})
    if R.get("hooks") == 0 or F.get("hook_drop") == "off":
        add("flat_hooks", "no hooks" if R.get("hooks") == 0 else "hook drop off")
    elif getattr(S, "form", "") == "no hook":
        add("flat_hooks", "on purpose: a beat without a hook, as many Detroit beats are")
    # the team's own ears (not critic problems): what each would otherwise mark down
    if R.get("intro") is False:
        add("intro_off", "no intro")
    if R.get("outro") is False:
        add("outro_off", "no outro")
    if "length" in R:
        add("length", "your song length")
    if "bpm" in R:
        add("tempo", "your tempo")
    if "verse_bars" in R:
        add("verse_len", "your verse length")
    if getattr(S, "form", None) == "song":                                    # Follow it closely (19 Dec): the linked song's
        add("length", "the song's layout (Follow it closely)")               # layout set the length, the verses and the hooks
        add("verse_len", "the song's layout (Follow it closely)")
        if not any(n == "intro" for n, _, _ in (getattr(S, "sections", None) or [])):
            add("intro_off", "the song's layout (Follow it closely)")
    if F.get("melody") == "busy":
        add("busy", "melody: busy")
    od_ = getattr(S, "own_drums", None) or {}                                 # 20 Dec: his own drum / 808 sounds - their tone
    if od_:                                                                   # is his design, so what it does is his choice
        why_ = "your own drum sounds"
        add("mix_ref", why_)
        if any(p in od_ for p in ("hat", "ohat", "rim", "snare", "clap")):
            add("clicky", why_)
        if "kick" in od_ or "808" in od_:
            add("muddy", why_)
            add("thin", why_)
    if outside_instruments(S):                                                # 19 Dec: sounds from outside the genre are his
        add("vibe", "your instruments")                                       # choice: the review says how far they move it,
        add("vibe_partial", "your instruments")                               # it never marks the beat down for them
    if pf.get("inst") or ed.get("swapped") or "scale" in F or "bpm" in R:
        why_ = "your instruments" if (pf.get("inst") or ed.get("swapped")) else ("your scale" if "scale" in F else "your tempo")
        add("vibe", why_)
        add("vibe_partial", why_)
        add("taste", why_)
    return out


def fit_swap(S, role) -> int:
    """23 Dec: an instrument swapped in by hand - the WHOLE part moves by octaves to where that instrument plays, so its melody
    keeps its shape (a tuba given a synth's high line had every note folded down on its own). Returns the semitones moved."""
    import instrument_book as IB
    e, ns = IB.entry(S.inst.get(role)), S.notes.get(role)
    if role == "bass" or not e or not ns:
        return 0
    oc = ((getattr(S, "design", None) or {}).get("oct") or {}).get(role, 0) if role in ("lead", "counter") else 0
    off = lambda k: sum(not e["lo"] <= n[1] + oc + k <= e["hi"] for n in ns)
    k = min((0, -12, 12, -24, 24, -36, 36), key=lambda k: (off(k), abs(k)))
    if k and off(k) < off(0):
        S.notes[role] = [(n[0], n[1] + k) + tuple(n[2:]) for n in ns]
        return k
    return 0


def extreme_mix(S) -> list:
    """His Mixer is his choice and never marks a beat down - but the report says it plainly when a setting is that far out."""
    G = mix_gains(S)
    db = {p: (20 * math.log10(v) if v > 0 else -99.0) for p, v in G.items()}
    has = lambda p: bool(S.notes.get(p)) if p in S.notes else any(d[1] in {"hats": ("hat", "ohat")}.get(p, (p,)) for d in S.drums)
    loud = [p for p, v in db.items() if v >= 9 and has(p)]
    gone = [p for p in ("kick", "snare", "bass", "lead") if db.get(p, 0) <= -18 and has(p)]
    out = []
    if loud:
        out.append(f"{', '.join(loud)} far above everything else (+{max(db[p] for p in loud):.0f} dB)")
    if gone:
        out.append(f"{', '.join(gone)} can hardly be heard")
    return out


def mix_gains(S) -> dict:
    """part -> linear gain: the genre settings (S.prefs) with this beat's own edits on top (S.mix_edit)."""
    pf = getattr(S, "prefs", None) or {}
    ed = getattr(S, "mix_edit", None) or {}
    db = dict(pf.get("volume") or {})
    db.update(ed.get("volume") or {})
    mute = set(ed["mute"]) if "mute" in ed else set(pf.get("mute") or [])
    return {p: (0.0 if p in mute else 10 ** (max(-30.0, min(12.0, float(db.get(p, 0.0)))) / 20.0)) for p in MIX_PARTS}


def _two_hook_form(secs, fb):
    """A 2-hook beat (MooNxShaDoOW 19 Dec: half the beats, so a singer / rapper gets more freedom): everything after
    Hook 2 becomes one long open verse 3 for the voice, then a short breakdown and the outro - no third hook."""
    secs = [tuple(x) for x in secs]
    hooks = [i for i, (nm, _) in enumerate(secs) if nm.startswith("hook")]
    if len(hooks) <= 2:
        return secs
    h2 = hooks[1]
    tail = secs[h2 + 1:]
    outro = [x for x in tail if x[0].startswith("outro")]
    rest = sum(n for nm, n in tail if not nm.startswith("outro"))
    vmax = max(8, int(45.0 / fb) // 4 * 4)
    bmax = max(2, int(20.5 / fb))
    v3 = min(rest, vmax) // 4 * 4 if rest >= 8 else rest
    left = rest - v3
    br = min(left, bmax)
    left -= br
    v4 = left if left * fb >= 14.0 else 0          # a long tail: verse 3, a breakdown (switch-up), verse 4
    v3 += left - v4                                # a few bars the breakdown can't hold: the verse (bars stay exact)
    out = secs[:h2 + 1] + ([("verse", v3)] if v3 else []) + ([("bridge", br)] if br else []) \
        + ([("verse", v4)] if v4 else []) + outro
    nv = nh = 0
    fixed = []
    for nm, n in out:                              # renumber
        k = nm.rstrip("0123456789")
        if k == "verse":
            nv += 1; nm = f"verse{nv}"
        elif k == "hook":
            nh += 1; nm = f"hook{nh}"
        else:
            nm = k
        fixed.append((nm, n))
    return fixed


def _full_choruses(secs, fb):
    """A pop beat with two hooks gives each one a whole chorus: 8 bars of 19 seconds become 16, taken from its longest verses (24 Dec)."""
    secs = [list(x) for x in secs]
    hooks = [x for x in secs if x[0].startswith("hook")]
    if not hooks or hooks[0][1] != 8 or 16 * fb > 45.0:
        return [tuple(x) for x in secs]
    need, keep = 8 * len(hooks), [tuple(x) for x in secs]
    while need > 0:
        v = max((x for x in secs if x[0].startswith("verse") and x[0] != "verse1"), key=lambda x: x[1], default=None)   # (verse 1 sets where Hook 1 comes)
        if v is None or v[1] < 12:
            return keep
        v[1] -= 4
        need -= 4
    for x in hooks:
        x[1] = 16
    return [tuple(x) for x in secs]


def _break_up(secs, fb, bridges=True):
    """A verse of more than about 66 seconds becomes even ones with a short break before every second (felt bars in, felt bars out)."""
    most, bmax, out = max(8, int(45.0 / fb) // 4 * 4), max(2, int(14.0 / fb) // 2 * 2), []
    for nm, n in secs:
        if not nm.startswith("verse") or n * fb <= 66.0:
            out.append((nm.rstrip("0123456789"), n))
            continue
        k = -(-n // most)
        br = (k // 2) * bmax if bridges and n - (k // 2) * bmax >= 8 * k else 0
        n -= br
        each, more = n // k // 4 * 4, (n - n // k // 4 * 4 * k) // 4          # (the bars left over: four more for the first ones)
        for i in range(k):
            v = each + 4 * (i < more) if i < k - 1 else n
            if br and i % 2:
                out.append(("bridge", bmax))
            out.append(("verse", v))
            n -= v
    c, res = {"verse": 0, "hook": 0}, []
    for k, n in out:
        if k in c:
            c[k] += 1
        res.append((f"{k}{c[k]}" if k in c else k, int(n)))
    return res


def _rules_form(secs, R, fb, duration, verse_bars=None, even=False, full=False):
    """20 Dec pm (MooNxShaDoOW: "3 hooks in a 2:30 window needs shorter hooks too ... make sure everything respects mixer
    settings"): the form built FROM his song rules - exactly his number of hooks (all the same length), every verse
    exactly his length, intro / outro / bridge as he set them - fitted to the song length: too long, the hooks get shorter
    first (down to 4 felt bars), then the intro and outro; bars left over go to bridges, an open verse after the last
    hook, the intro / outro, then longer hooks - never into a verse of the wrong length.
    Returns (sections in felt bars, a note for the report when something had to give)."""
    secs = [tuple(x) for x in secs]
    kind = lambda nm: nm.rstrip("0123456789")
    u = 2 if fb < 2.3 else 1
    total = max(8, int(round(float(duration) / fb)))
    vmax = max(8, int(45.0 / fb) // 4 * 4)
    bmax = max(2, int(20.5 / fb))
    ocap = max(2, int(17.4 / fb) // 2 * 2)
    icap = max(2, int(16.0 / fb) // 2 * 2)
    N = int(R["hooks"]) if R.get("hooks") is not None else sum(1 for nm, _ in secs if kind(nm) == "hook")
    N = max(0, min(4, N))
    V = int(R["verse_bars"]) if R.get("verse_bars") else (int(verse_bars) if verse_bars else None)
    H = next((n for nm, n in secs if kind(nm) == "hook"), 16 if u == 2 else 8)
    H0 = H
    I = 0 if R.get("intro") is False else min(icap, max(2, (next((n for nm, n in secs if kind(nm) == "intro"), 4) or 4) // 2 * 2))
    O = 0 if R.get("outro") is False else min(ocap, max(2, next((n for nm, n in secs if kind(nm) == "outro"), 4) // 2 * 2))
    br_ok = R.get("bridge") is not False
    vs = [V or 8 * u] * max(1, N)                                         # a verse before every hook (no hooks: one verse)
    brs = {}                                                              # bridge before hook j -> bars (no hooks: after verse j)
    tail = []                                                             # open verses after the last hook
    if R.get("bridge") is True:                                           # he asked for a bridge: always one
        brs[max(0, N - 1)] = 2 * u
    note = []

    def used():
        return I + sum(vs) + N * H + O + sum(brs.values()) + sum(tail)
    hmin = 4 if u == 1 else 8
    while used() > total and H - 2 * u >= hmin:                           # too long: shorter hooks first ...
        H -= 2 * u
    while used() > total and I > 2:                                       # ... then a shorter intro and outro
        I -= 2
    while used() > total and O > 2:
        O -= 2
    if V is None:
        while used() > total and max(vs) > 4 * u:                         # (the studio's own verses may shrink too)
            vs[vs.index(max(vs))] -= 4
    if H < H0:
        note.append(f"hooks shortened to {H} bars to fit {int(duration) // 60}:{int(duration) % 60:02d}")
    left = total - used()
    if N == 0 and even:                                                   # 23 Dec (variety 19): no hooks = the verses carry the song, with a
        v_ = V or max(4, min(8 * u, vmax))
        b_ = min(bmax, 4 * u) if br_ok else 0                             # and a four-minute bridge
        want_br = R.get("bridge") is True
        room = max(v_ + (2 * u if want_br else 0), total - I - O)
        out, k = [], 0
        while room >= v_ or not out:
            if want_br and not any(nm == "bridge" for nm, _ in out) and out and room < v_ + 2 * u:
                break
            out.append(("verse", v_))
            room -= v_
            k += 1
            if b_ and k % 2 == 0 and room >= b_ + v_:
                out.append(("bridge", b_))
                room -= b_
        if want_br and not any(nm == "bridge" for nm, _ in out):          # he asked for one: always one, before the last verse
            b1 = max(2, min(bmax, 2 * u))
            out.insert(len(out) - 1 if len(out) > 1 else 1, ("bridge", b1))
            room -= b1
        room = max(0, room)
        if room and not V:                                                # a few bars left over: the last verse takes them ...
            t_ = max(i for i, x in enumerate(out) if x[0] == "verse")
            if room >= 4 and out[t_][1] + room > vmax:
                out.insert(t_ + 1, ("verse", room))
            else:
                out[t_] = ("verse", out[t_][1] + room)
            room = 0
        if room and O:                                                    # ... or, when he set the verses' length, the ending and the start
            k_ = min(room, max(0, ocap - O))
            O, room = O + k_, room - k_
        if room and I:
            k_ = min(room, max(0, icap - I))
            I, room = I + k_, room - k_
        for q, x in enumerate(out):
            if room and x[0] == "bridge" and x[1] < bmax:
                k_ = min(room, bmax - x[1])
                out[q], room = ("bridge", x[1] + k_), room - k_
        out = ([("intro", I)] if I else []) + [x for x in out if x[1] > 0] + ([("outro", O)] if O else [])
        nv, res = 0, []
        for nm, n in out:
            nv += nm == "verse"
            res.append((f"verse{nv}" if nm == "verse" else nm, int(n)))
        got = sum(n for _, n in res) * fb
        return res, "no hooks: steady verses" + (" with short breakdowns" if any(nm == "bridge" for nm, _ in res) else "") \
            + (f"; {int(got) // 60}:{int(got) % 60:02d} long, so every verse keeps your length" if abs(got - float(duration)) > 8 else "")
    if left > 0 and V is None:                                            # the studio's verses: a phrase at a time
        for i in range(len(vs) - 1, -1, -1):
            while left >= 4 and vs[i] + 4 <= vmax:
                vs[i] += 4
                left -= 4
    if left >= 2 and br_ok and N >= 1 and (N - 1) not in brs:             # a bridge into the last hook
        brs[N - 1] = min(left, bmax)
        left -= brs[N - 1]
    while (V or 8 * u) <= left and (N >= 1 or V) and (len(tail) < 2 or not (O or br_ok)):   # open verses after the last hook
        tail.append(V or 8 * u)
        left -= tail[-1]
    if left > 0 and O and O < ocap:
        k = min(left, ocap - O) // 2 * 2 or min(left, ocap - O)
        O += k
        left -= k
    if left > 0 and I and I < icap and (I + vs[0] + min(left, 2)) * fb <= 60.0:
        k = min(left, 2)
        I += k
        left -= k
    if left >= 2 and br_ok and N >= 2 and 0 not in brs:                   # a breakdown after hook 1
        brs[0] = min(left, bmax)
        left -= brs[0]
    for j in list(brs):                                                   # the bridges up to ~20 s each
        k = min(left, bmax - brs[j])
        if k > 0:
            brs[j] += k
            left -= k
    while N and left >= N * 2 * u and H + 2 * u <= max(H0, 8 * u) + (4 * u if (O or br_ok) else 8 * u):   # then longer hooks
        H += 2 * u
        left -= N * 2 * u
    if left > 0 and br_ok and N == 0:                                     # no hooks: a bridge between verses
        brs[0] = brs.get(0, 0) + left
        left = 0
    more = []
    if full and N and left > 0:                                                  # 23 Dec (variety 22): seven minutes with one hook ended in a five-minute outro:
        v_, k = V or 8 * u, 0                                             # what is left is more verses with a break before every second one
        while left >= v_:
            b_ = min(bmax, 4 * u, left - v_) if br_ok and k % 2 == 0 else 0
            more += ([("bridge", b_)] if b_ >= 2 else []) + [("verse", v_)]
            left, k = left - v_ - (b_ if b_ >= 2 else 0), k + 1
        for q, x in enumerate(more):
            if left and x[0] == "bridge":
                k_ = min(left, bmax - x[1])
                more[q], left = ("bridge", x[1] + k_), left - k_
        if O:
            O, left = O + min(left, max(0, ocap - O)), 0                  # (a few bars short rather than an ending that never ends)
    if left > 0 and O:                                                    # the last few bars: the outro
        O += left
        left = 0
    if left > 0 and I and (I + left) * fb <= 24.0:                        # (no outro: a longer intro)
        I += left
        left = 0
    out = [("intro", I)] if I else []
    if N == 0:
        out.append(("verse", vs[0]))
        if 0 in brs:
            out.append(("bridge", brs[0]))
        out += [("verse", v) for v in tail]
    for j in range(N):
        out.append(("verse", vs[min(j, len(vs) - 1)]))
        if j == N - 1 and j in brs:                                       # the bridge into the last hook
            out.append(("bridge", brs[j]))
        out.append(("hook", H))
        if j == 0 and N >= 2 and 0 in brs and N - 1 != 0:                 # the breakdown after hook 1
            out.append(("bridge", brs[0]))
    if N:
        out += [("verse", v) for v in tail] + more
    if O:
        out.append(("outro", O))
    got = sum(n for _, n in out) * fb
    if abs(got - float(duration)) > max(8.0, 0.06 * float(duration)):
        note.append(f"the song is {int(got) // 60}:{int(got) % 60:02d} - your hooks, verses and intro / outro / bridge settings set its length")
    nv = nh = 0                                                           # renumber in order
    res = []
    for nm, n in out:
        if nm == "verse":
            nv += 1
            nm = f"verse{nv}"
        elif nm == "hook":
            nh += 1
            nm = f"hook{nh}"
        res.append((nm, int(n)))
    return res, "; ".join(note)


def _rules_ok(secs, R, fb, duration, verse_bars=None) -> bool:
    """Does a form keep every one of his song rules? (hooks, verse length, intro / outro / bridge, song length)"""
    kind = [nm.rstrip("0123456789") for nm, _ in secs]
    if R.get("hooks") is not None and kind.count("hook") != int(R["hooks"]):
        return False
    vb = R.get("verse_bars") or verse_bars
    if vb and any(n != int(vb) for (nm, n), k in zip(secs, kind) if k == "verse"):
        return False
    if (R.get("intro") is False and kind[:1] == ["intro"]) or (R.get("intro") is True and kind[:1] != ["intro"]):
        return False
    if (R.get("outro") is False and kind[-1:] == ["outro"]) or (R.get("outro") is True and kind[-1:] != ["outro"]):
        return False
    if (R.get("bridge") is False and "bridge" in kind) or (R.get("bridge") is True and "bridge" not in kind):
        return False
    if "length" in R and abs(sum(n for _, n in secs) * fb - float(duration)) > max(8.0, 0.06 * float(duration)):
        return False
    return True


def _apply_rules(secs, R, hk, v8, u):
    """The user's song rules on top of the studio's form (felt bars): hooks 0-4, no intro / outro / bridge."""
    secs = [list(x) for x in secs]
    kind = lambda i: secs[i][0].rstrip("0123456789")
    if R.get("bridge") is False:                              # no bridges: their bars play as verse
        secs = [["verse" if s[0] == "bridge" else s[0], s[1]] for s in secs]
    if R.get("intro") is False and secs and kind(0) == "intro":
        n0 = secs.pop(0)[1]
        if secs and kind(0) == "verse":                       # the song starts on the verse (same length)
            secs[0][1] += n0
    if R.get("outro") is False:
        secs = [s for s in secs if s[0].rstrip("0123456789") != "outro"]
    want = R.get("hooks")
    if want is not None:
        want = max(0, min(4, int(want)))
        hooks = [i for i in range(len(secs)) if kind(i) == "hook"]
        while len(hooks) > want:                              # too many: the last ones become verses
            secs[hooks.pop()][0] = "verse"
        guard = 0
        while len(hooks) < want and guard < 8:                # too few: a verse + hook pair before the outro,
            guard += 1                                        # made of bars taken from the longest verses
            need = hk + v8
            verses = sorted([i for i in range(len(secs)) if kind(i) == "verse"], key=lambda i: -secs[i][1])
            took = 0
            for i in verses:
                while secs[i][1] - 4 >= 8 * u and took < need:
                    secs[i][1] -= 4
                    took += 4
            at = len(secs) - 1 if secs and kind(len(secs) - 1) == "outro" else len(secs)
            vb = max(4, took - hk) if took >= hk + 4 else v8   # whatever couldn't be taken makes the song longer
            secs[at:at] = [["verse", vb], ["hook", hk]] if hooks or at > 0 else [["hook", hk]]
            hooks = [i for i in range(len(secs)) if kind(i) == "hook"]
    out, prev = [], None                                       # renumber; a tiny verse joins its neighbour
    for nm, n in secs:
        k = nm.rstrip("0123456789")
        if out and k == "verse" and prev == "verse" and min(n, out[-1][1]) < 4:
            out[-1][1] += n
            continue
        out.append([k, n])
        prev = k
    nv = nh = 0
    res = []
    for k, n in out:
        if k == "verse":
            nv += 1
            k = f"verse{nv}"
        elif k == "hook":
            nh += 1
            k = f"hook{nh}"
        res.append((k, int(n)))
    return res


def sig_lead(S, D) -> bool:
    """The genre's SIGNATURE lead is playing (the phonk cowbell, the rage supersaw, any g-funk whine / talk box): the
    genre IS that sound, so a remix keeps it going under the singer as quiet answer phrases."""
    ld = S.inst.get("lead")
    return bool(ld) and (ld == D.get("lead_force") or (bool(D.get("lead_sig")) and ld in (D.get("lead_pref") or ())))


def _follow_form(layout, song_bpm, fb, duration):
    """'Follow it closely' (19 Dec): the linked song's own section order, in this beat's felt bars - verses and hooks
    whole phrases (4 bars), intros / breaks / outro 2-bar steps; at most 3 hooks (MooNxShaDoOW 18 Dec) and about the asked
    length (it ends after the hook that fits), then the song's outro or a short one. None when it can't be followed."""
    sbar = 240.0 / float(song_bpm)
    fast = fb < 2.3
    ocap = max(2, int(17.4 / fb) // 2 * 2)
    secs, t, hooks = [], 0, 0
    for i, (k_, nb) in enumerate(layout):
        x = nb * sbar / fb
        n = max(4, int(round(x / 4.0)) * 4) if k_ in ("verse", "hook") else max(2, int(round(x / 2.0)) * 2)
        if k_ == "intro":
            if i:
                k_ = "bridge"
            else:
                n = min(n, max(2, int(30.0 / fb) // 2 * 2))   # a long intro: the first ~30 s of it
        if k_ == "bridge":
            n = min(n, max(2, int(20.5 / fb) // 2 * 2))
        if k_ == "outro":
            break
        if hooks >= 2 and t + n > duration / fb + (4 if fast else 2):
            break
        secs.append((k_, n))
        t += n
        if k_ == "hook":
            hooks += 1
            if hooks >= 3:
                break
    while secs and secs[-1][0] != "hook":
        secs.pop()
    if sum(1 for k_, _ in secs if k_ == "hook") < 2:
        return None
    out_ = next((nb for k_, nb in layout if k_ == "outro"), None)
    secs.append(("outro", min(ocap, max(2, int(round(out_ * sbar / fb / 2.0)) * 2)) if out_ else min(ocap, 4)))
    named, nv, nh = [], 0, 0
    for k_, n in secs:
        if k_ == "verse":
            nv += 1
            k_ = f"verse{nv}"
        elif k_ == "hook":
            nh += 1
            k_ = f"hook{nh}"
        named.append((k_, n))
    return named


# 23 Dec (variety 12, MooNxShaDoOW: "whats that sound that keep playing constantly" / "i hear this sound ... alot in our beats in
# all genres im getting bored of it"): the 808 was held until the next kick, on the chord's root, in 97% of all bars. Each
# beat now gets its own bass line - never the last beats' one - and it always breathes.
BASS_LINES = {"held": "long notes that let go before the next one", "bounce": "short bouncing notes", "call": "a bar of bass, a bar of space",
              "walk": "a line that moves between the chord's notes", "stab": "one long note, then quick ones", "few": "few notes, a lot of room"}
def own_bass(genre, style) -> list:
    """The basses a genre or a style really plays, its first choice first."""
    import styles as STY
    if not style:
        if genre == "g-funk":
            import gfunk as GF_
            return list(GF_.PLAYERS["bass"])
        if genre == "pop" and TUNE_.now() >= 49:
            import rnbpop as RP49_
            return list(RP49_.PLAYERS["bass"])
        w = BASS_CHOICE.get(genre) or {GENRES[genre]["bass"]: 1}
        return sorted(w, key=lambda k: -w[k])
    if style in STY.OLD:
        return own_bass(genre, "")
    A, no = STY.at(style, genre), set(STY.dna(genre, style).get("not_inst") or ())
    if A.get("bass808") or style in DP.ONLY_808:
        return ["808"]
    w = BASS_CHOICE.get(genre, {})
    return [x for x in dict.fromkeys(A.get("bass") or sorted(w, key=lambda k: -w[k])) if x not in no]


BASS_FOR = {"drill": ("held", "call", "walk"), "rage": ("bounce", "stab", "call", "held"), "phonk": ("bounce", "stab", "walk", "call", "held")}
# 23 Dec (variety 13, MooNxShaDoOW: "trap must have 808s ?"): no. The 808 stays the usual low end of the 808 genres, but about a
# third of their beats get another bass; the others rotate too
BASS_CHOICE = {"trap": {"808": 6.5, "moog_bass": 1.5, "reese": 1.2, "fm_bass": 0.8}, "drill": {"808": 7.5, "reese": 1.5, "moog_bass": 1.0},
               "phonk": {"808": 6.5, "reese": 2.3, "moog_bass": 1.2}, "rage": {"808": 6.5, "reese": 2.2, "moog_bass": 1.3},
               "plugg": {"808": 6.5, "moog_bass": 1.5, "fm_bass": 1.5, "bass_guitar": 0.5}, "hip hop": {"808": 3, "bass_guitar": 3, "upright_bass": 2, "moog_bass": 2},
               "r&b": {"808": 2.5, "fm_bass": 2.5, "bass_guitar": 3, "moog_bass": 2}, "g-funk": {"moog_bass": 6, "bass_guitar": 3, "fm_bass": 1},
               "boom bap": {"bass_guitar": 5, "upright_bass": 4, "moog_bass": 1}, "lo-fi": {"upright_bass": 5, "bass_guitar": 4, "moog_bass": 1},
               "pop": {"bass_guitar": 5, "moog_bass": 2.5, "fm_bass": 1.5, "808": 1}}
HEAVY = ("trap", "drill", "phonk", "rage", "plugg")            # their bass follows the kick, whatever plays it


BASS_GROOVES = {   # bass guitar / upright / moog: (place in the bar, strength, interval)
    "funk": ([(0, 0.9, 0), (0.375, 0.6, 0), (0.5, 0.75, 7), (0.875, 0.55, 12)], [(0, 0.9, 0), (0.1875, 0.55, 0), (0.625, 0.75, 0), (0.8125, 0.55, 7)],
             [(0, 0.9, 0), (0.25, 0.5, 12), (0.4375, 0.7, 0), (0.6875, 0.6, 7)], [(0, 0.9, 0), (0.5625, 0.7, 0), (0.75, 0.6, 7)]),
    "laid": ([(0, 0.9, 0), (0.625, 0.65, 0)], [(0, 0.9, 0), (0.4375, 0.6, 0), (0.6875, 0.6, 7)], [(0, 0.9, 0), (0.75, 0.6, 7)],
             [(0, 0.9, 0), (0.3125, 0.5, 0), (0.5, 0.7, 0)])}


def bass_bar(line, kicks, bar_s, in_sec, kind, chord, rng, keep_last=False):
    """One bar of the beat's 808 line: [(start s, length s, interval over the root, strength)]. It starts on kicks (the 808
    and the kick are one hit), always lets go before the next note, and rests at the end of every second bar.
    keep_last: this bar's last note slides into the next bar, so it has to reach it."""
    beat, n, out = bar_s / 4, len(kicks), []
    third, fifth = chord
    odd = in_sec % 2 == 1
    use = list(range(n))
    if line == "call" and odd:
        use = use[:1]
    elif line == "few":
        use = use[:1] if odd or n < 3 else [0, n - 1]
    if keep_last and n - 1 not in use:
        use.append(n - 1)
    for j, i in enumerate(use):
        k = kicks[i]
        room = (kicks[use[j + 1]] if j + 1 < len(use) else bar_s) - k
        last = i == n - 1
        if keep_last and last:
            out.append((k, room, 0, 0.82))
            continue
        d = room - min(0.35 * room, beat * 0.3)                               # it always lets go before the next one
        cap = {"held": 2.0, "bounce": 0.6, "call": 1.0 if odd else 1.4, "walk": 0.9, "stab": 1.6 if i == 0 else 0.35, "few": 1.5}[line] * beat
        if kind == "hook":
            cap *= 1.25                                                       # the hooks carry more weight
        d = min(d, cap)
        if odd and j == len(use) - 1 and kind != "hook":
            d = min(d, 0.55 * beat)                                           # the phrase breathes
        iv = 0
        if line == "walk" and i > 0:
            iv = (fifth, 0, third, fifth, 12)[(i + in_sec) % 5]
        elif line == "stab" and last and odd:
            iv = 12
        out.append((k, max(0.08, d), iv, 0.9 if i == 0 else 0.82))
    return out


DENSITY = {"sparse": {"hook": 3, "verse": 1}, "light": {"hook": 3, "verse": 2}, "medium": {"hook": 4, "verse": 2},
           "full": {"hook": 5, "verse": 3}, "lush": {"hook": 6, "verse": 4}}   # melodic layers (the order matters: replays draw from it)


@_as_it_was
def compose(genre: str, bpm: float = None, key: str = "", seed: int = None, words: str = "", verse_bars: int = None,
            duration: float = 210.0, available=None, felt_bpm: float = None, freedom: int = None, plan: dict = None,
            prefs: dict = None, recent: list = None, alt: int = 0, form_hist: dict = None, follow: dict = None,
            hooks_pick: int = None, variety: int = None, style: str = None, aim: dict = None, oneoff: dict = None, beds: list = None):   # (15 = the punchy master, 06_mastering.py: composes exactly like 14)
    """follow (Beat like a song, 'Follow it closely'): the linked song's chord loop + section layout from
    remix_composer.song_blueprint - {"song_bpm", "minor", "prog", "per", "layout"}; its melody is never part of it.
    plan (Mode 2B, a remix): the SONG's own grid - {"bpm", "key", "sections": [(name, bar0, n_bars)] in real bars,
    "chords": [scale degree per bar], "vocal": [bool per bar], "dur"}. The composer then plays the new genre on the
    song's tempo, chords and structure, and keeps its lead melodies out of the bars where the singer sings."""
    variety = TUNE_.latest() if variety is None else variety
    TUNE_.use(variety)                                                        # the numbers as they were when this beat was made (tuning.py)
    if seed is None and variety >= 22:                                        # its own number, so it can be played again exactly
        seed = random.SystemRandom().randint(1, 2 ** 31 - 1)
    rng = random.Random(seed)
    g = genre_of(genre) or "trap"
    P = GENRES[g]
    D = GD.dna(g)                                                             # the genre's DNA (genre_dna.py)
    style = (style if style is not None else WISHES.get("style") or "") if not plan and variety >= (60 if (follow or {}).get("like") else 21) else ""   # (60: "a house beat like <song>" is a house beat)
    page_, era_ = style, ""
    if style in STY_OLD and STY_OLD[style] == g:                              # version 72: the genre's earlier sound - the genre itself, without what is new in it
        style, era_ = "", style if variety >= 72 else ""
        TUNE_.use(TUNE_.of({"variety": variety, "era": era_}))
    if style:                                                                 # 23 Dec: a style inside the genre - Jersey club, Detroit, jerk ... (styles.py)
        import styles as STY
        D = STY.dna(g, style)
        style = D.get("style") or ""
    import styles as STY
    AT_ = (STY.at(style, g) if variety >= 37 and not plan and not (follow or {}).get("like") else STY.at(style) if style else None) or {}   # what is set for this style and its genre
    if AT_.get("snares"):
        D = dict(D, snare=dict(zip(("bar1", "bar2"), random.Random(f"{seed or 1}:style-snare").choice(AT_["snares"]))))
    if variety >= 37 and AT_.get("ways") and D.get("hats") == "tresillo":     # its hats were set by hand: they move that way, not in drill's own
        D = dict(D, hats="set")
    if variety >= 37:
        D = TUNE_.per_beat(D, seed)                                           # (half a slide every 8 bars was none at all)
    import trap_family as TF_
    fam41_ = TF_.mine(g, variety, plan) and not (follow or {}).get("like")
    if fam41_:                                                                # version 41: a style with two speeds has one of them in this beat (trap_family.py)
        D = TF_.settle(D, style, seed)
    if variety >= 37 and D.get("swing_range") and not TUNE_.changed("dna.swing", style, g):       # how far this one beat swings: one number for a whole genre was one feel (a swing set by hand stays)
        D = dict(D, swing=round(random.Random(f"{seed or 1}:swing").uniform(*D["swing_range"]), 3))
    PF = prefs if prefs is not None else user_prefs(g, page_ if era_ else style)                 # the user's mixer for this genre and style
    asked_dur_, hooks_off_ = duration or 210.0, False
    asked_ = dict(bpm=bpm, key=key, verse_bars=verse_bars)                    # what was ASKED (the replay repeats this, not the result)
    R_ = {} if plan else clean_rules(PF.get("rules") or {})
    if variety >= 47 and not plan and not (follow or {}).get("like"):         # 25 Dec: past five minutes a beat has no hooks (the Mixer says so too)
        import story as ST47_
        if float(duration or 0) > ST47_.HOOKS_UNTIL + .5:
            hooks_off_ = R_.get("hooks") != 0
            R_["hooks"] = 0
    F_ = clean_feel(PF.get("feel"))                                           # his 'Sound & feel' for this genre
    char_, char_not_ = "", ""                                                 # version 49: the producer's character (character.py)
    if F_.get("character") and variety >= 49:
        import character as CHAR_
        char_, char_not_ = CHAR_.of(F_["character"], variety, g, style, plan, follow)
        F_ = CHAR_.feel(char_, F_)
    if variety >= 61 and style == "dance pop" and not plan and not follow and not F_.get("voice") and not F_.get("melody"):   # its hook is a tune of an instrument: it plays on for more of every phrase, and leaves the end of it to the voice
        F_ = dict(F_, voice="less")
    if variety >= 72 and g == "g-funk" and not style and not era_ and not plan and not follow and not F_.get("voice") and not F_.get("melody"):
        import gfunk_play as GP72_
        if GP72_.long_lead((seed or 0) * 10):                                 # five of seven modern records: the lead carries the hook from end to end
            F_ = dict(F_, voice="less")
    long_ = F_.get("voice") == "less" and variety >= 72 and g == "g-funk" and not style and not era_
    moods_ = []
    if variety >= 68 and not plan and not (follow or {}).get("like"):         # a mood is in the music (mood.py); what is set in the Mixer wins
        import mood as MOOD_
        moods_ = MOOD_.of(words, g, style)
        if moods_:
            own_ = MOOD_.set_by_hand(F_, bpm or R_.get("bpm"), key or R_.get("key"), PF.get("inst"))
            F_ = MOOD_.feel(moods_, F_, g, style, (seed or 0) * 10, key or R_.get("key") or "")
            pace_ = tuple(D["bpm"]) if MOOD_.pace(moods_, *D["bpm"], g, style) != tuple(D["bpm"]) else None
            lo_, hi_ = MOOD_.pace(moods_, *D["bpm"], g, style)
            D = dict(D, bpm=(lo_, hi_))
            up_ = MOOD_.height(moods_, g, g == "g-funk" and not style)
            P = dict(P, lead_reg=(P["lead_reg"][0] + up_, P["lead_reg"][1] + up_), chord_reg=(P["chord_reg"][0] + up_ // 2, P["chord_reg"][1] + up_ // 2))
    XL_ = extra_levels(g, F_)                                                 # the extras: vocal chops, scratches, cowbell, groove
    if not bpm and R_.get("bpm"):                                             # his tempo (a number, or a range to pick from)
        b_ = R_["bpm"]
        bpm = (rng.randint(int(min(b_)), int(max(b_))) if isinstance(b_, (list, tuple)) and len(b_) == 2 else float(b_)) or None
    if not key and R_.get("key"):
        key = str(R_["key"])
    if R_.get("verse_bars"):                                                  # his Mixer verse length wins (20 Dec pm: a request's
        verse_bars = int(R_["verse_bars"])                                    # 'hook early' = 8 bars must not undo it)
    # 22 Dec (MooNxShaDoOW: "vocal chops dont help in making it similar it sounds slop"): a beat like a song (follow["like"])
    # leaves out the genre's own add-ons - scratches, chops, groove percussion - unless the song has them
    LK_ = (follow or {}).get("like") if not plan else None
    if LK_ is not None:
        XL_ = {k_: (("normal" if XL_.get(k_, "off") == "off" else XL_[k_]) if k_ in (LK_.get("extras") or ()) else "off") for k_ in XL_}
    import true_styles as TRUE_
    true_ = TRUE_.on(variety, style or g, plan, follow, F_)                   # version 71: jersey club, jersey drill, ny drill, rage
    if true_:
        D = TRUE_.snare(D, style or g, seed)
    S = Song()
    import gfunk as GF_
    S.gf = GF_.on(g, variety, plan, style) and not follow                     # 25 Dec: written the way g-funk is written (gfunk_play.py)
    if S.gf:
        import gfunk_play as GP
    S.prefs = dict(PF, feel=F_) if moods_ else PF
    S.mood_is = moods_
    S.mood_pace = pace_ if moods_ else None
    S.mood_set = own_ if moods_ else []                                       # what somebody set by hand: it wins, the mood works with the rest
    if char_:
        S.character = char_
    S.alt = int(alt or 0)
    S.words = words or ""                                                     # the request (named percussion etc.)
    S.genre, S.seed, S.dna = g, seed, D
    recent_ = [] if plan else (list(recent) if recent is not None else recent_beats(g, 6 if variety >= 13 else 3))
    S.replay = None if plan else dict(genre=g, bpm=asked_["bpm"], key=asked_["key"], seed=seed, words=words, verse_bars=asked_["verse_bars"], duration=duration,
                                      available=sorted(available) if available else None, felt_bpm=felt_bpm, freedom=freedom,
                                      prefs=PF, recent=recent_, follow=follow, hooks_pick=hooks_pick, variety=variety, style=style,
                                      aim=aim, **({"oneoff": oneoff} if oneoff else {}), **({"era": era_} if era_ else {}))   # what re-plays this exact beat
    beds_ = None                                                              # version 52: how the last beats' chords sounded, whatever their genre (chord_ways.py)
    if variety >= 52 and not plan:
        import chord_ways as CW_
        beds_ = S.replay["beds"] = list(beds) if beds is not None else CW_.seen(recent if recent is not None else recent_beats(None, len(CW_.AGO)))
    import genre_ways as GW_                                                  # version 49: ways of their own for drift phonk, detroit, trap, hip hop, r&b, neo soul, deep house, uk drill
    who_ = GW_.who(variety, g, style, plan, follow)
    key49_ = GW_.key_of(seed, recent_) if who_ else ""
    # variety 2 (22 Dec): the roles draw from the genre's whole palette, avoid the last 3 beats' sounds and every part gets
    # its own touch / length. Beats saved before carry no 'variety' -> 1: their re-plays pick exactly as they did.
    RP_ = pocket_ = fig_ = None
    pk_ = ""                                                                  # version 49: which kind of plain pop, "pop disco" ... (rnbpop.KINDS)
    if variety >= 41 and not plan and not (follow or {}).get("like"):         # r&b, pop and their styles: straight or swung, slow or quick (rnbpop.py)
        import rnbpop as RP_
        RP_ = RP_ if RP_.mine(g, style) else None
        if RP_:
            D, AT_, pocket_ = RP_.pocket(dict(D), dict(AT_ or {}), g, style, (seed or 0) * 10 + int(alt or 0), recent_, bpm)
            if RP_.on(g, variety, plan, style, follow):                       # (a new take keeps its kind)
                up_ = [x_ for r_ in (PF.get("inst") or {}).values() if isinstance(r_, dict) for x_, w_ in r_.items() if _wnum(w_) > 1]
                S.pk = RP_.kind((seed or 0) * 10, recent_, bpm or felt_bpm, re.sub(r"(?i)\b(sad|emotional)\b", " ", words or "") if moods_ == ["sweet"] else words, asked_instruments(words or "", set(available or INS.SPECS)) + up_, F_.get("pop_kind") or "", variety)
                if moods_ == ["sweet"] and not bpm:                                    # a light step needs a kind of pop that has one
                    S.pk = next((k_ for i_ in range(1, 9) for k_ in [RP_.kind((seed or 0) * 10 + i_, recent_, bpm or felt_bpm, re.sub(r"(?i)\b(sad|emotional)\b", " ", words or "") if moods_ == ["sweet"] else words, asked_instruments(words or "", set(available or INS.SPECS)) + up_, F_.get("pop_kind") or "", variety)] if RP_.KINDS[k_]["bpm"][1] >= 95), S.pk) if RP_.KINDS[S.pk]["bpm"][1] < 95 else S.pk
                pk_ = "pop " + S.pk
                D, AT_ = RP_.settle(D, AT_, S.pk)
            S.dna = D
    S.bpm = float(bpm) if bpm else TUNE_.between(rng, *D["bpm"])
    for _ in range(8):                                                        # a tempo not used by the genre's last beats
        if bpm or not any(abs(S.bpm - float(x.get("bpm") or 0)) < 5 for x in recent_):   # (MooNxShaDoOW 17 Dec: two trap beats at 133)
            break
        S.bpm = TUNE_.between(rng, *D["bpm"])
    if S.gf and variety >= 48 and not bpm:
        S.bpm = MOOD_.speed(moods_, lambda sd_: GP.tempo(sd_, recent_), (seed or 0) * 10) if moods_ else GP.tempo((seed or 0) * 10, recent_)
    if pk_ and not bpm:
        S.bpm = MOOD_.speed(moods_, lambda sd_: RP_.tempo(S.pk, sd_, recent_), (seed or 0) * 10) if moods_ else RP_.tempo(S.pk, (seed or 0) * 10, recent_)
        if moods_ and S.mood_pace:
            S.mood_pace = tuple(RP_.KINDS[S.pk]["bpm"])                        # (each kind of pop has a speed of its own)
    if P["half"] and S.bpm < 100 and not plan:
        S.bpm *= 2
        if R_.get("bpm") or bpm:                                              # (the report says so: the number asked for is the feel)
            S.bpm_note = f"your tempo {S.bpm / 2:.0f} is played as {S.bpm:.0f} - {g} counts in half-time, so it feels like {S.bpm / 2:.0f}"
    S.remix = bool(plan)
    S.felt = felt_bpm or (S.bpm / 2 if P["half"] else S.bpm)
    pf = max(1, int(round(S.bpm / S.felt)))                                   # real bars per felt bar
    S.bar_s = 240.0 / S.bpm
    tonic, minor = parse_key(key, rng, major_fix=variety >= 9)
    for _ in range(8):                                                        # a key root the genre didn't just use
        near_ = {(NAMES.index(r_) + d_) % 12 for r_ in [(x.get("key") or "").rstrip("m") for x in recent_[:1]] if r_ in NAMES for d_ in (-1, 0, 1)}
        if key or plan or (NAMES[tonic] not in {(x.get("key") or "").rstrip("m") for x in recent_} and tonic not in near_):
            break
        tonic, minor = parse_key(key, rng, major_fix=variety >= 9)
    if plan:   # the song's own key and mode
        scale_name = "minor" if minor else "major"
    elif key:
        opts = [s for s in P["scales"] if (s in ("major", "mixolydian")) != minor] or (["minor"] if minor else ["major"])
        scale_name = rng.choice(opts)
    else:
        scale_name = rng.choice(P["scales"])
        if F_.get("scale") in SCALES:                                         # his scale (the rng draw above stays: replays line up)
            scale_name = F_["scale"]
        minor = scale_name not in ("major", "mixolydian")
    FW_ = follow if (follow and not plan) else {}
    follow_lift_ = bool(FW_.get("layout")) and variety >= 10
    dens_ = None
    if variety >= 11 and not plan:   # 22 Dec (MooNxShaDoOW: "break that rule in each mode its redundant make the team play
        # with each beat"): no fixed 5-in-the-hook / 3-in-a-verse - every beat gets its own arrangement density, from sparse
        # (a riff, drums and bass) to lush; its own dice, so the rest of the beat's draws stay as they were
        rng_dn = random.Random(((seed or 0) * 7919 + 13 + int(alt or 0)) & 0xFFFFFFFF)
        dens_ = rng_dn.choice(tuple(DENSITY.items()))
        if LK_ and LK_.get("density") in DENSITY:                             # a beat like a song: each take tries another one
            dens_ = (LK_["density"], DENSITY[LK_["density"]])
        if dens_[0] not in (AT_.get("dens") or DENSITY):   # a dance chorus with three layers wasn't one
            k_ = random.Random(f"{seed or 1}:style-density").choice(AT_["dens"])
            dens_ = (k_, DENSITY[k_])
        full_ = CHAR_.layers(char_, g, style, seed) if char_ else None
        if full_:
            dens_ = (full_, DENSITY[full_])
        S.density = dens_[0]
    if FW_.get("prog"):   # the song's chords were read in its plain minor / major: played in the same scale
        scale_name = "minor" if minor else "major"
    S.scale_name, S.tonic = scale_name, tonic
    S.key = f"{NAMES[tonic]}{'m' if minor else ''}"
    scale = SCALES[scale_name]
    prog = rng.choice(P["prog"])
    used_p = [x.get("prog") for x in recent_[:2]]
    for _ in range(6):                                                        # and different chords from the last beats
        if list(prog) not in used_p or len(P["prog"]) <= len(used_p):
            break
        prog = rng.choice(P["prog"])
    S.prog = list(prog)
    if D.get("vamp") and rng.random() < 0.7:                                  # rage: a one-chord minor vamp (or i-i-vi-i)
        prog = rng.choice([[0, 0, 0, 0], [0, 0, 5, 0], [0, 0, 6, 0]])
    if FW_.get("prog"):                                                       # follow it closely: the song's own chord loop
        prog = [int(d) % 7 for d in FW_["prog"]]
    S.prog = prog
    S.follow = sorted(k_ for k_ in ("prog", "layout") if FW_.get(k_))
    loop_ = None
    if variety >= 33 and not plan and not FW_.get("prog"):                    # 24 Dec: the genre's own book of chord loops (progressions.py)
        import progressions as PG
        got_ = (lambda pick_: MOOD_.loop(moods_, pick_, scale_name, seed or 0, [(r_.get("design") or {}).get("loop") for r_ in recent_]) if moods_ else pick_(seed or 0))(lambda sd_: PG.pick(g, scale_name, sd_, [(r_.get("design") or {}).get("loop") for r_ in recent_], asked=F_.get("scale") in SCALES or (bool(style) and bool(key) and variety >= 36), **({"few": "key" if key and variety >= 48 else True} if S.gf else {}), **({"style": style} if variety >= 36 else {})))
        if got_:
            loop_, scale_name = got_
            if variety >= 36 and (style or S.gf and variety >= 48) and not key:                           # (a style may live in major where its genre was drawn minor)
                minor = scale_name not in ("major", "mixolydian")
                S.key = f"{NAMES[tonic]}{'m' if minor else ''}"
            S.scale_name, scale = scale_name, SCALES[scale_name]
            prog = PG.degrees(loop_)
            S.prog = prog
    avail = set(available or INS.SPECS)
    # whole words only: 'cowbell' is not a 'bell', 'vocal fragments' in a genre description is not a choir lead
    asked = _asked(re.sub(r"\b(bass guitars?|synth(?:esi[sz]er)? bass|guitar bass)\b", "bass", words or "", flags=re.I) if variety >= 27 else words, avail)   # a "bass guitar" is no guitar
    not_ = set(D.get("not_inst") or ()) - set(asked)                          # off-identity sounds (unless he named them)
    if LK_ is not None:                                                       # ... and voice-like sounds, unless they were named
        not_ |= set(VOICE_LIKE) - set(asked)
    if variety >= 3 and not plan:   # (variety 2 beats - made earlier today - re-play exactly as they were)
        # MooNxShaDoOW 22 Dec: "instruments that sound like metal getting hit and metal plates clashing ... I want melodies":
        # the clangy ones are never the studio's own pick - only when he names them or turns them up in the Mixer
        his_ = {x for r_ in ("chords", "lead", "counter", "pad", "double", "arp") for x, w in ((PF.get("inst") or {}).get(r_) or {}).items()
                if _wnum(w) > 1}
        not_ |= set(NOT_AUTO) - set(asked) - his_
        if variety >= 41:
            not_ -= his_                                                      # (what he turned up in the Mixer plays, whatever the genre thinks of it)
        if DP.on(variety, g, plan):                                           # drill and phonk: no choir unless it is asked for
            not_ |= DP.voices(style, g) - set(asked) - his_
        if variety >= 43 and LK_ is None:                                     # version 43: a choir where a genre needs one (choirs.py), else only when it is asked for
            import choirs as CH_
            S.choir_is, S.choir = CH_.sings(g, style, seed, recent_, (PF.get("inst") or {}).get("pad")) if not set(CH_.VOICES) & (set(asked) | his_) else ("", "")
            if S.choir_is and S.choir_is not in avail:
                S.choir_is = S.choir = ""
            not_ |= set(CH_.VOICES) - set(asked) - his_
    last_i = ((recent_[0].get("inst") or {}) if recent_ else {})                # the genre's last beat: its sounds step aside
    tired_ = {v for k, v in last_i.items() if k in ("chords", "lead", "pad", "double")} - set(asked)
    W_ = PF.get("inst") or {}
    wide_ = variety >= 2 and not plan                                         # (remixes keep their own way)
    if wide_:                                                                 # the genre's last 3 beats' sounds step aside
        tired_ = {v for x_ in recent_[:3] for k, v in ((x_.get("inst") or {}).items()) if k in ("chords", "lead", "counter", "pad", "double")} - set(asked)
        rng_i = random.Random(((seed or 0) * 2654435761 + 97) & 0xFFFFFFFF)    # its own dice: a re-roll keeps the sounds
        # the palette to reach into: the genre's own lists, its DNA's picks and its offered instruments (genre_instruments)
        # - not the emergency fallbacks, so rage stays synths and drill stays dark
        own_all = []
        for l_ in (P.get("chords"), P.get("lead"), P.get("counter"), P.get("pad"), D.get("chords_pref"), D.get("lead_pref"),
                   D.get("double_pref"), D.get("arp_pref")):
            own_all += [x for x in (l_ or []) if x and x not in own_all]
        try:
            import genre_instruments as gi_
            inv_ = {v_: k_ for k_, v_ in gi_.NAMES.items()}
            own_all += [inv_[n_] for n_ in gi_.GENRE_INSTRUMENTS.get(g, []) if n_ in inv_ and inv_[n_] not in own_all]
            if variety >= 13:                                                 # 23 Dec: what the instrument research adds
                import instrument_book as IB_
                own_all += [x for x in IB_.ALSO.get(g, ()) if x not in own_all]
        except Exception:
            pass

    fam_ = {}                                                                 # 23 Dec (variety 13, MooNxShaDoOW: "i don't want that
    if variety >= 13 and not plan:                                            # with other semi mandatory instruments i want variety in
        for i_, x_ in enumerate(recent_[:6]):                                 # each beat"): how lately each sound was in ANY role
            for v_ in set((x_.get("inst") or {}).values()):
                if v_ and v_ not in asked:
                    fam_[v_] = fam_.get(v_, 1.0) * (0.04, 0.12, 0.3, 0.5, 0.7, 0.85)[i_]
        tired_ = set()                                                        # (the weights do it now, not a hard list)

    SET_ = {r_ for r_ in ("lead", "chords", "double", "arp") if TUNE_.changed(f"dna.{r_}_pref", style, g)}   # sounds set by hand (tuning.py) are meant

    import instrument_book as IBOOK_
    import keys as KEYS_

    def pick13(opts, avoid, role, w):
        """Every role draws from the genre's WHOLE palette; a sound used lately is unlikely in any role, so nothing plays in every
        beat - not even the genre's signature (it still comes back more often than the rest)."""
        fits = {"double": lambda x: x in PAD_SOUNDS or x in ("horn", "epiano", "epiano_soft", "dark_keys", "guitar_hollow", "strings_stac", "brass_stac") or x in opts,
                "arp": lambda x: x in opts or (not _held(x) and x not in PAD_SOUNDS and x not in ("brass_stac", "strings_stac", "tubular_bells"))
                }.get(role, lambda x: role_fits(x, role))
        weight = lambda x: _wnum(w.get(x, 1))
        lately_ = fam_
        if variety >= 43 and role == "lead" and style in ("jazzhop", "modern west coast"):   # a piano that only played chords or a short layer may still lead
            lately_ = {}
            for i_, x_ in enumerate(recent_[:6]):
                v_ = (x_.get("inst") or {}).get("lead")
                lately_[v_] = lately_.get(v_, 1.0) * (0.04, 0.12, 0.3, 0.5, 0.7, 0.85)[i_] if v_ not in asked else 1.0
        first_ = opts[:2] if variety >= 43 and role == "lead" and style == "modern west coast" else ()   # a piano or a pluck first
        if variety >= 41:                                                     # a sound set to Always for another part is kept free for it
            avoid = set(avoid or ()) | {x for r_, w2_ in W_.items() if r_ != role and r_ in INST_ROLES for x, wt in w2_.items() if _wnum(wt) >= 100 > weight(x)}
        up_ = [x for x, wt in w.items() if 1 < _wnum(wt) < 100 and x in avail and x not in (avoid or ())] if variety >= 41 and not any(_wnum(wt) >= 100 for wt in w.values()) else []
        if up_:                                                               # 25 Dec: "+ Add" in the Mixer is there to be heard. Beside a genre's own sounds it never was
            out_ = [x for x in up_ if x not in own_all]                       # (0 of 117 beats): about two beats in three now, half of them right after a beat that had it
            rng_u = random.Random(f"{seed or 1}:{alt or 0}:turned-up:{role}")
            if rng_u.random() < (0.67 if out_ else 0.5) * (0.75 if any(fam_.get(x, 1.0) < 0.1 for x in up_) else 1.0):
                return rng_u.choice(out_ or up_)
        if role == "arp" and variety >= 40:                                   # one voice that glides can't be a broken chord
            avoid = set(avoid or ()) | {"gfunk_whistle", "talkbox"}
        if variety >= 43 and role == "pad" and style == "jazz rap":           # strings were its only bed; a soft Hammond is as much jazz
            opts = list(opts) + ["organ_soft"]
        rare_ = {"pipe_organ": .001 if style in ("jersey club", "brazilian phonk", "detroit", "milwaukee") else .03} if variety >= 43 and role in ("pad", "double") else {}   # it was the leftover bed of almost every second dark beat; a guest now
        pool = [x for x in dict.fromkeys(list(opts) + own_all + [x for x, wt in w.items() if _wnum(wt) > 0])
                if x in avail and x not in avoid and (x not in not_ or w.get(x)) and weight(x) > 0 and (fits(x) or weight(x) > 1)
                and not (variety >= 41 and weight(x) <= 1 and x not in asked and KEYS_.unfit(role, x, g, style))
                and not (x in REAL_FOR and REAL_FOR[x] in avail and weight(x) <= 1)]   # (its recorded stand-in is in the list already)
        if not pool:
            return None
        al_ = [x for x in pool if weight(x) >= 100]
        if al_:
            return rng_i.choice(al_)
        import instrument_book as IB_
        here_ = [v for v in (getattr(S, "inst", None) or {}).values() if v]
        ws = [(5.0 if x in first_ else 2.4 if role == "lead" and x == opts[0] else 2.0 if x in opts else 0.9) * weight(x) * lately_.get(x, 1.0) * (rare_.get(x, 1.0) if x not in opts and weight(x) <= 1 else 1.0)
              * (0.5 if x in MODELLED_ACOUSTIC and weight(x) <= 1 else 1.0) * (1.5 if IB_.blends(x, here_) else 1.0) for x in pool]
        if (style and role in ("lead", "chords")) or role in SET_:                              # a style is its sounds too: Detroit is a piano, Chicago is brass and bells
            own_s = set(opts) | {REAL_FOR.get(x) for x in opts}
            ws = [w_ * (9.0 * max(1.0, 0.25 / max(0.04, lately_.get(x, 1.0))) if x in own_s else 1.0) for x, w_ in zip(pool, ws)]
        elif role == "chords" and variety >= 41:                              # the bed is what a genre is known by: its own sounds first, a guest now and then
            ws = [w_ * (2.4 if x in opts else 1.0) for x, w_ in zip(pool, ws)]
        elif role == "lead" and D.get("lead_sig") and variety >= 40:          # 25 Dec, MooNxShaDoOW on a g-funk with a pluck for a lead: "i dont feel Dree or ice cube".
            ws = [w_ * (12.0 * (2.2 if x == opts[0] else 1) / max(0.04, fam_.get(x, 1.0)) ** .7 if x in opts else 1.0) for x, w_ in zip(pool, ws)]   # the genre IS these leads: they take turns with each other, others are guests
        if char_:                                                             # (what he set in the Mixer for this part stays as he set it)
            ws = [w_ * (CHAR_.likes(char_, g, style, x) if weight(x) == 1 else 1.0) for x, w_ in zip(pool, ws)]
        if moods_:
            ws = [w_ * (MOOD_.likes(moods_, x) if weight(x) == 1 else 1.0) for x, w_ in zip(pool, ws)]
        if role == "chords" and variety >= 49:
            import genre_ways as GW_
            ws = [w_ * (GW_.bed(style, variety, g).get(x, 1.0) if weight(x) == 1 else 1.0) for x, w_ in zip(pool, ws)]
        if role == "chords" and beds_ and not style:                          # version 52: the same electric piano in genre after genre is one sound to a listener
            ws = [w_ * (CW_.tired(x, beds_) if weight(x) == 1 and x not in asked else 1.0) for x, w_ in zip(pool, ws)]
        if role == "lead" and variety >= 50:
            import genre_ways as GW_
            ws = [w_ * (GW_.tune(style, variety, x) if weight(x) == 1 and x not in asked else 1.0) for x, w_ in zip(pool, ws)]
        if variety >= 55:
            import genre_ways as GW_
            ws = [w_ * (GW_.part(role, style, min(variety, 70) if (follow or {}).get("like") else variety, g, x) if weight(x) == 1 and x not in asked else 1.0) for x, w_ in zip(pool, ws)]
        return rng_i.choices(pool, weights=ws)[0]

    def pick(opts, avoid=(), role=None):
        w = W_.get(role) or {}
        if variety >= 13 and not plan and opts:
            return pick13(opts, avoid, role, w)
        if wide_ and role in ("chords", "lead", "counter", "pad"):
            core = [x for x in opts if x in avail and x not in avoid and x not in not_
                    and (variety < 3 or role_fits(x, role) or _wnum(w.get(x, 1)) > 1)]   # v3: a choir never sings a fast counter line
            more = [x for x in own_all if x not in core and x in avail and x not in avoid and x not in not_ and role_fits(x, role)]
            more += [x for x, wt in w.items() if _wnum(wt) > 0 and x in avail and x not in avoid and x not in core and x not in more]
            o = [x for x in core + more if _wnum(w.get(x, 1)) > 0]                                      # his 'never'
            if not o:
                return None
            al_ = [x for x in o if _wnum(w.get(x, 1)) >= 100]
            if al_:                                                           # 'always' means always
                return rng_i.choice(al_)
            sig_ = core[0] if core and role == "lead" and core[0] == (opts[0] if opts else None) else None   # (g-funk's whistle)
            last1_ = set(last_i.get(r_) for r_ in ("chords", "lead", "counter", "pad", "double")) - set(asked)
            # the last 3 beats' sounds step aside; the genre's signature lead may come back after one beat; if every
            # sound was used lately, at least never the very last beat's
            fresh = [x for x in o if x not in tired_ or (x == sig_ and x not in last1_)] \
                or [x for x in o if x not in last1_] or [x for x in o if x != last_i.get(role)] or o
            # the genre's signature stays the most likely, its own sounds next, the rest of its palette gets turns (its
            # identity stays: 'trap shouldn't drift toward plugg'); his Mixer weights multiply
            ws = [(4.0 if x == sig_ else 2.0 if x in core else 0.6) * _wnum(w.get(x, 1))
                  * (0.5 if variety >= 4 and x in MODELLED_ACOUSTIC and _wnum(w.get(x, 1)) <= 1 else 1.0)   # v4: recorded first
                  for x in fresh]
            if variety >= 13 and role in ("counter", "pad", "lead"):          # what sits well with the sounds already there
                import instrument_book as IB_
                here_ = [v for v in (getattr(S, "inst", None) or {}).values() if v]
                ws = [w_ * (1.6 if IB_.blends(x, here_) else 1.0) for x, w_ in zip(fresh, ws)]
            return rng_i.choices(fresh, weights=ws)[0]
        o = [x for x in opts if x in avail and x not in avoid and x not in not_]
        o += [x for x, wt in w.items() if _wnum(wt) > 0 and x in avail and x not in avoid and x not in o]   # his additions
        o = [x for x in o if _wnum(w.get(x, 1)) > 0]                                                       # his 'never'
        if not o:
            return None
        fresh = [x for x in o if x not in tired_]
        base = (fresh or o)[:4]
        base += [x for x in (fresh or o)[4:] + o if _wnum(w.get(x, 1)) > 1 and x not in base]           # 'more' / 'always' always in the draw
        ws = [_wnum(w.get(x, 1)) for x in base]
        always = [x for x, v in zip(base, ws) if v >= 100]
        if always:                                                            # 'always' means always
            return rng.choice(always)
        return rng.choices(base, weights=ws)[0] if any(v != 1 for v in ws) else rng.choice(base)

    def ok_(role, x):
        return _wnum((W_.get(role) or {}).get(x, 1)) > 0
    jobs_ = variety >= 27 and bool(asked) and not (plan and plan.get("prefer_words"))   # (a remix's swap has its own way of giving out the parts)
    if jobs_:                                                                 # "trumpet and piano" is a trumpet over a piano, whatever he said first
        asked = sorted(asked, key=lambda a: own_job(a) != "chords")
    busy_ = set(asked) if jobs_ else set()                                    # the genre's own pick never hands them the chords after all
    S.inst = {"chords": (asked[0] if asked and (not jobs_ or own_job(asked[0]) == "chords") else None)
              or pick(D.get("chords_pref") or P["chords"], busy_, role="chords") or pick(P["chords"], busy_, role="chords")}
    NOT_LEAD = ("synth_pad", "supersaw_pad", "choir", "choir_aah", "organ_soft", "strings_pizz", "analog_pad", "glass_pad")   # pads / beds don't carry a melody
    lead_ask = [a for a in asked[1:] if a not in NOT_LEAD]
    if jobs_:                                                                 # the first melody player he named; else a second chord player takes the tune
        lead_ask = [a for a in asked if own_job(a) == "lead"] or [a for a in lead_ask if own_job(a) == "chords"]
    bell_ = GW_.bell(who_, key49_, asked, variety) if who_ else None                   # drift phonk: the cowbell has the tune, in most beats
    S.inst["lead"] = (((lead_ask[0] if lead_ask else asked[0]) if (plan and plan.get("prefer_words") and asked) else None)
                      or (lead_ask[0] if jobs_ and lead_ask and own_job(lead_ask[0]) == "lead" else None)   # 2A: the named instruments
                      or (D.get("lead_force") if (variety < 13 or plan or rng_i.random() < (float(bell_) if bell_ is not None else DP.OFTEN * fam_.get(D.get("lead_force"), 1.0) ** 0.15 if DP.on(variety, g) else (0.85 if fam41_ else 0.55) * fam_.get(D.get("lead_force"), 1.0) ** 0.3)) and D.get("lead_force") in avail and D.get("lead_force") != S.inst["chords"]
                          and ok_("lead", D.get("lead_force")) and not (W_.get("lead") and max(map(_wnum, W_["lead"].values())) >= (1.01 if variety >= 41 else 100)) else None)
                      or (lead_ask[0] if lead_ask else None)
                      or (asked[0] if LK_ and LK_.get("solo") and len(asked) == 1 and asked[0] not in NOT_LEAD else None)   # the song's
                      # ONE known instrument plays the melody too (Still D.R.E.: piano) - never the genre's default lead
                      or pick(D.get("lead_pref") or P["lead"], {S.inst["chords"]} | (TF_.no_lead(W_.get("lead")) if fam41_ else set()), "lead") or pick(P["lead"], {S.inst["chords"]}, "lead") or S.inst["chords"])
    if S.gf and not lead_ask:                                                 # the whistle, the talk box and the mono synth take turns: the genre IS these (a new take keeps them)
        gl_ = lambda sd_: GP.lead(sd_, recent_, avail - not_, {x: _wnum(w) for x, w in (W_.get("lead") or {}).items()})
        S.inst["lead"] = (MOOD_.band(moods_, gl_, (seed or 0) * 10) if moods_ else gl_((seed or 0) * 10)) or S.inst["lead"]
    S.inst["counter"] = pick(P["counter"], {S.inst["chords"], S.inst["lead"]}, "counter")
    if g in ("rage", "phonk") and "dist_lead" in avail and ok_("counter", "dist_lead") \
            and (variety < 13 or plan or rng_i.random() < 0.4 * fam_.get("dist_lead", 1.0) ** 0.5) \
            and not (W_.get("counter") and max(map(_wnum, W_["counter"].values())) >= (1.01 if variety >= 41 else 100)):   # the 'distorted synth' these genres carry
        S.inst["counter"] = "dist_lead"
    S.inst["pad"] = pick(P["pad"], {S.inst["chords"], S.inst["lead"], S.inst["counter"]}, "pad")
    if getattr(S, "choir_is", ""):
        S.inst["pad"] = S.choir_is
    FALL = FALL_ROLES
    for role_ in ("counter", "pad"):                                          # a missing pack never leaves a role empty
        if not S.inst.get(role_):
            S.inst[role_] = pick(FALL[role_], {v for v in S.inst.values() if v}, role_)
    used_ = {v for v in S.inst.values() if v}
    S.inst["double"] = pick(D.get("double_pref") or [], used_, "double") or pick(FALL["double"], used_, "double")        # doubles the chords: width + body
    S.inst["arp"] = pick(D.get("arp_pref") or [], used_ | {S.inst["double"]}, "arp") or pick(FALL["arp"], used_ | {S.inst["double"]}, "arp")   # chord tones, moving
    pool_ = []                                                                # every sound that fits this genre
    for l_ in (D.get("chords_pref"), D.get("lead_pref"), D.get("double_pref"), D.get("arp_pref"), P["chords"], P["lead"], P["counter"], P["pad"]):
        pool_ += [x for x in (l_ or []) if x not in pool_]
    for role_ in ("counter", "pad", "double", "arp"):                         # a role left empty (its sounds used up or
        if not S.inst.get(role_):                                             # off-genre) takes another fitting sound
            used2_ = {v for v in S.inst.values() if v}
            S.inst[role_] = pick(pool_, used2_, role_) or pick(pool_, (), role_) or S.inst.get("chords")
    if not (plan and plan.get("prefer_words")):                               # 19 Dec: EVERY instrument he names plays - the
        rest_ = [a for a in dict.fromkeys(asked) if a not in (S.inst.get("chords"), S.inst.get("lead"))]   # 3rd and 4th
        taken_ = set()                                                        # get the counter / pad / arp / layer parts
        for a in rest_:
            for role_ in (("arp", "counter") if jobs_ and own_job(a) == "arp" else ("pad", "double") if a in NOT_LEAD else ("counter", "arp", "double")):
                if role_ not in taken_:
                    S.inst[role_] = a
                    taken_.add(role_)
                    break
    mel_any_ = sorted(x for x in avail if x not in BASS_SOUNDS and x not in ("reese", "moog_bass", "cowbell808"))
    for role_ in ("chords", "lead", "counter", "pad", "double", "arp"):       # a PC missing sample packs: any installed
        if not S.inst.get(role_):                                             # sound he hasn't banned, never a silent part
            ok_any_ = [x for x in mel_any_ if ok_(role_, x)] or mel_any_
            S.inst[role_] = S.inst.get("chords") or (rng.choice(ok_any_) if ok_any_ else None)
    if LK_:                                                                   # the closest take so far keeps its sounds
        for role_, x_ in (LK_.get("pins") or {}).items():
            if role_ in S.inst and x_ in avail:
                S.inst[role_] = x_
        S.like_aim = dict(LK_.get("aim") or {})                               # the linked song's own balance (aim_at_refs)
    S.featured, S.extras, S.feat_chords = [], [], ""
    if plan and plan.get("prefer_words") and asked:   # 2A swap (MooNxShaDoOW 17 Dec): the named instruments are the STARS - loud,
        named_ = list(dict.fromkeys(asked))          # heard under the singer too - plus 1-3 random extras, quieter but audible
        S.featured = named_
        more_ = [a for a in named_ if a not in (S.inst["chords"], S.inst["lead"])]
        rng_x = random.Random(((seed or 0) * 31 + 7) & 0xFFFFFFFF)
        pool_x = [x for x in pool_ if x in avail and x not in named_ and x not in not_ and x not in (S.inst["chords"], S.inst["lead"])]
        rng_x.shuffle(pool_x)
        extras_ = pool_x[:rng_x.choice((1, 2, 2, 3))]
        roles_ = {}
        origs_ = [o for o in (plan.get("orig_instruments") or []) if o in SWAP_ROLE]
        sound_ = [p_ for p_ in (plan.get("sound_parts") or []) if (p_.get("env"), p_.get("reg")) in SOUND_KIT]
        S.replaced = []   # [(original, its replacement, job)] - for the report
        if sound_:   # the original's parts by how they sound: each gets a sound of the same kind (held/struck, low/mid/high)
            used_x = set(named_) | {S.inst["chords"], S.inst["lead"]}
            mine_ = next((p_ for p_ in sound_ if p_["job"] == "chords"), None) if S.inst["chords"] in named_ else None
            for p_ in sound_:
                what_ = f"{p_['env']} {p_['reg']} {'chords' if p_['job'] == 'chords' else 'part'}"
                job_ = p_["job"]
                if p_ is mine_:   # the song's chords: HIS instrument plays them, whatever order the parts came in
                    S.replaced.append((what_, NAMES_EN.get(S.inst["chords"], S.inst["chords"]), "chords"))
                    continue
                if job_ in ("chords",) or job_ in roles_:
                    job_ = next((j for j in ("double", "pad", "arp", "counter") if j not in roles_), None)
                    if job_ is None:
                        break
                if more_:
                    pick_ = more_.pop(0)
                else:
                    opts_ = [x for x in SOUND_KIT[(p_["env"], p_["reg"])] if x in avail and x not in used_x]
                    pick_ = rng_x.choice(opts_[:3]) if opts_ else None   # one of the closest three: every take its own colour
                if pick_:
                    roles_[job_] = pick_
                    used_x.add(pick_)
                    S.replaced.append((what_, NAMES_EN.get(pick_, pick_), job_))
            for role_ in ("arp", "double", "counter", "pad"):
                if more_ and role_ not in roles_:
                    roles_[role_] = more_.pop(0)
            for role_ in ("counter", "pad", "double", "arp"):
                roles_.setdefault(role_, None)
        elif origs_:   # the original's own line-up: every instrument keeps its job, played by a close relative
            taken_ = {"chords": S.inst["chords"], "lead": S.inst["lead"]}
            used_x = set(named_) | {S.inst["chords"], S.inst["lead"]}
            for o_ in origs_:
                job_ = SWAP_ROLE[o_]
                if job_ in ("chords", "lead"):        # the jobs MooNxShaDoOW's own instruments took over
                    S.replaced.append((o_, NAMES_EN.get(taken_[job_], taken_[job_]), job_))
                    continue
                if job_ in roles_:                    # two originals with the same job: the next free one
                    job_ = next((j for j in ("double", "arp", "counter", "pad") if j not in roles_), None)
                    if job_ is None:
                        break
                pick_ = (more_.pop(0) if more_ else
                         next((x for x in SWAP_CLOSE.get(o_, []) if x in avail and x not in used_x), None))   # the song HAS this sound: no genre veto
                if pick_:
                    roles_[job_] = pick_
                    used_x.add(pick_)
                    S.replaced.append((o_, NAMES_EN.get(pick_, pick_), job_))
            for role_ in ("arp", "double", "counter", "pad"):   # named instruments the original had no job for
                if more_ and role_ not in roles_:
                    roles_[role_] = more_.pop(0)
            for role_ in ("counter", "pad", "double", "arp"):
                roles_.setdefault(role_, None)
        else:        # the ear couldn't listen: 1-3 random extras from the genre's own sounds
            for role_ in ("arp", "double"):
                if more_:
                    roles_[role_] = more_.pop(0)
            for role_ in ("pad", "double", "arp", "counter"):
                if role_ not in roles_:
                    roles_[role_] = more_.pop(0) if more_ else (extras_.pop(0) if extras_ else None)
        S.inst.update(roles_)
        S.extras = [v for k, v in S.inst.items() if k in ("counter", "pad", "double", "arp") and v and v not in named_]
        S.feat_chords = rng_x.choice(("broken", "pulse", "broken", "stabs"))   # a moving part, not one soft strike per bar
    if variety >= 3 and not plan:
        # 22 Dec (MooNxShaDoOW: "use cleaner guitar samples"): the nylon guitar is a maths model - no pick, no wood, dull
        # (nothing above 4 kHz). The studio's own pick becomes the RECORDED acoustic guitar (4 strengths x 4 takes);
        # the model still plays when he names it or turns it up in the Mixer
        his2_ = {x for r_ in INST_ROLES for x, w in ((PF.get("inst") or {}).get(r_) or {}).items() if _wnum(w) > 1}
        for r_ in ("chords", "lead", "counter", "pad", "double", "arp"):
            for model_, real_ in REAL_FOR.items():
                if S.inst.get(r_) == model_ and model_ not in asked and model_ not in his2_ and real_ in avail \
                        and real_ not in S.inst.values():
                    S.inst[r_] = real_
    if S.gf:                                                                  # ... and nothing beside them that shines like they do
        gc_ = lambda sd_: GP.company(dict(S.inst), sd_, recent_, avail - not_, asked, {r_: {x: _wnum(w) for x, w in (W_.get(r_) or {}).items()} for r_ in INST_ROLES})
        S.inst = MOOD_.band(moods_, gc_, (seed or 0) * 10, ("chords", "counter")) if moods_ else gc_((seed or 0) * 10)
    if pk_:
        S.inst = RP_.company(S.inst, S.pk, (seed or 0) * 10, recent_, avail - not_, asked, {r_: {x: _wnum(w) for x, w in (W_.get(r_) or {}).items()} for r_ in INST_ROLES})
    S.design = design_beat(S, rng, recent_) if not plan else design_beat(S, random.Random(seed or 0), [])
    if S.gf:
        GP.own_way(S, (seed or 0) * 10, asked)
    if S.gf and GP.mine(S) and not plan and not (follow or {}).get("like"):
        S.design["voices"] = GP.voices_plan(S, (seed or 0) * 10, avail - not_, [(r_.get("design") or {}).get("voices") for r_ in recent_], asked, {x: _wnum(w_) for x, w_ in (W_.get("counter") or {}).items()})
    if S.gf and GP.mine(S):
        S.design["oct"]["lead"] = 0                                           # its place is written (gfunk.WHISTLE_MID), nothing lifts it again
    if loop_:
        S.design["loop"] = loop_
    if variety >= 29 and not plan and not (follow or {}).get("like"):          # one real record's balance for this beat; kept in the replay, so it stays
        import aims as AIMS                                                   # the same beat when the library grows
        S.own_aim = aim or AIMS.pick(g, (seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}).get("aim") for r_ in recent_],
                                     style if variety >= 41 else "", bool(era_))   # version 41: a style aims at records of its own, not at its parent's
        if S.own_aim:
            S.replay["aim"] = S.own_aim
            S.design["aim"] = {k_: S.own_aim[k_] for k_ in ("song", "style", "modern") if k_ in S.own_aim}
    if variety >= 3 and not plan and _held(S.inst.get("chords")) and S.design.get("chords") in ("stabs", "pulse"):
        # bowed strings, choirs, organs and pads are HELD by the people who play them - chopped into 0.26 s stabs they
        # buzz like a machine (MooNxShaDoOW 22 Dec: the 'constant instrument' in Drill Bm). Held, or rolled like a hand.
        S.design["chords"] = "held" if (seed or 0) % 2 else "broken"
    if pk_:
        RP_.own_way(S, S.pk, (seed or 0) * 10 + int(alt or 0), recent_)
    if wide_:                                                                 # every part's own touch this beat: how it starts
        S.design["shape"] = {p_: {"att": rng_i.choice((0.0, 0.0, 0.003, 0.008, 0.015)),      # (punch .. soft) and how long
                                  "len": round(rng_i.uniform(0.85, 1.15), 3)}                # its notes are held
                             for p_ in ("chords", "lead", "counter", "pad", "double", "arp")}
    if variety >= 12 and not plan:                                            # this beat's own bass line (its own dice)
        rng_b = random.Random(((seed or 0) * 6007 + 29 + int(alt or 0)) & 0xFFFFFFFF)
        used_b = [((r_ or {}).get("design") or {}).get("bass_line") for r_ in (recent_ or [])[:2]]
        pool_b = BASS_FOR.get(g, ("bounce", "call", "walk", "stab", "few", "held"))
        S.design["bass_line"] = rng_b.choice([x for x in pool_b if x not in used_b] or list(pool_b))
        S.design["bass_line_hook"] = rng_b.choice([x for x in pool_b if x not in (S.design["bass_line"], "few")])   # the hooks play another
        gv_ = BASS_GROOVES["funk" if g in ("g-funk", "r&b", "pop") else "laid"]
        S.design["bass_groove"] = rng_b.sample(range(len(gv_)), 2)            # one for the verses, one for the hooks
        S.design["bass_len"] = round(rng_b.uniform(0.13, 0.24), 3)
    if F_.get("tone"):                                                        # his colour for every part
        S.design["tone"] = {p_: {"dark": "dark", "warm": "warm", "bright": "open"}[F_["tone"]] for p_ in S.design.get("tone", {})}
    for p_ in SOUND_PARTS:                                                    # his per-instrument sound (more specific wins)
        if any(F_.get(k_ + "_" + p_) for k_ in ("tone", "touch", "notes")):
            apply_part_sound(S.design, p_, F_.get("tone_" + p_), F_.get("touch_" + p_), F_.get("notes_" + p_))
    ply_ = (LK_ or {}).get("play") or {}
    if ply_:   # 22 Dec (MooNxShaDoOW: "piano not similar" - Still D.R.E. plays short repeated chords, ours held one for 2.5 s):
        # HOW the song's instrument is played - how often, how short, how high, how bright (never which notes)
        if ply_.get("style") in CHORD_STYLES and not (_held(S.inst.get("chords")) and ply_["style"] != "held"):
            S.design["chords"] = ply_["style"]
            if ply_.get("short") and ply_["style"] in ("pulse", "stabs"):
                S.design["short"] = float(ply_["short"])
            if ply_["style"] == "pulse":
                want_n = float(ply_.get("per_bar") or 8) * float(ply_.get("bpm") or S.bpm) / S.bpm
                S.design["pulse_n"] = min((2, 4, 8, 16), key=lambda n_: abs(math.log2(n_ / max(0.5, want_n))))
        if ply_.get("oct") is not None:
            S.design.setdefault("oct", {})["chords"] = int(ply_["oct"])
        if ply_.get("bright"):
            S.design["tone"] = dict(S.design.get("tone") or {}, chords="open", lead="open")
    if LK_ and LK_.get("piano") in avail:                                     # takes try another piano too: the closest wins
        S.inst = {k_: (LK_["piano"] if v_ == "piano" else v_) for k_, v_ in S.inst.items()}
    if F_.get("space"):
        S.design["space"] = {"dry": 0.6, "normal": 1.0, "big": 1.3}[F_["space"]]
    if F_.get("width"):
        S.design["width"] = {"narrow": 0.45, "normal": 1.0, "wide": 1.5}[F_["width"]]
    S.inst["bass"] = P["bass"] if P["bass"] == "808" else (P["bass"] if P["bass"] in avail else ("bass_guitar" if "bass_guitar" in avail else "808"))
    if g == "r&b" and "fm_bass" in avail and "fm_bass" not in not_ and rng.random() < 0.35:   # 90s R&B: the FM 'slap' bass
        S.inst["bass"] = "fm_bass"
    if variety >= 12 and not plan and S.inst["bass"] == "808" and g in ("r&b", "hip hop"):
        # 23 Dec (MooNxShaDoOW: "it dosent fit every genre"): the 808 belongs to trap, drill, phonk, rage and plugg - r&b and
        # hip hop mostly get a played bass
        real_ = [x for x in (("fm_bass", "bass_guitar", "moog_bass") if g == "r&b" else ("bass_guitar", "upright_bass", "moog_bass"))
                 if x in avail and x not in not_]
        rng_k = random.Random(((seed or 0) * 3571 + 41) & 0xFFFFFFFF)
        if real_ and rng_k.random() < 0.7:
            S.inst["bass"] = rng_k.choice(real_)
    if variety >= 13 and not plan:                                            # 23 Dec: no genre is tied to one bass (his words and Mixer win)
        rng_k = random.Random(((seed or 0) * 6121 + 77) & 0xFFFFFFFF)
        opts_b = {k_: v_ for k_, v_ in ({"moog_bass": 5, "bass_guitar": 5 if variety >= 48 else 4} if S.gf else RP_.basses(S.pk) if pk_ else BASS_CHOICE.get(g, {})).items() if (k_ == "808" or k_ in avail) and k_ not in not_}
        said_ = (words or "").lower()
        named_b = next((k_ for t_, k_ in (("808", "808"), ("reese", "reese"), ("moog", "moog_bass"), ("upright bass", "upright_bass"), ("double bass", "upright_bass"),
                                          ("bass guitar", "bass_guitar"), ("fm bass", "fm_bass"), ("synth bass", "moog_bass"))
                         + ((("picked bass", "bass_pick"), ("bass pick", "bass_pick"), ("slap bass", "fm_bass"), ("contrabass", "upright_bass")) if variety >= 27 else ()) if t_ in said_ and (k_ == "808" or k_ in avail)), None)
        if named_b:
            S.inst["bass"] = named_b
        elif opts_b:
            for i_, x_ in enumerate(recent_[:3]):                             # not the last beats' bass again (an 808 may: each is a new one)
                b_ = x_.get("bass")
                if b_ in opts_b and b_ != "808":
                    opts_b[b_] *= (0.15, 0.4, 0.7)[i_]
            if char_:
                opts_b = {k_: v_ * CHAR_.likes(char_, g, style, k_) for k_, v_ in opts_b.items()}
            opts_b = {k_: v_ * GW_.low(style, variety, g).get(k_, 1.0) for k_, v_ in opts_b.items()}
            S.inst["bass"] = rng_k.choices(list(opts_b), weights=list(opts_b.values()))[0]
    wb_ = W_.get("bass") or {}
    if AT_.get("bass808") and not named_b:
        S.inst["bass"] = "808"
    elif AT_.get("bass") and not named_b:             # jazz rap stands on an upright, neo soul on a bass guitar ...
        b_ = [x for x in AT_["bass"] if x == "808" or x in avail]
        S.inst["bass"] = random.Random(f"{seed or 1}:style-bass").choice(b_) if b_ else S.inst["bass"]
    if DP.on(variety, g, plan) and (style in DP.ONLY_808 or variety >= 61 and style == "drift phonk") and not named_b:      # these styles stand on the 808 (the Mixer's choice comes after this line)
        S.inst["bass"] = "808"
    if wb_:                                                                   # his bass: 808 / bass guitar / upright / ...
        own8_ = () if variety < 48 else list(BASS_CHOICE["pop"]) if g == "pop" and not style and not pk_ else own_bass(g, style)   # ("less" of a bass it plays by itself brought it into beats that had another one)
        ob_ = [x for x in dict.fromkeys([S.inst["bass"]] + list(BASS_SOUNDS) + list(wb_))
               if (x == "808" or x in avail) and _wnum(wb_.get(x, 1 if x == S.inst["bass"] else 0)) > (1 if x in own8_ and x != S.inst["bass"] else 0)]
        if ob_:
            al_ = [x for x in ob_ if _wnum(wb_.get(x, 1)) >= 100]
            was_, S.inst["bass"] = S.inst["bass"], rng.choice(al_) if al_ else rng.choices(ob_, weights=[_wnum(wb_.get(x, 1)) for x in ob_])[0]
        else:
            was_ = S.inst["bass"]
        w8_ = _wnum(wb_.get(was_, 1))
        if variety >= 48 and w8_ < 1 and not any(_wnum(w) > 0 for x, w in wb_.items() if x != was_):   # "never" or "less" for the only bass in question changed nothing: another of its own steps in
            rng_h = random.Random(f"{seed or 1}:his-bass")
            others_ = [x for x in dict.fromkeys(list(AT_.get("bass") or ()) + list(BASS_CHOICE.get(g, {}))) if x != was_ and (x == "808" or x in avail) and x not in not_ and _wnum(wb_.get(x, 1)) > 0]
            if others_ and rng_h.random() >= w8_:
                S.inst["bass"] = rng_h.choice(others_)

    if variety >= 13 and LK_ and (LK_.get("pins") or {}).get("bass") and not wb_:   # a retry near the closest take keeps its bass
        S.inst["bass"] = LK_["pins"]["bass"]
    if S.gf and S.inst["bass"] == "moog_bass":                                # ... and this beat's own setting of the synth
        S.design["bass_patch"] = GP.bass_patch((seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}).get("bass_patch") for r_ in recent_])
    if variety >= 13 and not plan and S.inst["bass"] == "808":                         # this beat's own 808, built for it (maker_808.py)
        import maker_808 as M8_
        used8_ = [k_ for k_ in (((r_ or {}).get("design") or {}).get("bass_kind") for r_ in (recent_ or [])[:5]) if k_]
        S.design["bass808"] = M8_.design(g, (seed or 0) * 10 + int(alt or 0), used8_)
        S.design["bass_kind"] = S.design["bass808"]["name"]
        if variety >= 41:
            S.design["bass808"] = M8_.driven(S.design["bass808"], F_.get("drive"))
    if variety >= 21 and not plan:                                            # this beat's own kick, snare and clap (maker_drums.py)
        import maker_drums as MD_
        S.design["style"] = style
        S.design["drumkit"] = MD_.design(g, (seed or 0) * 10 + int(alt or 0), tonic, [(r_.get("design") or {}).get("drumkit") for r_ in recent_], pk_ or style)
        if AT_.get("chords_how"):
            S.design["chords"] = random.Random(f"{seed or 1}:style-chords").choice(AT_["chords_how"])
            if variety >= 71 and style == "afro house":                       # keys play short figures here, a pad lies behind them; long electric piano chords are neo soul's
                S.design["chords"] = "held" if _held(S.inst.get("chords")) else random.Random(f"{seed or 1}:afro-keys").choice(("stabs", "stabs", "stabs", "pulse"))
        if AT_.get("tone") and not F_.get("tone") and random.Random(f"{seed or 1}:style-tone").random() < 0.65:
            S.design["tone"] = dict(S.design.get("tone") or {}, chords=AT_["tone"], lead=AT_["tone"])

    fb = pf * S.bar_s
    natural_ = False
    if plan:
        S.sections = [tuple(x) for x in plan["sections"]]
        S.n_bars = sum(nb for _, _, nb in S.sections)
        duration = float(plan.get("dur") or S.n_bars * S.bar_s)
    else:
        fh_ = form_hist if form_hist is not None else _form_history(g)
        if S.replay is not None:
            S.replay["form_hist"] = fh_
        song_ = variety >= 32 and g == "pop"                                  # 24 Dec: pop is chorus music - one came out as a "three-verse rap song" with two short hooks
        if song_:
            fh2_ = dict(fh_ or _form_history(g))
            fh2_["all1"] = [x_ for x_ in fh2_["all1"]] + ["three-verse", "breakdown"]
        secs = _form(P, fb, duration, verse_bars, rng, g, hist=fh2_ if song_ else fh_, **({"more": CHAR_.FORMS.get(char_, ())} if char_ else {}))
        S.form = getattr(_form, "shape", "classic")
        fsecs_ = _follow_form(FW_["layout"], FW_.get("song_bpm") or S.bpm, fb, duration) if FW_.get("layout") else None
        if fsecs_:                                                            # follow it closely: the song's own layout
            secs, S.form = fsecs_, "song"                                     # (the draw above still ran: replays line up)
        elif "layout" in S.follow:
            S.follow.remove("layout")
        # 2 or 3 hooks, half and half (19 Dec) - its own draw from the seed, so a re-play / Mixer edit gets the same form.
        # 20 Dec (MooNxShaDoOW: "default 2-3 hooks, most are 2"): the studio draws it ONCE per beat (hooks_pick) and every
        # take shares it - the critic kept the 2-hook take of each pair, so 3 hooks almost never survived
        S.two_hooks = False
        cut_ = (hooks_pick == 2) if hooks_pick in (2, 3) else random.Random((seed or 0) * 7 + 4242).random() < 0.5
        if not fsecs_ and R_.get("hooks") is None and sum(1 for nm_, _ in secs if nm_.startswith("hook")) >= 3 and cut_:
            secs = _two_hook_form(secs, fb)
            S.two_hooks = True
            if song_ and verse_bars is None:
                secs = _full_choruses(secs, fb)
        S.rules_note = ""
        if not fsecs_ and any(k_ in R_ for k_ in ("hooks", "verse_bars")):   # his hooks / verse length (the Mixer): the form
            secs, S.rules_note = _rules_form(secs, R_, fb, duration, verse_bars, even=variety >= 19, full=variety >= 22)   # is built from his rules, fitted to the length
            S.rules = R_
        elif not fsecs_ and any(k_ in R_ for k_ in ("length", "intro", "outro", "bridge")):   # his other song rules: the
            u_ = 2 if fb < 2.3 else 1                                         # studio's own form when it keeps them all,
            hk_ = next((n_ for nm_, n_ in secs if nm_.startswith("hook")), 16 if fb < 2.3 else 8)   # else built from them
            s2_ = _apply_rules(secs, R_, hk_, min(8 * u_, max(8, int(45.0 / fb) // 4 * 4)), u_)
            if _rules_ok(s2_, R_, fb, duration):
                secs = s2_
            else:
                secs, S.rules_note = _rules_form(secs, R_, fb, duration, even=variety >= 19, full=variety >= 22)
            S.rules = R_
        if variety >= 22 and not fsecs_ and not R_.get("verse_bars") and not verse_bars:   # a long song: no verse of three minutes
            secs = _break_up(secs, fb, R_.get("bridge") is not False)
        natural_ = variety >= 31 and not fsecs_ and not getattr(S, "rules", None) and not verse_bars   # 24 Dec: around 3:30, not exactly - no verse of 13 bars
        if variety >= 47 and not fsecs_ and not verse_bars and not R_.get("verse_bars"):   # 25 Dec: the Mixer's song length is "around" too
            natural_ = True
        if natural_:
            import story as STORY
            hk_ = [n_ for nm_, n_ in secs if nm_.startswith("hook")]
            if RP_ and len(hk_) == 2 and max(hk_) == 8 and sum(hk_) * fb < .2 * duration:   # two short choruses in a long slow song: the song is about its chorus
                secs = [(nm_, 12 if nm_.startswith("hook") else n_) for nm_, n_ in secs]
            secs = STORY.around(secs, fb, duration, 20 if RP_ else None, R_.get("bridge")) if variety >= 47 else STORY.natural(secs, fb, duration, longest=20 if RP_ else None)
            if S.gf and variety >= 48:
                secs = GP.opens8(S, secs, fb, duration, (seed or 0) * 10)
            if pk_ and not any(R_.get(k_) is not None for k_ in ("hooks", "verse_bars", "intro", "outro", "bridge")):   # (his own form stays his)
                secs, S.design["pop"]["form"] = RP_.form(secs, fb, duration), True
        if variety >= 48 and style and pf == 1 and not fsecs_ and not (follow or {}).get("like"):   # house for a DJ: a form of its own (club_form.py)
            import club_form as CLUB_
            club_ = CLUB_.choose(style, seed, words, duration, verse_bars, dict(clean_rules(PF.get("rules") or {}), club=(PF.get("rules") or {}).get("club")), fb, recent_, fh_)
            if club_:
                secs, S.form, S.two_hooks, S.rules_note, natural_ = club_, "club", False, "", True
        if who_ and not fsecs_:                                               # version 49: no hook (detroit), or the hook first (trap, hip hop)
            own49_ = GW_.form(who_, key49_, seed, words, duration, verse_bars, clean_rules(PF.get("rules") or {}), fb, 2 if cut_ else 3, char_)
            if own49_:
                import story as STORY
                (S.form, secs), S.two_hooks, S.rules_note, natural_ = own49_, False, "", True
        if variety >= 53 and natural_ and S.form != "club" and not (style and pf == 1) and not getattr(S, "rules", None) and not (follow or {}).get("like"):   # verses as long as each other (flow.py)
            import flow as FLOW_
            secs = FLOW_.even(secs, fb, duration, seed)
        if variety >= 64 and not fsecs_ and not (follow or {}).get("like"):   # a length or a verse that was asked for is kept (story.land)
            import story as STORY
            vb_ = R_.get("verse_bars") or verse_bars
            if vb_ or abs(float(asked_dur_) - STORY.USUAL) > .5 or "length" in R_:
                tail_ = STORY.TAIL if natural_ else 0.0
                if variety >= 66 and (abs(float(asked_dur_) - STORY.USUAL) > .5 or "length" in R_):   # (only a length that was asked for wins over the hooks)
                    secs = STORY.fits(secs, fb, float(asked_dur_), tail_, vb_, R_.get("bridge"), R_.get("intro"), True)
                else:
                    secs = STORY.land(secs, fb, float(asked_dur_), vb_, R_.get("bridge"), tail_, R_.get("intro"), variety >= 65)
        if variety >= 68 and natural_ and not fsecs_ and S.form != "club" and not getattr(S, "rules", None) and not (follow or {}).get("like"):   # some records stop with their last hook (course.py)
            import course as COURSE_
            secs = COURSE_.form(secs, g, style or "", (seed or 0) * 10, [(r_.get("design") or {}).get("course") for r_ in recent_], S.gf, fb)
        S.sections, t = [], 0
        for name, n in secs:
            S.sections.append((name, t, n * pf))
            t += n * pf
        S.n_bars = t
        if getattr(S, "rules", None) or S.form == "song":                     # his rules / the song's layout set the bars:
            duration = S.n_bars * S.bar_s                                     # the song is as long as its sections
        if natural_:
            duration = S.n_bars * S.bar_s + STORY.TAIL                        # ... and its last chord rings out
    if S.bar_s / 8 > 0.24 and not (variety >= 41 and not plan and (g in ("boom bap", "hip hop", "lo-fi") or style == "neo soul" or S.gf and variety >= 43)):   # (these ride plain eighths; the extra strokes are a trap hand's)   8th-note hats slower than ~0.24 s stop sounding like trap hats: play 16ths
        S.hat16 = True
    if DP.on(variety, g, plan) and g == "phonk":                              # phonk's hat plays eighths or only between the kicks, however slow the song is
        S.hat16 = False
    hooks = [b for n, b, _ in S.sections if n.startswith("hook")] or [0]
    S.hook1 = int(round(hooks[0] * S.bar_s))
    S.hook2 = int(round(hooks[min(1, len(hooks) - 1)] * S.bar_s))
    S.duration = duration
    S.not_done = []                                                           # version 64: what was asked for and can't be had is said, never dropped in silence
    if variety >= 64 and not plan and not (follow or {}).get("like"):
        if hooks_off_:
            S.not_done.append(ST47_.NO_HOOKS_SAYS)
        n_hk_ = sum(n.startswith("hook") for n, _, _ in S.sections)
        if variety >= 66 and not hooks_off_ and n_hk_ < int(R_.get("hooks") or 0):
            S.not_done.append(ST47_.hooks_say(n_hk_, R_["hooks"], asked_dur_))
        if abs(duration - float(asked_dur_)) > max(10.0, .05 * float(asked_dur_)) and (abs(float(asked_dur_) - ST47_.USUAL) > .5 or "length" in R_):
            S.not_done.append(ST47_.length_says(duration, asked_dur_))

    ext_ = 9 if D.get("chord_ext") == 9 else (7 if (P["seventh"] or D.get("chord_ext") == 7) else 0)
    if variety >= 41 and not plan and style:
        import styles as STY_
        if (STY_.STYLES[style].get("dna") or {}).get("chord_ext") == 0:
            ext_ = 0                                                          # a style that wants plain chords gets them (its genre's sevenths always won)
    ext_ = {"simple": 0, "7ths": 7, "9ths": 9}.get(F_.get("chords"), ext_)
    if variety >= 41 and not plan and not S.gf and ext_ == 9:
        ext_ = 90
    if S.gf and variety >= 48:
        ext_ = GP.colour(S, (seed or 0) * 10, ext_)
    chord_len = P["per"] * pf
    if FW_.get("prog"):   # the song's harmonic rhythm: its bars per chord, at this beat's tempo
        chord_len = max(1, int(round(int(FW_.get("per") or 1) * S.bpm / float(FW_.get("song_bpm") or S.bpm))))
    S.chords = []
    for b in range(S.n_bars):
        if plan:   # the song's own chords, bar by bar
            spec_ = plan.get("chord_spec")
            if spec_:   # any of the 24 triads: the bar gets its own scale, starting on the chord's root
                r_, q_ = spec_[min(b, len(spec_) - 1)]
                base_ = SCALES["major" if q_ == "maj" else "minor"]
                off_ = (int(r_) - tonic) % 12
                S.chords.append((0, [off_ + x for x in base_]))
            else:
                S.chords.append((int(plan["chords"][min(b, len(plan["chords"]) - 1)]) % 7, scale))
            continue
        hs_ = next((b0_ for n_, b0_, nb_ in S.sections if n_.startswith("hook") and b0_ <= b < b0_ + nb_), None)
        pos_ = ((b - hs_) if hs_ is not None else b) // chord_len   # every hook starts the progression from the top: same chords each time
        deg = prog[pos_ % len(prog)]
        sc = SCALES["harmonic"] if (scale_name == "minor" and deg == 4 and pos_ % len(prog) == len(prog) - 1) else scale
        if loop_:                                                             # (written as it is played: a big V pulls home, a small one doesn't)
            sc = SCALES["harmonic"] if PG.raised(loop_, scale_name in ("minor", "harmonic"))[pos_ % len(prog)] else scale
        S.chords.append((deg, sc))
    if S.gf and variety >= 48:
        GP.stay(S, (seed or 0) * 10)
    if who_:                                                                  # version 49: one chord from outside the key / one shape moved along. Everybody reads S.chords
        out49_ = GW_.outside(S, who_, key49_, seed, loop_, scale_name, chord_len, F_)
        if out49_:
            S.design["outside"] = out49_
        if who_ == "deep house":
            S.design["planing"] = GW_.planing(S, who_, key49_, scale_name, F_)

    steps = 16 * pf
    dens = P["mel_density"] * {"sparse": 0.65, "busy": 1.4}.get(F_.get("melody"), 1.0)
    mn = D.get("motif_notes") or {}
    if F_.get("melody") in ("sparse", "busy") and mn:                         # the genre's note counts, scaled the same way
        k_ = 0.65 if F_["melody"] == "sparse" else 1.4
        mn = {r_: (max(2, int(round(lo_ * k_))), max(2, int(round(hi_ * k_)))) for r_, (lo_, hi_) in mn.items()}
    S.hook_motif = make_motif(rng, steps, dens, 0.6 if g == "drill" else 0.4, dense=True, n_notes=rng.randint(*mn["hook"]) if mn else None)
    S.verse_motif = make_motif(rng, steps, dens * 0.55, 0.3, n_notes=rng.randint(*mn["verse"]) if mn else None)
    S.counter_motif = make_motif(rng, steps, 0.25, 0.2)
    if alt:   # the per-beat mixer's 'new melody': everything up to here is the same beat - from here a new take
        rng = random.Random(((seed or 0) * 1009 + int(alt) * 7919) & 0xFFFFFFFF)
        S.hook_motif = make_motif(rng, steps, dens, 0.6 if g == "drill" else 0.4, dense=True, n_notes=rng.randint(*mn["hook"]) if mn else None)
        S.verse_motif = make_motif(rng, steps, dens * 0.55, 0.3, n_notes=rng.randint(*mn["verse"]) if mn else None)
        S.counter_motif = make_motif(rng, steps, 0.25, 0.2)
    tune_ = None
    if variety >= 20 and not plan:                                            # 23 Dec: a TUNE (melodist.py): four lines that belong together,
        import melodist as ML                                                 # the same tune over the chords - was one random bar, copied
        # 24 Dec (MooNxShaDoOW on a pop beat at 124: "dosent sound natural at all almost glitched"): a sixteenth is 0.21 s in trap and 0.12 s in fast pop -
        # its piano ran and stopped, ran and stopped. A fast beat's tune is written in eighths, over twice the bars: the pace people sing at.
        tp_ = pf * (2 if variety >= 34 and S.felt >= TUNE_.get("tune.eighths_from", style, g) and pf == 1 else 1)
        S.tune_bars = tp_
        vw_, va_, vb_ = _voice_window(F_, seed)
        quick_ = bool(who_ and variety >= 61 and GW_.riff(S, who_, F_))       # version 61: a bar of it is a counted bar, with the quick notes between the eighths that real riffs have
        if quick_:
            S.tune_bars = tp_ = 1
        if who_ and GW_.riff(S, who_, F_):                                    # drift phonk's cowbell goes round without rest
            vw_, va_, vb_ = "off", 0.0, 1.0
            S.design["riff"] = True
        va16_ = 0 if vw_ == "off" else int(math.ceil(va_ * 32 - 0.01))        # felt sixteenths in a phrase of two felt bars
        span_ = 16 if vw_ == "off" else max(6, int(vb_ * 32 + 0.01) - va16_)
        nn_ = mn["hook"] if mn else (max(2, int(4 * dens + 2)), max(3, int(7 * dens + 2)))
        if span_ < 12:
            nn_ = (max(2, nn_[0] - 1), max(2, nn_[1] - 2))
        if quick_:
            nn_ = GW_.RIFF_NOTES
        if S.gf and GP.mine(S) and F_.get("melody") != "busy":                # few notes, long ones: a whistle holds, it doesn't chatter
            nn_ = (max(2, min(3, nn_[0])), max(2, nn_[1] - 2))
        if char_ and not F_.get("melody"):
            nn_ = CHAR_.notes(char_, nn_)
        over_ = None
        slots49_ = 0
        if who_ and any(n_.startswith("hook") for n_, _, _ in S.sections):    # version 49: written for the lines this hook has room for
            slots49_ = -(-next(nb_ for n_, _, nb_ in S.sections if n_.startswith("hook")) // (tp_ * (1 if vw_ == "off" else 2)))
        if variety >= 33:                                                     # 24 Dec: the writer hears the chords first - was: the best of 24 tunes, then up to
            b0_ = next((b_ for n_, b_, _ in S.sections if n_.startswith("hook")), S.sections[0][1])   # 29% of its notes moved to fit them
            each0_ = 1 if vw_ == "off" else 2

            def over_(line, o_, d_, n__):
                """-> (it would have to move, it is a note of the chord)"""
                cd_, csc_ = S.chords[min(b0_ + (line * each0_) * tp_ + (va16_ + o_) * tp_ // 16, S.n_bars - 1)]
                cp0_, _ = chord_notes(csc_, tonic, cd_, ext_)
                x_ = (tonic + csc_[n__ % 7]) % 12
                in_ = x_ in cp0_
                rubs_ = not in_ and any((x_ - q) % 12 in (1, 11) for q in cp0_)
                return (d_ >= 3 or o_ % 4 == 0) and (rubs_ or (d_ >= 6 and not in_)), in_
        tune_ = ML.write(style if variety >= 43 and style in ML.WAY else g, (seed or 0) * 10 + int(alt or 0), nn_, span_, minor,
                         [(r_.get("design") or {}).get("tune") for r_ in recent_], **({"own": True} if variety >= 29 else {}), **({"over": over_} if over_ else {}),
                         **({"slots": slots49_} if slots49_ else {}))
        S.tune, S.design["tune"] = tune_, ML.signature(tune_)
        S.hook_motif = [(o_ * tp_, d_ * tp_, n_) for o_, d_, n_ in tune_["parts"][0]]
        lines_ = {"hook": tune_["parts"], "verse": ML.verse(tune_)}
        S.verse_motif = [(o_ * tp_, d_ * tp_, n_) for o_, d_, n_ in lines_["verse"][0]]
        if variety >= 40 and S.inst.get("lead") == "gfunk_whistle" and not S.gf:           # the whine sits high above everything
            P = dict(P, lead_reg=(74, 91))
        if variety >= 41 and S.inst.get("lead") == "cowbell808":               # a low cowbell is warm, a high one clangs
            P = dict(P, lead_reg=DP.BELL_REG)
        P = GW_.height(P, who_, variety, S.inst)
        raw_ = [tonic + scale[n_[2] % 7] + 12 * (n_[2] // 7) for p_ in tune_["parts"] for n_ in p_]
        lo_t, hi_t = P["lead_reg"]                                            # the whole tune in one place: its shape is the tune
        up_ = min(range(-4, 12), key=lambda k_: (sum(not lo_t <= x_ + 12 * k_ <= hi_t for x_ in raw_), abs(sum(raw_) / len(raw_) + 12 * k_ - (lo_t + hi_t) / 2 + 2))) * 12
    if S.gf and GP.mine(S) and tune_ and vw_ != "off":                        # its lead comes in for a reason, and leaves again (a new take keeps the plan)
        S.design["lead_plan"] = GP.lead_plan(S, (seed or 0) * 10, [(r_.get("design") or {}).get("lead_plan") for r_ in recent_], (vw_, va_, vb_), tp_, span_ > 16, **({"more": True} if long_ else {}))
    P = GW_.height(P, who_, variety, S.inst)
    S.notes = {k: [] for k in ("chords", "lead", "counter", "pad", "double", "arp", "bass")}
    S.drums = []
    S.checks = []
    step_s = S.bar_s / 16
    sw_ = D.get("swing", P["swing"])
    sw_ = {"none": 0.0, "light": 0.12, "heavy": 0.24}.get(F_.get("swing"), sw_)
    S.swing = sw_
    swing = lambda st: (sw_ * step_s * 0.5) if st % 2 == 1 else 0.0
    prev_v = None
    slide_bars = {}
    rng_bl = random.Random(((seed or 0) * 4441 + 17) & 0xFFFFFFFF)
    phrase_bars = 4 * pf
    G18 = None
    if variety >= 18 and not plan and not (follow or {}).get("like"):          # this beat's own groove, away from the last beats' (grooves.py)
        import grooves as GV
        sn_ = tuple(int(x) // 3 + 16 * i_ for i_, b_ in enumerate(("bar1", "bar2")) for x in (D.get("snare") or {}).get(b_, [12, 36]))
        fw_ = {"hat_rolls": "off", **F_} if variety >= 41 and g == "hip hop" and not style else F_   # (rolls are a trap hand's; the Mixer's choice wins)
        G18 = GV.write(g, (seed or 0) * 10 + int(alt or 0), sn_, fw_, [(r_.get("design") or {}) for r_ in recent_])
        rolls_ = list(G18["rolls"]) if variety >= 41 and F_.get("hat_rolls") == "on" else []
        if variety >= 24:                                                      # the kick is a sentence of four bars (grooves.sentence)
            G18.update(GV.sentence(g, (seed or 0) * 10 + int(alt or 0), sn_, [(r_.get("design") or {}) for r_ in recent_],
                                   style=style or "", **({"steady": ("fast" if S.felt >= 108 else "slow") + (" calm" if variety >= 35 else "")} if variety >= 34 and g == "pop" else {})))
            if variety >= 34 and S.felt >= 104 and pf == 1:                   # no foot plays two kicks 0.12 s apart: the one before the stronger goes
                for k_ in ("kick", "kick_verse", "kick_turn", "verse_turn"):
                    if G18.get(k_):
                        G18[k_] = tuple(x_ for x_ in G18[k_] if (x_ + 1) % 32 not in G18[k_])
        if AT_:
            G18 = STY.groove(G18, style, (seed or 0) * 10 + int(alt or 0), GV._simpler, AT_, [(r_.get("design") or {}) for r_ in recent_])
        if variety >= 24:
            own_k_ = bool(AT_.get("kick"))
            if own_k_:                                                         # a style's own line: turned by one pickup, the verse a little lighter
                rk_ = random.Random(f"{(seed or 0) * 10 + int(alt or 0)}:own")
                t_ = [x_ for x_ in (30, 31, 27) if x_ not in G18["kick"] and x_ - 1 not in G18["kick"] and x_ + 1 not in G18["kick"] and x_ not in sn_]
                if fam41_ and S.bpm > 165:                                    # version 41: at these speeds a pickup two steps from a kick is one long stumble
                    t_ = [x_ for x_ in t_ if not {(x_ - 2) % 32, (x_ + 2) % 32} & set(G18["kick"])]
                G18["kick_turn"] = tuple(sorted(set(G18["kick"]) | set(t_[:1]))) if t_ else tuple(sorted(set(G18["kick"]) - {max(G18["kick"])}))
            if not (own_k_ and style.startswith("jersey")) and F_.get("drums") != "strict":
                G18["kick_verse"], G18["verse_turn"] = GV.ease(g, random.Random(f"{(seed or 0) * 10 + int(alt or 0)}:ease"), G18, style or "")
            if F_.get("drums") == "strict":
                G18["kick_verse"] = G18["kick"]
                G18.pop("kick_turn", None)
        if DP.on(variety, g, plan, follow):                                    # drill and phonk draw their own kick line (drillphonk.py)
            G18 = DP.kicks(G18, g, style, (seed or 0) * 10 + int(alt or 0), sn_, [(r_.get("design") or {}) for r_ in recent_], F_.get("drums") == "strict")
        if variety >= 21:
            if D.get("hats") != "tresillo" and not (style == "drift phonk" and DP.on(variety, g)):   # (drift phonk's hat only plays between the kicks)
                G18 = GV.few_hats(G18, (seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}) for r_ in recent_], style or "")
            if D.get("hats") == "tresillo":
                G18["drill"] = GV.drill_hats((seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}) for r_ in recent_])
            S.design["snares"] = GV.snares(g, (seed or 0) * 10 + int(alt or 0), [(D.get("snare") or {}).get(b_, [12, 36]) for b_ in ("bar1", "bar2")], F_,
                                           [(r_.get("design") or {}) for r_ in recent_], style, set(G18["kick"]) | set(G18.get("kick_turn") or ()))
        if fam41_:                                                            # version 41: whole hat lines, no fill from the common list, no rolls beside the backbeat
            G18 = TF_.groove(G18, style, g, F_)
            S.design["snares"] = TF_.snares(S.design["snares"], style, g, [(D.get("snare") or {}).get(b_, [12, 36]) for b_ in ("bar1", "bar2")], S.bpm)
        if variety >= 34 and g == "pop":
            G18 = GV.steady_band(G18, (seed or 0) * 10 + int(alt or 0))
            if S.felt >= 104 and (S.design.get("snares") or {}).get("name") == "late":
                S.design["snares"] = {"name": "plain", "adds": {}}
        if RP_:                                                                # its fills; the ghosts get fixed places at the end (RP_.backbeat) instead of new ones every bar
            G18["fill"] = RP_.fill(pk_ or style or g, (seed or 0) * 10 + int(alt or 0), G18["fill"], recent_)
            if pk_:
                G18 = RP_.groove(G18, S.pk, (seed or 0) * 10 + int(alt or 0), F_, recent_, bool(AT_.get("kick")))
                S.design["snares"] = {"name": "plain", "adds": {}}
            if RP_.BACK.get(style or g, {}).get("ghosts") and F_.get("drums") not in ("strict", "wild"):
                S.design["snares"] = RP_.places(style or g, (seed or 0) * 10 + int(alt or 0), recent_)
        G18["rolls"] = G18["rolls"] or rolls_                                  # a style or pop clears them for itself: the Mixer's choice wins
        if D.get("crash_every_phrase") and G18["crash"] in ("hook", "none"):
            G18["crash"] = "half"
        if variety >= 27:                                                      # 24 Dec ("what was that sound?"): one made-up crash on every section of every beat
            rc_ = random.Random(f"{(seed or 0) * 10 + int(alt or 0)}:crash")    # -> recorded cymbals, a different one than last time, and only where a drummer would
            G18["crash"] = rc_.choice(("starts", "starts", "half") if D.get("crash_every_phrase") else ("hook", "hook", "hook", "starts", "none", "none"))
            last_ = [((r_.get("design") or {}).get("groove") or {}).get("crash_sound") for r_ in recent_[-2:]]
            G18["crash_sound"] = rc_.choice([c_ for c_ in CRASHES if c_ not in last_])
        if S.gf:
            G18["keep4"] = True
        if variety >= 41 and not plan:                                        # its ghosts, claps, fills and special moments (drum_ways.py): boom bap, hip hop, lo-fi and their styles
            import drum_ways as DW
            dw_ = DW.pick(g, style, (seed or 0) * 10 + int(alt or 0), F_, [(r_.get("design") or {}).get("drum_ways") for r_ in recent_])
            if dw_:
                S.design["drum_ways"], S.design["snares"], G18["fill"] = dw_, {"name": "ghosts " + " ".join(str(x_ // 3) for x_ in dw_["places"]) if dw_["places"] else "plain", "adds": {}}, dw_["fill"]
        if char_ and not F_.get("drums"):
            G18 = CHAR_.drums(char_, G18)
        if true_:
            G18 = TRUE_.groove(G18, style or g, (seed or 0) * 10 + int(alt or 0), F_, [(r_.get("design") or {}) for r_ in recent_])
        S.design["groove"] = {k_: (list(v_) if isinstance(v_, tuple) else v_) for k_, v_ in G18.items()}
        if RP_:                                                                # its pocket, its bass figure (an 808 follows the kick), the room behind its snare
            fig_ = RP_.figure(pk_ or style, (seed or 0) * 10 + int(alt or 0), [r_ for r_ in recent_ if not pk_ or ((r_.get("design") or {}).get("pop") or {}).get("kind") == S.pk]) if S.inst["bass"] != "808" else None
            S.design["groove"].update({k_: v_ for k_, v_ in (("pocket", pocket_), ("figure", fig_)) if v_})
            S.design["gate"] = RP_.gate(style, (seed or 0) * 10 + int(alt or 0))
    if S.gf and S.inst["bass"] != "808":                                      # this beat's bass figure (an 808 he asked for follows the kick)
        S.design["bass_riff"] = GP.riff((seed or 0) * 10 + int(alt or 0), [(G18 or {}).get("kick_verse"), (G18 or {}).get("kick")], [(r_.get("design") or {}).get("bass_riff") for r_ in recent_],
                                       {chord_notes(sc_, tonic, d_, ext_)[1] % 12 for d_, sc_ in S.chords}, S.inst["bass"])
    if variety >= 41 and G18 and not S.gf and not fig_:                                    # how this beat's bass moves (bass_ways.py): many ways, by genre and style
        import bass_ways as BW
        way_ = BW.pick(g, style, S.inst["bass"], (seed or 0) * 10 + int(alt or 0), [G18.get("kick_verse"), G18.get("kick")], [(r_.get("design") or {}).get("bass_way") for r_ in recent_])
        if way_:
            S.design["bass_way"], S.design["own_bass"] = way_, bool(way_.get("bars"))   # (it turns its own phrase ends)

    hands_ = KEYS_.Hands(S, (seed or 0) * 10 + int(alt or 0), g, style, S.design.get("chords", "held"), ext_) \
        if variety >= 41 and not plan and not S.gf and not (follow or {}).get("like") else None
    for si, (name, b0, nb) in enumerate(S.sections):
        kind = name.rstrip("0123456789")
        n_rep = int(name[len(kind):] or 1)
        n_hooks_ = sum(1 for n__, _, _ in S.sections if n__.startswith("hook"))
        dplan = drum_plan(P["drums"], random.Random((seed or 0) * 31 + (1 if kind == "verse" else 2 if kind == "hook" else 3) * 7 + (n_rep > 1 and kind != "hook") + int(alt or 0) * 104729))   # every hook: the SAME drums (18 Dec)
        dplan["drummer"] = variety >= 17 and not plan and not (follow or {}).get("like")   # drummer.py plays the small drums, not a loop
        if G18:
            dplan["G"], dplan["rolls"] = G18, F_.get("hat_rolls") != "off" and F_.get("drums") != "strict"
            dplan["kick"] = list(G18["kick"] if kind == "hook" else G18["kick_verse"])
            dplan["kick_turn"] = G18.get("kick_turn" if kind == "hook" else "verse_turn")
        if variety >= 21 and not plan:
            dplan["D"], dplan["snares"] = D, (S.design.get("snares") or {}).get("adds")
        if S.design.get("drum_ways"):
            dplan["D"] = dict(D, pickups=None)
        dplan["hat16"] = bool(getattr(S, "hat16", False))
        dplan["hat_role"] = (getattr(S, "design", None) or {}).get("hats", "normal") if not plan else "normal"
        for b in range(b0, b0 + nb):
            t0 = b * S.bar_s
            in_sec = b - b0
            phrase, phrase_pos = divmod(in_sec, phrase_bars)
            n_phr = max(1, nb // phrase_bars)
            deg, sc = S.chords[b]
            pcs, root = chord_notes(sc, tonic, deg, ext_)
            if hands_:
                pcs = hands_.pcs(pcs, root)
            new_chord = (b % chord_len == 0) or (plan is not None and b > 0 and S.chords[b] != S.chords[b - 1])
            # ---- what plays in this bar (the arranger)
            L = {"chords": True, "lead": False, "counter": False, "pad": False, "drums": 2, "bass": True}
            if kind == "intro":
                L.update(lead=True, drums=(1 if in_sec >= nb - pf and nb > pf else 0), bass=False)
            elif kind == "verse":
                L["lead"] = phrase % 2 == 1                                   # answer phrases: room for the voice
                L["counter"] = n_rep >= 2 and phrase >= 1                     # verse 2 evolves: a new layer joins
                if phrase == 0 and phrase_pos < pf:
                    L["drums"] = 2
            elif kind == "hook":
                L.update(lead=True, pad=True, counter=phrase == n_phr - 1 or n_rep == n_hooks_)   # the last hook: a counter-melody lift
            elif kind == "bridge":
                L.update(lead=True, pad=True, drums=1, bass=in_sec >= nb // 2)
            elif kind == "outro":
                L.update(lead=True, drums=(1 if in_sec < nb // 2 else 0), bass=in_sec < nb // 2)
            # the LAYERS (genre_dna "layers"): how many melodic instruments play here - hooks full, verses lighter but
            # never bare (MooNxShaDoOW: never a beat with only 2 instruments), verse 2 one more than verse 1
            lay_ = (dens_[1] if dens_ else None) or D.get("layers") or {"hook": 5, "verse": 3}
            want_ = {"hook": lay_["hook"], "verse": lay_["verse"] - (1 if n_rep == 1 and phrase == 0 and n_phr > 1 else 0) + (1 if n_rep >= 2 and phrase >= 1 else 0),   # (a one-phrase verse: all of them)
                     "intro": 3, "bridge": 3, "outro": 3}[kind]
            if kind == "verse" and not n_hooks_ and getattr(S, "form", "") == "club":   # (a long club form without hooks: its open sections are the drops)
                want_ = lay_["hook"]
            if follow_lift_ and kind == "verse":                              # 22 Dec (variety 10): a beat that follows a
                want_ = max(1 if dens_ else 3, want_ - 1)                     # song's layout - verses one layer lighter so
                                                                              # its hooks lift like a normal beat's (+0.4 dB);
                                                                              # (variety 11: the team's own density, no floor of 3)
            order_ = {"hook": ["chords", "lead", "pad", "double", "counter", "arp"],
                      "verse": ["chords", "double" if g != "drill" else "pad", "arp", "pad" if g != "drill" else "double", "lead", "counter"],
                      "intro": ["lead", "chords", "pad", "double"], "bridge": ["chords", "pad", "lead", "arp"],
                      "outro": ["lead", "chords", "pad", "double"]}[kind]
            if RP_ and kind == "hook":                                         # (synth-pop: the arpeggio is not the last part to be asked)
                order_ = RP_.order(pk_ or style, (seed or 0) * 10 + int(alt or 0), order_)
            if variety >= 55 and not plan and not style and g == "hip hop" and kind == "verse" and "pad" in order_:   # a held bed under every verse is r&b: it comes last
                order_ = [x for x in order_ if x != "pad"] + ["pad"]
            if kind == "verse" and (getattr(S, "two_hooks", False) or getattr(S, "form", "") == "no hook"):
                # 2-hook beats: the long verses keep moving - the layers under the voice rotate every 8 bars
                k_ = (phrase // 2 + n_rep) % (len(order_) - 1)
                order_ = order_[:1] + order_[1:][k_:] + order_[1:][:k_]
            on_ = [x for x in order_ if S.inst.get(x)][:max(1 if dens_ else 2, want_)]
            sig_on_ = bool(plan) and sig_lead(S, D)
            if sig_on_ and kind in ("verse", "bridge", "outro") and "lead" not in on_:
                on_.append("lead")   # 19 Dec: a remix's SIGNATURE lead (the g-funk whistle) IS the genre - it was missing in 16 of 30 sections
            if kind == "verse" and "lead" in on_ and phrase % 2 == 0 and not sig_on_:
                on_.remove("lead")                                            # the lead answers the rapper: odd phrases only
            if variety >= 19 and not plan and n_hooks_ == 0 and kind == "verse" and S.inst.get("lead") and (phrase % 2 == 1 or n_phr == 1) and "lead" not in on_:
                if len(on_) > max(2, want_ - 1):                              # 23 Dec: without a hook the tune lives in the verses - it never
                    on_.pop()                                                 # played at all, not even the instrument he named
                on_.append("lead")
            for x in ("lead", "counter", "pad", "double", "arp"):
                L[x] = x in on_
            if variety >= 41 and not plan and kind == "hook":                 # a part he filled in the Mixer is played, not only named in the report
                for x in ("counter", "double", "arp", "pad"):
                    L[x] = L[x] or _wnum((W_.get(x) or {}).get(S.inst.get(x), 1)) > 1
            under_vox_ = False
            if plan and (plan.get("vocal") or [False])[min(b, len(plan.get("vocal") or [False]) - 1)]:
                # the singer owns these bars - except a SIGNATURE lead (g-funk whistle, phonk cowbell, rage supersaw:
                # the genre IS that sound), which stays as quiet answer phrases in the singer's gaps
                under_vox_ = sig_lead(S, D) \
                    or S.inst.get("lead") in (getattr(S, "featured", None) or ())   # a swap's named instrument answers the singer
                L["lead"] = under_vox_
                L["counter"] = False
            L["chords"] = True                                                # the harmony never stops
            sec_vel = {"intro": 0.52, "verse": 0.55, "hook": 0.66, "bridge": 0.52, "outro": 0.5}[kind]
            if S.gf and kind == "hook":
                sec_vel = 0.57                                                # one part more than the verse, not a louder hand
            if follow_lift_ and kind == "hook":
                sec_vel = 0.70                                                # (and played a touch harder)   # MooNxShaDoOW 18 Dec: the hook jumped ~5 dB - now ~1.5 dB; the lift comes from the layers
            # ---- chords
            if new_chord and L["chords"]:
                v = voice(pcs, prev_v, *P["chord_reg"])
                prev_v = v
                Lc = chord_len * S.bar_s
                if plan:   # held until the song's chord changes (or the retrigger point)
                    run_ = 1
                    while run_ < chord_len and b + run_ < S.n_bars and S.chords[b + run_] == S.chords[b] and (b + run_) % chord_len:
                        run_ += 1
                    Lc = run_ * S.bar_s
                if hands_:                                                    # version 41: keys.py knows the hands
                    v = hands_.chord(b, (b0, nb), kind, v, root, chord_len, sec_vel, (G18 or {}).get("stab"), L["bass"])
                    if L["pad"] and S.inst["pad"]:
                        hands_.pad(b, pcs, root, chord_len, 0.45 if kind == "hook" else 0.35, v, P["chord_reg"][0] - 5, P["chord_reg"][1] - 5)
                    if L.get("double") and S.inst.get("double"):
                        hands_.double(b, kind, pcs, root, chord_len, 0.4 if kind == "hook" else 0.32, P["chord_reg"][0] + 7, P["chord_reg"][1] + 9)
                cst_ = (getattr(S, "design", None) or {}).get("chords", "held") if not plan else (
                    (getattr(S, "feat_chords", "") or "held") if S.inst.get("chords") in (getattr(S, "featured", None) or ()) else "held")
                co_ = (getattr(S, "design", None) or {}).get("oct", {}).get("chords", 0) if not plan else 0
                v = [x + co_ for x in v]
                if hands_:
                    pass
                elif cst_ == "pulse":                                         # 8th pulses
                    pn_ = int((getattr(S, "design", None) or {}).get("pulse_n") or 2)   # hits per bar (a song's own rate: 'like' beats)
                    for k in range(chord_len * pn_):
                        for n_ in v:
                            S.notes["chords"].append((t0 + k * S.bar_s / pn_, n_, S.bar_s / pn_ * 0.95 * S.design.get("short", 1.0), sec_vel * (1.0 if k % 2 == 0 else 0.8)))
                elif cst_ == "stabs":                                         # short stabs: 1, the 'and' of 2, (the 4)
                    for k in range(chord_len):
                        for off_, vv_ in ([(x_ / 16.0, 1.0 - 0.13 * i_) for i_, x_ in enumerate(G18["stab"])] if G18 else ((0.0, 1.0), (0.375, 0.85), (0.75, 0.7))):
                            for n_ in v:
                                S.notes["chords"].append((t0 + (k + off_) * S.bar_s, n_, S.bar_s * 0.16, sec_vel * vv_))
                elif cst_ == "broken":                                        # rolled: low to high, a 16th apart, held
                    for j_, n_ in enumerate(sorted(v)):
                        S.notes["chords"].append((t0 + j_ * S.bar_s / 16, n_, max(0.2, Lc * 0.98 - j_ * S.bar_s / 16), sec_vel * (1.0 - 0.06 * j_)))
                else:
                    for n_ in v:
                        S.notes["chords"].append((t0 + rng.uniform(0, 0.012), n_, Lc * 0.98, sec_vel))
                if not hands_ and L["pad"] and S.inst["pad"]:
                    for n_ in voice(pcs, None, P["chord_reg"][0] - 5, P["chord_reg"][1] - 5):
                        S.notes["pad"].append((t0, n_, Lc * 0.98, 0.45 if kind == "hook" else 0.35))
                if not hands_ and L.get("double") and S.inst.get("double"):   # a second instrument on the chords, an octave up
                    for n_ in voice(pcs, None, P["chord_reg"][0] + 7, P["chord_reg"][1] + 9)[:3]:
                        S.notes["double"].append((t0 + 0.01, n_, Lc * 0.97, 0.4 if kind == "hook" else 0.32))
                if L.get("arp") and S.inst.get("arp"):                    # chord tones moving (up-down), the genre's rate
                    de_ = getattr(S, "design", None) or {}
                    rate_ = float(D.get("arp_rate", 0.25)) * S.bar_s * (de_.get("arp_rate", 1.0) if not plan else 1.0)
                    rate_ = min(max(rate_, S.bar_s / 16), S.bar_s / 2)
                    av_ = sorted(voice(pcs, None, P["chord_reg"][0] + 12, P["chord_reg"][1] + 14))
                    mv_ = de_.get("arp", "up-down") if not plan else "up-down"
                    if mv_ == "up":
                        seq_ = av_
                    elif mv_ == "down":
                        seq_ = av_[::-1]
                    elif mv_ == "pairs":
                        seq_ = [x for i_ in range(len(av_) - 1) for x in (av_[i_], av_[i_ + 1])] or av_
                    elif mv_ == "random":
                        seq_ = [av_[int(random.Random(b * 7 + j_).random() * len(av_))] for j_ in range(8)]
                    else:
                        seq_ = av_ + av_[-2:0:-1] if len(av_) > 2 else av_
                    k_, tt_ = 0, 0.0
                    while tt_ < Lc - 1e-6:
                        S.notes["arp"].append((t0 + tt_, seq_[k_ % len(seq_)], rate_ * 0.9, (0.36 if kind == "hook" else 0.28) * (1.0 if k_ % 2 == 0 else 0.8)))
                        k_, tt_ = k_ + 1, tt_ + rate_
            # ---- the SONG's own melody (Mode 2B remix): the new lead plays the original loop wherever the original plays it
            song_mel_ = plan.get("melody") if plan else None
            sig_lead_ = sig_lead(S, D)
            if song_mel_ and S.inst.get("lead"):
                # a SIGNATURE lead (whistle / cowbell / supersaw) carries the genre: it keeps the song's loop going
                # even where the original drops its melody (verses) - other leads follow the original exactly
                if song_mel_["on"][min(b, len(song_mel_["on"]) - 1)] or (sig_lead_ and kind != "intro"):
                    lb_ = song_mel_["bars"]
                    pos_ = (b % lb_) * 16
                    lo_, hi_ = P["lead_reg"]
                    mid_ = (lo_ + hi_) / 2
                    v_ = {"hook": 0.64, "verse": 0.56, "intro": 0.56, "bridge": 0.54, "outro": 0.5}[kind]
                    if plan.get("vocal") and plan["vocal"][min(b, len(plan["vocal"]) - 1)]:
                        v_ *= 0.75 if sig_lead_ else 0.6                       # under the singer: present, not on top
                    for st_, pc_, du_ in song_mel_["notes"]:
                        if pos_ <= st_ < pos_ + 16:
                            m_ = min((pc_ + 12 * o_ for o_ in range(3, 9)), key=lambda z: abs(z - mid_))
                            S.notes["lead"].append((t0 + (st_ - pos_) * step_s + swing(st_ - pos_), m_,
                                                    max(step_s, du_ * step_s * 0.92), v_ * rng.uniform(0.9, 1.05)))
            # ---- the tune (variety 20): one line per phrase, where the voice leaves room
            if tune_ and in_sec % tp_ == 0:
                fb_ = in_sec // tp_
                own_ = kind in ("intro", "outro", "bridge") and span_ <= 16   # nobody sings here: the lines follow each other
                each_ = 1 if own_ and kind != "bridge" or vw_ == "off" else 2
                if fb_ % each_ == 0:
                    ln_ = (fb_ // each_) % 4
                    if kind == "outro" and in_sec + 2 * tp_ * each_ > nb:
                        ln_ = 3                                               # the last words: home
                    src_ = lines_["verse" if kind == "verse" and n_hooks_ else "hook"][ln_]
                    if kind == "bridge":
                        src_ = lines_["verse"][(ln_ + 2) % 4]
                    vel = {"hook": 0.64, "intro": 0.56, "outro": 0.54, "bridge": 0.5, "verse": 0.55}[kind]
                    off_ = 0 if own_ else va16_
                    for i_, (o_, d_, n__) in enumerate(src_):
                        st = (off_ + o_) * tp_
                        if st >= (nb - in_sec) * 16:
                            break
                        cd, csc = S.chords[min(b + st // 16, S.n_bars - 1)]
                        cp_, _ = chord_notes(csc, tonic, cd, ext_)
                        n_ = tonic + csc[n__ % 7] + 12 * (n__ // 7) + up_
                        long_ = d_ >= 3 or o_ % 4 == 0
                        rub_ = any((n_ - q) % 12 in (1, 11) for q in cp_) and n_ % 12 not in cp_
                        if long_ and (rub_ or (d_ >= 6 and n_ % 12 not in cp_)):   # only what would rub, or a long goodbye off the chord
                            n_ = min((n_ + x_ for x_ in (1, -1, 2, -2, 3, -3) if (n_ + x_) % 12 in cp_), key=lambda z: abs(z - n_), default=n_)
                        t_n, len_n = t0 + st * step_s + swing(st % 16), max(step_s, d_ * tp_ * step_s * 0.96)
                        if L["lead"]:
                            ac_ = 1.06 if i_ == 0 or n__ == max(x_[2] for x_ in src_) else 0.96   # the first word and the high point are said, the rest follows
                            S.notes["lead"].append((t_n, n_, len_n, vel * ac_ * rng.uniform(0.95, 1.03)))
                        if L["counter"] and S.inst["counter"] and (d_ >= 2 or not L["lead"]):   # the second voice: a third under it
                            lo_c, hi_c = P["chord_reg"][0] + 7, P["chord_reg"][1] + 7
                            h_ = tonic + csc[(n__ - 2) % 7] + 12 * ((n__ - 2) // 7) + up_
                            if h_ % 12 not in cp_:
                                h_ = min((h_ + x_ for x_ in (-1, 1, -2, 2) if (h_ + x_) % 12 in cp_), key=lambda z: abs(z - h_), default=h_)
                            while h_ > hi_c:
                                h_ -= 12
                            while h_ < lo_c:
                                h_ += 12
                            S.notes["counter"].append((t_n, h_, len_n, 0.42))
            # ---- melody (one motif per felt bar)
            if b % pf == 0 and not song_mel_ and not tune_:
                motif, vel = None, 0.7
                if kind == "hook" or kind == "intro" or (kind == "outro" and in_sec < nb - pf):
                    motif, vel = S.hook_motif, (0.64 if kind == "hook" else 0.56)
                elif kind == "verse" and L["lead"]:
                    motif, vel = S.verse_motif, 0.55
                elif kind == "bridge":
                    motif, vel = S.verse_motif, 0.5
                if not L["lead"]:
                    motif = None                                              # the layer plan (or the singer) says no lead here
                if motif and under_vox_:   # answer phrases only: the second half of the motif window, softer
                    half_ = pf * 8
                    motif = [m_ for m_ in motif if m_[0] >= half_] or motif[-2:]
                    vel *= 0.78 if sig_lead_ else 0.6   # a signature lead stays audible in the gaps (the vocal ducks it anyway)
                if motif:
                    var = (in_sec // pf) % 4
                    octv = 0   # every hook plays the SAME melody (MooNxShaDoOW 18 Dec: hook 2 an octave up sounded like the 2nd half of hook 1)
                    for i_, (st, du, rd) in enumerate(motif):
                        if var == 3 and i_ == len(motif) - 1:
                            rd = 0
                        cd, csc = S.chords[min(b + st // 16, S.n_bars - 1)]
                        n_ = degree_to_midi(csc, tonic, cd, rd, P["lead_reg"]) + octv
                        if st % 4 == 0:
                            cp_, _ = chord_notes(csc, tonic, cd, ext_)
                            if any((n_ - q) % 12 in (1, 11, 6) for q in cp_):
                                n_ = min((n_ + d_ for d_ in range(-4, 5) if (n_ + d_) % 12 in cp_), key=lambda z: abs(z - n_), default=n_)
                        S.notes["lead"].append((t0 + st * step_s + swing(st), n_, max(step_s, du * step_s * 0.92), vel * rng.uniform(0.9, 1.05)))
                if L["counter"] and S.inst["counter"]:
                    for st, du, rd in S.counter_motif:
                        cd, csc = S.chords[min(b + st // 16, S.n_bars - 1)]
                        n_ = degree_to_midi(csc, tonic, cd, rd + 2, (P["chord_reg"][0] + 7, P["chord_reg"][1] + 7))
                        S.notes["counter"].append((t0 + st * step_s, n_, du * step_s * 0.95, 0.42))
            # ---- drums (the section's loop)
            if L["drums"]:
                bar_h_ = drum_bar(P["drums"], (random.Random(((seed or 0) * 131 + in_sec) & 0xFFFFFFFF) if kind == "hook" else rng), dplan, in_sec, phrase_pos, phrase_bars, ("hook1" if kind == "hook" else f"{kind}{n_rep}"), L["drums"], genre=g, extras=XL_)
                rh_ = random.Random(((seed or 0) * 7349 + ((100000 + in_sec) if kind == "hook" else b) * 31 + 5) & 0xFFFFFFFF) if wide_ else None   # (own dice; every hook the same)
                if S.design.get("drum_ways"):                                 # one or two places, the same all through the beat
                    if L["drums"] == 2:
                        full_ = {s_ for p_, s_, _ in bar_h_ if p_ in ("snare", "clap")}
                        gh_ = [x_ for x_ in S.design["drum_ways"]["ghosts"].get(in_sec % 4, ()) if all(abs(x_[0] - t_) > 2 for t_ in full_)]
                        bar_h_ += [("snare", s_, v_) for s_, v_ in gh_]
                        S.ghosts = getattr(S, "ghosts", 0) + len(gh_)
                elif rh_ is not None and g in GHOST_GENRES and not RP_ and L["drums"] == 2 and F_.get("drums") != "strict" and rh_.random() < 0.55:
                    # 22 Dec (composer quality): a drummer's ghost notes - a very soft snare on a 16th just before a
                    # backbeat or at the end of the bar (boom bap, hip hop, lo-fi, g-funk, r&b)
                    taken_ = {s_ for p_, s_, _ in bar_h_ if p_ in ("snare", "clap")}
                    for gs_ in rh_.sample(GHOST_STEPS, rh_.choice((1, 1, 2))):
                        if all(abs(gs_ - t_) > 2 for t_ in taken_):
                            bar_h_.append(("snare", gs_, rh_.uniform(0.16, 0.26)))
                            S.ghosts = getattr(S, "ghosts", 0) + 1
                for part, s48, vv in bar_h_:
                    tt = t0 + s48 * S.bar_s / 48 + ((sw_ * step_s * 0.5) if s48 % 6 == 3 else 0.0)
                    if rh_ is not None and part in ("hat", "ohat", "rim", "perc"):   # a player's hands: hats a hair early / late
                        tt += rh_.uniform(-0.004, 0.004)
                    S.drums.append((tt, part, vv * rng.uniform(0.93, 1.0)))
                if G18:
                    cr_ = G18["crash"]
                    if cr_ != "none" and phrase_pos == 0 and L["drums"] == 2 and (in_sec == 0 and kind == "hook" or kind in ("hook", "verse") and
                                                                                  (cr_ == "phrases" or cr_ == "half" and phrase % 2 == 0 or cr_ == "starts" and in_sec == 0)):
                        if G18.get("crash_sound"):                              # variety 27: soft under the melody, softer still at a verse
                            S.drums.append((t0, "crash", (0.38 if g in SMOOTH_GENRES else 0.55) if in_sec == 0 and kind == "hook" else 0.32))
                        else:
                            S.drums.append((t0, "crash", (0.4 if g in SMOOTH_GENRES else 0.7) if in_sec == 0 and kind == "hook" else 0.45))
                elif in_sec == 0 and kind == "hook":
                    S.drums.append((t0, "crash", 0.45 if g in SMOOTH_GENRES else 0.8))   # smooth genres: a soft crash
                elif D.get("crash_every_phrase") and phrase_pos == 0 and kind in ("hook", "verse") and L["drums"] == 2:
                    S.drums.append((t0, "crash", 0.55))                            # the crash marks each 4-bar section
            # ---- bass: 808 follows the kick; bass guitar grooves on the beat
            if L["bass"] and new_chord or (L["bass"] and b % pf == 0):
                pass
            if L["bass"]:
                base = root + (24 if S.inst["bass"] == "808" else 36)
                while base > (35 if S.inst["bass"] == "808" else 47):
                    base -= 12
                if (S.design.get("bass_way") or {}).get("bars"):
                    S.notes["bass"] += BW.play(S, b, in_sec, nb, kind, swing, ext_, {"none": 0, "few": 1, "many": 3}.get(F_.get("slides"), (D.get("bass") or {}).get("slides_per_8_bars") or 0))
                elif S.inst["bass"] == "808" or (variety >= 13 and not plan and g in HEAVY):
                    BD = D.get("bass") or {}
                    kicks = [s48 / 48 * S.bar_s for part, s48, _ in drum_bar(P["drums"], random.Random(0), dplan, in_sec, 1, phrase_bars, kind, 2, genre=g)
                             if part == "kick"] if L["drums"] == 2 else [0.0]
                    kicks = sorted(set(kicks)) or [0.0]
                    if BD.get("mode") == "808_line" and L["drums"] == 2:    # drill: the 808 is a sparse LINE, not every kick
                        extra = rng.choice([0.4375, 0.5625, 0.6875, 0.8125]) * S.bar_s
                        if all(abs(extra - k_) > S.bar_s / 8 for k_ in kicks):
                            kicks = sorted(kicks + [extra])
                    # slides: about BD["slides_per_8_bars"] per 8 real bars, on the LAST note of the chosen bars, into the
                    # root / fifth / octave of the next bar (genre DNA: "slides lead into important notes, never every note")
                    blk = b // 8
                    if blk not in slide_bars:
                        nsl = {"none": 0, "few": 1, "many": 3}.get(F_.get("slides"), int(BD.get("slides_per_8_bars", 0)) + (1 if variety >= 32 and g == "drill" and not style else 0))   # (24 Dec: the sliding 808 leads a drill beat, like its UK and NY styles)
                        cands_ = [3, 7, 5, 1, 6, 2] if nsl else []
                        slide_bars[blk] = {blk * 8 + c for c in rng.sample(cands_[:4], min(nsl, 4))} if nsl else set()
                    short = BD.get("verse_short", 1.0) if kind == "verse" else 1.0
                    line_ = (S.design or {}).get("bass_line_hook" if kind == "hook" else "bass_line") if variety >= 12 and not plan else None
                    if line_ and L["drums"] == 2:
                        tri_ = [(p_ - root) % 12 for p_ in pcs[:3]] + [0, 0]
                        for k, dur_, iv_, vv_ in bass_bar(line_, kicks, S.bar_s, in_sec, kind, (tri_[1], tri_[2]), rng_bl, b in slide_bars[blk]):
                            sl = None
                            if b in slide_bars[blk] and k == kicks[-1]:
                                nd, nsc = S.chords[min(b + 1, S.n_bars - 1)]
                                sl = chord_notes(nsc, tonic, nd, False)[1] + 24
                                while sl > 35:
                                    sl -= 12
                                sl += rng_bl.choice(BD.get("slide_to") or [12])
                                if sl == base:
                                    sl = base + 12
                            top_ = 40 if S.inst["bass"] == "808" else 52
                            m_ = base + iv_ if base + iv_ <= top_ or iv_ == 12 else base + iv_ - 12
                            if S.inst["bass"] != "808" and sl is not None:
                                sl += 12                                      # (played an octave above the 808's place)
                            S.notes["bass"].append((t0 + k, m_, dur_, vv_, sl))
                        kicks = []
                    for i_, k in enumerate(kicks):
                        end = kicks[i_ + 1] if i_ + 1 < len(kicks) else S.bar_s
                        sl = None
                        if i_ == len(kicks) - 1 and b in slide_bars[blk]:
                            nd, nsc = S.chords[min(b + 1, S.n_bars - 1)]
                            nr = chord_notes(nsc, tonic, nd, False)[1] + 24
                            while nr > 35:
                                nr -= 12
                            to = rng.choice(BD.get("slide_to") or [12])
                            sl = nr + (to if to in (7, 12) else 0) if nr != base or to else base + 12
                            if sl == base:
                                sl = base + 12
                        dur_ = max(0.08, (end - k) * (short if sl is None else 1.0))
                        S.notes["bass"].append((t0 + k, base, dur_, 0.9 if i_ == 0 else 0.82, sl))
                elif S.design.get("bass_riff"):                               # one figure of two bars, the same all through the beat
                    for st, ln_, m_, vv in GP.bass_bar(S.design["bass_riff"], in_sec, kind == "hook", sc, deg, root):
                        S.notes["bass"].append((t0 + st * step_s + swing(st), m_, ln_ * step_s, vv, None))
                elif fig_:                                                    # the style's own figure (rnbpop.py)
                    for st, m_, ln_, vv in RP_.bass_bar(pk_ or style, fig_, (seed or 0) * 10 + int(alt or 0), in_sec, kind == "hook", root):
                        S.notes["bass"].append((t0 + st * step_s + swing(st), m_, ln_ * step_s, vv, None))
                elif new_chord:
                    pat = [(0, 0.9, 0), (0.375, 0.6, 0), (0.5, 0.75, 7), (0.875, 0.55, 12)] if g in ("g-funk", "r&b", "pop") else [(0, 0.9, 0), (0.625, 0.65, 0)]
                    len_ = 0.24
                    if variety >= 12 and not plan and S.design.get("bass_groove"):
                        gv_ = BASS_GROOVES["funk" if g in ("g-funk", "r&b", "pop") else "laid"]
                        pat = gv_[S.design["bass_groove"][1 if kind == "hook" else 0]]
                        len_ = S.design["bass_len"]
                    for k in range(chord_len):
                        for frac, vv, iv in pat:
                            S.notes["bass"].append((t0 + (k + frac) * S.bar_s + swing(int(frac * 16)), base + iv, S.bar_s * len_, vv, None))
    if S.gf and S.design.get("lead_plan"):
        GP.perform(S, S.design["lead_plan"], (seed or 0) * 10 + int(alt or 0), tune_, scale, up_, (vw_, va_, vb_), va16_, tp_, ext_)
    if (D.get("beat_skips") and F_.get("skips") != "off") or F_.get("skips") == "on":   # 'beat skips': drums + 808 out for half a bar
        beat_ = S.bar_s / 4
        for name, b0, nb in S.sections:
            if not name.startswith(("hook", "verse")) or name == "verse1" and nb < 2 * phrase_bars:
                continue
            for ph in range(nb // phrase_bars):
                if rng.random() < 0.5:
                    t_ = (b0 + ph * phrase_bars + 1) * S.bar_s + 2 * beat_
                    S.drums = [d for d in S.drums if not (t_ <= d[0] < t_ + 2 * beat_)]
                    S.notes["bass"] = [x for x in S.notes["bass"] if not (t_ <= x[0] < t_ + 2 * beat_)]
                    S.skips = getattr(S, "skips", 0) + 1
    # the last 2 beats before every hook: drums + 808 drop out, the hook hits on beat 1
    # (smooth genres - r&b / lo-fi - keep the groove going into the hook: MooNxShaDoOW 17 Dec 'the hook dropped in loud')
    smooth_ = (g in SMOOTH_GENRES or F_.get("hook_drop") == "off") and F_.get("hook_drop") != "on"
    for name, b0, _ in S.sections:
        if name.startswith("hook") and b0 > 0:
            gap0, gap1 = b0 * S.bar_s - (S.bar_s / 4 if smooth_ else S.bar_s / 2), b0 * S.bar_s
            if smooth_:
                continue   # no drop at all: at 70-80 BPM even one beat of silence felt like a hole before a slam
            S.drums = [d for d in S.drums if not (gap0 <= d[0] < gap1)]
            S.notes["bass"] = [(t_, m_, (gap0 - t_) if t_ < gap0 < t_ + d_ else d_, v_, None if t_ < gap0 < t_ + d_ else sl_)
                               for t_, m_, d_, v_, sl_ in S.notes["bass"] if not (gap0 <= t_ < gap1)]
    if freedom is None:
        freedom = 2 if any(w in (words or "").lower() for w in FREE_WORDS) else {"strict": 0, "wild": 2}.get(F_.get("drums"), 1)
        if getattr(S, "two_hooks", False) and F_.get("drums") != "strict" and not pk_:
            freedom = 2   # 2 hooks: more switch-ups in the drums, so the long verses never sit still
    S.freedom = freedom
    S.moves = (DW.moves if S.design.get("drum_ways") else drum_moves)(S, random.Random((seed or 0) + 77 + int(alt or 0) * 7), freedom)
    dust_ = TUNE_.get("mix.dust", style, g)
    S.texture = float(P.get("texture") or 0.0) if dust_ < 0 else float(dust_)    # 1.0 lo-fi (vinyl + tape, dusty top); 0.55 boom bap (vinyl, lighter)
    if variety >= 41 and dust_ < 0 and not plan and (style or g) in DUSTY:      # some of these records hiss, some don't
        how_ = DUSTY[style or g]
        S.texture = how_[1] if random.Random(f"{seed}:dust").random() < how_[0] else 0.0
        if char_ == "oldschool":                                              # (every one of them, not some)
            S.texture = how_[1]
    S.texture = {"off": 0.0, "light": 0.55, "heavy": 1.0}.get(F_.get("vinyl"), S.texture)
    S.feel = F_
    S.extras = XL_
    CARRY_ = STORY_ = None
    if hands_:
        KEYS_.holes(S, (seed or 0) * 10 + int(alt or 0))
    keep_ = asked
    if variety >= 41 and not plan:                                            # 25 Dec: a sound turned up in the Mixer is as wanted as a named one
        keep_ = list(asked) + [S.inst[p_] for p_ in ("chords", "lead", "counter", "pad", "double", "arp") if S.inst.get(p_) and S.inst[p_] not in asked
                               and _wnum((W_.get(p_) or {}).get(S.inst[p_], 1)) > 1]
    if variety >= 27 and not plan and keep_:
        named_play(S, keep_)
    if variety >= 12 and not plan:
        if S.gf:
            GP.band(S, (seed or 0) * 10 + int(alt or 0), S.design.get("bass_riff"), [(r_.get("design") or {}).get("figure") for r_ in recent_], keep_)
            GP.place(S)
        if variety >= 14 and not (follow or {}).get("like"):
            open_verses(S, seed)
            if variety < 16:                                                  # 23 Dec (MooNxShaDoOW: "hooks chorus must be the same on a given beat")
                second_hook(S, seed)
        if variety >= 28 and not (follow or {}).get("like"):
            import carry as CARRY_
            CARRY_.carry(S, seed, ("off", 0.0, 1.0) if S.design.get("riff") else _voice_window(F_, seed))
            if S.gf:
                GP.only_planned(S)
        STORY_ = None
        if variety >= 31 and not (follow or {}).get("like"):
            import story as STORY_
            STORY_.own_sound(S, (seed or 0) * 10 + int(alt or 0), {str(x_).rstrip("7") for x_ in asked or ()})
            STORY_.keep_own(S)
            STORY_.fill_up(S)
        if not (follow or {}).get("like"):                                    # (a beat like a song keeps the song's own places)
            if variety >= 13:
                in_range(S)
            own_floor(S)
        if variety >= 13:
            by_the_book(S, bool((follow or {}).get("like")))
        bass_listens(S)
    if variety >= 3 and not plan:
        humanize(S, seed)
    if variety >= 16 and not plan:
        if not (follow or {}).get("like"):
            voice_room(S, seed)
        if not (follow or {}).get("like") and "hat" not in (getattr(S, "own_drums", None) or {}):
            import timekeeper as TK
            S.design["timekeeper"] = TK.design(pk_ or (style if style in TK.FOR else g), (seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}).get("hat_kind") for r_ in recent_],
                                                 F_.get("keeper"), F_.get("drum_variety"))
            S.design["hat_kind"] = S.design["timekeeper"]["kind"]
            if variety >= 17:
                import drummer as DR
                S.tk_stat = DR.play(S, seed, S.design["timekeeper"], F_.get("groove"), F_.get("cowbell"))
            else:
                S.tk_stat = TK.place(S, S.design["timekeeper"])
            if variety >= 35 and g == "pop":                                  # a small stroke after every stroke is a second drummer: pop's hand plays even eighths
                ht_ = sorted(d_[0] for d_ in S.drums if d_[1] == "hat") if variety >= 41 and F_.get("hat_rolls") == "on" else []
                roll_ = {x_ for a_, b_ in zip(ht_, ht_[1:]) if b_ - a_ < S.bar_s / 20 for x_ in (a_, b_)}   # rolls asked for in the Mixer stay
                S.drums = [d_ for d_ in S.drums if d_[1] != "hat" or int(round((d_[0] % S.bar_s) / S.bar_s * 16)) % 2 == 0 or d_[0] in roll_]
            if variety >= 37 and not TUNE_.get("hat.echo", style, g):
                S.drums = _no_echo(S.drums)
        if (S.design or {}).get("groove") and not (follow or {}).get("like"):
            import grooves as GV
            S.intro_way = GV.intro(S, "both" if S.gf and S.design["groove"]["intro"] in ("chords", "build") else S.design["groove"]["intro"])   # (a g-funk intro is its lead)
        run_ = float(TUNE_.get("tune.run_s", style, g)) if variety >= 37 and not (follow or {}).get("like") else 0
        if run_:
            _no_runs(S, run_)
        if variety >= 18:
            tidy_notes(S)
        if tune_:
            S.tune_moved = _no_rub(S)
        if variety >= 21 and not (follow or {}).get("like"):
            hook_grows(S, seed)
            _no_rub(S)                                                        # (the part that waits may have carried a note the tune leaned on)
        if variety >= 22 and not (follow or {}).get("like"):                   # touch.py: turned phrase ends, then one band's drift and weight
            import touch as TOUCH
            if variety >= 23 and not S.design.get("bass_riff") and not (S.design.get("bass_way") or {}).get("bars") and not fig_:   # (g-funk's figure is written in its place, and knows the kick)
                S.grounded = TOUCH.ground(S)
            if variety >= 24 and not S.design.get("bass_riff") and not fig_:               # bass and kick land together; the bass's own turns come after
                import grooves as GV
                S.locked = GV.lock(S)
            if style:
                import house as HOUSE_
                if style in HOUSE_.STYLES:                                    # 25 Dec: four on the floor, the bass around it
                    S.design["house_says"] = HOUSE_.play(S, (seed or 0) * 10 + int(alt or 0), style, [r_.get("design") for r_ in recent_])
            if S.design.get("bass_riff") or fig_:
                S.design["own_bass"] = True                                   # (its figure stays the figure)
            comp_ = TOUCH.comp(S, seed) if variety >= 23 else []
            S.turned = comp_ + (TOUCH.turns(S, seed) if F_.get("drums") != "strict" else []) + TOUCH.revoice(S, seed)
            if variety >= 28 and CARRY_ and CARRY_.say(S):
                S.turned = [CARRY_.say(S)] + S.turned
            _no_rub(S)
            if who_:
                GW_.fit(S)                                                    # version 49: the tune goes with the chord from outside, wherever it was brought from
            if variety >= 33:
                _bass_fifths(S, ext_)
            if variety >= 24:
                S.turned_ends = GV.ends(S, seed) if F_.get("drums") != "strict" and not fam41_ else 0   # (trap_family turns its own)
                S.freed_hands = GV.hands(S)
            TOUCH.play(S, seed)
        if variety >= 27:
            S.breaths = one_player(S)
        if variety >= 29 and not (follow or {}).get("like") and "hat" not in (getattr(S, "own_drums", None) or {}):
            import rests as RESTS_
            if variety >= 32 and F_.get("drums") != "strict":                  # 24 Dec: the hats came in at the same place in nearly every beat
                import oneoff as ONE_
                ONE_.enter(S, (seed or 0) * 10 + int(alt or 0), [(r_.get("design") or {}).get("enters") for r_ in recent_])
            t_ = RESTS_.say(S, RESTS_.play(S, (seed or 0) * 10 + int(alt or 0), F_))
            if t_:
                S.turned = (getattr(S, "turned", None) or []) + [t_]
        if CARRY_:
            CARRY_.trim(S)
        if STORY_:                                                            # (the players may have carried a part into the next phrase)
            STORY_.keep_own(S)
            STORY_.fill_up(S)
            if S.gf:
                most_ = GP.space(S, (seed or 0) * 10 + int(alt or 0), _voice_window(F_, seed), keep_)
                GP.grow(S, (seed or 0) * 10 + int(alt or 0), most_, keep_)
                GP.hand(S, (seed or 0) * 10 + int(alt or 0))
                GP.sing(S, _voice_window(F_, seed))
                GP.only_planned(S, count=True)
                if GP.mine(S) and not (follow or {}).get("like"):
                    late_ = [r_.get("design") or {} for r_ in recent_]
                    GP.licks(S, (seed or 0) * 10 + int(alt or 0), [q_.get("lick") for q_ in late_], keep_)
                    GP.voices(S)
            if variety >= 41 and not plan and not (follow or {}).get("like"):  # the loop stays the loop and still moves (movement.py): boom bap, hip hop, lo-fi
                import movement as MOVE_
                S.turned = (getattr(S, "turned", None) or []) + [x_ for x_ in [BW.say(S) if S.design.get("bass_way") else ""] + MOVE_.play(S, (seed or 0) * 10 + int(alt or 0), F_, {str(x_).rstrip("7") for x_ in keep_ or ()}) + [DW.claps(S) if S.design.get("drum_ways") else ""] if x_]
                GV.hands(S)
            if DP.on(variety, g, plan, follow):                                # two melody parts in the verses, and no picture stands still for long
                DP.move(S, (seed or 0) * 10 + int(alt or 0), F_, keep_)
                DP._not_alone(S)
                GV.hands(S)
                S.turned = (getattr(S, "turned", None) or []) + [x_ for x_ in [DP.say(S)] if x_]
            had_ = {round(d_[0], 4) for d_ in S.drums if d_[1] in ("hat", "ohat")}
            STORY_.lead_in(S, (seed or 0) * 10 + int(alt or 0), F_.get("drums") == "strict", F_.get("hook_drop"))
            quiet_ = set((S.design.get("rests") or {}).get("hats") or ()) if variety >= 41 else ()
            if quiet_:                                                        # a bar the hats rest stays a bar without hats, also when the drums lead into a hook alone
                S.drums = [d_ for d_ in S.drums if not (d_[1] in ("hat", "ohat") and int(d_[0] / S.bar_s + .03) in quiet_ and round(d_[0], 4) not in had_)]
            STORY_.no_air(S)
            if fam41_:                                                        # verses with company, phrases that move (before the hooks are made equal)
                t_ = TF_.play(S, (seed or 0) * 10 + int(alt or 0), style, [r_.get("design") for r_ in recent_], F_, keep_)
                if t_:
                    S.turned = (getattr(S, "turned", None) or []) + [t_]
            if RP_:                                                           # room for a voice is not an empty verse
                RP_.bed(S, (seed or 0) * 10 + int(alt or 0))
                if pk_:
                    S.his_parts = [p_ for p_ in INST_ROLES if S.inst.get(p_) in keep_]
                    RP_.rise(S, (seed or 0) * 10 + int(alt or 0), F_.get("drums") == "strict")
                RP_.backbeat(S, pk_ or style or g, (seed or 0) * 10 + int(alt or 0), F_.get("drums") == "strict")
                if variety >= 43 and F_.get("drums") != "strict":
                    RP_.opens(S, pk_ or style, (seed or 0) * 10 + int(alt or 0))
                if RP_.say(S):
                    S.turned = (getattr(S, "turned", None) or []) + [RP_.say(S)]
            if S.gf:
                GP.whole_or_gone(S)
        if getattr(S, "choir_is", ""):
            import choirs as CH_
            t_ = CH_.settle(S)
            if t_:
                S.turned = (getattr(S, "turned", None) or []) + [t_]
        if beds_ is not None and not (follow or {}).get("like"):              # version 52: this beat's own way of holding and striking its chords
            t_ = CW_.play(S, style or g, beds_)
            if t_:
                S.turned = (getattr(S, "turned", None) or []) + [t_]
        if variety >= 41 and not (follow or {}).get("like"):                  # (whoever wrote last: every chord note on its instrument)
            for p_ in ("chords", "pad", "double"):
                if S.notes.get(p_) and IBOOK_.entry(S.inst.get(p_)):
                    S.notes[p_] = in_the_book(S.notes[p_], IBOOK_.entry(S.inst[p_]))
            if not S.gf:
                _no_rub(S)                                                    # (the soft parts that joined last may lie a semitone from the tune)
        if variety >= 41 and DP.mine(S) and F_.get("drums") != "strict":      # (a rest may have taken a section's turn away again)
            S.turned_ends = (getattr(S, "turned_ends", 0) or 0) + GV.ends(S, seed)
        if variety >= 42 and not plan and not S.gf and not (follow or {}).get("like"):
            import bass_ways as BW_
            t_ = BW_.turn_notes(S, (seed or 0) * 10 + int(alt or 0))
            if t_:
                S.turned = (getattr(S, "turned", None) or []) + [t_]
        if variety >= 43 and not (follow or {}).get("like"):
            S.held_rubs = _no_held_rub(S)
        if pk_:
            RP_.low_string(S)
            RP_.in_reach(S)
        if variety >= 61 and not plan and not (follow or {}).get("like"):     # nobody stays behind when the chord comes early, nobody strikes right beside the bass
            __import__("together").play(S)
        if who_:
            GW_.tense(S, who_, key49_, seed)                                  # uk drill, rarely (hook 1, the others are copies of it)
        if variety >= 68 and not (follow or {}).get("like") and S.form != "club":   # the beat remembers its own tune (theme.py)
            import theme as THEME_
            hi_ = [n_[1] for n_ in S.notes.get("lead") or []]
            down_ = 12 * max(0, int(np.ceil((sum(hi_) / len(hi_) - 91) / 12))) if hi_ else 0   # a tune around A7 is a whistle for dogs: the whole tune an octave lower, its shape stays
            if down_:
                S.notes["lead"] = [(n_[0], n_[1] - down_) + tuple(n_[2:]) for n_ in S.notes["lead"]]
            if moods_:
                MOOD_.drums(S, moods_)
                S.turned = (getattr(S, "turned", None) or []) + [MOOD_.say(moods_)]
            t_ = THEME_.play(S, (seed or 0) * 10 + int(alt or 0), [r_.get("design") or {} for r_ in recent_], style or "")
            if t_:
                _no_held_rub(S)
                S.turned = (getattr(S, "turned", None) or []) + [t_]
        same_hooks(S)
        if who_:
            GW_.bare(S, who_, key49_, seed, keep_)                            # drift phonk: a part of the song without chords
            if variety >= 71 and S.form != "club":
                t_ = GW_.thin(S, who_, key49_, keep_)                         # hip hop: bars of the verse for drums and bass
                if t_:
                    S.turned = (getattr(S, "turned", None) or []) + [t_]
        if hands_:
            S.slips = KEYS_.finish(S, (seed or 0) * 10 + int(alt or 0))
        if S.gf:
            GP.settle(S, (seed or 0) * 10 + int(alt or 0))
            GP.keep_place(S)
            GP.today(S, (seed or 0) * 10 + int(alt or 0), asked)
            S.turned = (getattr(S, "turned", None) or []) + [GP.say(S)]
        if STORY_:
            if variety >= 47 and S.form != "club":
                STORY_.drift(S, (seed or 0) * 10 + int(alt or 0), {str(x_).rstrip("7") for x_ in asked or ()})
            if S.form == "club":
                import club_form as CLUB_
                CLUB_.arrange(S, (seed or 0) * 10 + int(alt or 0), style)
            elif natural_:
                STORY_.ending(S)
            t_ = STORY_.say(S)
            if t_:
                S.turned = (getattr(S, "turned", None) or []) + [t_]
    if variety >= 53 and not plan and not (follow or {}).get("like"):          # how hard the big hits are struck, bar by bar
        import backbeat as BACK_
        if BACK_.human(S, (seed or 0) * 10 + int(alt or 0)):
            S.turned = (getattr(S, "turned", None) or []) + [BACK_.say(S)]
    if variety >= 53 and not plan and not (follow or {}).get("like") and S.form != "club" and not (style and S.felt == S.bpm):   # the last word on the groove: it doesn't stop again and again
        import flow as FLOW_
        t_ = FLOW_.mend(S, (seed or 0) * 10 + int(alt or 0), g in FLOW_.SHOW)
        if t_:
            S.turned = (getattr(S, "turned", None) or []) + [t_]
    if variety >= 68 and not plan and not (follow or {}).get("like") and S.form != "club" and "hat" not in (getattr(S, "own_drums", None) or {}):   # when who comes and goes: a real record's habits (course.py)
        import course as COURSE_
        t_ = COURSE_.play(S, (seed or 0) * 10, [(r_.get("design") or {}).get("course") for r_ in recent_], style or "", F_.get("drums") == "strict")
        if t_:
            __import__("together").stumble(S)                                 # (a bass that was moved: the stabs still land with it)
            S.turned = (getattr(S, "turned", None) or []) + [t_]
    if variety >= 63 and not plan:                                            # parts were left out: the others carry the song
        import left_out as LEFT_
        k_ = LEFT_.keep_one(S)
        if k_:
            S.turned = (getattr(S, "turned", None) or []) + [f"nothing would have been left to hear: the {k_} stay in"]
        k_ = LEFT_.fill(S)
        if k_:
            S.turned = (getattr(S, "turned", None) or []) + [f"parts were left out: the ones that stay play on through {k_} bars that would have been silent"]
    if variety >= 64 and S.gf and _no_rub(S):                                 # g-funk's tune was left out of this look: one in twelve beats had a held note a semitone off its chord
        same_hooks(S)
    if variety >= 71 and not plan and not (follow or {}).get("like"):          # the last look at the notes: one swing, played chords, clean changes (one_feel.py)
        t_ = __import__("one_feel").play(S, (seed or 0) * 10 + int(alt or 0))
        if t_:
            S.turned = (getattr(S, "turned", None) or []) + [t_]
    if variety >= 48 and not plan:                                            # the form that was meant: every judge reads this one
        import club_form as CLUB_
        S.form_plan = CLUB_.plan_of(S)
        if who_:
            S.form_plan = GW_.plan_of(S, S.form_plan)
    if variety >= 71 and not plan:                                            # one section hands over to the next (joins.py)
        t_ = __import__("joins").play(S, (seed or 0) * 10 + int(alt or 0), F_)
        if t_:
            S.turned = (getattr(S, "turned", None) or []) + [t_]
    S.checks = producer_review(S)
    if char_:
        S.checks.append((True, CHAR_.say(char_)))
    elif char_not_:
        S.checks.append((True, f"producer character: {CHAR_.NAMES[F_['character']]} isn't offered for {style or g} - {char_not_}"))
    if getattr(S, "human", False):                                            # the Session Player's notes for the team report
        S.checks.append((True, session_player_note(S)))
    return S


DUSTY = {"memphis rap": (.85, .4), "phonk": (.6, .32), "boom bap": (.5, .32), "jazz rap": (.4, .3), "jazzhop": (.5, .5)}   # how many beats have record noise, how much
HITTERS = ("trumpet", "trumpet_muted", "trombone", "horn", "brass")   # a section plays short hits as well as lines
FALLERS = ("trumpet", "trombone", "alto_sax", "tenor_sax", "bari_sax")
DAMPED_MALLETS = ("vibraphone", "celesta", "toy_piano")        # mallet instruments with a damper pedal
SLIDERS = ("oud", "qanun", "sitar", "koto", "balalaika", "ney", "duduk", "pan_flute")   # traditions built on slides
TREMOLO = ("oud", "balalaika", "qanun", "banjo")                 # long notes are sustained by fast repeated picking


def bass_listens(S):
    """23 Dec (variety 12, MooNxShaDoOW: "make 808 when they play to act differently and make it blend in better with rest of all
    instruments"): the 808 plays WITH the others. While the melody is busy its notes are shorter and softer; when the melody
    rests, the 808 answers - a little longer and stronger. A note that slides into the next one is left alone."""
    if not S.notes.get("bass") or (S.inst.get("bass") != "808" and not (S.genre in HEAVY and ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 13)):
        return
    beat = S.bar_s / 4
    top = sorted(n[0] for p in ("lead", "counter", "arp") for n in S.notes.get(p) or [])
    ns, out, busy_, free_ = sorted(S.notes["bass"], key=lambda n: n[0]), [], 0, 0
    brief_ = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 43 and bool(((getattr(S, "design", None) or {}).get("bass_way") or {}).get("bars"))   # a passing note of a written figure stays one
    for i, (t, m, d, v, sl) in enumerate(ns):
        gap = (ns[i + 1][0] if i + 1 < len(ns) else t + d + beat) - t
        n_ = bisect.bisect_left(top, t + 1.5 * beat) - bisect.bisect_left(top, t + 0.02)
        if sl is None and top:
            if n_ >= 3:
                d, v, busy_ = max(min(d, 0.12), d * 0.7), v * 0.86, busy_ + 1
            elif n_ == 0 and not (brief_ and d <= 1.4 * beat / 4):
                d, v, free_ = max(d, min(d * 1.3, gap - 0.3 * beat)), min(1.0, v * 1.06), free_ + 1
        out.append((t, m, d, v, sl))
    S.notes["bass"] = out
    S.design = dict(getattr(S, "design", None) or {})
    S.design["bass_listens"] = [busy_, free_]


def bass_player(S, F, rh, late, loose, vc, vs):
    """22 Dec (variety 5): the bass player. A bass guitar / upright / picked bass: sits with the genre's pocket (a hair
    behind the beat in boom bap and lo-fi), plays each note with its own weight (the first of a bar heavier), lifts his
    finger when the next note comes (no notes blurring into the 808 range), and slides up to some notes a step or two
    away. The 808 already glides its own way and is left alone."""
    if S.inst.get("bass") in (None, "808") or not S.notes.get("bass"):
        return
    ns = sorted(S.notes["bass"], key=lambda n: n[0])
    art, out = {}, []
    for i, n in enumerate(ns):
        t, m, d, v = n[0], n[1], n[2], n[3]
        bar_pos = (t % S.bar_s) / S.bar_s
        v = vc + (v - 0.55) * 0.85
        v = v * rh.uniform(1 - vs, 1 + vs) * (1.08 if bar_pos < 0.03 else 1.0)
        if getattr(S, "v6", False):                                       # v6: the bass locks with the kick
            t2 = max(0.0, t + rh.uniform(-0.002, 0.002))
        else:
            t2 = max(0.0, t + late * 0.6 + rh.uniform(-loose, loose) * 0.5)  # the bass stays nearer the kick than the keys
        nx = ns[i + 1] if i + 1 < len(ns) else None
        prev = ns[i - 1] if i else None
        a = {}
        if nx is not None and nx[0] - t < d + 0.4:
            a["cut"] = max(0.06, nx[0] - t)
        if prev is not None and 1 <= abs(prev[1] - m) <= 5 and t - prev[0] <= S.bar_s / 2 + 0.03 and rh.random() < 0.3 \
                and not (getattr(S, "v41", False) and (t - prev[0] - prev[2] > 0.06 or "fm" in str(S.inst.get("bass")))):
            a["glide"] = (prev[1] - m, 60)
        if a:
            art[round(t2, 3)] = a
        out.append((t2, m, d, max(0.08, min(1.0, v))) + tuple(n[4:]))
    S.notes["bass"] = out
    S.art = dict(getattr(S, "art", None) or {})
    S.art["bass"] = art
    S.player = dict(getattr(S, "player", None) or {})
    S.player["bass"] = {"slides": sum(1 for a in art.values() if "glide" in a)}


def world_players(S, rh):
    """22 Dec (variety 5): an oud / balalaika / qanun / banjo holds a long note the way its players do - fast repeated
    picking (tremolo, the risha on the oud), each stroke a little softer or harder than the last."""
    for part in ("lead", "counter"):
        inst, notes = S.inst.get(part), S.notes.get(part) or []
        if inst not in TREMOLO or not notes:
            continue
        step = S.bar_s / 16
        out = []
        for n in sorted(notes, key=lambda n: n[0]):
            t, m, d, v = n[0], n[1], n[2], n[3]
            if d >= 3 * step:
                k = max(2, int(round(d / step)))
                for j in range(k):
                    out.append((t + j * step, m, step * 1.05, v * (1.0 if j == 0 else (0.72 if j % 2 else 0.82)) * rh.uniform(0.94, 1.06)))
            else:
                out.append(n)
        S.notes[part] = out


def session_player_note(S) -> str:
    """One line for the team report: how the Session Player played this beat."""
    bits = []
    ch_ = S.inst.get("chords")
    if ch_ in GUITARS:
        bits.append(f"strummed the {NAMES_EN.get(ch_, ch_)} chords (down / up)")
    elif _held(ch_):
        bits.append(f"held the {NAMES_EN.get(ch_, ch_)} chords ({S.design.get('chords')})")
    else:
        bits.append(f"rolled the {NAMES_EN.get(ch_, ch_)} chords by hand")
    for p_ in ("lead", "counter", "arp"):
        x_ = S.inst.get(p_)
        pl_ = (getattr(S, "player", None) or {}).get(p_)
        if pl_:
            bits.append(f"{p_}: fretted {NAMES_EN.get(x_, x_)}, {pl_['slurs']} hammer-ons / pull-offs, vibrato on {pl_['vibrato']} long notes")
        elif _held(x_) and S.notes.get(p_):
            bits.append(f"{p_}: {NAMES_EN.get(x_, x_)} legato, swelling in")
    bd_ = getattr(S, "band", None) or {}
    if bd_:
        bits.append(f"the band listened: {bd_['stepped_back']} notes stepped back for the lead, {bd_['answered']} answered it")
        if bd_["phrases"]:
            bits.append(f"{bd_['phrases']} phrases shaped, each return played differently")
        bits.append(f"held chords breathed {bd_['breaths']} times" if bd_["breaths"] else "")
    import styles as STY_
    if STY_.shown(S):
        bits.append(STY_.STYLES[STY_.shown(S)]["say"])
    if ((getattr(S, "design", None) or {}).get("snares") or {}).get("adds"):
        bits.append(f"snare line '{S.design['snares']['name']}' around the backbeat")
    if (getattr(S, "design", None) or {}).get("hook_grows"):
        bits.append("hooks grow: " + ", ".join(S.design["hook_grows"]))
    if getattr(S, "tune", None):
        import melodist as ML
        bits.append(ML.say(S.tune))
    if getattr(S, "voice", None):
        bits.append(f"room for a voice: {VOICE_WINDOWS.get(S.voice['way'], 'the melody stays out')}")
    if getattr(S, "hooks_same", 0) and getattr(S, "voice", None):
        bits.append("every hook is the same hook")
    if (getattr(S, "design", None) or {}).get("timekeeper") and getattr(S, "tk_stat", None) and mix_gains(S)["hats"]:   # (nobody hears hats that were left out)
        import timekeeper as TK
        if getattr(S, "drummer", None):
            import drummer as DR
            bits.append(f"the drummer: {S.drummer}")
        bits.append(f"time is kept by {TK.say(S.design['timekeeper'], DR.PLACE_SAYS if getattr(S, 'drummer', None) else None)} (in {S.tk_stat['bars'] * 100:.0f}% of the bars)")
    if getattr(S, "hook_news", None):
        bits.append("; ".join(S.hook_news))
    if getattr(S, "touch", None):
        import touch as TOUCH
        bits.append(TOUCH.say(S))
    bk_ = getattr(S, "book", None) or {}
    if bk_.get("rolled"):
        bits.append(f"long notes on wood or steel held by rolls ({bk_['rolled']})")
    if bk_.get("chopped"):
        bits.append("clavinet / wah guitar chopped in short 16ths")
    if getattr(S, "bass_ghosts", 0):
        bits.append(f"{S.bass_ghosts} ghost notes on the bass guitar")
    fl_ = getattr(S, "floors", None) or {}
    if fl_.get("moved"):
        bits.append(f"moved {' and '.join(fl_['moved'])} an octave out of the lead's way")
    if getattr(S, "v4", False):
        bits.append("piano re-pedalled with the harmony (dampers + key release)" if any(
            _sp_family(S.inst.get(p_)) == "keys" for p_ in ("chords", "lead", "counter", "arp")) else "")
        bits.append("strings / winds / voices a few cents off like real players" if any(
            _sp_family(S.inst.get(p_)) in ("strings", "winds", "choir") for p_ in ("chords", "lead", "counter", "pad", "double", "arp")) else "")
        if getattr(S, "v5", False):
            pb_ = (getattr(S, "player", None) or {}).get("bass")
            if pb_ is not None:
                bits.append(f"bass: fingers lift at each note, {pb_['slides']} slides")
            if any(S.inst.get(p_) in TREMOLO for p_ in ("lead", "counter")):
                bits.append("long notes held by tremolo picking")
            if any(S.inst.get(p_) in DAMPED_MALLETS for p_ in ("chords", "lead", "counter", "arp", "double")):
                bits.append("vibraphone / celesta pedal follows the harmony")
        if getattr(S, "v6", False) and getattr(S, "moods", None):
            bits.append("played " + " and ".join(S.moods))
        if getattr(S, "player_mode", "natural") != "natural":
            bits.append(f"human feel: {S.player_mode}")
        bits = [b_ for b_ in bits if b_]
    pf_ = getattr(S, "player_feel", None) or {}
    if pf_:
        lm_ = pf_.get("late_ms", 0)
        bits.append(("on the grid, tight" if lm_ <= 0 else f"laid back ~{lm_} ms behind the beat")
                    + (", counter / arp swung with the drums" if pf_.get("swing") else "")
                    + (f", tape wow {pf_['wow']} cents" if pf_.get("wow") else "")
                    + (f", {S.genre} colour on " + ", ".join(sorted(pf_["colour"])) if pf_.get("colour") else ""))
    return "Session Player: " + "; ".join(bits) + "; timing and touch by hand, no two notes alike"


def _own_feel(S) -> str:
    """The style whose own touch and colour are used (variety 41, session_player.STYLE_FEEL)."""
    return ((getattr(S, "design", None) or {}).get("style") or "") if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 else ""


def _held(x) -> bool:
    """A sound people hold (bow, breath, voice, organ, pad) - not one they strike or pluck."""
    try:
        return x in INS.SYNTHS and x in PAD_SOUNDS or (INS.SPECS.get(x) or ("", ""))[1] == "sustain"
    except Exception:
        return x in PAD_SOUNDS


# 22 Dec (variety 4, MooNxShaDoOW: "make every sound more natural and human"): acoustic instruments the studio models
# in code (no recording of a real one exists in its free libraries) - still played, but a recorded sound comes first
MODELLED_ACOUSTIC = ("music_box", "celesta", "toy_piano", "steel_drum", "hang_drum", "banjo", "accordion", "harmonica",
                     "pan_flute", "koto", "sitar", "oud", "qanun", "balalaika", "ney", "duduk")
REAL_FOR = {"nylon_guitar": "guitar_acoustic"}   # a modelled sound -> the recorded one the studio picks instead
GUITARS = ("guitar", "nylon_guitar", "guitar_acoustic", "guitar_hollow", "guitar_rock", "banjo", "balalaika", "oud")


def _chord_groups(notes) -> dict:
    """The notes struck together (within 30 ms - a held chord already spreads a few ms): {first onset: [notes]}."""
    groups, t0_ = {}, None
    for n in sorted(notes, key=lambda n: n[0]):
        if t0_ is None or n[0] - t0_ > 0.03:
            t0_ = n[0]
        groups.setdefault(t0_, []).append(n)
    return groups


def guitar_lines(S, rh):
    """The Session Player's guitar (MooNxShaDoOW 22 Dec: "guitar melodies picked like a guitarist would"). For a guitar
    on the lead / counter / arp:
      - a single-note line is FRETTED: the finger lifts when the next note comes, so notes don't pile up and blur
        (the arp is fingerpicked: its notes ring on)
      - quick steps of 1-3 semitones are SLURS - hammer-ons up, pull-offs down - sounded by the fretting hand, no new
        pick (on the hollow-body: its real hammer-on recordings); never more than two in a row, then he picks again
      - picked notes in a run alternate down / up strokes (the up-stroke a little lighter)
      - a long note gets light finger vibrato once it has rung a moment
    S.art[part] = {onset (3 dp): {"h": slur, "cut": seconds, "vib": True}} - read by render(); the notes stay 4-tuples."""
    S.art = dict(getattr(S, "art", None) or {})
    beat = S.bar_s / 4
    for part in ("lead", "counter", "arp"):
        inst, notes = S.inst.get(part), S.notes.get(part) or []
        if inst not in GUITARS or not notes:
            continue
        ns = sorted(notes, key=lambda n: n[0])
        art, out, slurs, down = {}, [], 0, True
        for i, n in enumerate(ns):
            t, m, d, v = n[0], n[1], n[2], n[3]
            prev = ns[i - 1] if i else None
            nxt = ns[i + 1] if i + 1 < len(ns) else None
            a = {}
            gap_in = t - prev[0] if prev else 9.0
            if prev and 0.03 < gap_in <= beat / 2 + 0.02 and 1 <= abs(m - prev[1]) <= 3 and slurs < 2 and part != "arp" \
                    and (not getattr(S, "v4", False) or rh.random() < 0.5):  # v4: a player picks about half of them anyway
                a["h"] = True
                slurs += 1
                v *= 0.82                                                     # a slur is softer than a pick
            else:
                slurs = 0
                if gap_in <= beat / 2 + 0.02:                                 # inside a run: alternate picking
                    down = not down
                else:
                    down = True
                v *= 1.0 if down else 0.9
            if part != "arp" and nxt is not None and nxt[0] - t < d + 0.6:
                a["cut"] = max(0.06, nxt[0] - t)                              # the finger lifts as the next note comes
            ring = (nxt[0] - t) if (nxt is not None and part != "arp") else d
            end_ = nxt is None or nxt[0] - (t + d) > beat                     # the last note of a phrase
            if ring >= max(0.6, beat) and d >= 0.35 and (end_ or rh.random() < 0.35):   # not every long note: the ones he leans on
                a["vib"] = True
            if a:
                art[round(t, 3)] = a
            out.append((t, m, d, min(1.0, v)) + tuple(n[4:]))
        S.notes[part] = out
        S.art[part] = art
        S.player = dict(getattr(S, "player", None) or {})
        S.player[part] = {"slurs": sum(1 for a in art.values() if a.get("h")), "vibrato": sum(1 for a in art.values() if a.get("vib")),
                          "notes": len(out)}


def open_verses(S, seed):
    """23 Dec (variety 14 - the team room measured it in every genre): verses had as many parts as hooks, mixed too low to hear. A
    verse now keeps only what its genre needs under a voice (team_room.EXPERT), and which part steps out rotates every 8 bars."""
    import team_room as TR
    most = int(TR.expert(S.genre)["verse"][1])
    if getattr(S, "gf", False):
        import gfunk as GF_
        most = GF_.VERSE_PARTS
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 23 and (S.replay or {}).get("style"):   # the style's own verse
        import styles as STY
        most = int(STY.expert(S.replay["style"]).get("verse", (1, most))[1])
    rv = random.Random(((seed or 0) * 9973 + 3) & 0xFFFFFFFF)
    pf = max(1, int(round(S.bpm / S.felt)))
    order = ["double", "arp", "pad", "counter"]
    rv.shuffle(order)
    k, out_ = 0, 0
    for name, b0, nb in S.sections:
        if not name.startswith("verse"):
            continue
        for a in range(b0, b0 + nb, 8 if pf > 1 else 4):
            t0, t1 = a * S.bar_s, min(b0 + nb, a + (8 if pf > 1 else 4)) * S.bar_s
            on = [p for p in ("lead", "counter", "arp", "chords", "double", "pad") if any(t0 - 0.02 <= n[0] < t1 - 0.02 for n in S.notes.get(p) or [])]
            turn = order[k % 4:] + order[:k % 4]
            k += 1
            for p in turn:
                if len(on) <= most:
                    break
                if p in on:
                    S.notes[p] = [n for n in S.notes[p] if not t0 - 0.02 <= n[0] < t1 - 0.02]
                    on.remove(p)
                    out_ += 1
    S.opened = out_


def second_hook(S, seed):
    """23 Dec (variety 14): Hook 2 was note for note Hook 1, in every beat. The song has been somewhere since: the same hook comes back
    with one or two new things - a harmony under the melody, the arp an octave up, an ending that goes somewhere else, or the
    chords holding back for four bars and returning."""
    hooks = [(b0, nb) for n, b0, nb in S.sections if n.startswith("hook")]
    if len(hooks) < 2:
        return
    import instrument_book as IB
    r2 = random.Random(((seed or 0) * 3313 + 19) & 0xFFFFFFFF)
    pf = max(1, int(round(S.bpm / S.felt)))
    said = []
    for h, (b0, nb) in enumerate(hooks[1:], start=2):
        t0, t1, mid = b0 * S.bar_s - 0.02, (b0 + nb) * S.bar_s - 0.02, (b0 + nb // 2) * S.bar_s - 0.02
        inside = lambda n, a=t0, b=t1: a <= n[0] < b
        L = sorted(n for n in S.notes.get("lead") or [] if inside(n))
        can = []
        scale = sorted({(S.tonic + d) % 12 for d in next((c[1] for c in S.chords if c[1]), [0, 2, 3, 5, 7, 8, 10])})
        if L and S.inst.get("counter") and (IB.entry(S.inst["counter"]) or {}).get("lo", 0) <= min(n[1] for n in L) - 9:
            can.append("harmony")
        if [n for n in S.notes.get("arp") or [] if inside(n)]:
            can.append("arp")
        if len(L) >= 6:
            can.append("ending")
        if nb >= 8 and [n for n in S.notes.get("chords") or [] if inside(n)] and sum(bool([n for n in S.notes.get(p) or [] if inside(n)]) for p in S.notes if p != "bass") >= 3:
            can.append("hold")
        for what in r2.sample(can, min(len(can), r2.choice((1, 2, 2)))):
            if what == "harmony":                                             # a third or a sixth below, softer, second half
                def below(m, w):
                    for d in ((3, 4) if w == 3 else (8, 9)):
                        if (m - d) % 12 in scale:
                            return m - d
                    return None
                w = 3 if (IB.entry(S.inst["counter"]) or {}).get("lo", 0) <= min(n[1] for n in L) - 4 and r2.random() < 0.5 else 6
                add = [(n[0], below(n[1], w), n[2], n[3] * 0.72) for n in L if n[0] >= mid and below(n[1], w)]
                S.notes["counter"] = sorted([n for n in S.notes.get("counter") or [] if not mid <= n[0] < t1] + add)
                said.append(f"Hook {h}: a harmony under the melody")
            elif what == "arp":
                hi = (IB.entry(S.inst.get("arp")) or {"hi": 96})["hi"]
                up = 12 if max(n[1] for n in S.notes["arp"] if inside(n)) + 12 <= hi else -12
                S.notes["arp"] = [(n[0], n[1] + up) + tuple(n[2:]) if inside(n) else n for n in S.notes["arp"]]
                said.append(f"Hook {h}: the arp moves {'up' if up > 0 else 'down'} an octave")
            elif what == "ending":                                            # the last phrase answers instead of repeating
                a = (b0 + nb - 2 * pf) * S.bar_s - 0.02
                tail = [n for n in L if n[0] >= a]
                if len(tail) >= 2:
                    move = r2.choice((-2, -1, 1, 2))
                    def step(m, k):
                        x = m
                        while k:
                            x += 1 if k > 0 else -1
                            if x % 12 in scale:
                                k -= 1 if k > 0 else -1
                        return x
                    new = {id(n): (n[0], step(n[1], move)) + tuple(n[2:]) for n in tail[len(tail) // 3:-1]}
                    root = S.tonic % 12
                    z = tail[-1]
                    new[id(z)] = (z[0], min((m for m in range(z[1] - 7, z[1] + 8) if m % 12 == root), key=lambda m: abs(m - z[1]))) + tuple(z[2:])
                    S.notes["lead"] = [new.get(id(n), n) for n in S.notes["lead"]]
                    said.append(f"Hook {h}: a new ending")
            else:                                                             # the chords hold back, then everything returns
                a, b = t0, (b0 + 4) * S.bar_s - 0.02
                for p in ("chords", "double"):
                    S.notes[p] = [n for n in S.notes.get(p) or [] if not a <= n[0] < b]
                said.append(f"Hook {h}: the chords hold back for 4 bars, then come in")
    S.hook_news = said


VOICE_WINDOWS = {"off": "none, as you set it - the melody plays all the way",
                 "answer": "the melody answers in the second half of every phrase", "call": "the melody opens every phrase, then leaves it to the voice",
                 "last": "the melody only plays the end of every phrase",
                 "riff": "in the verses, where the cowbell only answers; in the hooks its riff goes round without rest, as the genre wants"}


def _no_rub(S):
    """The tune against the chord that really sounds (its voicing, not its name): a held melody note a semitone from a chord note moves to
    the nearest one. Quick passing notes stay - they are what makes a line a line."""
    ch = [x for k in ("chords", "pad") for x in S.notes.get(k) or []]
    n = 0
    for p in ("lead", "counter"):
        out = []
        for x in S.notes.get(p) or []:
            pcs = {y[1] % 12 for y in ch if y[0] <= x[0] + 0.03 < y[0] + y[2]}
            if pcs and x[2] > 0.3 * S.bar_s / 4 and x[1] % 12 not in pcs and any((x[1] - q) % 12 in (1, 11) for q in pcs):
                m = min((x[1] + k for k in (-1, 1, -2, 2, -3, 3) if (x[1] + k) % 12 in pcs), key=lambda z: abs(z - x[1]), default=x[1])
                n += m != x[1]
                x = (x[0], m) + tuple(x[2:])
            out.append(x)
        if S.notes.get(p):
            S.notes[p] = out
    return n


def _no_held_rub(S):
    """Version 43. _no_rub looks only at the chord a note starts on and lets every note of that chord pass. A long note a half step or a small ninth from a sounding
    chord note (the root over a major seventh, or a chord that changed under it) rubs all the while. Held together for a beat: it lets go where the new chord comes, or
    takes a chord note that rubs with none. Shorter ones stay, they are the colour. And no pad or double holds the root right above the seventh."""
    beat = max(0.5, 0.9 * S.bar_s / 4)
    oct_ = (getattr(S, "design", None) or {}).get("oct") or {}

    def rubs(x, up, ch, m=None):                                              # the chord notes it rubs with, and from when
        p = (x[1] if m is None else m) + up
        return [max(x[0], y[0]) for y in ch if abs(p - y[1]) in (1, 13) and min(x[0] + x[2], y[0] + y[2]) - max(x[0], y[0]) >= beat]

    def better(x, up, ch):
        pcs = {y[1] % 12 for y in ch if min(x[0] + x[2], y[0] + y[2]) - max(x[0], y[0]) > 0.1}
        return next((x[1] + k for k in (-1, 1, -2, 2, -3, 3, -4, 4) if (x[1] + up + k) % 12 in pcs and not rubs(x, up, ch, x[1] + k)), None)
    n = 0
    bed = list(S.notes.get("chords") or [])
    for p in ("pad", "double"):
        out, ns = [], S.notes.get(p) or []
        for i, x in enumerate(ns):                                            # a chord that rings on under the next one lets go
            nx = [y[0] for y in ns if y[0] > x[0] + 0.1 and abs(y[1] - x[1]) in (1, 13) and min(x[0] + x[2], y[0] + y[2]) - y[0] >= beat]
            if nx:
                n += 1
                x = (x[0], x[1], min(nx) - x[0]) + tuple(x[3:])
            out.append(x)
        ns, out = out, []
        for g in _chord_groups(ns).values():
            for x in sorted(g, key=lambda x: -x[1]):
                deg, sc = S.chords[min(int((x[0] + 0.03) / S.bar_s), len(S.chords) - 1)]
                if x[1] % 12 == (S.tonic + sc[deg % 7]) % 12 and [1 for y in bed + g if x[1] - y[1] in (1, 13) and min(x[0] + x[2], y[0] + y[2]) - max(x[0], y[0]) >= beat]:
                    n += 1
                    if len(g) > 2:                                            # the bass has the root
                        continue
                    m = better(x, 0, bed + [y for y in ns if y is not x])
                    if m is None or any(m == y[1] for y in g):
                        continue
                    x = (x[0], m) + tuple(x[2:])
                out.append(x)
        if out:
            S.notes[p] = sorted(out, key=lambda x: x[0])
            bed += out
    ch = [x for k in ("chords", "pad") for x in S.notes.get(k) or []]
    for p in ("lead", "counter"):
        up, out = oct_.get(p, 0) or 0, []
        for x in S.notes.get(p) or []:
            at = rubs(x, up, ch) if x[2] >= beat else []
            if at:
                n += 1
                free = min(at) - x[0]
                if free >= 0.5 * x[2]:
                    x = (x[0], x[1], free - 0.02) + tuple(x[3:])
                else:
                    m = better(x, up, ch)
                    x = (x[0], m) + tuple(x[2:]) if m is not None else (x[0], x[1], free + 0.6 * beat) + tuple(x[3:])
            out.append(x)
        if out:
            S.notes[p] = out
    return n


def _no_runs(S, fast):
    """A tune's notes closer together than `fast` seconds, three or more in a row: every second one goes, the one before it holds on (24 Dec, Detail Check: plugg, lo-fi)."""
    L = S.notes.get("lead") or []
    at = sorted({round(x[0], 3) for x in L})
    out = {}
    for a, b, c in zip(at, at[1:], at[2:]):
        if b - a < fast and c - b < fast and a not in out:
            out[b] = a
    if not out:
        return
    keep = []
    for x in L:
        t = round(x[0], 3)
        if t in out:
            continue
        nxt = next((b for b, a in out.items() if a == t), None)
        if nxt is not None:
            gone = max((y[0] + y[2] for y in L if round(y[0], 3) == nxt), default=x[0] + x[2])
            x = type(x)((*x[:2], max(x[2], gone - x[0]), *x[3:]))
        keep.append(x)
    S.notes["lead"] = keep


def _no_echo(drums):
    """Without the faint hat right behind a loud one: it is heard as a second drummer (24 Dec)."""
    out, last = [], None
    for d in sorted(drums):
        if d[1] == "hat":
            if last and d[0] - last[0] < .16 and d[2] < .45 * last[1]:
                continue
            last = (d[0], d[2])
        out.append(d)
    return out


def _bass_fifths(S, ext):
    """The bass's own fifth over a chord whose fifth is flat (the ii of a minor ii - V - i): it plays the chord's."""
    out = []
    for x in S.notes.get("bass") or []:
        cd, sc = S.chords[min(int((x[0] + 0.03) / S.bar_s), S.n_bars - 1)]
        cp, root = chord_notes(sc, S.tonic, cd, ext)
        if (x[1] - root) % 12 == 7 and x[1] % 12 not in cp and (root + 6) % 12 in cp:
            x = (x[0], x[1] - 1) + tuple(x[2:])
        out.append(x)
    if out:
        S.notes["bass"] = out


def _voice_window(F, seed):
    """Where in every phrase (two felt bars) the melody plays; the rest belongs to the singer. -> (way, from, to)"""
    F = F or {}
    want = F.get("voice") or {"busy": "less", "sparse": "more"}.get(F.get("melody"), "normal")   # his Mixer: Room for a voice (or how busy the melody is)
    r = random.Random(f"{seed or 1}:voice")
    way = r.choice(("answer", "answer", "call", "last"))
    if want == "off":
        return "off", 0.0, 1.0
    if want == "less":
        return (way,) + {"answer": (0.3, 1.0), "call": (0.0, 0.7), "last": (0.4, 1.0)}[way]
    if want == "more":
        return (way,) + {"answer": (0.66, 1.0), "call": (0.0, 0.34), "last": (0.75, 1.0)}[way]
    return (way,) + {"answer": (0.5, 1.0), "call": (0.0, 0.5), "last": (0.62, 1.0)}[way]


def voice_room(S, seed):
    """23 Dec (variety 16, MooNxShaDoOW: "leave space for a person's voice that's the point of them"): measured on his 11 new beats the lead
    played through 67-100% of every hook, right where a voice sits. A hook is now carried by the chords, the bass and the drums; its melody
    leaves at least half of every phrase to the singer - the same half all the way through the beat, so there is a place to write to. The
    counter-melody never fills that place either; in the verses the second voice steps out of it too."""
    pf = max(1, int(round(S.bpm / S.felt)))
    if (getattr(S, "design", None) or {}).get("riff"):                        # version 49: a drift phonk hook is the cowbell; the verses have the room
        S.voice = {"way": "riff", "out": 0}
        return
    way, a, b = _voice_window(getattr(S, "feel", None), seed)
    if way == "off":                                                          # an instrumental: the melody plays all the way
        S.voice = {"way": "off", "out": 0}
        return
    ph = 2 * max(pf, getattr(S, "tune_bars", 0) or 0) * S.bar_s                                                     # a phrase = the two bars a rapper counts
    out = 0
    for name, b0, nb in S.sections:
        k = name.rstrip("0123456789")
        if k not in ("hook", "verse"):
            continue
        t0, t1 = b0 * S.bar_s, (b0 + nb) * S.bar_s
        for p in ("lead", "counter", "arp") if k == "hook" else ("lead", "counter"):
            ns = S.notes.get(p) or []
            if not ns or (p == "arp" and not S.notes.get("chords")):
                continue
            new = []
            for n in ns:
                if not t0 - 0.02 <= n[0] < t1 - 0.02:
                    new.append(n)
                    continue
                x = ((n[0] - t0 + 0.02) % ph) / ph
                if p == "arp":                                                # an arp is a bed: it stays, quieter where the voice is
                    new.append(n if a <= x < b else (n[0], n[1], n[2], n[3] * 0.6) + tuple(n[4:]))
                    continue
                if a - 0.01 <= x < b - 0.01:
                    end = n[0] - (x - b) * ph                                 # ... and doesn't ring into the voice's half
                    new.append((n[0], n[1], max(0.08, min(n[2], end - n[0])), n[3]) + tuple(n[4:]))
                else:
                    out += 1
            S.notes[p] = new
    if not S.notes.get("lead") and not S.notes.get("counter"):
        way = "none"
    S.voice = {"way": way, "out": out}


def _hand_rolls(drums, beat):
    """A snare or clap roll the way two hands play it: never faster than hands go (~14 hits a second - the 64th-note ones were
    a machine gun), and never louder than the backbeat it leads to (8 hits on top of each other came out 6 dB over the beat)."""
    out = [d for d in drums if d[1] not in ("snare", "clap")]
    for p in ("snare", "clap"):
        run, hs = [], sorted(d for d in drums if d[1] == p) + [None]
        for d in hs:
            if d is not None and (not run or d[0] - run[-1][0] < 0.3 * beat):
                run.append(d)
                continue
            if len(run) >= 4:
                keep = []
                for x in reversed(run):                                       # from the last hit back: the accent stays
                    if not keep or keep[-1][0] - x[0] >= 0.068:
                        keep.append(x)
                run = keep[::-1]
                e = max(sum(y[2] ** 2 for y in run if x[0] <= y[0] < x[0] + 0.4) for x in run)
                k = min(1.0, math.sqrt(0.9 / e)) if e > 0 else 1.0
                run = [(x[0], x[1], round(x[2] * k, 3)) + tuple(x[3:]) for x in run]
            out += run
            run = [d] if d is not None else []
    return sorted(out, key=lambda d: d[0])


def _no_bursts(drums):
    """23 Dec (variety 18; "some of them are loud way too loud"): one moment of the drums - a scratch on the snare, a crash on a
    fill - never jumps more than 2.5 dB over the beat's own loud moments. The gain at every moment, or None (nothing to do)."""
    from scipy.signal import butter, sosfilt
    x = sosfilt(butter(2, 120, "high", fs=SR, output="sos"), drums, axis=0)
    x = x + 0.6 * sosfilt(butter(1, 2000, "high", fs=SR, output="sos"), x, axis=0)   # (about how the ear weighs it)
    h, w = SR // 20, 8
    k = len(x) // h
    if k < 4 * w:
        return None
    e = (x[:k * h] ** 2).sum(1).reshape(k, h).mean(1)
    m = np.convolve(e, np.ones(w) / w, "same") + 1e-12                        # 400 ms, the way loudness is measured
    top = np.percentile(m, 90) * 10 ** 0.25
    g = np.minimum(1.0, np.sqrt(top / m))
    if g.min() > 0.98:
        return None
    g = np.array([g[max(0, i - 2):i + 3].min() for i in range(k)])
    g = np.convolve(np.pad(g, 2, "edge"), np.ones(5) / 5, "valid")
    return np.interp(np.arange(len(drums)), (np.arange(k) + 0.5) * h, g).astype(np.float32)[:, None]


def tidy_notes(S):
    """23 Dec (variety 18): the last look before it's played - measured over 660 beats, these were the slips.
      - a long note of the melody or the second melody that rubs against the chord (a semitone away) goes to the nearest note of the chord
      - two hits of one drum at the same moment are one hit; a note without a length isn't a note
      - a chord or pad note under or over what its instrument has goes to the next octave
    And his '808 slides' setting counts for every bass, not only the trap family's."""
    import instrument_book as IB
    beat, stat = S.bar_s / 4, {"tuned": 0, "doubles": 0}
    bed = sorted((n[0], n[0] + n[2], n[1]) for p in ("chords", "pad") for n in S.notes.get(p) or [])
    starts, longest = [x[0] for x in bed], max((x[1] - x[0] for x in bed), default=0.0)
    for p in ("lead", "counter"):
        new = []
        for n in S.notes.get(p) or []:
            if n[2] > 0.3 * beat:
                i = bisect.bisect_right(starts, n[0] + 0.03)
                cs = []
                while i and bed[i - 1][0] > n[0] - longest - 0.1:
                    i -= 1
                    if bed[i][1] > n[0] + 0.05:
                        cs.append(bed[i][2])
                pcs = {c % 12 for c in cs}
                if pcs and n[1] % 12 not in pcs and any((n[1] - c) % 12 in (1, 11) for c in pcs):
                    m = min((n[1] + d for d in (-1, 1, -2, 2, -3, 3) if (n[1] + d) % 12 in pcs), key=lambda m: abs(m - n[1]), default=n[1])
                    stat["tuned"] += m != n[1]
                    n = (n[0], m) + tuple(n[2:])
            new.append(n)
        S.notes[p] = new
    for p, ns in S.notes.items():
        ns = [n for n in ns or [] if n[2] > 0.025 and n[3] > 0]
        e = IB.entry(S.inst.get(p)) if p in ("chords", "pad", "double", "arp") else None
        if e and getattr(S, "v41", False):
            ns = in_the_book(ns, e)
        elif e:
            ns = [n if e["lo"] - 2 <= n[1] <= e["hi"] + 2 else (n[0], n[1] + (12 if n[1] < e["lo"] else -12)) + tuple(n[2:]) for n in ns]
        S.notes[p] = ns
    S.drums = _hand_rolls(S.drums, beat)
    octs = (getattr(S, "design", None) or {}).get("oct") or {}
    for p in ("lead", "counter"):                                             # the melodies too: this beat's octave has to exist on the instrument
        if p == "lead" and _gf_lead(S):
            continue
        e, ns, oc = IB.entry(S.inst.get(p)), S.notes.get(p), octs.get(p, 0)
        if not e or not ns:
            continue
        off = lambda o: sum(not e["lo"] - 2 <= n[1] + o <= e["hi"] + 2 for n in ns)
        if off(oc):
            best = min((oc, 0, 12, -12), key=lambda o: (off(o), abs(o - oc)))
            if best != oc:
                S.design.setdefault("oct", {})[p] = oc = best
            if off(oc):
                S.notes[p] = [n if e["lo"] - 2 <= n[1] + oc <= e["hi"] + 2 else (n[0], n[1] + (12 if n[1] + oc < e["lo"] else -12)) + tuple(n[2:]) for n in ns]
    out, last = [], {}
    for d in sorted(S.drums, key=lambda d: d[0]):
        i = last.get(d[1])
        if i is not None and d[0] - out[i][0] < 0.014:
            stat["doubles"] += 1
            if d[2] > out[i][2]:
                out[i] = (out[i][0],) + tuple(d[1:])
            continue
        last[d[1]] = len(out)
        out.append(d)
    S.drums = out
    sl = (getattr(S, "feel", None) or {}).get("slides")
    if sl and S.genre not in HEAVY and S.inst.get("bass") != "808" and S.notes.get("bass"):
        B, k = sorted(S.notes["bass"], key=lambda n: n[0]), {"none": 0, "few": 1, "many": 3}[sl]
        done = {}
        for i, n in enumerate(B):
            nx = B[i + 1] if i + 1 < len(B) else None
            blk = int(n[0] / (8 * S.bar_s))
            go = k and nx is not None and nx[1] != n[1] and abs(nx[1] - n[1]) <= 7 and nx[0] - n[0] < 1.2 * S.bar_s and n[2] > 0.15 and done.get(blk, 0) < k \
                and (int(nx[0] / S.bar_s + 0.02) != int(n[0] / S.bar_s + 0.02) or sl == "many")
            if go:
                done[blk] = done.get(blk, 0) + 1
            B[i] = tuple(n[:4]) + ((nx[1],) if go else (None,))
        S.notes["bass"] = B
    S.tidied = stat


def hook_grows(S, seed):
    """23 Dec (variety 21): the second half of a hook was the first half again, note for note, in two hooks of three - the biggest reason the listeners
    heard "flat and repetitive". Now a hook grows in its middle: a part that waited comes in, or the melody is doubled quietly an octave up. Every hook
    of the beat grows the same way (same_hooks), and none of it is loud."""
    hooks = [(b0, nb) for n, b0, nb in S.sections if n.startswith("hook") and nb >= 4]
    if not hooks:
        return
    r = random.Random(f"{seed or 1}:hook-grows")
    b0, nb = hooks[0]
    a, m, e = b0 * S.bar_s - 0.02, (b0 + nb // 2) * S.bar_s - 0.02, (b0 + nb) * S.bar_s - 0.02
    at = lambda p, lo, hi: [x for x in S.notes.get(p) or [] if lo <= x[0] < hi]
    here = [p for p in ("chords", "lead", "counter", "pad", "double", "arp") if at(p, a, e)]
    waits = [p for p in ("counter", "arp", "double", "pad") if at(p, a, m) and at(p, m, e) and p != (S.design or {}).get("hook_sound") and not (p == "arp" and (S.design or {}).get("figure"))]   # (its own sound is there from the first bar)
    can = (["enters"] * 2 if waits and len(here) >= 4 else []) + (["octave"] if at("lead", m, e) else []) + (["open"] if any(p == "hat" for t, p, _ in S.drums if m <= t < e) else [])
    if not can:
        return
    how, said = r.sample(sorted(set(can)), min(len(set(can)), 2 if r.random() < 0.6 else 1)), []
    if "enters" in can and "enters" not in how and r.random() < 0.6:
        how[0] = "enters"
    part = r.choice(waits) if waits else None
    top = ((getattr(S, "design", None) or {}).get("oct") or {}).get("lead", 0)
    import instrument_book as IB_
    L1 = at("lead", m, e)
    one_ = (IB_.entry(S.inst.get("lead")) or {}).get("voices") == 1 and S.inst.get("lead") not in SYNTH_LINES \
        and ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 27 or _gf_lead(S)   # one sax can't play two notes: no doubling with itself
    if "octave" in how and (one_ or not L1 or max(x[1] for x in L1) + 12 + top > min(98, (IB_.entry(S.inst.get("lead")) or {}).get("hi", 98) + 2)):
        how = [h for h in how if h != "octave"] or (["enters"] if waits and len(here) >= 4 else ["open"] if "open" in can else [])   # it can't play that high
    for b0, nb in hooks:
        a, m, e = b0 * S.bar_s - 0.02, (b0 + nb // 2) * S.bar_s - 0.02, (b0 + nb) * S.bar_s - 0.02
        if "enters" in how and part:
            S.notes[part] = [x for x in S.notes[part] if not a <= x[0] < m]
        if "octave" in how:
            L = [x for x in S.notes["lead"] if m <= x[0] < e]
            if L and max(x[1] for x in L) + 12 + top <= min(98, (IB_.entry(S.inst.get("lead")) or {}).get("hi", 98) + 2):
                S.notes["lead"] = sorted(S.notes["lead"] + [(x[0], x[1] + 12, x[2], round(x[3] * 0.42, 3)) + tuple(x[4:]) for x in L])
        if "open" in how:
            new = [(b * S.bar_s + 42 / 48 * S.bar_s, "ohat", 0.32) for b in range(b0 + nb // 2, b0 + nb) if b % 2]
            had = [t for t, q, _ in S.drums if q == "ohat"]
            new = [x for x in new if not any(abs(x[0] - t) < 0.12 for t in had)]
            S.drums = [n for n in S.drums if not (n[1] == "hat" and any(abs(n[0] - t) < 0.03 for t, _, _ in new))] + new
    if "enters" in how and part:
        said.append(f"the {part} waits for the second half")
    if "octave" in how:
        said.append("the melody is doubled an octave up in the second half")
    if "open" in how:
        said.append("the hats open in the second half")
    S.design["hook_grows"] = said


def same_hooks(S):
    """Every hook is Hook 1, note for note and hit for hit (a chorus is the part people know again). A longer last hook goes round again."""
    hooks = [(b0, nb) for n, b0, nb in S.sections if n.startswith("hook")]
    if len(hooks) < 2:
        S.hooks_same = 1.0 if hooks else 0.0
        return
    b1, n1 = hooks[0]
    T, e = S.bar_s, 0.03
    grab = lambda ns: [n for n in ns if b1 * T - e <= n[0] < (b1 + n1) * T - e]
    for b0, nb in hooks[1:]:
        t0, t1 = b0 * T - e, (b0 + nb) * T - e
        turns = range(0, nb, n1)

        def fill(ns):
            src = grab(ns)
            add = [(n[0] + (b0 + k - b1) * T,) + tuple(n[1:]) for k in turns for n in src]
            return sorted([n for n in ns if not t0 <= n[0] < t1] + [n for n in add if n[0] < t1], key=lambda n: n[0])
        for p in list(S.notes):
            S.notes[p] = fill(S.notes[p] or [])
        S.drums = fill(S.drums)
        if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 22:     # ... and its playing: pedal, vibrato, lifted fingers
            import touch as TOUCH
            TOUCH.carry_art(S, (b1 * T - e, (b1 + n1) * T - e), [((b0 + k - b1) * T, t1) for k in turns])
        for i in range(nb):
            if b1 + i % n1 < len(S.chords) and b0 + i < len(S.chords):
                S.chords[b0 + i] = S.chords[b1 + i % n1]
    mv = []                                                                   # the drum moments that are still there
    for m in getattr(S, "moves", None) or []:
        s_ = re.search(r"(?:at |\s)(\d+)(?:-\d+)?s", m)
        t = float(s_.group(1)) + 0.6 if s_ else None
        if t is None or not any(b0 * T <= t < (b0 + nb) * T for b0, nb in hooks[1:]):
            mv.append(m)
    S.moves = mv
    S.hook_news = []
    S.hooks_same = 1.0


def _gf_lead(S) -> bool:
    """A g-funk lead has its own place (gfunk_play.PLACE): nobody else moves it by octaves."""
    if not getattr(S, "gf", False):
        return False
    import gfunk_play as GP
    return GP.mine(S)


def in_the_book(ns, e):
    """25 Dec: every note of a chord player on his instrument. A note outside turns by whole octaves until it is inside (the chord becomes another inversion, as a
    player's hand would take it) - one octave was not enough for a pad written 14 notes too low. Two fingers never land on one key."""
    out = []
    for g in _chord_groups(ns).values():
        had = set()
        for n in sorted(g, key=lambda n: not e["lo"] <= n[1] <= e["hi"]):      # (the notes that fit stay where they are)
            m = n[1]
            while m < e["lo"] and m + 12 <= e["hi"]:
                m += 12
            while m > e["hi"] and m - 12 >= e["lo"]:
                m -= 12
            if m in had and m != n[1]:
                continue
            had.add(m)
            out.append((n[0], m) + tuple(n[2:]))
    return sorted(out, key=lambda n: (n[0], n[1]))


SEAT43 = {"jazzhop": (.4, .8), "modern west coast": (.1, .7)}                 # version 43: where in its instrument's range the melody sits. A sax or a piano sings above its low end; a west coast riff stays out of the top


def in_range(S):
    """A whole part moves by octaves into its instrument's comfortable range (note by note it would break the melody)."""
    import instrument_book as IB
    oct_ = (getattr(S, "design", None) or {}).get("oct") or {}
    moved = []
    for p in ("lead", "counter", "arp", "chords", "double", "pad"):
        ns, e = S.notes.get(p), IB.entry(S.inst.get(p))
        if not ns or not e or p == "lead" and _gf_lead(S):
            continue
        o_ = oct_.get(p, 0) if p in ("lead", "counter") else 0
        out_ = lambda w: sum(not e["lo"] <= n[1] + o_ + w <= e["hi"] for n in ns) / len(ns)
        if out_(0) > 0.15:
            w = min((0, 12, -12, 24, -24), key=lambda w: (round(out_(w), 2), abs(w)))
            if w:
                S.notes[p] = [(n[0], n[1] + w) + tuple(n[2:]) for n in ns]
                moved.append(p)
        seat = SEAT43.get((getattr(S, "design", None) or {}).get("style")) if p == "lead" and TUNE_.now() >= 43 else None
        if seat:                                                              # the beat's octave is a dice roll: not into the growl or the squeak
            lo, hi = (e["lo"] + x * (e["hi"] - e["lo"]) for x in seat)
            h = sorted(n[1] + o_ for n in S.notes[p])
            up = 12 if h[len(h) // 2] < lo else -12 if h[len(h) // 2] > hi else 0
            if up and e["lo"] <= h[0] + up and h[-1] + up <= e["hi"]:
                S.notes[p] = [(n[0], n[1] + up) + tuple(n[2:]) for n in S.notes[p]]
                moved.append(p)
    S.ranged = moved


def by_the_book(S, like=False):
    """23 Dec (variety 13, MooNxShaDoOW: "make sure we researched every instrument we have and their use cases and how we should
    play them and when"): each part is written the way instrument_book.py says its player can and would play it.
      - no more notes at once than he has hands, sticks or strings for (the top and bottom stay, doubled notes go first)
      - a wooden bar (marimba, xylophone, balafon) or a steel drum holds a long note by rolling it
      - a clavinet or muted guitar never holds a chord: it chops it into short 16ths; plucked and stabbed notes stay short
      - tubular bells play slow single strokes
    A beat like a song (like) keeps the rhythm that was measured in the song."""
    import instrument_book as IB
    beat, s16 = S.bar_s / 4, S.bar_s / 16
    done = {"thinned": 0, "rolled": 0, "chopped": 0}
    for p in ("lead", "counter", "arp", "chords", "double", "pad"):
        x = S.inst.get(p)
        ns, e = S.notes.get(p), IB.entry(x)
        if not ns or not e:
            continue
        out = []
        for t_, g_ in sorted(_chord_groups(ns).items()):
            g_ = sorted(g_, key=lambda n: n[1])
            while len(g_) > e["voices"]:
                pcs_ = [n[1] % 12 for n in g_]
                inner = range(1, len(g_) - 1)
                dup = [i for i in inner if pcs_.count(pcs_[i]) > 1]
                fifth = [i for i in inner if (g_[i][1] - g_[0][1]) % 12 == 7]
                g_.pop((dup or fifth or list(inner) or [0])[0])
                done["thinned"] += 1
            out += g_
        if x in ("clavinet", "wah_guitar") and p in ("chords", "double", "pad") and not like:
            chop = []
            for n in out:
                if n[2] < 1.4 * beat:
                    chop.append((n[0], n[1], min(n[2], 1.5 * s16), n[3]) + tuple(n[4:]))
                    continue
                k, fig = 0, ((0, 1.0), (3, 0.72), (6, 0.88), (10, 0.66), (13, 0.55))
                if (getattr(S, "design", None) or {}).get("keys"):            # version 41: every song its own chop, with touches between the notes
                    import keys as KY
                    fig = KY.CLAV[S.design["keys"]["clav"]]
                while k * s16 < n[2] - 0.5 * s16:
                    for j, v in fig:
                        if (k + j) * s16 < n[2] - 0.5 * s16:
                            chop.append((n[0] + (k + j) * s16, n[1], s16 * (1.3 if j in (0, 6) else 0.8), n[3] * v) + tuple(n[4:]))
                    k += 16
                done["chopped"] += 1
            out = chop
        elif e["hold"] == "short":
            out = [(n[0], n[1], min(n[2], 1.5 * beat), n[3]) + tuple(n[4:]) for n in out]
        if e["hold"] == "dry" and p in ("lead", "counter") and not (getattr(S, "design", None) or {}).get("pop"):   # (pop from version 49: one stroke that rings, no roll under a voice)
            step = s16 if s16 <= 0.13 else s16 / 2                            # 8-13 strokes a second
            roll = []
            for n in out:
                k = int(n[2] / step) if n[2] >= 1.4 * beat else 0
                if k < 4:
                    roll.append(n)
                    continue
                roll += [(n[0] + j * step, n[1], step * 1.1, n[3] * (1.0 if j == 0 else 0.55 + 0.25 * j / k + (0.05 if j % 2 else 0.0)))
                         + tuple(n[4:]) for j in range(k)]                      # the stroke, then a roll that swells
                done["rolled"] += 1
            out = roll
        if x == "tubular_bells":
            slow, last = [], -9.0
            for n in sorted(out):
                if n[0] - last >= 0.95 * beat:
                    slow.append(n)
                    last = n[0]
            out = slow
        S.notes[p] = sorted(out, key=lambda n: n[0])
    S.book = done


def flat_touch(S):
    """An organ key, a harpsichord or a game chip is a switch: playing harder changes (almost) nothing."""
    import instrument_book as IB
    for p in ("lead", "counter", "arp", "chords", "double", "pad"):
        ns, e = S.notes.get(p), IB.entry(S.inst.get(p))
        if ns and e and e["touch"] == "flat":
            mid = float(np.median([n[3] for n in ns]))
            S.notes[p] = [(n[0], n[1], n[2], mid + (n[3] - mid) * 0.2) + tuple(n[4:]) for n in ns]


def ghost_notes(S, seed):
    """A bass guitarist's quiet, muted notes just before the beat (the funk in it), a few per phrase."""
    if getattr(S, "gf", False):                                               # (its figure has its own small notes, and real rests)
        return
    if S.inst.get("bass") != "bass_guitar" or S.genre not in ("r&b", "pop", "hip hop", "boom bap", "g-funk"):
        return
    if TUNE_.now() >= 62 and (getattr(S, "replay", None) or {}).get("style", (S.design or {}).get("style")) == "dance pop":   # a club bass goes round the same way in every bar
        return
    rg = random.Random(((seed or 0) * 911 + 5) & 0xFFFFFFFF)
    s16, ns, add = S.bar_s / 16, sorted(S.notes.get("bass") or []), []
    for a, b in zip(ns, ns[1:]):
        if b[0] - (a[0] + a[2]) > 0.8 * s16 and b[0] - a[0] > 2 * s16 and rg.random() < 0.22:
            add.append((b[0] - s16, b[1], 0.35 * s16, 0.3 * b[3]) + tuple(b[4:]))
    S.notes["bass"] = sorted(ns + add, key=lambda n: n[0])
    S.bass_ghosts = len(add)


def named_play(S, asked):
    """24 Dec: an instrument he named is HEARD. A beat with few layers leaves some parts empty - a tuba or a third horn given such a
    part never played a note. It changes places with an unnamed player whose part is there."""
    count = {p: len(S.notes.get(p) or []) for p in ("lead", "counter", "arp", "double", "pad")}
    here = {p for p, n in count.items() if n >= 8}
    for a in asked:
        mine = [p for p in ("chords", "lead", "counter", "arp", "double", "pad") if S.inst.get(p) == a]
        if not mine or "chords" in mine or any(p in here for p in mine):
            continue
        ways = ("double", "pad", "arp") if own_job(a) == "counter" else ("counter", "arp", "double", "pad")
        q = next((p for p in ways if p in here and S.inst.get(p) not in asked), None)
        if q:
            S.inst[mine[0]], S.inst[q] = S.inst[q], a


def one_player(S):
    """24 Dec: one player has one mouth and one bow. Two notes never sound together (a slur of 40 ms is fine), and a wind player takes
    air at least every 6 seconds: the note before the breath ends a little early, however fast the line is."""
    import instrument_book as IB
    import session_player as SP
    n_ = 0
    for p in ("lead", "counter", "arp", "double", "pad"):
        x, ns = S.inst.get(p), sorted(S.notes.get(p) or [], key=lambda n: n[0])
        e = IB.entry(x)
        if not ns or not e or e["voices"] != 1 or x in SYNTH_LINES:
            continue
        out, since = [], ns[0][0]
        for i, n in enumerate(ns):
            nx = ns[i + 1][0] if i + 1 < len(ns) else None
            d = n[2]
            if nx is not None:
                gap = nx - n[0]
                if gap > 0.05:
                    d = min(d, gap + 0.04)
                if gap - d > 0.1:
                    since = nx                                                 # a rest: he has breathed
                elif SP.family(x) == "winds" and nx - since > 4.5 and (gap > 0.3 or nx - since > 6.0) and gap > 0.12:
                    d = max(0.5 * gap, min(d, gap - 0.13))
                    since, n_ = nx, n_ + 1
            out.append((n[0], n[1], d, n[3]) + tuple(n[4:]))
        S.notes[p] = out
    if S.inst.get("bass") in ("bass_guitar", "bass_pick", "upright_bass", "moog_bass", "fm_bass"):
        ns = sorted(S.notes.get("bass") or [], key=lambda n: n[0])
        for i in range(len(ns) - 1):
            gap = ns[i + 1][0] - ns[i][0]
            if gap > 0.05 and ns[i][2] > gap + 0.04:
                ns[i] = (ns[i][0], ns[i][1], gap + 0.04) + tuple(ns[i][3:])
        S.notes["bass"] = ns
    return n_


def own_floor(S):
    """23 Dec (variety 12): every player on his own floor, so they blend instead of fighting. Measured on 330 beats: the arp
    sat on the lead's notes in 37%, the counter in 18%. When a part sits within 4 semitones of the lead it moves an octave
    - up for an arp / bells, down for a counter / chords - if its instrument can play there (session_player.PLAY_RANGE).
    A flute, a sax or a trumpet is one player: a chord becomes its top note."""
    import session_player as SP
    oct_ = (getattr(S, "design", None) or {}).get("oct") or {}
    mid = lambda p: float(np.median([n[1] for n in S.notes[p]])) + (oct_.get(p, 0) if p in ("lead", "counter") else 0)
    moved, single = [], []
    for p in ("double", "counter", "arp", "chords", "pad"):
        ns = S.notes.get(p)
        x_ = S.inst.get(p)
        solo_ = x_ in SP.ONE_NOTE or ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 27 and (SP.BOOK_.entry(x_) or {}).get("voices") == 1 and x_ not in SYNTH_LINES
        if ns and solo_:
            low_ = x_ in ("tuba", "bass_bowed") and ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 27   # it plays the bottom of the chord
            tops = [(min if low_ else max)(g_, key=lambda n: n[1]) for _, g_ in sorted(_chord_groups(ns).items())]
            if len(tops) < len(ns):
                S.notes[p] = tops
                single.append(p)
    if S.notes.get("lead"):
        L_ = mid("lead")
        for p, ways in (("counter", (-12, 12)), ("arp", (12, -12)), ("chords", (-12,))):
            ns = S.notes.get(p)
            if not ns or not S.inst.get(p) or abs(mid(p) - L_) > 4:
                continue
            lo, hi = SP.play_range(S.inst[p])
            o_ = oct_.get(p, 0) if p == "counter" else 0
            for w in ways:
                if lo <= min(n[1] for n in ns) + w + o_ and max(n[1] for n in ns) + w + o_ <= hi and not (p == "chords" and min(n[1] for n in ns) + w < 48):
                    S.notes[p] = [(n[0], n[1] + w) + tuple(n[2:]) for n in ns]
                    moved.append(p)
                    break
    S.floors = {"moved": moved, "one_note": single}


def session_band(S, seed, loose, k_vel=1.0):
    """23 Dec (variety 12, MooNxShaDoOW: "make that apply for every instrument make ours authentic and give session player more
    control to make it feel human"): the players hear each other and shape what they play.
      - they LISTEN: while the lead is busy the others play softer; when it rests they come forward and answer
      - a melody has a SHAPE: it grows toward the phrase's highest note and eases off at its end, whose last note is let go
      - a line that comes back is not a copy: each return is played a little differently
      - time DRIFTS the way people drift (slowly, a whole chord together), on top of the small slips
      - a pianist's chord sings on top, its inner notes softer; held chords lift for a breath instead of ringing nonstop
    The Mixer's 'Human feel' (tight / natural / loose) scales it. Same seed = same playing."""
    rb = random.Random(((seed or 0) * 7727 + 101) & 0xFFFFFFFF)
    beat = S.bar_s / 4
    lead = sorted(n[0] for n in S.notes.get("lead") or [])
    lead_bars = {int(t / S.bar_s) for t in lead}
    count = lambda a, z: bisect.bisect_left(lead, z) - bisect.bisect_left(lead, a)
    k = 0.6 + 0.4 * k_vel
    stat = {"stepped_back": 0, "answered": 0, "phrases": 0, "breaths": 0}
    for part in ("lead", "counter", "arp", "chords", "double", "pad"):
        inst, notes = S.inst.get(part), S.notes.get(part) or []
        if not inst or not notes:
            continue
        fam, held = _sp_family(inst), _held(inst)
        ns = sorted(notes, key=lambda n: (n[0], n[1]))
        walk, x = [], 0.0                                                      # this player's own slow drift, a step per beat
        for _ in range(int(S.bar_s * S.n_bars / beat) + 8):
            x = 0.82 * x + rb.gauss(0.0, 0.3)
            walk.append(max(-1.0, min(1.0, x)))
        lz_ = loose * (__import__("session_player").by_hand(inst, S.genre) if getattr(S, "v43", False) else 1.0)
        drift = lambda t: walk[min(len(walk) - 1, max(0, int(t / beat)))] * lz_ * 0.8
        gain, cut = {}, {}
        if part in ("lead", "counter"):                                       # phrases: a gap of a beat starts a new one
            phr = [[0]]
            for i in range(1, len(ns)):
                (phr.append([i]) if ns[i][0] - (ns[i - 1][0] + ns[i - 1][2]) > 0.75 * beat or ns[i][0] - ns[phr[-1][0]][0] > 2 * S.bar_s
                 else phr[-1].append(i))
            seen = {}
            for ph in phr:
                if len(ph) < 3:
                    continue
                stat["phrases"] += 1
                top = max(range(len(ph)), key=lambda q: ns[ph[q]][1])
                key_ = tuple(ns[i][1] for i in ph)
                back = seen[key_] = seen.get(key_, -1) + 1                    # how many times he has played it already
                lift = (0.0, -0.06, 0.05, -0.03)[back % 4] * k
                lean = rb.choice(range(len(ph))) if back else None            # a return leans on another note
                for q, i in enumerate(ph):
                    up = q / top if q <= top and top else (1.0 if q == top else 1.0 - (q - top) / max(1, len(ph) - 1 - top))
                    gain[i] = 1.0 + k * (0.16 * up - 0.09) + lift + (0.08 * k if q == lean else 0.0)
                if not held:
                    cut[ph[-1]] = rb.uniform(0.75, 0.95)                      # the last note is let go
        groups = _chord_groups(ns) if part == "chords" and fam == "keys" else {}
        voice = {}
        for g_ in groups.values():
            if len(g_) > 2:
                o_ = sorted(g_, key=lambda n: n[1])
                for n in o_[1:-1]:
                    voice[id(n)] = 1.0 - 0.12 * k
                voice[id(o_[-1])] = 1.0 + 0.06 * k
        out = []
        for i, n in enumerate(ns):
            t, m, d, v = n[0], n[1], n[2], n[3]
            v *= gain.get(i, 1.0) * voice.get(id(n), 1.0)
            if part != "lead" and int(t / S.bar_s) in lead_bars | {b + 1 for b in lead_bars}:
                c_ = count(t - 0.25 * beat, t + 1.5 * beat)
                if c_ >= 3:
                    v, stat["stepped_back"] = v * (1.0 - 0.15 * k), stat["stepped_back"] + 1
                elif c_ == 0:
                    v, stat["answered"] = v * (1.0 + 0.07 * k), stat["answered"] + 1
            d *= cut.get(i, 1.0)
            if held and part in ("chords", "pad", "double") and d >= 0.9 * S.bar_s and int((t + d) / S.bar_s + 0.1) % 2 == 0:
                d, stat["breaths"] = d - beat * (0.3 + 0.5 * walk[int(t / beat) % len(walk)] ** 2), stat["breaths"] + 1
            out.append((max(0.0, t + drift(t)), m, max(0.05, d), max(0.08, min(1.0, v))) + tuple(n[4:]))
        S.notes[part] = sorted(out, key=lambda n: n[0])
    S.band = stat


def humanize(S, seed):
    """The Session Player (22 Dec, MooNxShaDoOW: "make our instruments sound believable and natural - as if a human
    played them as intended ... act like real artists would, with knowledge and references, true to each genre").
    His knowledge lives in session_player.py (TECHNIQUE per kind of instrument, GENRE_FEEL per genre, with sources).
      - held sounds (strings, choir, organ, winds, the g-funk whistle, pads) play their lines LEGATO; winds breathe
      - a guitar's chord is strummed; a piano's is rolled by a few ms and touched lighter than a mouse would draw it
      - the genre places the notes: drill / trap / rage / pop sit on the grid; boom bap, lo-fi, r&b, g-funk lay back
        behind it (and the counter / arp swing with the drums); how hard he plays is the genre's touch
      - every note a little different in time and strength, a phrase starts with a little more weight
    Seeded by the beat, so a re-play is identical."""
    import session_player as SP
    rh = random.Random(((seed or 0) * 40503 + 11) & 0xFFFFFFFF)
    F = SP.feel(S.genre, _own_feel(S))
    S.v4 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 4
    S.v5 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 5
    S.v6 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 6
    S.v7 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 7   # the rebuilt modelled instruments
    S.v41 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 41   # the winds put right
    S.v12 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 12   # the bass breathes (render: mix + release)
    S.v43 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 43   # notes speak on time, slurs, held notes held; machines stay machines
    S.v14 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 14   # verses you can hear, hooks that lift
    S.v16 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 16   # its own timekeeper, level sections, room for a voice
    S.v25 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 25   # beds and melody a step back, no box
    S.v32 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 32   # its own percussion (oneoff.py)
    if S.v32:
        S.oneoff = (S.replay or {}).get("oneoff")
    S.v30 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 30   # fuller, not louder (density.py)
    S.v29 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 29   # each genre's own part volumes
    S.v13 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 13   # played by the instrument book
    S.v8 = ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 8   # the instruments keep their air (render)
    if S.v6:                                                                  # the mood he asked for shapes how it's played
        F, S.moods = SP.with_mood(F, " ".join(__import__("mood").said(getattr(S, "words", ""))) if ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 68 else re.sub(r"(?i)\bromantic\b", " ", getattr(S, "words", "") or ""))   # (older beats never knew "romantic")
    hum_ = (getattr(S, "feel", None) or {}).get("player") if S.v4 else None      # his Mixer: Human feel
    k_loose, k_late, k_vel = {"tight": (0.4, 0.5, 0.6), "loose": (1.8, 1.4, 1.4)}.get(hum_, (1.0, 1.0, 1.0))
    late, loose = F["late_ms"] / 1000.0 * k_late, F["loose_ms"] / 1000.0 * k_loose
    vc, vs = F["vel"][0], F["vel"][1] * k_vel
    S.player_mode = hum_ or "natural"
    beat = S.bar_s / 4
    step16 = S.bar_s / 16
    swing_ = float(getattr(S, "swing", 0.0) or 0.0) if F.get("swing") else 0.0
    for part in ("lead", "counter", "arp", "chords", "double", "pad"):
        inst, notes = S.inst.get(part), S.notes.get(part) or []
        if not inst or not notes:
            continue
        held = _held(inst)
        T = SP.technique(inst)
        out = sorted(notes, key=lambda n: (n[0], n[1]))
        if swing_ > 0 and part in ("counter", "arp"):                       # the counter / arp swing WITH the drums
            new = []
            for n in out:
                k_ = n[0] / step16
                if abs(k_ - round(k_)) < 0.02 and int(round(k_)) % 2 == 1:     # an unswung off-16th
                    n = (n[0] + swing_ * step16 * 0.5,) + tuple(n[1:])
                new.append(n)
            out = sorted(new, key=lambda n: (n[0], n[1]))
        stab_ = S.v4 and F.get("staccato", 1.0) < 1.0 and SP.family(inst) == "synth_lead"   # rage: short stabs, never legato
        if (held or T.get("legato")) and part in ("lead", "counter", "arp") and not stab_:
            # legato: each note sustains until the next one starts (a phrase ends at a gap of more than 2 beats)
            starts = sorted({n[0] for n in out})
            nxt = {t: (starts[i + 1] if i + 1 < len(starts) else None) for i, t in enumerate(starts)}
            new = []
            for n in out:
                t, m, d, v = n[0], n[1], n[2], n[3]
                t2 = nxt.get(t)
                if S.v41 and inst in HITTERS and d <= 2.2 * step16 and (t2 is None or t2 - t >= 1.5 * step16) and not gfunk_on(S):
                    d = max(d, 0.6 * step16)                                  # a hit is a hit: it isn't pulled to the next note
                elif t2 is not None and t2 - t <= 2 * beat + 0.05:
                    d = max(d, (t2 - t) * 1.02)                                # a hair of overlap: no gap between bow strokes
                else:
                    d = max(d, beat)                                          # a phrase's last note rings at least a beat
                new.append((t, m, d, v) + tuple(n[4:]))
            out = new
            if T.get("breath_every_s"):                                       # a wind player has to breathe
                new, run0 = [], None
                for i, n in enumerate(out):
                    t, m, d, v = n[0], n[1], n[2], n[3]
                    nx = out[i + 1] if i + 1 < len(out) else None
                    if run0 is None:
                        run0 = t
                    if nx is not None and nx[0] - t <= d + 0.02:              # joined to the next note
                        if nx[0] - run0 >= T["breath_every_s"] and d > 3 * T["breath_s"]:
                            d = nx[0] - t - T["breath_s"]                     # ... until he needs air: a breath before the next
                            run0 = None
                    else:
                        run0 = None
                    new.append((t, m, d, v) + tuple(n[4:]))
                out = new
        if F.get("staccato", 1.0) < 1.0 and SP.family(inst) in ("synth_lead",) and part in ("lead", "counter", "chords"):
            out = [(n[0], n[1], max(0.06, n[2] * F["staccato"]), n[3]) + tuple(n[4:]) for n in out]   # short decay stabs
        if S.v41 and part in ("chords", "pad", "double") and inst in GUITARS:
            new = []                                                          # the hand goes down on the beat and up between, whether it plays or not
            for t, g_ in sorted(_chord_groups(out).items()):
                g_ = sorted(g_, key=lambda n: n[1])
                if len(g_) > 1:
                    down = int(round(t / step16)) % 2 == 0
                    step = rh.uniform(0.006, 0.014) if S.bpm / max(1, int(round(S.bpm / S.felt))) >= 86 else rh.uniform(0.010, 0.020)
                    order = g_ if down else g_[::-1][:4]
                    g_ = [(n[0] + i * step, n[1], max(0.05, n[2] - i * step), n[3] * (1.0 if down else 0.8) * (1 - 0.03 * i)) + tuple(n[4:]) for i, n in enumerate(order)]
                new += g_
            out = new
        elif part == "chords" and inst in GUITARS:
            groups = _chord_groups(out)
            new, k = [], 0
            for t, g_ in sorted(groups.items()):
                g_ = sorted(g_, key=lambda n: n[1])
                if len(g_) > 1:
                    down = k % 2 == 0
                    k += 1
                    step = rh.uniform(0.015, 0.025)
                    order = g_ if down else g_[::-1]
                    g_ = [(n[0] + i * step, n[1], max(0.05, n[2] - i * step), n[3] * (1.0 if down else 0.85) * (1 - 0.03 * i)) + tuple(n[4:])
                          for i, n in enumerate(order)]
                new += g_
            out = new
        elif part == "chords" and not held:
            groups = _chord_groups(out)
            new = []
            lo_, hi_ = T.get("roll_ms") or (2, 6)
            for t, g_ in sorted(groups.items()):
                g_ = sorted(g_, key=lambda n: n[1])
                step = rh.uniform(lo_, hi_) / 1000.0 if len(g_) > 1 else 0.0
                new += [(n[0] + i * step, n[1], n[2], n[3]) + tuple(n[4:]) for i, n in enumerate(g_)]
            out = new
        if part in ("lead", "counter", "arp", "chords", "double", "pad"):
            prev_t, new = None, []
            vscale = T.get("vel_scale", 1.0)
            hand_ = SP.by_hand(inst, S.genre) if S.v43 else 1.0
            for n in out:
                t, v = n[0], n[3]
                gap = prev_t is None or t - prev_t > S.bar_s / 2
                prev_t = t
                lz = loose * (0.5 if part in ("chords", "pad", "double") else 1.0) * hand_
                dt = late + rh.uniform(-lz, lz)
                v = vc + (v - 0.55) * 0.85                                    # the genre's touch (section dynamics kept)
                v = v * vscale * rh.uniform(1 - vs * hand_, 1 + vs * hand_) * (1.06 if gap and part in ("lead", "counter", "arp") else 1.0)
                new.append((max(0.0, t + dt), n[1], n[2], max(0.08, min(1.0, v))) + tuple(n[4:]))
            out = new
        S.notes[part] = sorted(out, key=lambda n: n[0])
    if S.v12:
        session_band(S, seed, loose, k_vel)
    if S.v13:
        flat_touch(S)
        ghost_notes(S, seed)
    if getattr(S, "v5", False):
        bass_player(S, F, rh, late, loose, vc, vs)
        world_players(S, rh)
    guitar_lines(S, rh)
    player_art(S, F, rh)
    S.design = dict(getattr(S, "design", None) or {})
    sh_ = {k_: dict(v_) for k_, v_ in (S.design.get("shape") or {}).items()}
    for p_ in ("lead", "counter", "arp", "chords"):
        x_ = S.inst.get(p_)
        if not x_:
            continue
        if (_held(x_) or SP.technique(x_).get("legato")) and not (getattr(S, "v4", False) and F.get("staccato", 1.0) < 1.0
                                                                  and SP.family(x_) == "synth_lead"):
            if p_ != "chords":                                                # a bow / breath swells in - no click
                sh_.setdefault(p_, {"att": 0.0, "len": 1.0})
                sh_[p_]["att"] = max(sh_[p_].get("att", 0.0), 0.012)
                sh_[p_]["len"] = max(sh_[p_].get("len", 1.0), 1.0)          # (and never cut back into chops)
        elif F.get("soft_att") and SP.family(x_) in ("keys", "mallets", "synth_lead", "guitar"):
            sh_.setdefault(p_, {"att": 0.0, "len": 1.0})                      # drill's piano swells in; plugg's soft-attack bells
            sh_[p_]["att"] = max(sh_[p_].get("att", 0.0), F["soft_att"])
    S.design["shape"] = sh_
    S.player_feel = {"genre": S.genre, "late_ms": F["late_ms"], "swing": swing_, "wow": F.get("wow", 0),
                     "families": sorted({SP.family(S.inst.get(p_)) for p_ in ("chords", "lead", "counter", "pad", "double", "arp")
                                         if SP.family(S.inst.get(p_))}),
                     "colour": {k_: list(v_) for k_, v_ in (F.get("colour") or {}).items()}}
    S.human = True


def gfunk_on(S) -> bool:
    """A g-funk beat of version 41 or later (gfunk.py), not a remix and not one of the other styles."""
    import gfunk
    r_ = getattr(S, "replay", None) or {}
    return gfunk.on(S.genre, r_.get("variety"), getattr(S, "remix", False), r_.get("style") or "")


def player_art(S, F, rh):
    """Per-note techniques the renderer performs (S.art[part][onset]): the g-funk whistle's glide, a sax's scoop into a
    phrase, delayed vibrato and the bow / breath swell on long notes, lo-fi tape wow."""
    import session_player as SP
    S.art = dict(getattr(S, "art", None) or {})
    beat = S.bar_s / 4
    wow = float(F.get("wow", 0) or 0)
    pedal_ = []                                                               # where the harmony changes (a pianist re-pedals)
    prev_set = None
    for t_, g_ in sorted(_chord_groups(S.notes.get("chords") or []).items()):
        set_ = frozenset(n[1] % 12 for n in g_)
        if prev_set is not None and set_ != prev_set:
            pedal_.append(t_)
        prev_set = set_
    for part in ("lead", "counter", "arp", "chords", "double", "pad"):
        inst, notes = S.inst.get(part), S.notes.get(part) or []
        if not inst or not notes:
            continue
        fam, T = SP.family(inst), SP.technique(inst)
        art = dict(S.art.get(part) or {})
        ns = sorted(notes, key=lambda n: n[0])
        own_slide_ = inst in ("gfunk_whistle", "talkbox") and gfunk_on(S)
        if own_slide_ and inst == "gfunk_whistle":
            import gfunk_voice as GFV_
            S.design = dict(getattr(S, "design", None) or {})
            if not S.design.get("whistle"):                                   # its knobs and its player's hand: once a beat, unlike the last beats'
                S.design["whistle"] = GFV_.design(S.seed, getattr(S, "alt", 0), (S.replay or {}).get("recent"))
        for i, n in enumerate(ns):
            t, m, d = n[0], n[1], n[2]
            a = dict(art.get(round(t, 3)) or {})
            prev = ns[i - 1] if i else None
            joined = prev is not None and prev[0] + prev[2] >= t - 0.02 and part != "chords"
            if own_slide_:
                pass                                                          # version 41: these two slide by themselves - once is enough
            elif T.get("glide_ms") and joined and prev[1] != m and abs(prev[1] - m) <= 12:
                a["glide"] = (prev[1] - m, T["glide_ms"])                     # mono legato: it glides, never snaps
            elif T.get("scoop") and inst in SP.SAX_LIKE and not joined and d >= beat and part in ("lead", "counter") and rh.random() < (0.18 if S.v41 else 0.4):
                a["glide"] = (-rh.uniform(0.35, 1.0), rh.uniform(45, 90)) if S.v41 else (-1.0, 70)   # a sax / trumpet scoops up into a phrase
            if S.v41 and fam == "winds" and not own_slide_ and part in ("lead", "counter"):
                nx_ = ns[i + 1][0] if i + 1 < len(ns) else 9e9
                if inst in FALLERS and 0.5 * beat <= d and nx_ - t - d > beat and "glide" not in a and rh.random() < 0.3:
                    a["fall"] = (rh.uniform(2, 4.5), min(0.24, 0.45 * d))      # the lip lets go
                elif d >= 0.8 and inst not in ("clarinet", "saxello", "french_horn", "horn", "tuba") and "vib" not in a and rh.random() < 0.45:
                    a["vib"] = {"after": 0.5 * d, "depth": 0.06 if "flute" in inst else 0.16, "rate": rh.uniform(4.7, 5.5)}
            elif T.get("vib_after") and part in ("lead", "counter") and d >= T["vib_after"] + 0.35 and "vib" not in a:
                a["vib"] = {"after": T["vib_after"], "depth": 0.14 if fam == "winds" else 0.10, "rate": 5.4 if fam == "winds" else 5.8}
            if T.get("swell") and d >= max(0.8, 2 * beat) and part != "pad":
                a["swell"] = True                                             # the bow / breath grows into the note and eases off
            if int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 57 and (T.get("swell") or fam == "winds") and d >= 0.35 and part != "pad" and not own_slide_:
                a["swell"] = _breath(S, part, t, m, d)
            if wow and fam in ("keys", "guitar", "mallets", "winds"):
                a["wow"] = (wow, rh.uniform(0.0, 6.28))                       # tape: a slow drift of a few cents
            if getattr(S, "v4", False):
                if fam in ("strings", "winds", "choir") or inst in ("ney", "duduk", "harmonica"):
                    a["tune"] = max(-6.0, min(6.0, rh.gauss(0.0, 3.0)))       # a bow / breath / voice is never exactly in tune
                if getattr(S, "v5", False) and inst in DAMPED_MALLETS and pedal_ and part != "pad":
                    up_ = next((c_ for c_ in pedal_ if c_ > t + d * 0.98 + 0.02), None)   # the vibraphone / celesta pedal
                    if up_ is not None:
                        a["cut"] = min(a.get("cut", 9e9), up_ + 0.05 - t)
                if getattr(S, "v5", False) and inst in SLIDERS and prev is not None and part in ("lead", "counter") \
                        and 1 <= abs(prev[1] - m) <= 2 and t - prev[0] <= beat + 0.05 and "glide" not in a and rh.random() < 0.4:
                    a["glide"] = (prev[1] - m, 80)                            # oud / qanun / ney / duduk slide into the note
                if getattr(S, "v13", False) and inst in ("sitar", "theremin", "koto", "trombone") and prev is not None and part in ("lead", "counter") \
                        and 1 <= abs(prev[1] - m) <= {"sitar": 7, "theremin": 12, "koto": 2}.get(inst, 4) and t - prev[0] <= 2 * beat + 0.05 \
                        and "glide" not in a and (inst == "theremin" or rh.random() < 0.5):
                    a["glide"] = (prev[1] - m, 160 if inst in ("sitar", "theremin") else 90)   # the sitar's meend, a slide trombone
                if fam == "keys" and pedal_ and not ((getattr(S, "design", None) or {}).get("short") and part in ("chords", "lead")):   # (short stabs: no pedal)
                    up_ = next((c_ for c_ in pedal_ if c_ > t + d * 0.98 + 0.02), None)   # the pedal lifts as the harmony moves
                    if up_ is not None:
                        a["cut"] = min(a.get("cut", 9e9), up_ + 0.03 - t)
                        a["damp"] = True                                      # the dampers come down (+ the key's own release)
            if a:
                art[round(t, 3)] = a
        if getattr(S, "v43", False) and part in ("lead", "counter") and fam in ("winds", "strings"):
            SP.slurs(ns, art, random.Random(f"{S.seed or 1}:{part}:slurs"), fam == "strings")
        if art:
            S.art[part] = art


# ---------------------------------------------------------------- the producer's freedom with the drums
FREE_WORDS = ("special", "experimental", "creative", "crazy", "switch up", "switch-up", "switchups", "wild", "unique",
              "different", "free", "surprise", "bouncy", "weird", "hard switch")


def drum_moves(S, rng, freedom):
    """The producer 'plays' with the drums where a beat needs it: a few deliberate moments, each on a phrase
    boundary, never on a hook's downbeat, never in the first phrase of verse 1 (the rapper needs the groove settled).
    freedom 0 = strict loops, 1 = a couple of moments (default), 2 = a special beat (3-6 moments)."""
    if freedom <= 0:
        return []
    beat = S.bar_s / 4
    pf = max(1, int(round(S.bpm / S.felt)))
    half = S.genre in ("drill", "trap", "phonk", "plugg", "rage")
    phr = []                                                                   # (section, kind, start, end) per 4-felt-bar phrase
    for name, b0, nb in S.sections:
        kind = name.rstrip("0123456789")
        for k in range(max(1, nb // (4 * pf))):
            a = (b0 + k * 4 * pf) * S.bar_s
            phr.append((name, kind, k, a, a + 4 * pf * S.bar_s))
    ok_end = [p for p in phr if p[1] in ("verse", "hook", "bridge") and not (p[0] == "verse1" and p[2] == 0)]
    ok_whole = [p for p in ok_end if not (p[1] == "hook" and p[0] == "hook1")]
    catalog = ["stop", "stutter", "fill", "perc", "kickless", "hats32" if half else "halftime", "flip"]
    if "house" in str((getattr(S, "design", None) or {}).get("style") or ""):
        catalog = ["fill"]                                                    # a dance floor never loses its feet: no half time, no shifted kick (its drops come from rests.py)
    if __import__("gfunk").counts(S):                                         # version 41: g-funk's snare stays on 2 and 4 and its kick where it is - no half time, no shifted kick
        catalog = [c for c in catalog if c not in ("halftime", "flip")]
    if (getattr(S, "design", None) or {}).get("pop"):                         # version 49: pop's drums stay where they are
        catalog = ["stop", "fill", "perc"]
    catalog = DP.moments(S, catalog)                                          # drill and phonk have their own (version 41)
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 and S.genre in ("trap", "rage", "plugg") and not ((S.replay or {}).get("follow") or {}).get("like"):
        catalog = ["stop"]                                                    # the rest of its turns: trap_family.TURNS
    n = rng.randint(1, 2) if freedom == 1 else rng.randint(3, 6)
    moves, used = [], set()
    for _ in range(n * 3):
        if len(moves) >= n:
            break
        m = rng.choice([c for c in catalog if sum(1 for x in moves if x.split()[0] in c[:5]) == 0] or catalog)
        pool = ok_end if m in ("stop", "stutter", "fill") else ok_whole
        if not pool:
            continue
        p = rng.choice(pool)
        if p[3] in used or (m in ("kickless", "halftime", "flip") and p[1] == "hook" and p[2] == 0):
            continue
        used.add(p[3])                                                       # one moment per phrase
        name, kind, k, a, e = p
        last = e - beat                                                        # the phrase's last beat
        nxt_hook = any(abs(b0 * S.bar_s - e) < 1e-3 and n_.startswith("hook") for n_, b0, _ in S.sections)
        if m == "stop" and not nxt_hook:                                       # everything cuts for 1 beat, then slams back
            S.drums = [d for d in S.drums if not (last <= d[0] < e)]
            S.notes["bass"] = [(t, mi, (last - t) if t < last < t + d else d, v, None if t < last < t + d else sl)
                               for t, mi, d, v, sl in S.notes["bass"] if not (last <= t < e)]
            cg_ = (getattr(S, "design", None) or {}).get("groove") or {}
            if cg_.get("crash_sound") is None:
                S.drums.append((e, "crash", 0.7))
            elif cg_.get("crash") != "none":                                   # variety 27
                S.drums.append((e, "crash", 0.4))
            moves.append(f"beat-stop at {last:.0f}s")
        elif m == "stutter":                                                   # snare stutter rolling into the next phrase
            S.drums = [d for d in S.drums if not (last + beat / 2 <= d[0] < e and d[1] in ("snare", "clap"))]
            for i in range(8):
                S.drums.append((last + beat / 2 + i * beat / 16, "snare", 0.35 + 0.07 * i))
            moves.append(f"snare stutter at {last:.0f}s")
        elif m == "fill":                                                      # rim/perc fill over the last 2 beats
            S.drums = [d for d in S.drums if not (e - 2 * beat <= d[0] < e and d[1] in ("hat", "ohat"))]
            for i in range(8):
                S.drums.append((e - 2 * beat + i * beat / 4, "rim" if i % 3 else "perc", 0.5 + 0.05 * i))
            moves.append(f"perc fill at {e - 2 * beat:.0f}s")
        elif m == "perc":                                                      # a percussion layer joins for a phrase
            for b in range(int(round((e - a) / beat))):
                S.drums.append((a + b * beat + beat * 0.75, "perc", 0.45))
                if b % 2:
                    S.drums.append((a + b * beat + beat * 0.5, "rim", 0.4))
            moves.append(f"perc layer {a:.0f}-{e:.0f}s")
        elif m == "kickless":                                                  # the first half of a phrase without kick + 808
            mid = a + (e - a) / 2
            S.drums = [d for d in S.drums if not (a <= d[0] < mid and d[1] == "kick")]
            S.notes["bass"] = [x for x in S.notes["bass"] if not (a <= x[0] < mid)]
            moves.append(f"kick + 808 drop {a:.0f}-{mid:.0f}s")
        elif m == "hats32":                                                    # a 32nd-note hat run with a velocity swell
            seg0 = e - 2 * beat
            S.drums = [d for d in S.drums if not (seg0 <= d[0] < e and d[1] == "hat")]
            for i in range(16):
                S.drums.append((seg0 + i * beat / 8, "hat", 0.3 + 0.03 * i))
            moves.append(f"32nd hat run at {seg0:.0f}s")
        elif m == "halftime":                                                  # the snare moves to beat 3: a half-time switch
            S.drums = [d for d in S.drums if not (a <= d[0] < e and d[1] in ("snare", "clap"))]
            t = a
            while t < e - 1e-6:
                S.drums.append((t + 2 * beat, "snare", 1.0))
                t += S.bar_s
            moves.append(f"half-time switch {a:.0f}-{e:.0f}s")
        elif m == "flip":                                                      # kicks shift a 16th late: the pattern flips
            sh = beat / 4
            S.drums = [(t + sh, p_, v) if (a + beat <= t < e and p_ == "kick" and ((t - a) / beat) % 1 < 0.01) else (t, p_, v)
                       for t, p_, v in S.drums]
            moves.append(f"kick flip {a:.0f}-{e:.0f}s")
    S.drums.sort(key=lambda d: d[0])
    return moves


@TUNE_.of_its_time
def dna_review(S):
    """Does the beat carry its genre's defining traits (genre_dna.py `checks`)? [(ok, text)]"""
    D = getattr(S, "dna", None) or GD.dna(S.genre)
    out = []
    bar = S.bar_s
    snares = [(t % (2 * bar)) / bar * 48 for t, p, v in S.drums if p == "snare" and v >= 0.3]   # (ghost notes aren't the backbeat)
    hats = [(t % bar) / bar * 48 for t, p, _ in S.drums if p == "hat"]
    for c in D.get("checks", []):
        if c == "style_snares":                                               # a style (styles.py): its backbeat, where it belongs
            sn_ = D.get("snare") or {}
            want_ = [x for x in sn_.get("bar1") or ()] + [48 + x for x in sn_.get("bar2") or ()]
            n_ = sum(1 for x in snares if any(abs(x - w_) < 1.2 for w_ in want_))
            out.append((n_ >= 0.6 * max(1, len(snares)), f"the {D.get('style')} snares ({len(want_)} in two bars)"))
        elif c == "tresillo_hats":
            on = sum(1 for h in hats if min(abs(h - x) for x in TRESILLO) < 0.6)
            out.append((on >= 0.5 * max(1, len(hats)), f"drill hats on the 3+3+2 grid ({on * 100 // max(1, len(hats))}%)"))
        elif c == "drill_snares":
            b1 = sum(1 for x in snares if abs(x - 24) < 1)
            b2 = sum(1 for x in snares if abs(x - 84) < 1)
            out.append((b1 > 0 and b2 > 0, f"snare on 3 in bar 1 and late on 4 in bar 2 ({b1}/{b2} hits)"))
        elif c == "slides_per_8":
            sl = sum(1 for n in S.notes["bass"] if n[4] is not None)
            per8 = sl / max(1, S.n_bars / 8)
            out.append((0.6 <= per8 <= 3.5, f"808 slides: {per8:.1f} per 8 bars (into key notes, not every note)"))
        elif c == "small_motif":
            pf = max(1, int(round(S.bpm / S.felt)))
            n = len(S.hook_motif)
            out.append((n <= 6, f"hook motif of {n} notes per {pf * 2 if pf > 1 else 2} bars, gaps left for the rapper"))
        elif c == "halftime_snare":
            h3 = sum(1 for x in snares if abs(x % 48 - 24) < 1)
            out.append((h3 >= 0.6 * max(1, len(snares)), "half-time: snare/clap on beat 3"))
        elif c == "hat_rolls":
            dense = sum(1 for a, b in zip(sorted(hats), sorted(hats)[1:]) if 0 < b - a <= 2.1)
            if (getattr(S, "feel", None) or {}).get("hat_rolls") == "off" or (getattr(S, "feel", None) or {}).get("drums") == "strict":
                out.append((True, "no hi-hat rolls: your Mixer choice"))
            else:
                out.append((dense > (8 if (getattr(S, "design", None) or {}).get("groove") else 20), "hi-hat rolls and triplet bursts"))
        elif c == "crash_phrases":
            cr = sum(1 for _, p, _ in S.drums if p == "crash")
            out.append((cr >= (3 if (getattr(S, "design", None) or {}).get("groove") else 6), f"crashes mark the 4-bar sections ({cr})"))
        elif c == "kick_808":
            kt = [t for t, p, _ in S.drums if p == "kick"]
            on = sum(1 for n in S.notes["bass"] if any(abs(n[0] - k) < 0.03 for k in kt))
            out.append((on >= 0.6 * max(1, len(S.notes["bass"])), f"the {'808' if S.inst.get('bass') == '808' else 'bass'} hits with the kick"))
        elif c in ("cowbell_lead", "supersaw_lead", "whistle_lead"):
            want = {"cowbell_lead": "cowbell808", "supersaw_lead": "supersaw_lead", "whistle_lead": "gfunk_whistle"}[c]
            got = S.inst.get("lead")
            if got != want and his_pick(S, "lead", got):                       # 20 Dec: HIS lead (his sound / the Mixer /
                out.append((True, f"signature lead: your choice ({shown(got, tag=False)}) instead of {want}"))   # a swap) - not a fault
            elif got != want and ((getattr(S, "replay", None) or {}).get("variety", 1) or 1) >= 13:   # 23 Dec: the signature takes turns
                out.append((True, f"lead: {shown(got)} this time (the {want} takes turns, so beats don't all sound alike)"))
            elif (getattr(S, "design", None) or {}).get("riff"):              # version 49: named is not enough, it has to carry the hooks
                import genre_ways as GW_
                n_ = GW_.carried(S)
                out.append((n_ >= .9, f"the cowbell carries the tune ({n_ * 100:.0f}% of the hooks' bars)"))
            else:
                out.append((got == want, f"signature lead: {want}" + ("" if got == want else f" (got {shown(got)})")))
        elif c == "sparse_hats":
            per_bar = len(hats) / max(1, S.n_bars)
            out.append((per_bar <= 7.5, f"sparse hats ({per_bar:.1f} per bar)"))
        elif c == "beat_skips":
            out.append((getattr(S, "skips", 0) > 0, f"beat skips ({getattr(S, 'skips', 0)})"))
        elif c == "backbeat_2_4":
            bb = sum(1 for x in snares if abs(x % 48 - 12) < 1 or abs(x % 48 - 36) < 1)
            out.append((bb >= 0.6 * max(1, len(snares)), "snare on 2 and 4"))
        elif c == "swing":
            out.append((D.get("swing", 0) >= 0.1, f"swung 16ths ({50 + D.get('swing', 0) * (25 if TUNE_.now() >= 41 else 50):.0f}%)"))
        elif c == "extended_chords":
            out.append((D.get("chord_ext", 0) >= 7, f"{D.get('chord_ext')}th chords"))
    S.dna_ok = sum(1 for o, _ in out if o), len(out)
    return [(o, "genre DNA - " + t) for o, t in out]


def GF_ok_(S, seconds):
    import gfunk
    return gfunk.intro_ok(S, seconds)


def producer_review(S):
    """The producer checks the beat against PRODUCER_KNOWLEDGE before it is played. Returns [(ok, rule)]."""
    out = []
    names = [n for n, _, _ in S.sections]
    pf = max(1, int(round(S.bpm / S.felt)))
    if "together" in (getattr(S, "design", None) or {}):
        out.append(__import__("together").check(S))
    if not getattr(S, "remix", False):   # a remix keeps the SONG's structure - these are rules for new beats
        outro = ([nb for n, _, nb in S.sections if n == "outro"] or [0])[0] / pf * (240 / S.felt)
        club_ = (getattr(S, "form_plan", None) or {}).get("kind") == "club"   # (version 48: a form for DJs is held against what that form is)
        if not club_:
            out.append((outro <= 17.5, f"short outro ({outro:.0f}s)" if outro else "no outro (your rule)" if (getattr(S, "rules", None) or {}).get("outro") is False else "no outro"))
        intro = S.sections[0][2] / pf * (240 / S.felt)
        R_ = getattr(S, "rules", None) or {}                                 # his own song rules (the Mixer) are the rule here
        if getattr(S, "form", None) == "song":                               # Follow it closely: the SONG's layout is the rule
            out.append((True, f"the song's own layout (Follow it closely): {sum(n.startswith('hook') for n in names)} hooks, Hook 1 at {S.hook1}s"))
        elif club_:
            out += __import__("club_form").review(S)
        elif (getattr(S, "form_plan", None) or {}).get("kind") in ("no hook", "hook first"):   # version 49: held against what that form is
            out += __import__("genre_ways").review(S)
        elif R_.get("hooks") is not None or R_.get("intro") is False:
            out.append((True, f"your rules: {sum(n.startswith('hook') for n in names)} hooks"
                        + (", no intro" if R_.get("intro") is False else f", Hook 1 at {S.hook1}s")))
        else:
            out.append(((intro <= 16.0 or getattr(S, "gf", False) and GF_ok_(S, intro)) and S.hook1 >= 30, f"intro {intro:.0f}s, Hook 1 at {S.hook1}s (30 s - 1:00)"))
            out.append((sum(n.startswith("hook") for n in names) >= 2, f"{sum(n.startswith('hook') for n in names)} hooks"))
        if getattr(S, "form", None):
            out.append((True, f"song shape: {S.form} - {FORM_SHAPES.get(S.form, '') or __import__('genre_ways').SHAPES.get(S.form, '') or (CLUB_SHAPE if club_ else '') or ('the layout of the linked song (Follow it closely)' if S.form == 'song' else '')}"
                        + (" -> made a 2-hook beat: one long open verse 3 for the voice after Hook 2, the layers rotate every 8 bars"
                           if getattr(S, "two_hooks", False) else "")))
        de_ = getattr(S, "design", None)
        if de_:
            room_ = {0.6: "small", 0.7: "tight", 0.8: "tight", 1.0: "normal", 1.3: "wide"}.get(de_.get("space"), "normal")
            hr_ = {"light": ", light quarter-note hats in the verses", "soft8": ", soft 8th hats in the verses"}.get(de_.get("hats"), "")
            if de_.get("bass_line") and S.inst.get("bass") == "808":
                out.append((True, f"808 line: verses {BASS_LINES[de_['bass_line']]}; hooks {BASS_LINES[de_.get('bass_line_hook') or de_['bass_line']]}; "
                                  "it steps back while the melody is busy and answers when it rests"))
            out.append((True, f"sound design: {(CHORD_STYLES.get(de_['chords']) or KEYS_SAY.get(de_['chords']) or (de_['chords'],))[0]}{hr_}, arp {de_['arp']}, {room_} room, "
                              f"colours " + ", ".join(f"{p} {t}" for p, t in de_["tone"].items() if S.inst.get(p))))
    # silence check: any gap > 2 beats with nothing playing (except the planned pre-hook drop)
    # sound coverage: a held chord / pad / 808 fills the time it rings (onsets alone called sustained chords "gaps")
    iv = sorted([(t, t + 0.15) for t, *_ in S.drums] + [(n[0], n[0] + n[2]) for k in S.notes for n in S.notes[k]])
    beat = 60.0 / S.bpm
    hooks_t = [b0 * S.bar_s for n, b0, _ in S.sections if n.startswith("hook")]
    intro_end = S.sections[1][1] * S.bar_s if len(S.sections) > 1 else 0.0
    outro_t = S.sections[-1][1] * S.bar_s
    S.gaps, reach = [], None
    for a, b in iv:
        if reach is not None and a - reach > 2.2 * beat and intro_end <= reach < outro_t and not any(abs(a - h) < 0.05 for h in hooks_t):
            S.gaps.append((round(reach, 1), round(a - reach, 2)))
        reach = b if reach is None else max(reach, b)
    gaps = S.gaps
    out.append((not gaps, "no dead air" if not gaps else f"{len(gaps)} gap(s) over 2 beats"))
    def _n_in(name_):
        sec_ = next(((b0 * S.bar_s, (b0 + nb) * S.bar_s) for n_, b0, nb in S.sections if n_ == name_), None)
        return 0 if not sec_ else sum(1 for k in ("chords", "lead", "counter", "pad", "double", "arp") if any(sec_[0] <= n[0] < sec_[1] for n in S.notes[k]))
    lay_ = (getattr(S, "dna", None) or {}).get("layers") or {"hook": 5, "verse": 3}
    h1n, v1n = _n_in("hook1"), _n_in("verse1")
    if getattr(S, "remix", False):   # under a singer the lead + counter-melody stay out of the sung bars
        lay_ = {"hook": max(3, lay_["hook"] - 2), "verse": max(2, lay_["verse"] - 1)}
        h1n = max(_n_in(n_) for n_, _, _ in S.sections if n_.startswith("hook")) if any(n_.startswith("hook") for n_, _, _ in S.sections) else h1n
    if getattr(S, "featured", None):   # a swap: the named instruments lead, the extras add colour
        try:
            import genre_instruments as gi_
            nm_ = lambda xs: [gi_.NAMES.get(i, i) for i in xs]
        except Exception:
            nm_ = list
        rep_ = getattr(S, "replaced", None) or []
        if rep_:
            line_ = "the original's parts, swapped by sound: " + "; ".join(f"{o} -> {n}" for o, n, _ in rep_)
            if S.inst.get("lead") in S.featured and S.inst.get("lead") != S.inst.get("chords"):
                line_ += f"; the lead -> {nm_([S.inst['lead']])[0]}"
        else:
            line_ = f"featured: {', '.join(nm_(S.featured))}; extras: {', '.join(nm_(S.extras)) or 'none'}"
        out.append((h1n >= 2 and v1n >= 1, f"{line_} ({h1n} part(s) in the hook, {v1n} in verse 1, + the song's own drums and bass)"))
    elif getattr(S, "form", "") == "no hook":                                 # version 49
        out.append((v1n >= 2, f"layers: {v1n} melodic instruments take turns in verse 1 (+ drums and bass), no hook to save them for"))
    elif getattr(S, "density", None):                                         # 22 Dec (variety 11): the team's own density
        out.append((h1n >= 1 or v1n >= 1, f"layers: {h1n} melodic instrument(s) in the hook, {v1n} in verse 1 - the team's "
                                          f"'{S.density}' arrangement for this beat (+ drums and bass)"))
    elif not any(n_.startswith("hook") for n_, _, _ in S.sections):           # his rule: no hook at all
        out.append((v1n >= min(3, lay_["verse"]), f"rich: {v1n} melodic instruments in verse 1, no hook (your rule)"))
    else:
        out.append((h1n >= min(lay_["hook"], 5) and v1n >= min(3, lay_["verse"]),
                    f"rich: {h1n} melodic instruments in the hook, {v1n} in verse 1 (+ drums and bass; target {lay_['hook']}/{lay_['verse']})"))
    v1 = [n for n, b0, nb in S.sections if n.startswith("verse")]
    out.append((len(v1) < 2 or True, "verse 2 adds a layer (evolves)"))
    out.append((True, "drums loop in 2-bar patterns; rolls/fills only at phrase ends; 808 follows the kick"))
    out += dna_review(S)
    out += __import__("genre_ways").checks(S)                                 # version 49 (nothing for any other beat)
    out += __import__("gfunk").report(S)                                      # version 41: a new g-funk beat held against what g-funk is, in plain words (nothing for any other beat)
    out += __import__("rnbpop").report(S)                                     # version 49: the same for plain pop
    mv = getattr(S, "moves", [])
    out.append((True, f"producer's drum moments ({['strict', 'normal', 'special'][getattr(S, 'freedom', 1)]}): " + ("; ".join(mv) if mv else "none")))
    return out


# ---------------------------------------------------------------- rendering
def _reverb_ir(seconds, rng):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.stack([np.random.default_rng(rng.randrange(1 << 30)).standard_normal(n) for _ in range(2)], 1)
    ir *= np.exp(-6.9 * t / seconds)[:, None]
    k = 6
    ir = np.stack([np.convolve(ir[:, c], np.ones(k) / k, mode="same") for c in (0, 1)], 1)   # softer, darker tail
    ir[: int(0.012 * SR)] = 0                                                            # pre-delay
    return (ir / np.sqrt(np.sum(ir ** 2))).astype(np.float32)


def _conv(x, ir):
    """Reverb: x (stereo) through ir (stereo), channel by channel. Overlap-add (18 Dec): the same result as one giant
    FFT padded to a power of two, ~6x faster on a 3:30 beat."""
    try:
        from scipy.signal import oaconvolve
        return oaconvolve(x, ir, mode="full", axes=0)[:len(x)].astype(np.float32)
    except Exception:
        n = len(x) + len(ir) - 1
        nf = 1 << (n - 1).bit_length()
        out = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nf) * np.fft.rfft(ir[:, c], nf), nf)[:len(x)] for c in (0, 1)], 1)
        return out.astype(np.float32)


def _onepole(x, fc, kind="lp"):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    z = np.zeros(x.shape[1], np.float32)
    # vectorised enough: process in blocks with lfilter-like loop would be slow - use scipy when present
    try:
        from hush import lfilter
        y = lfilter([1 - a], [1, -a], x, axis=0).astype(np.float32)
    except Exception:
        for i in range(len(x)):
            z = (1 - a) * x[i] + a * z
            y[i] = z
    return y if kind == "lp" else (x - y)


def both_ears(y, most):
    """A recorded note that leans to one side by more than `most` dB (a celesta with the microphone at its low end): turned back, the note itself unchanged.
    25 Dec, MooNxShaDoOW: "make sure sound support headsets so no left channel only sound" - alone in an intro such a note was 12 dB louder in one ear."""
    if y is None or getattr(y, "ndim", 1) != 2 or not len(y):
        return y
    h = 441                                                                   # looked at every 10 ms, over 90 ms: the strike and the ring of one note can sit on different sides
    k = -(-len(y) // h)
    e = np.add.reduceat(np.asarray(y, np.float64) ** 2, np.arange(0, len(y), h), axis=0)
    c = np.cumsum(np.vstack([np.zeros((5, 2)), e, np.zeros((4, 2))]), axis=0)
    e = (c[9:] - np.vstack([np.zeros((1, 2)), c[:-10]]) if k > 1 else e)[:k] + 1e-14
    lean = 10 * np.log10(e[:, 0] / e[:, 1])
    if np.abs(lean).max() <= most:
        return y
    want = 10 ** (np.clip(lean, -most, most) / 10)                            # the same loudness, shared out again
    r = e.sum(1) / (1 + want)
    g = np.sqrt(np.stack([r * want / e[:, 0], r / e[:, 1]], 1)).clip(0, 4)
    at, n = (np.arange(k) + .5) * h, np.arange(len(y))
    aim = np.stack([r * want, r], 1)
    g = np.where(aim - g ** 2 * e > .02 * e.sum(1, keepdims=True), 1.0, g)
    out = y * np.stack([np.interp(n, at, g[:, 0]), np.interp(n, at, g[:, 1])], 1)
    miss = aim - g ** 2 * e                            # next to nothing on one side: there is nothing to turn up, so it gets some of the other
    if (miss > .02 * e.sum(1, keepdims=True)).any():
        c = np.sqrt(np.maximum(0, miss) / e[:, ::-1])
        out = out + y[:, ::-1] * np.stack([np.interp(n, at, c[:, 0]), np.interp(n, at, c[:, 1])], 1)
    return out.astype(np.float32)


def _side_by_side(x, pan):
    """Version 66: a part stands where it was put. A grand piano is recorded with its low strings on the left and leaned 1.4 dB that way in a beat without drums and bass, an acoustic guitar 6 dB."""
    return _lean(x, math.cos((pan + 1) * math.pi / 4) ** 2 / max(1e-6, math.sin((pan + 1) * math.pi / 4) ** 2))


def _keeps_sides(S):
    """Version 66: whatever opens or widens a part keeps its place between left and right. Older beats and remixes stay as they were."""
    return int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 66 and not getattr(S, "remix", False)


def _sides(x):
    """How much power is on the left for every one on the right."""
    e = np.mean(np.asarray(x, np.float64) ** 2, axis=0)
    return e[0] / e[1] if min(e) > 1e-12 else 1.0


def _lean(x, want):
    """x with this much power on the left for every one on the right."""
    e = np.mean(np.asarray(x, np.float64) ** 2, axis=0)
    if min(e) <= 1e-12:
        return x
    k = min(2.0, max(.5, (want * e[1] / e[0]) ** .5))                         # (at most 6 dB between the sides)
    g = np.array([k, 1.0]) * ((e[0] + e[1]) / (k * k * e[0] + e[1])) ** .5    # as loud as before
    return (x * g).astype(np.float32)


def _place(buf, y, t, pan=0.0):
    i = int(round(t * SR))
    if i >= len(buf) or y is None:
        return
    if i < 0:
        y = y[-i:]
        i = 0
    n = min(len(y), len(buf) - i)
    g = np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * math.sqrt(2)
    buf[i:i + n] += y[:n] * g[None, :]


def HAT_BOOST(S):
    """Hats are the fingerprint of drill/trap/phonk/rage/plugg: +3 dB there, +2 dB more under a singer (a remix) -
    the team's listening model didn't hear them as trap hats at the old level."""
    return 1.0   # MooNxShaDoOW 17 Dec: the +3/+5 dB hat boost (made for the listening model) was the clicking he hated


CRASHES = ("real_a", "real_b", "real_c", "real_d")   # recorded crash cymbals (Karoryfer Swirly Drums, CC0), one cymbal from soft and dark to big and deep
GENRE_HAT = {"trap": 0.6, "r&b": 0.55, "plugg": 0.6, "drill": 0.7, "rage": 0.8, "phonk": 0.75, "g-funk": 0.7,
             "boom bap": 0.55, "lo-fi": 0.55, "hip hop": 0.65}   # MooNxShaDoOW 17 Dec: 'hats carry the whole beat' - they sit UNDER it   # (no boosts: MooNxShaDoOW 17 Dec - the hats were the clicking he heard in every genre)
# each genre's OWN hat: (share of a recorded hat, which recorded hat, low-pass Hz, attack ms, closed-hat decay s).
# Recorded hats from Karoryfer Big Rusty (CC0): 'real_shank' / 'real_tip' / 'real_chick' (foot) / 'real_loose', and the
# 'break' / 'break_dusty' kit hats. Measured with the click ear: trap 25 -> 6 dB, r&b 7.5 -> 4.3 ticks/s
HAT_TONE = {
    "trap":     (0.85, "real_shank", 6500.0, 2.0, 0.040),  # a natural shank 'tss' (only a little of the kit's crisp hat)
    "drill":    (0.85, "real_tip", 6500.0, 2.5, 0.045),    # tight stick-tip hat for the tresillo
    "rage":     (0.5, "real_tip", 8000.0, 1.5, 0.030),     # bright and fast
    "plugg":    (0.6, "real_chick", 5500.0, 3.0, 0.070),   # soft foot 'chick' - plugg's hats are few and quiet
    "phonk":    (0.6, "real_loose", 6000.0, 2.0, 0.040),   # loose, dirty, dark
    "boom bap": (0.7, "break_dusty", 6500.0, 1.5, 0.045),  # the dusty break hat
    "lo-fi":    (0.8, "break_dusty", 5000.0, 3.0, 0.050),  # soft and dusty
    "hip hop":  (0.8, "real_shank", 6000.0, 2.5, 0.040),   # 19 Dec: the clean break hat at 7 kHz ticked (3 of 4 hip hop beats
                                                           # 'sharp clicky', 27-31 dB) - now the soft shank 'tss' that fixed trap
    "g-funk":   (0.7, "real_loose", 6500.0, 2.5, 0.050),   # loose, laid-back West Coast hat
    "r&b":      (0.85, "real_chick", 5500.0, 3.0, 0.060),  # soft, shaker-like
    "_":        (0.6, "break", 7000.0, 1.5, 0.040),
}
GENRE_CLAP = {"trap": 1.12}  # trap: the clap on 3 hits harder


# ---------------------------------------------------------------- aim at the genre's references (MooNxShaDoOW 17 Dec: 'head
# whatever way the Head of Quality is going - he has his references'): the mix BALANCE moves toward the median of the
# genre's reference songs (logs/genre_library.json) - bass share, width, punch - within safe limits. MooNxShaDoOW's own
# tunings stay: hats under the beat, no clicks, no echo, the gentle r&b hook (none of them is touched here).
REF_LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", "genre_library.json")
_REF_CACHE = {}


def ref_targets(genre):
    """The genre's reference medians {bass, width, punch_db, lufs, high} (needs 5+ measured songs), else {}."""
    if genre in _REF_CACHE:
        return _REF_CACHE[genre]
    out = {}
    try:
        with open(REF_LIB, encoding="utf-8") as fh:
            refs = (json.load(fh).get(genre) or {}).get("refs") or []
        ok_ = [r for r in refs if not r.get("skip") and not r.get("outlier")]
        # the FULL songs (MooNxShaDoOW 18 Dec, "was loud"): the beat-only measurements lose mid-range with the vocals, so
        # their bass share reads 8-23 points high (drill 0.59 -> 0.82) and pushed every beat boomy and loud. The finished
        # record is what the beat must sit like; the beat-only fingerprints stay for the genre ear only.
        P = [r["profile"] for r in ok_ if r.get("profile")]
        if len(P) >= 5:
            for k in ("bass", "width", "punch_db", "lufs", "high"):   # high: the genre's own top end (19 Dec: trap 2.4%, lo-fi 0.4%)
                v = [p[k] for p in P if isinstance(p.get(k), (int, float))]
                if v:
                    out[k] = float(np.median(v))
    except Exception:
        out = {}
    _REF_CACHE[genre] = out
    return out


def _easy_length(n):
    """The longest length up to n made of twos, threes and fives: a transform of any other length can take ten times as long."""
    best, a = 1, 1
    while a <= n:
        b = a
        while b <= n:
            c = b
            while c * 2 <= n:
                c *= 2
            best, b = max(best, c), b * 3
        a *= 5
    return best


def _mix_read(drums, bass, melody, only="", easy=False):
    """bass share, width and punch of a mix - the same reading as trackcheck.mix_profile. only: just that one of the three, the rest isn't worked out.
    easy (version 49): the low end is read over a length the computer is quick with, at most a few seconds less."""
    st = drums + bass + melody
    m, sd = st.mean(1), (st[:, 0] - st[:, 1]) / 2
    if only == "width":
        return {"width": float(np.sqrt(np.mean(sd ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9))}
    if only != "punch_db":
        seg = m[SR * 10: SR * 150] if len(m) > SR * 40 else m
        seg = seg[:_easy_length(len(seg))] if easy and len(seg) else seg
        X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        fr = np.fft.rfftfreq(len(seg), 1 / SR)
        tot = X.sum() + 1e-12
        share = float(X[(fr >= 20) & (fr < 120)].sum() / tot)
        if only == "bass":
            return {"bass": share}
    w = SR // 4
    k = len(m[: SR * 150]) // w
    blk = m[: k * w].reshape(k, w)
    rms = np.sqrt((blk ** 2).mean(1)) + 1e-9
    loud = rms > np.percentile(rms, 30)
    punch = float(np.median(20 * np.log10(np.abs(blk).max(1)[loud] / rms[loud]))) if loud.any() else 0.0
    return {"punch_db": punch} if only else {
        "bass": share, "width": float(np.sqrt(np.mean(sd ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9)), "punch_db": punch}


def made_808(S, own=None):
    """The 808 built for this beat, or None when he chose one: his own sound, the Mixer's 808 list, or a per-beat change."""
    d = (getattr(S, "design", None) or {}).get("bass808")
    if not d or (own or {}).get("808") or getattr(S, "remix", False):
        return None
    w = ((getattr(S, "prefs", None) or {}).get("inst") or {}).get("808") or {}
    if any(_wnum(x) != 1 for x in w.values()) or (getattr(S, "mix_edit", None) or {}).get("sample_808"):
        return None
    return d


def _holds(S) -> dict:
    """Version 41: a slide that ends where the note ends is never heard to arrive. -> {onset: (how long it slides, how long it stays there)}, in seconds:
    a step or two is quick, an octave takes its time; where the next note takes the new pitch over, it needn't wait."""
    if not getattr(S, "v41", False) or getattr(S, "remix", False):
        return {}
    ns, out = sorted(S.notes.get("bass") or [], key=lambda n: n[0]), {}
    for i, (t, m, d, _v, to) in enumerate(ns):
        if to is None or d < 0.12:
            continue
        nx = ns[i + 1] if i + 1 < len(ns) else None
        g = min(max(0.06, 0.05 + 0.012 * abs(to - m)), 0.2, 0.35 * d)
        over = nx is not None and nx[1] == to and nx[0] - t - d < 0.05
        out[round(t, 3)] = (g, 0.0 if over else min(0.35 * d, 3 * S.bar_s / 16))
    return out


def _stroke(x, v, low=False):
    """One hit of a hand drum: a soft one is a touch that hardly rings, a hard one a short slap, what lies between is the open tone. low: a big dull drum."""
    x = np.asarray(x, np.float32)
    if low:
        x = np.interp(np.arange(0, len(x) - 1, 0.78), np.arange(len(x)), x).astype(np.float32)
        x = _onepole(x[:, None], 2200.0, "lp")[:, 0]
    tt = np.arange(len(x)) / SR
    if v < 0.3:
        return (_onepole(x[:, None], 2600.0, "lp")[:, 0] * np.exp(-tt / 0.03)).astype(np.float32)
    if v > 0.6 and not low:
        return ((x + 0.5 * (x - _onepole(x[:, None], 1800.0, "lp")[:, 0])) * np.exp(-tt / 0.07)).astype(np.float32)
    return x


def _under(S, played, slides):
    """The clean low note under a bass that isn't an 808 (version 41): it fades when the string fades, slides when the finger slides, and a muted stroke has none."""
    out, s16 = [], S.bar_s / 16
    for t, m, d, v, a, to, y, came in played:
        if y is None or d < 0.5 * s16 or len(y) < 2048:
            continue
        n, hop = min(len(y), int((d + 0.04) * SR)), 256
        e = np.abs(y[:n]).max(axis=1)
        k = max(1, n // hop)
        e = e[:k * hop].reshape(k, hop).max(axis=1)
        e = np.convolve(np.pad(e, 3, mode="edge"), np.ones(7) / 7, "valid")   # (40 ms: louder than one swing of the string)
        e = np.interp(np.arange(n), np.arange(k) * hop + hop / 2, np.minimum(1.0, e / (float(e[:max(4, k // 3)].max()) + 1e-9)))
        tt = np.arange(n) / SR
        if S.inst.get("bass") in ("bass_guitar", "upright_bass", "bass_pick", "bass_picked", "contrabass"):
            e = np.minimum(e, 10 ** (-9.0 * np.maximum(0.0, tt - 0.03) / 0.5 / 20))
        semi = np.zeros(n)
        if a and a.get("glide"):
            semi += a["glide"][0] * np.clip(1.0 - tt / max(1e-3, a["glide"][1] / 1000.0), 0.0, 1.0) ** 2
        elif came:
            semi += came * np.clip(1.0 - tt / 0.05, 0.0, 1.0)
        if to is not None and slides.get(round(t, 3)):
            g_, h_ = slides[round(t, 3)]
            semi += (to - m) * np.clip((tt - (d - h_ - g_)) / g_, 0.0, 1.0)
        f = 440.0 * 2 ** ((m - 69) / 12)
        while f > 110.0:
            f /= 2
        x = np.sin(2 * np.pi * np.cumsum(f * 2 ** (semi / 12.0)) / SR) * e * np.minimum(1.0, tt / 0.006) * np.minimum(1.0, (n / SR - tt) / 0.03) * v
        out.append((t, x.astype(np.float32)))
    return out


def _slide_out(y, d, semis, how=None):
    """The end of a note bends into the next one (semis away) - drill's slides on a bass that isn't an 808."""
    n = len(y)
    g = int((how[0] if how else min(0.18, d * 0.4)) * SR)
    e = min(n, int((d - (how[1] if how else 0.0)) * SR))
    if g < 64 or e <= g:
        return y
    ramp = np.concatenate([np.zeros(e - g), np.linspace(0, 1, g), np.ones(n - e)])
    pos = np.cumsum(2 ** (semis * ramp / 12.0))
    pos = pos[pos < n - 1]
    out = np.stack([np.interp(pos, np.arange(n), y[:, c]) for c in range(y.shape[1])], 1).astype(np.float32)
    f = min(len(out), int(0.02 * SR))
    out[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
    return out


def _hand(y, v, vmid, fam, has_bright, rng):
    """No two notes alike (variety 12): blown, bowed or struck harder an instrument gets brighter, not just louder (keys and
    guitars already do), and the same note twice in a row is never the same sample twice. Around the part's own middle, so
    its tone stays what it was."""
    if len(y) < 256:
        return y
    tilt = rng.uniform(-0.07, 0.07)
    if not has_bright:
        tilt += {"winds": 1.1, "strings": 0.8, "choir": 0.8, "synth_lead": 0.5, "organ": 0.0}.get(fam, 0.5) * (v - vmid)
    tilt = max(-0.4, min(0.35, tilt))
    return (y + (y - _onepole(y, 1800.0, "lp")) * tilt).astype(np.float32)


def _touch_808(y, m, d, v, slide):
    """Each 808 note has its own touch (variety 12), so a line never sounds like one sample repeated: a hard note opens bright,
    a soft one is round; the tone closes while it rings, the way a real bass string does; a short note is a pluck that
    dies away, not a chopped hum."""
    x = y[:, None]
    dark = _onepole(_onepole(x, 90.0 + 60.0 * v, "lp"), 420.0, "lp")[:, 0]
    tt = np.arange(len(y), dtype=np.float32) / SR
    ring = 0.09 + 0.35 * max(0.0, min(1.0, (v - 0.55) / 0.45))
    open_ = np.exp(-tt / ring) * (0.55 + 0.45 * v) + 0.25
    if slide is not None:
        open_ = np.maximum(open_, 0.7)                                        # a slide has to be heard
    lvl = float(np.sqrt(np.mean(y ** 2))) / (float(np.sqrt(np.mean(dark ** 2))) + 1e-9)
    out = dark * min(lvl, 1.6) + (y - dark) * np.minimum(1.0, open_)
    if slide is None and d < 0.45:
        out = out * np.exp(-tt / max(0.10, 0.9 * d))
    return out.astype(np.float32)


def _make_room(bass, melody, tm_, deep=0.45):
    """The 808 and the instruments share the space (variety 12). Below ~160 Hz the instruments step back only WHILE the 808
    sounds; above ~180 Hz the 808 steps back while they play and comes forward when they rest."""
    w = int(0.05 * SR)
    lev = lambda x: np.sqrt(np.maximum(_movavg(x.mean(1) ** 2, w), 0.0)).astype(np.float32)
    norm = lambda e: np.clip(e / (float(np.percentile(e, 90)) + 1e-9), 0.0, 1.0)
    room = (0.7 * norm(lev(bass)))[:, None].astype(np.float32)
    low = lambda x: _onepole(_onepole(x, 160.0, "lp"), 160.0, "lp")
    thin = lambda x: (x + (_onepole(_onepole(x, 120.0, "hp"), 120.0, "hp") - x) * room).astype(np.float32)   # (toward its
    out = {k: thin(x) for k, x in (tm_ or {}).items()}                        # high-passed self: a real cut, not a phase shift)
    mel_ = thin(melody)
    ub = bass - _onepole(_onepole(bass, 180.0, "lp"), 180.0, "lp")
    busy = norm(lev(melody - low(melody)))[:, None].astype(np.float32)
    return (bass - ub * deep * busy).astype(np.float32), mel_, out


def _k_weight(x):
    """Mono sound as the loudness meter hears it (ITU BS.1770: a lift over 1.5 kHz, the deep lows left out)."""
    from hush import lfilter
    A, w, al = 10 ** (4.0 / 40), 2 * np.pi * 1681.97 / SR, 0.0
    al, c, r = np.sin(w) / (2 * 0.7072), np.cos(w), 2 * np.sqrt(A)
    al = np.sin(w) / (2 * 0.7072)
    b = np.array([A * ((A + 1) + (A - 1) * c + r * al), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r * al)])
    a = np.array([(A + 1) - (A - 1) * c + r * al, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r * al])
    y = lfilter(b / a[0], a / a[0], np.asarray(x, float))
    w = 2 * np.pi * 38.135 / SR
    al, c = np.sin(w) / (2 * 0.5003), np.cos(w)
    b, a = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2]), np.array([1 + al, -2 * c, 1 - al])
    return lfilter(b / a[0], a / a[0], y)


HOOK_OVER_VERSE = 1.5     # dB: a hook is fuller, not louder (his beats: 4 to 6.5 - "some of them are way too loud")


def _even_sections(S, drums, bass, melody):
    """23 Dec (variety 16, MooNxShaDoOW: "the way they lift shouldn't mean they must be loud"): the drums and the bass keep one level through
    the whole beat; only the melodic parts are set per section, so a hook with twice the parts sits 1.5 dB over the verses instead of 5."""
    n = min(len(drums), len(melody), len(bass))
    m, r = _k_weight(melody[:n].mean(1)), _k_weight((drums[:n] + bass[:n]).mean(1))
    secs = [(k.rstrip("0123456789"), int(b0 * S.bar_s * SR), min(n, int((b0 + nb) * S.bar_s * SR))) for k, b0, nb in S.sections]
    pw = lambda a, b, g: float(np.mean((r[a:b] + g * m[a:b]) ** 2)) + 1e-12
    vs = [(a, b) for k, a, b in secs if k == "verse" and b > a] or [(a, b) for k, a, b in secs if k == "hook" and b > a]
    if not vs:
        return melody
    ref = 10 * np.log10(np.mean([pw(a, b, 1.0) for a, b in vs]))
    g = np.ones(len(melody), np.float32)
    S.even = {}
    for i, (k, a, b) in enumerate(secs):
        if b <= a:
            continue
        want = ref + {"hook": HOOK_OVER_VERSE, "verse": 0.0, "bridge": 0.0}.get(k, 0.0)
        have = 10 * np.log10(pw(a, b, 1.0))
        if k in ("intro", "outro", "bridge") and have < want:                 # quiet parts may stay quieter, they just don't fall away
            want = max(have, want - (3.0 if k == "bridge" else 5.0))
        lo, hi = 10 ** (-3.5 / 20), 10 ** (3.0 / 20)
        x = 1.0
        for _ in range(18):                                                   # the melody's level that gives this section its loudness
            x = (lo * hi) ** 0.5
            if 10 * np.log10(pw(a, b, x)) > want:
                hi = x
            else:
                lo = x
        g[a:b] = x
        S.even[f"{k}{i}"] = round(20 * float(np.log10(x)), 1)
    g = _movavg(g, int(0.12 * SR)).astype(np.float32)
    return (melody * g[:, None]).astype(np.float32)


def _voice_pocket(S, melody):
    """Room for a voice in the sound too: the middle of the melodic parts steps back about 3 dB between 700 Hz and 4 kHz, where words are
    understood; the sides stay, so the beat sounds as wide and as full as before."""
    mid, side = (melody[:, 0] + melody[:, 1]) / 2, (melody[:, 0] - melody[:, 1]) / 2
    band = _onepole(_onepole(mid[:, None], 700.0, "hp"), 4000.0, "lp")[:, 0]
    mid = mid - 0.38 * band
    return np.stack([mid + side, mid - side], 1).astype(np.float32)


def _lift_hooks(S, drums, bass, melody):
    """The producer's last move on the mix (variety 14): mastering takes 2-3 dB off the step from verse to hook, so if the mix itself
    lifts less than 4.5 dB (3 dB in the smooth genres), the verses come down for it - 2.5 dB at most. None = no need."""
    if (getattr(S, "feel", None) or {}).get("hook_drop") == "off" and S.genre not in SMOOTH_GENRES:
        want = 3.0
    else:
        want = 3.0 if S.genre in SMOOTH_GENRES else 4.5
    mix = (drums + bass + melody).mean(1)
    pw = {"hook": [], "verse": []}
    for name, b0, nb in S.sections:
        for k in pw:
            if name.startswith(k):
                pw[k].append(mix[int(b0 * S.bar_s * SR):int((b0 + nb) * S.bar_s * SR)])
    if not pw["hook"] or not pw["verse"]:
        return None
    db = lambda v: 10 * np.log10(float(np.mean(np.concatenate(v) ** 2)) + 1e-12)
    have = db(pw["hook"]) - db(pw["verse"])
    cut = min(2.5, max(0.0, want - have))
    S.lift_note = {"mix": round(have, 1), "verses_down": round(cut, 1)}
    if cut < 0.2:
        return None
    g = np.ones(len(mix), np.float32)
    for name, b0, nb in S.sections:
        if name.startswith("verse"):
            g[int(b0 * S.bar_s * SR):int((b0 + nb) * S.bar_s * SR)] = 10 ** (-cut / 20)
    return _movavg(g, int(0.12 * SR)).astype(np.float32)


def _bass_on(S, n):
    """The samples of the bars where the bass plays (a mask), or None when that's nearly the whole song or almost nothing."""
    on = np.zeros(n, bool)
    for b in {int(x[0] / S.bar_s + 1e-6) for x in S.notes.get("bass") or []}:
        on[int(b * S.bar_s * SR):int((b + 1) * S.bar_s * SR)] = True
    return on if n and on.sum() > 20 * SR and on.mean() < 0.98 else None


HOUSE_STYLES = ("house", "deep house", "tech house", "afro house")


# Version 43. The sides of all melody parts were raised together until the beat was as wide as its record: an already wide organ lost 6 dB on one speaker. Now each part
# has a limit (dB it may lose in mono), counted as it ends up: _voice_pocket takes some of its middle and the master's filter chains raise the sides by 1.2.
SIDE_TILT = [-2.0] * 5 + [-1.0, -0.5] + [0.0] * 4 + [1.0] + [2.0] * 7         # dB on the sides, per band of aims.BANDS
MONO_LOSS = {"lead": 0.9}
MONO_LOSS_REST = 3.6                                                           # (with its share of the room)
MASTER_SIDES = 1.22
SIDE_ROOM = 1.25


def _mono_safe(S, mel, room=None, seen=None):
    """Every part's sides (a little more of them high up than low down) to where it could just take 2 dB more: wide ones come in, narrow ones
    open. Read from 300 Hz up, what one small speaker plays of it, with the part's own share
    of the room (room). aim_at_refs then moves them all together to the width of the beat's record. Returns how far up that may go.
    seen: what was read the last time this beat was mixed - a part that hasn't changed since isn't measured again."""
    import aims as AIMS
    for k, x in mel.items():
        if float(np.abs(x[:, 0] - x[:, 1]).max()) < 1e-6:
            continue
        m_, s_ = x.mean(1), AIMS.shape((x[:, :1] - x[:, 1:]) / 2, SIDE_TILT, SR)[:, 0]
        def read(y):                                                          # the power of its middle and of its sides, as they leave the master
            y = _voice_pocket(S, y) if getattr(S, "v16", False) else y
            y = _onepole(_onepole(y, 300.0, "hp"), 300.0, "hp")
            return float(np.mean((y[:, 0] + y[:, 1]) ** 2)), float(np.mean((y[:, 0] - y[:, 1]) ** 2)) * MASTER_SIDES ** 2
        x = np.stack([m_ + s_, m_ - s_], 1).astype(np.float32)
        same = (k, hashlib.blake2b(x).digest()) if seen is not None else None
        if same is not None and same in seen:
            mid, side, wet = seen[same]
        else:
            mid, side = read(x)
            wet = None if side < 1e-9 or mid < 1e-12 else read(room(k, x).astype(np.float32))[1] if room else 0.0
            if same is not None:
                seen[same] = mid, side, wet
        if wet is None:
            continue
        most = (10 ** (MONO_LOSS.get(k, MONO_LOSS_REST) / 10) - 1) * mid / SIDE_ROOM ** 2
        g = min(2.6, math.sqrt(max(0.1 * most, most - wet) / side))
        was = mel[k]
        mel[k] = np.stack([m_ + s_ * g, m_ - s_ * g], 1).astype(np.float32)
        if _keeps_sides(S):                                                   # opened up, but no further to one ear than it was: 0.7 dB to the right became 2.6
            mel[k] = _lean(mel[k], _sides(was))
    return SIDE_ROOM


def _bass_manners(S, drums, bass, melody):
    """Version 43: the master no longer cuts the bass's strings and growl off, so they must not stand where a voice goes: from 500 Hz to 2 kHz the bass
    stays 8 dB under the drums and the melody together (6 dB of help at most, 400 Hz to 3 kHz; its body and its low end stay)."""
    import aims as AIMS
    n = min(len(bass), 90 * SR)
    fr = np.fft.rfftfreq(n, 1 / SR)
    b_ = (fr >= 500) & (fr < 2000)
    pw = lambda x: float((np.abs(np.fft.rfft(x[:n].mean(1))) ** 2)[b_].sum()) + 1e-9
    over = min(6.0, 10 * math.log10(pw(bass) / pw(drums + melody)) + 8.0)
    if over < 0.5:
        return bass
    S.bass_eased = round(over, 1)
    return AIMS.shape(bass, [-over if 450 < f < 2600 else -over / 2 if 380 < f < 3300 else 0.0 for f in AIMS.BANDS], SR)


def _kit_room(S, drums, melody, want):
    """Version 43: from 2.5 to 8 kHz the finished beats were nearly mono, because every drum is one sound in one place. The first reflections of a small room (1 to 14 ms, too
    short to be heard as an echo), only over 1.5 kHz and opposite in the two ears: on one speaker they cancel and the drums are what they were. No louder: the
    dry sound gives way by as much. want: the side against the middle this beat aims at."""
    from scipy.signal import oaconvolve
    n = min(len(drums), len(melody), 90 * SR)
    fr = np.fft.rfftfreq(n, 1 / SR)
    b_ = (fr >= 2500) & (fr < 8000)
    both = lambda x, y: float((np.fft.rfft(x[:n]) * np.conj(np.fft.rfft(y[:n])))[b_].real.sum())
    pw = lambda x: both(x, x)
    mid = drums.mean(1)
    hi = _onepole(_onepole(mid[:, None], 1500.0, "hp"), 1500.0, "hp")[:, 0]
    r = random.Random(f"{S.seed or 1}:kit room")
    ir = np.zeros(int(0.015 * SR), np.float32)
    for i in range(12):
        t = 0.001 + 0.013 * (i + r.random()) / 12
        ir[int(t * SR)] = r.choice((-1, 1)) * math.exp(-t / 0.006)
    air = oaconvolve(hi, ir)[:len(hi)].astype(np.float32)
    e_air, e_mid = pw(air), pw(mid)
    have = pw(((drums + melody)[:, 0] - (drums + melody)[:, 1]) / 2)
    need = want ** 2 * pw((drums + melody).mean(1)) - have
    if need <= 0 or min(e_air, e_mid) <= 1e-9:
        return drums
    g = min(math.sqrt(need / e_air), 0.6 * math.sqrt(e_mid / e_air))
    S.kit_room = round(g * math.sqrt(e_air / e_mid), 2)
    p, q = both(mid, hi), max(1e-9, pw(hi))                                   # as much of the dry top goes as comes
    dry = drums - (hi * (p - math.sqrt(max(0.0, p * p - q * g * g * e_air))) / q)[:, None]
    return (dry + np.stack([air, -air], 1) * g).astype(np.float32)


MELODY_SIDES = 0.42                                                           # a melody opened by the room: its sides against its middle, at most (0.7 dB on one speaker)


def _melody_room(S, drums, bass, melody, want):
    """Version 45: instruments recorded in mono (a hollow guitar, a saxophone) have no sides to turn up, and the beat stayed narrower than its records. What is missing comes
    from the first reflections of a small room, as for the drums (_kit_room): opposite in the two ears, so one speaker plays the parts as they were. No louder."""
    from scipy.signal import oaconvolve
    st = drums + bass + melody
    pw = lambda x: float(np.mean(np.square(x[SR * 10: SR * 150] if len(x) > SR * 40 else x)))
    mid = melody.mean(1)
    hi = _onepole(_onepole(mid[:, None], 300.0, "hp"), 300.0, "hp")[:, 0]
    side = _onepole(_onepole((melody[:, :1] - melody[:, 1:]) / 2, 300.0, "hp"), 300.0, "hp")[:, 0]
    r = random.Random(f"{S.seed or 1}:melody room")
    ir = np.zeros(int(0.018 * SR), np.float32)
    for i in range(14):
        t = 0.002 + 0.015 * (i + r.random()) / 14
        ir[int(t * SR)] = r.choice((-1, 1)) * math.exp(-t / 0.008)
    air = oaconvolve(hi, ir)[:len(hi)].astype(np.float32)
    e_air, e_mid = pw(air), pw(mid)
    most = max(MELODY_SIDES, min(0.6, 2.2 * want)) if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 46 else MELODY_SIDES   # (a pop record is twice as wide as a boom bap one)
    need = min(want ** 2 * pw(st.mean(1)) - pw((st[:, 0] - st[:, 1]) / 2), most ** 2 * pw(hi) - pw(side))
    if need <= 0 or min(e_air, e_mid) <= 1e-12:
        return melody
    g = math.sqrt(need / e_air)
    S.melody_room = round(math.sqrt(need / e_mid), 2)
    return ((melody + np.stack([air, -air], 1) * g) * math.sqrt(e_mid / (e_mid + need))).astype(np.float32)


def _share_low(bass, drums, want, share, aim, on=None):
    """Version 58. The low end was brought to its record by turning the bass down, up to 9 dB, before the kick gave way at all, and the master did the same again: the kick was
    left alone down there (the bass 10 to 20 dB under it, on record 0 to 6) and every hit knocked. Now the bass comes up to its place beside the kick, and what is
    too much then goes from both. want: the bass's low end against the kick's, dB. Returns (bass, drums, what moved in dB)."""
    low = lambda x: _onepole(_onepole(x, 120.0, "lp"), 120.0, "lp").astype(np.float32)
    lo_b, lo_d = low(bass), low(drums)
    pw = lambda x: float(np.mean((x[on] if on is not None else x) ** 2)) + 1e-12
    if pw(lo_b) < 1e-9 or pw(lo_d) < 1e-9:
        return bass, drums, {}
    behind = want - 10 * np.log10(pw(lo_b) / pw(lo_d))
    b, d = float(np.clip(10 ** (behind / 20), 1.0, 3.2)), 1.0
    put = lambda x, lo, g: (x + lo * (g - 1.0)).astype(np.float32)
    for _ in range(8):                                                        # read as it really ends up: the filter turns the low end a little, so a step moves less than it says
        x, y = put(bass, lo_b, b), put(drums, lo_d, d)
        r, gap = share(x, y), want - 10 * np.log10(pw(low(x)) / pw(low(y))) if behind > 0 else 0.0
        g = float(np.clip(np.sqrt((aim / (1 - aim)) / max(1e-3, r / max(1e-3, 1 - r))), 0.75, 1.33)) if abs(r - aim) >= 0.02 else 1.0
        if gap < 0 and g > 1 and d >= 1:                                      # too little low end and the kick is all there: the rest is the bass's
            gap = 0.0
        if g == 1.0 and abs(gap) < 0.5:
            break
        was = b, d
        b, d = float(np.clip(b * g * 10 ** (np.clip(gap, -4, 4) / 20), 0.36, 3.2)), float(np.clip(d * g, 0.5, 1.0))   # too much: both give way, the kick 6 dB at most
        if abs(b - was[0]) + abs(d - was[1]) < 0.01:
            break
    return put(bass, lo_b, b), put(drums, lo_d, d), {"bass": round(20 * math.log10(b), 1), "kick": round(20 * math.log10(d), 1)}


def aim_at_refs(S, drums, bass, melody):
    """Moves this beat's balance toward its genre's references. Returns (drums, bass, melody, note)."""
    song_ = getattr(S, "like_aim", None) or {}                                # 22 Dec: a beat like a song aims at THAT song
    own_ = (getattr(S, "own_aim", None) or {}) if not song_ else {}           # 24 Dec: ... and every other beat at one record of its genre (aims.py)
    T = song_ or {k_: own_[k_] for k_ in ("bass", "width", "punch_db", "high") if k_ in own_} or ref_targets(S.genre)
    v45_ = int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 45 and not getattr(S, "remix", False)
    if v45_:                                                                  # the master plays the bass in the middle: a tuba recorded in stereo was counted as the beat's width, and as
        bass = np.repeat(bass.mean(1, keepdims=True), 2, 1).astype(np.float32)   # more low end than it had (0.26 wide in the mix, 0.12 when finished)
    if not T or getattr(S, "remix", False):
        return drums, bass, melody, ""
    lo_s = 0.0
    if ((getattr(S, "design", None) or {}).get("style") or ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 37) and not song_:   # a style with many kicks leaves less low end to the 808 (styles.py)
        import styles as STY
        lo_s = max(0.0, STY.low((S.design or {}).get("style"), S.genre) - 0.08)                    # the master lifts every kick at 40-80 Hz: measured +0.05 to +0.15
        if own_.get("style") in HOUSE_STYLES and not TUNE_.changed("style.low", own_["style"]):   # it aims at a record of its own style: that record's low end, unless style.low was set
            lo_s = float(own_["bass"])
        T = dict(T, bass=lo_s) if lo_s and "bass" in T else T
    if "bass" in T and own_ and not lo_s and not own_.get("style") and not own_.get("modern") and ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 55:   # (the modern ones have no singer to allow for)
        import aims as AIMS
        T = dict(T, bass=AIMS.bare(S.genre, float(T["bass"])))
    if "width" in T and not song_ and ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 26:
        T = dict(T, width=max(0.17, float(T["width"])))                       # 24 Dec: the old boom bap records are nearly mono (0.11); beats were squeezed from 0.24 to that, came out at 0.08 and were rightly marked "narrow"
        if getattr(S, "v32", False):
            T["width"] += 0.03                                                # the master takes about that much away (measured on 19 beats): they came out at 0.14
    easy_ = int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 49
    before = _mix_read(drums, bass, melody, easy=easy_)
    F_ = getattr(S, "feel", None) or {}                                       # what he chose himself isn't 'aimed' back
    if own_.get("curve"):                                                     # its tone, by gentle moves on the melody and the top of the drums
        import aims as AIMS
        if getattr(S, "v32", False):
            S.tone_moves, drums, bass, melody = AIMS.settle(drums, bass, melody, AIMS.target(own_, S.inst.get("bass") if getattr(S, "v43", False) else ""), SR, bool(getattr(S, "gf", False)),
                                                                    bool(own_.get("modern")) and not {"warm", "dark"} & {F_.get(k_) for k_ in ("tone", "tone_chords", "tone_pad")})   # (keys that were set to warm or dark in the Mixer keep it)
            if own_.get("modern"):
                gone_ = sum((float(np.abs(x_).max()) if len(x_) else 0.0) < 1e-4 for x_ in (drums, bass))   # without drums or bass the rest is about 3 dB quieter: the melody doesn't follow it down
                if gone_ < 2:                                                 # (both left out: nothing to sit under)
                    melody, S.melody_back = AIMS.seat_melody(drums, bass, melody, float(own_["modern"]) + 3.0 * gone_)
        else:
            S.tone_moves = AIMS.moves(drums + bass + melody, own_["curve"], SR)
            melody = AIMS.shape(melody, S.tone_moves["melody"], SR) if "melody" in S.tone_moves else melody
            drums = AIMS.shape(drums, S.tone_moves["drums"], SR) if "drums" in S.tone_moves else drums
    # 1) punch: denser drums where the references are denser (a softer clip of the kit's peaks, never below 4.5 dB)
    import drums_free as FREE_
    if FREE_.on(S):
        if not F_.get("punch"):
            drums, S.eased = FREE_.calmer(S, drums, None, T["punch_db"] if song_ and "punch_db" in T else FREE_.most(S), lambda d_: _mix_read(d_, bass, melody, "punch_db")["punch_db"])
    elif "punch_db" in T and before["punch_db"] > T["punch_db"] + 0.5 and not F_.get("punch"):
        lo_ = _onepole(_onepole(drums, 150.0, "lp"), 150.0, "lp").astype(np.float32)   # the kick's low end is never
        d0 = (drums - lo_).astype(np.float32)                                         # clipped - only the hits above it
        w_ = int(0.1 * SR)
        groove_ = float(np.percentile(np.sqrt(np.maximum(_movavg(d0.mean(1) ** 2, w_), 0.0)), 95)) + 1e-9
        for cdb in (7.0, 6.3, 5.5):                                          # (17 Dec: 4.5 dB crackled - boom bap 35 dB ticks)
            c_ = groove_ * 10 ** (cdb / 20)
            res_ = c_ * np.tanh(d0 / c_) - d0                                  # what the clip changes...
            res_ = _onepole(_onepole(res_, 4000.0, "lp"), 5000.0, "lp")        # ...without its sharp new highs
            drums = (lo_ + d0 + res_).astype(np.float32)
            if _mix_read(drums, bass, melody, "punch_db")["punch_db"] <= T["punch_db"] + 0.5:
                break
    # 2) the bass share (808 / bass vs everything else), at most +-5 dB
    if "bass" in T:
        g_tot = 1.0
        on_ = _bass_on(S, len(bass)) if getattr(S, "v12", False) else None    # 23 Dec: measured where the bass PLAYS - a long
        rd_ = (lambda b_: _mix_read(drums[on_], b_[on_], melody[on_], "bass", easy_)) if on_ is not None else (lambda b_: _mix_read(drums, b_, melody, "bass", easy_))
        lo_g = 0.36 if on_ is not None else 0.56                              # part without bass made it 93% of the verse
        even_ = None if F_.get("punch") or song_ else __import__("aims").low_balance(S)
        if even_ is not None:                                                 # version 58: kick and bass share the low end as they do on record
            bass, drums, S.low_moves = _share_low(bass, drums, even_, lambda b_, d_: _mix_read(d_[on_] if on_ is not None else d_, b_[on_] if on_ is not None else b_,
                                                  melody[on_] if on_ is not None else melody, "bass", easy_)["bass"], min(0.85, max(0.3, T["bass"])), on_)
        for _ in range(0 if even_ is not None else 10 if on_ is not None else 6):
            r_ = rd_(bass)["bass"]
            t_ = min(0.85, max(0.3, T["bass"]))
            if abs(r_ - t_) < 0.02:
                break
            g_ = float(np.clip(np.sqrt((t_ / (1 - t_)) / max(1e-3, r_ / max(1e-3, 1 - r_))), 0.75, 1.33))
            g_ = float(np.clip(g_tot * g_, lo_g, 3.2)) / g_tot                      # -5 / +10 dB in all (low end only)
            g_tot *= g_
            lo_b = _onepole(_onepole(bass, 120.0, "lp"), 120.0, "lp").astype(np.float32)   # only the LOW end moves:
            bass = (bass + lo_b * (g_ - 1.0)).astype(np.float32)                           # the bass's tone stays
        lo_k = lo_s
        if not lo_s and getattr(S, "v30", False) and _mix_read(drums, bass, melody, "bass", easy_)["bass"] > T["bass"] + 0.04:   # the kick alone is more low end than
            lo_k = max(0.45, T["bass"])                                       # the record has (r&b: .79 against .56): its deep part gives way
        if even_ is not None:
            lo_k = 0
        if lo_k:                                                              # a kick on every beat IS the low end: what the bass can't give, its
            g_k = 1.0                                                         # deep part does (4 dB at most; its knock above 120 Hz stays)
            for _ in range(4):
                r_ = _mix_read(drums, bass, melody, "bass", easy_)["bass"]
                if r_ - lo_k < 0.02 or g_k <= 0.64 or F_.get("punch"):
                    break
                g_ = float(np.clip(np.sqrt((lo_k / (1 - lo_k)) / (r_ / max(1e-3, 1 - r_))), max(0.8, 0.63 / g_k), 1.0))
                g_k *= g_
                lo_d = _onepole(_onepole(drums, 120.0, "lp"), 120.0, "lp").astype(np.float32)
                drums = (drums + lo_d * (g_ - 1.0)).astype(np.float32)
            if g_k < 0.94 and not lo_s:
                S.dense = dict(getattr(S, "dense", None) or {}, kick=round(-20 * float(np.log10(g_k)), 1))
    # 3) width: the melody's side (drums + bass stay centred), between 0.4x and 1.3x
    if "width" in T and not F_.get("width"):
        mid_, side_ = (melody[:, 0] + melody[:, 1]) / 2, (melody[:, 0] - melody[:, 1]) / 2
        if v45_:                                                              # (under 120 Hz the master has no sides)
            side_ = _onepole(_onepole(side_[:, None], 120.0, "hp"), 120.0, "hp")[:, 0]
        k_, most_ = 1.0, 2.2 if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 21 else 1.3   # (v21: a beat with few layers stayed almost mono)
        if getattr(S, "side_most", None):                                     # version 43: what mono allows
            most_ = min(most_, S.side_most)
        for _ in range(4):
            mel_ = np.stack([mid_ + side_ * k_, mid_ - side_ * k_], 1).astype(np.float32)
            wr_ = _mix_read(drums, bass, mel_, "width")["width"]
            if abs(wr_ - T["width"]) < 0.02:
                break
            k_ = float(np.clip(k_ * (T["width"] / max(1e-3, wr_)), 0.25, most_))
        melody = np.stack([mid_ + side_ * k_, mid_ - side_ * k_], 1).astype(np.float32)
        if v45_:
            melody = _melody_room(S, drums, bass, melody, float(T["width"]))
        if getattr(S, "side_most", None):
            drums = _kit_room(S, drums, melody, min(0.5, 1.5 * float(T["width"])))   # (the low end in the middle, the width up high)
    if getattr(S, "v43", False) and S.inst.get("bass") != "808":
        bass = _bass_manners(S, drums, bass, melody)
    his_ = any(v_ != 1.0 for v_ in mix_gains(S).values())
    air_ = 0.0
    if (own_.get("style") in HOUSE_STYLES or (getattr(S, "design", None) or {}).get("pop")) and own_.get("high") and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 48 and not his_ and not F_.get("tone"):
        import aims as AIMS
        drums, air_ = AIMS.house_air(drums, bass + melody, own_["high"], SR)
    after = _mix_read(drums, bass, melody, easy=easy_)
    S.aim = {"before": before, "after": after, "target": T}
    if getattr(S, "v32", False) and own_ and "bass" in T and not his_:        # his own volumes are never moved back
        S.bass_aim = min(0.80, max(0.3, float(T["bass"])))
    elif his_:
        import left_out as LEFT_
        S.bass_aim = LEFT_.master_aim(S)
    note = ((f"aimed at the linked song's own balance (its instrumental): " if song_ else AIMS.say(own_, getattr(S, "tone_moves", None)) + ": " if own_.get("curve") else f"aimed at the {S.genre} references: ") + f"bass {before['bass']:.2f}->{after['bass']:.2f} ({'song' if song_ else 'aim before mastering'} {T.get('bass', 0):.2f}), "
            f"width {before['width']:.2f}->{after['width']:.2f} ({T.get('width', 0):.2f}), "
            f"punch {before['punch_db']:.1f}->{after['punch_db']:.1f} dB ({T.get('punch_db', 0):.1f})")
    if air_:
        note += f"; the hats' top came up {air_:g} dB: house lives on them"
    if getattr(S, "twice", ""):
        note += f"; the {S.inst.get(S.twice, '').replace('_', ' ')} is played twice, one take left and one right"
    return drums, bass, melody, note


# MooNxShaDoOW 17 Dec: 'not trap enough'. Measured vs his 8 trap reference songs (median): bass share 0.74 (ours 0.56-0.69),
# width 0.17 (ours 0.30-0.44), punch 8.7 dB (ours 10-12). Trap = the 808 + drums in front, a dark loop behind, narrow, dense.
GENRE_MIX = {"trap": {"bass": 1.15, "melody": 0.75, "clip_db": 6.0, "reverb": 0.6}}


KNOBS = {"clip": True, "glue": True, "reverb": 1.0, "bass_hh": 0.85, "bass_other": 0.62, "hat_gain": 0.63}   # 18 Dec, MooNxShaDoOW: "i dont like hats, tune it down" - all hats -4 dB
# hard-hitting genres: the 808 is a lead voice (UK/NY drill, trap, phonk records sit the 808 ~level with the drums)
HH = ("drill", "trap", "phonk", "rage", "plugg")


def _soft_top(x, fc):
    """Softer hats: four one-pole low-passes (a steep ~24 dB/oct slope) around fc - the studio-made hats were nearly
    all fizz above 9 kHz (93% of their energy; a recorded hat has ~17%) - then level matched to the old loudness
    so the hats stay as present, just less brittle."""
    x0 = np.asarray(x, np.float32)
    y = x0[:, None] if x0.ndim == 1 else x0
    for k_ in range(4):
        y = _onepole(y, fc * (1.0 + 0.25 * k_), "lp")
    y = y[:, 0] if x0.ndim == 1 else y
    r0, r1 = float(np.sqrt(np.mean(x0 ** 2))) + 1e-9, float(np.sqrt(np.mean(y ** 2))) + 1e-9
    return (y * (r0 / r1) * 0.8).astype(np.float32)   # same body, ~2 dB softer


def _snap(x, amt, tau, sat=0.0):
    """Transient shaper on one drum sound: the attack (first ~tau s) lifted ON TOP of the body (the body keeps its
    level - a peak-normalised version thinned the kick and snare)."""
    y = np.asarray(x, np.float32).copy()
    t = np.arange(len(y)) / 44100.0
    g = 1.0 + amt * np.exp(-t / tau)
    y = y * (g if y.ndim == 1 else g[:, None])
    if sat:
        pk = float(np.abs(y).max()) + 1e-9
        y = pk * np.tanh((1 + 3 * sat) * y / pk) / np.tanh(1 + 3 * sat)
    return y.astype(np.float32)


def _glue(x, pct, ratio, attack, release, sr=44100, gain_only=False):
    """Feed-forward compressor on one instrument group: threshold at the pct-th percentile of its level envelope."""
    m = np.abs(x).max(axis=1) if x.ndim == 2 else np.abs(x)
    try:
        from hush import lfilter
        a_r = np.exp(-1.0 / (release * sr))
        env = lfilter([1 - a_r], [1, -a_r], m)                              # release-smoothed level
        a_a = np.exp(-1.0 / (attack * sr))
        env = np.maximum(env, lfilter([1 - a_a], [1, -a_a], m))
    except Exception:
        w = max(1, int(release * sr))
        env = _movavg(m, w)
    act = env[env > 1e-5]
    if len(act) < 100:
        return np.float32(1.0) if gain_only else x
    thr = float(np.percentile(act, pct))
    g = np.ones_like(env)
    over = env > thr
    g[over] = (env[over] / thr) ** (1.0 / ratio - 1.0)
    g = g.astype(np.float32)
    if gain_only:
        return g[:, None] if x.ndim == 2 else g
    return x * (g[:, None] if x.ndim == 2 else g)



def _movavg(x, w):
    """np.convolve(x, np.ones(w) / w, "same") in linear time (a running sum) - same numbers, but a 3:30 beat with a
    0.4 s window took ~3 s per call the old way (18 Dec: 21 s of every render)."""
    x = np.asarray(x, dtype=np.float64)
    w = max(1, int(w))
    n = len(x)
    if n == 0 or w == 1:
        return x.copy()
    c = np.concatenate(([0.0], np.cumsum(np.concatenate((np.zeros(w - 1), x, np.zeros(w - 1))))))
    full = (c[w:] - c[:-w]) / w                                           # numpy 'full' (length n + w - 1)
    if n < w:                                                             # numpy 'same' = length max(n, w), centred
        return full[(n - 1) // 2: (n - 1) // 2 + w]
    return full[(w - 1) // 2: (w - 1) // 2 + n]

DRUM_ROLES = ("kick", "snare", "clap", "hat", "ohat", "rim")   # his own drum sounds (my_sounds.py) play these parts


DRUM_CHAR = ("kick", "snare", "clap", "rim", "ohat")
# each part's character range at 'normal' (wide: twice as far): pitch (st), tone, body, presence, length, snap
_CHAR_RANGE = {"kick": (1.0, 0.22, 0.3, 0.0, 0.15, 0.2), "snare": (2.0, 0.35, 0.3, 0.5, 0.25, 0.3),
               "clap": (2.0, 0.3, 0.0, 0.45, 0.25, 0.2), "rim": (2.5, 0.3, 0.0, 0.3, 0.25, 0.15), "ohat": (1.5, 0.25, 0.0, 0.0, 0.2, 0.0)}


def drum_character(seed, variety: str = "normal", parts=DRUM_CHAR) -> dict:
    """This beat's drum character: a small tuning / colour / length recipe per drum (my_sounds.process_drum), drawn from
    the beat's seed - the same beat re-played gets the same character, the next beat another one."""
    if variety == "same":
        return {}
    w = 1.0 if variety == "normal" else 2.0
    r = random.Random(f"{seed or 1}:kit-character")
    out = {}
    for p in DRUM_CHAR:
        pi, to, bo, pr, ln, sn = _CHAR_RANGE[p]
        rec = {"pitch": round(r.uniform(-pi, pi) * w * 2) / 2, "tone": round(r.uniform(-to, to) * w, 3),
               "body": round(r.uniform(-bo * 0.6, bo) * w, 3), "presence": round(r.uniform(-pr * 0.6, pr) * w, 3),
               "length": round(1.0 + r.uniform(-ln, ln) * w, 3), "snap": round(r.uniform(0.0, sn) * w, 3)}
        if p in parts:
            out[p] = {k: v for k, v in rec.items() if v != (1.0 if k == "length" else 0.0)}
    return out


def drum_character_words(C, variety="normal") -> str:
    """'kick -0.5 st, fuller; snare +1 st, brighter, cutting; ...' (the report)."""
    out = []
    for p, r in (C or {}).items():
        w = []
        if r.get("pitch"):
            w.append(f"{r['pitch']:+g} st")
        for k, hi, lo, th in (("tone", "brighter", "darker", 0.08), ("body", "fuller", "thinner", 0.1),
                              ("presence", "cutting", "softer", 0.12)):
            if r.get(k, 0) > th:
                w.append(hi)
            elif r.get(k, 0) < -th:
                w.append(lo)
        if r.get("length", 1.0) > 1.08:
            w.append("longer")
        elif r.get("length", 1.0) < 0.92:
            w.append("tighter")
        out.append(f"{PART_WORD.get(p, p)} " + (", ".join(w) if w else "as the kit"))
    return f"{variety}: " + "; ".join(out)


PART_WORD = {"kick": "kick", "snare": "snare", "clap": "clap", "rim": "rim", "ohat": "open hat"}


def own_drum_choice(S, samples_dir) -> dict:
    """20 Dec (MooNxShaDoOW: "mixer can't edit how drums sound"): which of HIS drum sounds play in this beat, part -> id.
    The beat's own edit (Edit a beat: mix_edit['drums'], "" = the kit's own) wins; then the Mixer's genre settings
    (S.prefs['inst'][part] = {id: weight}). Decided by the beat's seed, so re-playing a beat keeps the same drums."""
    try:
        import my_sounds as MS_
        sounds = MS_.load(samples_dir)["sounds"]
    except Exception:
        return {}
    if not any(v.get("type") == "drum" for v in sounds.values()):
        return {}
    ed = (getattr(S, "mix_edit", None) or {}).get("drums")
    inst = ((getattr(S, "prefs", None) or {}).get("inst") or {})
    out = {}
    for p in DRUM_ROLES + ("808",):
        if isinstance(ed, dict) and p in ed:
            sid = ed[p]
            if sid and (sounds.get(sid) or {}).get("type") == "drum" and sounds[sid].get("part") == p:
                out[p] = sid
            continue
        sid = MS_.pick_own(inst.get(p), sounds, p, random.Random(f"{S.seed or 1}:{p}"))
        if sid:
            out[p] = sid
    return out


# 22 Dec (variety 5, MooNxShaDoOW: "the Session Player and the producer work together ... make sure the sound is balanced
# through and through"): the producer places every part by how LOUD IT SOUNDS while it plays (not by its sample's level -
# a held choir and a plucked bell can differ by 10 dB at the same setting), cleans the low end of every melodic part so the
# 808 / bass owns it, and carves a little room in the other parts where the lead sings. Target levels per genre (dB, the
# lead = 0), from session_player.PRODUCER.
def _hp2(x, fc):
    """A 12 dB/octave high-pass (Butterworth biquad) - a real low cut; one-pole fallback without scipy."""
    try:
        from hush import lfilter
        w0 = 2 * np.pi * fc / SR
        al = np.sin(w0) / (2 * 0.7071)
        c = np.cos(w0)
        b = np.array([(1 + c) / 2, -(1 + c), (1 + c) / 2])
        a = np.array([1 + al, -2 * c, 1 - al])
        return lfilter(b / a[0], a / a[0], x, axis=0).astype(np.float32)
    except Exception:
        h_ = x - _onepole(x, fc)                                              # two first-order high-passes = 12 dB/octave
        return (h_ - _onepole(h_, fc)).astype(np.float32)


def _active_loudness(x) -> float:
    """dB of a part WHILE it plays: the low end (< ~180 Hz) left out (it says little about how loud a melody sounds),
    and only the 100 ms frames where it actually sounds."""
    if x is None or not len(x):
        return -120.0
    y = x - _onepole(_onepole(x, 180.0), 220.0)
    m = y.mean(axis=1) if y.ndim == 2 else y
    w = int(0.1 * SR)
    nfr = len(m) // w
    if nfr < 1:
        return -120.0
    fr = np.sqrt(np.mean(m[: nfr * w].reshape(nfr, w) ** 2, axis=1)) + 1e-12
    top = float(fr.max())
    act = fr[fr > top * 0.03]                                                 # within ~30 dB of its loudest moment
    return float(20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-12)) if len(act) else -120.0


def _unbox(x, much=0.4):
    """Variety 25 (23 Dec): ten beats taken apart and heard piece by piece (ear_lab.py): drums and bass alone sounded as clean as records, the melodic parts on top
    blurred them - too much 200-420 Hz (3-8 dB over the genre's records) and beds too loud. Only a part that IS boxy is cut, by as much as it needs, 5 dB at most."""
    try:
        from hush import lfilter
        m = x.mean(axis=1)
        w = 32768
        if len(m) < w * 2:
            return x, 0.0
        k = len(m) // w
        P = (np.abs(np.fft.rfft(m[:k * w].reshape(k, w) * np.hanning(w), axis=1)) ** 2).sum(0)
        f = np.fft.rfftfreq(w, 1 / SR)
        share = P[(f >= 200) & (f < 420)].sum() / (P[(f >= 200) & (f < 4000)].sum() + 1e-20)
        cut = float(np.clip(10 * np.log10(share / much + 1e-9), 0.0, 1.0) * 5.0) if share > much else 0.0
        if cut < 0.8:
            return x, 0.0
        A, Q, w0 = 10 ** (-cut / 40), 0.8, 2 * np.pi * 290.0 / SR
        al = np.sin(w0) / (2 * Q)
        b = np.array([1 + al * A, -2 * np.cos(w0), 1 - al * A])
        a = np.array([1 + al / A, -2 * np.cos(w0), 1 - al / A])
        return lfilter(b / a[0], a / a[0], x, axis=0).astype(np.float32), round(cut, 1)
    except Exception:
        return x, 0.0


def _producer_part(S, part, name, x, prod_):
    import session_player as SP_
    new_ = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 and not getattr(S, "remix", False)
    P_ = SP_.producer41(S.genre, (getattr(S, "design", None) or {}).get("style") or "", S.inst.get("bass") == "808", S.seed) if new_ else SP_.producer29(S.genre, S.inst.get("bass") == "808", S.seed) if getattr(S, "v29", False) else SP_.producer6(S.genre, S.inst.get("bass") == "808") if getattr(S, "v6", False) else SP_.producer(S.genre)
    if float(np.max(np.abs(x))) < 1e-7:
        return x
    fam_ = SP_.family(name)
    lc_ = P_["lowcut"].get(part, 120.0)
    if name in ("tuba", "bass_bowed") or fam_ == "":
        lc_ = 40.0
    keys_ = part == "chords" and getattr(S, "gf", False) and bool((getattr(S, "design", None) or {}).get("figure"))   # g-funk: the keys are the warm middle, nothing else is
    if keys_:
        lc_ = min(lc_ or 100.0, 100.0)
    if lc_:
        x = _hp2(x, lc_)                                                     # the 808 / bass owns the low end
        prod_["lowcut"][part] = int(lc_)
    if getattr(S, "v25", False):
        x, cut_ = _unbox(x, P_.get("box", 0.4))
        if cut_:
            prod_.setdefault("unbox", {})[part] = cut_
    bed_ = -3.0 if getattr(S, "v25", False) and part in ("pad", "double") else 0.0
    lo_ = _active_loudness(x)
    if part in ("chords", "pad", "double", "arp") and S.notes.get("lead") and new_:   # version 72, modern g-funk: the whistle is heard over the keys
        import aims as AIMS
        bed_ += AIMS.heard(S)[2]
    want_ = P_["levels"].get(part, -8.0) + bed_ - 20.0                               # (the whole melody is set against the drums later)
    g_ = 10 ** (max(-24.0, min(24.0, want_ - lo_)) / 20.0)
    prod_["levels"][part] = P_["levels"].get(part, -8.0) + bed_
    return (x * g_).astype(np.float32)


def _producer_carve(S, mel, prod_):
    """Where the lead's notes sit (its strongest band, 300 Hz - 4 kHz), chords / double / pad / counter dip ~2.5 dB
    (a broad bell) - the lead reads clearly without anyone turning it up."""
    lead = mel.get("lead")
    if lead is None or float(np.max(np.abs(lead))) < 1e-7:
        return
    try:
        from hush import lfilter
        m = lead.mean(axis=1)[: SR * 60]
        F = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
        f = np.fft.rfftfreq(len(m), 1 / SR)
        bands = np.geomspace(300, 4000, 13)
        e = [F[(f >= a) & (f < b)].sum() for a, b in zip(bands[:-1], bands[1:])]
        k = int(np.argmax(e))
        fc = float(np.sqrt(bands[k] * bands[k + 1]))
        A, Q = 10 ** (-2.5 / 40), 0.9
        w0 = 2 * np.pi * fc / SR
        al = np.sin(w0) / (2 * Q)
        b = np.array([1 + al * A, -2 * np.cos(w0), 1 - al * A])
        a = np.array([1 + al / A, -2 * np.cos(w0), 1 - al / A])
        for p_ in ("chords", "double", "pad", "counter"):
            if p_ in mel and float(np.max(np.abs(mel[p_]))) > 1e-7:
                mel[p_] = lfilter(b / a[0], a / a[0], mel[p_], axis=0).astype(np.float32)
        prod_["carve"] = round(fc)
    except Exception:
        pass


def producer_note(S) -> str:
    """One line for the report: how the producer balanced the parts with the Session Player (variety 5)."""
    pm = getattr(S, "producer_mix", None) or {}
    if not pm.get("levels"):
        return ""
    turns_ = getattr(S, "gf", False) and (getattr(S, "design", None) or {}).get("second") and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 48   # (the second lead gets its level later: gfunk_play.behind)
    lv = ", ".join("second lead just under the first" if turns_ and p_ == "counter" else f"{p_} {v_:+g} dB" if v_ else f"{p_} on top" for p_, v_ in sorted(pm["levels"].items(), key=lambda kv: -kv[1]))
    lc = sorted(set(pm.get("lowcut", {}).values()))
    out = f"Producer: placed every part by how loud it sounds while it plays ({lv})"
    if lc:
        out += f"; melodies low-cut at {lc[0]}{'' if lc[0] == lc[-1] else '-' + str(lc[-1])} Hz so the {'808' if S.inst.get('bass') == '808' else 'bass'} owns the low end"
    if pm.get("unbox"):
        out += "; less box (290 Hz) in " + ", ".join(f"{p_} -{v_:g} dB" for p_, v_ in pm["unbox"].items())
    if pm.get("carve"):
        out += f"; chords / pad / counter step aside 2.5 dB at {pm['carve']} Hz where the lead sings"
    return out


def _sp_family(x) -> str:
    try:
        import session_player as SP_
        return SP_.family(x)
    except Exception:
        return ""


def _line(v, mid, t, m, S):
    """Version 57: the gain of one note of a held voice in front: what is played stronger stands out more, and no two neighbours are equally loud. Down more than up; alike in every hook."""
    a0 = max((b0 * S.bar_s for _, b0, _ in S.sections if b0 * S.bar_s <= t + 0.05), default=0.0)
    r = random.Random(f"{S.seed or 1}:{m}:{round((t - a0) / S.bar_s * 4)}:line")
    return float(np.clip((max(v, .05) / max(mid, .05)) ** .7 * 10 ** (r.uniform(-3.0, .5) / 20), .5, 1.25))


def _breath(S, part, t, m, d):
    """Version 57: how one held note of a wind, a bow or a voice grows and eases off: (dB at its start, where it is fullest, dB at its end). The same note of a hook
    breathes the same in every hook."""
    a0 = max((b0 * S.bar_s for _, b0, _ in S.sections if b0 * S.bar_s <= t + 0.05), default=0.0)
    r = random.Random(f"{S.seed or 1}:{part}:{m}:{round(d, 1)}:{round((t - a0) / S.bar_s * 4)}:breath")
    much = min(1.0, d / 0.8)
    return round(-r.uniform(2.5, 5.0) * much, 2), round(r.uniform(0.3, 0.6), 2), round(-r.uniform(3.0, 6.0) * much, 2)


def _articulate(y, a, real_hammer=False):
    """The Session Player's touch on one rendered note: a slur without a real hammer recording loses the pick's click
    (12 ms swell from 25%), a glide / scoop into the pitch, vibrato after the note has rung a moment, the bow / breath
    swell, tape wow, and the fretting finger lifting ends the note (35 ms)."""
    y = y.copy()
    n = len(y)
    if a.get("h") and not real_hammer:
        k = min(n, int(0.012 * SR))
        y[:k] *= np.linspace(0.25, 1.0, k, dtype=np.float32)[:, None]
    vib, glide, wow, fall = a.get("vib"), a.get("glide"), a.get("wow"), a.get("fall")
    if (vib or glide or wow or fall) and n > 64:
        t = np.arange(n) / SR
        semi = np.zeros(n)
        if vib:
            v_ = vib if isinstance(vib, dict) else {"after": 0.22, "depth": 0.12, "rate": 5.2}
            dep = v_["depth"] * np.clip((t - v_["after"]) / 0.25, 0.0, 1.0)
            semi += dep * np.sin(2 * np.pi * v_["rate"] * t)
        if glide:
            g_, ms_ = glide
            gl = max(1e-3, ms_ / 1000.0)
            semi += g_ * np.clip(1.0 - t / gl, 0.0, 1.0) ** 2                 # from the old pitch, settling on the new
        if fall:                                                              # it drops away and fades while it drops
            down_ = np.clip((t - (n / SR - fall[1])) / fall[1], 0.0, 1.0)
            semi -= fall[0] * down_ ** 1.6
            y *= (10 ** (-12.0 * down_ / 20)).astype(np.float32)[:, None]
        if wow:
            c_, ph_ = wow
            semi += (c_ / 100.0) * np.sin(2 * np.pi * 0.7 * t + ph_)
        rate = 2 ** (semi / 12.0)
        pos = np.cumsum(rate) - rate[0]
        pos = np.minimum(pos, n - 1)
        y = np.stack([np.interp(pos, np.arange(n), y[:, c]) for c in range(y.shape[1])], 1).astype(np.float32)
    if isinstance(a.get("swell"), tuple):                                     # version 57
        s0, top, s1 = a["swell"]
        x_ = np.linspace(0.0, 1.0, n)
        up, down = np.clip(x_ / top, 0, 1), np.clip((x_ - top) / (1 - top), 0, 1)
        y *= (10 ** ((s0 * (0.5 + 0.5 * np.cos(np.pi * up)) + s1 * (0.5 - 0.5 * np.cos(np.pi * down))) / 20)).astype(np.float32)[:, None]
    elif a.get("swell"):
        k = n
        env = np.ones(k, np.float32)
        r_ = int(min(0.35 * k, 0.4 * SR))
        if r_ > 8:
            env[:r_] = np.linspace(0.82, 1.0, r_)
            env[-r_:] *= np.linspace(1.0, 0.88, r_)
        y *= env[:, None]
    if a.get("cut"):
        end = int((a["cut"] + 0.035) * SR)
        if end < len(y):
            f = int(0.035 * SR)
            y = y[:end]
            y[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)[:, None]
    return y


def _colour(x, hp, lp, drive):
    """The genre's colour for one part: high-pass, low-pass, a touch of grit - at the same level."""
    r0 = float(np.sqrt(np.mean(x ** 2))) + 1e-9
    if r0 < 1e-7:
        return x
    y = x
    if hp:
        y = (y - _onepole(_onepole(y, hp), hp * 1.2)).astype(np.float32)
    if lp:
        y = _onepole(_onepole(y, lp), lp * 1.3)
    if drive:
        pk = float(np.max(np.abs(y))) + 1e-9
        k_ = 1.0 + 4.0 * drive
        y = (np.tanh(y / pk * k_) / np.tanh(k_) * pk * drive + y * (1 - drive)).astype(np.float32)
    return (y * min(1.6, r0 / (float(np.sqrt(np.mean(y ** 2))) + 1e-9))).astype(np.float32)


STEM_GROUP = {"kick": "kick", "snare": "snare", "clap": "clap", "hat": "hats", "ohat": "hats", "rim": "percussion", "perc": "percussion",
              "cowbell": "cowbell", "scratch": "scratches", "chop": "vocal chops", "crash": "crash"}   # Pro export: one stem each


def _gain_of(after, before):
    """The one gain (least squares) that turned 'before' into 'after'."""
    d_ = float(np.sum(np.asarray(before, np.float64) ** 2))
    return float(np.sum(np.asarray(after, np.float64) * before) / d_) if d_ > 1e-12 else 1.0


def _less_top(x, db, S):
    """x with everything above about 4 kHz this many dB lower while a snare sounds (hats in between keep theirs)."""
    from scipy.signal import butter, sosfiltfilt
    g, w = np.zeros(len(x), np.float32), int(.008 * SR)
    for h in S.drums:
        if h[1] in ("snare", "clap"):
            i = int(h[0] * SR)
            g[max(0, i - w):i + int(.13 * SR)] = 1.0
    g = _movavg(g, w)[:len(x), None]
    return (x + g * sosfiltfilt(butter(2, 4000, "hp", fs=SR, output="sos"), x, axis=0) * (10 ** (-db / 20) - 1)).astype(np.float32)


def _fast_top(S, drums, rest):
    """How many dB of its top a fast snare has to give. Snares on every eighth are Milwaukee's own, but over dark keys nothing else is up there and each hit is a tick
    (36 dB over the quiet between them; four Milwaukee records 3 to 10, five other beats of ours 7 to 11)."""
    n = sum(h[1] in ("snare", "clap") for h in S.drums)
    if n < 1.8 * S.duration or len(drums) < SR * 10:
        return 0.0

    def top(x):
        m = x.mean(1)[: SR * 120]
        fr = np.lib.stride_tricks.sliding_window_view(m, 1024)[::512]
        return (np.abs(np.fft.rfft(fr * np.hanning(1024), axis=1)) ** 2)[:, np.fft.rfftfreq(1024, 1 / SR) > 5000].sum(1)
    r = top(drums + rest)
    at = [int(h[0] * SR / 512) for h in S.drums if h[1] in ("snare", "clap")]
    hits = [r[max(0, i - 2):i + 5].max() for i in at if i + 5 < len(r)]       # (at the hits themselves: a tight snare is over before it fills a tenth of the time)
    if len(hits) < 20:
        return 0.0
    out = 10 * np.log10((np.median(hits) + 1e-12) / (np.median(r) + 1e-12))
    S.snare_out = round(float(out), 1)
    return round(float(np.clip(.6 * (out - 26.0), 0.0, 9.0)), 1)


def _settle_stems(tr, bus, stay=False):
    """The tracked stems add up to the bus exactly: what little is left (the filtered part of the drum clipper, rounding)
    goes to whichever stem is loud at that moment, with smooth 10 ms shares - so no clicks and no bleed in the gaps."""
    if not tr:
        return
    if stay:                                                                  # version 71: what is left over pulled the loudest track to one side (a lead 0.7 dB to the right stood 2.0 there on its own): put back, and settled again
        stood = {k_: _sides(x_) for k_, x_ in tr.items()}
        for _ in range(3):
            _settle_stems(tr, bus)
            for k_ in tr:
                tr[k_] = _lean(tr[k_], stood[k_])
    now_ = sum(tr.values())
    w_ = int(0.003 * SR)                                                      # a clipper / level move the stems haven't had yet:
    num_, den_ = _movavg((bus * now_).sum(1), w_), _movavg((now_ ** 2).sum(1), w_)   # the bus's own gain, moment by moment
    g_ = np.clip(np.where(den_ > 1e-9, num_ / np.maximum(den_, 1e-9), 1.0), 0.0, 1.5).astype(np.float32)[:, None]
    for k_ in tr:
        tr[k_] = tr[k_] * g_
    left = bus - sum(tr.values())
    env = {k_: np.sqrt(np.maximum(_movavg((x_ ** 2).mean(1), int(0.01 * SR)), 0.0)) ** 2 + 1e-12 for k_, x_ in tr.items()}
    tot = sum(env.values())
    for k_ in tr:
        tr[k_] = (tr[k_] + left * (env[k_] / tot)[:, None]).astype(np.float32)


STOP = None   # the studio's stop point (it only answers in the job's own thread): Stop is noticed between the instruments (23 Dec)


KEEP_PLAYED_S = 300.5                           # seconds: up to this length the played parts stay in memory while a beat is mixed


class _Dice:
    """The render's one row of dice, and where in it every part begins (S.dice: numbers thrown so far). A changed beat brings the places of the beat it
    comes from (S.dice_kept): a part that was kept is played exactly as before, however many dice the changed part throws. Without them: one row, as always."""

    def __init__(self, S, again):
        self.S, self.seed, self.rng = S, S.seed or 1, random.Random(S.seed or 1)
        self.kept = dict(getattr(S, "dice_kept", None) or {})
        S.dice = dict(getattr(S, "dice", None) or {}) if again else {}

    def part(self, p):
        if p in self.kept:
            n, g = self.kept[p]
            self.rng.seed(self.seed)
            while n > 0:
                self.rng.getrandbits(32 * min(n, 62400))
                n -= 62400
            if g is not None:
                s_ = self.rng.getstate()
                self.rng.setstate((s_[0], s_[1], g))
        at = self.kept.get(p) or self.count()
        if at:
            self.S.dice[p] = at

    def count(self):
        """-> (32-bit numbers thrown so far, the spare gauss number)"""
        _v, now, g = self.rng.getstate()
        r = random.Random(self.seed)
        for k in range(20000):
            s_ = r.getstate()[1]
            if s_[:-1] == now[:-1]:
                return 624 * (k - 1) + now[-1], g
            r.getrandbits(32 * 624)
        return None


@TUNE_.of_its_time
def render(S, samples_dir, lib=None, variant=None, ffmpeg="ffmpeg", stems=False, _kept=None, _dice=False):
    """-> dict(mix, drums, bass, melody) float32 stereo arrays, plus what was used.
    stems=True (Pro export, 23 Dec): also "parts" - every instrument on its own, taken through the same mix steps, so the
    parts add up to the mix. The mix itself is the same either way.
    _kept: only from within, when a part was turned down and the beat is mixed once more: what was played the first time.
    _dice=True: stops before the drums -> S.dice (for a beat from before it was noted)."""
    dice_ = _Dice(S, _kept is not None)
    rng = dice_.rng
    n = int((S.duration + 3) * SR)
    drums = np.zeros((n, 2), np.float32)
    bass = np.zeros((n, 2), np.float32)
    mel = {k: np.zeros((n, 2), np.float32) for k in ("chords", "lead", "counter", "pad", "double", "arp")}
    used = {}
    own_ = own_drum_choice(S, samples_dir) if lib else {}                  # his own drum / 808 sounds (20 Dec)
    S.own_drums = dict(own_)
    import twice as TWICE
    # ---- melodic parts
    mix_db = {"chords": -2.0, "lead": 0.0, "counter": -6.0, "pad": -9.0, "double": -8.0, "arp": -9.0}
    if getattr(S, "featured", None):   # swap: the named instruments on top, the extras clearly behind but audible
        for k_ in mix_db:
            mix_db[k_] = (1.5 if k_ in ("chords", "lead") else 0.0) if S.inst.get(k_) in S.featured else max(mix_db[k_], -6.0)
    de_ = getattr(S, "design", None) or {"oct": {}, "tone": {}, "space": 1.0, "width": 1.0, "swap_sides": False}
    sd_ = (-1 if de_.get("swap_sides") else 1) * de_.get("width", 1.0)
    pans = {"chords": 0.0, "lead": 0.05, "counter": max(-0.8, min(0.8, -0.35 * sd_)), "pad": 0.0,
            "double": max(-0.8, min(0.8, 0.3 * sd_)), "arp": max(-0.8, min(0.8, -0.25 * sd_))}
    ear_ = float(TUNE_.get("mix.ear_db", (S.design or {}).get("style") if getattr(S, "design", None) else "", S.genre))   # how far a part may lean to one ear
    if ear_ < 30:
        far_ = math.atan(10 ** (ear_ / 20)) * 4 / math.pi - 1
        pans = {k_: max(-far_, min(far_, v_)) for k_, v_ in pans.items()}
    U_ = mix_gains(S)                                                         # the user's mixer (1.0 = ours)
    prod_ = {"levels": {}, "lowcut": {}, "carve": None}                       # what the producer did (the report)
    e_mel, e_drm = {}, [0.0, 0.0]                                             # part energies: his changes survive the balance
    drum_edit_ = any(U_.get(k_, 1.0) != 1.0 for k_ in ("kick", "snare", "hats", "perc", "crash"))
    v8_ = bool(getattr(S, "v8", False))
    keep_ = None                                                              # may this mix come back (the end of this function)? then its players needn't play twice
    if _kept is None and S.duration <= KEEP_PLAYED_S and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 43 and getattr(S, "turns", 0) < 2 \
            and not getattr(S, "remix", False) and all(v_ == 1.0 for v_ in U_.values()):                         # (a long beat plays again: it needs the memory)
        keep_ = {"parts": {}, "seen": {}}
    if _kept is not None:
        for part, y in _kept["parts"].items():
            mel[part] = y * (getattr(S, "turned_down", None) or {}).get(part, 1.0) if part in (getattr(S, "turned_down", None) or {}) else y.copy()
        used.update(_kept["used"])
        e_mel.update(_kept["e_mel"])
        prod_ = copy.deepcopy(_kept["prod"])
        rng.setstate(_kept["dice"])
        keep_ = _kept
    for part, notes in S.notes.items() if _kept is None else ():
        if STOP:
            STOP()
        if part == "bass" or not notes or U_.get(part, 1.0) <= 0.0:          # muted by him: not even played
            continue
        name = S.inst.get(part)
        inst = INS.get(name, samples_dir, ffmpeg) if name else None
        if inst is not None and getattr(S, "v6", False) and name in getattr(INS, "UPGRADE", {}):
            up_ = INS.get(INS.UPGRADE[name], samples_dir, ffmpeg)            # the better recording of the same instrument
            inst = up_ if up_ is not None else inst
        if inst is not None and getattr(S, "v7", False) and name in getattr(INS, "UPGRADE7", {}):
            up_ = INS.get(INS.UPGRADE7[name], samples_dir, ffmpeg)           # v7: the rebuilt model of the same instrument
            inst = up_ if up_ is not None else inst
        if inst is not None and getattr(S, "v41", False) and name in getattr(INS, "UPGRADE41", {}):
            up_ = INS.get(INS.UPGRADE41[name], samples_dir, ffmpeg)          # v41: winds in their real octave, held notes held
            inst = up_ if up_ is not None else inst
        if inst is not None and getattr(S, "v43", False) and name in INS.UPGRADE43:
            inst = INS.get(INS.UPGRADE43[name], samples_dir, ffmpeg) or inst  # v43: each recording at its real pitch
        inst = INS.closest(inst, S)                                           # v72: a recording near the key
        if inst is None:
            continue
        dice_.part(part)
        used[part] = name
        if name == "cowbell808":                                              # version 41: a softer, lower cowbell, a little different in every beat
            inst = DP.Bell(S.seed) if ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 41 else inst
        lo, hi = inst.range()
        art_ = (getattr(S, "art", None) or {}).get(part) or {}
        bright_ = bool(getattr(S, "v4", False) and getattr(inst, "layers", 2) <= 1
                       and _sp_family(name) in ("keys", "mallets", "guitar", "short_strings"))
        ham_ = INS.get(name + "_hammer", samples_dir, ffmpeg) if art_ and (name + "_hammer") in INS.SPECS else None
        v12_ = bool(getattr(S, "v12", False)) and not getattr(S, "remix", False)
        vmid_ = float(np.median([n[3] for n in notes]))
        rng_h = random.Random(zlib.crc32(f"{part}|{name}|{len(notes)}".encode()))   # (its own dice)
        gf_ = name in ("gfunk_whistle", "talkbox") and gfunk_on(S)
        end_ = None                                                           # where the last note stopped (the talk box)
        v43_ = bool(getattr(S, "v43", False)) and not getattr(S, "remix", False)
        if hasattr(inst, "steady"):
            inst.steady = v43_
        take_, stop_ = {}, -9.0                                               # (the last take of every key or string)
        if gf_ and name == "gfunk_whistle" and part not in ("chords", "pad"):   # 25 Dec: joined notes are one breath of one synth (gfunk_voice.py)
            import gfunk_voice as GFV_
            S.design = dict(getattr(S, "design", None) or {})
            how_ = S.design.get("whistle") or GFV_.design(S.seed, getattr(S, "alt", 0), (S.replay or {}).get("recent"))   # (a lead he swapped for the whistle has none yet)
            S.design["whistle"] = how_
            new_ = [b_ * S.bar_s - 0.03 for x_, b0_, nb_ in S.sections if x_.startswith("hook") for b_ in (b0_, b0_ + nb_)]   # a hook is a fresh breath: played the same every time
            up_ = GFV_.octave(notes, de_["oct"].get(part, 0) if part in ("lead", "counter") else 0)
            sh_ = (de_.get("shape") or {}).get(part) or {"att": 0.0, "len": 1.0}
            for t, y in GFV_.play(notes, how_, up_, sh_["att"], sh_["len"], new_):
                _place(mel[part], y, t, pans[part])                           # (when he plays is the player's own: gfunk_voice.hand)
            notes = ()
        two_ = TWICE.takes(S, notes) if part == TWICE.part(S) and notes else None   # version 46: a pop guitar is played twice, left and right (twice.py)
        n_, pan_, off_ = len(notes), pans[part], 0.0
        turn_, way_ = 0, bool((S.design or {}).get("chord_way")) and part == "chords" and not getattr(S, "remix", False)   # version 52 (chord_ways.py)
        if way_:
            import chord_ways as CW_
            turn_ = CW_.turn(S, part, notes, hi)
        if two_:
            S.twice = part
        for q_, (t, m, d, v) in enumerate(list(notes) * 2 if two_ else notes):
            a_ = art_.get(round(t, 3)) if art_ else None
            if two_:
                if q_ == n_:
                    stop_ = -9.0
                pan_, off_, vx_, ct_ = two_[q_ % n_][q_ // n_]
                v = max(0.05, min(1.0, v * vx_))
            reach_ = 2 if getattr(S, "v6", False) and hi - lo >= 14 else 7    # v6: stay where it was recorded (no chipmunk stretch)
            while m < lo - reach_:
                m += 12
            while m > hi + reach_:
                m -= 12
            m_ = m + (de_["oct"].get(part, 0) if part in ("lead", "counter") and lo <= m + de_["oct"].get(part, 0) <= hi else 0)
            sh_ = (de_.get("shape") or {}).get(part)
            if a_ and a_.get("tune"):
                m_ = m_ + a_["tune"] / 100.0
            if two_ and ct_:
                m_ = m_ + ct_ / 100.0
            if gf_:                                                           # the talk box after a rest: a new breath, no slide from the old note
                if end_ is None or t - end_ >= 0.06:
                    inst.last = None
                end_ = t + d * min(1.0, sh_["len"] if sh_ else 1.0)
            early_ = 0.0
            if a_ and a_.get("h") and ham_ is not None:                     # the real hammer-on recording
                y = ham_.render(m_, v, d * sh_["len"] if sh_ else d, rng)
            elif v43_ and hasattr(inst, "perform"):                          # version 43: it speaks on time, slurs, holds (instruments.perform)
                slur_ = bool(a_ and a_.get("slur")) and t - stop_ < 0.03
                y, early_, take_[m] = inst.perform(m_ + turn_, v, (d * sh_["len"] if sh_ else d) / 2 ** (turn_ / 12), rng, take_.get(m), slur_, _sp_family(name) != "pad")
                if turn_ and y is not None:                                   # played in another key and turned to this one, as off a record
                    y, early_ = CW_.turned(y, turn_), early_ * 2 ** (turn_ / 12)
                stop_ = t + d
                if a_ and early_:
                    a_ = {**a_, **({"cut": a_["cut"] + early_} if "cut" in a_ else {}), **({"glide": (a_["glide"][0], a_["glide"][1] + 1000 * early_)} if a_.get("glide") else {})}
            else:
                y = inst.render(m_ + turn_, v, (d * sh_["len"] if sh_ else d) / 2 ** (turn_ / 12), rng)
                if turn_ and y is not None:
                    y = CW_.turned(y, turn_)
            if a_ and y is not None:
                y = _articulate(y, a_, ham_ is not None)
            if bright_ and y is not None:                                     # one recorded strength only: a harder hit is brighter
                y = _onepole(y, (4500.0 + 16000.0 * float(v) ** 1.5) if v8_ else (2500.0 + 12000.0 * float(v) ** 1.5))
            if v12_ and y is not None:
                y = _hand(y, v, vmid_, _sp_family(name), bright_, rng_h)
                if part in ("lead", "counter") and int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 57 and _sp_family(name) in ("winds", "strings", "choir"):
                    y = y * _line(v, vmid_, t, m, S)                          # a player leans into some notes and lets others go
            if a_ and a_.get("damp") and y is not None and hasattr(inst, "release_note"):
                yr_ = inst.release_note(m_, v, rng)                           # the key's own release (felt and dampers)
                if yr_ is not None:
                    yr_ = both_ears(yr_, ear_ / 2) if ear_ < 30 else yr_
                    _place(mel[part], yr_, t + a_.get("cut", d) - early_ + off_, pan_)
            if sh_ and y is not None and sh_["att"] > 0:                      # a softer start for this part (this beat)
                a_ = min(len(y), int((sh_["att"] + early_) * SR))
                if a_ > 1:
                    y = y.copy()
                    y[:a_] *= np.linspace(0.0, 1.0, a_, dtype=np.float32)[:, None]
            if ear_ < 30:
                y = both_ears(y, ear_ / 2)
            _place(mel[part], y, t - early_ + off_ if v43_ else t + rng.uniform(-0.004, 0.004) if part != "chords" else t, pan_)   # (43: the players have placed it, no dice on top)
        if getattr(S, "human", False):                                        # the genre's colour for this kind of instrument
            import session_player as SP_
            col_ = (SP_.colour6(S.genre, SP_.family(name), _own_feel(S)) if getattr(S, "v6", False)
                    else (SP_.feel(S.genre).get("colour") or {}).get(SP_.family(name)))
            if col_ and v8_ and col_[1]:                                      # v8: the genre's grit and low cut stay,
                col_ = (col_[0], max(col_[1], AIR_LP8), col_[2])              # its top no longer dulls the instrument
            if col_:
                mel[part] = _colour(mel[part], *col_)
            if getattr(S, "v6", False) and getattr(S, "moods", None):
                mc_ = SP_.mood_colour(S.moods, SP_.family(name))
                if mc_ and v8_ and mc_[1]:
                    mc_ = (mc_[0], max(mc_[1], AIR_LP8_MOOD), mc_[2])           # a dark mood: darker, never dull
                if mc_:
                    mel[part] = _colour(mel[part], *mc_)
        fc_ = TONES.get(de_["tone"].get(part, "open"))
        if fc_:                                                               # this beat's colour for the part
            r0_ = float(np.sqrt(np.mean(mel[part] ** 2))) + 1e-9
            mel[part] = _onepole(_onepole(mel[part], fc_, "lp"), fc_ * 1.3, "lp").astype(np.float32)
            mel[part] *= min(1.6, r0_ / (float(np.sqrt(np.mean(mel[part] ** 2))) + 1e-9))   # same level, new colour
        if way_ and not any((getattr(S, "feel", None) or {}).get(k_) for k_ in ("tone", "tone_chords")):   # (his own tone stays)
            mel[part] = CW_.sound(S, mel[part], SR, _onepole)
        if getattr(S, "v5", False) and not getattr(S, "featured", None):
            if getattr(S, "v30", False) and not getattr(S, "remix", False):
                import density as DENSE
                mel[part] = DENSE.part(mel[part], S.genre, SR, DENSE.room(S.genre, part, int((S.replay or {}).get("variety") or 1)))                # 24 Dec: its peaks rounded off - it reads fuller at the same loudness
                S.dense = dict(getattr(S, "dense", None) or {}, parts=True)
            if getattr(S, "gf", False) and (S.design or {}).get("figure"):
                import gfunk_play as GP
                mel[part] = GP.moving(mel[part], name, S.seed, SR)
                if part == "chords" and not (getattr(S, "own_aim", None) or {}).get("modern"):   # (version 72: that warmth was the cloud)
                    mel[part] = GP.warm(mel[part], SR)
            mel[part] = _producer_part(S, part, name, mel[part], prod_)       # the producer sets each part where it belongs
            if part == "arp" and getattr(S, "gf", False) and (S.design or {}).get("figure"):
                import gfunk_play as GP
                mel[part] *= 10 ** (GP.FIGURE_DB / 20.0)                      # (the funk figure is a player of the band, not a layer behind it)
            if part == "pad" and getattr(S, "choir", "") and name in ("choir", "choir_aah"):   # a choir that is there for a reason is heard (it lay 25 dB under the beat)
                import choirs as CH_
                mel[part] *= 10 ** (CH_.LOUDER[S.choir] / 20.0)
        else:
            mel[part] *= 10 ** (mix_db[part] / 20.0)
        if getattr(S, "touch", None) and not getattr(S, "remix", False) \
                and not any((getattr(S, "feel", None) or {}).get(k_) for k_ in ("tone", "tone_" + part)):   # variety 22: the sound opens toward the hook (his own tone stays)
            import touch as TOUCH
            mel[part] = TOUCH.open_up(S, mel[part], _onepole, SR, 0.4 if part in ("lead", "counter") else 1.0)
        if _keeps_sides(S):
            mel[part] = _side_by_side(mel[part], pans[part])
        e_mel[part] = float(np.mean(mel[part] ** 2))
        if keep_ is not None:
            keep_["parts"][part] = mel[part].copy()
        if part in (getattr(S, "turned_down", None) or {}):                      # it stood out (in_place.py, at the end of this function)
            mel[part] *= S.turned_down[part]
        if U_.get(part, 1.0) != 1.0:
            mel[part] *= U_[part]
    if keep_ is not None and _kept is None:
        keep_.update(used=dict(used), e_mel=dict(e_mel), prod=copy.deepcopy(prod_), dice=rng.getstate())
    if getattr(S, "gf", False) and ((S.design or {}).get("voices") or (S.design or {}).get("second")):
        import gfunk_play as GP
        GP.behind(S, mel, SR, U_)
    if getattr(S, "v5", False) and not getattr(S, "featured", None):
        _producer_carve(S, mel, prod_)                                       # room for the lead: the others step aside in its band
        S.producer_mix = prod_
    if STOP:
        STOP()
    # ---- bass / 808
    dice_.part("bass")
    if S.inst["bass"] == "808":
        flav = (variant or {}).get("808") or "warm"
        made_ = made_808(S, own_)                                             # this beat's own 808 (v13), unless he chose one
        if made_:
            import maker_808 as M8_
        if own_.get("808"):
            import my_sounds as MS_
        hold_ = _holds(S)
        for t, m, d, v, slide in S.notes["bass"]:
            if made_:
                _place(bass, np.repeat(M8_.note(made_, m, d, v, slide, hold_.get(round(t, 3)))[:, None], 2, 1) * v * 0.9, t)
                continue
            base = MS_.note_808(own_["808"], samples_dir, lib, m, SR) if own_.get("808") else None   # his 808 (20 Dec)
            if base is None:
                base = lib.bass808(flav, m, SR) if lib else None
            if base is None:
                continue
            m_s = 24 + (m - 24) % 12
            r0 = 2 ** ((m - m_s) / 12.0)
            L = int(min(d + 0.03, 4.0) * SR)
            ratio = np.full(L, r0)
            if slide is not None:                                          # the 808 glides into the next note
                g0 = max(0, L - int(min(0.18, d * 0.4) * SR))
                ramp = np.linspace(0, 1, L - g0) if L > g0 else np.zeros(0)
                ratio[g0:] = r0 * 2 ** ((slide - m) / 12.0 * ramp)
                if hold_.get(round(t, 3)):
                    g_, h_ = hold_[round(t, 3)]
                    ratio = r0 * 2 ** ((slide - m) / 12.0 * np.clip((np.arange(L) / SR - (d - h_ - g_)) / g_, 0.0, 1.0))
            pos = np.cumsum(ratio) - ratio[0]
            pos = pos[pos < len(base) - 1]
            y = np.interp(pos, np.arange(len(base)), base).astype(np.float32)
            f = min(len(y), int((0.05 if getattr(S, "v12", False) else 0.015) * SR))   # v12: a note let go early ends softly
            if f:
                y[-f:] *= np.linspace(1, 0, f)
            if getattr(S, "v12", False) and len(y) > 200:
                y = _touch_808(y, m, d, v, slide)
            _place(bass, np.repeat(y[:, None], 2, 1) * v * 0.9, t)
        used["bass"] = f"808 '{flav}'" if not made_ else f"808 made for this beat ({M8_.SAYS[made_['name']]})"
        if S.genre == "phonk" and not made_:   # a reese layer under the 808: the slow-beating, gritty low-mid phonk carries
            rz = INS.get("reese", samples_dir, ffmpeg)
            if rz is not None:
                for t, m, d, v, _ in S.notes["bass"]:
                    y_ = rz.render(m + 12 if m < 30 else m, v, d, rng)
                    if y_ is not None:
                        _place(bass, y_ * 0.35, t)
                used["bass"] += " + reese layer"
    else:
        inst = INS.get(S.inst["bass"], samples_dir, ffmpeg)
        if inst is not None and getattr(S, "v43", False) and S.inst["bass"] in INS.UPGRADE43:
            inst = INS.get(INS.UPGRADE43[S.inst["bass"]], samples_dir, ffmpeg) or inst
        inst = INS.closest(inst, S)
        if inst is not None:
            bart_ = (getattr(S, "art", None) or {}).get("bass") or {}
            knobs_, end_ = (getattr(S, "design", None) or {}).get("bass_patch") if S.inst["bass"] == "moog_bass" else None, None
            if S.inst["bass"] == "moog_bass":
                inst.patch = knobs_
            if hasattr(inst, "steady"):
                inst.steady = bool(getattr(S, "v43", False)) and not getattr(S, "remix", False)
            hold_, played_, last_, take_ = _holds(S), [], None, {}
            v41b_ = bool(getattr(S, "v41", False)) and not getattr(S, "remix", False)
            for t, m, d, v, _ in S.notes["bass"]:
                came_ = last_ - m if last_ is not None and end_ is not None and t - end_ <= 0.06 and abs(last_ - m) <= 7 and S.inst["bass"] == "moog_bass" else 0
                last_ = m
                if knobs_ or v41b_:
                    if end_ is None or t - end_ > 0.06:                       # it glides between joined notes only
                        inst.last = None
                    end_ = t + d
                early_, a_ = 0.0, bart_.get(round(t, 3)) if bart_ else None
                if v41b_ and getattr(S, "v43", False) and hasattr(inst, "perform"):   # a tuba speaks late: its player starts early, so it lands with the kick
                    yb_, early_, take_[m] = inst.perform(m, v, d, rng, take_.get(m))
                    a_ = {**a_, "cut": a_["cut"] + early_} if a_ and "cut" in a_ else a_
                else:
                    yb_ = inst.render(m, v, d, rng)
                if a_ and yb_ is not None:
                    yb_ = _articulate(yb_, a_)
                if _ is not None and yb_ is not None and getattr(S, "v13", False):   # a synth bass glides out of its note too
                    yb_ = _slide_out(yb_, d + early_, _ - m, hold_.get(round(t, 3)))
                _place(bass, yb_, t - early_)
                yb_ = yb_[int(early_ * SR):] if early_ and yb_ is not None else yb_   # (the sub under it follows from the beat on)
                if v41b_:
                    played_.append((t, m, d, v, a_, _, yb_, came_))
            used["bass"] = S.inst["bass"]
        # a clean sine SUB under the bass guitar / upright / moog (their samples carry little below 120 Hz - the
        # references' low end comes from here): follows every note, an octave down when the note sits above ~110 Hz
        sub_ = np.zeros_like(bass)
        real_ = _under(S, played_, hold_) if inst is not None and v41b_ else []
        for t, x_ in real_:
            _place(sub_, np.repeat(x_[:, None], 2, 1), t)
        for t, m, d, v, _ in S.notes["bass"] if not real_ else ():
            f_ = 440.0 * 2 ** ((m - 69) / 12)
            while f_ > (80.0 if getattr(S, "remix", False) else 110.0):     # (a remix has nobody after this who fetches its low end back)
                f_ /= 2
            L_ = int(max(0.08, d) * SR)
            tt_ = np.arange(L_) / SR
            env_ = np.minimum(1.0, tt_ / 0.006) * np.minimum(1.0, (L_ / SR - tt_) / 0.03)
            y_ = (np.sin(2 * np.pi * f_ * tt_) * env_ * v).astype(np.float32)
            _place(sub_, np.repeat(y_[:, None], 2, 1), t)
        rb_ = float(np.sqrt(np.mean(bass ** 2))) + 1e-9
        rs_ = float(np.sqrt(np.mean(sub_ ** 2))) + 1e-9
        bass += sub_ * (1.0 * rb_ / rs_)
        used["bass"] = (used["bass"] + " + sine sub") if used.get("bass") else "sine sub"
    if STOP:
        STOP()
    # ---- drums: the beat's signature kit variant
    dice_.part("drums")
    if _dice:
        return S.dice
    hats_bus = np.zeros_like(drums)
    tg_ = {}                                                                  # Pro export: each drum on its own
    import pressed as PRESS_
    import house as HANDS_
    hands_want_ = None if any(p_ == "perc" for p_ in own_) or U_.get("perc", 1.0) != 1.0 else HANDS_.hands_wanted(S)
    shake_bus = np.zeros_like(drums) if hands_want_ is not None and "hat" not in own_ and U_.get("hats", 1.0) == 1.0 and ((getattr(S, "design", None) or {}).get("timekeeper") or {}).get("kind") == "shaker" else None
    hands_bus = np.zeros_like(drums) if hands_want_ is not None else None     # version 71: afro house's hand drums are heard
    press_ = PRESS_.on(S)                                                     # version 55: drums like a break cut from a record
    import drums_free as FREE_
    free_ = FREE_.on(S)                                                       # version 67: every drum by itself, no hit holds another down
    kick_bus = np.zeros_like(drums) if free_ or press_ and "kick" not in own_ else None
    snare_bus = np.zeros_like(drums) if free_ else None
    kit = (variant or {}).get("kit") or "classic"
    parts = {}
    tk_ = None
    strokes_ = {}
    one_ = ONE_ = hat32_ = None
    if lib and getattr(S, "v32", False) and not getattr(S, "remix", False) and not (((getattr(S, "replay", None) or {}).get("follow") or {}).get("like")):
        import oneoff as ONE_
        one_ = getattr(S, "oneoff", None)
        his_ = (getattr(S, "feel", None) or {}).get("keeper")
        if one_ and his_ in ONE_.HIS and one_["hat"]["kind"] not in ONE_.HIS[his_] + ("beads", "sand", "analog"):   # he picked another timekeeper in the Mixer since
            one_ = S.oneoff = dict(one_, hat=ONE_.design(S.genre, S.seed, None, his_)["hat"])
        if not one_:                                                          # made once, when the beat is played for the first time; kept with it
            H_, homes_ = {}, []
            for x_ in recent_beats(None, HISTORY_KEEP):
                if x_.get("genre") == S.genre and ((x_.get("design") or {}).get("oneoff") or {}).get("home"):
                    homes_.append(x_["design"]["oneoff"]["home"])
                for p_, h_ in (((x_.get("design") or {}).get("oneoff") or {}).get("heard") or {}).items():
                    H_.setdefault(p_, []).append(h_)
            one_ = S.oneoff = ONE_.design(S.genre, S.seed, H_, (getattr(S, "feel", None) or {}).get("keeper"), (getattr(S, "design", None) or {}).get("style") or "", getattr(S, "tonic", 0) or 0, (getattr(S, "own_aim", None) or {}).get("high") or .015, homes=homes_,
                                               kind=((getattr(S, "design", None) or {}).get("timekeeper") or {}).get("kind"))
            if getattr(S, "replay", None) is not None:
                S.replay["oneoff"] = one_
            S.design["oneoff"] = {"heard": one_["heard"], **({"home": one_["home"]} if one_.get("home") else {})}
    if lib:
        kit_his_ = "kit" in ((getattr(S, "mix_edit", None) or {}).get("swapped") or []) or any(_wnum(w_) != 1 for w_ in (((getattr(S, "prefs", None) or {}).get("inst") or {}).get("kit") or {}).values())
        from_ = {}
        if not kit_his_ and (getattr(S, "feel", None) or {}).get("drum_variety") != "same":   # version 49, r&b and drill: a short snare and clap (genre_ways.py)
            import genre_ways as GW_
            from_ = GW_.recordings(S)
        for p, (folder, suffix) in {"kick": ("kick", ""), "snare": ("snare", ""), "clap": ("clap", "_layered"), "hat": ("hat_closed", ""),
                                     "ohat": ("hat_open", ""), "rim": ("rim", ""), "crash": ("cymbals", "")}.items():
            if p == "crash":
                import os
                cp = os.path.join(lib.built, "cymbals", f"crash_{kit}.wav")
                cs_ = ((getattr(S, "design", None) or {}).get("groove") or {}).get("crash_sound")
                if cs_ and os.path.exists(os.path.join(lib.built, "cymbals", f"crash_{cs_}.wav")):
                    cp = os.path.join(lib.built, "cymbals", f"crash_{cs_}.wav")
                parts[p] = lib._load(cp, SR) if os.path.exists(cp) else None
            else:
                parts[p] = lib.drum(folder, from_.get(p, kit), SR, suffix)
        # ---- the engineer's per-sound tone (MooNxShaDoOW 16 Dec: 'softer hats, punchier kicks and snares'), before any hit
        #      is placed: hats lose their brittle fizz above ~9 kHz but keep the 6-9 kHz shimmer that makes them hats;
        #      kick + snare get their first ~10 ms lifted (snap) and the snare a touch of saturation (crack)
        # MooNxShaDoOW 17 Dec (pm): 'they all have similar instrument clicking' - every kit had 60% of ONE recorded hat blended
        # in, so every genre ticked with the same hat. Now each genre has its OWN hat (HAT_TONE): its kit's hat, a dusty
        # or clean recorded one, or a soft shaker-like one - each with its own top and attack
        bl_, src_, fc_, _a, _d = HAT_TONE.get(S.genre, HAT_TONE["_"])
        if not kit.startswith("break") and bl_ > 0:
            for p_, fo_ in (("hat", "hat_closed"), ("ohat", "hat_open")):
                real_ = lib.drum(fo_, src_, SR)
                if parts.get(p_) is not None and real_ is not None:
                    a_, b_ = np.asarray(parts[p_], np.float32), np.asarray(real_, np.float32)
                    L_ = max(len(a_), len(b_))
                    ra_, rb_ = float(np.sqrt(np.mean(a_ ** 2))) + 1e-9, float(np.sqrt(np.mean(b_ ** 2))) + 1e-9
                    m_ = np.zeros(L_, np.float32)
                    m_[:len(a_)] += (1 - bl_) * a_
                    m_[:len(b_)] += bl_ * b_ * (ra_ / rb_)
                    parts[p_] = m_ * (float(np.abs(a_).max()) / (float(np.abs(m_).max()) + 1e-9))
        for p_ in ("hat", "ohat"):
            if parts.get(p_) is not None:
                parts[p_] = _soft_top(parts[p_], fc_)
        if getattr(S, "v30", False) and not getattr(S, "remix", False):
            import density as DENSE
            for p_ in ("snare", "clap"):
                if parts.get(p_) is not None and p_ not in own_:
                    parts[p_] = DENSE.snare(parts[p_], S.genre, SR)
        tk_ = (getattr(S, "design", None) or {}).get("timekeeper")
        if tk_ and parts.get("hat") is not None and "hat" not in own_:        # variety 16: this beat's own timekeeper (timekeeper.py)
            import timekeeper as TK
            src2_ = None
            if tk_["kind"] in TK.RECORDED:
                src2_ = lib.drum("hat_closed", TK.RECORDED[tk_["kind"]], SR)
            elif tk_["kind"] == "kit":
                src2_ = lib.drum("hat_closed", kit, SR)
            elif tk_["kind"] in ("shaker", "tamb"):
                hs_ = INS.hand_perc("shaker" if tk_["kind"] == "shaker" else "tambourine", samples_dir, ffmpeg)
                src2_ = hs_[(S.seed or 0) % len(hs_)] if hs_ else None
            _b, _s, _f, at_, de_ = HAT_TONE.get(S.genre, HAT_TONE["_"])       # the old hat as it used to sound = the loudness limit
            old_ = np.asarray(parts["hat"], np.float32)[: int(0.12 * SR)].copy()
            old_ *= np.exp(-np.arange(len(old_)) / (min(de_, 0.035) * SR))
            parts["hat"] = TK.sound(tk_, old_, src2_)
            used["timekeeper"] = TK.say(tk_)
            if one_ and (getattr(S, "feel", None) or {}).get("drum_variety") != "same":   # variety 32: made for this beat only, every stroke another one
                hat32_ = ONE_.takes(one_["hat"], old_, 7, tk_["level_db"])
                used["timekeeper"] = ONE_.say(one_, S)
        else:
            tk_ = None
        if parts.get("rim") is not None:                                      # the groove layer's rims: woody, not a tick
            parts["rim"] = _soft_top(parts["rim"], 5000.0)
        for p_, amt_, tau_ in (("kick", 0.4, 0.010), ("snare", 0.45, 0.008), ("clap", 0.3, 0.006)):
            if parts.get(p_) is not None:
                parts[p_] = _snap(parts[p_], amt_, tau_, sat=0.25 if p_ == "snare" else 0.0)
        if S.genre in ("boom bap", "lo-fi"):                                   # dusty, sampler-style snare + clap: the crack
            for p_ in ("snare", "clap"):                                      # stays, the fizz above it goes (17 Dec: the
                if parts.get(p_) is not None:                                 # snare's top ticked 28 dB in a warm mix)
                    parts[p_] = (0.35 * parts[p_] + 0.65 * _soft_top(parts[p_], 6500.0)).astype(np.float32)
        bare_ = np.array(parts["snare"]) if DP.mine(S) and parts.get("snare") is not None else None   # drill and phonk: the clap lies on the backbeat only
        bb_ = (getattr(S, "design", None) or {}).get("backbeat") if parts.get("clap") is not None and parts.get("snare") is not None and not {"snare", "clap"} & set(own_) else None
        lone_ = np.asarray(parts["snare"], np.float32).copy() if bb_ else None   # version 41 (trap_family.backbeat): the snare without the clap, for soft hits and bare backbeats
        if parts.get("clap") is not None and parts.get("snare") is not None and S.genre in ("drill", "trap", "phonk", "rage", "plugg"):
            L_ = max(len(parts["snare"]), len(parts["clap"]))
            bb = np.zeros(L_, np.float32)
            bb[:len(parts["snare"])] += 0.65 * parts["snare"]
            import backbeat as BACK_
            under_, wait_ = BACK_.beside(S) if BACK_.on(S) and not {"snare", "clap"} & set(own_) else (1.0, 0)   # version 53: the clap lies under the snare, not on it
            bb[wait_:len(parts["clap"])] += 0.65 * under_ * parts["clap"][:len(parts["clap"]) - wait_]
            parts["snare"] = bb / (np.abs(bb).max() + 1e-9)
        # ---- the beat's drum character (20 Dec pm, MooNxShaDoOW: "drums need to be varied, some of them sound the same"):
        #      the kits' snares, claps and rims were nearly the same sound in every kit - now each beat tunes and colours
        #      its kit a little (seeded by the beat, so a re-play sounds the same); 'Drum variety' in the Mixer: same / normal / wide
        dv_ = (getattr(S, "feel", None) or {}).get("drum_variety") or "normal"
        S.drum_character = {}
        if dv_ != "same":
            import my_sounds as MS_
            S.drum_character = drum_character(S.seed, dv_, [p_ for p_ in DRUM_CHAR if parts.get(p_) is not None and p_ not in own_])
            for p_, rec_ in S.drum_character.items():
                parts[p_] = MS_.process_drum(parts[p_], rec_, "drum")
        dk_ = (getattr(S, "design", None) or {}).get("drumkit")
        if one_ and dk_ and dv_ != "same":
            dk_ = dict(dk_, kick=one_["kick"], snare=one_["snare"], clap=one_["clap"])
            if not kit_his_:
                if parts.get("ohat") is not None and "ohat" not in own_:
                    parts["ohat"] = ONE_.takes(one_["ohat"], parts["ohat"], 1, 0.0, ONE_.open_hat)[0]
                    dk_["ohat"] = None
                    S.drum_character.pop("ohat", None)
                if parts.get("rim") is not None and "rim" not in own_:
                    parts["rim"] = ONE_.takes(one_["rim"], parts["rim"], 1)[0]
                    S.drum_character.pop("rim", None)
            if parts.get("crash") is not None:
                parts["crash"] = ONE_.recolour(parts["crash"], one_["crash"])
        if dk_ and dv_ != "same" and not kit_his_:                             # variety 21: built for this beat, the kit's recording inside (maker_drums.py)
            import maker_drums as MD_
            if lone_ is not None and dk_.get("snare"):
                kit_ = lone_
                lone_ = np.asarray(MD_.snare(dk_["snare"], kit_), np.float32)
                if one_:
                    lone_ = ONE_.tame(lone_, kit_, TUNE_.get("clap.fizz_db", (getattr(S, "design", None) or {}).get("style"), S.genre))
                    if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 42:
                        lone_ = ONE_.seat(lone_, kit_, "snare")
            for p_ in ("kick", "snare", "clap", "ohat"):
                if parts.get(p_) is not None and p_ not in own_ and dk_.get(p_):
                    kit_ = parts[p_]
                    made_ = dict(dk_[p_], rec=max(dk_[p_]["rec"], GW_.MOSTLY), **({"in": None} if "in" in dk_[p_] else {})) if p_ in from_ else dk_[p_]
                    parts[p_] = getattr(MD_, p_)(made_, kit_)
                    if one_ and p_ in ("snare", "clap") and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 33:
                        parts[p_] = ONE_.tame(parts[p_], kit_, TUNE_.get("clap.fizz_db", (getattr(S, "design", None) or {}).get("style"), S.genre))
                    if one_ and p_ != "ohat" and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 42:
                        parts[p_] = ONE_.seat(parts[p_], kit_, p_)
                    S.drum_character.pop(p_, None)
            if (getattr(S, "design", None) or {}).get("gate") and parts.get("snare") is not None and "snare" not in own_:   # the 80s room behind the snare (rnbpop.py)
                import rnbpop as RP_
                parts["snare"] = RP_.shut_room(parts["snare"], S.design["gate"], S.seed, SR)
            used["drums"] = MD_.say(dk_).replace("drums built for this beat: ", "")
        if bare_ is not None:
            parts["snare_alone"] = None if "snare" in own_ else DP.alone(bare_, parts["snare"], (dk_ or {}).get("snare") if dv_ != "same" and not kit_his_ else None)
        # ---- his own drums (20 Dec): a drum he shaped in the Sound editor replaces the kit's - after the engineer's
        #      passes above, so it plays exactly as he made and heard it in the editor
        if any(p_ in own_ for p_ in DRUM_ROLES):
            import my_sounds as MS_
            for p_ in DRUM_ROLES:
                if p_ in own_:
                    y_ = MS_.drum_strokes(own_[p_], samples_dir, lib, SR)
                    if y_:
                        parts[p_] = y_[0]
                        if len(y_) > 1:                                       # several files of it: they take turns instead of the takes below
                            strokes_[p_] = y_
                    else:
                        S.own_drums.pop(p_, None)
    cow = None
    try:
        import glob, os
        cw = sorted(glob.glob(os.path.join(samples_dir, "_packs", "VSCO2_CE", "*", "Percussion", "Cowbell1_Hit_v3*")))
        if cw:
            cow = INS._decode(cw[0], ffmpeg).mean(axis=1)
    except Exception:
        cow = None
    if DP.mine(S):                                                            # the drum bell is a soft 808 tone, not an orchestra's
        cow = DP.tick(S.seed)
    hat_pan = {"hat": tk_["pan"] if tk_ else 0.18, "ohat": -0.15, "perc": 0.3, "rim": -0.2, "scratch": 0.25, "chop": -0.2}
    if ear_ < 30:
        hat_pan = {k_: max(-far_, min(far_, v_)) for k_, v_ in hat_pan.items()}
    scr_ = [INS.scratch(rng.uniform(0.35, 0.6), rng) for _ in range(3)] if any(p_ == "scratch" for _, p_, _ in S.drums) else []
    chops_ = list(getattr(S, "chops", None) or [])
    if not chops_ and any(p_ == "chop" for _, p_, _ in S.drums):   # no song vocal (a new beat): the choir, chopped low
        ch_ = INS.get("choir_aah", samples_dir, ffmpeg) or INS.get("choir", samples_dir, ffmpeg)
        if ch_ is not None:
            for m_ in (S.tonic + 48, S.tonic + 51, S.tonic + 55):
                y_ = ch_.render(m_, 0.8, 0.16, rng)
                if y_ is not None:
                    y_ = y_.mean(axis=1)[: int(0.2 * SR)].copy()
                    y_ *= np.exp(-np.arange(len(y_)) / (0.07 * SR))
                    chops_.append(y_ / (np.abs(y_).max() + 1e-9))
    k_chop = 0
    PERC_BY_GENRE = {"r&b": ["shaker", "conga", "bongos"], "g-funk": ["tambourine", "shaker", "conga"],
                     "boom bap": ["tambourine", "bongos"], "lo-fi": ["shaker", "bongos"], "hip hop": ["tambourine", "conga"],
                     "trap": ["conga", "bongos"], "plugg": ["conga", "shaker"], "pop": ["tambourine", "shaker"]}
    if getattr(S, "v41", False) and not getattr(S, "remix", False):
        PERC_BY_GENRE.update({"drill": ["conga"], "phonk": ["conga"]})        # a low drum, not the rim again
    want_p = [k for k in INS.HAND_PERC if re.search(rf"\b{k[:5]}", (getattr(S, "words", "") or "").lower())]   # he named one
    hp_ = []
    try:
        try:
            import house as HOUSE_
            PERC_BY_GENRE = {**PERC_BY_GENRE, **({S.genre: [S.design["house"]["hands"]]} if S.design.get("style") in HOUSE_.STYLES else {})}
        except (ImportError, AttributeError, KeyError):
            pass
        kind_ = want_p[0] if want_p else (S.design or {})["hand"] if getattr(S, "gf", False) and (S.design or {}).get("hand") else (rng.choice(PERC_BY_GENRE[S.genre]) if S.genre in PERC_BY_GENRE else None)
        hp_ = INS.hand_perc(kind_, samples_dir, ffmpeg) if kind_ else []
        S.perc_kind = kind_ if hp_ else None
        if one_ and hp_:
            hp_ = [ONE_.recolour(x_, one_["perc"]) for x_ in hp_]
    except Exception:
        hp_ = []
    group_ = {}
    if hp_ and (S.design or {}).get("group") and not want_p and not getattr(S, "remix", False):   # version 60, afro house: toms and a second hand drum
        try:
            group_ = HOUSE_.strokes(S, INS, samples_dir, ffmpeg, kit)
        except Exception:
            group_ = {}
    k_perc = 0
    hat_rr, last_rr = [], -1                                              # MooNxShaDoOW 17-18 Dec, trap 'ticky hats': every hat
    if parts.get("hat") is not None:                                      # was the SAME sample = a machine-gun tick. Now
        h0 = np.asarray(parts["hat"], np.float32)                         # three takes of it (slightly retuned, one a
        for ratio_, dark_, skip_ in ((1.0, False, 0), (0.976, True, 0), (1.022, False, int(0.0004 * SR))):   # touch darker,
            pos_ = np.arange(skip_, len(h0) - 1, ratio_)                  # one with a softer transient), never the same
            x_ = np.interp(pos_, np.arange(len(h0)), h0).astype(np.float32)   # one twice in a row, and every hit a little
            if dark_:                                                     # louder or softer - like a player
                x_ = (0.6 * x_ + 0.4 * np.asarray(_soft_top(x_, 7000.0), np.float32)).astype(np.float32)
            hat_rr.append(x_ / (np.abs(x_).max() + 1e-9) * float(np.abs(h0).max()))
        if hat32_:
            hat_rr = hat32_
        hat_rr = strokes_.get("hat") or hat_rr
    import backbeat as BACK_
    import drum_home as HOME_
    if lib and one_ and one_.get("home") and not kit_his_ and dv_ != "same":  # version 67: every genre has drums of its own (drum_home.py); the steps below keep them in place
        parts, hat_rr, more_ = HOME_.settle(S, parts, hat_rr if hat32_ and not strokes_.get("hat") else [], set(own_), {"lone": lone_, "bare": parts.get("snare_alone")}, one_["home"], old_hats=hat_rr)
        lone_ = more_.get("lone")
        if more_.get("bare") is not None:
            parts["snare_alone"] = more_["bare"]
    lost_, e53_ = {}, [0.0, 0.0]                                              # what the backbeat gave up: bass and melody are set by the drums, they must not follow it down
    if lib and BACK_.on(S) and not kit_his_:                                   # version 53: the crack stays, the rest falls away (backbeat.py)
        st_ = (getattr(S, "design", None) or {}).get("style") or ""
        if BACK_.calm(S) and parts.get("kick") is not None and "kick" not in own_:   # version 56: no hand on a box
            was_ = float(np.sum(np.asarray(parts["kick"], np.float32) ** 2))
            parts["kick"] = BACK_.unbox(parts["kick"], S.genre, S.seed, **BACK_.no_box(S))
            lost_["kick"] = was_ / max(1e-9, float(np.sum(np.asarray(parts["kick"], np.float32) ** 2)))
        for p_ in ("snare", "clap", "snare_alone"):
            if parts.get(p_) is not None and p_.split("_")[0] not in own_:
                was_ = float(np.sum(np.asarray(parts[p_], np.float32) ** 2))
                parts[p_] = BACK_.shape(parts[p_], S.genre, st_, S.seed, p_.split("_")[0], p_ == "snare" and bool((getattr(S, "design", None) or {}).get("gate")), **BACK_.fall(S, (press_ or {}).get("tight", 1.0)))
                if "_" not in p_:
                    lost_[p_] = was_ / max(1e-9, float(np.sum(parts[p_] ** 2)))
        if lone_ is not None:
            lone_ = BACK_.shape(lone_, S.genre, st_, S.seed, **BACK_.fall(S, (press_ or {}).get("tight", 1.0)))
    # every hit a little different (20 Dec pm): kick, snare, clap, rim and open hat get 3 takes each, never the same one
    # twice in a row (the hats already had theirs). His own drum's 'Hit variation' sets how different its takes are.
    takes_, last_t = {}, {}
    dv_ = (getattr(S, "feel", None) or {}).get("drum_variety") or "normal"
    if dv_ != "same":
        import my_sounds as MS_
        own_r = {}
        try:
            snd_ = MS_.load(samples_dir)["sounds"] if own_ else {}
            own_r = {p_: (snd_.get(i_) or {}).get("recipe") or {} for p_, i_ in own_.items()}
        except Exception:
            pass
        for p_ in DRUM_CHAR:
            if parts.get(p_) is None or p_ in strokes_:
                continue
            amt_ = float(own_r[p_].get("vary", 0.5)) if p_ in own_r else 0.5
            amt_ *= 1.0 if dv_ == "normal" else 1.6
            if amt_ > 0:
                takes_[p_] = MS_.drum_takes(parts[p_], amt_, 3, seed=zlib.crc32(f"{S.seed or 1}:{p_}".encode()), part=p_)
    takes_.update({p_: y_ for p_, y_ in strokes_.items() if p_ != "hat"})
    rr_t = random.Random(f"{S.seed or 1}:takes")
    v41_ = bool(getattr(S, "v41", False)) and not getattr(S, "remix", False)
    shut_ = sorted(t_ for t_, p_, _ in S.drums if p_ in ("hat", "ohat")) if v41_ and (
        not tk_ or ((one_ or {}).get("hat") or {}).get("kind") in ("stick", "loose", "foot", "analog")) else []   # (a shaker closes nothing)
    soft_, soft_c = {}, {}
    if getattr(S, "touch", None):
        for _, p_, v_ in S.drums:
            if p_ in ("kick", "snare", "clap", "rim"):
                soft_[p_] = max(soft_.get(p_, 0.0), v_)
    hits_ = S.drums
    if lib and from_ and parts.get("clap") is not None and not {"snare", "clap"} & set(own_):   # version 49, r&b and drill: in some beats a clap alone
        hits_ = GW_.clapped(S, hits_)
    if S.genre == "g-funk" and parts.get("clap") is not None and int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 40:
        # 25 Dec, MooNxShaDoOW: "we want beat lab to mimic westcoast 90 sound": a clap lies on the snare on 2 and 4. The genre's notes always said so, it never played.
        claps_ = [t_ for t_, p_, _ in hits_ if p_ == "clap"]
        beat_ = S.bar_s / 4
        on_ = lambda t_: abs((t_ / beat_ - 1 + 1) % 2 - 1) < .16              # the backbeat only: ghosts and fills are the snare alone
        where_, much_ = lambda t_: True, .8
        if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 52:   # not in every beat, and not on every snare
            rc_ = random.Random(f"{S.seed or 1}:gfunk-clap")
            way_, much_ = rc_.choices(("both", "hook", "four", "none"), (4, 3, 1, 2))[0], rc_.uniform(.5, .72)
            hooks_ = [(b0_ * S.bar_s - .1, (b0_ + nb_) * S.bar_s - .1) for nm_, b0_, nb_ in S.sections if nm_.startswith("hook")]
            where_ = {"both": lambda t_: True, "none": lambda t_: False, "hook": lambda t_: any(a_ <= t_ < e_ for a_, e_ in hooks_), "four": lambda t_: (t_ / beat_ + .5) % 4 >= 3}[way_]
        hits_ = sorted(hits_ + [(t_ + .004, "clap", much_ * v_) for t_, p_, v_ in hits_ if p_ == "snare" and v_ > .7 and on_(t_) and where_(t_)
                                and not any(abs(t_ - c_) < .05 for c_ in claps_)], key=lambda h_: h_[0])
    held_ = {}
    back_ = __import__("genre_ways").drum_gain(S)                               # version 50, detroit: snare and hats further back
    lev53_ = {p_: g_ for p_, g_ in BACK_.level(S).items() if p_ not in own_}
    back_ = {p_: back_.get(p_, 1.0) * lev53_.get(p_, 1.0) for p_ in {*back_, *lev53_}}
    own_mix_ = getattr(S, "remix", False) or (((getattr(S, "replay", None) or {}).get("follow") or {}).get("like"))   # (a beat like a song keeps the song's balance)
    if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 42 and not own_mix_ and U_.get("snare", 1.0) > 0:   # small drums stay behind the backbeat (in_place.py)
        import in_place as PLACE_
        held_ = PLACE_.hold(hits_, {"snare": [parts.get("snare")], "clap": [parts.get("clap")], "rim": [parts.get("rim")], "perc": hp_ or ([] if S.genre == "rage" else [parts.get("rim")]), "cowbell": [cow],
                                    "scratch": scr_, "chop": chops_, "crash": [parts.get("crash")]},
                            {"snare": GENRE_CLAP.get(S.genre, 1.0) * lev53_.get("snare", 1.0), "clap": .9 * GENRE_CLAP.get(S.genre, 1.0) * lev53_.get("clap", 1.0), "rim": .42, "perc": .35, "crash": .4, "cowbell": .25,
                             "scratch": .175 if getattr(S, "tidied", None) is not None else .35, "chop": .5}, _k_weight, (getattr(S, "design", None) or {}).get("style") or "",
                            [p_ for p_ in PLACE_.BEHIND if p_ in own_], (getattr(S, "mix_edit", None) or {}).get("extras_by"))
        S.held_back = held_
    bb_ = bb_ if lib else None
    if bb_:
        import trap_family as TF_
        lev_ = {k_: TF_.match(parts["snare"], x_, _k_weight) for k_, x_ in (("snare", lone_), ("clap", parts["clap"]))}
        if soft_.get("snare"):
            soft_["clap"] = max(soft_.get("clap", 0.0), soft_["snare"])
    for t, part, v in hits_:
        bare_hit_, own_clap_ = False, False
        if bb_ and part == "snare":
            main_ = TF_.is_main(S, t, v, bb_)
            own_clap_ = main_ and bb_["kind"] == "clap"
            part = "clap" if own_clap_ else part
            bare_hit_ = not main_ or bb_["kind"] == "snare"
        smp = parts.get(part)
        if part in takes_:
            k_t = rr_t.choice([i for i in range(len(takes_[part])) if i != last_t.get(part)])
            last_t[part] = k_t
            smp = takes_[part][k_t]
        if bare_hit_ or own_clap_:
            smp = lone_ * lev_["snare"] if bare_hit_ and not own_clap_ else smp * (lev_["clap"] / .9)   # (.9: the clap's own gain below)
        if part == "hat" and hat_rr:
            k_rr = rng.choice([i for i in range(len(hat_rr)) if i != last_rr])
            last_rr = k_rr
            smp = hat_rr[k_rr]
            v = v * (1.0 + rng.uniform(-0.06, 0.06))
        if part == "perc":
            if hp_:                                                           # real hand percussion (VCSL), round-robin
                who_ = HOUSE_.who(S, t) if group_ else None
                mate_ = group_.get(who_)
                hat_pan["perc"] = 0.0 if who_ in ("low", "mid") else -0.25 if who_ else max(-far_, min(far_, .3)) if ear_ < 30 else .3   # (toms in the middle, two hands left and right)
                smp = hp_[k_perc % len(hp_)] if mate_ is None or not len(mate_) else mate_[k_perc % len(mate_)] if isinstance(mate_, list) else mate_
                k_perc += 1
                if v41_ and kind_ in ("conga", "bongos", "darbuka"):
                    smp = _stroke(smp, v, kind_ == "conga" and S.genre == "drill")
            else:
                smp = parts.get("rim") if not (v41_ and S.genre == "rage" and U_.get("perc", 1.0) <= 1.0 or getattr(S, "gf", False) and (S.design or {}).get("hand") == "conga") else None   # (no conga here: then none, not a rim)
        if part == "cowbell":
            smp = cow
        if part == "snare" and v < 0.7 and parts.get("snare_alone") is not None:
            smp = parts["snare_alone"]
        if part == "scratch":
            smp = scr_[int(rng.random() * len(scr_))] if scr_ else None
        if part == "chop":
            smp = chops_[k_chop % len(chops_)] if chops_ else None
            k_chop += 1
        if smp is None:
            continue
        x = smp
        if part == "ohat" or (part == "hat" and not tk_):                     # (a timekeeper is already shaped)
            # MooNxShaDoOW 17 Dec: 'the clicking is annoying' - the hats were cut to 90 ms with an instant start = a 'tick'.
            # Now a soft 1.5 ms fade-in and a natural decay ('tss'), closed hats ~120 ms
            _b, _s, _f, att_ms, dec_ = HAT_TONE.get(S.genre, HAT_TONE["_"])
            L_ = int((0.12 if part == "hat" else 0.45) * SR)
            x = smp[:L_].copy()
            a_ = min(len(x), int(att_ms / 1000 * SR))
            x[:a_] *= np.linspace(0, 1, a_)
            x *= np.exp(-np.arange(len(x)) / ((min(dec_, 0.035) if part == "hat" else 0.18) * SR))   # (MooNxShaDoOW 17 Dec 'echoing hat':
            if part == "hat":                                                 #  the recorded hats rattle again 35-60 ms
                k_ = int(0.03 * SR)                                           #  after the hit - closed hats now end
                if len(x) > k_:                                               #  before it)
                    x[k_:] *= np.exp(-np.arange(len(x) - k_) / (0.006 * SR))
            x[-200:] *= np.linspace(1, 0, min(200, len(x)))
            if part == "ohat" and shut_:                                      # one pair of hats: the next stroke closes them
                k_ = bisect.bisect_right(shut_, t + 0.03)
                e_ = int((shut_[k_] - t + 0.008) * SR) if k_ < len(shut_) else len(x)
                if 400 < e_ < len(x):
                    x = x[:e_]
                    x[-352:] *= np.linspace(1, 0, 352)
        if part in ("rim", "perc", "cowbell", "scratch", "chop"):   # every small tick gets a soft start too (no clicks)
            x = np.asarray(x, np.float32).copy()
            a_ = min(len(x), int(0.0015 * SR))
            x[:a_] *= np.linspace(0, 1, a_)
        if soft_ and part in soft_ and v < 0.93 * soft_[part]:                 # variety 22: a softer hit is a duller hit, not the same one turned down
            q_ = round(v / soft_[part] * 12)
            c_k = (part, id(smp), q_)
            if c_k not in soft_c:
                soft_c[c_k] = _onepole(np.asarray(x, np.float32)[:, None], 3200.0 + 13000.0 * (q_ / 12) ** 1.6, "lp")[:, 0]
            x = soft_c[c_k]
        y = np.repeat((x * v)[:, None], 2, 1)
        gain = {"kick": 0.85, "snare": 1.0, "clap": 0.9, "hat": 0.52, "ohat": 0.4, "rim": 0.42, "perc": 0.35, "crash": 0.4, "cowbell": 0.25, "scratch": 0.35, "chop": 0.5}[part] * (KNOBS["hat_gain"] * HAT_BOOST(S) * GENRE_HAT.get(S.genre, 1.0) if part in ("hat", "ohat") else 1.0) * (GENRE_CLAP.get(S.genre, 1.0) if part in ("clap", "snare") else 1.0)
        if part == "scratch" and getattr(S, "tidied", None) is not None:          # variety 18: it answers the snare, it doesn't shout over it
            gain *= 0.5
        gain *= held_.get(part, 1.0) * back_.get(part, 1.0)
        if BACK_.on(S):
            e_ = float(np.sum(np.asarray(y, np.float32) ** 2)) * gain * gain
            e53_[0] += e_
            e53_[1] += e_ * lost_.get(part, 1.0) / lev53_.get(part, 1.0) ** 2
        u_ = U_.get(DRUM_GROUP.get(part, "perc"), 1.0)
        if drum_edit_:                                                        # his drum volumes: energy before / after
            e_ = float(np.sum(np.asarray(y, np.float32) ** 2)) * gain * gain
            e_drm[0] += e_
            e_drm[1] += e_ * u_ * u_
        if u_ <= 0.0:
            continue
        gain *= u_
        _place(hats_bus if part in ("hat", "ohat", "rim", "perc") else kick_bus if part == "kick" and kick_bus is not None else snare_bus if snare_bus is not None and part in ("snare", "clap") else drums, y * gain, t, hat_pan.get(part, 0.0))
        if part == "perc" and hands_bus is not None:
            _place(hands_bus, y * gain, t, hat_pan.get(part, 0.0))
        elif part == "hat" and shake_bus is not None:
            _place(shake_bus, y * gain, t, hat_pan.get(part, 0.0))
        if stems:
            gk_ = STEM_GROUP.get(part, "percussion")
            if gk_ not in tg_:
                tg_[gk_] = np.zeros((n, 2), np.float32)
            _place(tg_[gk_], y * gain, t, hat_pan.get(part, 0.0))
    if kick_bus is not None:
        g_ = PRESS_.press(kick_bus, press_, SR, PRESS_.hits(S, ("kick",), len(kick_bus))) if press_ and "kick" not in own_ else None
        if g_ is not None:
            kick_bus *= g_
            if "kick" in tg_:
                tg_["kick"] *= g_
        drums += kick_bus
    if snare_bus is not None:
        drums += snare_bus
    used["kit"] = kit
    if getattr(S, "drum_character", None):
        used["drum character"] = drum_character_words(S.drum_character, dv_)
    if getattr(S, "own_drums", None):                                         # the report names his own drum sounds
        try:
            import my_sounds as MS_
            nm_ = MS_.names(samples_dir)
            used["your drums"] = ", ".join(f"{MS_.PART_NAMES.get(p_, p_)}: {nm_.get(i_, i_)}" for p_, i_ in S.own_drums.items())
        except Exception:
            pass
    if STOP:
        STOP()
    # ---- space: one shared room for the melodic parts (more on pads/counter, little on the lead)
    ir = _reverb_ir((1.8 if S.genre in ("r&b", "lo-fi", "plugg") else 1.3) * (getattr(S, "design", None) or {}).get("space", 1.0), rng)
    sends = {"chords": 0.22, "lead": 0.15, "counter": 0.35, "pad": 0.4, "double": 0.35, "arp": 0.3}
    if getattr(S, "v43", False) and not getattr(S, "remix", False):
        w_ = 0.9 * KNOBS["reverb"] * GENRE_MIX.get(S.genre, {}).get("reverb", 1.0) * {"dry": 0.5, "big": 1.5}.get((getattr(S, "feel", None) or {}).get("space"), 1.0)
        S.side_most = _mono_safe(S, mel, lambda k, x: _onepole(_onepole(_conv(x * sends[k], ir), 5500.0, "lp"), 7000.0, "lp") * w_, None if keep_ is None else keep_["seen"])
    tm_, td_ = {}, {}                                                         # Pro export: the instruments, tracked one by one
    if stems:
        wk_ = 0.9 * KNOBS["reverb"] * GENRE_MIX.get(S.genre, {}).get("reverb", 1.0) \
            * {"dry": 0.5, "big": 1.5}.get((getattr(S, "feel", None) or {}).get("space"), 1.0)
        for k in mel:
            if float(np.abs(mel[k]).max()) > 0:                               # each with its own share of the room
                w_ = _onepole(_onepole(_conv(mel[k] * sends[k], ir), 5500.0, "lp"), 7000.0, "lp")
                tm_[k] = (mel[k] + w_ * wk_).astype(np.float32)
                if _keeps_sides(S):
                    tm_[k] = _lean(tm_[k], _sides(mel[k]))
    wet_in = sum(mel[k] * sends[k] for k in mel)
    wet_ = _conv(wet_in, ir)
    wet_ = _onepole(_onepole(wet_, 5500.0, "lp"), 7000.0, "lp").astype(np.float32)   # a warm room, not a bright hiss
    if ear_ < 30:                                                             # a room answers one single note differently left and right: a lone celesta was pulled into one ear
        wet_ = both_ears(wet_, ear_ / 2)
    melody = sum(mel.values()) + wet_ * 0.9 * KNOBS["reverb"] * GENRE_MIX.get(S.genre, {}).get("reverb", 1.0) \
        * {"dry": 0.5, "big": 1.5}.get((getattr(S, "feel", None) or {}).get("space"), 1.0)   # his space: less / more room too
    if _keeps_sides(S):                                                       # a steady tone and its own room add up in one ear and cancel in the other: a lead 0.7 dB to the right stood 2.1 there
        melody = _lean(melody, _sides(sum(mel.values())))
    if ear_ < 30:
        melody = both_ears(np.asarray(melody, np.float32), ear_)
    ir_k = _reverb_ir(min(0.9, 0.6 * (getattr(S, "design", None) or {}).get("space", 1.0)), rng)   # the kit's own SHORT room
    if stems:
        for k in tg_:
            td_[k] = tg_[k] if k in ("hats", "percussion") else (
                tg_[k] + _onepole(_conv(tg_[k] * 0.06, ir_k), 3500.0, "lp") * 0.5 * KNOBS["reverb"]).astype(np.float32)
        tg_ = {}
    room32_ = one_["room"] if one_ else 1.0                                   # another room every time
    if stems and one_:
        for k in td_:
            if k not in ("hats", "percussion"):
                td_[k] = (td_[k] + (room32_ - 1) * _onepole(_conv(td_[k] * 0.06, ir_k), 3500.0, "lp") * 0.5 * KNOBS["reverb"]).astype(np.float32)
    drums += _onepole(_conv(drums * 0.06, ir_k), 3500.0, "lp").astype(np.float32) * 0.5 * room32_ * KNOBS["reverb"]   # dark: no hissy tail
    # the hats + rims adapt to THIS beat (MooNxShaDoOW 17 Dec, boom bap '35 dB ticks'): in a dark mix the same hats stick out
    # far more. They may stand at most ~20 dB over the rest of the high end between hits (at most -8 dB taken)
    try:
        hop_, nn_ = 512, 1024
        def _hf_env(x_):
            m_ = x_.mean(1)[: SR * 120]
            fr_ = np.lib.stride_tricks.sliding_window_view(m_, nn_)[::hop_]
            F_ = np.abs(np.fft.rfft(fr_ * np.hanning(nn_), axis=1)) ** 2
            return F_[:, np.fft.rfftfreq(nn_, 1 / SR) > 5000].sum(1)
        h_ = _hf_env(hats_bus)
        r_ = _hf_env(drums + melody + bass)
        if h_.max() > 0:
            stick_ = 10 * np.log10((np.percentile(h_, 97) + 1e-12) / (np.median(r_ + h_) + 1e-12))
            if stick_ > 18.0:
                cut_ = min(((6.0 if stick_ > 24.0 else 3.0) if S.genre in HH else 12.0), stick_ - 18.0)   # (trap family: hats are part of the genre -
                #  18 Dec 'safe for listeners': hats that stick out over 24 dB (piercing, 2-5 kHz-sensitive ears) take up to 6 dB
                #  17 Dec: a 6 dB trim made the team hear 'trap hi-hats missing in 18 of 19 sections')
                hats_bus *= 10 ** (-cut_ / 20)
                for k in ("hats", "percussion"):
                    if k in td_:
                        td_[k] = td_[k] * 10 ** (-cut_ / 20)
                S.hat_trim = round(cut_, 1)
    except Exception:
        pass
    if getattr(S, "v30", False) and not getattr(S, "remix", False) and "hat" not in own_:   # quiet hats, not missing ones (drill, r&b: 35 dB under the snare)
        import density as DENSE
        g_, up_ = DENSE.hats(hats_bus, drums, S.genre, SR)
        if up_:
            hats_bus *= g_
            for k in ("hats", "percussion"):
                if k in td_:
                    td_[k] = td_[k] * g_
            S.dense = dict(getattr(S, "dense", None) or {}, hats=up_)
    if BACK_.on(S) and "hat" not in own_:                                     # version 53: the snare stepped back, the hats go with it
        import aims as AIMS
        g_ = lev53_.get("snare", 1.0) ** .8 * 10 ** (AIMS.heard(S)[1] / 20)   # (version 72: modern g-funk's hats are far behind)
        hats_bus *= g_
        for k in ("hats", "percussion"):
            if k in td_:
                td_[k] = td_[k] * g_
    if press_ and "hat" not in own_:
        g_ = PRESS_.press(hats_bus, press_, SR, PRESS_.hits(S, ("hat", "ohat", "rim", "perc"), len(hats_bus)))
        if g_ is not None:
            hats_bus *= g_
            for k in ("hats", "percussion"):
                if k in td_:
                    td_[k] = td_[k] * g_
    drums += hats_bus                                  # hats stay DRY (MooNxShaDoOW 17 Dec: 'echoing hat' - the room was on them)
    if getattr(S, "texture", False) and lib is not None:                    # lo-fi: vinyl + tape texture, dusty top
        import os
        for tx, g_ in (("vinyl_crackle_loop.wav", 0.18), ("tape_hiss_loop.wav", 0.08)):
            p = os.path.join(lib.built, "texture", tx)
            if os.path.exists(p):
                loop = INS._decode(p, ffmpeg)
                if one_:                                                      # another record, another needle
                    loop = ONE_.dust(loop, one_["dust"], tx.startswith("vinyl"))
                reps = int(np.ceil(n / len(loop)))
                melody += np.tile(loop, (reps, 1))[:n] * g_ * float(S.texture)
                if stems:
                    tm_["vinyl"] = (tm_.get("vinyl", 0.0) + np.tile(loop, (reps, 1))[:n] * g_ * float(S.texture)).astype(np.float32)
        if float(S.texture) >= 1.0:
            melody = _onepole(melody, 6500.0, "lp")
            tm_ = {k: _onepole(x_, 6500.0, "lp") for k, x_ in tm_.items()}
    bass = _onepole(bass, 25.0, "hp") if S.inst["bass"] != "808" else bass
    if STOP:
        STOP()
    # ---- the producer's mix moves (per instrument, never a bus EQ):
    # 1b) the 808 ducks under the kick (producers sidechain it): kick + 808 no longer stack into one huge peak,
    #     so the beat gets loud without the limiter crushing the low end
    if S.inst.get("bass") == "808":
        gk = np.ones(len(bass), np.float32)
        a_, r_ = int(0.035 * SR), int(0.09 * SR)
        shape = np.concatenate([np.full(a_, 0.45), np.linspace(0.45, 1.0, r_)]).astype(np.float32)
        for t, p_, v in S.drums:
            if p_ == "kick":
                i = int(t * SR)
                seg = gk[i:i + len(shape)]
                np.minimum(seg, shape[:len(seg)], out=seg)
        bass *= gk[:, None] if bass.ndim == 2 else gk
        if getattr(S, "v12", False) and not getattr(S, "remix", False):
            bass, melody, tm_ = _make_room(bass, melody, tm_, 0.25 if made_808(S, own_) else 0.45)   # (a built 808 keeps its colour)
    # 2) drum clipping: the kit is soft-clipped so its peaks sit in the mix (hip hop drums are clipped, not limited);
    #    harder for trap/drill, gentle for boom bap / lo-fi / r&b
    kit_ = drums if free_ else None                                           # (as it was played)
    if free_ and FREE_.LOOK is not None:
        FREE_.LOOK["d"] = drums.copy()
    if KNOBS["glue"]:
        if td_ and not free_:
            g_ = _glue(drums, 85, 2.5, 0.010, 0.09, gain_only=True)
            td_ = {k: x_ * g_ for k, x_ in td_.items()}
        drums = _glue(drums, 85, 2.5, 0.010, 0.09)                          # glue first, then the clipper takes the peaks
    dm_ = drums.mean(axis=1)
    w_ = int(0.1 * SR)
    loud_ = float(np.percentile(np.sqrt(np.maximum(_movavg(dm_ ** 2, w_), 0.0)), 95)) + 1e-9
    cdb_ = (GENRE_MIX.get(S.genre, {}).get("clip_db") or (8.0 if S.genre in ("drill", "trap", "phonk", "rage", "plugg") else 10.0))
    cdb_ += {"soft": 3.0, "hard": -2.0}.get((getattr(S, "feel", None) or {}).get("punch"), 0.0)   # his drum punch (lower = harder)
    c_ = loud_ * 10 ** (cdb_ / 20)   # hits clip ~8-10 dB over the groove (the snap survives)
    if KNOBS["clip"]:
        if td_ and not free_:                                                 # the clipper as the gain it is at each moment
            r_ = drums / c_
            g_ = np.where(np.abs(r_) > 1e-4, np.tanh(r_) / np.where(np.abs(r_) > 1e-4, r_, 1.0), 1.0).astype(np.float32)
            td_ = {k: x_ * g_ for k, x_ in td_.items()}
        drums = (c_ * np.tanh(drums / c_)).astype(np.float32)
    if free_:                                                                 # what both would have done says how loud each drum belongs; each then plays there by itself
        a_, b_ = np.abs(kit_).max(axis=1), np.abs(drums).max(axis=1)
        held_g_ = np.where(a_ > 1e-6, b_ / np.maximum(a_, 1e-6), 1.0).astype(np.float32)
        g_ = FREE_.loose(S, {"kick": kick_bus, "snare": snare_bus, "rest": kit_ - kick_bus - snare_bus}, held_g_)
        as_ = lambda v_: v_[:, None] if isinstance(v_, np.ndarray) else np.float32(v_)
        drums = (kick_bus * as_(g_["kick"]) + snare_bus * as_(g_["snare"]) + (kit_ - kick_bus - snare_bus) * as_(g_["rest"])).astype(np.float32)
        td_ = {k: x_ * as_(g_["kick" if k == "kick" else "snare" if k in ("snare", "clap") else "rest"]) for k, x_ in td_.items()} if td_ else td_
        del kit_, a_, b_, held_g_, kick_bus, snare_bus
    if S.inst.get("bass") == "808":                                         # a touch of 808 saturation: it reads on phones
        pb_ = float(np.abs(bass).max()) + 1e-9
        dk_ = 0.42 if ((getattr(S, "dna", None) or {}).get("bass") or {}).get("distort") else (0.55 if S.genre == "trap" else 0.7)   # phonk / rage: blown-out 808; trap: a dirty, booming one
        if made_808(S, own_):
            dk_ = 1.3                                                         # (its drive is part of how it was built)
        dk_ = {"clean": 1.6, "normal": 0.7, "dirty": 0.38}.get((getattr(S, "feel", None) or {}).get("drive") if not (made_808(S, own_) and (getattr(S, "replay", None) or {}).get("variety", 1) >= 41) else None, dk_)   # his 808 drive (41: a built 808 has it already)
        bass = (pb_ * dk_ * np.tanh(bass / (pb_ * dk_))).astype(np.float32)
    # 3) glue: a compressor on each instrument group (never a gate) - piano/pluck hits and drum peaks are tamed
    #    so the beat reads loud and even like a release (crest ~10 dB instead of ~13)
    if KNOBS["glue"]:
        # version 57: the instruments play freely and only the rare peak is caught. Before, the loudest quarter of the time was held down: a sax lead for more than half of its notes
        way_ = (96, 2.5, 0.012, 0.16) if int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 57 and not getattr(S, "remix", False) else (75, 3.0, 0.006, 0.12)
        if tm_:
            g_ = _glue(melody, *way_, gain_only=True)
            tm_ = {k: x_ * g_ for k, x_ in tm_.items()}
        melody = _glue(melody, *way_)
    if getattr(S, "tidied", None) is not None:                                # variety 18: no moment of the drums jumps out
        g_ = None if free_ else _no_bursts(drums)
        if g_ is not None:
            drums = drums * g_
            td_ = {k: x_ * g_ for k, x_ in td_.items()} if td_ else td_
    # 4) section automation (after the glue, so the compressor cannot flatten it) - verses sit back so the hooks hit (a release moves ~3 dB between verse and hook)
    SEC_G = {"intro": (0.8, 0.85), "verse": (0.68 if getattr(S, "v14", False) else 0.5, 0.7), "hook": (1.0, 1.0), "bridge": (0.8, 0.75), "outro": (0.8, 0.8)}   # (v14: the verse's tune is heard - it was 9 dB down)
    if S.genre in ("r&b", "lo-fi"):   # MooNxShaDoOW 17 Dec: 'volume not stable' - laid-back genres move gently between parts
        SEC_G = {"intro": (0.85, 0.9), "verse": (0.75, 0.85), "hook": (1.0, 1.0), "bridge": (0.85, 0.85), "outro": (0.85, 0.85)}
    n_ = len(drums)
    if getattr(S, "v16", False) and not getattr(S, "remix", False):           # 23 Dec: a hook is fuller, not louder - the master evens the
        SEC_G = {"intro": (0.9, 0.9), "verse": (0.9, 0.95), "hook": (1.0, 1.0), "bridge": (0.9, 0.9), "outro": (0.9, 0.9)}   # sections out
    gm, gd = np.ones(n_, np.float32), np.ones(n_, np.float32)
    rmp = int(0.12 * SR)
    for name, b0, nb in S.sections:
        k_ = name.rstrip("0123456789")
        a_, e_ = int(b0 * S.bar_s * SR), min(n_, int((b0 + nb) * S.bar_s * SR))
        gm[a_:e_], gd[a_:e_] = SEC_G.get(k_, (1, 1))
    gm = _movavg(gm, rmp).astype(np.float32)   # smooth moves, no jumps
    gd = _movavg(gd, rmp // 4).astype(np.float32)
    melody *= gm[:, None]
    drums *= gd[:, None]
    bass *= gd[:len(bass), None]
    if stems:
        tm_ = {k: x_ * gm[:, None] for k, x_ in tm_.items()}
        td_ = {k: x_ * gd[:, None] for k, x_ in td_.items()}
    mel0_ = melody.copy() if stems else None
    if STOP:
        STOP()
    # ---- balance: melody and bass sit under the drums like a release; one gain for the whole mix
    def rms(x):
        return float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    if rms(drums) > 1e-6:
        gm_ = GENRE_MIX.get(S.genre, {})
        full_ = min(1.4, max(1.0, (e53_[1] / e53_[0]) ** .5)) if e53_[0] > 0 else 1.0
        import genre_ways as GW_
        melody *= GW_.behind(S) * full_ * (rms(drums) * gm_.get("melody", 0.9) * (0.8 if getattr(S, "v25", False) and not getattr(S, "remix", False) else 1.0)) / rms(melody) if rms(melody) > 1e-6 else 1
        bass *= (full_ if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) == 53 else 1.0) * (rms(drums) * gm_.get("bass", KNOBS["bass_hh"] if S.genre in HH else KNOBS["bass_other"])) / rms(bass) if rms(bass) > 1e-6 else 1
    kept_ = _keeps_sides(S)
    side_was_ = _sides(melody)
    try:
        drums, bass, melody, S.aim_note = aim_at_refs(S, drums, bass, melody)
        if kept_:
            melody = _lean(melody, side_was_)                                 # wider like its record, but no further to one ear
    except Exception:
        S.aim_note = ""
    if stems and getattr(S, "tone_moves", None):                              # the same tone on every separate part
        import aims as AIMS
        if "melody" in S.tone_moves:
            mel0_ = AIMS.shape(mel0_, S.tone_moves["melody"], SR)
            tm_ = {k: AIMS.shape(x_, S.tone_moves["melody"], SR) for k, x_ in tm_.items()}
        if "drums" in S.tone_moves:
            td_ = {k: AIMS.shape(x_, S.tone_moves["drums"], SR) for k, x_ in td_.items()}
    if int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 71 and not getattr(S, "remix", False):   # version 71: snares that run all the time adapt to the beat, as hats do
        top_ = _fast_top(S, drums, melody + bass)                             # (after the drums took on their record's tone: that had put the top back)
        if top_:
            drums = _less_top(drums, top_, S)
            S.snare_top = -top_
    fw_ = {"narrow": 0.45, "wide": 1.7}.get((getattr(S, "feel", None) or {}).get("width"))
    if fw_:                                                                   # his stereo width: the melodies' whole image
        mid_, side_ = (melody[:, 0] + melody[:, 1]) / 2, (melody[:, 0] - melody[:, 1]) / 2   # (drums + bass stay centred)
        melody = np.stack([mid_ + side_ * fw_, mid_ - side_ * fw_], 1).astype(np.float32)
    if any(v != 1.0 for v in U_.values()):                                    # his volumes, AFTER the balance (it would undo them)
        r_d = float(np.sqrt(e_drm[1] / e_drm[0])) if e_drm[0] > 0 else 1.0   # the drums moved: the rest was balanced to them
        r_d = r_d if r_d > 1e-3 else 1.0
        tot_ = sum(e_mel.values())
        r_m = float(np.sqrt(sum(e_ * U_.get(k_, 1.0) ** 2 for k_, e_ in e_mel.items()) / tot_)) if tot_ > 0 else 1.0
        melody = (melody * (r_m / r_d)).astype(np.float32)
        bass = (bass * (U_.get("bass", 1.0) / r_d)).astype(np.float32)
        if int((getattr(S, "replay", None) or {}).get("variety") or 1) >= 63 and not getattr(S, "remix", False):
            import left_out as LEFT_
            k_ = min(len(drums), len(bass), len(melody))
            bass = (bass * LEFT_.bass_room(S, drums[:k_], bass[:k_], melody[:k_], _mix_read)).astype(np.float32)
        S.mix_used = {k_: round(20 * np.log10(v), 1) if v > 0 else "muted" for k_, v in U_.items() if v != 1.0}
    if lib and BACK_.on(S) and "snare" not in own_ and U_.get("snare", 1.0) > 0:   # version 53: the backbeat's place in the balance as it ended up
        k_ = min(len(drums), len(bass), len(melody))
        g53_ = BACK_.seat(S, drums[:k_], bass[:k_] + melody[:k_], U_.get("snare", 1.0))
        if g53_ is not None:
            drums[:k_] = drums[:k_] * g53_
            for q_ in td_ or {}:
                if q_ not in ("hats", "percussion"):
                    td_[q_][:k_] = td_[q_][:k_] * g53_
        soft59_ = None if kit_his_ else BACK_.softer_taps(S, drums, SR)       # version 59: what was written softly is heard softly
        if soft59_:
            for q_ in {"snare", "clap", "percussion"} & set(td_ or {}):
                td_[q_] = (BACK_.softer_taps(S, td_[q_], SR, drums) or (td_[q_],))[0]
            drums = soft59_[0]
            S.soft_taps = soft59_[1:]
    if getattr(S, "v16", False) and not getattr(S, "remix", False):
        melody = _voice_pocket(S, melody)
        melody = _even_sections(S, drums, bass, melody)
    if ear_ < 30:                                                             # after everything that widens: no moment in one ear only
        for _ in range(2):
            melody = both_ears(melody, ear_)
    lift_ = _lift_hooks(S, drums, bass, melody) if getattr(S, "v14", False) and not getattr(S, "v16", False) and not getattr(S, "remix", False) else None
    if getattr(S, "v41", False) and not getattr(S, "remix", False) and not getattr(S, "mix_used", None):   # every genre (trap_family.py measures it); volumes set by hand stay as set
        import trap_family as TF_
        lift_ = TF_.hook_level(S, drums, bass, melody, _k_weight, SR, HOOK_OVER_VERSE - .1)
    L = int(S.duration * SR)
    end_ = S.n_bars * S.bar_s
    short_ = int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 44 and bool((getattr(S, "design", None) or {}).get("ends")) and not getattr(S, "remix", False)
    if short_:
        import story as STORY
        L = STORY.stops_at(drums[:L] + bass[:L] + melody[:L], SR, end_, L)
    parts_ = {}
    if stems:                                                                 # the last moves on the melody: one gain for its
        ms_ = lambda x_: ((x_[:, 0] + x_[:, 1]) / 2, (x_[:, 0] - x_[:, 1]) / 2)   # middle, one for its sides (the width)
        (m0_, s0_), (m1_, s1_) = ms_(mel0_), ms_(melody)
        gmid_, gside_ = _gain_of(m1_, m0_), _gain_of(s1_, s0_)
        for k in tm_:
            m_, s_ = ms_(tm_[k])
            side_was_ = _sides(tm_[k])
            tm_[k] = np.stack([m_ * gmid_ + s_ * gside_, m_ * gmid_ - s_ * gside_], 1).astype(np.float32)
            if kept_:
                tm_[k] = _lean(tm_[k], side_was_)
        _settle_stems(tm_, melody, kept_ and int((S.replay or {}).get("variety") or 1) >= 71)
        _settle_stems(td_, drums)
        parts_ = {**{k: x_[:L] for k, x_ in td_.items()}, "bass": bass[:L].copy(), **{k: x_[:L] for k, x_ in tm_.items()}}
    if lift_ is not None:                                                     # one gain over everything: the balance stays
        drums, bass, melody = ((x_ * lift_[:len(x_), None]).astype(np.float32) for x_ in (drums, bass, melody))
        parts_ = {k: (x_ * lift_[:len(x_), None]).astype(np.float32) for k, x_ in parts_.items()}
    warmed_ = bool(press_) and int((S.replay or {}).get("variety") or 1) >= PRESS_.SMOOTH
    if warmed_:
        drums, bass, melody = PRESS_.warm((drums, bass, melody), press_, SR)
        if parts_:
            parts_["bass"] = bass[:L].copy()
    elif press_:
        g_ = PRESS_.warmth(drums + bass + melody, press_)
        if g_ is not None:
            drums, bass, melody = (x_ * g_ for x_ in (drums, bass, melody))
            parts_ = {k: x_ * g_[:len(x_)] for k, x_ in parts_.items()}
    import sampler as SAMPLER_
    S.sampler = SAMPLER_.machine(S)
    if S.sampler:                                                             # version 70: the loop out of a sampler, the kit thickened beside itself
        drums, melody = SAMPLER_.drums(drums, S.sampler, SR), SAMPLER_.loop(melody, S.sampler, SR)
    if S.sampler or warmed_:
        for tr_, bus_ in ((td_, drums), (tm_, melody)) if parts_ else ():
            own_tr_ = {k: parts_[k] for k in tr_ or {} if k in parts_}
            _settle_stems(own_tr_, bus_[:L], tr_ is tm_ and kept_ and int((S.replay or {}).get("variety") or 1) >= 71)
            parts_.update(own_tr_)
    if hands_bus is not None:
        more_, S.hands_under = HANDS_.hands_up(hands_bus[:L], drums[:L], drums[:L] + bass[:L] + melody[:L], hands_want_)
        if more_ is not None:
            drums = drums[:L] + more_
            if "percussion" in parts_:
                parts_["percussion"] = parts_["percussion"] + more_
        del hands_bus
    if shake_bus is not None:
        more_, S.shaker_under = HANDS_.hands_up(shake_bus[:L], drums[:L], drums[:L] + bass[:L] + melody[:L], HANDS_.SHAKES, 9.0, HANDS_.HIGH)
        if more_ is not None:
            drums = drums[:L] + more_
            if "hats" in parts_:
                parts_["hats"] = parts_["hats"] + more_
        del shake_bus
    out = {"drums": drums[:L], "bass": bass[:L], "melody": melody[:L]}
    mix = out["drums"] + out["bass"] + out["melody"]
    f = int((1.6 if (getattr(S, "design", None) or {}).get("ends") else 4.0) * SR)                                                       # a clean fade at the very end
    if short_:                                                                # (the last bar itself keeps its level)
        f = int(min(1.6, max(.4, L / SR - end_)) * SR)
    pk = float(np.abs(mix).max()) + 1e-9
    if not np.isfinite(pk):                                                   # one broken number and the finishing makes silence of everything after it
        raise ValueError("a sound in this beat came out broken. Make it again.")
    g = 10 ** (-1 / 20) / pk
    for k in out:
        out[k] = out[k] * g
        out[k][-f:] *= np.linspace(1, 0, f)[:, None]
    out["mix"] = out["drums"] + out["bass"] + out["melody"]
    S.even_db = TWICE.even_db(S, out["mix"])                                  # (what the master lifts it by: twice.py)
    S.stands_out, S.place_error, S.place = None, "", None
    if int(((getattr(S, "replay", None) or {}).get("variety")) or 1) >= 42 and not own_mix_ and all(v_ == 1.0 for v_ in U_.values()):   # and is every instrument in its place
        #                                                                       now? (volumes set by hand are a choice, never a fault)
        import in_place as PLACE_
        try:
            S.place = PLACE_.readings({**{k: x_[:L] for k, x_ in mel.items() if float(np.abs(x_).max()) > 1e-5}, "bass": out["bass"], "drums": out["drums"]}, out["mix"], _k_weight, out["melody"])
            S.stands_out = PLACE_.look(S.place, most=PLACE_.limits(S))
            less_ = PLACE_.less(S.place, PLACE_.limits(S)) if int(S.replay.get("variety") or 1) >= 43 and getattr(S, "turns", 0) < 2 else {}
        except Exception as e_:
            S.place_error, less_ = repr(e_)[-120:], {}
        if less_:                                                             # version 43: turned down, and mixed once more
            was_ = getattr(S, "turned_down", None) or {}
            S.turned_down, S.turns = {**was_, **{k_: was_.get(k_, 1.0) * v_ for k_, v_ in less_.items()}}, getattr(S, "turns", 0) + 1
            return render(S, samples_dir, lib, variant, ffmpeg, stems, _kept=keep_)
    elif not own_mix_:                                                        # parts left out or volumes by hand: nothing is turned down, but the judges still get to know how loud each part
        import in_place as PLACE_                                             # stands (the loudest instrument of a beat without bass was "missing")
        try:
            S.place = PLACE_.readings({**{k: x_[:L] for k, x_ in mel.items() if float(np.abs(x_).max()) > 1e-5}, "bass": out["bass"], "drums": out["drums"]}, out["mix"], _k_weight, out["melody"])
        except Exception as e_:
            S.place_error = repr(e_)[-120:]
    if stems:
        for k in parts_:
            parts_[k] = (parts_[k] * g).astype(np.float32)
            parts_[k][-f:] *= np.linspace(1, 0, f)[:, None]
        out["parts"] = {k: x_ for k, x_ in parts_.items() if float(np.abs(x_).max()) > 1e-5}
    out["used"] = used
    return out


def describe(S, used) -> str:
    degs = ["i", "ii", "iii", "iv", "v", "vi", "vii"] if S.scale_name not in ("major", "mixolydian") else ["I", "ii", "iii", "IV", "V", "vi", "vii"]
    prog = "-".join(degs[d % 7] for d in S.prog)
    if (getattr(S, "design", None) or {}).get("loop"):
        prog = S.design["loop"].replace(" ", "-")
        if S.design.get("outside"):                                           # version 49
            o_ = S.design["loop"].split()
            o_[S.design["outside"]["place"] - 1] = S.design["outside"]["chord"]
            prog = "-".join(o_) + " (one from outside the key)"
    parts = ", ".join(f"{k}: {shown(v) if k in INST_ROLES else v}" for k, v in used.items())
    fw_ = getattr(S, "follow", None) or []
    prog += " (the song's chords)" if "prog" in fw_ else ""
    stl_ = (getattr(S, "design", None) or {}).get("style")
    return (f"{stl_ + ' (a ' + S.genre + ' style)' if stl_ else S.genre} at {S.bpm:.0f} BPM in {S.key} ({S.scale_name}); progression {prog}; "
            f"sections " + " / ".join(f"{n} {nb // max(1, int(round(S.bpm / S.felt)))}" for n, _, nb in S.sections) + f"; {parts}"
            + (f"; drum moments: {', '.join(S.moves)}" if getattr(S, "moves", None) else "") + extras_line(S)
            + (f"; your song rules: {S.rules_note}" if getattr(S, "rules_note", "") else "")
            + (f"; {S.bpm_note}" if getattr(S, "bpm_note", "") else ""))


EXTRA_PART = {"chops": "chop", "scratch": "scratch", "cowbell": "cowbell"}


def extras_line(S) -> str:
    """The report's line on the extras: which ones play in this beat (how many hits), and which are off."""
    XL = getattr(S, "extras", None)
    if not XL:
        return ""
    cnt = {}
    for _, p_, _ in S.drums:
        cnt[p_] = cnt.get(p_, 0) + 1
    on_, off_ = [], []
    for k in EXTRAS:
        lv = XL.get(k, "off")
        if lv == "off":
            off_.append(EXTRA_NAMES[k])
        elif k in EXTRA_PART:
            on_.append(f"{EXTRA_NAMES[k]} {lv} ({cnt.get(EXTRA_PART[k], 0)} hits)")
        else:
            on_.append(f"{EXTRA_NAMES[k]} {lv}")
    return "; extras: " + (", ".join(on_) or "none") + (f" (off: {', '.join(off_)})" if off_ else "")
