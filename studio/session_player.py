"""The Session Player's knowledge (MooNxShaDoOW 22 Dec: "I want him to act like real artists would - provide him with
knowledge and make him use it as references ... my instruments should play as intended so we stay truthful to each
genre ... modify any instrument that needs it to fit each genre's sound and way").

Two kinds of knowledge, both gathered from producers' and players' own write-ups (SOURCES below):

  TECHNIQUE  - how each kind of instrument is PLAYED, in any genre: a bow, a breath, a pick, a pedal, a glide
  GENRE_FEEL - how each genre's players PLACE and TOUCH their notes: ahead / behind the beat, swing, how hard,
               how soft the attack, tape wobble - and the COLOUR its instruments are given (the producer's EQ / grit)

The composer's humanize() reads these; render() applies the colour. Numbers are deliberately conservative: the
sources give ranges (e.g. 'a 10-20 ms delay makes a groove heavier', 'detune keys 5-10 cents') and we sit inside them.
"""
import gfunk as GF

# where each rule comes from - kept with the knowledge so the team report can say why
SOURCES = {
    "drill": ["https://mixelite.com/?p=25216 (UK drill piano: slowed, swells in softly instead of hitting hard; mids only)",
              "https://violetrecording.com/how-to-make-uk-drill-beats/ (sparse mournful line, let notes ring, leave silence)",
              "https://www.audeobox.com/learn/fl-studio/how-to-make-drill-beats-in-fl-studio/ (melody C3-C5, low end left to the 808)",
              "https://articles.roland.com/?p=29732 (hook strings in 4ths / 5ths, dark texture)"],
    "trap": ["https://blog.soundtrap.com/?p=2118 (clean, moody lead that cuts through; velocity + timing for a human touch)",
             "https://musicproductionwiki.com/articles/how-to-use-groove-and-swing-in-music (trap / modern hip-hop: 52-54% swing at most)"],
    "plugg": ["https://output.com/blog/best-plugins-for-pluggnb (soft-attack bells, plucks with long releases, hazy)",
              "https://www.reasonstudios.com/news/post/how-to-make-plugg-beats (dreamy, laid-back, built on space)"],
    "rage": ["https://www.melodigging.com/genre/rage-rap (detuned supersaw, short decay, minimal release)",
             "https://musicproductionwiki.com/articles/how-to-make-rage-beats (distortion is the instrument; harsh saw stabs)"],
    "phonk": ["https://audio.com/blog/what-is-phonk-music (the short metallic 808 cowbell pitched as the lead)",
              "https://output.com/blog/best-plugins-for-phonk (detuned, distorted cowbell hook; lo-fi grit)"],
    "boom bap": ["https://www.musicradar.com/how-to/how-to-program-an-old-school-hip-hop-beat-in-your-daw (MPC swing 66% at 90 BPM)",
                 "https://samplefocus.com/blog/swing-shuffle-and-humanization-how-to-program-grooves.md (10-20 ms behind = heavier, laid back)",
                 "https://www.attackmagazine.com/features/interview/roger-linn-swing-groove-magic-mpc-timing/ (54% loosens straight 16ths)"],
    "hip hop": ["https://flypaper.soundfly.com/play/three-examples-of-dilla-swing/ (laid-back hats, snares ahead)"],
    "lo-fi": ["https://audio.com/blog/how-to-make-lofi-music (swung and a little late; low-pass, saturation, wow and flutter)",
              "https://unison.audio/making-lofi-beats/ (detune keys about 5-10 cents for the tape feel)"],
    "g-funk": ["https://www.syntorial.com/preset-recipe/dr-dre-nuthin-but-a-g-thang-lead/ (Minimoog whistle: mono legato, glide)",
               "https://www.musicradar.com/tuition/tech/how-to-make-a-dr-dre-gin-juice-style-lead-sound-211693 (silky portamento between notes)",
               "https://laughingsquid.com/whistle-synth-hip-hop-sound/ (monophonic, glides rather than snaps, legato lines)",
               "https://flypaper.soundfly.com/?p=8093 (West Coast production)",
               "https://chadkiser.com/2018/10/05/conversations-with-chad-colin-wolfe-talks-making-the-chronic-with-dr-dre-working-with-2pac-mc-breed/ (the bass player on The Chronic)",
               "https://www.modernbeats.com/hit-talk/dr-dre-nuthin-but-a-g-thang-learn-mix-production/ (how the parts of one record sit together)",
               "studio/gfunk.py (measured on 9 real songs: tempo, kicks, hats close to straight)"],
    "r&b": ["https://output.com/blog/best-plugins-for-rnb-neo-soul (Rhodes / Wurlitzer, extended voicings, velocity layers)",
            "https://www.audeobox.com/learn/fl-studio/how-to-make-rnb-beats-in-fl-studio/ (main pulse 70-80%, in-betweens 30-50%)"],
    "pop": ["https://blog.landr.com/how-to-make-midi-instruments-sound-real/ (intention: who could play this, and how)"],
    "strings": ["https://beatkitchen.io/guides/orchestral/06-programming-strings/ (overlap legato notes; a gap = a new bow stroke)",
                "https://www.sonarworks.com/blog/learn/how-to-bring-your-string-mock-ups-to-life (velocity starts the note, expression shapes it)",
                "https://publish.obsidian.md/arendleejessurun/Atlas/Music+production/Programming+realistic+MIDI+strings (natural fade in and out)"],
    "keys": ["https://www.soundonsound.com/techniques/better-midi-pianos (velocities usually too high; believable parts use the pedal)",
             "https://www.musicradar.com/tuition/tech/how-to-make-a-programmed-piano-part-sound-more-realistic-632299 (pedal lets chords flow)"],
    "guitar": ["https://splice.com/blog/make-guitar-patterns (strums up and down, the pick travels across the strings)",
               "https://www.kvraudio.com/forum/viewtopic.php?p=2480643 (hammer-ons / pull-offs softer than the picked note)"],
    "winds": ["https://myweb.liu.edu/jmeschi/f20/tech/breathe.php (make lines breathe: phrases and pauses)",
              "https://discuss.cakewalk.com/topic/8445-how-best-to-produce-wind-vibrato-with-a-midi-instrument (pitch + breath vibrato)",
              "https://www.pressreader.com/uk/icreate-uk/20200521/284644669497235 (brass is monophonic - no notes cross over)",
              "https://help.apple.com/logicpro/mac/10.4/en.lproj/lgcp882983f2.html (sax scoops, falls)"],
}

