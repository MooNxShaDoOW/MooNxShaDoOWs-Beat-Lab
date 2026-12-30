"""Styles inside the genres (23 Dec 2026): Jersey club, Detroit, Chicago drill, jerk, Memphis rap ...

MooNxShaDoOW sent a video that walks through forty hip-hop styles (prodquak, "15 Hip-Hop Subgenres in Just 15 Minutes"). Half of their names came out as a plain
hip hop beat here, and every kind of drill was the same drill. A style is its parent genre's DNA (genre_dna.py) with what makes it different put on top:
tempo, where kick and snare fall, how the hats move, the sounds, how much melody. Everything else - the team, the mix, the Mixer - works as for the parent.

  parent   the genre it lives in           words    how people ask for it
  dna      changes to the parent's DNA     kick     16th steps of two bars (0-31), each possible line is one choice; None = the parent's grammar
  ways     how the hats move (grooves.WAYS), with weights      none = bars without hats
  expert   the team's ranges for it (team_room.EXPERT)         tone = how its instruments are coloured
  dens     how many layers it may have (composer.DENSITY)
  low      the share of the sound under 120 Hz it aims at      kick_len = the longest its kick may ring (s): many kicks need a short one
  bass     the bass sounds it is played on (else the genre's own choice); his words and his Mixer still win
  chords_how   how its chords are played (composer.CHORD_STYLES)
Facts come from the sources; where only the video said it, the source is the video."""
import re

