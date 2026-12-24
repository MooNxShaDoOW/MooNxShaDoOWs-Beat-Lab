# MooNxShaDoOW's Beat Lab

[![Download](https://img.shields.io/github/v/release/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab?label=download&color=8b5cf6)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Downloads](https://img.shields.io/github/downloads/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/total?color=22d3ee)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Tests](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml/badge.svg)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

A local AI-assisted music studio for Windows: it **composes and plays** beats with real recorded instruments and its own synths
(plus experimental remixes and instrument swaps) - then a team of AI ears reviews every beat against real reference songs.

![MooNxShaDoOW's Beat Lab - Create](studio/docs/screenshots/create.png)

- 11 genres: drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop - and 24 styles inside them (UK drill, Detroit, Jersey club, drift
  phonk, neo soul, new jack swing...)
- New beats and beats in the style of a song - plus, marked **experimental**, remixes in a new genre (the song's vocals
  stay) and instrument swaps: they work, but they aren't at the level of the new beats yet
- **Beat like a song -> Follow it closely**: the new beat plays the linked song's chords and follows its layout (where
  the verses and hooks fall) - the melody is always the studio's own, never copied
- **The Mixer** for experts: your own instruments per genre (never / less / more / always), volumes, song rules
  (0-4 hooks, verse and song length, tempo, key, intro / outro / bridge) - and any beat re-played your way: louder or
  quieter parts, other instruments, a new melody for one part (saved as a new beat, the original stays)
- **Sound & feel** per genre (scale, chords, swing, 808 slides and drive, tone, space, width, vinyl, drum variety...),
  **Extras** you switch per genre (vocal chops, DJ scratches, cowbell ticks, groove percussion - Off / Less / Normal /
  More, each with an example to hear) - and **saved Mixer settings** you can share: save them under a name, send the
  file to a friend, he imports it
- **Your song rules always win**: hooks, verse length, song length, intro / outro / bridge, tempo and key are kept
  exactly - 3 hooks in 2:30 get shorter hooks instead of a longer song, and the report says when something had to give
- **Drums that never sound the same twice**: every beat gets drums made for it alone, and no two hits are
  exactly alike (Drum variety: Same / Normal / Wide)
- **84 instruments**, all free to use: made in code by the studio or free CC0 recordings - keys, bells and mallets,
  strings, guitars and plucks, brass and winds, synths, choir and world instruments. Pick them by family and feel, and
  hover to hear each one play a short phrase in your genre's tempo and scale
- **My sounds**: a Sound editor (tone, attack, length, octave, width, drive, room, vibrato, level - save it as your own
  sound), **your own drums and 808s** (start from any kit's kick, snare, clap, hats or rim: pitch, pitch drop, tone,
  body, presence, snap, attack, length, drive, room, low / high cut, hit variation, or layer it with a second kit) and
  **import your own instruments** (one note or a folder of notes, checked for pitch, clipping and noise).
  They stay on your PC; you're responsible for the sounds you import. Use them in any genre - the review tells you if
  they pull a beat away from its genre, and never marks you down for your choice
- Everything by clicking - the only thing you ever paste is a song link (YouTube, or Spotify / Apple Music / Deezer / SoundCloud when YouTube is blocking downloads) - and a built-in **Guide** page: how the studio
  works, how every review is calculated, tips and tricks
- 15 languages, its own app window, everything runs on your PC

## What's new in v1.5 (December 24)

The biggest change to the sound so far.

- **Every beat has drums of its own.** Hats, shakers, open hat, rim, kick, snare, clap, crash, hand percussion and even the vinyl noise are made for that one
  beat - from real recorded strokes or built from nothing. The studio tries many ideas and keeps the ones that sound least like your last 40 beats, and the
  hats come in at a different place each time.
- **Tighter kicks and 808s.** The master handed the deep part of every kick on 16 ms late and left two holes in the sound (120 Hz and 5 kHz). Fixed: the
  deep part and the hit land together.
- **Each beat aims at one real song's balance** instead of the genre's average, one instrument at a time: less mud, a steadier low end, more room for a voice.
- **Beats that tell a story**: a sound only the hooks have, verses that fill up, another way into every hook, a played ending, and a natural length around
  3:30 instead of a cut to the second (your own song length is still kept exactly).
- **24 styles inside the genres**, each with its own tempo, drum patterns, bass and sounds. Pick a genre in Create and its styles appear under it:
  - trap: Jersey club, Detroit, Milwaukee, crunk
  - drill: UK, New York, Chicago, Jersey, jerk
  - phonk: drift, Brazilian, Memphis rap
  - plugg: pluggnB, dark plugg, jerk
  - boom bap: jazz rap; lo-fi: jazzhop; hip hop: modern West Coast, New Orleans bounce
  - r&b: neo soul, trap soul, new jack swing; pop: synth-pop, dance pop
- **Drums that fit the genre and style**, with the kick tuned to the beat's key. The kick, snare and hi-hat patterns are new in every beat; the backbeat stays.
- **A real tune**: four lines that belong together - an idea, its answer, one high point, an ending that comes home - instead of one
  bar repeated. Hooks grow in their middle, the same way every time they come back.
- **Played like people play**: the band drifts together instead of every part slipping at random, the kick has weight, soft hits are duller
  hits, the bass and the hat hand turn the ends of phrases around, chords change their voicing, the sound opens toward the hook. Trap, drill
  and dance music stay tight; lo-fi, boom bap and neo soul lean back. Mixer -> Human feel (tight / natural / loose) sets how much.
- **Drums that make sense**: the kick plays a line of four bars (said, answered, said, turned) with as many hits as the genre needs - verses used to be
  down to one lonely kick a bar. Bass and kick land together, no drummer needs a third hand, and every section ends with a turn.
- **Long songs keep moving**: five minutes no longer end in one endless verse or outro.
- **"No drums", "no hooks", "no piano", "no tag", "2 minutes long"** are followed when an AI assistant or you write them in a request.
- **Fairer scores**: closer to how people rated the beats; a calm genre is no longer marked down for being calm, and the listening model's "groove"
  number no longer counts - we played the band out of time on purpose and it went up. Timing and wrong notes are checked on the notes instead.
- Fixed: muting the arp in the Mixer was refused, and "darker" also made the beat louder.
- **AI assistants master it quickly**: a built-in guide with recipes, one field for everything you can ask for (length, hooks, verse length, what to leave
  out), short reports as fields, side-by-side comparison of beats, no result missed when several beats are made in a row, and they can take back their
  own waiting requests.
- **Steadier**: stress tested with hundreds of requests at once. Stop now stops a beat at any step and never touches a song of your own in the beats
  folder; asking for the same beat again after Stop works; nothing is lost when several things are saved at the same moment.

## What's new in v1.4.1 (December 23)

- **Swapping an instrument in the Mixer** moves the whole part to where that instrument plays, so the melody keeps its shape.
- **Fairer reviews**: normal drums over dark instruments (choir, organ, pads) are no longer called "clicky", and a new beat no
  longer gets a false "the hook starts late" warning. A very extreme mix is now pointed out - still your choice, not counted.
- **Music without hooks** (Mixer: No hook) works at any length: steady verses with short breakdowns, and the melody plays in
  them. Five minutes used to be one verse and a long bridge, and the lead could stay silent. Good for video backgrounds.
- Reports of a Mixer edit no longer show a line from the beat before; the Researcher knows every instrument by name.

## What's new in v1.4 (December 23)

- **Export for your music program** (FL Studio, Ableton, Logic and others): one click on any beat you made gives you one
  24-bit WAV per instrument, the MIDI notes, the WAV master and the mix before mastering, with the tempo, key and sections.
- **Beat like a song follows the song more closely**: its genre from more sources, its own instruments and how they are
  played, its mix; the takes are compared with the song and the closest one is kept.
- **AI assistants can use it**: double-click `studio/connect_agents.bat` once and Claude, LM Studio, Bionic or any app that
  supports MCP can make beats, read the reports, change and export them - in the window you have open, in the same queue. It
  can't delete anything. The app now also refuses commands that come from web pages.
- **The team meets before every beat**: a producer, a session player and a head of quality - each knowing the genre's own
  numbers - write 16 drafts on paper, mark every one, and only the one they agree on is played. Verses and hooks leave
  room for a voice, and the hook is the same hook every time it comes back. "Best quality" plays three drafts and keeps the
  one that sounds best.
- **Faster while you play a game**: the optional "second ear" steps aside when the graphics card is busy, instead of making
  every beat wait up to 3 minutes for a number that is only reported.
- **A punchier master**: drums keep their hit, at the same loudness and the same safe
  peaks. The deep bass, the hats and the drum peaks each have their own limiter, so none of them turns the whole beat down.
- **Room for a voice**: in every hook the melody leaves about half of each phrase to the singer (the same half all the way
  through), the middle of the mix steps back where words are understood, and hooks are fuller, not louder.
- **Its own timekeeper in every beat**: a stick, a brush, a shaker, fingers, a soft noise... and it rests - the same soft hi-hat
  no longer ticks through every beat. The DJ touches change from beat to beat too.
- **A drummer with two hands**: one keeps steady time, the other answers with a short figure at the end of a phrase and rests;
  the heavy hits sit still, the light ones breathe. The rim and percussion loops that ran under whole beats are gone.
- **Every beat writes its own groove**: its own kick, hat, open hat, fills, crashes, chord rhythm and intro, inside the genre's
  rules and different from your last beats - no fixed loops. Everything is checked before it plays: no double hits, no
  melody note rubbing against the chord, nothing outside what an instrument can play.
- **Two new Mixer choices**: Room for a voice (Off = a full instrumental, up to More) and the Timekeeper (hi-hat, shaker,
  brush, tambourine or fingers). "Strict", "Hi-hat rolls: Off", "808 slides" and your own instruments now count everywhere.
- **One calm level**: every new beat is finished at -14 LUFS, the level Spotify and YouTube play at. No single moment
  jumps out: snare rolls are played at the speed and strength of two hands, scratches sit behind the snare.
- **A new 808 in every beat**: instead of five recordings, each beat builds its own 808 - 16 kinds (round, punchy, knocking,
  booming, tape, fuzzy, growling, hollow, rubbery, glassy...), every setting varied. About a third of trap, phonk, rage and
  plugg beats use another bass altogether. Your own 808s and your Mixer choices still win.
- **Bass that breathes**: gaps, different lengths, other notes, a different line for verses and hooks; it steps back while the
  melody is busy and answers when it rests.
- **Nothing is mandatory any more**: no lead, pad or bass plays in every beat of a genre, and sounds used lately step aside.
- **The instrument book**: every instrument's range, how it's really played, when to use it and what it sits well with -
  [read it](studio/docs/INSTRUMENTS.md). The players follow it: they listen to each other, shape their phrases, play only
  what two hands (or one breath) can, and stay out of the lead's way.

## What's new in v1.3 (December 22)
- **The Session Player** joins the team: every part is played the way musicians play that instrument in that genre -
  strings and winds legato (winds breathe, saxes scoop, long notes swell and get vibrato), guitar chords strummed and its
  lines fretted with hammer-ons and pull-offs, keys rolled and touched lightly, the g-funk whistle gliding; drill, trap
  and pop on the grid, boom bap, lo-fi, r&b and g-funk laid back behind it with the counter-melody swinging with the
  drums; each genre's colour on its instruments. The knowledge and its sources live in `studio/session_player.py`.
  Piano re-pedalled with each chord change (with real key-release sounds), strings and voices a few cents apart like
  players, a bass player in the pocket with the kick (finger lifts, slides), oud / qanun / banjo tremolo. **Human feel**
  in the Mixer: tight, natural or loose.
- **The Producer** works alongside: every melodic part is placed by how loud it really sounds, a proper low cut keeps the
  low end for the 808 and bass, the other parts step aside where the lead sings - written on the beat's report.
- **Realer instruments**: piano plays a sampled upright with a note every 2 semitones (was every 7), tenor sax plays
  non-vibrato recordings (vibrato only where a player adds it), recorded instruments stay in the range they were
  recorded in, and the **mood** you pick (dark, sad, chill, dreamy, hype, aggressive...) changes touch, timing and colour.
- **The studio's own instruments rebuilt** from how the real ones make their sound: Rhodes (the bark comes from its
  pickup, so it only growls when you hit it hard), Wurlitzer (reed + electrostatic pickup), Hammond organ (key click,
  percussion, leakage, Leslie), music box, celesta, toy piano, choir (men and women sing their own vowels), accordion,
  harmonica, steelpan and handpan. They're built once on your PC (about 30 s, ~200 MB).
- **Faster, and kind to your PC**: when you ask for several genres, the next beat is composed and played while the
  current one is mastered (about 25% faster on a strong PC). Before every beat the app checks CPU load, free memory and
  your NVIDIA card's temperature: when the PC is busy or the card is hot (80 C+) it does one thing at a time and lets the
  card cool first. **Settings -> Performance -> Light** never does two things at once (older PCs, or while you game).
  Same beats either way - only the time changes.
- **Your quiet, soft hats are your choice**: the team still mentions the darker top they give, but no longer marks a
  beat down for it. The instruments also keep their own high end now.
- **Beat like a song follows the song, not your Mixer**: your Mixer settings shape your own beats only; a beat like a
  song uses the genre's own sounds and the song's length. If the link can't be used, nothing is made and the app asks
  for the song another way.
- **Cleaner sounds**: the metal-ringing bells, the harpsichord and tremolo strings are never the studio's own pick, and
  the recorded acoustic guitar replaces the modelled nylon one - name them or turn them up in the Mixer and they play.
- **More instrument variety**: every role draws from its genre's whole palette and the last 3 beats' sounds step aside.
- **Change my last beat, with control**: pick several changes and how much of each (a little / normal / a lot), plus
  punchier drums and wider; the wand on any beat → More control; the Mixer one click away.
- **Mixer sound controls** (tone, touch, note length per instrument), a drummer's ghost notes, a **rap writing pad**
  per beat, every page in your language (dates and team notes too), and a **once-a-day update check** on GitHub (it only
  tells you a new version is out - nothing is downloaded; turn it off in Settings).
- Beats made before re-play exactly as they were.

## What's new in v1.2.1 (December 21)
- The hook highlight on a beat's card now lines up with the Hook bars under it: the wave used to be drawn as if every
  beat were 3:30 long and every hook 27 s, so on shorter beats the coloured hook parts started too early and were too
  short. Both now use the beat's real length and each hook's real start and end.

## What's new in v1.2 (December 21)
- **A beat that follows a song always follows it**: if the song can't be downloaded or measured, nothing is made and
  you're told why - the team never makes a generic genre beat in its place.
- **YouTube blocking downloads?** Paste the same song's **Spotify, Apple Music or Deezer** link (the studio reads the
  song's name and gets the audio from SoundCloud - only if it's really the same song), a **SoundCloud** link, or use
  the song's MP3 on your PC. A song typed by name switches to SoundCloud by itself.