# ---- what kind of player each sound needs
FAMILIES = {
    "keys": ("piano", "grand_piano", "upright_piano", "epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli", "fm_piano",
             "dark_keys", "clavinet", "harpsichord", "toy_piano"),
    "organ": ("organ", "organ_soft", "pipe_organ", "accordion"),
    "strings": ("strings", "strings_trem", "bass_bowed"),
    "short_strings": ("strings_pizz", "strings_stac", "harp"),
    "guitar": ("guitar", "guitar_acoustic", "nylon_guitar", "guitar_hollow", "guitar_rock", "wah_guitar", "banjo", "balalaika", "oud",
               "koto", "sitar", "psaltery", "qanun"),
    "winds": ("flute", "pan_flute", "ocarina", "ney", "duduk", "clarinet", "alto_sax", "tenor_sax", "bari_sax", "saxello", "harmonica",
              "trumpet", "trumpet_muted", "horn", "horn_muted", "trombone", "tuba"),
    "mallets": ("bell", "glock", "marimba", "xylo", "vibraphone", "kalimba", "tubular_bells", "hand_chimes", "music_box", "celesta",
                "steel_drum", "hang_drum", "balafon", "cowbell808"),
    "glide_lead": ("gfunk_whistle", "theremin", "talkbox"),
    "synth_lead": ("synth_lead", "square_lead", "supersaw_lead", "dist_lead", "chip_lead", "pluck", "brass_stab", "brass_stac"),
    "pad": ("synth_pad", "analog_pad", "glass_pad", "supersaw_pad"),
    "choir": ("choir", "choir_aah"),
}
_FAM = {x: f for f, xs in FAMILIES.items() for x in xs}
# 23 Dec: where each instrument is comfortable and who can only play one note at a time -> instrument_book.py (every instrument)
import instrument_book as BOOK_
ONE_NOTE = tuple(x for x, e in BOOK_.BOOK.items() if e[2] == 1 and x not in ("synth_lead", "square_lead", "dist_lead", "chip_lead", "cowbell808",
                 "tubular_bells", "808", "bass_guitar", "bass_pick", "upright_bass", "moog_bass", "fm_bass", "reese", "bass_bowed", "horn_muted", "trombone", "oud", "sitar"))


