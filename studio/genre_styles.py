"""Genre sound library for the AI Music Studio - shared by studio_mcp.py (prompts) and critic.py (judging).

Each entry:
  name    - label used in reports
  pat     - regex matched against the request / file name (more specific genres come FIRST)
  caption - ACE-Step 1.5 sound profile: the genre's signature instruments, drums and production
  bpm     - typical tempo when the user gives none
  rhythm  - True when this genre should decide the tempo in a mix ("Arabic trap" -> trap tempo)
  family  - related genres; the critic accepts a near miss inside the same family
  clap    - short description the AI critic listens for
Instrumental only: no singing words in the captions.
"""

GENRES = [
    # Russian / French / European (most specific first)
    # ---------------- hip hop / rap
    dict(name="drill", pat=r"\b(uk\s*|ny\s*|brooklyn\s*)?drill\b|(jersey|chicago|jerk)drill", family="hiphop", bpm=142, rhythm=True,
         caption="drill beat, sliding 808 glides, syncopated skippy hi-hats, hard snare on 3, dark piano and eerie strings",
         clap="drill rap beat with sliding 808 bass and dark piano"),
    dict(name="phonk", pat=r"\bphonk\b|memphis\s*rap", family="hiphop", bpm=130, rhythm=True,
         caption="drift phonk, distorted cowbell melody, heavy saturated 808, aggressive punchy drums, dark memphis atmosphere",
         clap="phonk with cowbell melody and distorted 808"),
    dict(name="rage", pat=r"\brage\b", family="hiphop", bpm=150, rhythm=True,
         caption="rage beat, huge distorted supersaw synth lead, hard 808, energetic hi-hats, futuristic hyper energy",
         clap="rage trap beat with loud distorted synth leads"),
    dict(name="plugg", pat=r"\bplugg\b|pluggnb|\bjerk\b", family="hiphop", bpm=150, rhythm=True,
         caption="plugg beat, dreamy bell synth melody, soft 808, bouncy sparse hi-hats, airy pads",
         clap="plugg beat with dreamy bells and soft 808"),
    dict(name="g-funk", pat=r"\bg-?\s*funk\b|(?<!modern)(?<!modern )west\s*coast", family="hiphop", bpm=92, rhythm=True,
         caption="90s west coast g-funk, high whiny portamento synth lead, deep funky bassline, laid-back groove, smooth electric piano chords",
         clap="g-funk west coast hip hop with whiny synth lead"),
    dict(name="boom bap", pat=r"boom\s*-?\s*bap|90s\s*hip\s*-?\s*hop|golden\s*era", family="hiphop", bpm=90, rhythm=True,
         caption="90s boom bap hip hop, dusty punchy drum break, jazzy sampled chords, upright bass, vinyl crackle",
         clap="boom bap 90s hip hop beat with dusty drums"),
    dict(name="lo-fi", pat=r"\blo\s*-?\s*fi\b|chillhop", family="hiphop", bpm=82, rhythm=True,
         caption="lo-fi hip hop, mellow jazzy keys, soft dusty drums, warm vinyl texture, relaxed swing",
         clap="lo-fi chill hip hop with mellow keys"),
    dict(name="trap", pat=r"\btrap\b|jerseyclub|\bdetroit\b|\bmilwaukee\b", family="hiphop", bpm=140, rhythm=True,
         caption="modern trap beat, booming 808 bass, crisp rolling hi-hats, hard snappy snare, dark melodic loop",
         clap="trap music with 808 bass and rolling hi-hats"),
    dict(name="hip hop", pat=r"\brap\b|hip\s*-?\s*hop|modern\s*west\s*coast", family="hiphop", bpm=92, rhythm=True,
         caption="hard-hitting hip hop rap beat, punchy kick and snare, deep bass, catchy melodic loop, head-nodding groove, room for vocals",
         clap="hip hop rap beat"),
    # ---------------- electronic
    # ---------------- r&b / soul / funk / pop
    dict(name="r&b", pat=r"\br\s*(&|n|and)\s*b\b|\brnb\b|\bsoul\b", family="rnb", bpm=76, rhythm=True,
         caption="smooth r&b, warm electric piano, soft groove, lush chords, silky bass",
         clap="smooth r&b soul music"),
    # ---------------- rock / metal
    dict(name="pop", pat=r"\bpop\b(?!\s*-?\s*punk)", family="pop", bpm=110, rhythm=True,
         caption="modern pop instrumental, catchy synth hook, punchy drums, polished bright production",
         clap="pop music"),
    # ---------------- jazz / blues / classical / cinematic
    # ---------------- latin / caribbean / african
    # ---------------- middle east / north africa / turkey
    # ---------------- europe / folk / world
]

# default production target (no link): a clean modern mix - NOT a guess at MooNxShaDoOW's taste
PRODUCTION_TAIL = "wide stereo image, clear smooth top end, solid deep low end, punchy drums, clean professional mix"


def production_from_profile(p):
    """Production words that describe a reference song's measured mix (trackcheck.mix_profile)."""
    if not p:
        return PRODUCTION_TAIL
    w = []
    b, h, wd, pu = p.get("bass", .7), p.get("high", .02), p.get("width", .45), p.get("punch_db", 9.0)
    w.append("huge saturated bass dominating the low end" if b >= 0.88 else "heavy deep bass low end" if b >= 0.72 else "balanced low end")
    # never ask for muffled or mono: a dark/narrow YouTube upload must not turn into a dull, cheap-sounding beat
    w.append("warm but clear top end, crisp hi-hats" if h < 0.03 else "bright crisp top end")
    w.append("punchy centered low end with stereo pads and hi-hats" if wd < 0.3 else "wide stereo image")
    w.append("heavily compressed distorted loud texture" if pu < 7.5 else "very punchy dynamic drums" if pu > 10.5 else "punchy drums")
    if (p.get("lufs") or -14) > -9.5:
        w.append("loud aggressive master")
    w.append("professional mix")
    return ", ".join(w)


# Genres the Beat Lab doesn't make: asking for one gets a plain answer, not another genre's beat under its name.
# (A name that styles.py knows doesn't belong here.)
NOT_MADE = [
    "hard rock", "punk", "rock", "jazz", "french rap", "saudi shaabi", "khaleeji", "chanson", "eurodance", "italo disco", "schlager", "russian rap",
    "russian pop", "balkan", "darksynth", "vaporwave", "amapiano", "techno", "psytrance", "trance", "dubstep", "drum and bass", "uk garage",
    "future bass", "hardstyle", "disco", "ambient", "edm", "funk", "gospel", "k-pop", "hyperpop", "metalcore", "metal", "indie", "grunge", "blues",
    "bossa nova", "classical", "orchestral", "reggaeton", "salsa", "flamenco", "dancehall", "reggae", "afrobeats", "tarab", "yemeni", "iraqi",
    "egyptian shaabi", "mahraganat", "rai", "turkish", "arabic", "persian", "slavic folk", "celtic", "indian", "japanese", "chinese", "country",
    "acoustic",
]
