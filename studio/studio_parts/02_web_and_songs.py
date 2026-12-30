"""MooNxShaDoOW's Beat Lab - studio part 02: genre words, the internet (MusicBrainz / Wikipedia), genre detection, hooks, finding and downloading songs.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
_AMBIGUOUS_GENRE_WORDS = {"pop", "house", "metal", "acoustic", "indie", "ambient", "classical", "country", "funk",
                          "disco", "gospel", "blues", "trance", "grunge"}


def _not_made_here(msg: str) -> str:
    """A request NAMING a genre the Beat Lab doesn't make (and none it does make besides it) -> a clear answer.
    Only genre NAMES count ('techno', 'russian rap') - instrument words like oud or darbuka never block a request."""
    t = re.sub(r"https?://\S+", " ", str(msg or ""))   # links are judged by their song, not their address
    for a_, b_ in _SPELLING:   # 'dnb' -> 'drum and bass', 'synth wave' -> 'synthwave'
        t = re.sub(a_, b_, t, flags=re.I)
    t = re.sub(r"(?i)\bg[\s\-]*funk\b", " g-funk-genre ", t)   # g-funk is a studio genre: its 'funk' is not the other one
    for name in sorted(_gs.NOT_MADE, key=len, reverse=True):
        nm_ = r"[\s\-]*".join(map(re.escape, name.replace("-", " ").split()))
        rx = r"(?i)(?<![\w-])" + nm_ + r"(?![\w-])"   # 'g-funk' is a studio genre - it never counts as 'funk'
        if name in _AMBIGUOUS_GENRE_WORDS:   # everyday words ('make the hook pop'): only as a genre ('a pop beat', 'to house')
            rx = (r"(?i)\b(?:a|an|to|into|some|the|like)\s+" + nm_ + r"\b|\b" + nm_
                  + r"\s+(?:beat|beats|remix|version|song|style|track|type|vibe|vibes)\b")
        if re.search(rx, t) and not _genres_in_text(re.sub(rx, " ", t)):
            active = sorted({g["name"] for g in _gs.GENRES} | {"house"})     # (house: a style inside, a genre on the page)
            return (f"The Beat Lab doesn't make '{name}'. Its genres: {', '.join(active)} - and their styles, "
                    "like Detroit, UK drill or deep house. Ask again with one of these.")
    return ""


def _removed_instrument_asked(msg: str) -> str:
    """A request naming an instrument that none of the studio's genres use (genre_instruments.py - e.g. oud, qanun,
    sitar) -> a clear answer instead of a beat built around it."""
    try:
        import genre_instruments as gi_
    except Exception:
        return ""
    keep = set(gi_.all_instruments()) | set(gi_.KIT_WORDS) | set(gi_.NAMES.values()) | set(getattr(_comp, "WORDS", {}))
    t = re.sub(r"https?://\S+", " ", str(msg or "")).lower()
    hits = []
    for name in sorted(INSTRUMENT_PROFILES, key=len, reverse=True):
        if name in keep or name in ("country", "flamenco"):   # style words: the genre check answers those
            continue
        rx = r"(?<![\w-])" + r"\s+".join(map(re.escape, name.split())) + r"(?![\w-])"
        if re.search(rx, t):
            hits.append(name)
            t = re.sub(rx, " ", t)
    if not hits:
        return ""
    g_ = next((g for g in gi_.GENRE_INSTRUMENTS if re.search(r"(?<![\w-])" + re.escape(g) + r"(?![\w-])", t)), "")
    offer = gi_.GENRE_INSTRUMENTS[g_] if g_ else gi_.all_instruments()
    return (f"The Beat Lab doesn't play {', '.join(repr(h) for h in hits)}. Instruments you can use{' for ' + g_ if g_ else ''}: "
            f"{', '.join(offer)}. Ask again with these.")


def _genres_in_text(text: str) -> list:
    """Genre names written in a title/request, most specific first, one per family."""
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(text or ""))
    out, fams = [], set()
    for g in _gs.GENRES:
        if g["family"] not in fams and re.search(g["pat"], t, re.I):
            out.append(g["name"])
            fams.add(g["family"])
    return out

_CLUB_SAID = {}                                   # "title|url" -> the kind of house the song databases call it (house is a style here, no genre word of the library)


def _club_in(text: str) -> str:
    """'deep house', 'afro house', 'tech house' or 'house' when a tag or a title says so."""
    m = re.search(r"(?i)\b(?:(afro|deep|tech)[ -]?)?house\b(?! of\b)", str(text or ""))
    return ((m[1].lower() + " ") if m[1] else "") + "house" if m else ""

# MusicBrainz asks every app for a real name/version + contact, or it rate-limits it (18 Dec: every lookup got HTTP 503).
# The contact comes from studio_config.json ("contact": the project's GitHub page or an e-mail) once there is one.
_WEB_UA = f"MooNxShaDoOWsBeatLab/1.3 ( {(getattr(_sp, 'CFG', {}) or {}).get('contact') or 'local open-source music app'} )"
_WEB_FAIL = {}                                    # url -> time it failed: not asked again for 30 min
_MB_LAST = [0.0]                                  # MusicBrainz allows ~1 request a second
_MB_LOCK = threading.Lock()


_SSL_CTX = {"ctx": None}


def _web_json(url: str, timeout: float = 8.0):
    """GET JSON from the internet. If Windows' certificate check fails (common with bundled Python), retry with the
    certifi bundle (the one yt-dlp / requests use). Every failure is written to logs/web_errors.log."""
    import ssl
    if time.time() - _WEB_FAIL.get(url, 0.0) < 1800:
        raise RuntimeError("failed recently - not asked again for 30 min")
    req = _ureq.Request(url, headers={"User-Agent": _WEB_UA, "Accept": "application/json"})
    mb = "musicbrainz.org" in url
    try:
        for attempt in (0, 1):
            if mb:                                                            # MusicBrainz: one request a second
                with _MB_LOCK:
                    wait = 1.1 - (time.time() - _MB_LAST[0])
                    if wait > 0:
                        time.sleep(wait)
                    _MB_LAST[0] = time.time()
            try:
                with _ureq.urlopen(req, timeout=timeout, context=_SSL_CTX["ctx"]) as r:
                    return _json.loads(r.read().decode("utf-8", "ignore"))
            except Exception as e_:
                if mb and attempt == 0 and getattr(e_, "code", None) in (503, 429):
                    time.sleep(2.0)                                           # 'slow down' - once, politely
                    continue
                raise
    except Exception as e:
        err = e
        if _SSL_CTX["ctx"] is None and ("CERTIFICATE" in str(e).upper() or isinstance(getattr(e, "reason", None), ssl.SSLError)):
            try:
                import certifi
                _SSL_CTX["ctx"] = ssl.create_default_context(cafile=certifi.where())
                with _ureq.urlopen(req, timeout=timeout, context=_SSL_CTX["ctx"]) as r:
                    return _json.loads(r.read().decode("utf-8", "ignore"))
            except Exception as e2:
                err = e2
        _WEB_FAIL[url] = time.time()
        try:
            with open(os.path.join(LOG_DIR, "web_errors.log"), "a", encoding="utf-8") as fh:
                fh.write(f"{_stamp()} {url[:120]} -> {type(err).__name__}: {str(err)[:200]}\n")
        except Exception:
            pass
        raise err


def _web_genres(title: str, url: str = "") -> tuple:
    """What the INTERNET says the song's genre is (free, no account): YouTube's own tags/description (via yt-dlp,
    metadata only) and MusicBrainz's community genres. Returns ([library genre names, best first], source text).
    Cached per song; any network problem -> ([], "") and the studio just listens instead."""
    key = f"{title}|{url}".strip("|")
    cache_f = os.path.join(REF_CACHE_DIR, "web_genres2.json")   # 2: Wikipedia added (old answers lacked it)
    try:
        with open(cache_f, encoding="utf-8") as fh:
            cache = _json.load(fh)
    except Exception:
        cache = {}
    if key in cache:
        _CLUB_SAID[key] = cache[key][2] if len(cache[key]) > 2 else ""
        return cache[key][0], cache[key][1]
    artist, track, yt_text, club = "", "", "", []
    info = _yt_info(url) if str(url).startswith(("http://", "https://")) else {}   # ONE cached metadata call, shared
    if info:
        artist = str(info.get("artist") or "").split(",")[0].strip()
        track = str(info.get("track") or "").strip()
        yt_text = " ".join([str(info.get("title") or ""), " ".join(info.get("tags") or []), str(info.get("description") or "")[:600]])
        uploader = re.sub(r"(?i)\s*-\s*topic$|vevo$", "", str(info.get("uploader") or "")).strip()
    if not track:
        m = re.match(r"\s*(.+?)\s+[-\u2013]\s+(.+)", str(title or ""))
        if m:   # "Artist - Track" in the title beats a re-upload channel's name
            artist = artist or m.group(1)
            track = m.group(2)
        else:
            track = str(title or "")
    if not artist:
        artist = locals().get("uploader", "") or ""
    track = re.sub(r"(?i)\s*[\(\[][^\)\]]*(official|video|audio|lyrics?|visuali[sz]er|prod|feat|ft\.)[^\)\]]*[\)\]]", "", track)
    track = re.sub(r"(?i)\s+(feat\.?|ft\.?)\s+.*$", "", track).strip()
    track = re.sub(r"(?i)\s*([\(\[]\s*\d{1,2}\s*[\)\]]|-\s*copy|\bcopy\s*\d*)\s*$", "", track).strip()   # 'Song (1)', 'Song - Copy
    artist = re.sub(r"(?i)\s+(feat\.?|ft\.?|x|&)\s+.*$", "", artist).strip()
    esc = lambda v: v.replace("\\", " ").replace('"', " ")
    found, how = [], []
    # 1) MusicBrainz: the song's tags, else the artist's genres (curated by people - the strongest hint)
    if artist and track:
        try:
            recs = []
            # MusicBrainz spells names with typographic apostrophes ("Guns N’ Roses"): try as typed, then that spelling
            for a_try, t_try in dict.fromkeys([(artist, track), (artist.replace("'", "\u2019"), track.replace("'", "\u2019"))]):
                q = _uparse.quote(f'recording:"{esc(t_try)}" AND artist:"{esc(a_try)}"')
                try:
                    res = _web_json(f"https://musicbrainz.org/ws/2/recording?query={q}&fmt=json&limit=5")
                except Exception as e_:
                    if "503" not in str(e_):
                        raise
                    time.sleep(2.0)   # MusicBrainz says "busy" (rate limit) - wait and ask once more
                    res = _web_json(f"https://musicbrainz.org/ws/2/recording?query={q}&fmt=json&limit=5")
                recs = [r for r in res.get("recordings", []) if int(r.get("score", 0)) >= 90]
                if recs:
                    break
                time.sleep(1.1)   # 1 request per second
            votes = {}   # people's tag votes added up over every matching recording (one release's order means nothing)
            for r in recs:
                for t_ in r.get("tags") or []:
                    nm_ = str(t_.get("name", "")).lower()
                    votes[nm_] = votes.get(nm_, 0) + max(1, int(t_.get("count", 0)))
            tags = [{"name": k, "count": v} for k, v in sorted(votes.items(), key=lambda kv: -kv[1])]
            if not tags and recs:
                aid = ((recs[0].get("artist-credit") or [{}])[0].get("artist") or {}).get("id")
                if aid:
                    time.sleep(1.1)   # MusicBrainz allows 1 request per second
                    a = _web_json(f"https://musicbrainz.org/ws/2/artist/{aid}?inc=genres&fmt=json")
                    tags = sorted(a.get("genres") or [], key=lambda t: -int(t.get("count", 0)))
            for t in tags[:8]:
                club.append(_club_in(t.get("name", "")))
                for g in _genres_in_text(t.get("name", "")):
                    if g not in found:
                        found.append(g)
            if found:
                how.append("MusicBrainz")
        except Exception:
            pass
    # 1a) 22 Dec (MooNxShaDoOW: "thats g funk why it went with hip hop?" / "make sure it can look up a song's genre
    # correctly"): the song's Wikipedia article - its infobox names the exact genres in the editors' order
    # ('G-funk', 'West Coast hip hop'), where catalogues only say 'Hip-Hop/Rap'. Asked even when MusicBrainz answered.
    if artist and track:
        try:
            wiki = _wiki_song_genres(artist, track)
            new_ = [g for g in wiki if g not in found]
            if new_:
                found = new_ + found if not found or all(_gs_broad(g) for g in found) else found + new_
                how.append("Wikipedia")
        except Exception:
            pass
    # 1b) 22 Dec (MooNxShaDoOW: "Prznt - Rollie" came out lo-fi - MusicBrainz was down (503) and the listening model guessed):
    # Apple's music catalogue (the iTunes Search API - free, no account) names every released song's genre
    if not found and artist and track:
        try:
            q = _uparse.quote(f"{artist} {track}")
            res = _web_json(f"https://itunes.apple.com/search?term={q}&entity=song&limit=5")
            a_l, t_l = artist.lower(), track.lower()
            for r in res.get("results") or []:
                if a_l.split()[0] in str(r.get("artistName", "")).lower() and t_l.split()[0] in str(r.get("trackName", "")).lower():
                    club.append(_club_in(r.get("primaryGenreName", "")))
                    for g in _genres_in_text(str(r.get("primaryGenreName", ""))):
                        if g not in found:
                            found.append(g)
                    if found:
                        how.append("Apple Music")
                        break
        except Exception:
            pass
    # 1c) fail-safe #3: Deezer's catalogue (free, no account) - its album genres ('Rap/Hip Hop', 'R&B')
    if not found and artist and track:
        try:
            q = _uparse.quote(f'artist:"{esc(artist)}" track:"{esc(track)}"')
            res = _web_json(f"https://api.deezer.com/search?q={q}&limit=3")
            alb = next((r.get("album", {}).get("id") for r in res.get("data") or [] if r.get("album", {}).get("id")), None)
            if alb:
                a = _web_json(f"https://api.deezer.com/album/{alb}")
                for gg in (a.get("genres") or {}).get("data") or []:
                    club.append(_club_in(gg.get("name", "")))
                    for g in _genres_in_text(str(gg.get("name", ""))):
                        if g not in found:
                            found.append(g)
                if found:
                    how.append("Deezer")
        except Exception:
            pass
    # 2) YouTube's own words (titles/tags like "rage type beat" - weaker, tags are often spammy)
    yt = [g for g in _genres_in_text(yt_text) if g not in found]
    if yt:
        found += yt
        how.append("YouTube tags")
    out = (found[:4], " + ".join(how))
    said = sorted([c for c in club if c], key=lambda c: c == "house")          # (the exact kind first)
    _CLUB_SAID[key] = said[0] if said else ""
    if found or said:   # never cache a failed/empty lookup (the internet may just have been down)
        try:
            cache[key] = [*out, _CLUB_SAID[key]]
            os.makedirs(REF_CACHE_DIR, exist_ok=True)
            with open(cache_f + ".tmp", "w", encoding="utf-8") as fh:
                _json.dump(dict(list(cache.items())[-200:]), fh)
            os.replace(cache_f + ".tmp", cache_f)
        except Exception:
            pass
    return out


def _detect_genre(title: str, audio_path: str, url: str = "", backing: bool = False, club: bool = False, drums: str = "") -> tuple:
    """Identify a song's genre. Genre words in the YouTube title count only when the AI listening agrees
    (song names like 'Soul Survivor' or 'Dance Monkey' are not genres), or when it is clearly a beat title
    ('... Drill Type Beat', '... Instrumental'). Otherwise the AI critic listens to the vocal-free instrumental.
    The internet (MusicBrainz genres, YouTube tags) is asked first; the listening model confirms or breaks ties.
    backing: the sound is the song's whole instrumental - then real records of every genre are the ear, not genre words. club: 'house' and its kinds may
    be the answer (a beat can be house, a remix can't); drums: the song's drums alone, for its kick.
    Returns (genre name, how) or ("", "")."""
    named = _genres_in_text(title)
    try:
        web, web_src = _web_genres(title, url)
    except Exception:
        web, web_src = [], ""
    beat_title = bool(re.search(r"(?i)type\s*beat|\bbeat\b|instrumental|prod\.?\s*by", str(title or "")))
    heard, like = [], []
    if _cr is not None and audio_path and os.path.exists(audio_path):
        try:
            emb = _cr.embed_audio(audio_path, FFMPEG)
            if emb is not None:
                heard = list(_cr.genre_scores(emb).items())
                if backing:
                    import judged_as as JA_
                    like = JA_.closest(emb, () if club else ("house",))
        except Exception as e:
            _warn(f"genre detection skipped ({str(e)[-80:]})")
    if club:
        said = _CLUB_SAID.get(f"{title}|{url}".strip("|"), "")
        near_house = "house" in [g for g, _ in like[:3]]
        if _club_in(title) and (near_house or not like):
            return _club_in(title), "title + AI listening agree"
        if said and (not web or (like and like[0][0] == "house")):
            return said, "internet (song databases)" + (" + AI listening agree" if near_house else "")
    if web:
        ranks = {k: i for i, (k, _) in enumerate(heard)}
        strong = any(s_ in web_src for s_ in ("MusicBrainz", "Apple Music", "Deezer"))   # people / labels name these, not a guess
        if heard:
            agreed = [g for g in web if ranks.get(g, 99) < 10]
            if agreed:
                pick = agreed[0]
                if _gs_broad(pick):   # a broad family name ('rock', 'hip hop') - a named sub-genre is more exact
                    # 22 Dec (MooNxShaDoOW: "thats g funk why it went with hip hop?" - Still D.R.E.: MusicBrainz said
                    # 'hip hop' AND 'g-funk'; 'hip hop' was never seen as broad because its family is spelled 'hiphop')
                    sub = [g for g in agreed[1:] if _gs_fam(g) == _gs_fam(pick) and g != pick]
                    if not sub and strong:   # people named the sub-genre (MusicBrainz / Apple / Deezer): trust them
                        sub = [g for g in web if _gs_fam(g) == _gs_fam(pick) and g != pick and not _gs_broad(g)]
                    if sub:
                        return sub[0], f"internet ({web_src}) + AI listening agree ({pick} -> the more exact {sub[0]})"
                return pick, f"internet ({web_src}) + AI listening agree"
            fam_ok = [g for g in web if _gs_fam(g) in {_gs_fam(k) for k, _ in heard[:5]}]
            if fam_ok:
                return fam_ok[0], f"internet ({web_src}); AI hears the same family ({heard[0][0]})"
        if strong or not heard:   # people's genre tags beat the listening model's rough labels
            return web[0], f"internet ({web_src})" + (f"; AI heard {heard[0][0]}" if heard else "")
    if named and heard:
        ranks = {k: i for i, (k, _) in enumerate(heard)}
        agreed = [n for n in named if ranks.get(n, 99) < 8]
        if agreed:
            return " ".join(agreed[:2]), "title + AI listening agree"
        top_fams = {_gs_fam(k) for k, _ in heard[:3]}
        fam_agreed = [n for n in named if _gs_fam(n) in top_fams]
        if fam_agreed:   # e.g. title 'Cinematic Techno', listening hears deep house: same family -> trust the title
            return " ".join(fam_agreed[:2]), f"from the title (AI hears the same family: {heard[0][0]})"
    if named and beat_title:
        return " ".join(named[:2]), "from the beat title"
    if club and drums and like and like[0][1] >= LIKE_ENOUGH:
        try:
            import trackcheck as TC_
            if TC_.steady_kick(drums, FFMPEG) >= TC_.STEADY:                  # a kick on every beat at 114-134: dance music, whatever the chords sound like
                best = max((x for x in like if x[0] in ("house", "pop", "phonk")), key=lambda x: x[1])[0]
                return ("dance pop" if best == "pop" else best), f"AI listened: a steady kick on every beat, closest to real {best} records"
        except Exception as e:
            _warn(f"steady kick check skipped ({str(e)[-60:]})")
    if like and like[0][1] >= LIKE_ENOUGH:
        return like[0][0], f"AI listened: closest to real {like[0][0]} records ({like[0][1]:.2f}), then {like[1][0]} ({like[1][1]:.2f})"
    if heard and re.search(r"(?i)\b(ft\.?|feat\.?|featuring)\s|official\s+(audio|video|music\s+video)|\blyrics?\b", str(title or "")):
        # 22 Dec fail-safe (MooNxShaDoOW: "lofi again" - 'Prznt - Rollie Ft. Watrcup', no catalogue knew it): a released song
        # with a featured artist / an official audio is a VOCAL song - the ear's 'lo-fi' (an instrumental style) is wrong
        # for it; the ear's best vocal genre is used instead
        vocal_ = [(g_, p_) for g_, p_ in heard if g_ in ("trap", "drill", "hip hop", "plugg", "rage", "r&b", "phonk", "boom bap",
                                                         "g-funk", "pop", "rap")]
        if vocal_ and heard[0][0] not in dict(vocal_):
            g_v, p_v = vocal_[0]
            return g_v, f"AI listened: {heard[0][0]} {heard[0][1] * 100:.0f}% - but it's a vocal song (title), so its best vocal genre: {g_v} {p_v * 100:.0f}%"
    if heard:
        (g1, p1), (g2, p2) = heard[0], heard[1]
        try:   # the rough label has no reference songs? the library's ear decides among the same family
            broad = _gs_broad(g1)   # 'rock', 'pop', 'jazz': the ear only knows the family - the library knows the songs
            lib = dict(_library_genre_rank(_cr.embed_audio(audio_path, FFMPEG))) if (g1 not in _genre_lib() or broad) else {}
        except Exception:
            lib = {}
        if lib:
            fam = _gs_fam(g1)
            cands = [g for g in lib if _gs_fam(g) == fam and lib[g] >= max(lib.values()) - 0.05]
            if cands:
                best = max(cands, key=lambda g: lib[g])
                if best != g1:
                    return best, (f"AI heard {g1} {p1 * 100:.0f}% (" + ("a broad family" if broad else "no reference songs")
                                  + f"); closest library genre in that family: {best}")
        return g1, f"AI listened: {g1} {p1 * 100:.0f}%, next {g2} {p2 * 100:.0f}%"
    return "", ""

LIKE_ENOUGH = 0.62                                # under this a song sounds like none of the genres' records (rock, a waltz): the wider list of genre words decides


def _gs_fam(name: str) -> str:
    return next((g["family"] for g in _gs.GENRES if g["name"] == name), "")


def _wiki_song_genres(artist: str, track: str) -> list:
    """The genres in a song's Wikipedia infobox (free, no account): '| genre = [[G-funk]] ...' -> ['g-funk', 'hip hop'].
    Only an article whose title holds the track's words and whose infobox text names the artist is used."""
    tw = set(re.findall(r"[a-z0-9]+", track.lower()))
    if not tw:
        return []
    res = _web_json("https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch="
                    + _uparse.quote(f"{track} {artist} song"), timeout=8)
    a_key = re.sub(r"[^a-z0-9]", "", artist.lower())   # the whole name ("Dr. Dre" -> drdre, not "dr")
    for hit in (res.get("query") or {}).get("search", []):
        title = hit.get("title", "")
        if not tw <= set(re.findall(r"[a-z0-9]+", title.lower())):
            continue
        pg = _web_json("https://en.wikipedia.org/w/api.php?action=parse&prop=wikitext&section=0&redirects=1&format=json&page="
                       + _uparse.quote(title), timeout=8)
        wt = str(((pg.get("parse") or {}).get("wikitext") or {}).get("*", ""))
        box = wt[:6000]
        if a_key and a_key not in re.sub(r"[^a-z0-9]", "", box.lower()):
            continue   # another song with the same name
        m = re.search(r"(?is)\|\s*genre\s*=(.*?)(?:\n\s*\|\s*[a-z_ ]+\s*=|\n\}\})", box)
        if not m:
            continue
        names = re.findall(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", m.group(1)) or re.split(r"[,\n*]", m.group(1))
        out = []
        for nm_ in names:
            for g in _genres_in_text(nm_):
                if g not in out:
                    out.append(g)
        return out
    return []


def _gs_broad(name: str) -> bool:
    """A family-wide genre name ('rock', 'hip hop' for the 'hiphop' family, 'rap') - not a sub-genre."""
    fam = _gs_fam(name)
    return bool(fam) and (re.sub(r"[\s\-&]", "", name) == re.sub(r"[\s\-&]", "", fam) or name == "rap")

_GENRE_PRETTY = {"r&b": "R&B", "rnb": "R&B", "lo-fi": "Lo-Fi", "lofi": "Lo-Fi", "g-funk": "G-Funk", "hip hop": "Hip Hop", "boom bap": "Boom Bap"}

def _beat_tags(genre: str, short_key: str, bpm, comment: str) -> list:
    """Proper MP3 tags for a finished beat: a readable title, the producer as artist, album, genre, BPM and key - so it
    shows up nicely in Explorer, phones and players. The artist is whoever made the beat (Settings -> You); the studio is
    named in "encoded by"."""
    g = str(genre or "beat").strip()
    gp = _GENRE_PRETTY.get(g.lower()) or " ".join(w[:1].upper() + w[1:] for w in g.split())
    k = str(short_key or "").strip()
    kf = (k[:-1] + " minor") if k.endswith("m") else (k + " major" if k else "")
    try:
        b = int(round(float(bpm)))
    except Exception:
        b = 0
    artist = str(_sp.CFG.get("artist") or "").strip() or "Producer"
    title = " · ".join(x for x in (gp, kf, f"{b} BPM" if b else "") if x)
    out = ["-metadata", f"title={title}", "-metadata", f"artist={artist}", "-metadata", f"album_artist={artist}",
           "-metadata", f"album={_sp.CFG.get('album') or artist + chr(39) + 's Beats'}", "-metadata", f"genre={gp}",
           "-metadata", f"date={time.strftime('%Y')}", "-metadata", "encoded_by=MooNxShaDoOW's Beat Lab",
           "-metadata", f"comment={comment}", "-id3v2_version", "3"]   # ID3 v2.3: what Windows Explorer reads best
    if b:
        out += ["-metadata", f"TBPM={b}"]
    if k:
        out += ["-metadata", f"TKEY={k}"]
    return out

def _name_remix(path: str, song: str, style: str, short_key: str, bpm) -> None:
    """The finished remix gets its tags too: "<song> (Boom Bap Remix)". Only the tags are written, the sound is copied."""
    args = _beat_tags(style or "remix", short_key, bpm, "a remix: the song's own vocal on new music")
    look = next(a for a in args if a.startswith("genre="))[6:]
    args[1] = f"title={song} ({look if look.lower().endswith('remix') else look + ' Remix'})"
    named = path + ".named.mp3"
    try:
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", *args, named], check=True, capture_output=True)
        os.replace(named, path)
    except Exception as e:   # a remix without a title is still a remix
        _warn(f"the remix has no title tag ({str(e)[-60:]})")
        if os.path.exists(named):
            os.remove(named)


def _genre_file_part(name: str) -> str:
    """'boom bap' -> 'BoomBap', 'trap slavic folk' -> 'TrapSlavicFolk' (for file names)."""
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z0-9]+", name) if w)[:24]

def _format_analysis(title: str, src: str, a: dict) -> str:
    return _finish((f"title: {title}\n"
            f"source_file: {src}\n"
            f"bpm: {a['bpm']}\n"
            f"musical_key: {a['musical_key']}\n"
            f"duration_sec: {a['duration_sec']}\n"
            f"reference_audio_path: {a['reference_audio_path']}\n"
            f"vocals_path: {a['vocals_path']}\n"
            f"feel: {a['feel']}" + (f"\ngenre: {a['genre']} ({a['genre_how']})" if a.get("genre") else "")))

HOOK_RISE_MIN, HOOK_OFF_SEC = 0.12, 3.0   # the critic's own 'HOOK MARKER OFF' test (critic.py)


def _trim_leading_intro(audio_path: str) -> str:
    try:
        y, sr = librosa.load(audio_path, sr=22050, duration=45)
        rms = librosa.feature.rms(y=y, hop_length=512)[0]
        thresh = max(0.015, float(np.percentile(rms, 35)) * 0.65)
        active = np.where(rms > thresh)[0]
        if len(active) > 0:
            start_sec = float(librosa.frames_to_time(active[0], sr=sr, hop_length=512))
            if 3.0 < start_sec < 35.0:
                trimmed = os.path.splitext(audio_path)[0] + "_trimmed.mp3"
                if not os.path.exists(trimmed):
                    subprocess.run([FFMPEG, "-y", "-ss", f"{max(0.0, start_sec - 0.25):.2f}", "-i", audio_path, *MP3_ARGS, trimmed[:-4] + "_new.mp3"], check=True, capture_output=True)
                    os.replace(trimmed[:-4] + "_new.mp3", trimmed)
                if os.path.exists(trimmed):
                    return trimmed
    except Exception:
        pass
    return audio_path

def _artist_track(info: dict) -> tuple:
    """(artist, song title) from YouTube metadata/title - '(Official Video)', 'feat.' etc. removed."""
    title = str(info.get("title") or "")
    artist = str(info.get("artist") or "").split(",")[0].strip()
    track = str(info.get("track") or "").strip()
    m = re.match(r"\s*(.+?)\s+[-–]\s+(.+)", title)
    if m and not track:
        artist, track = artist or m.group(1), m.group(2)
    track = re.sub(r"(?i)\s*[\(\[][^\)\]]*(official|video|audio|lyrics?|visuali[sz]er|prod|feat|ft\.|hd|4k)[^\)\]]*[\)\]]", "", track or title)
    track = re.sub(r"(?i)\s+(feat\.?|ft\.?)\s+.*$", "", track).strip()
    artist = artist or re.sub(r"(?i)\s*-\s*topic$|vevo$", "", str(info.get("uploader") or "")).strip()
    return artist, track


def _identify_song(info: dict) -> tuple:
    """(artist, song). Uploads without 'Artist - Song' in the title ('John Legend All Of Me Official Reggae Version' by a
    fan channel) are identified through the Apple Music catalogue: the artist AND the song must both be in the title."""
    artist, track = _artist_track(info)
    title = str(info.get("title") or "")
    if info.get("artist") or re.match(r"\s*.+?\s+[-–]\s+.+", title):
        return artist, track
    clean = re.sub(r"(?i)\b(official|music|video|audio|lyrics?|hd|4k|version|cover|remix|visuali[sz]er)\b|[\(\)\[\]|]", " ", title)
    clean = re.sub(r"\s+", " ", clean).strip()
    try:
        res = (_web_json(f"https://itunes.apple.com/search?term={_uparse.quote(clean)}&entity=song&limit=15") or {}).get("results", [])
    except Exception:
        res = []
    tw = set(_norm_words(title).split())
    for r_ in res:
        ar, tr = str(r_.get("artistName") or ""), str(r_.get("trackName") or "")
        aw, trw = set(_norm_words(ar).split()), set(_norm_words(re.sub(r"\(.*?\)|\[.*?\]", "", tr)).split())
        if aw and trw and aw <= tw and trw <= tw and not _VERSION_WORDS.search(tr):
            rest = re.sub(re.escape(ar), "", title, flags=re.I)   # keep the version words of the upload itself
            ver = " ".join(m.group(0) for m in _VERSION_ANY.finditer(rest))
            return ar, (re.sub(r"\(.*?\)|\[.*?\]", "", tr).strip() + (f" ({ver})" if ver else ""))
    return artist, track


def _norm_words(t: str) -> str:
    """Words for matching song names - keeps Arabic, Cyrillic etc. letters (ASCII-only made every Arabic title empty)."""
    return re.sub(r"[\W_]+", " ", str(t).lower().replace("'", "")).strip()


def _title_match(wanted: str, found: str) -> bool:
    """Loose song-title match (fan uploads name songs loosely: 'Baby Please Don't Cry' = 'Baby Don't Cry (Keep Ya
    Head Up II)'): at least 3/4 of the wanted words appear, and the found title isn't a different, much longer name."""
    w = set(_norm_words(re.sub(r"\(.*?\)|\[.*?\]", "", wanted)).split())
    f = set(_norm_words(found).split())
    if not w:
        return False
    return len(w & f) / len(w) >= 0.75 and len(f - w) <= len(w) + 6


def _official_length(artist: str, track: str):
    """The SONG's real length from music catalogues (Apple Music/iTunes, Deezer, MusicBrainz - what Spotify and the
    stores sell), not the video's. Returns (seconds, [sources]) when they agree, else (None, [])."""
    if not artist or not track:
        return None, []
    cf = os.path.join(REF_CACHE_DIR, "official_len.json")
    key = f"{artist}|{track}".lower()
    try:
        cache = _json.load(open(cf, encoding="utf-8"))
    except Exception:
        cache = {}
    if key in cache:
        return cache[key]["sec"], cache[key]["src"]
    a0 = (_norm_words(artist).split() or [""])[0]
    t0 = _norm_words(re.sub(r"\(.*?\)|\[.*?\]", "", track))
    ver0 = {w.lower() for w in _VERSION_WORDS.findall(track)}
    def same(ar, ti):
        ti_ = _norm_words(re.sub(r"\(.*?\)|\[.*?\]", "", ti))
        if {w.lower() for w in _VERSION_WORDS.findall(ti)} != ver0:
            return False   # a remix is not the original (and the reverse)
        return bool(t0) and (not a0 or a0 in _norm_words(ar)) and (t0 == ti_ or t0 in ti_ or ti_ in t0 or _title_match(track, ti))
    found = []
    q = _uparse.quote(f"{artist} {track}")
    for store in ("", "&country=sa"):   # the Saudi store lists Arabic releases the US store doesn't
        try:
            hit = False
            for r_ in (_web_json(f"https://itunes.apple.com/search?term={q}&entity=song&limit=10{store}") or {}).get("results", []):
                if r_.get("trackTimeMillis") and same(r_.get("artistName", ""), r_.get("trackName", "")):
                    found.append(("Apple Music", r_["trackTimeMillis"] / 1000.0)); hit = True; break
            if hit:
                break
        except Exception:
            pass
    try:
        dq = _uparse.quote(f'artist:"{artist}" track:"{track}"')
        for r_ in (_web_json(f"https://api.deezer.com/search?q={dq}&limit=10") or {}).get("data", []):
            if r_.get("duration") and same((r_.get("artist") or {}).get("name", ""), r_.get("title", "")):
                found.append(("Deezer", float(r_["duration"]))); break
    except Exception:
        pass
    try:
        mq = _uparse.quote(f'recording:"{track}" AND artist:"{artist}"')
        for r_ in (_web_json(f"https://musicbrainz.org/ws/2/recording?query={mq}&fmt=json&limit=10") or {}).get("recordings", []):
            ac = " ".join(c.get("name", "") for c in (r_.get("artist-credit") or []) if isinstance(c, dict))
            if r_.get("length") and same(ac, r_.get("title", "")):
                found.append(("MusicBrainz", r_["length"] / 1000.0)); break
    except Exception:
        pass
    if not found:
        return None, []
    med = float(np.median([d for _, d in found]))
    agree = [(n_, d) for n_, d in found if abs(d - med) <= 5]
    if len(found) >= 2 and len(agree) < 2:
        return None, []   # the catalogues disagree (different versions) - don't guess
    sec, src = round(float(np.median([d for _, d in agree])), 1), [n_ for n_, _ in agree]
    try:
        cache[key] = {"sec": sec, "src": src}
        _json.dump(cache, open(cf, "w", encoding="utf-8"))
    except Exception:
        pass
    return sec, src


_VERSION_WORDS = re.compile(r"(?i)\b(remix|rmx|flip|bootleg|rework|refix|vip|sped\s*up|slowed|live|acoustic|instrumental|cover)\b"
                            r"|\b(?!official\b|radio\b|clean\b|explicit\b|album\b|extended\b|original\b|full\b|short\b|music\b|video\b)[a-z&-]+\s+version\b")
_VERSION_ANY = re.compile(r"(?i)\b(?!official\b|radio\b|clean\b|explicit\b|album\b|extended\b|original\b|full\b|short\b|music\b|video\b)"
                          r"[a-z&-]+\s+(remix|version|flip|rework|cover)\b|\bcover\b")
# remixes AND genre re-versions/covers ('Reggae Version', 'Afro cover') - the team compares them with the original
_REMIX_WORDS = re.compile(r"(?i)\b(remix|rmx|flip|bootleg|rework|refix|vip|cover|mashup)\b|\b(?!official\b|radio\b|clean\b|explicit\b|album\b|"
                          r"extended\b|original\b|full\b|short\b|music\b|video\b)[a-z&-]+\s+version\b")
_BAD_VERSION = re.compile(r"(?i)\b(sped\s*up|slowed|reverb|nightcore|8d|cover|karaoke|instrumental|remix|live|acoustic|loop|1 hour|extended)\b")


def _clean_audio_upload(artist: str, track: str, sec):
    """The same song as a plain audio upload ('Artist - Topic' album audio first) whose length matches the catalogues
    (sec=None: no catalogue length known -> any normal song length, the artist's own upload only)."""
    try:
        out = subprocess.run([*YTDLP_CMD, "--flat-playlist", "-J",
                              *(["--js-runtimes", f"node:{NODE_EXE}"] if os.path.exists(NODE_EXE) else []),
                              f"ytsearch10:{artist} {track} audio"], capture_output=True, text=True, encoding="utf-8",
                             errors="ignore", timeout=60).stdout
        ents = (_json.loads(out) if out.strip().startswith("{") else {}).get("entries") or []
    except Exception:
        return None
    t0 = _norm_words(re.sub(r"\(.*?\)|\[.*?\]", "", track))
    a0 = (_norm_words(artist).split() or [""])[0]
    allowed_bad = set(w.lower() for w in _BAD_VERSION.findall(track))
    best = None
    for e in ents:
        d, ti, ch = e.get("duration"), str(e.get("title") or ""), str(e.get("channel") or e.get("uploader") or "")
        if not d or (abs(float(d) - sec) > 3 if sec else not 90 <= float(d) <= 420):
            continue
        if t0 not in _norm_words(ti) and not _title_match(track, ti):
            continue
        if not sec and not (ch.lower().endswith("- topic") or (a0 and a0 in _norm_words(ch))):
            continue   # without a catalogue length, only the artist's own channel is trusted
        if set(w.lower() for w in _BAD_VERSION.findall(ti)) - allowed_bad:
            continue   # sped up / cover / live ... is not the song
        rank = (0 if ch.lower().endswith("- topic") else 1 if a0 and a0 in _norm_words(ch) else 2, abs(float(d) - sec) if sec else 0)
        if best is None or rank < best[0]:
            best = (rank, e.get("url") or f"https://www.youtube.com/watch?v={e.get('id')}", ti, ch)
    return None if best is None else {"url": best[1], "title": best[2], "channel": best[3]}


def _song_not_video(url: str, mp3: str) -> str:
    """A music video is not the song: skits, spoken intros, outro scenes. The Researcher checks the song's real length
    in the catalogues; if the video is longer, he uses the official audio upload, or cuts the song out of the video.
    Rewrites `mp3` in place (cached), returns a note for the team meeting ('' when the link was already the song)."""
    info = _yt_info(url)
    vid = float(info.get("duration") or 0)
    artist, track = _identify_song(info)
    sec, src = _official_length(artist, track)
    if not sec or not vid or vid <= sec + 6:
        return ""
    head = (f"the link is a video ({_tc.mmss(vid)}) - the song itself is {_tc.mmss(sec)} ({', '.join(src)}); "
            f"{vid - sec:.0f}s of it isn't the song")
    up = _clean_audio_upload(artist, track, sec)
    if up:
        try:
            clean, _t = _download_yt_audio(up["url"], trim_intro=False, song_check=False)
            shutil.copyfile(clean, mp3)
            return head + f" -> used the official audio instead ('{up['title'][:60]}' by {up['channel'][:30]})"
        except Exception as e:
            _warn(f"official audio download failed ({str(e)[-60:]}) - cutting the song out of the video instead")
    segs = _tc.find_song_span(mp3, sec, FFMPEG)
    if not segs:
        return head + " -> couldn't find the song's edges by listening, used the whole video"
    total = sum(b - a for a, b in segs)
    if abs(total - sec) > 5:
        return head + " -> the cut wasn't confident (length didn't match), used the whole video"
    tmp = mp3[:-4] + "_song.mp3"
    parts = ";".join(f"[0:a]atrim={a:.2f}:{b:.2f},asetpts=N/SR/TB,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.03:.2f}:d=0.03[s{i}]"
                     for i, (a, b) in enumerate(segs))
    fc = parts + ";" + "".join(f"[s{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[o]"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp3, "-filter_complex", fc, "-map", "[o]", *MP3_ARGS, tmp],
                   check=True, capture_output=True)
    os.replace(tmp, mp3)
    removed = [f"{_tc.mmss(a)}-{_tc.mmss(b)}" for a, b in
               [(0.0, segs[0][0])] + [(segs[i][1], segs[i + 1][0]) for i in range(len(segs) - 1)] + [(segs[-1][1], vid)] if b - a >= 1.5]
    return head + f" -> no clean audio upload found; cut the non-song parts out of the video ({', '.join(removed)})"


