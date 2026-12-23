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
        parent="drill", words=r"chicago(?:\s*drill)?|chi(?:raq|town)(?:\s*drill)?|chief keef|young chop",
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
}
# no style of their own yet: said, not hidden -> (its closest genre, what it's called)
NEAREST = {r"griselda": ("boom bap", "Griselda"), r"grime": ("drill", "grime"), r"baton rouge": ("trap", "Baton Rouge"), r"florida": ("trap", "Florida"), r"\bglo\b|glo-?fi": ("trap", "glo"),
           r"dmv|crank": ("trap", "DMV crank"), r"sigilkore": ("rage", "sigilkore"), r"super\s*trap": ("trap", "supertrap"),
           r"dallas": ("trap", "Dallas"), r"neptunes": ("pop", "Neptunes"), r"50 cent|2000s": ("hip hop", "2000s hip hop"), r"new jazz": ("plugg", "new jazz"),
           r"latin trap": ("trap", "Latin trap"), r"cloud rap": ("plugg", "cloud rap"), r"philly": ("drill", "Philly drill"), r"sexy drill": ("drill", "sexy drill")}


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
    return d


def groove(G, style, seed, simpler=None):
    """The style's own kick line and hat movement in this beat's groove (grooves.py wrote the rest)."""
    import random
    import grooves as GV
    st = STYLES.get(style or "")
    if not st:
        return G
    r = random.Random(f"{seed or 1}:style")
    if st.get("kick"):
        G["kick"] = tuple(r.choice(st["kick"]))
        fixed = style.startswith("jersey")
        # Jersey: the verse keeps the five kicks in its first bar and answers with a thinner second one - room for a voice,
        # and the hook steps up when the whole line lands (23 Dec: its verses measured as loud as its hooks)
        G["kick_verse"] = tuple(x for x in G["kick"] if x not in (20, 27)) if fixed else simpler(r, G["kick"]) if simpler else G["kick"]
        if fixed and G.get("fill") in ("kicks", "hole"):
            G["fill"] = "none"
    if st.get("ways"):
        G["way"] = r.choices(list(st["ways"]), list(st["ways"].values()))[0]
        h = list(GV.WAYS[G["way"]])
        if len(h) >= 6 and r.random() < .6:
            h.remove(r.choice([x for x in h if x % 24]))
        G["hats"] = tuple(h)
        if not st["dna"].get("hat_rolls"):
            G["rolls"] = []
    return G


def low(style) -> float:
    """How much of the sound may sit under 120 Hz when the style has its own answer (0 = the genre's references decide). Five kicks in a bar are low end
    themselves: aimed at trap's 74%, Jersey club ended at 76-85% and one beat drowned (23 Dec)."""
    return float((STYLES.get(style or "") or {}).get("low") or 0)