VIDEO = "https://www.youtube.com/watch?v=cAw-1H1zGXY"
JERSEY = (0, 4, 8, 11, 14, 16, 20, 24, 27, 30)                               # steps 1, 5, 9, 12, 15 of every bar (4-4-3-3-2)
STYLES = {
    "jersey club": dict(
        parent="trap", words=r"jersey\s*(?:club)?(?!\s*drill)|jersey club rap",
        say="Jersey club: five running kicks in every bar (4-4-3-3-2), claps on 2 and 4, few hats, short bass, one simple riff",
        kick=[JERSEY, JERSEY, tuple(x for x in JERSEY if x != 20), tuple(x for x in JERSEY if x != 24)], ways={"offs": 3, "eighths": 2, "quarters": 1},
        dna=dict(bpm=(130, 142), snare={"bar1": [12, 36], "bar2": [12, 36]}, hat_rolls=None, crash_every_phrase=False, open_hat=True, motif_notes={"hook": (3, 6), "verse": (2, 3)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 0, "slide_to": [12], "verse_short": 0.6},
                 lead_pref=["pluck", "synth_lead", "bell", "piano", "square_lead"], chords_pref=["synth_pad", "piano", "epiano", "analog_pad"], checks=["style_snares"]),
        expert=dict(kicks=(3.5, 5.2), hats=(3, 8), bass=(1.5, 5.2)), chords_how=("stabs", "stabs", "pulse"), tone="open", low=.62, kick_len=.2,
        sources=["https://beatstorapon.com/blog/how-to-make-a-jersey-club-beat/", "https://www.native-instruments.com/blogs/blog/jersey-club", "https://orphiq.com/resources/what-is-jersey-club"]),
    "jersey drill": dict(
        parent="drill", words=r"jersey\s*drill|nj drill|new jersey drill",
        say="Jersey drill: the Jersey kick made harder and darker, claps on 2 and 4, drill's 808 slides",
        kick=[JERSEY, tuple(x for x in JERSEY if x != 24)], ways=None,
        dna=dict(bpm=(140, 155), snare={"bar1": [12, 36], "bar2": [12, 36]}, pickups=None, checks=["style_snares", "slides_per_8"],
                 bass={"mode": "808_kick", "slides_per_8_bars": 2, "slide_to": [0, 7, 12], "verse_short": 0.7}),
        expert=dict(kicks=(3.5, 5.2), bass=(1.5, 5.2)), tone="dark", low=.62, kick_len=.2,
        sources=["https://blog.soundtrap.com/?p=1233", "https://beatstorapon.com/blog/how-to-make-a-jersey-club-beat/", VIDEO]),
    "detroit": dict(
        parent="trap", words=r"detroit|flint(?:\s*michigan)?",
        say="Detroit: fast (175-200, felt at half), a short dark minor piano loop, a short bouncy 808, a small pitched-up snare, almost no hats",
        kick=[(0, 6, 10, 16, 22, 27), (0, 3, 10, 16, 22, 26), (0, 6, 11, 19, 22), (0, 10, 14, 16, 26), (0, 3, 6, 16, 22, 30)], ways={"quarters": 3, "offs": 3, "eighths": 1},
        snares=[([24], [24]), ([24], [24]), ([24], [24, 36]), ([24], [36])],
        dna=dict(bpm=(176, 200), hat_rolls=None, crash_every_phrase=False, open_hat=False, motif_notes={"hook": (5, 8), "verse": (3, 5)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 2, "slide_to": [12, 7], "verse_short": 0.55}, snare={"bar1": [24], "bar2": [24]},
                 lead_pref=["piano", "piano", "bell", "strings_pizz"], chords_pref=["piano", "piano", "dark_keys", "strings"], checks=["style_snares", "kick_808"]),
        expert=dict(kicks=(1.8, 3.4), hats=(2, 6), bass=(1.6, 3.4), lead=(4, 9)), chords_how=("broken", "pulse", "held"), tone="dark",
        sources=["https://tiger-sounds.com/how-to-make-a-detroit-type-beat/", "https://wavgrind.com/blogs/music-production/how-to-make-detroit-beats-ultimate-guide", "https://output.com/blog/detroit-type-beat"]),
    "milwaukee": dict(
        parent="trap", words=r"milwaukee|low\s*-?end (?:rap|beat|type)|lowend",
        say="Milwaukee low end: a clap on every beat, a busy booming low end, a thin little melody, made to dance",
        kick=[(0, 3, 6, 10, 16, 19, 22, 26), (0, 6, 11, 14, 16, 22, 27), (0, 3, 8, 11, 16, 19, 24, 30), (0, 6, 10, 14, 19, 22, 26)], ways={"eighths": 3, "offs": 2, "quarters": 1},
        dna=dict(bpm=(150, 170), snare={"bar1": [0, 12, 24, 36], "bar2": [0, 12, 24, 36]}, hat_rolls=None, crash_every_phrase=False, motif_notes={"hook": (3, 5), "verse": (2, 3)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, 7], "verse_short": 0.8},
                 lead_pref=["synth_lead", "piano", "square_lead", "bell"], chords_pref=["synth_pad", "piano", "dark_keys"], checks=["style_snares", "kick_808"]),
        expert=dict(kicks=(2.6, 4.4), bass=(2, 4.4), hats=(3, 8)), chords_how=("stabs", "pulse", "held"), tone="open", low=.68, kick_len=.24,
        sources=["https://deepcutmagazine.com/milwaukee-lowend-scene-report/", "https://thesoundatlas.org/discover/lowend", "https://www.powmag.net/p/a-guide-to-the-best-of-2020s-milwaukee-rap"]),
    "chicago drill": dict(
        parent="drill", words=r"chicago(?!\s*house)(?:\s*drill)?|chi(?:raq|town)(?:\s*drill)?|chief keef|young chop",
        say="Chicago drill: slow and heavy like trap - the snare on 3 in every bar, a long booming 808, brass, bells and choir, crashes",
        kick=None, ways={"eighths": 4, "gallop": 1, "triplets": 1.5},
        dna=dict(bpm=(122, 140), snare={"bar1": [24], "bar2": [24]}, pickups=None, hats="trap_8ths", hat_rolls="every_2nd_bar_and_phrase_end", crash_every_phrase=True,
                 bass={"mode": "808_kick", "slides_per_8_bars": 0.5, "slide_to": [12], "verse_short": 1.0}, motif_notes={"hook": (3, 6), "verse": (2, 4)},
                 lead_pref=["bell", "brass_stac", "horn", "piano", "strings"], chords_pref=["choir", "strings", "brass_stac", "synth_pad"], checks=["halftime_snare", "crash_phrases", "kick_808"]),
        expert=dict(slides=(0, 3), hats=(5, 9)), tone="dark",
        sources=["https://ampedstudio.com/blog/what-is-drill-music/", "https://www.masterclass.com/articles/drill-music-guide", "https://audio.com/blog/how-to-make-a-drill-beat"]),
    "jerk drill": dict(
        parent="drill", words=r"jerk\s*drill",
        say="Jerk drill: jerk's extra snares slowed down and made dark, over drill's 808",
        kick=[(0, 6, 16, 26), (0, 10, 16, 22), (0, 7, 14, 23), (0, 6, 14, 16, 27)], ways=None,
        snares=[([12, 21, 36], [12, 36, 42]), ([12, 36], [12, 21, 36]), ([12, 36, 42], [12, 21, 36]), ([12, 30, 36], [12, 36, 42])],
        dna=dict(bpm=(132, 142), snare={"bar1": [12, 21, 36], "bar2": [12, 36, 42]}, pickups=None, checks=["style_snares", "slides_per_8"]),
        expert=dict(), tone="dark", sources=[VIDEO, "https://nameonthebeat.com/en/blogs/alles-over-beats/how-to-make-a-jerk-beat-in-fl-studio"]),
    "jerk": dict(
        parent="plugg", words=r"(?:underground\s*)?jerk(?!\s*drill)(?:in)?|hood\s*-?trap",
        say="Jerk: the snares lead - 2 and 4 with extra ones beside them - airy high chords, few short kicks that answer the snare",
        kick=[(0, 6, 16, 26), (0, 10, 19, 26), (0, 7, 16, 23), (0, 14, 16, 22)], ways={"eighths": 3, "quarters": 1, "gallop": 1},
        snares=[([12, 21, 36], [12, 36, 42]), ([12, 36], [12, 21, 36, 42]), ([12, 21, 36], [12, 36, 39]), ([12, 36, 42], [12, 21, 36]), ([12, 30, 36], [12, 36, 42]), ([12, 15, 36], [12, 21, 36])],
        dna=dict(bpm=(142, 158), snare={"bar1": [12, 21, 36], "bar2": [12, 36, 42]}, pickups=None, hat_rolls=None, motif_notes={"hook": (4, 7), "verse": (2, 4)},
                 lead_pref=["bell", "epiano_bell", "pluck", "synth_lead"], chords_pref=["synth_pad", "epiano", "analog_pad", "epiano_soft"], checks=["style_snares"]),
        expert=dict(hats=(3, 8)), tone="open",
        sources=["https://nameonthebeat.com/en/blogs/alles-over-beats/how-to-make-a-jerk-beat-in-fl-studio", "https://www.melodigging.com/genre/jerk", "https://blog.soundtrap.com/jerk-trap/"]),
    "memphis rap": dict(
        parent="phonk", words=r"memphis(?:\s*(?:rap|phonk))?|three 6 mafia",
        say="Memphis rap: the 90s tape sound phonk grew from - a dusty 808 kit, a cowbell, 8th-note hats, a short creepy organ or piano loop",
        kick=None, ways={"eighths": 5, "lope": .5},
        dna=dict(bpm=(132, 160), hat_rolls=None, texture=True, motif_notes={"hook": (3, 6), "verse": (2, 4)}, lead_force=None, lead_sig=None,
                 lead_pref=["piano", "bell", "organ_soft", "dark_keys", "strings_pizz"], chords_pref=["organ_soft", "choir", "dark_keys", "piano", "strings"], checks=["style_snares"]),
        expert=dict(), tone="dark",
        sources=["https://en.wikipedia.org/wiki/Memphis_rap", "https://note.com/soundwitches/n/nf27c9a5720a1", "https://melodics.com/blog/producers-guide-to-phonk-music"]),
    "modern west coast": dict(
        parent="hip hop", words=r"(?:modern|new)\s*west\s*coast|(?:dj\s*)?mustard|ratchet|ebk|bay area|hyphy",
        say="Modern West Coast: 95-105 BPM, claps on 2 and 4, almost no hats, a clean 808 and a riff of three to five notes",
        kick=[(0, 6, 10, 16, 22, 26), (0, 7, 10, 16, 23), (0, 3, 10, 16, 19, 26), (0, 6, 16, 22, 30)], ways={"quarters": 2, "offs": 3},
        dna=dict(bpm=(94, 105), snare={"bar1": [12, 36], "bar2": [12, 36]}, swing=0.0, motif_notes={"hook": (3, 5), "verse": (2, 3)}, texture=False,
                 bass={"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, 7], "verse_short": 0.7},
                 lead_pref=["pluck", "piano", "synth_lead", "bell"], chords_pref=["synth_pad", "piano", "strings_pizz", "analog_pad"], checks=["style_snares"]),
        expert=dict(hats=(2, 5), kicks=(1.8, 3.2), lead=(2, 5), space=(.25, .75)), chords_how=("stabs", "stabs", "held"), tone="open", bass808=True,
        sources=["https://www.melodigging.com/genre/ratchet-music", "https://en.wikipedia.org/wiki/Mustard_(music_producer)", VIDEO]),
    # ---- 23 Dec pm, MooNxShaDoOW: "try to enrich genres with well known subgenres"
    "crunk": dict(
        parent="trap", words=r"crunk|lil jon",
        say="Crunk: big short 808 claps, a stomping kick, a heavy bass and one short synth figure that keeps coming back - made for a crowd",
        kick=[(0, 6, 10, 16, 22), (0, 6, 16, 20, 26), (0, 3, 10, 16, 26), (0, 10, 16, 19, 22)], ways={"eighths": 3, "quarters": 2, "offs": 1},
        dna=dict(bpm=(140, 158), hat_rolls=None, crash_every_phrase=True, motif_notes={"hook": (4, 7), "verse": (2, 4)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 0, "slide_to": [12], "verse_short": 0.9},
                 lead_pref=["synth_lead", "square_lead", "brass_stac", "bell"], chords_pref=["synth_pad", "strings", "dark_keys", "piano"], checks=["halftime_snare", "kick_808"]),
        expert=dict(hats=(3, 8), kicks=(1.6, 3)), chords_how=("stabs", "held"), tone="open", low=.7, kick_len=.3,
        sources=["https://www.melodigging.com/genre/crunk", "https://en.wikipedia.org/wiki/Crunk"]),
    "uk drill": dict(
        parent="drill", words=r"uk\s*drill|london\s*drill",
        say="UK drill: 3+3+2 hats, the snare that lands late in bar two, sliding 808s, and a film-score mood - strings, choir and dark pads",
        kick=None, ways=None,
        dna=dict(bpm=(138, 145), bass={"mode": "808_line", "slides_per_8_bars": 3, "slide_to": [0, 7, 12], "verse_short": 0.6},
                 lead_pref=["strings", "strings_pizz", "piano", "choir", "celesta"], chords_pref=["strings", "choir", "synth_pad", "dark_keys"], double_pref=["strings", "choir", "horn"]),
        expert=dict(slides=(1, 4)), tone="dark",
        sources=["https://orphiq.com/resources/drill-chords", "https://en.wikipedia.org/wiki/UK_drill", "https://audio.com/blog/how-to-make-a-drill-beat"]),
    "ny drill": dict(
        parent="drill", words=r"(?:ny|nyc|new york|brooklyn|bronx)\s*drill|pop smoke",
        say="New York drill: faster and barer - a piano, bell or simple synth figure over few chords, while a hard sliding 808 carries the harmony",
        kick=None, ways=None,
        dna=dict(bpm=(141, 150), bass={"mode": "808_line", "slides_per_8_bars": 3, "slide_to": [0, 7, 12, -5], "verse_short": 0.8},
                 lead_pref=["piano", "bell", "pluck", "synth_lead"], chords_pref=["piano", "dark_keys", "synth_pad", "strings"]),
        expert=dict(slides=(1, 4), bass=(1.5, 3.4)), chords_how=("held", "stabs", "broken"), tone="soft",
        sources=["https://orphiq.com/resources/drill-chords", "https://beatstorapon.com/blog/how-to-make-a-drill-beat-bpm-808s-drums/", "https://ampedstudio.com/what-is-drill-music/"]),
    "drift phonk": dict(
        parent="phonk", words=r"drift(?:\s*phonk)?",
        say="Drift phonk: a hard kick on every beat, claps on 2 and 4, a pitched cowbell riff and a clipped 808 that never let go",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28), (0, 4, 8, 12, 16, 20, 24, 28, 30), (0, 4, 8, 12, 14, 16, 20, 24, 28), (0, 4, 8, 11, 16, 20, 24, 27)], ways={"offs": 4, "eighths": 2, "sixteenths": 1},
        dna=dict(bpm=(140, 160), snare={"bar1": [12, 36], "bar2": [12, 36]}, checks=["style_snares", "cowbell_lead"],
                 bass={"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, -5], "verse_short": 0.6, "distort": True}),
        expert=dict(kicks=(2.6, 4.6), hats=(3, 9), bass=(1.6, 4.6)), chords_how=("held", "pulse"), tone="soft", low=.66, kick_len=.17,
        sources=["https://melodics.com/blog/producers-guide-to-phonk-music", "https://www.melodigging.com/genre/drift-phonk", "https://beatstorapon.com/blog/how-to-make-a-phonk-beat/"]),
    "brazilian phonk": dict(
        parent="phonk", words=r"brazil(?:ian)?\s*(?:phonk|funk)|automotivo|phonk brasil\w*|funk brasil\w*|mandel[aã]o",
        say="Brazilian phonk: the funk beat sets the pace - kicks on 1 and 3 with one just after and a pickup, claps on 2 and 4, a blown-out bass and a high synth stab",
        kick=[(0, 8, 11, 14, 16, 24, 27, 30), (0, 8, 11, 16, 24, 27, 30), (0, 8, 11, 14, 16, 24, 27), (0, 8, 10, 14, 16, 24, 26, 30)], ways={"eighths": 4, "sixteenths": 1.5, "gallop": 1},
        dna=dict(bpm=(130, 150), snare={"bar1": [12, 36], "bar2": [12, 36]}, hat_rolls=None, lead_force=None, lead_sig=None, motif_notes={"hook": (3, 6), "verse": (2, 3)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 0, "slide_to": [12], "verse_short": 0.7, "distort": True},
                 lead_pref=["square_lead", "synth_lead", "cowbell808", "dist_lead", "pluck"], chords_pref=["synth_pad", "dark_keys", "choir"], checks=["style_snares", "kick_808"]),
        expert=dict(kicks=(2.6, 4.2), lead=(2, 6), bass=(1.8, 4.2)), chords_how=("stabs", "stabs", "held"), tone="open", low=.66, kick_len=.18,
        sources=["https://musicproductionwiki.com/articles/how-to-make-brazilian-funk", "https://splice.com/blog/brazilian-funk-vs-phonk/", "https://orphiq.com/resources/what-is-phonk-music"]),
    "pluggnb": dict(
        parent="plugg", words=r"plugg?\s*-?\s*n\s*-?\s*b|plugg?\s*(?:and|&)\s*b",
        say="PluggnB: plugg's drums and 808 under smooth, jazzy R&B chords on a glassy electric piano",
        kick=None, ways={"quarters": 3, "offs": 3, "eighths": 1.5},
        dna=dict(bpm=(130, 150), chord_ext=9, motif_notes={"hook": (3, 6), "verse": (2, 4)},
                 lead_pref=["epiano_bell", "bell", "pluck", "synth_lead"], chords_pref=["epiano", "epiano_soft", "fm_piano", "epiano_trem"], double_pref=["synth_pad", "analog_pad", "strings"]),
        expert=dict(ext=(4, 5.5), hats=(2, 6)), chords_how=("held", "held", "broken"), tone="soft",
        sources=["https://splice.com/blog/what-is-pluggnb/", "https://www.native-instruments.com/blogs/blog/pluggnb-music", "https://en.wikipedia.org/wiki/Plugg"]),
    "dark plugg": dict(
        parent="plugg", words=r"(?:dark|evil|dmv)\s*plugg?",
        say="Dark plugg: plugg's bounce turned ominous - a low minor figure, hard 808s, few drums and a lot of empty space",
        kick=None, ways={"quarters": 2, "offs": 3, "eighths": 1},
        dna=dict(bpm=(132, 150), chord_ext=0, motif_notes={"hook": (3, 5), "verse": (2, 3)},
                 lead_pref=["bell", "dark_keys", "square_lead", "music_box", "celesta"], chords_pref=["dark_keys", "synth_pad", "analog_pad", "choir"], double_pref=["strings", "choir", "analog_pad"]),
        expert=dict(ext=(3, 4), hats=(2, 5.5)), chords_how=("held", "broken"), tone="dark",
        sources=["https://en.wikipedia.org/wiki/Plugg", "https://www.reasonstudios.com/news/post/how-to-make-plugg-beats"]),
    "jazz rap": dict(
        parent="boom bap", words=r"jazz(?:y)?\s*(?:rap|hip\s*-?hop|boom\s*bap)",
        say="Jazz rap: swung boom bap drums under an upright bass, Rhodes or piano with 7ths and 9ths, and short horn or vibraphone lines",
        kick=None, ways={"eighths": 4, "lope": 2, "quarters": 1}, bass=("upright_bass",),
        dna=dict(bpm=(80, 95), swing=0.2, chord_ext=9, lead_pref=["tenor_sax", "trumpet_muted", "vibraphone", "alto_sax", "guitar_hollow", "epiano"], chords_pref=["epiano", "piano", "wurli", "guitar_hollow"],
                 double_pref=["horn", "strings", "vibraphone"]),
        expert=dict(ext=(3.8, 5.4)), chords_how=("held", "broken", "stabs"), tone="warm",
        sources=["https://www.melodigging.com/genre/jazz-boom-bap", "https://blog.native-instruments.com/how-to-make-a-jazz-rap-beat/"]),
    "90s g-funk": dict(                                                       # version 72: g-funk as the studio made it before; plain g-funk has the clean sound of today (OLD below)
        parent="g-funk", words=r"(?:90'?s|nineties|old\s*-?\s*school|old|classic|vintage|original)\s*g\s*-?\s*funk|g\s*-?\s*funk\s*(?:90'?s|old\s*-?\s*school)",
        say="90s g-funk: the same whistle, rubbery bass and band, with fuller keys and the warmer, thicker sound of the records of the nineties",
        kick=None, ways=None, dna={}, expert=dict(),
        sources=["https://en.wikipedia.org/wiki/G-funk"]),
    "jazzhop": dict(
        parent="lo-fi", words=r"jazz\s*-?\s*hop|jazzy?\s*lo\s*-?\s*fi|lo\s*-?\s*fi\s*jazz",
        say="Jazzhop: loose drums that don't sound programmed, an upright bass, jazz piano or Rhodes, and small sax, trumpet or guitar answers",
        kick=None, ways={"eighths": 3, "lope": 3, "quarters": 1}, bass=("upright_bass",),
        dna=dict(bpm=(74, 92), swing=0.24, lead_pref=["tenor_sax", "trumpet_muted", "guitar_hollow", "vibraphone", "piano"], chords_pref=["epiano", "piano", "wurli", "epiano_trem"],
                 double_pref=["strings", "analog_pad", "vibraphone"]),
        expert=dict(), chords_how=("held", "broken"), tone="warm",
        sources=["https://splice.com/blog/jazz-hop-history-ingredients-techniques", "https://www.melodigging.com/genre/jazz-beats"]),
    "new orleans bounce": dict(
        parent="hip hop", words=r"new\s*orleans(?:\s*bounce)?|nola(?:\s*bounce)?|bounce\s*(?:music|beat|rap)|twerk",
        say="New Orleans bounce: a busy dancing kick, snappy claps around the beat, short bass notes and brass or synth stabs instead of a long melody",
        kick=[(0, 3, 6, 10, 16, 19, 26), (0, 6, 7, 10, 16, 22, 26), (0, 3, 10, 14, 16, 19, 22, 26), (0, 6, 10, 11, 16, 22, 27)], ways={"eighths": 3, "sixteenths": 2, "offs": 1},
        snares=[([12, 21, 36], [12, 27, 36]), ([12, 36, 42], [12, 27, 36]), ([12, 30, 36], [12, 21, 36, 42])],
        dna=dict(bpm=(92, 105), snare={"bar1": [12, 21, 36], "bar2": [12, 27, 36]}, swing=0.0, chord_ext=0, motif_notes={"hook": (3, 6), "verse": (2, 3)},
                 bass={"mode": "808_kick", "slides_per_8_bars": 0, "slide_to": [12], "verse_short": 0.55},
                 lead_pref=["brass_stac", "synth_lead", "trumpet", "square_lead", "bell"], chords_pref=["synth_pad", "piano", "brass_stac", "organ"], checks=["style_snares"]),
        expert=dict(kicks=(2.6, 4.4), hats=(3, 10), bass=(1.8, 4.4), lead=(2, 6)), chords_how=("stabs", "stabs", "pulse"), tone="open", bass808=True, low=.62, kick_len=.2,
        sources=["https://www.melodigging.com/genre/bounce", "https://en.wikipedia.org/wiki/Bounce_music"]),
    "neo soul": dict(
        parent="r&b", words=r"neo\s*-?\s*soul",
        say="Neo soul: a laid-back groove that sounds played, snare on 2 and 4, a melodic electric bass, Rhodes with 9ths and a clean guitar",
        kick=None, ways={"eighths": 4, "lope": 1.5}, bass=("bass_guitar",),
        dna=dict(bpm=(76, 95), swing=0.16, bass={"mode": "groove"}, lead_pref=["guitar_hollow", "epiano", "wurli", "tenor_sax"], chords_pref=["epiano", "wurli", "epiano_trem", "guitar_hollow"],
                 double_pref=["strings", "organ_soft", "guitar_hollow"]),
        expert=dict(hats=(4, 8), bass=(1.6, 4.5)), chords_how=("held", "broken"), tone="warm",
        sources=["https://www.ujam.com/tutorials/how-to-make-neo-soul-drums/", "https://www.ujam.com/tutorials/the-ultimate-guide-to-neo-soul/", "https://www.reasonstudios.com/news/post/how-to-create-a-neo-soul-beat-in-reason-10"]),
    "trap soul": dict(
        parent="r&b", words=r"trap\s*-?\s*soul|trap\s*r\s*&\s*b|trap\s*rnb",
        say="Trap soul: slow moody R&B over trap drums - quick soft hats with small rolls, a deep 808, filtered keys and pads",
        kick=None, ways={"sixteenths": 3, "gallop": 2, "eighths": 1}, bass808=True,
        dna=dict(bpm=(65, 75), swing=0.0, hat_rolls="phrase_end", bass={"mode": "808_kick", "slides_per_8_bars": 1, "slide_to": [12, 7], "verse_short": 1.0},
                 lead_pref=["epiano", "piano", "guitar_hollow", "pluck", "bell"], chords_pref=["epiano", "synth_pad", "fm_piano", "analog_pad"], double_pref=["synth_pad", "strings", "analog_pad"]),
        expert=dict(hats=(6, 14)), chords_how=("held",), tone="soft",
        sources=["https://output.com/blog/rnb-type-beat"]),
    "new jack swing": dict(
        parent="r&b", words=r"new\s*jack(?:\s*swing)?|swingbeat|teddy riley",
        say="New jack swing: hip hop drums on a triplet swing with a cracking snare on 2 and 4, synth bass, digital piano, organ and string hits",
        kick=[(0, 6, 7, 10, 16, 23, 26), (0, 7, 10, 15, 16, 22, 26), (0, 3, 10, 15, 16, 23, 26, 31), (0, 6, 10, 15, 16, 19, 26)], ways={"sixteenths": 4, "gallop": 2, "lope": 1}, bass=("fm_bass", "moog_bass"),
        dna=dict(bpm=(98, 112), swing=0.32, chord_ext=7, bass={"mode": "groove", "funky": True}, motif_notes={"hook": (4, 7), "verse": (2, 4)}, checks=["backbeat_2_4", "swing"],
                 lead_pref=["synth_lead", "fm_piano", "organ", "epiano_bell"], chords_pref=["fm_piano", "organ", "epiano", "synth_pad"], double_pref=["strings", "synth_pad", "brass_stac"]),
        expert=dict(hats=(6, 14), kicks=(2.2, 4.2), lead=(3, 7), bass=(2, 5), space=(.05, .6), ext=(3.4, 5)), chords_how=("stabs", "stabs", "held"), tone="open",
        sources=["https://www.sweetwater.com/insync/?p=232776", "https://www.kvraudio.com/forum/viewtopic.php?p=5201960"]),
    "synth-pop": dict(
        parent="pop", words=r"synth\s*-?\s*(?:pop|wave)|electro\s*-?\s*pop|80s\s*pop",
        say="Synth-pop: a kick on every beat, a big snare on 2 and 4, a pulsing synth bass, arpeggios and wide warm synths",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28), (0, 4, 8, 12, 16, 20, 24, 28, 30), (0, 8, 16, 24), (0, 8, 14, 16, 24, 30)], ways={"eighths": 3, "sixteenths": 2, "offs": 2}, bass=("moog_bass", "fm_bass"),
        dna=dict(bpm=(100, 122), not_inst=["flute", "pan_flute", "ocarina", "clarinet", "alto_sax", "tenor_sax", "harp", "celesta", "music_box", "xylo", "horn"], lead_pref=["synth_lead", "square_lead", "pluck", "bell"], chords_pref=["synth_pad", "analog_pad", "supersaw_pad", "epiano"], double_pref=["synth_pad", "strings", "analog_pad"],
                 arp_pref=["pluck", "square_lead", "synth_lead"]),
        expert=dict(hats=(4, 13), kicks=(1.8, 4.6), verse=(1, 2)), dens=("medium", "full"), chords_how=("held", "pulse", "pulse"), tone="open", low=.55, kick_len=.2,
        sources=["https://orphiq.com/resources/types-of-pop-music", "https://beatkey.pages.dev/how-to-make-synthwave-music"]),
    "dance pop": dict(
        parent="pop", words=r"dance\s*-?\s*pop|club\s*pop",
        say="Dance pop: a club kick on every beat, claps on 2 and 4, hats between the kicks, synth chords and a plucked hook",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28), (0, 4, 8, 12, 16, 20, 24, 28, 30), (0, 4, 8, 12, 14, 16, 20, 24, 28)], ways={"offs": 4, "eighths": 2, "sixteenths": 1},
        dna=dict(bpm=(115, 130), not_inst=["flute", "pan_flute", "ocarina", "clarinet", "alto_sax", "tenor_sax", "harp", "celesta", "music_box", "xylo", "horn"], lead_pref=["pluck", "synth_lead", "piano", "bell"], chords_pref=["synth_pad", "piano", "supersaw_pad", "pluck"], double_pref=["synth_pad", "strings", "supersaw_pad"], open_hat=True),
        expert=dict(hats=(3, 11), kicks=(2.6, 4.6), verse=(1, 2)), dens=("medium", "full"), chords_how=("pulse", "stabs", "pulse"), tone="open", low=.55, kick_len=.18,
        sources=["https://orphiq.com/resources/types-of-pop-music", "https://beatkey.pages.dev/how-to-make-pop-music", "https://musicradar.com/tutorials/music-production-tutorials/how-to-write-a-dance-pop-hit"]),
    # 25 Dec: house, four of its families; what they share (feet, open hats, swing, bass) is in house.py
    # sixteenths = how far they lean back; basslines = (16th, steps over the root, length in 16ths, strength); hands = (16th of two bars, strength): all in reach of details.py
    "house": dict(
        parent="pop", words=r"(?:(?:classic|piano|chicago|french|disco|soulful|vocal|garage|jackin'?|90s|acid|future|progressive|tropical|electro)\s+)?house(?:\s+music)?",
        say="House: a kick on every beat, claps on 2 and 4, the open hat between the kicks, piano and organ stabs, a bass that bounces around the kick",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28)], ways={"sixteenths": 3, "gallop": 2, "eighths": 1}, bass=("moog_bass", "fm_bass", "bass_guitar"), stab=((0, 3, 6, 10), (2, 6, 10, 14), (0, 3, 6, 11, 14), (2, 5, 8, 11), (0, 6, 9, 14), (3, 6, 11, 14)),
        dna=dict(bpm=(118, 128), chord_ext=7, not_inst=["ocarina", "pan_flute", "clarinet", "alto_sax", "harp", "celesta", "music_box", "xylo", "horn", "harpsichord", "flute", "tenor_sax"], lead_pref=["organ", "piano", "synth_lead", "pluck"], chords_pref=["fm_piano", "piano", "organ"],
                 double_pref=["strings", "synth_pad", "organ_soft"], checks=[]),
        expert=dict(hats=(3, 12), kicks=(3.4, 5), bass=(3, 7), verse=(1, 3), ext=(3, 5), lead=(1, 4), hook=(3, 6), rest=(.05, 1)), dens=("medium", "full"), chords_how=("stabs", "stabs", "stabs", "pulse"), tone="open", low=.55, kick_len=.2,
        sixteenths=(0.16, 0.3), open_at=(2, 6, 10, 14), open_level=0.62, push=.6, hand_sounds=('conga', 'bongos', 'tambourine'),
        basslines=(((2, 0, 1.6, 0.9), (6, 0, 1.6, 0.85), (10, 0, 1.6, 0.9), (14, 12, 1.2, 0.8)),
                   ((2, 0, 1.2, 0.9), (3, 12, 0.8, 0.65), (6, 0, 1.6, 0.9), (10, 0, 1.2, 0.85), (13, 7, 0.8, 0.7), (14, 12, 1.2, 0.8)),
                   ((0, 0, 1.4, 0.85), (3, 0, 1.2, 0.8), (6, 12, 1.2, 0.8), (10, 0, 1.6, 0.9), (14, 7, 1.2, 0.75)),
                   ((2, 0, 1.4, 0.9), (6, 12, 1.0, 0.75), (7, 0, 0.9, 0.8), (11, 0, 1.0, 0.8), (14, 0, 1.4, 0.85)),
                   ((2, 0, 3.0, 0.9), (6, 0, 1.4, 0.8), (9, 7, 0.9, 0.7), (10, 12, 1.4, 0.8), (14, 0, 1.4, 0.8))),
        hands=(((3, 0.4), (6, 0.35), (14, 0.45), (19, 0.4), (22, 0.35), (29, 0.45)), ()),
        sources=["https://www.musicradar.com/news/beat-building-how-to-make-classic-house", "https://www.attackmagazine.com/technique/beat-dissected/90s-house/", "https://blog.native-instruments.com/90s-house-music/"]),
    "deep house": dict(
        parent="pop", words=r"(?:deep|melodic|organic|jazz|lo-?fi)\s+house",
        say="Deep house: warm and unhurried - jazzy electric piano chords, soft pads, a round bass that leaves holes, over a soft kick on every beat",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28)], ways={"eighths": 2, "sixteenths": 2, "lope": 1}, bass=("moog_bass", "bass_guitar", "fm_bass"), stab=((2, 9), (3, 10), (2, 5, 11), (0, 6, 11), (2, 14), (0, 3, 10)),
        dna=dict(bpm=(118, 124), chord_ext=9, not_inst=["ocarina", "pan_flute", "clarinet", "alto_sax", "harp", "celesta", "music_box", "xylo", "horn", "harpsichord"], lead_pref=["epiano", "organ", "pluck", "tenor_sax"], chords_pref=["epiano", "epiano_soft", "analog_pad", "organ_soft"],
                 double_pref=["analog_pad", "strings", "synth_pad"], checks=[]),
        expert=dict(hats=(2, 11), kicks=(3.4, 5), bass=(2.4, 5), verse=(1, 3), ext=(3.4, 5), lead=(.8, 3.5), hook=(3, 5), rest=(.05, 1)), dens=("sparse", "medium"), chords_how=("stabs", "held", "stabs"), tone="warm", low=.58, kick_len=.22,
        sixteenths=(0.12, 0.28), open_at=(2, 6, 10, 14), open_level=0.5, push=.6, hand_sounds=('conga', 'shaker'),
        basslines=(((0, 0, 2.6, 0.85), (3, 0, 1.6, 0.75), (10, 0, 2.4, 0.85), (14, 7, 1.4, 0.7)),
                   ((2, 0, 3.0, 0.85), (6, 7, 1.4, 0.7), (11, 0, 2.6, 0.8)),
                   ((0, 0, 1.6, 0.85), (6, 0, 2.4, 0.8), (9, 12, 1.0, 0.65), (14, 0, 1.6, 0.75)),
                   ((3, 0, 2.6, 0.85), (7, 0, 1.4, 0.7), (10, 7, 1.6, 0.75), (14, 12, 1.2, 0.65))),
        hands=((), ((7, 0.35), (14, 0.3), (23, 0.35))),
        sources=["https://www.attackmagazine.com/technique/beat-dissected/dusted-deep-house/", "https://www.edmprod.com/what-is-deep-house/", "https://violetrecording.com/house-music-subgenres/"]),
    "tech house": dict(
        parent="pop", words=r"(?:tech|bass|minimal)\s*-?\s*house",
        say="Tech house: a short rolling bass is the tune, tight drums and hand percussion, hardly any chords",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28)], ways={"sixteenths": 3, "gallop": 2, "offs": 1}, bass=("fm_bass", "moog_bass", "reese"), stab=((6, 14), (3, 11), (6,), (2, 10), (11, 14)),
        dna=dict(bpm=(123, 130), chord_ext=0, not_inst=["ocarina", "pan_flute", "clarinet", "alto_sax", "harp", "celesta", "music_box", "xylo", "horn", "harpsichord", "flute", "tenor_sax", "strings_pizz"], lead_pref=["pluck", "synth_lead", "square_lead"], chords_pref=["analog_pad", "synth_pad", "dark_keys"],
                 double_pref=["synth_pad", "analog_pad"], motif_notes={"hook": (3, 5), "verse": (2, 3)}, checks=[]),
        expert=dict(hats=(3, 12), kicks=(3.4, 5), bass=(4, 8.4), verse=(1, 2), lead=(.6, 3), hook=(2, 5), low=(2, 8), rest=(.05, 1)), dens=("sparse", "medium"), chords_how=("stabs", "held"), tone="dark", low=.62, kick_len=.18,
        sixteenths=(0.06, 0.16), open_at=(2, 6, 10, 14), open_level=0.58, push=.6, hand_sounds=('bongos', 'conga'),
        basslines=(((2, 0, 0.8, 0.9), (3, 0, 0.8, 0.7), (6, 0, 0.8, 0.9), (7, 12, 0.7, 0.7), (10, 0, 0.8, 0.9), (11, 0, 0.8, 0.7), (14, 0, 0.8, 0.9), (15, 12, 0.7, 0.65)),
                   ((2, 0, 0.9, 0.9), (5, 0, 0.8, 0.75), (6, 12, 0.7, 0.75), (10, 0, 0.9, 0.9), (13, 0, 0.8, 0.75), (14, 7, 0.7, 0.7)),
                   ((1, 0, 0.8, 0.75), (2, 0, 0.8, 0.9), (6, 0, 0.8, 0.85), (9, 0, 0.8, 0.75), (10, 12, 0.7, 0.8), (14, 0, 0.8, 0.9)),
                   ((2, 0, 0.8, 0.9), (3, 12, 0.7, 0.7), (7, 0, 0.8, 0.8), (10, 0, 0.8, 0.9), (11, 0, 0.8, 0.7), (15, 0, 0.8, 0.8))),
        hands=(((3, 0.5), (11, 0.5), (14, 0.4), (19, 0.5), (27, 0.5), (30, 0.45)), ((6, 0.45), (7, 0.35), (22, 0.45), (29, 0.5))),
        sources=["https://violetrecording.com/types-of-house-music/", "https://www.haolingsheng.com/music-production/house-music-subgenres-guide.html", "https://violetrecording.com/house-music-subgenres/"]),
    "afro house": dict(
        parent="pop", words=r"afro\s*-?\s*(?:house|tech)|tribal\s+house",
        say="Afro house: congas and shakers in threes over a kick on every beat, a long rolling bass, deep pads and a small wooden melody",
        kick=[(0, 4, 8, 12, 16, 20, 24, 28)], ways={"sixteenths": 4, "eighths": 1}, bass=("moog_bass", "fm_bass", "bass_guitar"), stab=((0, 6, 11), (3, 11), (0, 11), (3, 6, 14)),
        dna=dict(bpm=(118, 124), chord_ext=7, not_inst=["ocarina", "clarinet", "alto_sax", "harp", "celesta", "music_box", "horn", "harpsichord", "supersaw_lead"], lead_pref=["kalimba", "marimba", "pluck", "flute"], chords_pref=["analog_pad", "epiano", "synth_pad"],
                 double_pref=["analog_pad", "choir", "strings"], checks=[]),
        expert=dict(hats=(3, 14), kicks=(3.4, 5), bass=(2.6, 6), verse=(1, 3), lead=(.8, 4.5), hook=(3, 6), rest=(.05, 1)), dens=("medium", "full"), chords_how=("held", "stabs", "held"), tone="warm", low=.58, kick_len=.2,
        sixteenths=(0.04, 0.12), open_at=(2, 6, 10, 14), open_level=0.46, push=.6, hand_sounds=('conga', 'bongos'),
        basslines=(((0, 0, 2.6, 0.85), (3, 0, 2.6, 0.8), (6, 7, 2.0, 0.75), (11, 0, 2.4, 0.8), (14, 0, 1.6, 0.75)),
                   ((2, 0, 3.6, 0.85), (6, 0, 1.6, 0.75), (9, 0, 2.6, 0.8), (14, 7, 1.6, 0.7)),
                   ((0, 0, 1.6, 0.85), (6, 0, 3.6, 0.8), (12, 12, 1.4, 0.65), (14, 0, 1.6, 0.75))),
        hands=(((3, 0.7), (6, 0.55), (11, 0.7), (14, 0.5), (19, 0.7), (22, 0.55), (26, 0.45), (27, 0.7), (30, 0.5)), ((0, 0.4), (3, 0.7), (6, 0.7), (10, 0.5), (16, 0.4), (19, 0.7), (22, 0.7), (28, 0.5), (30, 0.6)), ((2, 0.45), (5, 0.6), (8, 0.45), (11, 0.7), (14, 0.6), (18, 0.45), (21, 0.6), (24, 0.45), (27, 0.7))),
        sources=["https://blog.native-instruments.com/afro-house-production-101/", "https://orphiq.com/resources/what-is-afro-house", "https://violetrecording.com/types-of-house-music/"]),
}
# no style of their own yet: said, not hidden -> (its closest genre, what it's called)
NEAREST = {r"griselda": ("boom bap", "Griselda"), r"grime": ("drill", "grime"), r"baton rouge": ("trap", "Baton Rouge"), r"florida": ("trap", "Florida"), r"\bglo\b|glo-?fi": ("trap", "glo"),
           r"dmv|crank": ("trap", "DMV crank"), r"sigilkore": ("rage", "sigilkore"), r"super\s*trap": ("trap", "supertrap"),
           r"dallas": ("trap", "Dallas"), r"neptunes": ("pop", "Neptunes"), r"50 cent|2000s": ("hip hop", "2000s hip hop"), r"new jazz": ("plugg", "new jazz"),
           r"latin trap": ("trap", "Latin trap"), r"cloud rap": ("plugg", "cloud rap"), r"philly": ("drill", "Philly drill"), r"sexy drill": ("drill", "sexy drill")}


