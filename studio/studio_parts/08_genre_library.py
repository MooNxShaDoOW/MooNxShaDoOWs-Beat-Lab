"""MooNxShaDoOW's Beat Lab - studio part 08: the genre library: reference songs, calibration, instrument guide, genre profiles.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
_PLACEHOLDER_SEEDS = {0, 1, 7, 42, 69, 123, 1234, 12345, 123456, 2024, 2025, 2026, 31337, 1337}

_LAST_CHECK = {}

def _check(mp3: str, stems_dir: str = "") -> dict:
    """Run the local self-check on a finished file; never fails the generation."""
    _stop_point()
    try:
        r = _tc.analyze_track(mp3, stems_dir if stems_dir and os.path.isdir(stems_dir) else None, ffmpeg=FFMPEG, ffprobe=FFPROBE)
    except Exception as e:
        r = {"name": os.path.basename(mp3), "error": f"check failed: {str(e)[-120:]}"}
    _LAST_CHECK.clear(); _LAST_CHECK.update(r)
    return r

_LAST_FILE = {"path": ""}
_LAST_SRC = {"path": ""}

# Well-known reference songs per genre (official audio is searched and MEASURED on MooNxShaDoOW's PC - nothing is copied).
# MooNxShaDoOW's own 'good example' links add to these; genres not listed here learn only from his examples.
GENRE_SEEDS = {"pop": ["Dua Lipa - Levitating", "The Weeknd - Save Your Tears", "Harry Styles - As It Was"],    # well-known songs per genre - at least 8 per genre (MooNxShaDoOW's rule); learning accepts up to 6:00 (Arabic 8:00, tarab 25:00)
    "trap": ['Future - Mask Off', 'Travis Scott - goosebumps', 'Metro Boomin - Superhero (Heroes & Villains)', 'Lil Baby - Drip Too Hard', 'Future - Life Is Good', 'Migos - Stir Fry', 'Young Thug - Digits', "Metro Boomin - Creepin'"],
    "drill": ['Pop Smoke - Dior', 'Pop Smoke - Welcome To The Party', 'Chief Keef - Love Sosa', 'Pop Smoke - Mood Swings', 'Fivio Foreign - Big Drip', 'Central Cee - Day In The Life', 'King Von - Crazy Story', 'Pop Smoke - Gatti'],
    "rage": ['Trippie Redd - Miss The Rage', 'Playboi Carti - Sky', 'Playboi Carti - Stop Breathing', 'Ken Carson - Rock N Roll', 'Playboi Carti - Vamp Anthem', 'Destroy Lonely - if looks could kill', 'Lil Uzi Vert - Just Wanna Rock', 'Yeat - Sorry Bout That'],
    "plugg": ['Playboi Carti - Magnolia', 'Playboi Carti - Location', 'Playboi Carti - wokeuplikethis*', 'Playboi Carti - Fell In Luv', 'Young Nudy - Mister'],
    "phonk": ["Kordhell - Murder In My Mind", "DVRST - Close Eyes", "INTERWORLD - METAMORPHOSIS"],
    "g-funk": ["Dr. Dre - Nuthin' But A G Thang", 'Warren G - Regulate', 'Snoop Dogg - Gin and Juice', "Snoop Dogg - Who Am I (What's My Name)?", 'Dr. Dre - Let Me Ride', 'Ice Cube - It Was A Good Day', 'Warren G - This D.J.', 'Dr. Dre - The Next Episode'],
    "boom bap": ['Gang Starr - Mass Appeal', 'Wu-Tang Clan - C.R.E.A.M.', 'A Tribe Called Quest - Scenario', 'Gang Starr - Full Clip', 'A Tribe Called Quest - Check The Rhime', 'Big L - Put It On', 'Black Star - Definition', 'Mobb Deep - Survival Of The Fittest'],
    "hip hop": ['Dr. Dre - The Next Episode', 'Kendrick Lamar - HUMBLE.', 'Kendrick Lamar - DNA.', "Drake - God's Plan", 'J. Cole - MIDDLE CHILD', '50 Cent - In Da Club', 'Drake - Nonstop', 'Travis Scott - HIGHEST IN THE ROOM'],
    "r&b": ["SZA - Kill Bill", "Frank Ocean - Thinkin Bout You", "SZA - Snooze"],
    "hard rock": ["AC/DC - Back In Black", "AC/DC - Highway to Hell", "Bon Jovi - Livin' On A Prayer"],
    "rock": ["Foo Fighters - Everlong", "The White Stripes - Seven Nation Army", "Arctic Monkeys - R U Mine?"],
    # MooNxShaDoOW's own styles (Arabic / Khaleeji / Slavic folk fusions) + genres from his requests (jazz, lo-fi, deep house)
    # Arabic sub-genres: only songs I'm sure of - MooNxShaDoOW adds the rest with 'add <link> to the <genre> references'
    # MooNxShaDoOW's picks (top song of each)
    # US country (MooNxShaDoOW asked for the Chris Cagle style)
    # Russian / French / European
    
    "jazz": ["Louis Armstrong - What A Wonderful World", "Frank Sinatra - Fly Me To The Moon", "Nina Simone - Feeling Good",
             "Norah Jones - Don't Know Why", "Chet Baker - My Funny Valentine", "Ella Fitzgerald - Dream A Little Dream Of Me"],
    "lo-fi": ["Nujabes - Feather", "Nujabes - Aruarian Dance", "Tomppabeats - Monday Loop", "potsu - I'm Closing My Eyes"],
}


# when LEARNING a genre: how long a song may be (only measurements are kept). Arabic songs often run 5-7 min, classic
# tarab 10-40 min - the 6:00 default search limit would reject most of them.
LEARN_MAX_SEC = {}   # everything else: the 6:00 default (Arabic genres 8:00)

# every genre: at least 8 well-known songs (MooNxShaDoOW's rule). Arabic sub-genres are searched by their best-known artists.
SEED_ADD = {"pop": ["Dua Lipa - Levitating", "Taylor Swift - Shake It Off", "Ed Sheeran - Shape Of You", "Harry Styles - As It Was",
            "Billie Eilish - bad guy", "Katy Perry - Roar", "Ariana Grande - 7 rings", "The Weeknd - Save Your Tears"], 
    "plugg": ["Playboi Carti - Magnolia", "Playboi Carti - Location", "Pi'erre Bourne - Poof", "Playboi Carti - wokeuplikethis"],
    "phonk": ["Kordhell - Murder In My Mind", "DVRST - Close Eyes", "INTERWORLD - METAMORPHOSIS", "PlayaPhonk - PHONKY TOWN",
              "Kaito Shoma - Scary Garry"],
    "r&b": ["SZA - Kill Bill", "Usher - U Got It Bad", "Beyoncé - Crazy In Love", "Alicia Keys - If I Ain't Got You",
            "Chris Brown - Under The Influence", "Daniel Caesar - Best Part", "Ne-Yo - So Sick"],
    "hard rock": ["AC/DC - Back In Black", "Bon Jovi - Livin' On A Prayer", "Aerosmith - Walk This Way", "Van Halen - Panama",
                  "AC/DC - Highway To Hell", "Kiss - Rock And Roll All Nite", "Def Leppard - Pour Some Sugar On Me"],
    "rock": ["Queen - We Will Rock You", "The White Stripes - Seven Nation Army", "Foo Fighters - Everlong",
             "The Killers - Mr. Brightside", "Imagine Dragons - Believer", "Linkin Park - Numb", "Red Hot Chili Peppers - Can't Stop"],
    
    
    "jazz": ["Duke Ellington - Take The A Train", "Billie Holiday - Summertime", "Nat King Cole - L-O-V-E"],
    "lo-fi": ["Nujabes - Reflection Eternal", "J Dilla - Don't Cry", "idealism - controlla", "Jinsang - Affection"],
}
for _g, _more in {"plugg": ["Lil Uzi Vert - Sauce It Up", "Playboi Carti - Flatbed Freestyle"],
                  "phonk": ["Ghostface Playa - Why Not", "Pharmacist - Kerosene", "MoonDeity - NEON BLADE", "KSLV Noh - Override"],
                  }.items():
    SEED_ADD[_g] = SEED_ADD.get(_g, []) + _more
for _g, _more in {   # replacements for picks the outlier check left out or that failed (15:56 check)
        "plugg": ["SoFaygo - Knock Knock", "Pi'erre Bourne - Ballin"],
        "hard rock": ["Scorpions - Rock You Like A Hurricane", "Guns N' Roses - Sweet Child O' Mine", "Motörhead - Ace Of Spades"],
        "rock": ["Nirvana - Come As You Are", "The Rolling Stones - (I Can't Get No) Satisfaction"],
        
        "lo-fi": ["Kudasai - The Girl I Haven't Met"],
}.items():
    SEED_ADD[_g] = SEED_ADD.get(_g, []) + _more
for _g, _extra in SEED_ADD.items():
    GENRE_SEEDS[_g] = list(dict.fromkeys(GENRE_SEEDS.get(_g, []) + _extra))
GENRE_LIB_FILE = os.path.join(LOG_DIR, "genre_library.json")
_CALIB = {"running": False, "done": [], "todo": [], "errors": [], "songs_total": 0, "songs_done": 0, "t0": 0.0}


def _genre_lib() -> dict:
    try:
        return _json.load(open(GENRE_LIB_FILE, encoding="utf-8")) if os.path.exists(GENRE_LIB_FILE) else {}
    except Exception:
        return {}


def _good(v) -> list:
    """A genre's usable reference songs: not a duplicate upload, not an outlier that sounds nothing like the genre."""
    return [r for r in ((v or {}).get("refs") or []) if not r.get("skip") and not r.get("outlier")]