# 21 Dec (MooNxShaDoOW: "if yt blocks access ask user for a Spotify link or any alternative"): music-service links give
# the song's name (public page / API, no account); the audio then comes from SoundCloud, which YouTube's bot check can't block
_SERVICE_RX = re.compile(r"(?i)^https?://(open\.spotify\.com|music\.apple\.com|itunes\.apple\.com|(?:www\.)?deezer\.com)/")
YT_BLOCKED_ASK = ("Send the same song another way: a Spotify, Apple Music or Deezer link (the studio finds the song by its "
                  "name on SoundCloud), a SoundCloud link, or the song's MP3 file on your PC.")


def _web_text(url: str, timeout: float = 8.0) -> str:
    """GET a web page as text (for a service page's title). Failures are logged like _web_json's."""
    req = _ureq.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "en"})
    try:
        with _ureq.urlopen(req, timeout=timeout, context=_SSL_CTX["ctx"]) as r:
            return r.read(600000).decode("utf-8", "ignore")
    except Exception as e:
        try:
            with open(os.path.join(LOG_DIR, "web_errors.log"), "a", encoding="utf-8") as fh:
                fh.write(f"{_stamp()} {url[:120]} -> {type(e).__name__}: {str(e)[:200]}\n")
        except Exception:
            pass
        return ""


