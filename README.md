# MooNxShaDoOW's Beat Lab

[![Download](https://img.shields.io/github/v/release/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab?label=download&color=8b5cf6)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Downloads](https://img.shields.io/github/downloads/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/total?color=22d3ee)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Tests](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml/badge.svg)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

A free, open-source AI-assisted music studio for Windows. Pick a genre, click **Make it**, and in a minute or two you have a full beat to rap, sing or
talk over - written note by note, played on real recorded instruments, mixed, mastered and reviewed. Everything runs on your own PC.

![MooNxShaDoOW's Beat Lab - Create](studio/docs/screenshots/create.png)

## What it does

**Makes beats**
- **11 genres** - drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop - and **28 styles** inside them, from UK drill and Detroit to
  drift phonk, neo soul and new jack swing.
- **Every beat is its own.** It gets its own drums and 808, made for it, its own drum patterns, melody and song shape, all chosen to be unlike your
  last beats.
- **As long as you need it.** A song of two to five minutes with hooks, or background music of up to ten minutes that keeps moving without them.
- **Room for your voice.** The melody leaves space in every phrase, the hook is the same hook each time it returns, and hooks get fuller, not louder.
- **More than 80 instruments**, played the way musicians play them ([the instrument book](studio/docs/INSTRUMENTS.md)).
- **A beat like a song you link**: its feel, tempo and sound - never its melody. "Follow it closely" also follows its chords and layout.
- *Experimental:* remixes in another genre and instrument swaps. They work, but they aren't at the level of new beats yet.

**Lets you take control**
- **The Mixer**: which instruments play, volumes, hooks, lengths, tempo, key, swing, 808 slides, tone, and how much room a voice gets - per genre, or for one
  finished beat. Your choices always win and never cost points. Save your settings and share them as a file.
- **My sounds**: shape your own drums, 808s and instruments, or import recordings of your own (you're responsible for the rights to those).
- **Export** to FL Studio, Ableton, Logic and others: one WAV per instrument, MIDI, the master and the mix.
- **AI assistants** can use it too (Claude, LM Studio and any app with MCP): double-click `studio/connect_agents.bat` once.

**Tells you how good it is**
- Every beat is measured against real songs of its genre and heard by a team of seven AI judges. You get one grade, one thing to fix and a full report. It's a
  machine's opinion - your ears decide, and your ratings teach it.

15 languages, and a **Guide** page inside the app that explains everything.

## New in v1.6

- **Every genre by its own rules**, measured against 297 real songs - g-funk most of all.
- **House**: house, deep house, tech house and afro house.
- **Beats up to 10 minutes** (over 5:00 without hooks, for videos and background).
- **Half the size**, and every download is checked before it is opened.

Everything that changed, in this version and the ones before: **[CHANGELOG.md](CHANGELOG.md)**. Beats you made before re-play exactly as they were.

## Good to know

- It makes **instrumentals** - it doesn't sing.
- **You may use your beats for anything, money included**: every sound is CC0 or made by the studio. Remixes are different - they keep the original song's
  vocals, which belong to its owners.
- Everything you make and everything the studio learns about your taste stays on your PC.

## Requirements
- Windows 10/11 (64-bit), with the internet for the install (about 9 GB of downloads)
- An NVIDIA graphics card (6 GB or more recommended) with a recent driver (nvidia.com/drivers) - the AI ears and the vocal separator run on it
- About 18 GB of free disk space while it installs; about 8.5 GB stay in use (more on FAT32 / exFAT drives)

## Install
1. Open the **[latest release](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest)**, download the `MooNxShaDoOWs-Beat-Lab` zip under *Assets* and unzip it where you have space,
   e.g. `D:\MooNxShaDoOWs-Beat-Lab`. (Extract the zip first - Setup can't run from inside it.)
   Windows may show **"Windows protected your PC"** the first time (Setup isn't signed with a paid certificate):
   click **More info** -> **Run anyway**.
2. Double-click **`Setup`** (`Setup.exe`, at the top of the folder). A setup window opens: pick where the Beat Lab
   should go (**Install to** - the unzipped folder, or **Change...** for another drive), then it checks your graphics card
   and sets everything up in that folder with a progress bar: Python, the studio's packages, ffmpeg, Node.js (for YouTube), the AI models, the free instruments and the
   app window. About 9 GB of downloads (usually 30-90 minutes) - you can leave the PC alone, it won't go to sleep.
   Stopped half way? Open Setup again - it continues where it stopped.
   If `Setup.exe` vanished (some antivirus apps remove new unsigned programs), double-click **`studio\Setup.bat`**
   instead - it's the same setup.
3. Open **MooNxShaDoOW's Beat Lab** from the Desktop shortcut, click what you want (a genre, then **Make it**).
   The **Guide** page in the app explains everything.
   Your beats land in the **`My Beats`** folder.

**Uninstall:** Windows Settings -> Apps -> Installed apps -> MooNxShaDoOW's Beat Lab -> Uninstall (or `Uninstall` in the folder).
Your beats and what the studio learned about your taste are kept unless you tick them.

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

## What's in the folder
| | |
|---|---|
| `Setup` | installs the Beat Lab (and later: open / repair / uninstall) |
| `Uninstall` | removes it - your beats are kept unless you choose otherwise |
| `My Beats/` | everything you make (created on install); `My Beats/Mixer Settings/` holds the Mixer settings you saved - share them like beats |
| `studio/` | the program itself - no need to open it |
| `README.md`, `CHANGELOG.md`, `LICENSE`, `CREDITS.md` | this page, what changed in each version, the MIT licence, and who made the instruments and AI models |

## Found a problem? Have an idea?

[**Report it here**](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/issues/new/choose) - a short form, takes a minute.
Feedback from real PCs is the fastest way to make the Beat Lab better. Want to change the code? See [CONTRIBUTING.md](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/blob/main/CONTRIBUTING.md).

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
| `gfunk.py`, `gfunk_play.py`, `gfunk_voice.py` | g-funk: what it is, how it is written, and the whistle |
| `trap_family.py`, `drillphonk.py`, `rnbpop.py`, `movement.py` | the rules of the other genres and their styles |
| `keys.py`, `bass_ways.py`, `drum_ways.py`, `choirs.py`, `twice.py`, `in_place.py` | how chords, basses, drummers, choirs and doubled guitars play, and every instrument kept in its place |
| `maker_808.py`, `maker_drums.py`, `oneoff.py` | build each beat's own 808, drums and small percussion, unlike the last 40 beats |
| `styles.py`, `progressions.py`, `melodist.py`, `story.py` | the 28 styles, each genre's chord loops, the tune written for them, and how the song moves from verse to hook to ending |
| `aims.py`, `density.py`, `rests.py`, `touch.py` | the balance of one real record, fuller instruments, who rests when, how hard each note is played |
| `session_player.py` | the Session Player's knowledge: how each instrument is played and how each genre places and colours it (with sources) |
| `style_songs.json`, `logs/genre_library.json` | what was measured on real songs - numbers only, never their audio |
| `critic.py`, `trackcheck.py` | the AI ears: compares every beat with real reference songs |
| `app/` | the app window (local web UI + a small Windows launcher); `app/ui/mixer.js` is the Mixer page |
| `logs/mixer.json` | the Mixer settings in use (made when you change something - "Restore our defaults" or "Studio defaults" resets it; named copies live in `My Beats/Mixer Settings/`) |
| `logs/projects/` | each beat's notes and sounds, so the Mixer can re-play it |
| `install.py`, `fetch_parts.py`, `checked_files.py`, `locks/` | Setup: what it downloads, only the parts the studio plays, and the fingerprint of every file |
| `quick_check.py` | Setup's last step: does everything work? |
| `tests/` | `run_tests.bat` - no GPU or internet needed (in the repository, not in the download); GitHub runs them on every push |

## Credits
Created by **MooNxShaDoOW**. The producer tag at the start of each beat is his - a credit you can switch off or replace
with your own in Settings -> You.

Every sound is free to use: CC0 / public-domain sample libraries (downloaded by the installer from their original
sources - see `samples/_licences` after install), the studio's own synthesized instruments, and MooNxShaDoOW's own drum
kits and 808s:
- Versilian Studios - VSCO 2 Community Edition, VCSL, VCSL Keys (CC0)
- Karoryfer Samples - Meatbass, Shinyguitar, Black And Green Guitars, Emilyguitar, Fashionbass, Black And Blue Basses,
  Weresax, Bear Sax, Swirly Drums, Big Rusty Drums (CC0)
- AI models: LAION CLAP (the listening model), Meta Audiobox Aesthetics (second ear), Meta Demucs, and the RoFormer
  separator models by jarredou, unwa, viperx and anvuew (run with python-audio-separator by Andrew Beveridge)

Full credits, with links and licences: **`CREDITS.md`** (also the Credits button in Setup). Some separator models are
released for non-commercial use only - check the model licences before selling music made with remixes.

## License
The code is MIT licensed - see `LICENSE`. The sample libraries keep their own licences (CC0, listed above); the
listening and separator models keep theirs.
