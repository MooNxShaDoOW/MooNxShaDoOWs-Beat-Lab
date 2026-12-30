# MooNxShaDoOW's Beat Lab

[![Download](https://img.shields.io/github/v/release/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab?label=download&color=8b5cf6)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Downloads](https://img.shields.io/github/downloads/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/total?color=22d3ee)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest) [![Tests](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml/badge.svg)](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/actions/workflows/tests.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

A free, open-source AI-assisted music studio for Windows. Pick a genre, click **Make it**, and in two or three minutes you have a full beat to rap, sing or
talk over - written note by note, played on real recorded instruments, mixed, mastered and reviewed. Everything runs on your own PC.

https://github.com/user-attachments/assets/aa4fa221-8674-4a6a-8061-55d3e5df6fcb

![MooNxShaDoOW's Beat Lab - Create](studio/docs/screenshots/create.png)

## What it does

**Makes beats**
- **12 genres** - drill, trap, phonk, rage, plugg, g-funk, boom bap, lo-fi, hip hop, r&b, pop and house - and **28 styles** inside them, from UK drill and
  Detroit to drift phonk, neo soul and afro house.
- **Each genre by its own rules**: which drums, chords, basses and instruments it uses and how they are played, from research and 297 measured songs.
- **Every beat is its own.** It gets its own drums and 808, its own patterns, melody and song shape, all chosen to be unlike your last beats.
- **As long as you need it.** Two to five minutes with hooks, or background music of up to ten minutes without them.
- **Room for your voice.** The melody leaves space in every phrase, and hooks get fuller, not louder.
- **A beat like a song** you link or pick from your PC: its feel, tempo and sound - never its melody.
- *Experimental:* remixes in another genre and instrument swaps. They aren't at the level of new beats yet.

**Lets you be the producer** - with buttons, nothing to type
- **Part by part**: keep the drums, get a new melody, give the bass another sound. What you keep is played exactly as before.
- **Change single notes** of any part, and hear it right away.
- **Record your voice** over the beat and save the song.
- **The Mixer**: instruments, volumes, hooks, length, tempo, key, swing, tone and room for a voice - per genre, per style, or for one finished beat. Your
  choices always win and never cost points.
- **Your own sounds**: drum files, 808s and instruments (you're responsible for the rights to those).
- **Export** to FL Studio, Ableton, Logic and others: one WAV per instrument, MIDI, the master and the mix.
- **AI assistants** can use it too: Claude and LM Studio with one button in Settings, others by [pasting two lines](#connect-an-ai-app).

**Tells you why**
- Every beat is compared with real songs of its genre. You get Beat Lab's own opinion, its weakest point and why the beat is built this way. It's a machine's
  opinion - your ears decide, and your ratings teach it.

15 languages, and a **Guide** page inside the app that explains everything.

## New in v1.7.2

- **Drums that breathe**: soft and hard hits stay different, and every genre has drums of its own.
- **Songs that develop**: the tune grows from verse to hook, sections flow into each other, and there are more ways to build a beat.
- **Moods that change the music**, not only the sound. Mix two if you like.
- **G-funk in two sounds**: clean and modern, or warm like the 90s.
- **Hip hop** with new kicks and an old sampler's sound, and styles that no longer share one band.

**And from v1.7**

- **Closer to every genre**: drums, chords, bass and mix reworked for all of them. No hit knocks through the music any more.
- **Be the producer**: change parts and single notes, record your voice, use your own drum files.
- **A page for every style** in the Mixer, and house as a genre of its own.
- **Works without an NVIDIA card**, by keyboard and with screen readers, and in 15 languages.
- **1.7.1 does what you ask**: the length, the verses, the hooks and the parts you leave out. When something doesn't fit, it tells you.

Everything that changed, in this version and the ones before: **[CHANGELOG.md](CHANGELOG.md)**. Beats you made before re-play exactly as they were.

## Good to know

- It makes **instrumentals** - it doesn't sing.
- **You may use your beats for anything, money included**: every sound is CC0 or made by the studio. Remixes are different - they keep the original song's
  vocals, which belong to its owners.
- YouTube may still flag a beat by mistake (Content ID), because other producers use the same free recordings. You can answer such a claim: the sounds are CC0.
- Everything you make and everything the studio learns about your taste stays on your PC. After the install, the internet is used only for song links, looking up a song or an
  unknown style, keeping the YouTube downloader working and telling you about a new version.

## Requirements
- Windows 10/11 (64-bit), with the internet for the install
- An NVIDIA graphics card is best (6 GB or more, with a recent driver from nvidia.com/drivers), but you don't need one:

| | With an NVIDIA card | Without one (AMD, Intel or none) |
|---|---|---|
| New beats | 2 to 3 minutes | 3 minutes or more |
| Remixes and instrument swaps | minutes | about 5 to 20 minutes |
| Downloads during the install | about 9 GB | about 7 GB |
| Free disk space while it installs | about 18 GB | about 16 GB |
| The same on a FAT32 / exFAT drive | about 25 GB | about 18 GB |
| Stays in use (more on FAT32 / exFAT drives) | about 8.5 GB | about 6 GB |

## Install
1. Open the **[latest release](https://github.com/MooNxShaDoOW/MooNxShaDoOWs-Beat-Lab/releases/latest)**, download the `MooNxShaDoOWs-Beat-Lab` zip under *Assets* and unzip it where you have space,
   e.g. `D:\MooNxShaDoOWs-Beat-Lab`. (Extract the zip first - Setup can't run from inside it.)
   Windows may show **"Windows protected your PC"** the first time (Setup isn't signed with a paid certificate):
   click **More info** -> **Run anyway**.
2. Double-click **`Setup`** (`Setup.exe`, at the top of the folder). A setup window opens: pick where the Beat Lab
   should go (**Install to** - the unzipped folder, or **Change...** for another drive), then it checks your graphics card
   and sets everything up in that folder with a progress bar: Python, the studio's packages, ffmpeg, Node.js (for YouTube), the AI models, the free instruments and the
   app window. About 7 to 9 GB of downloads (usually 30-90 minutes) - you can leave the PC alone, it won't go to sleep.
   Stopped half way? Open Setup again - it continues where it stopped.
   If `Setup.exe` vanished (some antivirus apps remove new unsigned programs), double-click **`studio\Setup.bat`**
   instead - it's the same setup.
   Got an NVIDIA card later? Open `Setup` again and choose **Repair / update**: it switches to the faster version.
3. Open **MooNxShaDoOW's Beat Lab** from the Desktop shortcut, click what you want (a genre, then **Make it**).
   The **Guide** page in the app explains everything.
   Your beats land in the **`My Beats`** folder.

**Uninstall:** Windows Settings -> Apps -> Installed apps -> MooNxShaDoOW's Beat Lab -> Uninstall (or `Uninstall` in the folder).
Your beats, your own sounds and what the studio learned about your taste are kept unless you tick them.

## Connect an AI app

- **Claude or LM Studio:** Settings > Connect to an AI app. Then close the AI app completely and open it again.
- **Bionic, Cursor and others:** open `connect_agents.bat` in Beat Lab's folder. It shows the name, command and arguments to paste into the app (and connects Claude and LM Studio if you have them). Set the time limit to 1800 seconds if the app has one, because a beat takes a few minutes.
- **"Connection closed"?** The app is probably still pointing to an old Beat Lab folder. Connect it again, or paste the new lines.
- Then ask: "make me a dark trap beat in Beat Lab". You can also ask for a tempo, key, length, mood or instruments.

## Screenshots

**Library** - every beat with Beat Lab's own grade, your rating and the team's score. The grade is an opinion made of measurements, not proof that a beat is good: your ears decide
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
| `styles.py`, `progressions.py`, `melodist.py`, `story.py` | the 28 styles and house, each genre's chord loops, the tune written for them, and how the song moves from verse to hook to ending |
| `aims.py`, `density.py`, `rests.py`, `touch.py` | the balance of one real record, fuller instruments, who rests when, how hard each note is played |
| `session_player.py` | the Session Player's knowledge: how each instrument is played and how each genre places and colours it (with sources) |
| `style_songs.json`, `logs/genre_library.json` | what was measured on real songs - numbers only, never their audio |
| `critic.py`, `trackcheck.py` | the AI ears: compares every beat with real reference songs |
| `app/` | the app window (local web UI + a small Windows launcher); `app/ui/mixer.js` is the Mixer page |
| `logs/mixer.json` | the Mixer settings in use (made when you change something - "Restore our defaults" or "Studio defaults" resets it; named copies live in `My Beats/Mixer Settings/`) |
| `logs/projects/` | each beat's notes and sounds, so the Mixer can re-play it |
| `install.py`, `fetch_parts.py`, `checked_files.py`, `locks/` | Setup: what it downloads, only the parts the studio plays, and the fingerprint of every file |
| `graphics.py` | is there an NVIDIA card, and what is slow without one |
| `quick_check.py` | Setup's last step: makes one short beat the whole way and listens to the file |
| `safe_files.py` | saves your lists and settings so that a crash or a full disk can't lose them |
| `tests/` | `run_tests.bat` - no GPU or internet needed (in the repository, not in the download); GitHub runs them on every push |

## Credits
Created by **MooNxShaDoOW**. Settings -> You can put his producer tag at the start of each beat as a credit, or your
own; it is off until you switch it on.

Every sound is free to use: CC0 / public-domain sample libraries (downloaded by the installer from their original
sources - see `samples/_licences` after install), the studio's own synthesized instruments, and MooNxShaDoOW's own drum
kits and 808s:
- Versilian Studios (Sam Gossner), with Simon Dalzell of Ivy Audio - VSCO 2 Community Edition, VCSL, VCSL Keys (CC0)
- Karoryfer Samples - Meatbass, Shinyguitar, Black And Green Guitars, Emilyguitar, Fashionbass, Black And Blue Basses,
  Weresax, Bear Sax, Swirly Drums, Big Rusty Drums (CC0)
- AI models: LAION CLAP (the listening model), Meta Audiobox Aesthetics (second ear), Meta Demucs, and the RoFormer
  separator models by jarredou, unwa, viperx and anvuew (run with python-audio-separator by Andrew Beveridge)

Full credits, with links and licences: **`CREDITS.md`** (also the Credits button in Setup). Some separator models are
released for non-commercial use only - check the model licences before selling music made with remixes.

## License
The code is MIT licensed - see `LICENSE`. The sample libraries keep their own licences (CC0, listed above); the
listening and separator models keep theirs.
