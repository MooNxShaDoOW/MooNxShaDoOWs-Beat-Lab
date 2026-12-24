# Credits

MooNxShaDoOW's Beat Lab is made by **MooNxShaDoOW**. It stands on the work of these people and projects.
Nothing below is bundled with the Beat Lab: the installer downloads each one from its original home,
under its own licence.

## Instruments (sample libraries)
- **Versilian Studios** (Sam Gossner): *VCSL - Versilian Community Sample Library* (pianos, vibraphone, tenor sax,
  kalimba, tubular bells, hand chimes, FM piano, hand percussion, and - since 19 Dec - ocarina, pipe organ, Flemish
  harpsichord, saxello, balafon and psaltery) and *VSCO 2 Community Edition* (strings incl. tremolo cellos and the
  solo double bass, brass incl. the harmon-muted trumpet, muted horn and tuba, woodwinds, the VS Upright No. 1 piano,
  orchestral percussion). CC0 1.0. versilian-studios.com, github.com/sgossner
- **Karoryfer Samples**: Meatbass, Black And Green Guitars, Shinyguitar, Emilyguitar, Fashionbass,
  Black And Blue Basses, Weresax, Bear Sax, Swirly Drums and Big Rusty Drums (crash cymbals and hats; short hi-hat strokes come with the studio). CC0 1.0. karoryfer.com, sfzinstruments.github.io

The synths, 808s and drum sounds marked "studio built" are the Beat Lab's own - including the instruments it models in
code (nylon guitar, banjo, clavinet, koto, sitar, oud, qanun, balalaika, music box, celesta, toy piano, steel drum,
hang drum, accordion, harmonica, ney, duduk, pan flute, theremin, square lead, analog and glass pads and more): no
recording of anyone is in them.

Sounds a user imports (Mixer -> My sounds) are the user's own responsibility; they stay on that user's PC and are never
part of the Beat Lab or of shared settings.

## AI models
- **LAION**: *CLAP (larger_clap_general)*, the listening model the AI ears compare beats with. huggingface.co/laion
- **Meta**: *Audiobox Aesthetics*, the second ear. github.com/facebookresearch/audiobox-aesthetics
- **Meta** (Alexandre Défossez and others): *Demucs / HTDemucs*, stem separation. github.com/facebookresearch/demucs
- **jarredou**: *BS-RoFormer SW*, the 6-stem separator. Its weights are released as CC BY-NC-SA 4.0 (non-commercial).
- **unwa**: *BS-RoFormer Vocals Resurrection*, the clean vocal for remixes
- **viperx**: *BS-RoFormer ep 317*, the second clean-vocal model
- **anvuew**: *BS-RoFormer De-Reverb*
- **ByteDance SAMI**: the BS-RoFormer design (paper, SDX23); **Phil Wang (lucidrains)**: its open implementation
- **Andrew Beveridge (nomadkaraoke)**: *python-audio-separator*, which runs the separator models; and the
  **Ultimate Vocal Remover** community (Anjok07 and others) that trained and shared them

Each model keeps its author's licence. If you plan to sell music, check the licence of the models a feature
uses (on its page) - some are for non-commercial use only.

## Tools
- **FFmpeg** (builds by BtbN), the audio tools. ffmpeg.org
- **PyTorch**, **NumPy**, **SciPy**, **librosa**, **Hugging Face** transformers and hub
- **uv** by Astral, which sets up Python
- **Microsoft WebView2**, the app window
- **yt-dlp**, for song links
- **Node.js** (portable, MIT licence) - the JavaScript runtime yt-dlp needs for YouTube. nodejs.org