def _flag_outliers(lib: dict, genre: str) -> list:
    """Once a genre has 5+ songs: a song whose own genre isn't among the 8 closest genres to it (the genre measured
    WITHOUT that song) sounds nothing like the rest - a wrong upload or a wrong pick. It stays listed but doesn't shape
    the genre. Returns the flagged song names."""
    def unit(x):
        x = np.asarray(x, dtype=np.float64)
        return x / (np.linalg.norm(x) + 1e-9)
    refs = [r for r in ((lib.get(genre) or {}).get("refs") or []) if r.get("emb") and not r.get("skip")]
    if len(refs) < 5:
        return []
    cents = {}
    for g, v in lib.items():
        E = [unit(r["emb"]) for r in _good(v) if r.get("emb")]
        if len(E) >= 2 and g != genre:
            cents[g] = unit(np.mean(E, axis=0))
    own, rank = {}, {}
    for idx, r in enumerate(refs):
        others = [unit(x["emb"]) for x in refs if x is not r]
        e = unit(r["emb"])
        if len(e) != len(others[0]):
            continue
        own[idx] = float(e @ unit(np.mean(others, axis=0)))
        rank[idx] = 1 + sum(1 for c in cents.values() if len(c) == len(e) and float(e @ c) > own[idx])
    if len(own) < 5:
        return []
    vals = np.array(list(own.values()))
    med, mad = float(np.median(vals)), float(np.median(np.abs(vals - np.median(vals))))
    flagged = []
    for idx, r in enumerate(refs):
        if idx not in own:
            continue
        # far less like its genre-mates than they are like each other, AND closer to 2+ other genres
        r["outlier"] = bool(own[idx] < med - max(0.08, 3.0 * mad) and rank[idx] > 2)
        if r["outlier"]:
            flagged.append(f"{r.get('q')} (closeness {own[idx]:.2f} vs {med:.2f} for the rest)")
    return flagged


def _calibrate_genre(genre: str) -> int:
    """Measure the genre's reference songs: sound fingerprint, tempo, tone, width, punch, loudness, tone curve."""
    lib = _genre_lib()
    def _tkey(t):   # title key that keeps Arabic/Cyrillic letters (ASCII-only keys made every Arabic title look the same)
        return re.sub(r"[\W_]+", " ", str(t or "").lower()).strip()
    # undo false duplicates from the old ASCII-only check: re-learn them
    refs = [r for r in list((lib.get(genre) or {}).get("refs") or []) if not (r.get("skip") and not r.get("src") and
                                                                            (len(_tkey(r.get("title")).replace(" ", "")) < 8 or r.get("title") == r.get("q")))]
    have = {r.get("q") for r in refs}
    for q in GENRE_SEEDS.get(genre, []):
        if q in have:
            continue
        _CALIB["songs_done"] = _CALIB.get("songs_done", 0) + 1   # progress for the status (fetched or failed)
        try:
            path, title = _download_yt_audio(q, trim_intro=False, song_check=False, max_sec=LEARN_MAX_SEC.get(genre, 0)
                                             or (480 if _gs_fam(genre) == "middle-east" else 0))
            src_ = os.path.basename(str(path))
            same_file = any(r.get("src") == src_ for r in refs)
            tk = _tkey(title)
            same_title = len(tk.replace(" ", "")) >= 8 and any(_tkey(r.get("title")) == tk for r in refs)
            if same_file or same_title:   # two searches found the same upload - learn it once
                refs.append({"q": q, "title": str(title)[:90], "skip": True, "src": src_})
                continue
            ref_ = _measure_ref(path, q, title)
            ref_["src"] = src_
            refs.append(ref_)
        except Exception as e:
            _CALIB["errors"].append(f"{q}: {str(e)[-60:]}")
    if refs:
        lib = _genre_lib()   # re-read: a song MooNxShaDoOW added meanwhile must not be lost
        mine = [r for r in (lib.get(genre) or {}).get("refs") or [] if r.get("q") not in {x.get("q") for x in refs}]
        lib[genre] = {"refs": refs + mine, "t": int(time.time())}
        try:
            fl_ = _flag_outliers(lib, genre)
            if fl_:
                _CALIB["errors"].append(f"{genre}: left out {len(fl_)} song(s) that don't sound like {genre}")
        except Exception:
            pass
        try:
            _json.dump(lib, open(GENRE_LIB_FILE, "w", encoding="utf-8"))
        except Exception:
            pass
    return len(refs)


# Apple Music catalogue genres -> the studio's genre family
CATALOG_FAMILY = {"pop": "pop", "k-pop": "pop", "dance pop": "pop", "french pop": "pop", "hip-hop/rap": "hiphop", "hip-hop": "hiphop", "rap": "hiphop", "trap": "hiphop", "drill": "hiphop",
                  "r&b/soul": "rnb", "r&b": "rnb", "soul": "rnb", "neo-soul": "rnb", "contemporary r&b": "rnb",
                  
                  "rock": "rock", "hard rock": "rock", "metal": "rock", "alternative": "rock", "heavy metal": "rock",
                  "punk": "rock", 
                  "jazz": "jazz", "vocal jazz": "jazz", "contemporary jazz": "jazz", "blues": "jazz",
                  "lo-fi": "hiphop", "chillhop": "hiphop", 
                  
                  "russian rap": "hiphop", "french rap": "hiphop",
                  }


def _catalog_genre(artist: str, track: str) -> str:
    """The song's genre as the Apple Music catalogue files it (e.g. 'Hip-Hop/Rap', 'Reggae')."""
    try:
        q = _uparse.quote(f"{artist} {track}")
        for store in ("", "&country=sa"):
            for r_ in (_web_json(f"https://itunes.apple.com/search?term={q}&entity=song&limit=10{store}") or {}).get("results", []):
                if _title_match(track, r_.get("trackName", "")) and _norm_words(artist).split()[:1] and \
                        _norm_words(artist).split()[0] in _norm_words(r_.get("artistName", "")):
                    return str(r_.get("primaryGenreName") or "")
    except Exception:
        pass
    return ""


