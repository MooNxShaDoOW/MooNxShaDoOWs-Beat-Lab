"""GENRE DNA - what makes each of the studio's genres sound like itself.

Researched 16 Dec 2026 from production guides and references (sources per genre below). The composer is built around
these entries: tempo, the drum grid, the hats, where the snare lands, how the 808/bass moves, how big the melody is,
the lead sound and the chord colour all come from here, and the producer checks every beat against `checks`.
"layers" = how many MELODIC instruments play in a hook / a verse (drums + bass come on top, so a hook has ~9-12
instruments in all). Producer guides build a beat from a lead melody, a counter-melody, chords (often doubled by a
second instrument), pads and arps/plucks, brought in and out per section; there is no published per-genre average, so
these counts are the studio's targets from those guides (MooNxShaDoOW 16 Dec: never a beat with only 2 instruments playing).
Grid positions are on a 48-step bar (16th note = 3 steps, 16th triplet = 2 steps) of the REAL tempo; "bar 1/bar 2"
means the two bars of the 2-bar loop.
"""

GENRE_DNA = {
    "drill": {
        "not_inst": ['flute', 'glock', 'xylo', 'marimba', 'epiano_soft', 'epiano_bell', 'supersaw_pad', 'supersaw_lead', 'harp', 'alto_sax'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "UK/NY drill: dark, minimal, a broken two-bar pocket - tresillo (3+3+2) hats, the snare on beat 3 in "
                   "bar 1 and LATE on beat 4 in bar 2, an 808 that is a tuned, sparse LINE with a few deliberate slides, "
                   "and a small minor motif that leaves silence for the rapper.",
        "bpm": (138, 146), "half": True, "swing": 0.0,
        "snare": {"bar1": [24], "bar2": [36]},                      # beat 3, then the late beat-4 snare in bar 2
        "pickups": {"part": "rim", "steps": [[18], [30, 45]], "vel": 0.42},   # quieter counter-snare / rim pickups
        "hats": "tresillo",                                         # 16ths in groups of 3+3+2: steps 0,9,18,24,33,42
        "hat_rolls": "before_snare_and_bar2_end",
        "kick": "sparse",                                           # not under every 808 note
        "bass": {"mode": "808_line", "slides_per_8_bars": 2, "slide_to": [0, 7, 12], "verse_short": 0.6},
        "motif_notes": {"hook": (3, 5), "verse": (2, 3)},           # notes per FELT bar (= 2 real bars)
        "lead_pref": ["piano", "bell", "strings_pizz", "pluck", "glock"], "chords_pref": ["piano", "strings", "choir", "dark_keys"],
        "chord_ext": 0, "crash_every_phrase": False, "texture": False,
        "layers": {"hook": 5, "verse": 3}, "double_pref": ["strings", "choir", "strings_pizz"], "arp_pref": ["bell", "strings_pizz", "pluck", "tubular_bells", "glock", "harp"], "arp_rate": 0.25,
        "traits": [
            "140-146 BPM, counted half-time (feels like 70)",
            "hi-hats in a 3+3+2 (tresillo) 16th pattern, a few hits removed, velocities alternating, short rolls into the snare and at the end of bar 2",
            "two-bar drum phrase: snare on beat 3 in bar 1, on beat 4 in bar 2 (the drill 'pull'); quiet rim/counter-snare pickups",
            "sparse kicks - not every 808 note has a kick",
            "808 tuned to the key, mono, rhythmically sparse; about two slides per 8 bars, leading into the root, fifth or octave near a bar end - never sliding every note",
            "melody: a 2-4 note dark minor motif (piano, bells, plucked strings, choir) with a gap in every bar; repeat it, change one note in bar 4/8",
            "the motif carries the beat; supporting layers (strings, choir, bells) sit under it and out of the vocal range",
        ],
        "avoid": ["a one-bar trap pattern", "sliding into every 808 note", "triplet trap hats everywhere", "busy melodies filling the vocal space",
                  "kick and 808 fighting for the same low end"],
        "checks": ["tresillo_hats", "drill_snares", "slides_per_8", "small_motif"],
        "sources": ["https://en.wikipedia.org/wiki/UK_drill", "https://beatstorapon.com/blog/how-to-make-a-drill-beat/",
                    "https://www.attackmagazine.com/technique/beat-dissected/uk-drill/", "https://violetrecording.com/how-to-make-uk-drill-beats/"],
    },
    "trap": {
        "not_inst": ['choir', 'choir_aah', 'flute', 'glock', 'xylo', 'marimba', 'harp', 'synth_pad', 'supersaw_pad', 'epiano_soft', 'epiano_bell', 'alto_sax'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Trap: half-time - kick on 1, a short snappy clap/snare on beat 3 of every bar - hats that change speed "
                   "(8ths, triplet bursts, 32nd rolls), a booming 808 that follows the kick and slides at phrase ends, a "
                   "dark melodic loop, and the crash marking each 4-bar section.",
        "bpm": (130, 150), "half": True, "swing": 0.0,
        "snare": {"bar1": [24], "bar2": [24]}, "clap_layer": True,
        "pickups": None,
        "hats": "trap_8ths", "hat_rolls": "every_2nd_bar_and_phrase_end",
        "kick": "trap",
        "bass": {"mode": "808_kick", "slides_per_8_bars": 2, "slide_to": [12, 7, -5], "verse_short": 1.0},
        "motif_notes": {"hook": (4, 7), "verse": (2, 4)},
        "lead_pref": ["bell", "pluck", "piano", "dark_keys", "strings_pizz", "brass_stac", "horn"], "chords_pref": ["piano", "dark_keys", "strings", "grand_piano"],
        "chord_ext": 0, "crash_every_phrase": True, "open_hat": True, "texture": False,
        "layers": {"hook": 5, "verse": 4}, "double_pref": ["strings", "brass_stac", "horn"], "arp_pref": ["pluck", "bell", "kalimba", "tubular_bells", "music_box", "celesta"], "arp_rate": 0.125,
        "traits": [
            "130-150 BPM, half-time: kick on 1, snare/clap on beat 3 of every bar",
            "short, snappy 808-style clap/snare (layered)",
            "hats that shift speed: steady 8ths with triplet bursts and 1/32 rolls, an open hat for lift",
            "a deep 808 that follows the kick, with slides into the next phrase",
            "a dark melodic loop: bells, plucks, piano, strings, brass",
            "the crash marks the downbeat of each 4-bar section",
        ],
        "avoid": ["boom-bap snares on 2 and 4", "the same hat speed all the way through", "an 808 out of key",
                  "airy plugg sounds - choir, flute, glockenspiel, bright pads, happy major loops"],
        "checks": ["halftime_snare", "hat_rolls", "crash_phrases", "kick_808"],
        "sources": ["https://blog.native-instruments.com/how-to-make-a-trap-beat/",
                    "https://www.musicradar.com/tuition/tech/10-tricks-every-trap-producer-should-know-638684",
                    "https://www.edmprod.com/how-to-make-trap-music/", "https://blog.landr.com/trap-hats"],
    },
    "phonk": {
        "not_inst": ['flute', 'glock', 'xylo', 'marimba', 'harp', 'epiano_soft', 'epiano_bell', 'alto_sax', 'strings_pizz'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Phonk (drift phonk): Memphis-rooted trap where a pitched 808 COWBELL plays the melody over a heavily "
                   "distorted 808, hard half-time drums and a dark, lo-fi edge - mood over polish.",
        "bpm": (130, 150), "half": True, "swing": 0.0,
        "snare": {"bar1": [24], "bar2": [24]}, "clap_layer": True, "pickups": None,
        "hats": "trap_8ths", "hat_rolls": "phrase_end", "kick": "trap",
        "bass": {"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, -5], "verse_short": 1.0, "distort": True},
        "motif_notes": {"hook": (5, 8), "verse": (3, 5)},
        "lead_force": "cowbell808", "lead_pref": ["cowbell808"], "chords_pref": ["dark_keys", "choir", "synth_pad"],
        "chord_ext": 0, "crash_every_phrase": True, "texture": True,
        "layers": {"hook": 5, "verse": 3}, "double_pref": ["choir", "strings", "dark_keys"], "arp_pref": ["bell", "pluck"], "arp_rate": 0.125,
        "traits": [
            "an 808 cowbell, pitched, playing the melody - loud (phonk's signature)",
            "heavy, distorted / clipped 808 bass",
            "hard half-time drums (kick 1, snare/clap 3), crashing cymbals",
            "dark, Memphis-era mood; lo-fi grit is welcome",
        ],
        "avoid": ["clean polished pads as the lead", "no cowbell"],
        "checks": ["cowbell_lead", "halftime_snare"],
        "sources": ["https://en.wikipedia.org/wiki/Phonk", "https://blog.landr.com/what-is-phonk",
                    "https://www.native-instruments.com/blogs/blog/phonk-music", "https://melodics.com/blog/producers-guide-to-phonk-music"],
    },
    "rage": {
        "not_inst": ['flute', 'glock', 'xylo', 'marimba', 'harp', 'epiano_soft', 'epiano', 'wurli', 'alto_sax', 'strings_pizz', 'guitar', 'guitar_acoustic'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Rage: aggressive Opium-style trap - a bright, detuned SUPERSAW lead over a one-chord minor vamp, "
                   "distorted 808s and fast rolling hats, built for energy.",
        "bpm": (140, 160), "half": True, "swing": 0.0,
        "snare": {"bar1": [24], "bar2": [24]}, "clap_layer": True, "pickups": None,
        "hats": "trap_16ths", "hat_rolls": "every_2nd_bar_and_phrase_end", "kick": "trap",
        "bass": {"mode": "808_kick", "slides_per_8_bars": 2, "slide_to": [12, -5], "verse_short": 1.0, "distort": True},
        "motif_notes": {"hook": (6, 10), "verse": (3, 5)},
        "lead_force": "supersaw_lead", "lead_pref": ["supersaw_lead"], "chords_pref": ["supersaw_pad", "synth_pad"],
        "chord_ext": 0, "crash_every_phrase": True, "vamp": True, "texture": False,
        "layers": {"hook": 5, "verse": 3}, "double_pref": ["supersaw_pad", "synth_pad", "choir"], "arp_pref": ["pluck", "synth_lead", "bell"], "arp_rate": 0.125,
        "traits": [
            "140-160 BPM half-time",
            "bright, detuned supersaw lead (often arpeggiated) - the star of the beat",
            "very simple harmony: one minor key vamp, few chord changes",
            "distorted, blown-out 808s; fast rolling hats",
        ],
        "avoid": ["soft acoustic leads", "busy chord changes"],
        "checks": ["supersaw_lead", "halftime_snare"],
        "sources": ["https://en.wikipedia.org/wiki/Rage_(music_genre)", "https://www.melodigging.com/genre/rage",
                    "https://musicproductionwiki.com/articles/how-to-make-rage-beats"],
    },
    "plugg": {
        "not_inst": ['dark_keys', 'brass_stac', 'horn', 'strings_pizz', 'dist_lead', 'alto_sax'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Plugg: airy, bouncy Atlanta trap - simple chords, sparkly video-game bells, hard 808s carrying the low "
                   "end, and SPARSE drums with few hats, beat skips and crashes.",
        "bpm": (135, 150), "half": True, "swing": 0.06,
        "snare": {"bar1": [24], "bar2": [24]}, "clap_layer": False, "pickups": None,
        "hats": "sparse", "hat_rolls": "phrase_end", "kick": "trap",
        "bass": {"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, 7], "verse_short": 1.0},
        "motif_notes": {"hook": (4, 7), "verse": (3, 5)},
        "lead_pref": ["bell", "chip_lead", "glock", "pluck", "synth_lead"], "chords_pref": ["synth_pad", "epiano", "choir"],
        "chord_ext": 7, "crash_every_phrase": True, "beat_skips": True, "texture": False,
        "layers": {"hook": 5, "verse": 4}, "double_pref": ["choir", "strings", "epiano"], "arp_pref": ["bell", "glock", "kalimba", "pluck", "xylo", "music_box"], "arp_rate": 0.125,
        "traits": [
            "130-150 BPM half-time, bouncy and a little swung",
            "simple chords, repetitive addictive melody - bells / video-game style synths",
            "hard, prominent 808s carry the low end",
            "sparse drums: few hi-hats, crashes, 'beat skips' where the drums cut out",
        ],
        "avoid": ["dense trap hat rolls everywhere", "dark drill piano"],
        "checks": ["sparse_hats", "beat_skips"],
        "sources": ["https://en.wikipedia.org/wiki/Plugg", "https://www.reasonstudios.com/news/post/how-to-make-plugg-beats"],
    },
    "g-funk": {
        "not_inst": ['choir', 'choir_aah', 'glock', 'flute', 'harp', 'marimba', 'xylo', 'brass_stac', 'supersaw_pad'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        # (the measured numbers live in gfunk.py; from version 41 every beat is held against them)
        "summary": "G-funk: West Coast, laid-back, most records at 92-97 BPM - one high gliding lead (the Minimoog 'whistle', a talk box or a "
                   "synth lead) over a short rubbery bass riff that rests, a few soft Rhodes / organ chords, the backbeat with a clap and soft "
                   "eighth hats close to straight, with room left for a voice.",
        "bpm": (86, 100), "half": False, "swing": 0.12,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "clap_layer": True, "pickups": None,
        "hats": "swung_16ths", "hat_rolls": None, "kick": "boombap",
        "bass": {"mode": "groove", "funky": True},
        "motif_notes": {"hook": (3, 6), "verse": (2, 4)},
        "lead_force": None, "lead_sig": True,   # 19 Dec: any of these leads IS the g-funk sound - it stays under the rapper in a remix
        "lead_pref": ["gfunk_whistle", "talkbox", "synth_lead"], "chords_pref": ["epiano", "organ", "wurli"],   # MooNxShaDoOW 18 Dec: the whine REBUILT as a real Minimoog (the sine one "sounds AI"), + talk box
        "chord_ext": 7, "crash_every_phrase": False, "texture": False,
        "layers": {"hook": 6, "verse": 4}, "double_pref": ["strings", "synth_pad", "organ_soft"], "arp_pref": ["wah_guitar", "guitar", "pluck", "marimba"], "arp_rate": 0.25,
        "traits": [
            "most records at 92-97 BPM, laid-back but close to straight (plain soft eighth hats, a light 16th now and then)",
            "one high gliding lead - a Minimoog 'whine' around C5-C6 (joined notes slide, vibrato only on held notes), a talk box or a synth lead - the 90s West Coast sound",
            "a short, warm, rubbery bass riff that lets go and rests (live-bass feel)",
            "few soft Rhodes / organ chords with 7ths, muted guitar chops; claps on 2 and 4, about 3 to 4 kicks a bar",
            "space: at most three melodic parts under a voice, never two gliding voices at once",
        ],
        "avoid": ["trap hats", "808 slides", "dark drill melodies", "a shrill or wobbling whistle", "a bass that never stops"],
        "checks": ["backbeat_2_4"],   # whistle_lead dropped (MooNxShaDoOW 18 Dec)
        "sources": ["https://en.wikipedia.org/wiki/G-funk", "https://www.melodigging.com/genre/g-funk",
                    "https://www.musicradar.com/tuition/tech/how-to-make-a-dr-dre-gin-juice-style-lead-sound-211693",
                    "https://www.syntorial.com/preset-recipe/dr-dre-nuthin-but-a-g-thang-lead/", "https://flypaper.soundfly.com/?p=8093",
                    "https://chadkiser.com/2018/10/05/conversations-with-chad-colin-wolfe-talks-making-the-chronic-with-dr-dre-working-with-2pac-mc-breed/",
                    "https://www.modernbeats.com/hit-talk/dr-dre-nuthin-but-a-g-thang-learn-mix-production/"],
    },
    "boom bap": {
        "not_inst": ['synth_pad', 'supersaw_pad', 'supersaw_lead', 'synth_lead', 'glock', 'xylo', 'marimba', 'harp', 'choir', 'choir_aah', 'dist_lead'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Boom bap: golden-age East Coast - 85-95 BPM, a punchy kick and cracking snare on 2 and 4, MPC/SP-1200 "
                   "swing (~58% on 16ths), dusty sampled-sounding keys and a smooth bass line.",
        "bpm": (85, 95), "half": False, "swing": 0.18,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "pickups": {"part": "snare", "steps": [[], [45]], "vel": 0.3},
        "hats": "swung_8ths", "hat_rolls": None, "kick": "boombap",
        "bass": {"mode": "groove"},
        "motif_notes": {"hook": (3, 6), "verse": (2, 4)},
        "lead_pref": ["piano", "epiano", "alto_sax", "tenor_sax", "vibraphone", "strings", "horn"], "chords_pref": ["piano", "epiano", "wurli", "strings"],
        "chord_ext": 7, "crash_every_phrase": False, "texture": True,
        "layers": {"hook": 5, "verse": 3}, "double_pref": ["strings", "horn", "organ_soft"], "arp_pref": ["vibraphone", "guitar_hollow", "harp", "marimba"], "arp_rate": 0.25,
        "traits": [
            "85-95 BPM; kick on 1 and the 'and' of 3, snare on 2 and 4",
            "MPC-style swing on the 16ths (about 55-60%) - the head-nod",
            "dusty, vintage drum sounds and sampled-feeling jazz/soul keys",
            "a smooth bass line; ghost snares",
        ],
        "avoid": ["808 slides", "trap hat rolls", "a dead-straight grid"],
        "checks": ["backbeat_2_4", "swing"],
        "sources": ["https://www.native-instruments.com/blogs/blog/what-is-boom-bap",
                    "https://www.attackmagazine.com/technique/beat-dissected/90s-boom-bap-hip-hop/",
                    "https://www.audeobox.com/learn/mpc-software/classic-hip-hop-workflow/"],
    },
    "lo-fi": {
        "not_inst": ['supersaw_pad', 'supersaw_lead', 'synth_lead', 'brass_stac', 'choir', 'choir_aah', 'dist_lead', 'dark_keys'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Lo-fi hip hop: 70-90 BPM, relaxed swung drums, jazz chords with 7ths and 9ths, warm filtered keys and "
                   "quiet vinyl crackle / tape wobble - a simple loop that builds slightly.",
        "bpm": (70, 88), "half": False, "swing": 0.22,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "pickups": None,
        "hats": "swung_8ths", "hat_rolls": None, "kick": "boombap",
        "bass": {"mode": "groove"},
        "motif_notes": {"hook": (3, 5), "verse": (2, 3)},
        "lead_pref": ["epiano", "kalimba", "piano", "guitar_hollow", "vibraphone", "flute", "wurli"], "chords_pref": ["epiano", "epiano_trem", "wurli", "piano", "guitar_hollow"],
        "chord_ext": 9, "crash_every_phrase": False, "texture": True,
        "layers": {"hook": 5, "verse": 4}, "double_pref": ["synth_pad", "strings", "choir"], "arp_pref": ["guitar_hollow", "kalimba", "vibraphone", "harp", "glock", "marimba", "music_box", "celesta"], "arp_rate": 0.25,
        "traits": [
            "70-90 BPM, relaxed half-time feel, swing 50-60%",
            "jazz chords: 7ths and 9ths (never bare triads)",
            "warm, filtered keys / guitar; quiet vinyl crackle and tape warble under the drums",
            "a repetitive loop that builds a little; breakdowns where parts drop out",
        ],
        "avoid": ["bright, hard trap drums", "bare triads"],
        "checks": ["extended_chords", "swing"],
        "sources": ["https://www.masterclass.com/articles/what-is-lofi-explained", "https://blog.soundtrap.com/?p=649",
                    "https://splice.com/blog/how-to-make-lofi-music/"],
    },
    "hip hop": {
        "not_inst": ['supersaw_pad', 'supersaw_lead', 'glock', 'xylo', 'marimba', 'dist_lead'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "Hip hop (general): 85-100 BPM, kick and snare on 2 and 4 with a head-nodding swing, a melodic loop and a "
                   "bass that locks with the kick.",
        "bpm": (86, 98), "half": False, "swing": 0.08,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "pickups": None,
        "hats": "swung_8ths", "hat_rolls": None, "kick": "boombap",
        "bass": {"mode": "808_kick"},
        "motif_notes": {"hook": (4, 6), "verse": (2, 4)},
        "lead_pref": ["piano", "strings", "bell", "epiano"], "chords_pref": ["piano", "strings", "epiano"],
        "chord_ext": 7, "crash_every_phrase": False, "texture": False,
        "layers": {"hook": 5, "verse": 3}, "double_pref": ["strings", "choir", "synth_pad"], "arp_pref": ["pluck", "bell", "hand_chimes", "harp"], "arp_rate": 0.25,
        "traits": ["85-100 BPM, snare on 2 and 4", "a light swing", "a looped melodic idea", "bass locked to the kick"],
        "avoid": [], "checks": ["backbeat_2_4"],
        "sources": ["https://www.native-instruments.com/blogs/blog/hip-hop-drums-101"],
    },
    "r&b": {
        "not_inst": ['supersaw_pad', 'supersaw_lead', 'glock', 'xylo', 'brass_stac', 'dist_lead', 'strings_pizz', 'dark_keys'],   # MooNxShaDoOW 17 Dec: sounds that pull it toward another genre (his words still win)
        "summary": "R&B: 60-90 BPM, extended chords (7ths, 9ths, 11ths) on Rhodes/Wurli/piano, soft warm drums sitting "
                   "behind the beat, a round bass and lots of space for the voice.",
        "bpm": (66, 90), "half": False, "swing": 0.06,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "pickups": None,
        "hats": "soft_space", "hat_rolls": None, "kick": "rnb",
        "bass": {"mode": "808_kick"},
        "motif_notes": {"hook": (3, 5), "verse": (1, 3)},
        "lead_pref": ["epiano", "wurli", "tenor_sax", "guitar_hollow", "strings", "piano"], "chords_pref": ["epiano", "epiano_trem", "fm_piano", "wurli", "piano", "strings"],
        "chord_ext": 9, "crash_every_phrase": False, "texture": False,
        "layers": {"hook": 6, "verse": 4}, "double_pref": ["strings", "synth_pad", "choir"], "arp_pref": ["vibraphone", "guitar_hollow", "harp", "pluck", "bell"], "arp_rate": 0.25,
        "traits": [
            "60-90 BPM (68-75 is the modern pocket)",
            "extended chords: 7ths, 9ths, 11ths - triads sound thin here",
            "soft, warm, natural drums; laid-back, slightly behind the beat",
            "round bass; space - the arrangement serves the singer",
        ],
        "avoid": ["distorted drums", "bare triads", "busy hats"],
        "checks": ["extended_chords"],
        "sources": ["https://output.com/blog/rnb-type-beat", "https://www.audeobox.com/learn/logic-pro/how-to-make-rnb-beats-in-logic-pro/",
                    "https://violetrecording.com/how-to-make-rnb-music/"],
    },
    "pop": {
        "summary": "Pop: 96-124 BPM, a steady four-to-the-floor or backbeat, bright major-key hooks and a clear build into "
                   "the chorus.",
        "bpm": (96, 124), "half": False, "swing": 0.0,
        "snare": {"bar1": [12, 36], "bar2": [12, 36]}, "pickups": None,
        "hats": "pop", "hat_rolls": None, "kick": "pop",
        "bass": {"mode": "groove"},
        "motif_notes": {"hook": (5, 8), "verse": (3, 5)},
        "lead_pref": ["synth_lead", "piano", "pluck", "guitar"], "chords_pref": ["piano", "synth_pad", "guitar"],
        "chord_ext": 0, "crash_every_phrase": True, "texture": False,
        "layers": {"hook": 6, "verse": 4}, "double_pref": ["strings", "synth_pad", "guitar"], "arp_pref": ["pluck", "bell", "guitar"], "arp_rate": 0.125,
        "traits": ["bright, catchy hook", "clear build into the chorus", "steady, danceable drums"],
        "avoid": [], "checks": [], "sources": [],
    },
}


def dna(genre: str) -> dict:
    import tuning
    return tuning.off_the_never_list(tuning.over("dna", genre, GENRE_DNA.get(genre) or GENRE_DNA["trap"]), genre)


def guide_text(genre: str, d: dict = None) -> str:
    d = d or dna(genre)
    genre = f"{d['style']} (a {genre} style)" if d.get("style") else genre
    return (f"{genre.upper()}: {d['summary']}\n  defining traits: " + "; ".join(d["traits"]) +
            ("\n  avoid: " + "; ".join(d["avoid"]) if d.get("avoid") else ""))
