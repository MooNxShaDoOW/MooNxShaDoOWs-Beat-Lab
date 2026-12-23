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


# Genres REMOVED from the studio (MooNxShaDoOW 12/15: focus on what he raps on). Only their names + request words are kept,
# so a request for one gets a clear answer instead of a half-made beat. The full old list is in _backups.
REMOVED_GENRES = [
    # MooNxShaDoOW 17 Dec: the old AI engine (ACE) is retired - the studio plays only what its composer plays with real
    # instruments. These four needed ACE (no guitar band / jazz kit in the composer):
    ('hard rock', 'hard\\s*rock'),
    ('punk', '\\bpunk\\b|pop\\s*punk'),
    ('rock', '\\brock\\b'),
    ('jazz', '\\bjazz\\b|bebop'),
    ('french rap', 'french\\s*(rap|trap|drill|hip\\s*hop)|rap\\s*fran[cç]ais|\\bfr\\s*rap|afro\\s*trap'),
    ('jersey club', 'jersey\\s*club'),
    ('jazz rap', 'jazz\\s*rap|jazz\\s*hop'),
    ('latin trap', 'latin\\s*trap'),
    ('saudi shaabi', 'saudi\\s*(shaabi|sha3bi|folk)|سعودي\\s*شعبي|شعبي\\s*سعودي|samri|sameri|khabiti|ardah|ardha|mizmar\\s*saudi|عبدالله\\s*السالم|عزازي|فهد\\s*عبد\\s*المحسن|abdullah\\s*al\\s*-?\\s*salem|azazi|fahad\\s*abdul\\s*-?\\s*mohsen'),
    ('khaleeji', 'khaleeji|خليجي|gulf|saudi|emirati|kuwaiti'),
    ('chanson', 'chanson|musette|parisian|french\\s*(cafe|café|classic|song)'),
    ('eurodance', 'euro\\s*-?\\s*dance|90s\\s*dance|euro\\s*house|eurobeat'),
    ('italo disco', 'italo\\s*-?\\s*disco|\\bitalo\\b'),
    ('schlager', 'schlager|disco\\s*-?\\s*fox|volksmusik'),
    ('russian rap', 'russian\\s*(rap|trap|hip\\s*hop|drill)|русск\\w*\\s*рэп|ру\\s*рэп|\\bru\\s*rap'),
    ('russian pop', 'russian\\s*pop|\\bru\\s*pop|русск\\w*\\s*поп|estrada|эстрада'),
    ('balkan', 'balkan|turbo\\s*-?\\s*folk|gypsy\\s*brass|\\bromani\\b'),
    ('synthwave', 'synth\\s*wave|retro\\s*wave|outrun'),
    ('darksynth', 'dark\\s*synth|cyberpunk'),
    ('vaporwave', 'vapor\\s*wave'),
    ('deep house', 'deep\\s*house'),
    ('tech house', 'tech\\s*house'),
    ('afro house', 'afro\\s*house'),
    ('amapiano', 'amapiano|piano\\s*house'),
    ('house', '\\bhouse\\b'),
    ('techno', 'techno'),
    ('psytrance', 'psy\\s*trance|goa'),
    ('trance', 'trance'),
    ('dubstep', 'dub\\s*step|riddim|brostep'),
    ('drum and bass', 'drum\\s*(and|n|&)\\s*bass|\\bdnb\\b|jungle|liquid\\s*dnb'),
    ('uk garage', 'uk\\s*garage|2\\s*-?\\s*step|speed\\s*garage'),
    ('future bass', 'future\\s*bass'),
    ('hardstyle', 'hard\\s*style|hardcore|gabber'),
    ('disco', 'nu\\s*-?\\s*disco|\\bdisco\\b'),
    ('ambient', 'ambient|drone'),
    ('edm', '\\bedm\\b|big\\s*room|electro\\s*house|\\bdance\\b(?!hall)'),
    ('neo soul', 'neo\\s*-?\\s*soul'),
    ('funk', '(?<!g-)(?<!g )\\bfunk(y)?\\b'),
    ('gospel', 'gospel'),
    ('k-pop', 'k\\s*-?\\s*pop'),
    ('synthpop', 'synth\\s*-?\\s*pop|electro\\s*pop'),
    ('hyperpop', 'hyper\\s*pop'),
    ('metalcore', 'metal\\s*core|djent'),
    ('metal', '\\bmetal\\b|thrash'),
    ('indie', '\\bindie\\b|alt(ernative)?\\s*rock'),
    ('grunge', 'grunge'),
    ('blues', 'blues'),
    ('bossa nova', 'bossa'),
    ('classical', 'classical|piano\\s*solo|string\\s*quartet|baroque'),
    ('orchestral', 'orchestr|cinematic|epic|soundtrack|film\\s*score|trailer'),
    ('reggaeton', 'reggaet[oó]n|dembow'),
    ('salsa', 'salsa|cumbia|bachata|merengue'),
    ('flamenco', 'flamenco|spanish\\s*guitar'),
    ('dancehall', 'dancehall'),
    ('reggae', '\\breggae\\b|\\bdub\\b|\\bska\\b|roots\\s*reggae'),
    ('afrobeats', 'afro\\s*beats?|afro\\s*pop|naija'),
    ('tarab', '\\btarab\\b|طرب|takht|umm\\s*kulthum|kalthoum'),
    ('yemeni', "yemen|يمني|sanaani|san'ani|hadrami|qanbus"),
    ('iraqi', 'iraq|عراقي|chobi|choubi|khishba|joza'),
    ('egyptian shaabi', '(egyptian|masri|masry|مصري)\\s*(shaabi|sha3bi|شعبي)|شعبي\\s*مصري|\\bshaabi\\b|\\bsha3bi\\b|adaweya'),
    ('mahraganat', 'mahragan|مهرجان|electro\\s*shaabi'),
    ('rai', '\\bra[iï]\\b'),
    ('turkish', 'turk|anatolian|saz|baglama'),
    ('arabic', 'arab|عربي|oud|qanun|kanun|darbuka|oriental|maqam|middle\\s*east|ney\\b|buzuq'),
    ('persian', 'persian|iranian|santur|setar|tar\\b'),
    ('slavic folk', 'slavic|balalaika|accordion|russian|ukrain|bayan|domra|balkan'),
    ('celtic', 'celtic|irish|scottish|bagpipe'),
    ('indian', 'indian|bollywood|desi|sitar|tabla|bhangra|punjabi'),
    ('japanese', 'japan|koto|shamisen|city\\s*pop'),
    ('chinese', 'chinese|guzheng|erhu|pipa'),
    ('country', 'country|bluegrass|western|banjo|honky\\s*-?\\s*tonk|nashville|chris\\s*cagle|garth\\s*brooks'),
    ('acoustic', 'acoustic|folk\\b|singer\\s*songwriter|unplugged'),
]