def _library_genre_rank(emb) -> list:
    """The team's ear: which genre's reference songs this sound is closest to, best first [(genre, closeness)]."""
    if emb is None:
        return []
    e = np.asarray(emb, dtype=np.float64)
    e = e / (np.linalg.norm(e) + 1e-9)
    out = []
    for g, v in _genre_lib().items():
        E = [np.asarray(_ref_emb(r), dtype=np.float64) for r in _good(v)
             if _ref_emb(r) and len(_ref_emb(r)) == len(e)]
        if len(E) >= 2:
            c = np.mean([x / (np.linalg.norm(x) + 1e-9) for x in E], axis=0)
            out.append((g, float(e @ (c / (np.linalg.norm(c) + 1e-9)))))
    return sorted(out, key=lambda x: -x[1])


def _measure_ref(path: str, q: str, title: str) -> dict:
    """Everything the library keeps about one reference song (numbers only - no audio is kept)."""
    prof = _tc.mix_profile(path, FFMPEG)
    b_, st_ = _tc._tempo(_tc._onset(_tc._decode(path, ffmpeg=FFMPEG, seconds=120)))
    e_ = _cr.embed_audio(path, FFMPEG) if _cr is not None else None
    return {"q": q, "title": str(title)[:90], "bpm": round(float(b_), 1), "steady": round(float(st_), 2),
            "profile": {k: round(float(v), 4) for k, v in prof.items() if k in ("bass", "high", "width", "lufs", "punch_db", "movement_db")},
            "curve": _tc.spectral_curve(path, FFMPEG),
            "emb": [round(float(v), 4) for v in e_] if e_ is not None else None,
            "instruments": _instr_from_emb(e_) if e_ is not None else {}}


_NOT_OFFICIAL_ANY = re.compile(r"(?i)\b(remix|rmx|bootleg|mashup|sped\s*up|slowed|nightcore|8d audio|karaoke|bass\s*boosted|"
                                r"type\s*beat|1\s*hour)\b")
_NOT_OFFICIAL_TAG = re.compile(r"(?i)\b(flip|rework|refix|vip|cover|reverb|live|acoustic|instrumental|version|edit|loop|remaster(ed)?\s+live)\b")


class _NotOfficial:
    """Version words: unmistakable ones count anywhere; ordinary words ('Live Your Life', 'Cover Me') only in (...)/[...]/after |."""
    @staticmethod
    def search(t: str):
        t = str(t or "")
        tags = " ".join(re.findall(r"\(([^)]*)\)|\[([^\]]*)\]", t) and [" ".join(x) for x in re.findall(r"\(([^)]*)\)|\[([^\]]*)\]", t)]) \
            + " " + " ".join(t.split("|")[1:])
        return _NOT_OFFICIAL_ANY.search(t) or _NOT_OFFICIAL_TAG.search(tags)


_NOT_OFFICIAL = _NotOfficial()


# GROOVE: each genre's rhythm, stated firmly right after its instruments in the prompt so a take can't slide into another
# genre's groove (a khaleeji take drifted into a reggae one-drop). Positive words only - naming what NOT to play makes
# the engine add it. Time feel + drum pattern, the way a producer briefs a session drummer.
GENRE_GROOVE = {"pop": "punchy straight backbeat, snare on 2 and 4", 
    
    "drill": "half-time drill groove, sliding 808, skippy triplet hi-hats, snare on beat 3",
    "phonk": "half-time memphis groove, cowbell on the offbeats, punchy kicks",
    "rage": "half-time trap bounce, fast hi-hat rolls, heavy 808 hits",
    "plugg": "bouncy half-time plugg groove, sparse hi-hats",
    "g-funk": "laid-back swung west coast backbeat, kick and snare on 2 and 4",
    "boom bap": "swung boom bap backbeat, kick on 1, snare on 2 and 4",
    "lo-fi": "lazy swung boom bap backbeat, soft kick and snare",
    
    "trap": "half-time trap groove, snare on beat 3, rolling hi-hats",
    "hip hop": "head-nod hip hop backbeat, snare on 2 and 4",
    "r&b": "slow laid-back r&b groove, snappy snare and finger snaps",
    "punk": "fast driving 8th-note beat, snare on 2 and 4",
    "hard rock": "driving straight rock beat, kick on 1 and 3, snare on 2 and 4",
    "rock": "driving straight rock beat, snare on 2 and 4",
    "jazz": "swing feel, ride cymbal swing pattern, walking bass",
    
}


def _add_groove(text: str, genre: str, after: int = 1) -> tuple:
    """Put the genre's groove into a prompt right after its first `after` comma-parts (the genre + its instruments).
    Skipped when the prompt already states it. Returns (new text, groove or '')."""
    gv = GENRE_GROOVE.get(genre or "", "")
    if gv and _gs_fam(genre or "") in MELODIC_FAMILIES and "up front" not in gv:
        gv += ", lead instruments up front, clear hand percussion"   # oud/claps were 'barely noticeable' (MooNxShaDoOW 12/15)
    if not gv or gv.lower() in text.lower():
        return text, ""
    parts = [p_ for p_ in text.split(", ")]
    k = max(1, min(after, len(parts)))
    return ", ".join(parts[:k] + [gv] + parts[k:]), gv