OLD = {"90s g-funk": "g-funk"}                                                # an earlier sound of a genre: it is written and mixed as the genre itself, the way it was


def shown(S) -> str:
    """The style a beat is filed and shown under ("" = its genre)."""
    return (getattr(S, "replay", None) or {}).get("era") or (getattr(S, "design", None) or {}).get("style") or ""


def find(text) -> str:
    """The style a request names ('' = none). The longest names are tried first, links and 'like <song>' are left alone."""
    t = re.sub(r"https?://\S+", " ", str(text or "").lower())
    for n in sorted(STYLES, key=lambda k: (-len(k), k)):
        if re.search(rf"(?<![\w-])(?:{STYLES[n]['words']})(?![\w-])", t):
            return n
    return ""


def nearest(text):
    t = re.sub(r"https?://\S+", " ", str(text or "").lower())
    for rx, v in NEAREST.items():
        if re.search(rf"(?<![\w-])(?:{rx})(?![\w-])", t):
            return v
    return None


def tops() -> dict:
    """{style: its genre} for a style others are named after (deep house, tech house -> house): a genre of its own wherever somebody chooses."""
    return {n: s["parent"] for n, s in STYLES.items() if any(x.endswith(" " + n) for x in STYLES)}


def top(style) -> str:
    """"house" for house, deep, tech and afro house; "" for a style that simply lives in its genre."""
    return next((n for n in tops() if style == n or str(style or "").endswith(" " + n)), "")


