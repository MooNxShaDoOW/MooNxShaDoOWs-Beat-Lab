"""MooNxShaDoOW's Beat Lab - studio part 11: the researcher (team member #1): loose wording, songs and styles from the internet.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
# ============================================================================================================
# RESEARCHER (team member #1): understands loose wording and looks up unknown styles on the internet
# ============================================================================================================
_RESEARCH = {"notes": []}   # what the researcher found for the current request (shown in the team meeting)
_SPELLING = [(r"\bhip\s*-?\s*hop\b|\bhiphop\b", "hip hop"), (r"\bwest\s*-?\s*coast\b", "west coast"), (r"\beast\s*-?\s*coast\b", "east coast"),
             (r"\b(\d0)\s*'\s*s\b|\b(\d0)s\b", r"\1\2s"), (r"\brnb\b|\br\s*n\s*b\b", "r&b"), (r"\blofi\b|\blo\s+fi\b", "lo-fi"),
             (r"\bdnb\b|\bd\s*&\s*b\b", "drum and bass"), (r"\bgfunk\b", "g-funk"), (r"\bboombap\b", "boom bap"),
             (r"\bsynth\s*wave\b", "synthwave"), (r"\bafro\s*beats?\b", "afrobeats"), (r"\bnew\s*jack\s*swing\b", "new jack swing")]
_STOP = set("""make makes made create give me a an the like beat beats instrumental song track style vibe vibes type kind sound
sounding with and in of for to it its it's this that please some lock locked tight best high quality hq version versions take takes
quick fast no effects fx short long verses verse hook first bar bars bpm minor major key notes melody same follow closely
remake restyle swap change turn into as new another one two three i want need my just really very more less similar
inspired by instruments instrument sounds using use replace replaced swapped keep keeping
remix remixes remixed rmx link vocals vocal voice mode extended mix club""".split())   # 18 Dec: 'couldn't look up remix'
_SOUND_WORDS = ["talk box", "talkbox", "synthesizer", "synth lead", "whistle", "funk bass", "slap bass", "808", "sub bass",
                "sample", "chopped samples", "vinyl", "piano", "rhodes", "organ", "strings", "brass", "horns", "guitar",
                "choir", "vocal chops", "flute", "bells", "pads", "arpeggio", "breakbeat", "hi-hat rolls", "cowbell",
                "tamborzao", "dembow", "log drum", "steel drum", "saxophone", "distorted", "reverb", "lo-fi", "orchestral"]


def _normalize_request(text: str) -> tuple:
    """Standard spelling for loose style words. Returns (normalized text, [what was re-read])."""
    t, changed = str(text or ""), []
    for pat, rep_ in _SPELLING:
        new = re.sub(pat, rep_, t, flags=re.I)
        if new != t:
            changed.append(re.search(pat, t, re.I).group(0).strip() + " -> " + re.sub(pat, rep_, re.search(pat, t, re.I).group(0), flags=re.I).strip())
            t = new
    return t, changed


_INSTRUMENT_WORDS = ["electric guitar", "acoustic guitar", "guitar", "piano", "synthesizer", "synth", "strings", "violin", "cello",
                     "organ", "bass guitar", "bassline", "808", "drum machine", "horns", "brass", "trumpet", "saxophone", "flute",
                     "talk box", "choir", "harp", "bells", "rhodes", "keyboard", "orchestra", "oud", "sitar", "accordion", "whistle",
                     "turntable", "scratching"]


def _yt_info(url: str) -> dict:
    """YouTube metadata (no download) via yt-dlp, cached: title, artist, track, uploader, tags, description, year."""
    own_ = _song_file.info(url, LOG_DIR)                                      # a song file from this PC: nothing to ask for
    if own_ is not None:
        return own_
    if not str(url).startswith(("http://", "https://")) or not os.path.exists(YTDLP):
        return {}
    cf = os.path.join(REF_CACHE_DIR, "ytinfo.json")
    try:
        with open(cf, encoding="utf-8") as fh:
            cache = _json.load(fh)
    except Exception:
        cache = {}
    if url in cache:
        return cache[url]
    try:
        out = subprocess.run([*YTDLP_CMD, "--skip-download", "--no-playlist", "-J",
                              *(["--js-runtimes", f"node:{NODE_EXE}"] if os.path.exists(NODE_EXE) else []),
                              "--remote-components", "ejs:github", url],
                             capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=60).stdout
        j = _json.loads(out) if out.strip().startswith("{") else {}
    except Exception:
        j = {}
    if not j:
        return {}
    info = {k: j.get(k) for k in ("title", "artist", "track", "uploader", "release_year", "upload_date", "duration")}
    info["tags"] = (j.get("tags") or [])[:30]
    info["description"] = str(j.get("description") or "")[:1500]
    try:
        cache[url] = info
        os.makedirs(REF_CACHE_DIR, exist_ok=True)
        with open(cf + ".tmp", "w", encoding="utf-8") as fh:
            _json.dump(dict(list(cache.items())[-200:]), fh)
        os.replace(cf + ".tmp", cf)
    except Exception:
        pass
    return info


def _wiki_titles(query: str, limit: int = 5) -> list:
    """Wikipedia full-text search (like the website's search box) -> article titles, best first."""
    res = _web_json("https://en.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=%d&srsearch=%s"
                    % (limit, _uparse.quote(query)), timeout=8)
    return [x.get("title", "") for x in (res.get("query") or {}).get("search", [])]


def _lyrics_structure(artist: str, track: str, sec=None) -> dict:
    """The song's STRUCTURE from its time-synced lyrics (LRCLIB, online): when the vocals start, where each chorus
    starts (lines that repeat), how many lines verse 1 has. Only these numbers are kept - the words themselves are
    never stored, shown or put in a report (lyrics are copyrighted)."""
    if not artist or not track:
        return {}
    cf = os.path.join(REF_CACHE_DIR, "lyrics_structure.json")
    key = f"v3|{artist}|{track}".lower()   # v2: sung intros are no longer counted as chorus 1; v3: where each chorus ENDS too
    try:
        cache = _json.load(open(cf, encoding="utf-8"))
    except Exception:
        cache = {}
    if key in cache:
        return cache[key]
    recs = _web_json("https://lrclib.net/api/search?" + _uparse.urlencode({"track_name": track, "artist_name": artist})) or []
    a0 = (_norm_words(artist).split() or [""])[0]
    ver0 = {w.lower() for w in _VERSION_WORDS.findall(track)}
    pick = None
    for r_ in recs if isinstance(recs, list) else []:
        ti, ar = str(r_.get("trackName") or ""), str(r_.get("artistName") or "")
        if not r_.get("syncedLyrics") or (a0 and a0 not in _norm_words(ar)):
            continue
        if {w.lower() for w in _VERSION_WORDS.findall(ti)} != ver0 or not _title_match(track, ti):
            continue
        if sec and r_.get("duration") and abs(float(r_["duration"]) - float(sec)) > 6:
            continue
        pick = r_
        break
    if not pick:
        cache[key] = {}
        return {}
    dur_lr = float(pick.get("duration") or 0)   # the synced track's length: its times only fit audio of the same length
    lines = []
    for mm, ss, txt in re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*([^\n\r]*)", pick["syncedLyrics"]):
        w = _norm_words(txt)
        if w:
            lines.append((int(mm) * 60 + float(ss), w))
    pick = None   # drop the record (and its words) right away
    if len(lines) < 8:
        return {}
    from collections import Counter
    cnt = Counter(w for _, w in lines if len(w.split()) >= 2)
    rep_ = [cnt.get(w, 0) >= 2 for _, w in lines]
    choruses, ends, i = [], [], 0
    while i < len(lines):   # a chorus = a run of 2+ repeated lines (one odd line inside is allowed)
        if rep_[i]:
            j, miss = i, 0
            while j + 1 < len(lines) and (rep_[j + 1] or (miss == 0 and j + 2 < len(lines) and rep_[j + 2])):
                miss += 0 if rep_[j + 1] else 1
                j += 1
            if j - i + 1 >= 2:
                choruses.append(lines[i][0])
                # where it ends: the next line starts (the last line's own length, ~4 s, when the song ends there)
                ends.append(min(lines[j + 1][0] if j + 1 < len(lines) else lines[j][0] + 4.0, lines[i][0] + 45.0))
            i = j + 1
        else:
            i += 1
    merged, spans_ = [], []
    for t_, e_ in zip(choruses, ends):
        if not merged or t_ - merged[-1] > 12:
            merged.append(t_)
            spans_.append([t_, e_])
        else:
            spans_[-1][1] = max(spans_[-1][1], e_)
    # a repeated bit with under 4 verse lines before it is a sung INTRO, not chorus 1 (18 Dec: Ice Cube 'You Know How
    # We Do It' - 'chorus at 0:07, verse 1 = 1 line'; the real choruses are 0:57, 1:49, 2:44)
    intro_ = None
    if len(merged) >= 2 and sum(1 for (t_, _w), r in zip(lines, rep_) if not r and t_ < merged[0]) < 4:
        intro_ = merged.pop(0)
        spans_.pop(0)
    v1 = sum(1 for (t_, _w), r in zip(lines, rep_) if not r and (not merged or t_ < merged[0]))
    out = {"vocal_start": round(lines[0][0], 1), "chorus": [round(t_, 1) for t_ in merged[:4]], "verse1_lines": v1,
           "chorus_spans": [[round(a_, 1), round(b_, 1)] for a_, b_ in spans_[:4]],
           "duration": round(dur_lr, 1),
           "lines": len(lines), "source": "LRCLIB synced lyrics", "intro_hook": round(intro_, 1) if intro_ is not None else None}
    lines = None
    cache[key] = out   # numbers only
    try:
        _json.dump(cache, open(cf, "w", encoding="utf-8"))
    except Exception:
        pass
    return out


def _structure_note(st: dict, whose: str) -> str:
    if not st:
        return ""
    ch = ", ".join(_tc.mmss(t_) for t_ in st.get("chorus") or []) or "no repeated chorus found"
    return (f"{whose} structure from its synced lyrics (online, words not kept): vocals from {_tc.mmss(st['vocal_start'])}, "
            + (f"sung intro at {_tc.mmss(st['intro_hook'])}, " if st.get("intro_hook") is not None else "")
            + f"chorus at {ch}" + (f"; verse 1 = {st['verse1_lines']} lines" if st.get("verse1_lines") else ""))


def _remix_original(info: dict, artist: str, track: str) -> dict:
    """The link is a REMIX: who remixed it, and the ORIGINAL song (official audio) measured - tempo, tone, genre -
    so the team can see what the remixer changed. {} when the link is not a remix or the original can't be found."""
    blob = f"{info.get('title') or ''} {track}"
    if not _REMIX_WORDS.search(blob):
        return {}
    m = re.search(r"[\(\[]\s*([^\(\)\[\]]*?)\s*(remix|rmx|flip|bootleg|rework|refix)\s*[\)\]]", blob, re.I)
    remixer = (m.group(1).strip() if m else "") or ""
    gv = re.search(r"(?i)\b([a-z&-]+)\s+version\b", blob)
    kind = (f"{gv.group(1).lower()} version" if gv and gv.group(1).lower() not in ("official", "radio", "clean", "explicit", "album",
            "extended", "original", "full", "short", "music", "video") else "cover" if re.search(r"(?i)\bcover\b", blob) else "remix")
    if kind != "remix" and not remixer:
        up_ = str(info.get("uploader") or "")
        remixer = up_ if up_ and _norm_words(artist) not in _norm_words(up_) else ""
    base = re.sub(r"(?i)\s*[\(\[][^\)\]]*\b(remix|rmx|flip|bootleg|rework|refix|vip|version|cover)\b[^\)\]]*[\)\]]", "", track)
    base = re.sub(r"(?i)\s+[-–]\s+[^-–]*\b(remix|rmx|flip|bootleg|rework|refix)\b.*$", "", base)
    base = _VERSION_ANY.sub("", re.sub(r"(?i)\bofficial\b", "", base))
    base = re.sub(r"\s+", " ", base).strip(" -–")
    out = {"remixer": remixer, "base": base, "artist": artist, "kind": kind}
    if not base or base.lower() == track.lower():
        return out
    sec, src = _official_length(artist, base)
    up = _clean_audio_upload(artist, base, sec)   # without a catalogue length: the artist's own upload
    if not up:
        return out
    try:
        path, _t = _download_yt_audio(up["url"], trim_intro=False, song_check=False)
        prof = _tc.mix_profile(path, FFMPEG)
        try:   # the original's instruments (for 'what the swap changed')
            out["instruments"] = _cr.instruments_of(path, FFMPEG) if _cr is not None else {}
        except Exception:
            pass
        bpm_o, steady_o = _tc._tempo(_tc._onset(_tc._decode(path, ffmpeg=FFMPEG, seconds=120)))
        bpm_o = float(bpm_o)
        gen_o = ""
        try:
            g_, _src = _web_genres(f"{artist} - {base}", up["url"])
            gen_o = (g_ or [""])[0]
        except Exception:
            pass
        if not sec:
            try:
                sec = float(librosa.get_duration(path=path))
            except Exception:
                sec = 0.0
        out.update(found=True, sec=sec, bpm=round(bpm_o), steady=round(float(steady_o), 2), profile=prof, genre=gen_o,
                   url=up["url"], title=up["title"])
        try:
            out["structure"] = _lyrics_structure(artist, base, sec)
        except Exception:
            pass
    except Exception as e:
        out["error"] = str(e)[-60:]
    return out


def _pct(x) -> str:
    x = float(x or 0) * 100
    return f"{x:.1f}%" if x < 10 else f"{x:.0f}%"


def _remix_moves(rx: dict, bpm_r: float, genre_r: str, prof_r: dict) -> tuple:
    """Compare the original with the linked remix -> (what the remixer changed, prompt words that push it further)."""
    moves, push = [], []
    o = rx.get("profile") or {}
    bo = float(rx.get("bpm") or 0)
    if rx.get("steady") is not None and rx["steady"] < 0.2:
        bo = 0.0   # no steady beat in the original (a ballad without drums) - its tempo can't be read reliably
        moves.append("the original has no steady beat - the version added the groove")
    def fold(b_):   # detectors often read double/half speed: compare both inside 70-140 BPM
        while b_ > 140:
            b_ /= 2.0
        while 0 < b_ < 70:
            b_ *= 2.0
        return b_
    bo, bpm_r = fold(bo), fold(float(bpm_r or 0))
    if bo and bpm_r:
        ratio = bpm_r / bo
        if 0.92 < ratio < 1.08 or 1.9 < ratio < 2.1 or 0.47 < ratio < 0.53:
            if not 0.92 < ratio < 1.08:
                moves.append(f"{'double' if ratio > 1 else 'half'}-time feel ({bo:.0f} -> {bpm_r:.0f} BPM)")
        else:
            moves.append(f"tempo {bo:.0f} -> {bpm_r:.0f} BPM ({'faster' if ratio > 1 else 'slower'})")
    if rx.get("genre") and genre_r and _gs_fam(rx["genre"]) != _gs_fam(genre_r):
        moves.append(f"genre {rx['genre']} -> {genre_r}")
    if o and prof_r:
        db = prof_r.get("bass", 0) - o.get("bass", 0)
        if db > 0.08:
            hh_ = _gs_fam(genre_r) == "hiphop"
            moves.append(f"heavier low end ({_pct(o['bass'])} -> {_pct(prof_r['bass'])} bass)")
            push.append("even heavier sub-bass 808" if hh_ else "deep, full bass line")
        elif db < -0.08:
            moves.append(f"lighter low end ({_pct(o['bass'])} -> {_pct(prof_r['bass'])})"); push.append("tight, cleaner low end")
        hr = (prof_r.get("high", 0) + 0.002) / (o.get("high", 0) + 0.002)
        if hr > 1.4:
            moves.append("brighter top"); push.append("crisp bright top end")
        elif hr < 0.7:
            moves.append("darker, warmer top"); push.append("warm smooth top end")
        dw = prof_r.get("width", 0) - o.get("width", 0)
        if dw > 0.08:
            moves.append("wider stereo"); push.append("wide stereo image")
        elif dw < -0.08:
            moves.append("more centred / mono-punchy")
        dl = (prof_r.get("lufs") or -14) - (o.get("lufs") or -14)
        if dl > 2:
            moves.append("louder, fuller master")
            push.append("hard-hitting loud mix" if _gs_fam(genre_r) in ("hiphop", "electronic", "rock") else "full, polished loud mix")
    return moves, push


def _research_song(url: str) -> dict:
    """The Researcher studies the linked SONG: who made it, when, its genre, instruments, producers, samples, tempo/key
    (YouTube metadata + the song's Wikipedia article). Returns {notes, instruments, genre, artist, track}."""
    out = {"notes": [], "instruments": [], "genre": "", "artist": "", "track": ""}
    info = _yt_info(url)
    title = str(info.get("title") or "")
    artist, track = _identify_song(info)
    out["artist"], out["track"] = artist, track
    try:   # the song's structure from its synced lyrics (where the choruses are, verse length) - numbers only
        st_ = _lyrics_structure(artist, track, info.get("duration"))
        if st_:
            out["structure"] = st_
            out["notes"].append(_structure_note(st_, "the song's"))
    except Exception as e:
        out["notes"].append(f"lyrics structure skipped ({str(e)[-40:]})")
    try:   # a remix link: find and measure the original, so the team can compare
        rx = _remix_original(info, artist, track)
        if rx:
            out["remix"] = rx
            who = f" by {rx['remixer']}" if rx.get("remixer") else ""
            out["notes"].append(f"this link is a {rx.get('kind', 'remix').upper()}{who} of '{rx.get('base') or track}' by {artist}" +
                                (f" - found the original '{str(rx.get('title') or '')[:60]}' ({_tc.mmss(rx['sec'])}, {rx.get('bpm')} BPM"
                                 + (f", {rx['genre']}" if rx.get("genre") else "") + ") to compare"
                                 if rx.get("found") else " - couldn't find the original's audio, comparing by ear only"))
    except Exception as e:
        out["notes"].append(f"remix check skipped ({str(e)[-50:]})")
    if not track:
        return out
    year = info.get("release_year")
    up_year = str(info.get("upload_date") or "")[:4] or None   # the YouTube upload, NOT the song's release
    prod = re.search(r"(?i)\b(?:prod(?:uced)?\.?\s*(?:by)?|beat by)\s*[:\-]?\s*([A-Z0-9][\w$&.' ]{1,40})", info.get("description", ""))
    text, src = "", []
    cf = os.path.join(REF_CACHE_DIR, "research.json")
    try:
        with open(cf, encoding="utf-8") as fh:
            cache = _json.load(fh)
    except Exception:
        cache = {}
    key = f"song|{artist}|{track}"
    if key in cache:
        text, wtitle = cache[key]
    else:
        wtitle = ""
        try:
            tw = set(re.findall(r"[a-z0-9]+", track.lower()))
            titles_ = _wiki_titles(f"{track} {artist} song")
            out["wiki_search"] = {"query": f"{track} {artist} song", "titles": titles_[:5], "rejected": []}
            for t_ in titles_:
                if tw and tw <= set(re.findall(r"[a-z0-9]+", t_.lower())):
                    pg = _web_json("https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&redirects=1&format=json&titles="
                                   + _uparse.quote(t_), timeout=10)
                    ex = next(iter((pg.get("query") or {}).get("pages", {}).values()), {}).get("extract", "")
                    if ex and (not artist or artist.split()[0].lower().rstrip(".") in ex[:3000].lower()):
                        text, wtitle = ex[:12000], t_
                        break
                    out["wiki_search"]["rejected"].append(f"{t_} ({'empty page' if not ex else 'artist not mentioned'})")
                else:
                    out["wiki_search"]["rejected"].append(f"{t_} (title doesn't contain '{track}')")
        except Exception as e:
            text = ""
            out.setdefault("wiki_search", {})["error"] = f"{type(e).__name__}: {str(e)[:80]}"
        if text:
            try:
                cache[key] = [text, wtitle]
                os.makedirs(REF_CACHE_DIR, exist_ok=True)
                with open(cf + ".tmp", "w", encoding="utf-8") as fh:
                    _json.dump(dict(list(cache.items())[-300:]), fh)
                os.replace(cf + ".tmp", cf)
            except Exception:
                pass
    facts = []
    if text:
        src.append("Wikipedia")
        g = _genres_in_text(text[:2500])
        out["genre"] = g[0] if g else ""
        low = text.lower()
        found = []
        for w in _INSTRUMENT_WORDS:
            if re.search(rf"\b{re.escape(w)}s?\b", low) and not any(w in f_ for f_ in found):
                found.append(w)
        out["instruments"] = found[:5]
        plain = re.sub(r"\b(Dr|Mr|Mrs|Ms|St|Jr|Sr|Mt|Vol|feat|ft)\.", r"\1", text)   # "Dr. Dre" is not a sentence end
        pm = re.search(r"(?i)produced by ([A-Z][^.;\n]{2,80})", plain)
        if pm:
            facts.append("produced by " + re.sub(r"\s+and\s+", " & ", pm.group(1)).strip())
        sm = re.search(r"(?i)\bsampl(?:es|ed|ing)\s+([^.;\n]{4,90})", plain)
        if sm:
            facts.append("samples " + sm.group(1).strip())
        bm = re.search(r"(?i)(\d{2,3})\s*(?:beats per minute|bpm)", text)
        if bm:
            facts.append(f"{bm.group(1)} BPM per the article")
        km = re.search(r"(?i)\bkey of ([A-G](?:[#b♯♭]|-flat|-sharp)?\s*(?:major|minor))", text)
        if km:
            facts.append("key of " + km.group(1))
        ym = re.search(r"(?i)released (?:on |in )?(?:[A-Z][a-z]+ (?:\d{1,2}, )?)?(\d{4})", text)
        year = year or (ym.group(1) if ym else None)
    if info:
        src.insert(0, "a song file on this PC" if _song_file.LINK.match(str(url)) else "YouTube")
    if prod and not any(f_.startswith("produced by") for f_ in facts):
        facts.append("prod. " + prod.group(1).strip())
    head = f"Song: {track}" + (f" by {artist}" if artist else "") + (f" ({year})" if year else f" (uploaded {up_year})" if up_year else "")
    if src:
        head += f" - {' + '.join(src)}"
    if out["genre"]:
        head += f": genre {out['genre']}"
    out["notes"].append(head)
    if out["instruments"]:
        out["notes"].append("instruments in the song: " + ", ".join(out["instruments"]))
    if facts:
        out["notes"].append("; ".join(facts[:4]))
    if not text:
        ws = out.get("wiki_search") or {}
        why = (f"error {ws['error']}" if ws.get("error") else
               f"searched '{ws.get('query', '')}', got {ws.get('titles') or 'nothing'}"
               + (f", rejected: {'; '.join(ws['rejected'][:3])}" if ws.get("rejected") else ""))
        out["notes"].append(f"no Wikipedia article used ({why}) - going by the song's own info and listening")
    return out


def _research_style(text: str) -> dict:
    """The Researcher: if the request names a style the library doesn't know, look it up (Wikipedia, free, no key),
    map it to the closest library genre and pull its signature sounds. Returns {genre, sounds, notes}."""
    out = {"genre": "", "sounds": [], "notes": []}
    clean = re.sub(r"https?://\S+", " ", str(text or ""))
    clean, changed = _normalize_request(clean)
    if changed:
        out["notes"].append("read your words as: " + "; ".join(changed))
    known = _genres_in_text(clean)
    said = re.match(r"(?is)(.*?)\bbeats?\b", clean)                            # 'make an r&b beat, hook early, ...': the genre stands before "beat", what follows are wishes
    if known and said and known[0] in _genres_in_text(said.group(1)):         # ("early" was looked up, and the page made hip hop of it)
        clean = said.group(1)
    rest = clean
    for g_ in _gs.GENRES:   # take out whole genre names first ("west coast", "hip hop", "drum and bass")
        rest = re.sub(g_["pat"], " ", rest, flags=re.I)
    words = [w for w in re.findall(r"[a-z&'\-]+", clean.lower()) if w not in _STOP and len(w) > 2]
    rest_words = [w for w in re.findall(r"[a-z&'\-]+", rest.lower()) if w not in _STOP and len(w) > 2]
    inst = {k.lower() for k in INSTRUMENT_PROFILES}
    try:                                                                      # every instrument the studio plays, word by word ("distorted lead")
        inst |= {w for n_ in list(_ins.SPECS) + list(_ins.SYNTHS) for w in re.findall(r"[a-z]+", str(_pretty(n_)).lower())}
    except Exception:
        pass
    unknown = [w for w in rest_words if w not in inst and w not in _MOODS and not re.match(r"^\d", w)]
    if known and not unknown:
        if changed:
            out["notes"].append(f"style = {', '.join(known[:2])} (in the studio's library)")
        return out
    if not unknown:
        return out
    phrase = " ".join(dict.fromkeys(words))[:60]
    cache_f = os.path.join(REF_CACHE_DIR, "research.json")
    try:
        with open(cache_f, encoding="utf-8") as fh:
            cache = _json.load(fh)
    except Exception:
        cache = {}
    if phrase in cache:
        hit = cache[phrase]
    else:
        hit = None
        try:
            titles = _wiki_titles(phrase + " music genre", 3) or _wiki_titles(phrase, 3)
            for title in titles[:2]:
                summ = _web_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + _uparse.quote(title.replace(" ", "_")), timeout=8)
                ext = str(summ.get("extract") or "")
                lead = (title + " " + re.split(r"(?<=[.!?])\s", ext)[0]).lower()
                relevant = any(u in lead for u in unknown)   # the page must really be about the unknown word
                if ext and relevant and re.search(r"(?i)\b(music(al)? genre|genre of|subgenre|microgenre|style of (popular |dance )?music|"
                                                  r"genre)\b", ext):
                    hit = {"title": title, "extract": ext[:700]}
                    break
        except Exception:
            hit = None
        if hit:
            try:
                cache[phrase] = hit
                os.makedirs(REF_CACHE_DIR, exist_ok=True)
                with open(cache_f + ".tmp", "w", encoding="utf-8") as fh:
                    _json.dump(dict(list(cache.items())[-300:]), fh)
                os.replace(cache_f + ".tmp", cache_f)
            except Exception:
                pass
    if not hit:
        out["notes"].append(f"couldn't look up '{' '.join(unknown[:3])}' (offline or nothing found) - going by the words I know")
        return out
    ext = hit["extract"]
    g = _genres_in_text(ext)
    # the looked-up style wins over a single word match ("baile funk" is Brazilian hip hop, not 70s funk)
    out["genre"] = g[0] if g else ""
    out["sounds"] = [w for w in _SOUND_WORDS if re.search(rf"(?i)\b{re.escape(w)}", ext)][:4]
    first = re.split(r"(?<=[.!?])\s", ext)[0][:180]
    out["notes"].append(f"looked up '{' '.join(unknown[:3])}' -> {hit['title']} (Wikipedia): \"{first}\"")
    if out["genre"]:
        out["notes"].append(f"closest genre in the library: {out['genre']}"
                            + (f" (not plain '{known[0]}' - that word alone means something else)" if known and known[0] != out["genre"] else ""))
    elif known:
        out["notes"].append(f"keeping the genre you named: {known[0]}")
    if out["sounds"]:
        out["notes"].append("signature sounds added to the prompt: " + ", ".join(out["sounds"]))
    return out