def _add_reference(url: str, genre: str = "", force: bool = False) -> str:
    """MooNxShaDoOW's link -> a reference song of a genre, after the team confirms: (1) it's the OFFICIAL song (catalogues know it,
    not a remix/cover/live/edit; the official audio is used, not the music video's extras), (2) its genre (catalogue +
    the team's ear agree), (3) its instruments (heard on the backing, vocals removed). Then it joins the genre's profile."""
    L = []
    info = _yt_info(url) or {}
    title = str(info.get("title") or "")
    if not title:
        return "NOT ADDED: couldn't open that link"
    artist, track = _identify_song(info)
    L.append(f"ADD TO GENRE LIBRARY: {title}")
    # 1) official song?
    if _NOT_OFFICIAL.search(title) or _NOT_OFFICIAL.search(str(track)):
        return "\n".join(L + ["  NOT ADDED: this is a remix / cover / live / edited version, not the official song.",
                               "  (to learn how it changes the original, send it as an example: '<link> good swap example')"])
    if not artist or not track:
        return "\n".join(L + ["  NOT ADDED: couldn't tell the artist and song from this upload"])
    q = f"{artist} - {track}"
    sec, src = _official_length(artist, track)
    if not sec:   # e.g. 'Rashed Al Majid - Al Mosafer (راشد الماجد - المسافر)': try the original-script name too
        alt = re.search(r"([^\x00-\x7F][^-–|()\[\]]*?)\s+[-–]\s+([^-–|()\[\]]*[^\x00-\x7F][^-–|()\[\]]*)", title)
        if alt:
            sec, src = _official_length(alt.group(1).strip(), alt.group(2).strip())
            if sec:
                artist, track = alt.group(1).strip(), alt.group(2).strip()
                q = f"{artist} - {track}"
    if not sec and not force:
        return "\n".join(L + [f"  NOT ADDED: '{q}' couldn't be confirmed as an official release (Apple Music / Deezer / "
                               "MusicBrainz don't list it). Say 'add anyway' if you're sure."])
    L.append(f"  official song: {q}" + (f" - {int(sec) // 60}:{int(sec) % 60:02d} per {', '.join(src)}" if sec else " (not in catalogues - added because you said so)"))
    lib = _genre_lib()
    for g_, v_ in lib.items():
        if any(_norm_words(r.get("q", "")) == _norm_words(q) for r in (v_.get("refs") or [])):
            return "\n".join(L + [f"  already in the library ({g_}) - nothing to add"])
    _RESEARCH["notes"] = []
    path, _t = _download_yt_audio(url, trim_intro=False, song_check=True)   # the song itself, not the video's intro/skits
    for n_ in _RESEARCH.get("notes") or []:
        L.append("  " + n_)
    # 2) genre: catalogue + web genres + the team's ear must agree
    cat = _catalog_genre(artist, track)
    cat_fam = CATALOG_FAMILY.get(cat.lower(), "") if cat else ""
    try:
        web, web_src = _web_genres(q, url)
    except Exception:
        web, web_src = [], ""
    e_ = _cr.embed_audio(path, FFMPEG) if _cr is not None else None
    rank = _library_genre_rank(e_)
    ear = [g for g, _ in rank]
    target = genre if genre in GENRE_SEEDS else ""
    if not target:   # no genre named: the ear's best match that the catalogue/web agree with
        target = next((g for g in ear[:3] if (cat_fam and _gs_fam(g) == cat_fam) or g in web), ear[0] if ear else "")
    fam_t = _gs_fam(target)
    cat_ok = bool(cat_fam) and cat_fam == fam_t or target in web or any(_gs_fam(w) == fam_t for w in web[:2])
    pos = ear.index(target) + 1 if target in ear else 99
    ear_ok = pos <= 3 or (ear and _gs_fam(ear[0]) == fam_t and pos <= 6)
    no_cat = not cat_fam and not web
    L.append(f"  genre check for {target}: catalogue says {cat or 'nothing'}" + (f", web says {', '.join(web[:3])}" if web else "")
             + (f"; the team's ear puts it closest to {', '.join(f'{g} ({c:.2f})' for g, c in rank[:3])}" if rank else ""))
    n_t = len(_good(_genre_lib().get(target)))
    small = n_t < 2   # the ear can't judge a genre it hasn't learned yet (e.g. a new Arabic sub-genre)
    if small:
        ear_ok = not ear or _gs_fam(ear[0]) == fam_t or any(_gs_fam(g) == fam_t for g in ear[:3])
        L.append(f"  {target} is new to the library ({n_t} song(s)) - the catalogue + the ear's genre family decide; "
                 "the ear learns this sub-genre from the songs you add")
    confirmed = (cat_ok and ear_ok) or (no_cat and pos <= 2)
    if not confirmed and not force:
        why = ("the catalogue files it as " + cat if cat_fam and cat_fam != fam_t else "") or \
              ((f"the team's ear hears {ear[0]}, not {target}" if small and ear else f"the team's ear doesn't hear {target} (it ranks {target} #{pos})")
               if not ear_ok else "not enough evidence")
        return "\n".join(L + [f"  NOT ADDED: couldn't confirm it as {target} - {why}.",
                               f"  Say 'add anyway as <genre>' if you're sure."])
    if not target:
        return "\n".join(L + ["  NOT ADDED: no genre could be confirmed - say which genre it is"])
    # 3) measure + instruments (on the backing: the voice isn't an instrument)
    ref = _measure_ref(path, q, title)
    try:
        with GPU_LOCK:
            back = _build_clean_ref_and_analyze(path).get("reference_audio_path") or ""
        if back and os.path.exists(back) and _cr is not None:
            _instr_base()
            ins_b = _cr.instruments_of(back, FFMPEG)
            if ins_b:
                ref["instruments"] = ins_b
    except Exception as e:
        _warn(f"backing-track instrument check skipped ({str(e)[-60:]})")
    ref.update(added_by="user", url=url, catalog_genre=cat, official_sec=sec, t=int(time.time()))
    lib = _genre_lib()
    lib.setdefault(target, {"refs": [], "t": int(time.time())})["refs"].append(ref)
    try:
        _json.dump(lib, open(GENRE_LIB_FILE, "w", encoding="utf-8"))
    except Exception as e:
        return "\n".join(L + [f"  ERROR: couldn't save the library ({e})"])
    ins = [k for k in (ref.get("instruments") or {}) if k not in VOICE_LIKE]
    L.append(f"  ADDED to {target} (now {len(lib[target]['refs'])} reference songs)" + ((" - confirmed by catalogue + ear" if (confirmed and not no_cat) else " - confirmed by the ear (no catalogue genre)"
                                                                       if confirmed else " - added because you said so")))
    L.append(f"  measured: {ref['bpm']:.0f} BPM, {ref['profile'].get('bass', 0) * 100:.0f}% bass, {ref['profile'].get('high', 0) * 100:.1f}% highs, "
             f"width {ref['profile'].get('width', 0):.2f}")
    if ins:
        L.append("  instruments heard (vocals removed): " + ", ".join(ins[:6]))
    pal = _genre_instruments(target)
    L.append(f"  {target} instrument list now: " + ", ".join(d["name"] for d in pal))
    return "\n".join(L)


def _songs_to_learn(genres: list) -> int:
    lib = _genre_lib()
    return sum(len(set(GENRE_SEEDS.get(g, [])) - {r.get("q") for r in ((lib.get(g) or {}).get("refs") or [])
                                                   if r.get("src") or not r.get("skip")}) for g in genres)


def _calibrate_in_background(genres: list) -> None:
    if _CALIB["running"]:
        new_ = [g for g in genres if g not in _CALIB["todo"]]
        _CALIB["todo"] += new_
        _CALIB["songs_total"] += _songs_to_learn(new_)
        return
    _CALIB.update(running=True, todo=list(genres), done=[], errors=[], songs_done=0, t0=time.time(),
                  songs_total=_songs_to_learn(genres))
    def run():
        try:
            while _CALIB["todo"]:
                g = _CALIB["todo"].pop(0)
                n_ = _calibrate_genre(g)
                _CALIB["done"].append(f"{g} ({n_} song{'s' if n_ != 1 else ''})")
        finally:
            _CALIB["running"] = False
    threading.Thread(target=run, daemon=True).start()


def _genre_library_status(start: bool = True) -> str:
    lib = _genre_lib()
    def _false_dup(r):   # marked 'duplicate' by the old ASCII-only title check - must be learned again
        t_ = re.sub(r"[\W_]+", "", str(r.get("title") or "").lower())
        return bool(r.get("skip") and not r.get("src") and (len(t_) < 8 or r.get("title") == r.get("q")))
    have_q = {g: {r.get("q") for r in (v.get("refs") or []) if not _false_dup(r)} for g, v in lib.items()}
    missing = [g for g in GENRE_SEEDS if set(GENRE_SEEDS[g]) - have_q.get(g, set())]
    if start and missing and not _CALIB["running"]:
        _calibrate_in_background(missing)
    L = [f"GENRE LIBRARY: {len(lib)} genre(s) learned from real songs" + (f" - {', '.join(sorted(lib))}" if lib else "")]
    if _CALIB["running"] or _CALIB["todo"]:
        tot_, done_ = max(1, _CALIB.get("songs_total") or 1), min(_CALIB.get("songs_done", 0), _CALIB.get("songs_total") or 0)
        el_ = time.time() - (_CALIB.get("t0") or time.time())
        per_ = el_ / done_ if done_ >= 3 else 20.0   # measured pace once a few songs are done (~20 s each by default)
        left_s = (tot_ - done_) * per_
        L.append(f"  learning now in the background: {done_} of {tot_} songs done, {len(_CALIB['todo']) + 1} genre(s) left - "
                 f"about {max(1, round(left_s / 60))} min to go, done around {_clock(time.time() + left_s)} "
                 f"(started {_clock(_CALIB.get('t0'))}). Just finished: {', '.join(_CALIB['done'][-3:]) or 'starting'}. "
                 "Making beats meanwhile is fine.")
    if _CALIB["errors"]:
        L.append("  couldn't fetch: " + "; ".join(_CALIB["errors"][-3:]))
    for g in GENRE_SEEDS:
        core = _genre_instruments(g)
        if core:
            L.append(f"  {g} instruments: " + ", ".join(d["name"] + (f" {d['share'] * 100:.0f}%" if d["share"] else "") for d in core))
    ex = [d.get("target_genre") for d in (_json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else [])]
    if ex:
        L.append(f"  plus your own examples: {', '.join(sorted(set(x for x in ex if x)))}")
    return "\n".join(L)