def dna(genre, style) -> dict:
    """The parent's DNA with the style on top (the parent's own when the style isn't of this genre)."""
    import genre_dna as GD
    st = STYLES.get(style or "")
    if not st or st["parent"] != genre:
        return GD.dna(genre)
    d = {**GD.dna(genre), **st["dna"]}
    d["not_inst"] = [x for x in d.get("not_inst") or [] if x not in (st["dna"].get("lead_pref") or []) + (st["dna"].get("chords_pref") or [])]
    d["summary"], d["style"], d["sources"] = st["say"], style, st["sources"]
    d["traits"] = [st["say"]]
    import tuning
    return tuning.off_the_never_list(tuning.over("dna", style, d), style, genre)


def at(style, genre="") -> dict:
    """A style as this version of the studio knows it (tuning.py). With a genre: what was set for the genre itself lies under it, so a genre can have its own
    kick lines, hats, snares ... too (24 Dec); a style's own always win."""
    import tuning
    own = STYLES.get(style or "") or {}
    if genre:
        own = {**tuning.over("style", genre, {}), **own}
    return tuning.over("style", style, own) if style else own


def expert(style) -> dict:
    """The team's ranges for a style (on top of its genre's)."""
    import tuning
    return tuning.over("team", style, (STYLES.get(style or "") or {}).get("expert") or {})