def play_range(x):
    e = BOOK_.entry(x)
    return (e["lo"], e["hi"]) if e else (40, 91)


SAX_LIKE = ("alto_sax", "tenor_sax", "bari_sax", "saxello", "trumpet", "trumpet_muted", "trombone", "harmonica")


def family(x) -> str:
    return _FAM.get(x, "")


# ---- how each kind of instrument is played (any genre)
TECHNIQUE = {
    "keys":       dict(pedal=True, roll_ms=(2, 6), vel_scale=0.9),          # a pianist pedals; velocities sit lower than a mouse draws
    "organ":      dict(legato=True),
    "strings":    dict(legato=True, overlap_ms=15, swell=True, vib_after=0.3),   # one bow runs into the next; long notes breathe in & out
    "short_strings": dict(),
    "guitar":     dict(strum=True, fret=True, slurs=True, vib_after=0.22),
    "winds":      dict(legato=True, mono=True, breath_every_s=4.0, breath_s=0.14, swell=True, vib_after=0.28, scoop=True),
    "mallets":    dict(ring=True),
    "glide_lead": dict(legato=True, mono=True, glide_ms=45),                # the Minimoog whistle: one hand, joined notes, one glide (GFUNK_WAY below)
    "synth_lead": dict(),
    "pad":        dict(legato=True),
    "choir":      dict(legato=True, swell=True),
}