- **Reports tell the whole session** (TXT and Word, 15 languages): a **Researcher** part (how your words were read, what was
  looked up, what was measured from the link, where the genre DNA comes from) and **What happened, step by step** -
  request, team meeting, your Mixer choices, the takes and which one the critic kept, mastering, DJ touches, producer
  tag, final check, Head of Quality, the team's scores, problems on the way and the time each stage took.
- Warnings now show on the result card.

## What's new in v1.1 (December 20)
- **Your own drums and 808s** in My sounds: start from any kit's kick, snare, clap, hi-hat, open hat, rim or an 808 and
  shape it - 14 controls, plus **Layer with** (blend in the same drum from a second kit). Pick where it plays right
  under the sound ("Play it in *phonk* as *kick* - Always - **Use it**"), hear it in your newest beat, and see where
  it's used. Your drums can also be switched in or out of one beat in Edit a beat.
- **Your own sounds work everywhere**: Create lists them, the reports name them ("double: meaow 2 (yours)"), and the
  judges never mark a beat down for your choice - a lead you picked is "your choice", not a missing genre trait.
- **Drum variety** (Sound & feel): each beat tunes and colours its kit - snares, claps and rims were nearly the same
  sound in every kit - and kick, snare, clap, rim and open hat get several takes so no two hits are identical.
  Same / Normal / Wide; the report names each beat's drum character.
