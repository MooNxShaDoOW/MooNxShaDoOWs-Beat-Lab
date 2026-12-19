"""The studio's instruments - English names only, one place to read and edit.

Since 17 Dec ("ace out") the studio plays only what its COMPOSER plays with real instruments (instruments.py), so
these are the composer's kit, in the plain words people type (composer.WORDS understands every name here).

NAMES            composer instrument id -> the English name shown and typed
GENRE_INSTRUMENTS what each genre's composer actually uses (composer.GENRES: chords / lead / counter / pad), most typical first
KIT_WORDS        the drums & bass of each genre's own kit (808, moog bass, ...) - played automatically, never refused when
                 typed, but not offered for picking (the genre decides them)"""

NAMES = {
    "piano": "piano", "grand_piano": "grand piano", "epiano": "electric piano", "wurli": "wurlitzer", "organ": "organ",
    "strings": "strings", "strings_pizz": "pizzicato strings", "harp": "harp", "choir": "choir",
    "trumpet": "trumpet", "horn": "horn", "brass_stac": "brass", "trombone": "trombone", "flute": "flute",
    "clarinet": "clarinet", "alto_sax": "saxophone", "guitar": "guitar", "guitar_acoustic": "acoustic guitar",
    "bell": "bells", "glock": "glockenspiel", "marimba": "marimba", "xylo": "xylophone", "pluck": "pluck",
    "synth_lead": "synth lead", "synth_pad": "synth pad", "supersaw_lead": "supersaw",
    "gfunk_whistle": "whistle lead", "talkbox": "talk box", "wah_guitar": "wah guitar", "chip_lead": "chip lead",
    "vibraphone": "vibraphone", "tenor_sax": "tenor sax", "kalimba": "kalimba", "tubular_bells": "tubular bells",
    "hand_chimes": "chimes", "fm_piano": "fm piano",
    # 19 Dec: sounds that were already in the studio but never offered
    "dark_keys": "dark keys", "brass_stab": "synth brass", "choir_aah": "choir aah", "organ_soft": "soft organ",
    "epiano_soft": "soft electric piano", "epiano_bell": "bell electric piano", "epiano_trem": "tremolo electric piano",
    "supersaw_pad": "supersaw pad", "strings_stac": "staccato strings", "guitar_hollow": "hollow guitar",
    "guitar_rock": "rock guitar", "bari_sax": "baritone sax", "dist_lead": "distorted lead",
    # 19 Dec (v3): modelled in code by the studio - nobody's recording, free to use anywhere
    "nylon_guitar": "nylon guitar", "banjo": "banjo", "harpsichord": "harpsichord", "clavinet": "clavinet", "koto": "koto",
    "sitar": "sitar", "oud": "oud", "qanun": "qanun", "balalaika": "balalaika", "music_box": "music box", "celesta": "celesta",
    "toy_piano": "toy piano", "steel_drum": "steel drum", "hang_drum": "hang drum", "accordion": "accordion",
    "harmonica": "harmonica", "ney": "ney flute", "duduk": "duduk", "pan_flute": "pan flute", "theremin": "theremin",
    "square_lead": "square lead", "analog_pad": "analog pad", "glass_pad": "glass pad",
    # 19 Dec: real CC0 recordings already on every PC (VSCO 2 CE)
    "trumpet_muted": "muted trumpet", "horn_muted": "muted horn", "tuba": "tuba", "strings_trem": "tremolo strings",
    "bass_bowed": "bowed bass", "upright_piano": "old upright piano",
    # 19 Dec: real CC0 recordings from VCSL (get_more_samples)
    "ocarina": "ocarina", "pipe_organ": "church organ", "saxello": "soprano sax", "balafon": "balafon",
    "psaltery": "psaltery",
}