# ---- how each genre places and touches its notes, and colours its instruments
#   late_ms   the players sit this far behind the grid (melodic parts); negative = pushing ahead
#   loose_ms  how far each note may wander around that (tight genres small)
#   vel       (centre, spread) the touch - velocities are pulled toward the centre, then spread
#   soft_att  a softer start (seconds) for keys / mallets / plucks ('swells in softly', 'soft-attack bells')
#   swing     follow the drums' swing on the counter / arp lines too
#   wow       tape wow in cents (lo-fi), 0 = none
#   staccato  note-length factor for synth leads / stabs (< 1 = shorter, rage's short decay)
#   colour    {family: (high-pass Hz, low-pass Hz, drive)} - the producer's EQ / grit for that genre's instruments
GENRE_FEEL = {
    "drill":    dict(late_ms=0, loose_ms=3, vel=(0.52, 0.06), soft_att=0.012, swing=False, wow=0, staccato=1.0,
                     colour={"keys": (180, 5200, 0.0), "mallets": (220, 7000, 0.0), "strings": (150, 7000, 0.0)}),
    "trap":     dict(late_ms=0, loose_ms=3, vel=(0.58, 0.06), soft_att=0.0, swing=False, wow=0, staccato=1.0,
                     colour={"keys": (120, 9000, 0.0)}),
    "plugg":    dict(late_ms=6, loose_ms=5, vel=(0.48, 0.05), soft_att=0.010, swing=False, wow=0, staccato=1.0,
                     colour={"mallets": (200, 8000, 0.0), "keys": (150, 7000, 0.0), "synth_lead": (200, 7500, 0.0)}),
    "rage":     dict(late_ms=0, loose_ms=2, vel=(0.70, 0.05), soft_att=0.0, swing=False, wow=0, staccato=0.75,
                     colour={"synth_lead": (150, 12000, 0.35), "pad": (150, 12000, 0.2)}),
    "phonk":    dict(late_ms=0, loose_ms=3, vel=(0.66, 0.06), soft_att=0.0, swing=False, wow=0, staccato=1.0,
                     colour={"mallets": (250, 9000, 0.3), "keys": (120, 6000, 0.1)}),
    "boom bap": dict(late_ms=12, loose_ms=7, vel=(0.55, 0.08), soft_att=0.0, swing=True, wow=0, staccato=1.0,
                     colour={"keys": (90, 6500, 0.08), "winds": (120, 7000, 0.05), "guitar": (90, 6500, 0.05)}),
    "hip hop":  dict(late_ms=7, loose_ms=5, vel=(0.56, 0.07), soft_att=0.0, swing=True, wow=0, staccato=1.0,
                     colour={"keys": (90, 8000, 0.04)}),
    "lo-fi":    dict(late_ms=15, loose_ms=9, vel=(0.46, 0.07), soft_att=0.006, swing=True, wow=7, staccato=1.0,
                     colour={"keys": (90, 4200, 0.1), "guitar": (90, 4500, 0.08), "mallets": (120, 5000, 0.05), "winds": (120, 5000, 0.05)}),
    "g-funk":   dict(late_ms=8, loose_ms=5, vel=(0.60, 0.07), soft_att=0.0, swing=True, wow=0, staccato=1.0,
                     colour={"keys": (90, 8000, 0.05)}),
    "r&b":      dict(late_ms=8, loose_ms=6, vel=(0.50, 0.07), soft_att=0.004, swing=True, wow=0, staccato=1.0,
                     colour={"keys": (80, 7500, 0.03)}),
    "pop":      dict(late_ms=0, loose_ms=4, vel=(0.60, 0.07), soft_att=0.0, swing=False, wow=0, staccato=1.0, colour={}),
}
DEFAULT_FEEL = dict(late_ms=3, loose_ms=5, vel=(0.56, 0.07), soft_att=0.0, swing=False, wow=0, staccato=1.0, colour={})


# ---- 25 Dec: how each player plays g-funk. The numbers live in gfunk.py; the notes are written
#      by the composer and the whistle's sound by instruments.py. Lazy but light: the songs are close to straight, so the band lies back a few ms and adds no swing of its own.
GFUNK_WAY = {
    "glide_lead": f"the lead with one hand: one note at a time, joined notes slide over once ({GF.GLIDE_MS[0]}-{GF.GLIDE_MS[1]} ms, the same all beat), a new phrase starts clean, vibrato only on held notes",
    "synth_lead": "the lead with one hand: one note at a time, joined, soft at the start, vibrato only on held notes",
    "bass": f"the bass a short riff that comes back: the finger lifts, it sounds {100 * GF.BASS_SOUNDS[0]:.0f}-{100 * GF.BASS_SOUNDS[1]:.0f}% of the time and rests before the next one",
    "keys": "the keys few and soft: a Rhodes chord with a 7th, touched lightly, left to ring",
    "organ": "the organ held quietly under the rest, moving only when the chord moves",
    "guitar": "the guitar in short muted chops between the voice's lines, never strummed through",
    "strings": "the strings one long quiet line, far behind the lead",
    "pad": "the pad quiet and low, only filling the room",
}