- **Extras** (Sound & feel): vocal chops, DJ scratches, cowbell ticks and groove percussion, Off / Less / Normal / More
  per genre, ▶ plays an example. Vocal chops are now **off unless you turn them on**. In Edit a beat a finished beat's
  chops, scratches and cowbell can be made quieter, louder or taken out.
- **Song rules are always kept**: the form is built from your hooks and verse length and fitted to your song length
  (shorter hooks first, then intro / outro); a Bridge: On always gets a bridge; the Mixer's verse length wins over a
  request's "hook early". When your rules can't fit the length, the report says so.
- **2 or 3 hooks, really half and half**: the studio decides once per beat - before, each of the two takes drew its
  own and the critic nearly always kept the 2-hook take.
- **One app in Task Manager**: the studio's server runs inside the Beat Lab window's own group, and closes with it.

## Screenshots

**Library** - every beat with the Head of Quality's grade, your rating and the team's score
![Library](studio/docs/screenshots/library.png)

**Mixer** - your instruments, volumes, song rules and sound per genre
![Mixer](studio/docs/screenshots/mixer.png)

**My sounds** (in the Mixer) - the Sound editor: shape any of the studio's sounds or drums (even layer two kits) and save it as your own, or import your own instruments
![My sounds](studio/docs/screenshots/mysounds.png)