def _unlike(first, lines, seed, last):
    """Version 41: a style's line steps aside when the last beats had it, or one close to it. The dice knew nothing of them: two beats in three played a line
    again that was used within the last eight (measured on seven styles)."""
    import random
    import tuning
    old = [set(((x or {}).get("groove") or {}).get("kick") or ()) for x in list(last or ())[:8]]
    if tuning.now() < 41 or not any(old):
        return first
    far = {tuple(k): max(len(set(k) & o) / max(1, len(set(k) | o)) * .93 ** j for j, o in enumerate(old) if o) for k in lines}
    far = {k: v for k, v in far.items() if set(k) not in old} or far          # (the very same line only when there is no other)
    best = min(far.values())
    can = [k for k in far if far[k] <= best + .08]                            # (the ones about as far away take turns)
    return first if first in can else random.Random(f"{seed or 1}:unlike").choice(can)


def groove(G, style, seed, simpler=None, st=None, last=()):
    """The style's own kick line and hat movement in this beat's groove (grooves.py wrote the rest). last: the design of the last beats, newest first."""
    import random
    import grooves as GV
    st = at(style) if st is None else st
    if not st:
        return G
    r = random.Random(f"{seed or 1}:style")
    if st.get("kick"):
        G["kick"] = _unlike(tuple(r.choice(st["kick"])), st["kick"], seed, last)
        fixed = style.startswith("jersey")
        # Jersey: the verse keeps the five kicks in its first bar and answers with a thinner second one - room for a voice,
        # and the hook steps up when the whole line lands (23 Dec: its verses measured as loud as its hooks)
        G["kick_verse"] = tuple(x for x in G["kick"] if x not in (20, 27)) if fixed else simpler(r, G["kick"]) if simpler else G["kick"]
        if fixed and G.get("fill") in ("kicks", "hole"):
            G["fill"] = "none"
    if st.get("stab"):                                                        # (house: the chords are half of the rhythm)
        G["stab"] = r.choice(st["stab"])
    if st.get("ways"):
        G["way"] = r.choices(list(st["ways"]), list(st["ways"].values()))[0]
        h = list(GV.WAYS[G["way"]])
        if len(h) >= 6 and r.random() < .6:
            h.remove(r.choice([x for x in h if x % 24]))
        G["hats"] = tuple(h)
        if "dna" in st and not st["dna"].get("hat_rolls"):
            G["rolls"] = []
    return G


def low(style, genre="") -> float:
    """How much of the sound may sit under 120 Hz when the style has its own answer (0 = the genre's references decide). Five kicks in a bar are low end
    themselves: aimed at trap's 74%, Jersey club ended at 76-85% and one beat drowned (23 Dec)."""
    return float(at(style, genre).get("low") or 0)