def gfunk_way(S) -> list:
    """How the players of this beat play g-funk, one line each (shown in the team report)."""
    inst, notes = getattr(S, "inst", None) or {}, getattr(S, "notes", None) or {}
    here = ["bass" if p == "bass" else family(inst.get(p)) for p in ("lead", "bass", "chords", "counter", "arp", "double", "pad") if notes.get(p)]
    if GF.wider(S):
        import gfunk_play as GP
        way = GP.BASS_SAYS.get(((getattr(S, "design", None) or {}).get("bass_riff") or {}).get("way"))
        return ["the bass " + way + ", by hand" if f == "bass" and way else GFUNK_WAY[f] for f in dict.fromkeys(here) if f in GFUNK_WAY] + ["everyone a few ms behind the beat, no extra swing"]
    return [GFUNK_WAY[f] for f in dict.fromkeys(here) if f in GFUNK_WAY] + ["everyone a few ms behind the beat, no extra swing"]


STYLE_FEEL = {   # 25 Dec, variety 41: a style that is touched and coloured another way than its genre (jazzhop is played, lo-fi is taped: half the wow, a clearer top)
    "jazzhop": dict(wow=3, colour={"keys": (90, 6500, 0.05), "guitar": (90, 6500, 0.05), "mallets": (120, 6000, 0.02), "winds": (120, 7000, 0.02)}),
}


def feel(genre, style="") -> dict:
    return {**(GENRE_FEEL.get(genre) or DEFAULT_FEEL), **STYLE_FEEL.get(style or "", {})}


# version 43: who is a machine on the records. A sequencer places its notes within 1-2 ms (measured on the TR-808 / 606); random slips do it no good
#   (https://www.mpc-forums.com/viewtopic.php?p=1510794, https://www.attackmagazine.com/features/interview/roger-linn-swing-groove-magic-mpc-timing/)
SEQUENCED = ("trap", "drill", "phonk", "rage", "pop")


def by_hand(x, genre) -> float:
    """How much of the genre's looseness this sound gets: 1 = somebody plays it, less = a sequencer does."""
    return .25 if genre in SEQUENCED and (family(x) == "synth_lead" and x != "brass_stac" or x == "cowbell808") else 1.0


def slurs(ns, art, r, strings=False):
    """Version 43: which notes of a line are joined by one breath or one bow. Short notes are tongued off the beat and slurred onto it (jazz and r&b reeds; Alfred's
    teacher guide https://content.alfred.com/catpages/00-40612.pdf, https://www.jazzadvice.com/?p=784); a bow takes two to four. A repeated note is always struck anew."""
    run, most = 0, 4 if strings else 3
    for i, (p, n) in enumerate(zip(ns, ns[1:])):
        gap = n[0] - p[0]
        go = .03 < gap < .75 and p[0] + p[2] >= n[0] - .02 and 1 <= abs(n[1] - p[1]) <= 9 and run < most - 1
        go = go and (r.random() < .75 if strings or gap > .4 else run == 0 or r.random() < .35)
        run = run + 1 if go else 0
        if go:
            art.setdefault(round(n[0], 3), {})["slur"] = True


def technique(x) -> dict:
    return dict(TECHNIQUE.get(family(x)) or {})


def why(genre, families=()) -> list:
    """The sources behind this beat's playing - for the team report."""
    out = list(SOURCES.get(genre, []))
    for f in families:
        out += SOURCES.get({"short_strings": "strings", "organ": "keys", "glide_lead": "g-funk"}.get(f, f), [])
    return list(dict.fromkeys(out))