# What makes each instrument special in each core genre - producer knowledge gathered from production guides
# (Native Instruments, MusicRadar, Splice, Wikipedia, Sweetwater, emastered, Violet Recording, MusicProductionWiki),
# written as short prompt phrases. "sig": the genre's signature parts - always kept, even if the library missed them.
INSTRUMENT_GUIDE = {"pop": {"synth pad": ("bright polished pads", True), "piano": ("catchy piano chords", False),
            "synth lead": ("hooky synth lead", False), "claps": ("tight claps and snaps", True),
            "acoustic guitar": ("bright acoustic guitar", False), "plucks": ("plucky synths", False),
            "sub bass": ("clean punchy sub bass", True), "strings": ("lush strings", False)}, 
    "trap": {"808 bass": ("long-decay 808 bass playing the bassline, pitched notes, occasional slides", True),
             "trap hi-hats": ("skittering closed hi-hats with 1/32 rolls and triplet bursts", True),
             "claps": ("snappy clap layered on the snare, half-time backbeat on beat 3", True),
             "piano": ("dark minor-key piano kept out of the low end", False),
             "bells": ("eerie bell melody", False), "synth pad": ("dark atmospheric pad", False),
             "strings": ("cinematic minor strings", False), "choir": ("haunting choir layer", False)},
    "drill": {"808 bass": ("sliding 808 bassline that glides between notes, the slides answer the hat gaps", True),
              "drill drums": ("skippy syncopated drill hi-hats on a tresillo bounce, late second snare", True),
              "piano": ("sparse dark minor piano melody", False), "strings": ("ominous staccato strings", False),
              "choir": ("menacing choir", False), "bells": ("cold bell melody", False),
              "synth pad": ("eerie pad", False)},
    "rage": {"distorted synth": ("bright detuned supersaw lead, stereo-wide, EDM-style, played as the hook", True),
             "808 bass": ("heavily distorted clipping 808 used like a lead instrument", True),
             "trap hi-hats": ("fast rolling hi-hats", True), "synth lead": ("arpeggiated synth lead", False),
             "bells": ("glassy bell hits", False), "plucks": ("video-game style plucks", False)},
    "plugg": {"bells": ("airy chime and bell melody, dreamy and bouncy", True),
              "synth pad": ("soft spacey pads", True), "808 bass": ("round melodic 808 with gentle glides", True),
              "trap hi-hats": ("light bouncy hi-hats with sparse rolls", False), "plucks": ("plucky toy-like synths", False),
              "synth lead": ("simple catchy synth lead", False)},
    "g-funk": {"whistle synth": ("high-pitched portamento sine whistle lead with vibrato, call-and-response", True),
               "synth bass": ("deep rubbery Moog-style funk bass, melodic and grooving", True),
               "drum machine": ("laid-back swinging drum machine, heavy snare, behind-the-beat", True),
               "electric piano": ("glossy Rhodes chords", False), "talkbox": ("talkbox hook color", False),
               "claps": ("hand claps on the backbeat", False), "clean electric guitar": ("wah funk guitar licks", False),
               "synth pad": ("lush P-Funk style pads", False)},
    "boom bap": {"sampled breakbeat": ("crunchy hard-hitting sampled kick and snare, 1/16 swing, SP-1200/MPC grit", True),
                 "vinyl samples": ("chopped jazz or soul sample loop with vinyl crackle", True),
                 "bass guitar": ("smooth walking bass line under the sample", True),
                 "piano": ("jazzy piano chops", False), "electric piano": ("mellow Rhodes chords", False),
                 "scratches": ("turntable scratches on the hook", False), "brass": ("dusty horn stabs", False),
                 "upright bass": ("upright jazz bass", False)},
    "hip hop": {"808 bass": ("deep punchy 808 bass", True), "claps": ("tight snare and clap backbeat", True),
                "piano": ("melodic piano chords", False), "synth pad": ("warm pads", False),
                "trap hi-hats": ("crisp modern hi-hats", False), "strings": ("lush strings", False),
                "vinyl samples": ("soulful sample", False)},
    "phonk": {"cowbell": ("detuned distorted 808 cowbell playing the lead melody", True),
              "808 bass": ("loud distorted 808 bass with pitch slides", True),
              "vocal chops": ("pitched-down chopped Memphis-style vocal fragments used as percussion", True),
              "trap hi-hats": ("fast hi-hats with triplet snare rolls", False),
              "vinyl samples": ("lo-fi tape hiss and grit", False), "synth pad": ("dark eerie pad", False),
              "piano": ("minor piano figure", False)},
    "r&b": {"electric piano": ("smooth electric piano chords with extended harmony", True),
            "808 bass": ("soft round 808 or sub bass", True), "synth pad": ("lush airy pads", True),
            "trap hi-hats": ("gentle crisp hi-hats with light rolls", False), "clean electric guitar": ("clean chorus guitar licks", False),
            "strings": ("soft strings", False), "claps": ("finger snaps and claps on the backbeat", False)},
    "hard rock": {"distorted guitar": ("crunchy overdriven power-chord riffs", True),
                  "rock drums": ("hard-hitting live rock drums with crash cymbals", True),
                  "bass guitar": ("driving picked bass guitar", True), "organ": ("gritty Hammond organ", False),
                  "piano": ("pounding piano", False)},
    "rock": {"distorted guitar": ("overdriven rhythm guitars", True), "rock drums": ("live rock drum kit", True),
             "bass guitar": ("solid bass guitar", True), "clean electric guitar": ("clean arpeggiated guitar", False),
             "acoustic guitar": ("strummed acoustic guitar", False), "piano": ("piano chords", False),
             "organ": ("organ", False)},
}
INSTRUMENT_GUIDE.update({
    
    
    "jazz": {"upright bass": ("walking upright bass", True), "jazz drums": ("brushed jazz drums, swinging ride cymbal", True),
             "piano": ("jazz piano comping with extended chords", True), "saxophone": ("expressive saxophone lines", False),
             "brass": ("muted trumpet", False), "strings": ("lush string arrangement", False),
             "clean electric guitar": ("warm hollow-body jazz guitar", False)},
    "lo-fi": {"electric piano": ("mellow jazzy Rhodes chords", True),
              "sampled breakbeat": ("soft dusty swung drums with a lazy snare", True),
              "vinyl samples": ("vinyl crackle and warm tape texture", True), "bass guitar": ("warm round bass", False),
              "piano": ("soft muffled piano", False), "clean electric guitar": ("clean jazzy guitar licks", False),
              "synth pad": ("soft warm pad", False)},
})

# extra parts producers really use in these genres - confirmed by the calibrated ear on the reference songs (14:41 check)
for _g, _extra in {"pop": {"synth stabs": "pop synth stabs", "electric piano": "electric piano chords", "congas": "light latin percussion"}, 
    "trap": {"sub bass": "clean deep sub bass under the 808", "cowbell": "808 cowbell accents"},
    "drill": {"trap hi-hats": "fast hi-hat rolls between the skippy pattern", "distorted synth": "dark gritty synth"},
    "rage": {"cowbell": "bright cowbell hits"},
    "plugg": {"piano": "soft dreamy keys", "cowbell": "soft cowbell bounce"},
    "phonk": {"reese bass": "gritty distorted bass", "distorted synth": "dark distorted synth",
              "sampled breakbeat": "dusty Memphis drum break", "scratches": "tape-style scratches"},
    "g-funk": {"sampled breakbeat": "sampled funk drum break", "scratches": "turntable scratches"},
    "boom bap": {"drum machine": "MPC / SP-1200 programmed drums with swing"},
    "hip hop": {"plucks": "plucked synth melody", "cowbell": "cowbell accents"},
    "r&b": {"organ": "soft organ", "sub bass": "smooth sub bass", "synth stabs": "light synth stabs"},
    "hard rock": {"gated drums": "big room-reverb drums", "clean electric guitar": "clean guitar breaks", "live drums": "live drum kit"},
    "rock": {"gated drums": "big drum sound", "clean electric guitar": "clean arpeggiated guitar"},
}.items():
    for _k, _how in _extra.items():
        INSTRUMENT_GUIDE[_g].setdefault(_k, (_how, False))

