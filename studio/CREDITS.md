# Credits

MooNxShaDoOW's Beat Lab is made by **MooNxShaDoOW**. It stands on the work of these people and projects.
The installer downloads each one from its original home, under its own licence. Only short drum recordings (all CC0) come
with the Beat Lab itself: they are listed below.

## Instruments (sample libraries, all CC0 1.0)
- **Versilian Studios** (Sam Gossner)
  - *VSCO 2 Community Edition*: strings incl. tremolo cellos and the solo double bass, harp, brass incl. the harmon-muted trumpet,
    muted horn and tuba, woodwinds, the VS Upright No. 1 piano, glockenspiel, marimba, xylophone. Recorded by **Sam Gossner** and
    **Simon Dalzell** (Ivy Audio), cut by **Elan Hickler** (Soundemote). github.com/sgossner/VSCO-2-CE
  - *VCSL - Versilian Community Sample Library*: vibraphone, tenor sax, saxello, kalimba, balafon, tubular bells, hand chimes,
    FM piano, ocarina, pipe organ, Flemish harpsichord, psaltery, hand percussion. github.com/sgossner/VCSL
  - *VCSL Keys*: the grand piano and the upright pianos; the Knight upright was sampled by **Simon Dalzell** (Ivy Audio).
    versilian-studios.com
- **Karoryfer Samples**: Meatbass (played by Drogomir Smolken, recorded by Ludwik Zamenhof), Black And Green Guitars,
  Shinyguitar, Emilyguitar, Fashionbass, Black And Blue Basses, Weresax and Bear Sax. karoryfer.com, sfzinstruments.github.io

**Drum recordings that come with the Beat Lab** (short single strokes, CC0 1.0):
- crash cymbals, hi-hats, kicks and snares from **Karoryfer Samples** (*Swirly Drums* and *Big Rusty Drums*)
- shaker and tambourine from **Versilian Studios** (*VCSL*), some kicks and snares from their *VSCO 2 Community Edition*

The synths, 808s and drum sounds marked "studio built" are the Beat Lab's own - including the instruments it models in
code (nylon guitar, banjo, clavinet, koto, sitar, oud, qanun, balalaika, music box, celesta, toy piano, steel drum,
hang drum, accordion, harmonica, ney, duduk, pan flute, theremin, square lead, analog and glass pads and more): no
recording of anyone is in them.

Sounds a user imports (Mixer -> My sounds) are the user's own responsibility; they stay on that user's PC and are never
part of the Beat Lab or of shared settings.

## AI models
- **LAION**: *CLAP (larger_clap_general)*, the listening model the AI ears compare beats with. huggingface.co/laion (Apache 2.0)
- **Meta**: *Audiobox Aesthetics*, the second ear. github.com/facebookresearch/audiobox-aesthetics (CC BY 4.0)
- **Meta** (Alexandre Défossez and others): *Demucs / HTDemucs*, stem separation. github.com/facebookresearch/demucs (MIT; one
  of the packages it needs, *diffq-fixed*, is CC BY-NC 4.0: non-commercial)
- **jarredou**: *BS-RoFormer SW*, the 6-stem separator. Its licence isn't stated clearly: treat it as
  non-commercial.
- **unwa**: *BS-RoFormer Vocals Resurrection*, the clean vocal for remixes (no licence stated)
- **viperx**: *BS-RoFormer ep 317*, the second clean-vocal model
- **anvuew**: *BS-RoFormer De-Reverb* (GPL-3.0)
- **Kimberley Jensen**: *MelBand RoFormer vocals* (MIT), and further models by unwa and viperx: only fetched when one of the vocal models
  above can't be used
- **ByteDance SAMI**: the BS-RoFormer design (paper, SDX23); **Phil Wang (lucidrains)**: its open implementation
- **Andrew Beveridge (nomadkaraoke)**: *python-audio-separator*, which runs the separator models; and the
  **Ultimate Vocal Remover** community (Anjok07 and others) that trained and shared them

Each model keeps its author's licence. New beats never use the separators: they only work in remixes, instrument swaps and
when a linked song is measured. If you plan to sell something made with those, check the licences first.

## Tools
- **FFmpeg**, the audio tools (GPL-3.0; builds by Gyan Doshi). ffmpeg.org, github.com/GyanD/codexffmpeg
- **Python** (PSF licence). python.org
- **uv** by Astral, which sets up Python (MIT or Apache 2.0). github.com/astral-sh/uv
- **PyTorch** (BSD-3-Clause) and torchaudio (BSD-2-Clause), with parts under other open licences. pytorch.org
- **NumPy** and **SciPy** (BSD-3-Clause). numpy.org, scipy.org
- **librosa** (ISC). librosa.org
- **Hugging Face**: *transformers* and *huggingface_hub* (Apache 2.0). github.com/huggingface/transformers,
  github.com/huggingface/huggingface_hub
- **python-soundfile** (BSD-3-Clause), **python-soxr** (LGPL-2.1 or later) and **lameenc** (LGPL-3.0 or later).
  github.com/bastibe/python-soundfile, github.com/dofuuz/python-soxr, github.com/chrisstaite/lameenc
- **MCP Python SDK**, for AI apps (MIT). github.com/modelcontextprotocol/python-sdk
- **Microsoft WebView2**, the app window: Setup downloads the SDK from nuget.org under Microsoft's BSD-style licence; the
  runtime is part of Windows and has Microsoft's own terms. developer.microsoft.com/microsoft-edge/webview2
- **yt-dlp**, for song links (Unlicense). github.com/yt-dlp/yt-dlp
- **Node.js** (portable), the JavaScript runtime yt-dlp needs for YouTube (MIT, with parts under other open licences). nodejs.org

These need further, smaller packages. `studio/locks` names every one with its exact version, and each brings its own licence in
its folder after the install.