# ---- the producer's side (22 Dec, variety 5): where each part SITS in each genre, by how loud it sounds while it plays
#   levels  dB against the lead (0) - what carries the genre is on top: drill / trap / plugg / phonk melodies lead,
#           lo-fi / r&b / boom bap keys (the loop) carry the beat, g-funk's whistle rides over warm keys
#   lowcut  Hz per part: under it belongs to the 808 / bass and the kick (a melodic part there only muddies them)
PRODUCER_SOURCES = [
    "https://www.audeobox.com/learn/fl-studio/how-to-make-drill-beats-in-fl-studio/ (the melody leaves the low end to the 808)",
    "https://www.soundonsound.com/techniques/better-midi-pianos (balance and velocity before any EQ)",
    "https://blog.native-instruments.com/how-to-make-lofi-music/ (keys first; everything fits around them)",
]
_LEVELS = {"lead": 0.0, "chords": -3.0, "counter": -6.0, "double": -9.0, "arp": -8.0, "pad": -10.0}
_LOWCUT = {"lead": 150.0, "chords": 120.0, "counter": 160.0, "double": 180.0, "arp": 200.0, "pad": 150.0}
PRODUCER = {
    "drill":    dict(levels={"chords": -2.0, "pad": -11.0}),
    "trap":     dict(levels={"chords": -2.5}),
    "plugg":    dict(levels={"pad": -8.5, "arp": -7.0}),
    "rage":     dict(levels={"pad": -7.0, "chords": -2.0, "counter": -4.5}),
    "phonk":    dict(levels={"counter": -4.0, "chords": -4.0}),
    "boom bap": dict(levels={"chords": 0.0, "lead": -1.0}, lowcut={"chords": 100.0}),
    "hip hop":  dict(levels={"chords": -1.0}),
    "lo-fi":    dict(levels={"chords": 0.0, "lead": -2.0, "pad": -8.0}, lowcut={"chords": 100.0}),
    "g-funk":   dict(levels={"chords": -2.0, "pad": -8.0}),
    "r&b":      dict(levels={"chords": -1.0, "pad": -8.0}, lowcut={"chords": 100.0}),
    "pop":      dict(levels={"chords": -2.0}),
}


def producer(genre) -> dict:
    g = PRODUCER.get(genre) or {}
    return {"levels": {**_LEVELS, **(g.get("levels") or {})}, "lowcut": {**_LOWCUT, **(g.get("lowcut") or {})}}


# ---- the MOOD he asks for (22 Dec, variety 6): the same genre, played and coloured for that feeling.
#   vel    the touch moves this much          late  ms further behind (+) / ahead (-) of the beat
#   att    a softer start (s)                  stac  synth leads / stabs shorter (< 1)
#   colour {family: (hp, lp, drive)}           the producer's EQ for that mood (applied after the genre's)
MOODS = {
    "dark":       dict(vel=-0.03, late=2, colour={"keys": (0, 6500, 0.0), "mallets": (0, 7500, 0.0), "strings": (0, 7500, 0.0)}),
    "sad":        dict(vel=-0.05, late=4, att=0.006, colour={"keys": (0, 7000, 0.0)}),
    "emotional":  dict(vel=-0.04, late=3, att=0.005),
    "chill":      dict(vel=-0.04, late=4, att=0.006, colour={"keys": (0, 7500, 0.0), "guitar": (0, 7500, 0.0)}),
    "smooth":     dict(vel=-0.03, late=3, att=0.005),
    "dreamy":     dict(vel=-0.05, late=4, att=0.010, colour={"mallets": (0, 8000, 0.0), "keys": (0, 7500, 0.0)}),
    "ambient":    dict(vel=-0.06, late=3, att=0.012),
    "melodic":    dict(vel=0.0, late=0),
    "happy":      dict(vel=0.03, late=-1),
    "uplifting":  dict(vel=0.04, late=-1),
    "bouncy":     dict(vel=0.03, late=-2, stac=0.9),
    "energetic":  dict(vel=0.05, late=-2, stac=0.9),
    "hype":       dict(vel=0.06, late=-2, stac=0.85, colour={"synth_lead": (0, 0, 0.15)}),
    "aggressive": dict(vel=0.07, late=-2, stac=0.85, colour={"synth_lead": (0, 0, 0.2), "keys": (0, 0, 0.08)}),
    "hard":       dict(vel=0.06, late=-1, stac=0.9, colour={"keys": (0, 0, 0.06)}),
    "gritty":     dict(vel=0.04, late=0, colour={"keys": (0, 0, 0.12), "synth_lead": (0, 0, 0.15), "mallets": (0, 0, 0.1)}),
    "epic":       dict(vel=0.04, late=0, att=0.004),
    "cinematic":  dict(vel=0.02, late=0, att=0.006),
    "romantic":   dict(vel=-0.03, late=3, att=0.006, colour={"keys": (0, 7500, 0.0)}),
}


