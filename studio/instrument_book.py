"""The instrument book (23 Dec, MooNxShaDoOW: "make sure we researched every instrument we have and their use cases and how we
should play them and when"): one entry for EVERY instrument in the studio. The Session Player and the composer read it, and
docs/INSTRUMENTS.md is written from it (python instrument_book.py).

Each entry:  id: (low, high, voices, hold, touch, how it is played, when to use it, blends with, sources)
  low, high  its comfortable range, MIDI notes (60 = middle C) - the everyday range, not a soloist's extremes
  voices     how many notes its player sounds at once (1 = one player, one note)
  hold       "held"  sounds as long as it is held (bow, breath, organ, pad)
             "ring"  struck or plucked, then rings and fades by itself
             "dry"   dies at once: a long note has to be ROLLED (fast repeated strokes)
             "short" played short on purpose (stabs, plucks)
  touch      "hand"  harder = louder and brighter;  "flat" = the key is a switch, playing harder changes nothing
  sources    keys of SOURCES; "" = common musical practice, no page behind that line"""

SOURCES = {
    "ep":      "https://hub.yamaha.com/keyboards/k-how-to/how-to-play-electric-piano-clavinet-and-organ-sounds/",
    "funk":    "https://www.keyboardmag.com/lessons/funk-up-your-keyboard-parts",
    "clav":    "https://reverb.com/news/history-of-the-clavinet",
    "rhwu":    "https://reverb.com/news/rhodes-vs-wurlitzer-comparing-classic-electric-pianos",
    "organ":   "https://www.musicradar.com/news/play-keys-like-a-pro-organ-playing",
    "mallet":  "https://timbreandorchestration.org/isfee/extreme-orchestration/percussion/mallet-percussion",
    "vibes":   "https://www.thomann.co.uk/onlineexpert_page_orchestral_percussion_vibraphone.html",
    "bells":   "https://www.thomann.co.uk/onlineexpert_page_orchestral_percussion_tubular_bells.html",
    "glock":   "https://www.thomann.co.uk/onlineexpert_page_orchestral_percussion_glockenspiel.html",
    "marimba": "https://www.yamaha.com/en/musical_instrument_guide/marimba/play",
    "kalimba": "https://www.manualslib.com/manual/1912395/Magadi-Moon.html?page=11",
    "hand":    "https://splice.com/blog/handpan-history-sound/",
    "orch":    "https://www.soundonsound.com/techniques/creating-realistic-sample-based-orchestral-arrangements-part-1",
    "range":   "https://fiveable.me/fundamentals-of-music-theory/unit-10/instrumental-ranges-transposing-instruments/study-guide/BQvzjETwk9hN78oo",
    "strings": "https://www.soundonsound.com/techniques/sampled-orchestra-part3",
    "strpad":  "https://www.berklee.edu/node/2436901",
    "strpop":  "https://www.bonedo.de/artikel/streicher-workshop-1-string-arrangements-fuer-pop-songs/",
    "horns":   "https://www.soundonsound.com/techniques/top-brass-part-1",
    "hornsec": "https://www.soundonsound.com/techniques/making-arrangements-part-3",
    "brass":   "https://www.soundonsound.com/techniques/sampled-orchestra-part6",
    "guitar":  "https://www.uaudio.com/blogs/ua/how-to-use-guitar-in-hip-hop-production",
    "rbgtr":   "https://www.pickupmusic.com/blog/10-must-know-r-b-guitar-techniques",
    "lofigtr": "https://www.riffhard.com/?p=37429",
    "banjo":   "https://en.wikiversity.org/wiki/Banjo",
    "sitar":   "https://www.lastminutemusicians.com/blog/learning-the-sitar/",
    "arab":    "https://library.fiveable.me/world-music/unit-3/traditional-instruments-ensemble-types-middle-east/study-guide/8T9gOwlxaLXo0Onq",
    "mideast": "https://library.fiveable.me/music-of-the-middle-east/unit-5",
    "trap":    "https://blog.soundtrap.com/producing-trap-music/",
    "trapodd": "https://create.routenote.com/blog/10-unusual-instruments-to-inspire-interesting-trap-melodies/",
    "trapgtr": "https://splice.com/blog/what-is-trap-music/",
    "types":   "https://beatstorapon.com/blog/top-five-types-of-trap-beats/",
    "whistle": "https://www.musicradar.com/tuition/tech/how-to-make-a-dr-dre-gin-juice-style-lead-sound-211693",
    "bass":    "https://hub.yamaha.com/?p=51101",
    "rbbass":  "https://hub.yamaha.com/guitars/bass/how-to-groove-in-seven-different-musical-genres/",
    "upright": "https://ask.audio/articles/better-bass-for-nonbass-playing-producers",
    "808":     "https://articles.roland.com/production-hacks-creating-808-basslines/",
    "harpsi":  "https://www.wikiwand.com/simple/Harpsichord",
    "celesta": "https://en.wikipedia.org/wiki/Celesta",
    "harmon":  "https://www.thomannmusic.com/onlineexpert_page_harmonicas_how_to_play.html",
    "accord":  "https://en.wikibooks.org/wiki/Accordion/Print_Version",
    "koto":    "https://kawai-samisen-koto-en.blogspot.com/2024/02/blog-post.html",
    "talkbox": "https://gfworks.jp/talkbox/how_to_play.html",
    "reese":   "https://blog.landr.com/reese-bass",
    "synbass": "https://blog.landr.com/synth-bass",
    "roles":   "https://www.prosoundweb.com/in-the-studio-considering-song-arrangement-elements/",
    "floors":  "https://beatkitchen.io/guides/electronic-music/07-sound-selection/",
}