# real parts the ear confirmed in the full library (4:28 PM check, 371 songs) - optional parts, not signatures
for _g, _extra in {
    
    "lo-fi": {"drum machine": "MPC / SP-404 style drum machine"},
}.items():
    for _k, _how in _extra.items():
        INSTRUMENT_GUIDE[_g].setdefault(_k, (_how, False))

# instruments that don't belong in a genre: never added to its prompt, and auditions avoid takes that bring them in
_URBAN_NO = ["distorted guitar", "double kick", "rock drums", "accordion", "one drop drums", "skank guitar", "amen break", "wobble bass"]
GENRE_AVOID = {"pop": ["double kick", "drill drums"], 
    "trap": _URBAN_NO + ["four on the floor", "gated drums"], "drill": _URBAN_NO + ["four on the floor", "organ", "whistle synth"],
    "rage": ["accordion", "one drop drums", "skank guitar", "upright bass", "harp"],
    "plugg": _URBAN_NO + ["four on the floor"], "phonk": ["one drop drums", "skank guitar", "accordion", "harp", "upright bass"],
    "g-funk": _URBAN_NO + ["trap hi-hats", "drill drums", "four on the floor"],
    "boom bap": _URBAN_NO + ["trap hi-hats", "drill drums", "808 bass", "four on the floor", "supersaw"],
    "hip hop": ["accordion", "one drop drums", "skank guitar", "double kick", "four on the floor"],
    "r&b": ["distorted guitar", "double kick", "rock drums", "drill drums", "wobble bass"],
    "hard rock": ["808 bass", "trap hi-hats", "drill drums", "four on the floor", "dembow drums"],
    "rock": ["808 bass", "trap hi-hats", "drill drums", "four on the floor", "dembow drums"],
    
    
    "jazz": ["808 bass", "trap hi-hats", "drill drums", "distorted guitar", "double kick", "four on the floor", "supersaw", "wobble bass"],
    "lo-fi": ["distorted guitar", "double kick", "supersaw", "wobble bass", "drill drums", "distorted synth", "four on the floor"],
}


_INSTR_BASE = {"n": -1}


def _instr_base() -> None:
    """Calibrate the critic's instrument ear on every reference song in the library (once, and again when it grows)."""
    if _cr is None:
        return
    embs = [r["emb"] for v in _genre_lib().values() for r in _good(v) if r.get("emb")]
    if len(embs) == _INSTR_BASE["n"]:
        return
    try:
        if _cr.set_instrument_baseline(embs):
            _INSTR_BASE["n"] = len(embs)
    except Exception as e:
        _warn(f"instrument ear calibration skipped ({str(e)[-60:]})")


def _instr_from_emb(emb) -> dict:
    _instr_base()
    try:
        return _cr.instrument_scores(emb) if (_cr is not None and emb is not None and len(emb)) else {}
    except Exception:
        return {}


def _genre_instruments(genre: str) -> list:
    """The genre's instruments - what its reference songs and MooNxShaDoOW's examples are played with, plus the signature
    parts producers name for it. [{name, share, how, sig}] strongest first. Keeps every beat on the genre's palette."""
    if not genre:
        return []
    refs = _good(_genre_lib().get(genre))
    seen, n = {}, 0
    for r in refs:
        ins = _instr_from_emb(r.get("emb")) or r.get("instruments")   # from the fingerprint, with the calibrated ear
        if ins:
            n += 1
            for k in list(ins)[:5]:
                seen[k] = seen.get(k, 0) + 1
    try:
        exs = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
    except Exception:
        exs = []
    for d in exs:   # MooNxShaDoOW's own examples of the genre count double
        if d.get("target_genre") == genre and (d.get("instruments") or d.get("emb")):
            n += 2
            for k in list(_instr_from_emb(d.get("emb")) or d.get("instruments") or {})[:5]:
                seen[k] = seen.get(k, 0) + 2
    guide = INSTRUMENT_GUIDE.get(genre, {})
    out = []
    for k, v in guide.items():
        share = seen.get(k, 0) / n if n else 0.0
        if v[1] or share >= 0.3:
            out.append({"name": k, "share": round(share, 2), "how": v[0], "sig": v[1]})
    # only instruments producers really use in the genre (the guide) - the ear's other hits are confusions, not parts
    for d in out:
        d["hearable"] = d["share"] >= 0.25   # the ear can pick it out of the genre's real songs (claps/bass often can't)
    out.sort(key=lambda d: (not d["sig"], -d["share"]))
    return out[:7]


VOICE_LIKE = {"vocal chops", "choir", "talkbox"}


def _genre_avoid(genre: str) -> list:
    """What doesn't belong in the genre - minus anything the ear 'hears' in the genre's own real songs (that's the ear
    naming a genuine part wrongly, e.g. drill's sliding 808 heard as 'wobble bass'; punishing it would punish the real thing)."""
    avoid = list(GENRE_AVOID.get(genre, []))
    refs = _good(_genre_lib().get(genre))
    if not refs or _cr is None:
        return avoid
    cnt = {}
    for r in refs:
        for k in list(_instr_from_emb(r.get("emb")) or {})[:6]:
            cnt[k] = cnt.get(k, 0) + 1
    avoid = [a for a in avoid if cnt.get(a, 0) < max(2, 0.3 * len(refs))]
    try:   # the ear's confusions in THIS genre: if the genre's own songs sound as much like 'one drop drums' as typical
        # music does (khaleeji's riqq groove did), the ear can't tell them apart here - so it is never judged as off-genre
        confused = _genre_confusions(genre, avoid)
        if confused:
            _GENRE_CONFUSED[genre] = confused
        avoid = [a for a in avoid if a not in confused]
    except Exception:
        pass
    return avoid


_GENRE_CONFUSED = {}   # genre -> instruments the ear confuses with that genre's own sound (reported once)


def _genre_confusions(genre: str, names: list) -> list:
    """Instruments the listening model can't tell apart from the genre's own sound: the genre's reference songs score at
    least about as high on them as typical music (the whole library) does."""
    if not names or _cr is None:
        return []
    lib = _genre_lib()
    unit = lambda e: np.asarray(e, dtype=np.float64) / (np.linalg.norm(e) + 1e-9)
    refs = [unit(r["emb"]) for r in _good(lib.get(genre)) if r.get("emb")]
    allr = [unit(e) for e in _baseline_embs(genre, lib)]
    names = [n for n in names if n in _cr.INSTRUMENTS]
    if len(refs) < 3 or len(allr) < 10 or not names:
        return []
    T = _cr.embed_text([_cr.INSTRUMENTS[n] for n in names])
    if T is None:
        return []
    out = []
    for n, t in zip(names, T):
        g = np.array([float(np.dot(t, e)) for e in refs if len(e) == len(t)])
        a = np.array([float(np.dot(t, e)) for e in allr if len(e) == len(t)])
        if len(g) >= 3 and len(a) >= 10 and g.mean() >= a.mean() - 0.25 * a.std():
            out.append(n)
    return out


def _instr_prompt(core: list, have_text: str, k: int = 4) -> list:
    """Prompt phrases for the genre's instruments that the request doesn't already cover."""
    low = have_text.lower()
    out = []
    for d in core:
        word = d["name"].split()[0].lower()
        genre_words = {w for g in GENRE_SEEDS for w in g.split()}
        if d["name"] in low or (re.search(rf"\b{re.escape(word)}\b", low) and word not in genre_words
                                and word not in ("synth", "electric", "clean", "four", "one", "double")):
            continue   # MooNxShaDoOW named it himself - his words win
        out.append(d["how"])
        if len(out) >= k:
            break
    return out