# the families the picker shows (Create + Mixer); "World" = instruments from music traditions outside these genres
FAMILY = {
    "Keys": ["piano", "grand_piano", "upright_piano", "pipe_organ", "epiano", "epiano_soft", "epiano_bell", "epiano_trem", "wurli", "fm_piano", "organ",
             "organ_soft", "dark_keys", "harpsichord", "clavinet", "accordion"],
    "Bells & mallets": ["bell", "glock", "marimba", "xylo", "vibraphone", "kalimba", "tubular_bells", "hand_chimes", "music_box",
                        "celesta", "toy_piano", "steel_drum", "hang_drum"],
    "Strings": ["strings", "strings_pizz", "strings_stac", "strings_trem", "bass_bowed", "harp"],
    "Guitars & plucks": ["guitar", "guitar_acoustic", "nylon_guitar", "guitar_hollow", "guitar_rock", "wah_guitar", "banjo", "psaltery", "pluck"],
    "Brass & winds": ["trumpet", "trumpet_muted", "horn", "horn_muted", "tuba", "brass_stac", "trombone", "flute", "clarinet", "alto_sax", "tenor_sax", "bari_sax",
                      "harmonica", "pan_flute", "ocarina", "saxello", "gfunk_whistle"],
    "Synths": ["synth_lead", "synth_pad", "supersaw_lead", "supersaw_pad", "square_lead", "analog_pad", "glass_pad", "chip_lead",
               "brass_stab", "dist_lead", "talkbox", "theremin"],
    "Choir": ["choir", "choir_aah"],
    "World": ["oud", "qanun", "ney", "duduk", "sitar", "koto", "balalaika", "balafon"],
}
FAMILY_ORDER = list(FAMILY) + ["Yours"]   # "Yours" = instruments the user imported or saved as a variant

# a few plain feel words per instrument, for the picker's filter (dark / bright / soft / hard / warm / airy)
FEEL = {
    "piano": "warm soft", "grand_piano": "bright warm", "epiano": "warm soft", "epiano_soft": "soft warm", "epiano_bell": "bright soft",
    "epiano_trem": "warm soft", "wurli": "warm", "fm_piano": "bright", "organ": "warm hard", "organ_soft": "soft warm",
    "dark_keys": "dark soft", "harpsichord": "bright hard", "clavinet": "hard bright", "accordion": "warm",
    "bell": "bright", "glock": "bright", "marimba": "warm soft", "xylo": "bright hard", "vibraphone": "soft warm", "kalimba": "soft warm",
    "tubular_bells": "dark bright", "hand_chimes": "bright airy", "music_box": "soft bright", "celesta": "soft bright airy",
    "toy_piano": "bright", "steel_drum": "bright warm", "hang_drum": "soft warm airy",
    "strings": "warm dark", "strings_pizz": "soft", "strings_stac": "hard dark", "harp": "soft airy",
    "guitar": "warm", "guitar_acoustic": "warm bright", "nylon_guitar": "warm soft", "guitar_hollow": "warm soft",
    "guitar_rock": "hard", "wah_guitar": "warm", "banjo": "bright hard", "pluck": "bright soft",
    "trumpet": "bright hard", "horn": "warm dark", "brass_stac": "hard", "trombone": "warm dark", "flute": "airy soft",
    "clarinet": "warm soft", "alto_sax": "warm", "tenor_sax": "warm", "bari_sax": "dark warm", "harmonica": "warm",
    "pan_flute": "airy soft", "gfunk_whistle": "bright soft",
    "synth_lead": "bright", "synth_pad": "soft warm airy", "supersaw_lead": "bright hard", "supersaw_pad": "bright airy",
    "square_lead": "bright hard", "analog_pad": "warm dark soft", "glass_pad": "bright airy soft", "chip_lead": "bright hard",
    "brass_stab": "hard bright", "dist_lead": "hard dark", "talkbox": "warm", "theremin": "airy soft",
    "choir": "dark airy soft", "choir_aah": "airy warm",
    "trumpet_muted": "soft warm", "horn_muted": "dark soft", "tuba": "dark warm", "strings_trem": "dark hard",
    "bass_bowed": "dark warm", "upright_piano": "warm soft",
    "ocarina": "airy soft", "pipe_organ": "dark airy", "saxello": "bright warm", "balafon": "warm soft",
    "psaltery": "bright soft",
    "oud": "warm dark", "qanun": "bright", "ney": "airy dark soft", "duduk": "dark warm soft", "sitar": "bright",
    "koto": "bright soft", "balalaika": "bright",
}