# only-when-asked instruments are the user's own rule (composer.NOT_AUTO: "metal getting hit" / clashing sounds) or come from
# music traditions outside these genres
BOOK = {
    # ---- keys
    "piano": (36, 96, 6, "ring", "hand", "the pedal is lifted at every chord change; the top note sings, inner notes softer", "drill, trap, hip hop, pop: chords or the main melody", "strings, choir, 808", "orch trap"),
    "grand_piano": (36, 96, 6, "ring", "hand", "as the piano, wider and brighter: open voicings, low octave under the chords", "big, emotional trap and pop", "strings, pads", "trap"),
    "upright_piano": (36, 91, 5, "ring", "hand", "close, soft chords; a little uneven", "boom bap, lo-fi: a dusty sampled feel", "vinyl noise, upright bass", ""),
    "dark_keys": (36, 84, 4, "ring", "hand", "low, soft, few notes with space between them", "trap, drill, phonk: a dark bed or motif", "choir, bells", "types"),
    "epiano": (40, 88, 4, "ring", "hand", "small chords (3-4 notes), no low octaves, the pedal changed often so it never gets muddy", "r&b, boom bap, lo-fi, hip hop chords", "round bass, sax, hollow guitar", "ep funk rhwu"),
    "epiano_soft": (40, 88, 4, "ring", "hand", "as the electric piano, played gently", "lo-fi, plugg, r&b verses", "pads, flute", "ep"),
    "epiano_bell": (45, 91, 4, "ring", "hand", "higher and struck a little harder so the bell in the note speaks", "plugg, r&b, pop: sparkle on the chords", "warm pads under it", "ep rhwu"),
    "epiano_trem": (40, 88, 4, "ring", "hand", "long chords, so the tremolo is heard moving", "slow r&b and lo-fi", "bass guitar", "ep"),
    "wurli": (45, 88, 4, "ring", "hand", "rhythmic and dynamic, bluesy riffs; it barks when hit hard", "g-funk, boom bap, hip hop: chords with attitude", "clavinet, guitar, organ", "ep rhwu"),
    "fm_piano": (45, 93, 4, "ring", "hand", "clean open chords, glassy on top", "90s r&b ballads, pop", "fm bass, glass pad", ""),
    "clavinet": (41, 84, 3, "short", "hand", "like a drummer: short 16th-note stabs, simple minor 7th chords, never held", "g-funk, funk-based boom bap and r&b", "wah guitar, bass guitar, organ", "ep funk clav"),
    "harpsichord": (41, 86, 4, "ring", "flat", "plucks almost the same however hard it is played; expression comes from timing and rolled chords", "baroque trap and boom bap - only when asked", "strings, choir", "harpsi"),
    "toy_piano": (60, 96, 2, "ring", "hand", "simple single notes, a little clumsy", "lo-fi, playful intros", "music box, soft keys", ""),
    "organ": (40, 86, 4, "held", "flat", "held and joined smoothly, never a pedal; open and not busy; stays above the bass", "g-funk, hip hop, soul-based beats", "bass guitar, brass, wurlitzer", "ep organ"),
    "organ_soft": (43, 84, 4, "held", "flat", "a quiet held bed that moves only when the chord moves", "boom bap, g-funk: glue behind the keys", "electric piano, choir", "ep organ"),
    "pipe_organ": (36, 84, 5, "held", "flat", "slow, held chords; a new chord starts together, no accents", "dark trap, drill, phonk", "choir, 808", "organ"),
    "accordion": (48, 86, 3, "held", "hand", "the bellows breathe: swell into a phrase, a small gap when they turn", "only when asked", "acoustic guitar, upright bass", "accord"),
    # ---- bells and mallets
    "bell": (67, 98, 2, "ring", "hand", "few notes with space - they ring over each other", "trap, drill, plugg - when asked", "dark pads", "trap types"),
    "glock": (79, 103, 2, "ring", "hand", "used sparingly: it cuts through anything and long tones blur", "plugg, lo-fi: a sparkle on top", "flute, strings an octave below", "mallet glock"),
    "celesta": (60, 98, 4, "ring", "hand", "soft and even, small chords or broken chords", "trap, drill, plugg: a dream-like melody", "strings, harp", "celesta"),
    "music_box": (67, 98, 2, "ring", "hand", "steady, mechanical, one or two notes", "trap, drill, lo-fi: a creepy or nostalgic hook", "pads, soft piano", ""),
    "vibraphone": (53, 89, 4, "ring", "hand", "up to four mallets; the pedal lets notes ring and stops them at the chord change", "boom bap, lo-fi, r&b", "upright bass, electric piano, sax", "mallet vibes"),
    "marimba": (45, 89, 4, "dry", "hand", "soft mallets; broken chords; a long note is rolled", "lo-fi, plugg, warm pop", "strings, winds, muted brass", "mallet marimba"),
    "xylo": (65, 98, 2, "dry", "hand", "quick crisp lines, repeated notes; long notes only as a roll", "plugg, playful beats", "flute, high strings", "mallet"),
    "kalimba": (57, 84, 2, "ring", "hand", "two thumbs: at most two notes, broken chords, small slides across the keys", "trap, plugg, lo-fi", "pads, soft guitar", "kalimba"),
    "tubular_bells": (60, 77, 1, "ring", "hand", "slow single strokes - unclear in quick lines", "church-bell accents in drill, trap - when asked", "choir, low strings", "mallet bells"),
    "hand_chimes": (60, 91, 2, "ring", "hand", "slow and spaced, let them ring", "intros, soft hooks - when asked", "pads, harp", ""),
    "steel_drum": (57, 86, 2, "dry", "hand", "two sticks; long notes are rolled", "summer / island beats", "bass guitar, marimba", "hand"),
    "hang_drum": (50, 77, 2, "ring", "hand", "flowing broken chords by hand, soft", "chill beats", "pads, flute", "hand"),
    "balafon": (50, 84, 2, "dry", "hand", "fast repeating patterns; long notes rolled", "African-inspired grooves", "kalimba, hand drums", ""),
    "cowbell808": (62, 90, 1, "short", "hand", "short hits playing the melody, a slide now and then", "phonk's lead", "distorted 808, dark pads", ""),
    # ---- strings
    "strings": (40, 91, 4, "held", "hand", "long bows that join; chords spread wide, swelling in and out; new bow = a tiny breath", "every genre: a pad under the hook, or a counter-melody", "piano, horns, choir, winds on top", "strings strpad orch"),
    "strings_trem": (43, 91, 3, "held", "hand", "the bow shakes on one note: tension that rises", "before a drop - when asked", "low brass, piano", "strpop strings"),
    "strings_pizz": (43, 88, 3, "short", "hand", "plucked with the finger: light, short, rhythmic", "drill, boom bap: a sneaky arp", "bells, flute, piano", "strpop strings"),
    "strings_stac": (43, 91, 4, "short", "hand", "short bows, accents on the beat, the rest lighter", "hip hop, drill: a driving riff", "piano low octaves, horns", "strings strpop"),
    "bass_bowed": (28, 55, 1, "held", "hand", "one long low note, slow", "cinematic intros - when asked", "cellos an octave up", "orch"),
    "harp": (36, 96, 4, "ring", "hand", "chords are always rolled; broken chords and sweeps; no repeated fast notes on one string", "hip hop, r&b, lo-fi, trap", "strings, flute, celesta", "orch"),
    "psaltery": (55, 86, 2, "ring", "hand", "plucked lines that ring into each other", "old / mystic colours - when asked", "choir, flute", ""),
    # ---- guitars and plucks
    "guitar": (40, 81, 5, "ring", "hand", "in beats: rhythm first - short muted chops, two-note stops, accent on 2 and 4", "g-funk, r&b, pop, trap melodies", "bass guitar, organ, clavinet", "guitar rbgtr"),
    "guitar_acoustic": (40, 81, 6, "ring", "hand", "finger-picked broken chords or down / up strums; bass note first", "trap, drill, pop, hip hop", "808, strings, soft pads", "guitar trapgtr"),
    "nylon_guitar": (40, 79, 5, "ring", "hand", "finger-picked, warm, slides between notes", "latin-tinged trap, r&b, lo-fi", "808, shaker, flute", "trapgtr"),
    "guitar_hollow": (40, 81, 4, "ring", "hand", "jazz chords (7ths), soft, a little late", "lo-fi, boom bap, r&b", "electric piano, upright bass", "lofigtr rbgtr"),
    "guitar_rock": (40, 84, 3, "held", "hand", "power chords and long bent notes", "rock-rap hooks - when asked", "bass guitar, hard drums", ""),
    "wah_guitar": (45, 81, 3, "short", "hand", "muted 16th-note chops, the pedal opens on the accents", "g-funk", "clavinet, moog bass", "guitar"),
    "banjo": (50, 84, 3, "ring", "hand", "fast rolling broken chords; long notes by quick picking", "country-trap - when asked", "acoustic guitar, 808", "banjo"),
    "pluck": (48, 96, 3, "short", "hand", "short notes in a repeating pattern, some softer", "every modern genre: the moving layer", "pads, leads in another octave", "trap floors"),
    # ---- winds
    "flute": (60, 91, 1, "held", "hand", "one note at a time, breaths between phrases, vibrato on long notes", "trap, r&b, lo-fi, hip hop melodies", "strings, harp, electric piano", "orch range"),
    "pan_flute": (60, 88, 1, "held", "hand", "breathy start on every note, gentle slides", "chill or mystic beats", "pads, nylon guitar", ""),
    "ocarina": (69, 89, 1, "held", "hand", "simple, pure lines, little vibrato", "plugg, trap: the synth-flute role with a real sound", "bells, 808", "trapodd"),
    "clarinet": (50, 84, 1, "held", "hand", "smooth joined lines, warm and low", "boom bap, jazzy lo-fi", "horn, strings, upright bass", "orch"),
    "alto_sax": (50, 80, 1, "held", "hand", "scoops into phrases, breath between them, vibrato at the end of long notes", "r&b, boom bap: solos and answers", "electric piano, trumpet", "horns hornsec"),
    "tenor_sax": (45, 75, 1, "held", "hand", "as the alto, breathier and lower", "r&b, boom bap leads; under a trumpet in a section", "trumpet, electric piano", "horns hornsec"),
    "saxello": (56, 86, 1, "held", "hand", "smooth, singing, high", "r&b, smooth boom bap", "electric piano, pads", ""),
    "bari_sax": (38, 68, 1, "held", "hand", "short punchy low notes, or a doubled bass riff", "funk-based boom bap", "trombone, bass guitar", "horns"),
    "trumpet": (55, 82, 1, "held", "hand", "short bright stabs or a proud melody; small falls at phrase ends", "hip hop, boom bap: top of the horns", "tenor sax, trombone below it", "horns hornsec range"),
    "trumpet_muted": (55, 82, 1, "held", "hand", "quiet, close, with space - a late-night voice", "lo-fi, r&b, boom bap", "upright bass, vibraphone", "horns"),
    "trombone": (41, 70, 1, "held", "hand", "slides between notes; long swells or low stabs", "hip hop, boom bap: weight under the trumpet", "trumpet, tenor sax, horn", "horns brass range"),
    "horn": (43, 77, 3, "held", "hand", "a section can hold chords: soft and round, or a loud blast", "trap, hip hop: epic hooks", "strings, trombone, choir", "orch brass range"),
    "horn_muted": (43, 77, 1, "held", "hand", "distant and dark, single notes", "tense intros - when asked", "low strings", "orch"),
    "tuba": (28, 55, 1, "held", "hand", "short low notes, a breath every few", "marching / southern beats - when asked", "trombone, snare", "brass"),
    "brass_stac": (43, 82, 4, "short", "hand", "stabs all together, short, on the accents - never a carpet", "trap, hip hop, boom bap hooks", "strings, 808", "horns orch"),
    "brass_stab": (43, 82, 4, "short", "hand", "short synth chords on the accents", "g-funk, pop, rage", "synth bass", ""),
    "harmonica": (60, 91, 2, "held", "hand", "bends into notes, breath in and out, a hand wah", "bluesy boom bap - when asked", "acoustic guitar", "harmon"),
    # ---- synths
    "synth_lead": (55, 91, 1, "held", "hand", "one line, joined notes glide", "g-funk, pop, rage, plugg hooks", "pads an octave below", "floors"),
    "square_lead": (60, 91, 1, "held", "hand", "simple, hollow, game-like lines", "plugg, rage", "supersaw pad", ""),
    "supersaw_lead": (55, 91, 3, "held", "hand", "wide and loud; short notes in rage", "rage, pop hooks", "distorted 808", "types trapgtr"),
    "dist_lead": (55, 88, 1, "held", "hand", "a gritty line, used in short answers", "rage, phonk", "clean pads", ""),
    "chip_lead": (64, 91, 1, "short", "flat", "every note the same strength, quick patterns", "plugg", "soft electric piano", ""),
    "gfunk_whistle": (72, 96, 1, "held", "flat", "one note, always gliding to the next, high above everything", "g-funk's lead", "moog bass, wah guitar", "whistle"),
    "talkbox": (55, 79, 1, "held", "hand", "one singing line, answers between phrases", "g-funk, r&b hooks", "wurlitzer, moog bass", "talkbox"),
    "theremin": (57, 88, 1, "held", "hand", "never separate notes: everything slides, wide vibrato", "eerie intros - when asked", "strings, pads", ""),
    "synth_pad": (43, 86, 4, "held", "hand", "slow chords that move only when the harmony does; leaves gaps so it isn't a drone", "every genre: the bed", "any lead above it", "roles floors"),
    "analog_pad": (40, 84, 4, "held", "hand", "as the pad, darker and warmer, lower", "phonk, lo-fi, g-funk", "electric piano, bells", "roles"),
    "glass_pad": (55, 91, 4, "held", "hand", "high, thin, airy", "r&b, pop", "fm piano, vocals", "roles"),
    "supersaw_pad": (45, 88, 5, "held", "hand", "wide chords, opened up in the hook", "rage, plugg, pop", "808, square lead", "roles"),
    # ---- voices
    "choir": (48, 79, 4, "held", "hand", "slow held chords, close together, breaths between them; never fast lines", "trap, drill, phonk: dark and big", "strings, church organ, piano", ""),
    "choir_aah": (48, 81, 4, "held", "hand", "as the choir, open and brighter", "hooks that lift - when asked", "strings, pads", ""),
    # ---- world
    "oud": (43, 74, 1, "ring", "hand", "one line with a plectrum (risha); long notes by fast picking; slides and small ornaments", "Arabic-flavoured beats - when asked", "qanun, ney, darbuka", "arab mideast"),
    "qanun": (50, 86, 2, "ring", "hand", "both hands with finger picks: fast runs, repeated notes, octaves", "Arabic-flavoured beats - when asked", "oud, violin line together", "arab mideast"),
    "ney": (57, 84, 1, "held", "hand", "breathy, long phrases, bends between notes", "sad Arabic melodies - when asked", "oud, strings", "arab mideast"),
    "duduk": (55, 75, 1, "held", "hand", "slow, mournful, joined notes over a held drone", "dark cinematic beats - when asked", "low strings, choir", "mideast"),
    "sitar": (48, 79, 1, "ring", "hand", "the string is pulled sideways: long vocal glides (meend); drone strings ring along", "psychedelic hip hop - when asked", "pads, hand drums", "sitar"),
    "koto": (50, 86, 2, "ring", "hand", "picked lines, sweeps across the strings, notes bent after they are struck", "Japanese-flavoured trap - when asked", "flute, 808", "koto"),
    "balalaika": (57, 86, 3, "ring", "hand", "fast tremolo strumming holds long notes", "Slavic-flavoured beats - when asked", "accordion, choir", ""),
    # ---- basses
    "808": (24, 40, 1, "held", "hand", "with the kick; lets go before the next hit; different lengths, rests, a slide into an important note", "trap, drill, phonk, rage, plugg", "a melody kept above it", "808 synbass"),
    "bass_guitar": (28, 55, 1, "held", "hand", "locks with the kick; short notes and quiet ghost notes make the funk", "boom bap, pop, r&b, hip hop", "electric piano, guitar, organ", "bass rbbass"),
    "bass_pick": (28, 55, 1, "held", "hand", "a steady picked pulse, brighter", "rock-leaning pop - when asked", "rock guitar", "upright"),
    "upright_bass": (28, 55, 1, "ring", "hand", "round notes that fade, few and deliberate, a walk now and then", "lo-fi, jazzy boom bap", "vibraphone, brushes, muted trumpet", "upright"),
    "moog_bass": (28, 55, 1, "held", "hand", "joined notes that glide, octave jumps", "g-funk", "whistle lead, clavinet", ""),
    "fm_bass": (28, 55, 1, "short", "hand", "round, short, clean", "90s r&b", "fm piano", "synbass"),
    "reese": (26, 52, 1, "held", "hand", "long, slowly beating low notes", "phonk: a layer under the 808", "808", "reese"),
}
# v13: real instruments research puts in these genres but the studio never offered on its own (trap flutes and guitars; the
# trumpet - sax - trombone line behind hip hop's soul samples; clarinet for jazz-leaning beats)
ALSO = {"trap": ("flute", "guitar", "ocarina", "analog_pad", "dark_keys"), "drill": ("guitar_acoustic", "analog_pad"),
        "rage": ("analog_pad", "glass_pad", "brass_stab", "chip_lead", "strings", "organ_soft"), "phonk": ("strings_stac", "organ_soft"),
        "pop": ("epiano", "glass_pad", "flute", "wurli"), "g-funk": ("epiano_soft", "flute", "strings_stac"), "hip hop": ("trumpet", "trombone", "guitar_hollow"),
        "boom bap": ("trumpet", "trombone", "clarinet", "bari_sax"), "lo-fi": ("clarinet", "trumpet_muted"), "r&b": ("trumpet_muted",)}