def moods_in(words: str) -> list:
    import re as _re
    w = (words or "").lower()
    return [m for m in MOODS if _re.search(rf"\b{m}\b", w)][:2]


def with_mood(F: dict, words: str):
    """The genre's feel moved by the mood(s) in his words (at most two). Returns (feel, moods)."""
    ms = moods_in(words)
    F = dict(F)
    for m in ms:
        M = MOODS[m]
        c, s = F["vel"]
        F["vel"] = (max(0.3, min(0.85, c + M.get("vel", 0.0))), s)
        F["late_ms"] = max(-4, F["late_ms"] + M.get("late", 0))
        F["soft_att"] = max(F.get("soft_att", 0.0), M.get("att", 0.0))
        F["staccato"] = min(F.get("staccato", 1.0), M.get("stac", 1.0))
    return F, ms


def mood_colour(moods, fam):
    """(hp, lp, drive) for this kind of instrument under the mood(s), or None."""
    hp = lp = drive = 0.0
    for m in moods or ():
        c = (MOODS.get(m, {}).get("colour") or {}).get(fam)
        if c:
            hp = max(hp, c[0])
            lp = min(lp, c[1]) if lp and c[1] else (c[1] or lp)
            drive = max(drive, c[2])
    return (hp, lp, drive) if (hp or lp or drive) else None


# 22 Dec, after his v5 beats (variety 6): the critic heard "parts don't belong together" in trap / pop / r&b and lighter
# low ends in r&b and lo-fi. Two fixes for new beats: the supporting parts sit further back (placing them by how loud they
# sound brought sparse arps and counters UP too far), and the low cut keeps the keys' body (it was taking 100-150 Hz -
# the warmth of a Rhodes or a guitar - not only the mud). The genre colours were too dark as well (beats measured 1-2 %
# highs against 4-5 % on the references): they now only round off the very top.
_LEVELS6 = {"lead": 0.0, "chords": -3.0, "counter": -8.5, "double": -12.0, "arp": -11.0, "pad": -12.5}
_LOWCUT6 = {"lead": 110.0, "chords": 75.0, "counter": 120.0, "double": 130.0, "arp": 140.0, "pad": 90.0}
LOWCUT6_808 = {"chords": 95.0, "pad": 110.0}                     # with an 808 the keys leave a little more room
COLOUR_LP6 = {"drill": 7500.0, "trap": 11000.0, "plugg": 9000.0, "phonk": 8000.0, "boom bap": 8000.0, "hip hop": 9500.0,
              "lo-fi": 5800.0, "g-funk": 9500.0, "r&b": 9000.0, "rage": 13000.0, "pop": 12000.0}


def producer6(genre, bass_is_808=False) -> dict:
    g = PRODUCER.get(genre) or {}
    lv = {**_LEVELS6, **{k: v for k, v in (g.get("levels") or {}).items() if k in ("chords", "lead")}}
    lc = {**_LOWCUT6, **(LOWCUT6_808 if bass_is_808 else {})}
    return {"levels": lv, "lowcut": lc}