def family_of(inst_id: str) -> str:
    for fam, ids in FAMILY.items():
        if inst_id in ids:
            return fam
    return "Yours"

GENRE_INSTRUMENTS = {
    "drill":    ["piano", "strings", "choir", "pizzicato strings", "bells", "tubular bells", "flute", "glockenspiel", "pluck", "synth pad", "celesta", "harpsichord", "music box", "tremolo strings", "church organ"],
    "trap":     ["piano", "grand piano", "strings", "bells", "kalimba", "tubular bells", "pluck", "pizzicato strings", "brass", "horn", "nylon guitar", "music box", "celesta", "harpsichord", "tremolo strings", "church organ"],
    "phonk":    ["synth pad", "choir", "organ", "bells", "glockenspiel", "synth lead", "pluck", "analog pad", "dark keys", "church organ"],
    "rage":     ["supersaw", "synth lead", "synth pad", "bells", "pluck", "square lead", "supersaw pad"],
    "plugg":    ["synth pad", "electric piano", "bells", "chip lead", "kalimba", "pluck", "glockenspiel", "square lead", "music box", "celesta", "ocarina"],
    "g-funk":   ["whistle lead", "talk box", "wurlitzer", "electric piano", "organ", "wah guitar", "synth lead", "strings", "synth pad", "clavinet", "analog pad"],
    "boom bap": ["piano", "electric piano", "tenor sax", "vibraphone", "pizzicato strings", "guitar", "brass", "horn", "flute", "strings", "clavinet", "harpsichord", "nylon guitar", "muted trumpet", "old upright piano", "soprano sax"],
    "lo-fi":    ["electric piano", "kalimba", "vibraphone", "piano", "guitar", "wurlitzer", "glockenspiel", "flute", "synth pad", "strings", "nylon guitar", "music box", "celesta", "toy piano", "analog pad", "old upright piano", "muted trumpet", "ocarina"],
    "hip hop":  ["piano", "strings", "electric piano", "organ", "brass", "bells", "chimes", "flute", "choir", "horn", "harpsichord", "nylon guitar", "celesta", "muted trumpet", "tremolo strings"],
    "r&b":      ["electric piano", "fm piano", "wurlitzer", "vibraphone", "tenor sax", "guitar", "piano", "bells", "saxophone", "flute", "strings", "choir", "synth pad", "clavinet", "nylon guitar", "analog pad", "glass pad", "muted trumpet", "soprano sax"],
    "pop":      ["piano", "acoustic guitar", "synth pad", "supersaw", "pluck", "bells", "synth lead", "strings", "choir", "nylon guitar", "glass pad", "analog pad", "music box"],
}

KIT_WORDS = ["808", "808 bass", "808s", "sub bass", "bass", "bass guitar", "upright bass", "double bass", "moog", "moog bass",
             "minimoog", "reese", "reese bass", "cowbell", "drums", "808 drums", "hi-hats", "hihats", "snare", "kick", "clap",
             "claps", "breakbeat", "synth bass", "fm bass", "slap bass", "conga", "congas", "bongo", "bongos",
             "shaker", "tambourine", "darbuka", "percussion"]


def out_of_genre(genre: str) -> list:
    """English names that are NOT part of this genre's own sound - offered, never picked by the studio on its own."""
    own = set(GENRE_INSTRUMENTS.get(genre, []))
    return [n for n in NAMES.values() if n not in own]


def all_instruments() -> list:
    """Every instrument any genre uses, once, in a stable order."""
    seen = []
    for lst in GENRE_INSTRUMENTS.values():
        for i in lst:
            if i not in seen:
                seen.append(i)
    return seen