def entry(x):
    """The book's page for an instrument (its rebuilt / upgraded recordings share the page), or None."""
    x = str(x or "")
    for k in (x, x.rstrip("7"), x.replace("7", ""), x.replace("41", ""), x.replace("43", ""), {"tenor_sax_nv": "tenor_sax", "piano_knight": "piano"}.get(x, "")):
        if k in BOOK:
            return dict(zip(("lo", "hi", "voices", "hold", "touch", "how", "when", "blend", "src"), BOOK[k]))
    return None


def blends(x, others) -> bool:
    """Does the book put this sound together with one of the others?"""
    import genre_instruments as gi
    e = entry(x)
    names = [gi.NAMES.get(o, o).lower() for o in others if o]
    return bool(e) and any(n and (n in e["blend"] or n.split()[-1].rstrip("s") in e["blend"]) for n in names)


def write_doc(path):
    import genre_instruments as gi
    nn = lambda m: ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")[m % 12] + str(m // 12 - 1)
    out = ["# The instrument book", "", "How the studio plays every instrument it has, when it uses it and what it sits well with. Written from",
           "`studio/instrument_book.py`, which the composer and the Session Player read. \"When asked\" = the studio never picks it by",
           "itself, only when you name it or turn it up in the Mixer.", ""]
    fams = [(f, [i for i in ids if i in BOOK]) for f, ids in gi.FAMILY.items()] + [("Bass", ["808", "bass_guitar", "bass_pick", "upright_bass", "moog_bass", "fm_bass", "reese"]), ("Genre sounds", ["cowbell808"])]
    for f, ids in fams:
        out += [f"## {f}", "", "| Instrument | Range | Notes at once | How it's played | When | Sits well with |", "|---|---|---|---|---|---|"]
        for i in ids:
            e = entry(i)
            out.append(f"| {gi.NAMES.get(i, i.replace('_', ' '))} | {nn(e['lo'])}-{nn(e['hi'])} | {e['voices']} | {e['how']} | {e['when']} | {e['blend']} |")
        out.append("")
    out += ["## Sources", "", "The pages read for each instrument. They back the main playing rule, not every word; an instrument that isn't listed",
            "here is written from common musical practice.", ""]
    for k, u in SOURCES.items():
        ids = [gi.NAMES.get(i, i.replace("_", " ")) for i, v in BOOK.items() if k in v[8].split()]
        out.append(f"- {u}" + (f" ({', '.join(ids)})" if ids else ""))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    import os
    write_doc(os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "INSTRUMENTS.md"))