**Sound & feel** (in the Mixer) - how every new beat of a genre feels: harmony, groove and drum variety, sound, and the extras
![Sound & feel](studio/docs/screenshots/soundfeel.png)

**Guide** - how the studio works and how every review is calculated
![Guide](studio/docs/screenshots/guide.png)

**In Arabic** (one of 15 languages - the whole app mirrors right-to-left)
![Arabic](studio/docs/screenshots/arabic.png)

## Why the Beat Lab?

| | **Beat Lab** | Online AI song makers (e.g. Suno, free plan) | A classic beat-making app (DAW) |
|---|---|---|---|
| Price | **Free, open source (MIT)** | Free plan with a daily limit (about 10 songs a day), paid plans for more | Usually paid (trials exist) |
| Who may use the beats for money | **No plan or credits decide it** - every sound is CC0 or made by the studio (remixes keep the original song's vocals - those belong to the song's owners) | Free plan: personal, non-commercial use only | You |
| Runs on your PC, no account | **Yes** | No - online, needs an account | Yes |
| Change each instrument and part afterwards | **Yes - the Mixer re-plays any beat your way** | Limited (stems on paid plans) | Yes, by hand |
| Tells you how good a beat is, and why | **Yes - AI ears score every beat against real songs** | No | No |
| What you need to know | **Nothing - pick a genre, click Make it** | Write a prompt | Music production skills |