def _instr_check(path: str, core: list) -> dict:
    """After the mix, section by section: which of the genre's instruments play (in at least a quarter of the beat),
    which signature parts are missing, what doesn't belong. Also keeps the finished beat's timeline for the report."""
    if _cr is None:
        return {}
    _instr_base()
    avoid = [] if _RESEARCH.get("instr") else _genre_avoid(_CUR_GENRE["name"])
    secs_, med = _listen_sections(path, core, avoid)
    if not secs_:
        return {}
    bar_cl = _cr.clarity_bar(_REF_FOR_BAR.get("path"), FFMPEG)
    bar_ = 240.0 / float(_STAGE.get("bpm_t") or 120)
    h1_ = float(_STAGE.get("h1") or 0)
    end_ = max(d["t"] for d in secs_) + 10.0
    fx_a, fx_b = min(4 * bar_, max(0.0, h1_ - bar_)), end_ - max(4 * bar_, 8.0)
    def _fl(d):
        if d["t"] < fx_a or d["t"] + 10.0 > fx_b:   # the DJ's filtered intro / fading outro: muffled on purpose
            return ([("(DJ's intro swell / outro - quieter on purpose)" if _STAGE.get("stemless") else
                      "(DJ's filtered intro/outro - by design)")] if d["t"] < fx_a or d["t"] >= fx_b else [])
        return [f"{r}: {p_}" for r, p_, _ in _role_flags(d, med, bar_cl, core)]
    body_ = [d for d in secs_ if fx_a <= d["t"] and d["t"] + 10.0 <= fx_b]
    _STAGE["timeline_glitches"] = {"total": int(sum(d.get("glitches", 0) for d in body_)),
                                   "where": [_mmss(d["t"]) for d in body_ if d.get("glitches", 0)]}
    _STAGE["timeline"] = [(_tc.mmss(d["t"]), round(d["clarity"], 2), round(d["drums"], 2),
                           d["palette"], _fl(d)) for d in secs_]
    if not core:
        return {}
    n_ = len(secs_)
    share = {c["name"]: sum(1 for d in secs_ if c["name"] in d["heard"]) / n_ for c in core}
    offc = {}
    for d in secs_:
        for o in d["off"]:
            offc[o] = offc.get(o, 0) + 1
    return {"kept": [k for k, v in share.items() if v >= 0.25],
            "missing": [c["name"] for c in core if c["sig"] and c.get("hearable") and share[c["name"]] < 0.25],
            "outside": [o for o, c in offc.items() if c >= 0.25 * n_], "n": len(core)}