def _song_from_service(url: str) -> str:
    """A Spotify / Apple Music / Deezer link -> 'Artist - Title' (empty if the service doesn't say)."""
    import html as _html
    u = str(url).strip()
    try:
        if "spotify.com" in u:
            page = _web_text(u)
            m = re.search(r"<title>([^<]*)</title>", page)
            t = _html.unescape(m.group(1)) if m else ""
            m = re.match(r"^(.*?) - (?:song|single|album)(?: and lyrics)? by (.*?) \| Spotify", t)
            if m:
                return f"{m.group(2).strip()} - {m.group(1).strip()}"
            ti = re.search(r'property="og:title" content="([^"]*)"', page)
            de = re.search(r'property="og:description" content="([^"]*)"', page)
            if ti and de:
                parts = [x.strip() for x in _html.unescape(de.group(1)).split("·")]
                artist = parts[1] if parts and parts[0].lower().startswith(("song", "listen")) and len(parts) > 1 else parts[0]
                return f"{artist} - {_html.unescape(ti.group(1)).strip()}"
            return ""
        if "apple.com" in u:
            m = re.search(r"[?&]i=(\d+)", u) or re.search(r"/(\d+)(?:\?|$)", u)
            if m:
                j = _web_json(f"https://itunes.apple.com/lookup?id={m.group(1)}")
                r_ = (j.get("results") or [{}])[0]
                if r_.get("trackName"):
                    return f"{r_.get('artistName', '')} - {r_['trackName']}".strip(" -")
            return ""
        if "deezer.com" in u:
            m = re.search(r"/track/(\d+)", u)
            if m:
                j = _web_json(f"https://api.deezer.com/track/{m.group(1)}")
                if j.get("title"):
                    return f"{(j.get('artist') or {}).get('name', '')} - {j['title']}".strip(" -")
    except Exception:
        return ""
    return ""