Honest downsides: it needs an NVIDIA graphics card (6 GB recommended), about 25 GB of disk and a long first install
(about 12 GB of downloads), and it makes instrumentals - it doesn't sing.

## Install
1. Download **[MooNxShaDoOWs-Beat-Lab-v1.5.zip](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest)** from the latest release (under *Assets*) and unzip it where you have space,
   e.g. `D:\MooNxShaDoOWs-Beat-Lab`. (Extract the zip first - Setup can't run from inside it.)
   Windows may show **"Windows protected your PC"** the first time (Setup isn't signed with a paid certificate):
   click **More info** -> **Run anyway**.
2. Double-click **`Setup`** (`Setup.exe`, at the top of the folder). A setup window opens: pick where the Beat Lab
   should go (**Install to** - the unzipped folder, or **Change...** for another drive), then it checks your graphics card
   and sets everything up in that folder with a progress bar: Python, the studio's packages, ffmpeg, Node.js (for YouTube), the AI models, the free instruments and the
   app window. About 12 GB of downloads (usually 30-90 minutes) - you can leave the PC alone, it won't go to sleep.
   Stopped half way? Open Setup again - it continues where it stopped.
   If `Setup.exe` vanished (some antivirus apps remove new unsigned programs), double-click **`studio\Setup.bat`**
   instead - it's the same setup.
3. Open **MooNxShaDoOW's Beat Lab** from the Desktop shortcut, click what you want (a genre, then **Make it**).
   The **Guide** page in the app explains everything.
   Your beats land in the **`My Beats`** folder.

**Uninstall:** Windows Settings -> Apps -> Installed apps -> MooNxShaDoOW's Beat Lab -> Uninstall (or `Uninstall` in the folder).
Your beats and what the studio learned about your taste are kept unless you tick them.

## What's in the folder
| | |
|---|---|
| `Setup` | installs the Beat Lab (and later: open / repair / uninstall) |
| `Uninstall` | removes it - your beats are kept unless you choose otherwise |
| `My Beats/` | everything you make (created on install); `My Beats/Mixer Settings/` holds the Mixer settings you saved - share them like beats |
| `studio/` | the program itself - no need to open it |
| `README.md`, `LICENSE`, `CREDITS.md` | this page, the MIT licence, and who made the instruments and AI models |

## Found a problem? Have an idea?

[**Report it here**](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/issues/new/choose) - a short form, takes a minute.
Feedback from real PCs is the fastest way to make the Beat Lab better.

The Beat Lab grows with every listener: a beat that sounds off on your speakers, a genre that doesn't feel right, a bug
on a PC unlike mine - each report makes the next beats better for everyone. Please try it, report what you find, and
leave a review.

## Requirements
- Windows 10/11 (64-bit), with the internet for the install
- **An NVIDIA graphics card** with a recent driver (nvidia.com/drivers) - the AI ears and the vocal separator run on it;
  6 GB of graphics memory or more is recommended
- About 25 GB of free disk space

Everything you make and everything the studio learns about your taste stays on your PC, in your own folders.

## How the code is organised (inside `studio/`)
| Where | What |
|---|---|
| `studio_mcp.py` + `studio_parts/` | the studio itself - 13 chapters (helpers, internet, mastering, beats, remixes, router ...) loaded as one module |
| `composer.py`, `genre_dna.py` | writes the music: song form, chords, drums, bass, melodies - the rules of each genre |
| `instruments.py`, `studio_synth.py` | plays it: the sample libraries and the studio's own synths |
| `instrument_book.py` | every instrument: range, how it is played, when to use it, what it blends with, sources (written out as `docs/INSTRUMENTS.md`) |
| `agent_connector.py`, `agent_guide.md`, `connect_agents.py` | the MCP server for AI assistants (it talks to the open Beat Lab), and its one-click setup |
| `drummer.py` | plays the hats and small percussion the way a person would |
| `timekeeper.py` | each beat's own hat / shaker / brush, and where it rests |
| `maker_808.py`, `maker_drums.py`, `oneoff.py` | build each beat's own 808, drums and small percussion, unlike the last 40 beats |
| `styles.py`, `melodist.py`, `story.py` | the 24 styles, the tune, and how the song moves from verse to hook to ending |
| `aims.py`, `density.py`, `rests.py`, `touch.py` | the balance of one real record, fuller instruments, who rests when, how hard each note is played |
| `session_player.py` | the Session Player's knowledge: how each instrument is played and how each genre places and colours it (with sources) |
| `critic.py`, `trackcheck.py` | the AI ears: compares every beat with real reference songs |
| `app/` | the app window (local web UI + a small Windows launcher); `app/ui/mixer.js` is the Mixer page |
| `logs/mixer.json` | the Mixer settings in use (made when you change something - "Restore our defaults" or "Studio defaults" resets it; named copies live in `My Beats/Mixer Settings/`) |
| `logs/projects/` | each beat's notes and sounds, so the Mixer can re-play it |
| `tests/` | `run_tests.bat` - no GPU or internet needed; GitHub runs them on every push |

## Credits
Created by **MooNxShaDoOW**. The producer tag at the start of each beat is his - a credit you can switch off or replace
with your own in Settings -> You.

Every sound is free to use: CC0 / public-domain sample libraries (downloaded by the installer from their original
sources - see `samples/_licences` after install), the studio's own synthesized instruments, and MooNxShaDoOW's own drum
kits and 808s:
- Versilian Studios - VSCO 2 Community Edition, VCSL, VCSL Keys (CC0)
- Karoryfer Samples - Meatbass, Shinyguitar, Black And Green Guitars, Emilyguitar, Fashionbass, Black And Blue Basses,
  Weresax, Bear Sax (CC0)
- AI models: LAION CLAP (the listening model), Meta Audiobox Aesthetics (second ear), Meta Demucs, and the RoFormer
  separator models by jarredou, unwa, viperx and anvuew (run with python-audio-separator by Andrew Beveridge)

Full credits, with links and licences: **`CREDITS.md`** (also the Credits button in Setup). Some separator models are
released for non-commercial use only - check the model licences before selling music made with remixes.

## License
The code is MIT licensed - see `LICENSE`. The sample libraries keep their own licences (CC0, listed above); the
listening and separator models keep theirs.