# 22 Dec (MooNxShaDoOW: "did it research instruments used in the song or did it try to identify it using available tools ??
# i didnt hear piano like original !" - Still D.R.E.: the Researcher read 'keyboard' on Wikipedia, but the beat was composed
# with the genre's default guitar + harp). A beat like a song now plays the song's own kinds of instruments: what the
# Researcher read about it AND what the listening model hears in its instrumental (Demucs' melodic parts).
_READ_TO_STUDIO = {"keyboard": "piano", "synthesizer": "synth", "electric guitar": "electric guitar", "rhodes": "rhodes",
                   "horns": "horns", "brass": "brass", "trumpet": "brass", "orchestra": "strings", "violin": "violin",
                   "cello": "strings", "bells": "bells", "talk box": "talkbox", "whistle": "synth lead"}
_EAR_TO_STUDIO = {"electric piano": "rhodes", "whistle synth": "synth lead", "distorted synth": "synth lead",
                  "skank guitar": "clean electric guitar", "distorted guitar": "electric guitar"}
_NOT_MELODIC = {"808", "bassline", "bass guitar", "drum machine", "turntable", "scratching", "808 bass", "sub bass",
                "synth bass", "upright bass", "trap hi-hats", "live drums", "sampled breakbeat", "drill drums",
                "one drop drums", "claps"}