def _same_song(want: str, got: str) -> bool:
    """Is the downloaded upload really the song asked for? Every word of its title (and the artist's first word) appears."""
    norm = lambda x: re.sub(r"[^a-z0-9\u0600-\u06ff ]+", " ", str(x).lower().replace("&", " and "))
    artist, _, title = want.partition(" - ")
    title = re.sub(r"(?i)\s*[\(\[][^\)\]]*[\)\]]|\s+-\s+.*$|\s+(feat|ft)\.?\s.*$", "", title)   # (feat. X), - Remastered
    words = [w for w in norm(title or want).split() if len(w) > 1 or w.isdigit()]
    g_ = norm(got)
    a_ = norm(artist).split()
    return bool(words) and all(w in g_.split() for w in words) and (not a_ or a_[0] in g_.split() or not title)


LINK_MAX_SEC = 1800   # half an hour: a long video can still hold a short song; a whole mix is not even downloaded


def _download_yt_audio(query_or_url: str, trim_intro: bool = True, song_check: bool = True, max_sec: int = 0) -> tuple[str, str]:
    """Returns (mp3_path, real_title). Accepts a YouTube / SoundCloud link, a Spotify / Apple Music / Deezer link (found
    by name on SoundCloud), or a search text (YouTube first; SoundCloud when YouTube is blocking downloads)."""
    import glob
    q = str(query_or_url).strip()
    os.makedirs(REF_CACHE_DIR, exist_ok=True)
    safe_q = _safe_slug(q, "ytref")
    cached_mp3 = os.path.join(REF_CACHE_DIR, f"{safe_q}.mp3")
    title_file = os.path.join(REF_CACHE_DIR, f"{safe_q}.title.txt")
    own_ = _song_file.find(q, LOG_DIR)                                        # a song file from this PC: its copy is the download
    if own_:
        if not os.path.exists(cached_mp3):
            shutil.copyfile(own_["path"], cached_mp3 + ".part")
            os.replace(cached_mp3 + ".part", cached_mp3)
        with open(title_file, "w", encoding="utf-8") as tf:
            tf.write(own_["title"])
    if not os.path.exists(cached_mp3):
        new_mp3 = os.path.join(REF_CACHE_DIR, f"{safe_q}_new.mp3")            # (its own name only when everything is done: half a download was taken for the song next time)
        out_tmpl = os.path.join(REF_CACHE_DIR, f"{safe_q}_new.%(ext)s")
        batch_file = os.path.join(REF_CACHE_DIR, f"{safe_q}_query.txt")
        want_ = ""
        if _SERVICE_RX.match(q):
            want_ = _song_from_service(q)
            if not want_:
                raise RuntimeError("couldn't read the song's name from that link. " + YT_BLOCKED_ASK)
            _RESEARCH.setdefault("notes", []).append(f"the link is '{want_}' - its audio comes from SoundCloud")
            target_line = f"scsearch5:{want_}\n"
        elif q.startswith(("http://", "https://")):
            target_line = f"{q}\n"
        else:
            q_clean = q if re.search(r"(?i)\b(official audio|audio|lyrics|radio edit)\b", q) else f"{q} official audio"
            target_line = f"ytsearch5:{q_clean}\n"
        is_url = q.startswith(("http://", "https://")) and not want_

        def _run(line):
            for old_ in glob.glob(glob.escape(new_mp3[:-4]) + ".*"):
                os.remove(old_)
            with open(batch_file, "w", encoding="utf-8") as bf:
                bf.write(line)
            r_ = subprocess.run([*YTDLP_CMD, "--batch-file", batch_file, "-f", "ba/b", "-x", "--audio-format", "mp3",
                                 "--ffmpeg-location", FFMPEG_DIR, "--no-playlist",
                                 *(["--js-runtimes", f"node:{NODE_EXE}"] if os.path.exists(NODE_EXE) else []),
                                 "--remote-components", "ejs:github",
                                 "--match-filter", f"duration <=? {LINK_MAX_SEC}" if is_url else f"duration < {int(max_sec or MAX_SOURCE_SEC)}",
                                 "--max-downloads", "1",
                                 "--no-simulate", "-O", "after_move:%(title)s", "-o", out_tmpl],
                                capture_output=True, text=True, encoding="utf-8", errors="ignore", stop=_stop_point)
            if os.path.exists(new_mp3) and r_.returncode not in (0, 101) and not (r_.stdout or "").strip():   # (101: one song was enough; the title is printed when the file is finished)
                os.remove(new_mp3)
            try:
                os.makedirs(LOG_DIR, exist_ok=True)
                with open(os.path.join(LOG_DIR, "ytdlp_last.log"), "w", encoding="utf-8") as lf:
                    lf.write(f"query: {q}\nsearched: {line.strip()}\nreturncode: {r_.returncode}\n--- stdout ---\n{r_.stdout}\n--- stderr ---\n{r_.stderr}")
            except Exception:
                pass
            return r_
        try:
            res = _run(target_line)
            blocked = bool(re.search(r"(?i)not a bot|sign in to confirm", res.stderr or ""))
            if not os.path.exists(new_mp3) and blocked and not is_url and not want_:   # a song NAME: SoundCloud instead
                want_ = re.sub(r"(?i)\s*\b(official audio|official video|lyrics)\b", "", q).strip()
                res = _run(f"scsearch5:{want_}\n")
            if not os.path.exists(new_mp3):
                if is_url and res.returncode in (0, 101) and not (res.stderr or "").strip():   # nothing went wrong and nothing came: the length limit
                    raise RuntimeError(_song_file.TOO_LONG)
                if blocked and is_url:
                    raise RuntimeError("YouTube is blocking downloads from this connection for now (its bot check - usually "
                                       "after many downloads in one day; it lifts on its own within a few hours). " + YT_BLOCKED_ASK)
                if want_:
                    raise RuntimeError(f"'{want_}' wasn't found on SoundCloud. Try a SoundCloud link, or the song's MP3 file on your PC.")
                msg = res.stderr.strip()[-250:] or "no result under the length limit"
                raise RuntimeError(f"yt-dlp: {msg}. Try another link to the same song (an 'Official Audio' upload works best)")
            got_ = (res.stdout.strip().splitlines() or [""])[-1].strip()
            if want_ and not _same_song(want_, got_):                          # SoundCloud's search found something else
                raise RuntimeError(f"SoundCloud only had '{got_[:80]}', not '{want_}'. Try a SoundCloud link, or the song's MP3 file on your PC.")
            title = (res.stdout.strip().splitlines() or [q])[-1].strip() or q
            with open(title_file, "w", encoding="utf-8") as tf:
                tf.write(title)
            if song_check and is_url:
                try:   # a music video is not the song -> the official length decides what the song is
                    note_ = _song_not_video(q, new_mp3)
                except Exception as e:
                    note_ = ""
                    _warn(f"song-vs-video check skipped ({str(e)[-60:]})")
                if note_:
                    with open(cached_mp3[:-4] + ".song.txt", "w", encoding="utf-8") as nf:
                        nf.write(note_)
            if is_url and song_check and _song_file.seconds(new_mp3, FFMPEG) > _song_file.LONG:   # (after the check: the video of a four-minute song may run fourteen)
                raise RuntimeError(_song_file.TOO_LONG)
            os.replace(new_mp3, cached_mp3)
        finally:
            for old_ in (batch_file, *glob.glob(glob.escape(new_mp3[:-4]) + ".*")):
                try:
                    os.remove(old_)
                except OSError:
                    pass
    title = q
    if os.path.exists(title_file):
        with open(title_file, encoding="utf-8") as tf:
            title = tf.read().strip() or q
    note_file = cached_mp3[:-4] + ".song.txt"
    if song_check and os.path.exists(note_file):   # tell the team (also on 'another take', from the cache)
        try:
            n_ = open(note_file, encoding="utf-8").read().strip()
            if n_ and n_ not in (_RESEARCH.get("notes") or []):
                _RESEARCH.setdefault("notes", []).append(n_)
        except Exception:
            pass
    return (_trim_leading_intro(cached_mp3) if trim_intro else cached_mp3), title