# 25 Dec, version 41: the producer knows the style too, not only its parent genre, and how much warmth belongs to the music.
#   dB beside the parent's own. Sources (genre_research 08) only say what stands in front and what lies behind, never by how much: every size here is the
#   studio's own choice, 3 dB at most. "agreed" = several sources say so; "ours" = no source for or against, a studio choice for the ears to judge.
PRODUCER_GENRE41 = {
    "rage":              dict(pad=-3, counter=-1.5),                          # agreed: every extra layer sits low, the lead and the 808 are the song
}
PRODUCER_STYLE = {
    "pluggnb":           dict(chords=2),                                      # agreed: the electric piano stays on top, leads must not bury it
    "drift phonk":       dict(chords=-1.5, pad=-1),                           # agreed: the bell is the song
    "brazilian phonk":   dict(chords=-1.5, pad=-1),                           # agreed: bass and drums first
    "modern west coast": dict(chords=-1, counter=-1.5, double=-2, pad=-2.5),  # agreed: dry, short and empty, the bass line is the tune
    "synth-pop":         dict(arp=2.5, pad=1),                                # the running sequence is the style
    "house":             dict(pad=-1.5), "deep house": dict(pad=-1.5),        # agreed: pads come last
    "tech house":        dict(chords=-1, pad=-1.5),                           # agreed: drums and bass, chords behind them
    "afro house":        dict(arp=-1, pad=-1.5),
    "new jack swing":    dict(pad=-2),                                        # snare and drums in front, no bed
    "jazz rap":          dict(chords=-.5, pad=-2),                            # ours, from here on
    "jazzhop":           dict(chords=.5, pad=-1.5),
    "neo soul":          dict(chords=1, pad=-1.5, arp=-1),
    "trap soul":         dict(chords=1, lead=-1, pad=1.5),
    "dance pop":         dict(chords=1, arp=1),
    "new orleans bounce": dict(pad=-2.5),
    "memphis rap":       dict(lead=-1, chords=.5),
    "dark plugg":        dict(lead=-1),
    "crunk":             dict(pad=-2, arp=-1.5),
    "detroit":           dict(chords=.5, pad=-2),
    "ny drill":          dict(pad=-1),
}
# how much of a part (its share between 200 and 420 Hz) may be low middle before it counts as boxy: keys that ARE the warmth of a genre keep it
BOX = {"g-funk": .56, "lo-fi": .50, "boom bap": .48, "r&b": .47, "jazz rap": .50, "jazzhop": .50, "neo soul": .50, "modern west coast": .44}


def producer41(genre, style="", bass_is_808=False, seed=0) -> dict:
    """The producer's plan for this genre and this style: the parent's, with the style's own balance on top. His word on the Mixer still comes after."""
    P = producer29(genre, bass_is_808, seed)
    for row in (PRODUCER_GENRE41.get(genre), PRODUCER_STYLE.get(style or "")):
        for k, d in (row or {}).items():
            P["levels"][k] = round(P["levels"][k] + d, 1)
    P["box"] = BOX.get(style or "", BOX.get(genre, .4))
    return P


def producer29(genre, bass_is_808=False, seed=0) -> dict:
    """24 Dec (MooNxShaDoOW: "should we add more or less higher volume lower"): the genre's own volumes for the soft parts are back - since variety 6 pads,
    arps and second voices sat at one volume in every genre - and no two beats are set to the same tenth of a dB."""
    import random
    P = producer6(genre, bass_is_808)
    own, r = (PRODUCER.get(genre) or {}).get("levels") or {}, random.Random(f"{seed or 1}:levels")
    for k in ("pad", "arp", "counter", "double", "chords", "lead"):
        d = own[k] - _LEVELS[k] if k in own and k not in ("chords", "lead") else 0.0
        w = {"chords": 0.8, "lead": 0.0}.get(k, 1.3)
        P["levels"][k] = round(P["levels"][k] + d + r.uniform(-w, w), 1)
    return P


def colour6(genre, fam, style=""):
    """The genre colour for new beats: same high-pass and grit, a gentler top (never below the genre's own limit)."""
    c = (feel(genre, style).get("colour") or {}).get(fam)
    if not c:
        return None
    hp, lp, drive = c
    return (hp, max(lp, COLOUR_LP6.get(genre, lp)) if lp else lp, drive)