def _instrument_report() -> str:
    """Instrument check: what the critic hears in every reference song, each genre's final instrument list, and
    warnings where the producer guide and the real songs disagree. Full detail -> logs/instrument_check.txt."""
    if _cr is None:
        return "ERROR: the critic (listening model) isn't available - instrument check needs it"
    _instr_base()
    lib = _genre_lib()
    try:
        exs = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
    except Exception:
        exs = []
    full, short, n_warn = ["INSTRUMENT CHECK - what the team hears in each genre's reference songs",
                           f"(ear calibrated on {_INSTR_BASE['n']} real songs: a number = how far ABOVE typical music)", ""], [], 0
    for g in GENRE_SEEDS:
        all_refs = (lib.get(g) or {}).get("refs") or []
        refs = _good(lib.get(g))
        guide, avoid = INSTRUMENT_GUIDE.get(g, {}), GENRE_AVOID.get(g, [])
        for r in all_refs:
            if r.get("outlier") or r.get("skip"):
                full.append(f"  [left out: {'duplicate upload' if r.get('skip') else 'sounds like another genre'}] {r.get('q', '?')[:48]}")
        full.append(f"== {g} ({len(refs)} songs) ==")
        cnt = {}
        for r in refs:
            ins = _cr.instrument_scores(r["emb"], top=6, z_min=0.3) if r.get("emb") else {}
            for k in ins:
                cnt[k] = cnt.get(k, 0) + 1
            full.append(f"  {r.get('q', '?')[:48]:48s} " + ", ".join(f"{k} {v:.1f}" for k, v in ins.items()))
        for d in exs:
            if d.get("target_genre") == g and d.get("emb"):
                ins = _cr.instrument_scores(d["emb"], top=6, z_min=0.3)
                full.append(f"  [your example] {str(d.get('title', ''))[:33]:33s} " + ", ".join(f"{k} {v:.1f}" for k, v in ins.items()))
        n = max(1, len(refs))
        pal = _genre_instruments(g)
        full.append("  -> instrument list: " + ", ".join(f"{d['name']}{' (signature)' if d['sig'] else ''}" for d in pal))
        warns = []
        never = [k for k, v in guide.items() if v[1] and cnt.get(k, 0) == 0 and refs]
        if never:
            full.append("  (signature part the ear can't pick out of a full mix - kept from the producer guide: " + ", ".join(never) + ")")
        wrong = [f"{k} ({cnt[k]}/{n})" for k in avoid if cnt.get(k, 0) >= max(2, 0.3 * n)]
        if wrong:
            full.append("  (ear confusion, not penalised in this genre: " + ", ".join(wrong) + ")")
        common = [f"{k} ({c}/{n})" for k, c in sorted(cnt.items(), key=lambda kv: -kv[1])
                  if k not in guide and k not in avoid and k not in VOICE_LIKE and c >= 0.5 * n and n >= 3]
        if common:
            warns.append("heard in most songs but not a part of this genre (left out): " + ", ".join(common))
        full += [f"  !! {w}" for w in warns] + [""]
        n_warn += len(warns)
        top3 = ", ".join(f"{k} {c}/{n}" for k, c in sorted(cnt.items(), key=lambda kv: -kv[1])[:3])
        short.append(f"{g}: {len(refs)} songs | heard most: {top3}" + (f" | {len(warns)} warning(s)" if warns else " | OK"))
    try:
        with open(os.path.join(LOG_DIR, "instrument_check.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(full))
    except Exception:
        pass
    return ("INSTRUMENT CHECK (full detail saved to logs\\instrument_check.txt)\n" + "\n".join(short)
            + f"\n{n_warn} warning(s) in total")


GUIDE_STRENGTH = 0.42   # a genre guide shapes sound + groove; its notes are NOT copied (a link uses 0.6, 'lock it' 0.72)


def _pick_genre_guide(genre_text: str, dur: float):
    """No link: pick one of the genre's reference songs (rotating, so beats don't all lean on the same song) to guide
    the beat. Returns (query, local file, genre) or None. The song must be long enough to guide a 3:30 beat."""
    g = next((x for x in _genres_in_text(genre_text) if x in GENRE_SEEDS and x in _genre_lib()), None)
    if not g:
        return None
    good_q = {r.get("q") for r in _good(_genre_lib().get(g))}
    seeds = [q for q in GENRE_SEEDS[g] if q in good_q] or GENRE_SEEDS[g]
    rf = os.path.join(LOG_DIR, "guide_rotation.json")
    try:
        rot = _json.load(open(rf, encoding="utf-8"))
    except Exception:
        rot = {}
    start = int(rot.get(g, 0))
    for k in range(min(4, len(seeds))):
        q = seeds[(start + k) % len(seeds)]
        try:
            path, _t = _download_yt_audio(q, trim_intro=False, song_check=False)
            if float(librosa.get_duration(path=path)) >= 0.8 * dur:
                rot[g] = (start + k + 1) % len(seeds)
                try:
                    _json.dump(rot, open(rf, "w", encoding="utf-8"))
                except Exception:
                    pass
                return q, path, g
        except Exception as e:
            _warn(f"genre guide '{q}' skipped ({str(e)[-50:]})")
    return None


def _genre_profile(genre: str) -> dict:
    """The genre's sweet spot: the typical (median) sound of its reference songs, kept inside release range."""
    refs = _good(_genre_lib().get(genre))
    if not refs:
        return {}
    keys = ("bass", "high", "width", "lufs", "punch_db")
    prof = {k: float(np.median([r["profile"][k] for r in refs if r.get("profile", {}).get(k) is not None]))
            for k in keys if any(r.get("profile", {}).get(k) is not None for r in refs)}
    keep_note = _REF_CLAMP.get("note", "")
    out_ = _release_safe(prof) if prof else {}
    _REF_CLAMP["note"] = keep_note   # the 'upload is darker than releases' note is about a LINK, not a genre
    return out_


def _example_anchors() -> dict:
    """genre -> sound fingerprints of MooNxShaDoOW's examples of that genre (the critic's ear where its labels fail)."""
    out = {}
    try:
        data = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
    except Exception:
        return out
    for d in data:
        if d.get("emb") and d.get("target_genre"):
            out.setdefault(d["target_genre"], []).append(d["emb"])
    for g, v in _genre_lib().items():   # the genre library's reference songs are the critic's ear too - BEAT-ONLY where
        out.setdefault(g, []).extend(_ref_emb(r) for r in _good(v) if _ref_emb(r))
        # (relearn_refs_no_vocals.bat measured them without the rapper: a beat is compared with beats, 17 Dec)
    return out


# ---------------------------------------------------------------- real songs for the STYLES (24 Dec; style_refs.py has the list and the ears)
STYLE_LIB_FILE = os.path.join(LOG_DIR, "style_library.json")
_STYLE_LEARN = {"running": False, "done": 0, "total": 0, "now": "", "note": ""}


def _style_lib(own: bool = False) -> dict:
    """The styles' songs: those that came with the studio and those measured here. own: only the ones measured here."""
    import style_refs as SR_
    return SR_._read(STYLE_LIB_FILE) if own else SR_.load(STYLE_LIB_FILE)


def _style_lib_save(style: str, q: str, ref: dict = None, why: str = "") -> None:
    lib = _style_lib(own=True)
    v = lib.setdefault(style, {"refs": [], "failed": {}})
    v.setdefault("failed", {})
    if ref:
        v["refs"] = [r for r in v["refs"] if r.get("q") != q] + [ref]
        v["failed"].pop(q, None)
    else:
        v["failed"][q] = {"n": (v["failed"].get(q) or {}).get("n", 0) + 1, "why": why[-120:]}
    tmp = STYLE_LIB_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        _json.dump(lib, fh)
    os.replace(tmp, STYLE_LIB_FILE)


def _learn_style_song(style: str, q: str) -> dict:
    """One real song: fetched, taken apart, measured, thrown away."""
    import style_refs as SR_
    path, title = _download_yt_audio(q, trim_intro=False, song_check=False)
    work = tempfile.mkdtemp(prefix="style_song_")
    try:
        mp3 = shutil.move(path, os.path.join(work, "song.mp3"))
        for x in (os.path.splitext(path)[0] + ".title.txt", os.path.splitext(path)[0] + "_query.txt"):
            if os.path.exists(x):
                os.remove(x)
        with GPU_LOCK:                                                        # (a beat he asks for waits for this one song at most)
            ref = _measure_ref(mp3, q, title)
            _run_demucs("htdemucs", "cuda", work, mp3)
        d = os.path.join(work, "htdemucs", "song")
        load = lambda n: sf.read(os.path.join(d, n + ".wav"), dtype="float32", always_2d=True)[0]
        drums = load("drums")
        ref["rhythm"] = SR_.rhythm(drums.mean(axis=1)[int(10 * 44100):int(190 * 44100)], *SR_.felt_range(style), SR_.backbeat(style),
                                     low=load("bass").mean(axis=1)[int(10 * 44100):int(190 * 44100)], eight=SR_.eight(style))
        back = os.path.join(work, "beat.wav")                                 # the song without its singer: that is what a beat is compared with
        sf.write(back, drums + load("bass") + load("other"), 44100, subtype="FLOAT")
        prof = _tc.mix_profile(back, FFMPEG)
        ref["profile_beat"] = {k: round(float(v), 4) for k, v in prof.items() if k in ("bass", "high", "width", "lufs", "punch_db", "movement_db")}
        ref["curve_beat"] = _tc.spectral_curve(back, FFMPEG)
        try:
            with GPU_LOCK:
                ref["instruments"] = _cr.instruments_of(os.path.join(d, "other.wav"), FFMPEG) if _cr is not None else {}
        except Exception:
            pass
        try:
            import remix_composer as RC_
            bp = RC_.song_blueprint({"drums": os.path.join(d, "drums.wav"), "bass": os.path.join(d, "bass.wav"), "harmony_all": os.path.join(d, "other.wav"), "vocals": os.path.join(d, "vocals.wav")},
                                    ref["rhythm"]["bpm"], _detect_key(*librosa.load(os.path.join(d, "other.wav"), sr=22050, mono=True, duration=150)))
            ref["harmony"] = {k: bp[k] for k in ("minor", "per") if k in bp}
            if bp.get("prog"):
                ref["harmony"]["chords"] = len(set(bp["prog"]))               # how many chords, how long each - not which song has which
        except Exception:
            pass
        ref["t"] = int(time.time())
        return ref
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _learn_styles(start: bool = True) -> str:
    """Learns the styles from real songs in the background; -> where it stands."""
    import style_refs as SR_
    left = SR_.todo(_style_lib())
    if start and left and not _STYLE_LEARN["running"]:
        _STYLE_LEARN.update(running=True, done=0, total=len(left), now="", note="")

        def run():
            import speed as SP_
            blocked = 0
            try:
                for st, q in left:
                    _STYLE_LEARN["now"] = f"{q} ({st})"
                    while _CALIB.get("running") or SP_.gpu_taken():           # a game, or the studio's own work: theirs first
                        _STYLE_LEARN["note"] = "waiting - the graphics card is in use"
                        time.sleep(20)
                    _STYLE_LEARN["note"] = ""
                    SP_.cool_down(120)
                    try:
                        _style_lib_save(st, q, _learn_style_song(st, q))
                        blocked = 0
                    except Exception as e:
                        why = str(e)
                        if re.search(r"(?i)sign in|not a bot|429|blocking", why):
                            blocked += 1
                            if blocked >= 3:                                  # YouTube says no: stop asking
                                _STYLE_LEARN["note"] = "stopped: YouTube is blocking downloads right now - ask again later"
                                return
                        else:
                            _style_lib_save(st, q, None, why)
                    _STYLE_LEARN["done"] += 1
                    time.sleep(6)
            finally:
                _STYLE_LEARN["running"], _STYLE_LEARN["now"] = False, ""
        threading.Thread(target=run, daemon=True).start()
    lib = _style_lib()
    n = sum(len(v.get("refs") or []) for v in lib.values())
    L = [f"STYLES: {n} real songs measured for {sum(bool(v.get('refs')) for v in lib.values())} styles (only numbers are kept, never the audio)"]
    if _STYLE_LEARN["running"]:
        L.append(f"  at {time.strftime('%I:%M %p').lstrip('0')}: {_STYLE_LEARN['done']} of {_STYLE_LEARN['total']} songs done" + (f", now {_STYLE_LEARN['now']}" if _STYLE_LEARN["now"] else "")
                 + (f" - {_STYLE_LEARN['note']}" if _STYLE_LEARN["note"] else "") + ".\n  (this text doesn't count along - type 'learn the styles' again to see how far it is. You can keep making beats)")
    elif _STYLE_LEARN["note"]:
        L.append("  " + _STYLE_LEARN["note"])
    for st in [*SR_.GENRES, *SR_.SONGS]:
        v = lib.get(st) or {}
        if v.get("refs") or v.get("failed"):
            mine_ = [r for r in v.get("refs") or [] if r.get("q") in {**SR_.GENRES, **SR_.SONGS}[st]]
            L.append(f"  {st}: {len(SR_.trusted(mine_, st))} good ones of {len({**SR_.GENRES, **SR_.SONGS}[st])} songs" + (f" (couldn't get: {'; '.join(v['failed'])})" if v.get("failed") else ""))
    return "\n".join(L)