def _song_instruments(src: str, wait: float = 60.0, genre: str = "") -> tuple:
    """The linked song's melodic instruments as words the composer plays (['piano', 'strings']), and how they were found.
    Read (Wikipedia, by the Researcher) + heard (the listening model on the song's instrumental); both agreeing come first."""
    th = _RESEARCH.get("thread")
    if th is not None:
        th.join(timeout=wait)
    read = []
    for w in (_RESEARCH.get("song") or {}).get("instruments") or []:
        w = _READ_TO_STUDIO.get(w, w)
        if w not in _NOT_MELODIC and w not in read:
            read.append(w)
    heard = []
    try:
        stems_ = _cached_split(src)
        part_ = stems_.get("harmony_all") or src
        for w in (_cr.instruments_of(part_, FFMPEG, top=6) if _cr is not None else {}):
            w = _EAR_TO_STUDIO.get(w, w)
            if w not in _NOT_MELODIC and w not in heard:
                heard.append(w)
    except Exception:
        pass
    sounds_ = set(_ins.SPECS) | set(_ins.SYNTHS)                              # recorded + the studio's own synths
    playable = lambda w: bool(_comp.asked_instruments(w, sounds_)) if _comp is not None else False
    # 22 Dec (Still D.R.E. got a 'banjo (heard)' lead - the ear mistook the staccato piano): an instrument only HEARD
    # (nothing written about it) must be one the genre plays, or one every genre uses
    try:
        import genre_instruments as gi_
        inv_ = {v_: k_ for k_, v_ in gi_.NAMES.items()}
        pal_ = {inv_[n_] for n_ in gi_.GENRE_INSTRUMENTS.get(genre, []) if n_ in inv_}
    except Exception:
        pal_ = set()
    pal_ |= {"piano", "epiano", "strings", "synth_pad", "organ"}
    # (a voice-like sound that's only heard is most likely the singer leaking through: it has to be written about too)
    voice_ = set(_comp.VOICE_LIKE) if _comp is not None else set()
    fits = lambda w: any(i_ in pal_ and i_ not in voice_ for i_ in (_comp.asked_instruments(w, sounds_) if _comp is not None else []))
    both = [w for w in read if w in heard]
    order = both + [w for w in read if w not in both] + [w for w in heard[:3] if w not in both and fits(w)]
    out, how = [], []
    for w in order:
        if playable(w) and w not in out:
            out.append(w)
            how.append(w + (" (read + heard)" if w in both else " (read about it)" if w in read else " (heard)"))
        if len(out) >= 4:
            break
    if len(out) > 1:   # the composer plays word 1 as chords, word 2 as the LEAD: the song's main instrument carries the
        out = [out[1], out[0]] + out[2:]   # melody (Still D.R.E.'s piano riff), the next one plays the chords
    return out, ", ".join(how)
