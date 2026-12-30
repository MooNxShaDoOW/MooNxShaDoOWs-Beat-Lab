"""MooNxShaDoOW's Beat Lab - studio part 12: the router: what the user asked for, in any wording and language; the self-test.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
# ============================================================================================================
# ONE-SHOT ROUTER: the chat model passes the user's message word for word; fixed rules (not the model) pick the
# mode and every setting. Past mistakes this prevents: unasked extra versions, missing lock, genres added to a
# link, wrong tool, another MCP server opened first, a guessed song title.
# ============================================================================================================
_NUM = {"one": 1, "two": 2, "three": 3, "1": 1, "2": 2, "3": 3}
_MOODS = ["dark", "chill", "sad", "happy", "aggressive", "energetic", "melodic", "emotional", "hard", "bouncy",
          "smooth", "epic", "cinematic", "dreamy", "ambient", "gritty", "uplifting", "hype", "romantic"]


_SONG_REF_STOP = r"(?:\s*,|\s+(?:but|with|and make|lock it|locked|best quality|high quality|hq|in best|\d+\s+versions?|two versions|three versions|short verses|hook early)\b|\s*$)"


def _song_ref(m: str) -> str:
    """'... like <Artist> - <Song> ...' (no link): the song named as the reference, or ''."""
    mm = re.search(r"(?i)\blike\s+(.+?\s[-–]\s.+?)" + _SONG_REF_STOP, str(m))
    if not mm:
        return ""
    ref = re.sub(r"(?i)^(this|the|my|attached|uploaded)\s+(mp3|wav|flac|song|file|audio|track|upload)\s+", "", mm.group(1)).strip(" .'\"")
    return ref if 4 <= len(ref) <= 120 else ""


_ATTACH_RX = r"<\s*user[-_ ]?attachment\s*>|\[\s*attachment\s*\]|\bthis (mp3|wav|flac|song file|audio file|file|audio|attachment|upload)\b|\b(attached|uploaded) (mp3|song|file|audio|track)\b"
ATTACH_MAX_AGE_H = 72   # 'this mp3' with no name: only a song saved in the last 3 days counts


def _attached_audio() -> str:
    """Bionic sometimes sends '<user-attachment>' instead of the file name. The attached song is the newest
    MP3/WAV/FLAC saved in Downloads or the Desktop (never one of the studio's own beats), if it is recent."""
    best, best_t = "", 0.0
    for folder in SEARCH_DIRS:
        if not os.path.isdir(folder) or os.path.normcase(os.path.abspath(folder)).startswith(os.path.normcase(os.path.abspath(BEATS_DIR))):
            continue
        try:
            for fn in os.listdir(folder):
                if not fn.lower().endswith((".mp3", ".wav", ".flac")):
                    continue
                fp = os.path.join(folder, fn)
                t = os.path.getmtime(fp)
                if t > best_t:
                    best, best_t = fp, t
        except OSError:
            continue
    return best if best and time.time() - best_t <= ATTACH_MAX_AGE_H * 3600 else ""


def _beats_named(m: str) -> list:
    """The beats in his folder whose file names stand in this request, whatever is in them (spaces, brackets, commas): 'make it darker Night Drive (final).mp3'."""
    low, out = str(m or "").lower(), []
    if ".mp3" not in low or not os.path.isdir(BEATS_DIR):
        return out
    for fn in sorted((x for x in os.listdir(BEATS_DIR) if x.lower().endswith(".mp3")), key=len, reverse=True):   # the longest first: 'My Song.mp3' is not 'Song.mp3'
        at = low.find(fn.lower())
        if at >= 0 and not (at and low[at - 1].isalnum()):
            out.append(m[at:at + len(fn)])
            low = low[:at] + "\0" * len(fn) + low[at + len(fn):]
    return sorted(out, key=m.find)


def _route(msg: str) -> dict:
    """Plain rules -> {mode, args, notes}. mode: beat / swap / restyle / check / rate / help."""
    m = str(msg or "").strip()
    # a beat's FILE named in the request ('make it darker MooN123_Drill_Remix.mp3'): its name is not part of the request
    # (18 Dec: 'Remix' / 'Drill' in file names turned changes into new remixes) - route the words, then aim at the file
    fx_ = _beats_named(m)
    if fx_:
        rest_ = m
        for f_ in fx_:
            rest_ = rest_.replace(f_, " ", 1)
        rest_ = re.sub(r"\s+", " ", rest_).strip()
    else:
        rx_ = r"[\w#@\-\.]+\.mp3\b" if re.search(r"[\w#@\-\.]+\.mp3\b", m, re.I) else r"\S+\.mp3\b"   # (a name that isn't there is said to be missing: never the newest beat instead)
        fx_ = re.findall(rx_, m, re.I)
        rest_ = re.sub(r"\s+", " ", re.sub(rx_, " ", m, flags=re.I)).strip()
    if fx_ and not re.search(r"https?://", m):
        r_ = _route(rest_) if rest_ else {"mode": "help", "args": {}, "notes": []}
        if r_["mode"] in ("revise", "check", "rate"):
            r_["args"]["file"] = ("|" if any("," in x for x in fx_) and len(fx_) > 1 else ",").join(fx_)
            return r_
    if re.search(_ATTACH_RX, m, re.I) and not re.search(r"https?://|[^\s<>\"]+\.(mp3|wav|flac)\b", m, re.I):
        att = _attached_audio()
        m = re.sub(r"<\s*user[-_ ]?attachment\s*>|\[\s*attachment\s*\]", " ", m, flags=re.I)
        if att:   # the song becomes the reference exactly as if its file name had been typed
            m = re.sub(r"(?i)\b(like\s+)?(this|the|attached|uploaded) (mp3|wav|flac|song file|audio file|file|audio|attachment|upload|song|track)\b",
                       " ", m, count=1)
            r = _route_inner(re.sub(r"\s+", " ", m).strip() or "make a beat", forced_ref=att)
            if r.get("mode") == "beat":
                r.setdefault("notes", []).insert(0, f"attached song: {os.path.basename(att)} (found in your Downloads/Desktop)")
            return r
        return {"mode": "help", "args": {"topic": "attachment"},
                "notes": ["Bionic didn't pass the attached file's name and no song saved in the last 3 days was found in "
                          "Downloads or the Desktop. Type the file name, e.g. 'make a beat like this mp3 My Song.mp3'."]}
    tr_ = None
    try:   # requests in any of the app's 11 languages -> the English words the rules know
        import request_i18n as _rq
        m_en, ch_ = _rq.to_english(m)
        if ch_:
            tr_, m = m, m_en
    except Exception as e:
        _warn(f"request translation skipped ({str(e)[-60:]})")
    m, fixed = _flex_wording(m)
    if tr_:
        fixed.insert(0, f'"{m}"')
    r = _route_flex(m)
    if fixed:
        r.setdefault("notes", []).insert(0, "read as: " + ", ".join(fixed))
    return r


_ASK_WORDS = r"\b(what|which|who|genre is|bpm of|tempo of|key of|analy[sz]e|tell me about|info)\b"
_BEAT_WORDS = r"\b(beat|beats|instrumental|type beat)\b"
_ORDER_WORDS = (r"\b(remix|restyle|swap|replace|turn|convert|flip|version|change|keep|make|do|redo|remake|cook|give me|"
                r"create|generate|produce|build|like|lock)\b")


def _remix_style(m: str) -> tuple:
    """A remix knows the genres, not their styles: 'remix <link> to deep house' -> (the sentence with the style's genre in its place,
    [what to tell the user]). A name in front of 'to' / 'in' ('Swedish House Mafia to drill') is the song's and stays."""
    parts = re.split(r"(https?://\S+)", str(m or ""))
    words = " ".join(parts[::2])
    order = re.search(r"(?i)\b(remix(es)?|restyle|swap)\b", words)
    if len(parts) < 2 or not order and (re.search(_BEAT_WORDS, words, re.I) or re.search(_ASK_WORDS, words, re.I)):
        return m, []
    try:
        import styles as _sty
    except Exception:
        return m, []
    named = lambda t: _sty.find(t) or _sty.nearest(t)
    here = next((k for k in re.finditer(r"(?i)\b(?:to|into|in|as|but|it)\b", m) if named(m[k.end():]) or _genres_in_text(re.sub(r"https?://\S+", " ", m[k.end():]))), None)
    cut = here.end() if here else 0
    parts, put = re.split(r"(https?://\S+)", m[cut:]), []
    for i in range(0, len(parts), 2):
        while named(parts[i]) and len(put) < 6:
            n = _sty.find(parts[i])
            if n:
                rx, name, g = _sty.STYLES[n]["words"], n, _sty.STYLES[n]["parent"]
            else:
                rx, (g, name) = next((k, v) for k, v in _sty.NEAREST.items() if v == named(parts[i]))
            own = "|".join(sorted((re.escape(x["name"]) for x in _gs.GENRES), key=len, reverse=True))
            parts[i] = re.sub(rf"(?i)(?:(?<![\w-])(?:{own})\s+)?(?<![\w-])(?:{rx})(?![\w-])(?:\s+(?:{own})(?![\w-]))?", f" \x00{len(put)}\x00 ", parts[i], count=1)
            put.append((name, g))                                             # (a mark for now: 'jerk drill' holds two names)
    if not put:
        return m, []
    text = re.sub(r"\x00(\d)\x00", lambda k: put[int(k.group(1))][1], "".join(parts))
    return re.sub(r" +", " ", m[:cut] + text).strip(), [f"remixes know the genres, not their styles yet: {n} is made as {g}" for n, g in put if n not in g]


def _route_flex(m: str) -> dict:
    """MooNxShaDoOW 16 Dec: 'make Bionic understand my wording - flexible'. Plain rules stay in _route_inner; this layer
    reads the loose ways he asks: a song named without its link, 'mode 2b <song> drill', '<link> in drill',
    '<song> but g-funk', 'again but drill'."""
    low = m.lower()
    links = re.findall(r"https?://\S+", m)
    genres = _genres_in_text(_normalize_request(re.sub(r"https?://\S+", " ", m))[0])
    import styles as _sty
    genres = [_sty.find(m)] + genres if not links and _sty.find(m) else genres   # 'again but jersey club'
    # 'again but drill' / 'same but rage' / 'do it again in phonk' / 'make it drill' -> the last request, new genre
    if not links and genres and len(low.split()) <= 8 and re.search(
            r"^\W*(again|same( thing| one)?|redo( it)?|one more|another( one)?|do (it|that) again|(do |make )?it again|"
            r"remix it( again)?|make it|now|but)\b", low) and not _known_song_link(m):
        return {"mode": "again", "args": {"genre": genres[0]}, "notes": [f"the last request again, as {genres[0]}"]}
    if not links and not genres and re.search(r"^\W*(remix|redo|restyle) (it|that|this)( again| one more time)?\W*$", low):
        return {"mode": "again", "args": {}, "notes": ["repeating your last request with a fresh take"]}
    known = _known_song_link(m)
    note = ""
    if known:   # 'remix <song> again make it rage': a song the studio already worked on, named without its link
        url_, title_ = known
        m = re.sub(r"\s*".join(map(re.escape, title_.split())), f" {url_} ", m, count=1, flags=re.I)
        low, links = m.lower(), [url_]
        note = f"'{title_}' = {url_} (a song the studio already worked on)"
    m, closest = _remix_style(m)
    if closest:
        r = _route_flex(m)
        return {**r, "notes": ([note] if note else []) + list(r.get("notes") or []) + closest, "closest": closest}
    low = m.lower()
    genres = _genres_in_text(_normalize_request(re.sub(r"https?://\S+", " ", m))[0])
    swap_ = re.search(r"\b(swap|replace)\b|\binstruments?\b", low)
    instr_ = [k for k in INSTRUMENT_PROFILES if re.search(rf"(?i)\b{re.escape(k)}\b", m)]
    if links and re.search(r"\b(remix(es)?|restyle|flip|versions?)\b", low) and not re.search(_BEAT_WORDS, low) \
            and not re.search(_ASK_WORDS, low) and not swap_ and not (instr_ and not genres) and not re.search(r"\b(example|examples|learn|teach|study)\b", low):
        # MooNxShaDoOW 16 Dec: 'remix any link to any genre without telling it each time': no genre -> the studio picks one
        # (never the song's own); 'remix 3' -> 3 different genres; named genres are used exactly
        rest = re.sub(r"https?://\S+", " ", low)
        pieces = []
        for p_ in re.split(r",|/|;|\band\b|\bthen\b|\bplus\b", _normalize_request(rest)[0]):
            for g_ in _genres_in_text(p_)[:1]:   # per piece: 'drill, trap and phonk' = 3 genres
                if g_ not in pieces:
                    pieces.append(g_)
        if len(pieces) >= 2:
            genres = pieces
        num = re.search(r"\b(two|three|2|3)\b", rest)
        sep = len(genres) >= 2 and re.search(r",|/|\band\b|\bthen\b", rest)
        n = min(3, _NUM.get(num.group(1), 1) if num else (len(genres) if sep else 1))
        if num and re.search(r"\b(two|three|2|3)\s+(more|others?|extra|random)\b", rest) and genres:
            n = min(3, len(genres) + _NUM.get(num.group(1), 1))   # 'drill and 2 more' = 3
        if not genres or n >= 2:
            n = max(n, len(genres[:3]) if sep else 1)
            gs = genres[:n] if (sep or n == 1 or len(genres) == 1) else genres[:1]
            notes_ = [note] if note else []
            k_ = n - len(gs)
            notes_.append(f"{n} remix{'es' if n > 1 else ''}: " + ", ".join(gs + ([f"{k_} genre{'s' if k_ > 1 else ''} the studio picks "
                                                                                  "(never the song's own)"] if k_ else [])))
            return {"mode": "multiremix", "args": {"song": links[0], "genres": gs, "n": n}, "notes": notes_}
    if links and re.search(r"\b(keep|with|use)\s+(my|the)\s+(vocals?|voice|rap|singing)\b", low) and genres:
        m = re.sub(r"(?i)\b(the\s+)?beat\b", "the music", m)   # 'keep my vocals, change the beat to drill' = a new genre
        low = m.lower()
    if links and not re.search(_BEAT_WORDS, low) and not re.search(_ASK_WORDS, low) \
            and not re.search(r"\b(example|examples|learn|teach|study|references?|library)\b", low):
        swapish = re.search(r"\b(swap|replace)\b|\binstruments?\b", low)
        instr = [k for k in INSTRUMENT_PROFILES if re.search(rf"(?i)\b{re.escape(k)}\b", m)]
        if swapish and not re.search(r"\bswap\s+(the\s+)?instruments?\b", low):
            m = re.sub(r"(?i)\b(swap|replace)\b(\s+(the\s+)?instruments?)?", "swap the instruments", m, count=1)
        elif not swapish and genres and not re.search(r"\bremix\b", low):
            m = "remix " + m          # '<song> but g-funk', 'make <song> drill', '<link> in drill', 'keep my vocals ... drill'
        elif not swapish and instr and not genres:
            m = "swap the instruments with " + m
    elif known and re.search(_ASK_WORDS, low) and not re.search(_ORDER_WORDS, low):
        pass   # 'what genre is <song>' -> analyze with the link
    r = _route_inner(m)
    if note:
        r.setdefault("notes", []).insert(0, note)
    return r


_FLEX_VOCAB = {"remix": "remix", "restyle": "restyle", "swap": "swap", "instruments": "instruments", "version": "version",
               "drill": "drill", "trap": "trap", "phonk": "phonk", "plugg": "plugg", "boombap": "boom bap", "lofi": "lo-fi",
               "gfunk": "g-funk", "again": "again", "darbuka": "darbuka", "guitar": "guitar", "piano": "piano"}
_FLEX_KEEP = {"phone", "drink", "draft", "remind", "trip", "track", "train", "range", "page", "rap", "swag", "again", "aging",
              "guitars", "pianos", "versions", "remixes", "remixed", "swaps", "swapped", "trapped", "drills", "gain", "loft"}


def _flex_wording(m: str) -> tuple:
    """Loose spelling and shortcuts -> the words the rules know: typos ('remx', 'restlye', 'dril'), 'mode 2b' (restyle),
    'mode 2a' (swap the instruments), 'mode 1' (a beat). Links are never touched. Returns (text, [what was re-read])."""
    import difflib
    fixed = []
    parts = re.split(r"(https?://\S+)", str(m or ""))
    for i in range(0, len(parts), 2):
        t = parts[i]
        for pat, rep_, what in ((r"(?i)\bmode\s*2\s*b\b|\b2b\b", " remix ", "mode 2B = keep the vocal, new genre"),
                                (r"(?i)\bmode\s*2\s*a\b|\b2a\b", " swap the instruments ", "mode 2A = swap the instruments"),
                                (r"(?i)\bmode\s*1\b", " beat ", "mode 1 = a new beat"),
                                (r"(?i)\bmode\s*2\b(?!\s*[ab])", " remix ", "mode 2 = remix")):
            if re.search(pat, t):
                t = re.sub(pat, rep_, t)
                fixed.append(what)

        def _fix(mt):
            w = mt.group(0)
            lw = w.lower()
            if len(lw) < 4 or lw in _FLEX_VOCAB or lw in _FLEX_KEEP:
                return w
            hit = difflib.get_close_matches(lw, list(_FLEX_VOCAB), n=1, cutoff=0.84)
            if hit:
                fixed.append(f"{w} -> {_FLEX_VOCAB[hit[0]]}")
                return _FLEX_VOCAB[hit[0]]
            return w
        parts[i] = re.sub(r"[A-Za-z]+", _fix, t)
    return re.sub(r"\s+", " ", "".join(parts)).strip(), fixed


def _known_song_link(m: str):
    """MooNxShaDoOW 16 Dec: 'remix <song> again' went to a plain beat - a song named WITHOUT its link. If the message asks
    for a remix/restyle and names a song whose link the studio has already seen (ytinfo cache), use that link."""
    if re.search(r"https?://", m):
        return None
    try:
        with open(os.path.join(REF_CACHE_DIR, "ytinfo.json"), encoding="utf-8") as fh:
            cache = _json.load(fh)
    except Exception:
        return None
    sq = lambda t: re.sub(r"[^0-9a-z\u0600-\u06ff]+", "", str(t or "").lower())
    msg = sq(m)
    best = None
    for url, info in (cache or {}).items():
        t = str((info or {}).get("title") or "")
        core = re.sub(r"(?i)\s*[\(\[\{][^\)\]\}]*[\)\]\}]|\b(official|music|video|audio|lyrics?|hd|4k)\b", " ", t)
        for cand in {t.strip(), " ".join(core.split()), " ".join(core.split(" - ")[-1].split())}:
            k = sq(cand)
            distinctive = len(cand.split()) >= 2 or re.search(r"\d|[^\x00-\x7f]", cand) or len(k) >= 8
            if len(k) >= 4 and distinctive and k in msg and re.search(r"\s*".join(map(re.escape, cand.split())), m, re.I) \
                    and (best is None or len(k) > len(sq(best[1]))):
                best = (url, cand)
    return best


def _route_inner(m: str, forced_ref: str = "") -> dict:
    links = [l.rstrip(".,:;!?)'\"") for l in re.findall(r"https?://\S+", m)]
    text, _chg = _normalize_request(re.sub(r"https?://\S+", " ", m))   # "westcoast 90's hiphop" -> "west coast 90s hip hop"
    song_ref = _song_ref(m) if not links else ""
    if song_ref:   # 'like Guns N' Roses - Welcome To The Jungle': a reference SONG - its title words are not genres
        text = re.sub(re.escape(song_ref), " ", text, flags=re.I) if re.search(re.escape(song_ref), text, re.I) else \
            re.sub(r"(?i)\blike\s+.+?\s[-–]\s.+$", " like the song ", text)
    low = text.lower()
    notes = []
    if re.search(r"\bself[\s-]?test\b|\btest (yourself|the studio)\b", low):
        return {"mode": "selftest", "args": {}, "notes": ["self-test"]}
    if not links and re.search(r"is (every|any)thing (ok|okay|fine|working|good)|\b(health|status|doctor|diagnos\w*)\b|"
                               r"\b(is it|are you|everything) (working|ok|okay|ready)\b|all good\??$", low):
        return {"mode": "doctor", "args": {}, "notes": ["health check"]}
    if not links and len(low.split()) <= 6 and not _genres_in_text(text) and not re.search(_REVISE_WORDS, low) and re.search(
            r"^\W*(another|one more|again|redo|re-?do it|try again|do it again|same again|run it back|regenerate|new take|"
            r"(make|give me|do|try) (it |that |this )?(again|another( one| take| version)?|one more( time| take)?))\b", low):
        return {"mode": "again", "args": {}, "notes": ["repeating your last request with a fresh take"]}
    if not links and len(low.split()) <= 9 and not _genres_in_text(text) and not re.search(_REVISE_WORDS, low) and re.search(
            r"\b(another (take|one|version)|one more( take| time| version)?|again|redo|try again|make it better|do (it )?better|"
            r"improve it|better (take|version|one)|level it up|take it higher)\b", low):
        better = bool(re.search(r"\b(better|improve|best|higher|hq|level it up)\b", low))
        return {"mode": "again", "args": {"better": better},
                "notes": ["repeating your last request with a fresh take" + (" - in best quality" if better else "")]}
    makes = re.search(r"\b(make|create|generate|produce|cook|give me|build|do)\b", low)
    if not links and re.search(_REVISE_WORDS, low) and re.search(r"\b(it|this|that|latest|last|the beat|the hooks?|the verses?)\b", low) \
            and not re.search(r"\b(new|another)\s+(\w+\s+)?beat", low):
        f = re.search(r"[\w#@\-\.]+\.mp3|\b\w+_\d{2,3}BPM_[\w#@\-]+", m)
        return {"mode": "revise", "args": {"file": f.group(0) if f else "latest", "request": m}, "notes": notes}
    if not makes and re.search(r"\b(fire|slaps|banger|not (that |too )?bad|badass|hard af)\b", low) and not links:
        return {"mode": "rate", "args": {"file": "latest", "liked": True, "reason": m[:200]}, "notes": notes}
    if not makes and re.search(r"\bi\s+(really\s+)?(like|love|dig)\b|\b(this|that|it)( one)?('?s| is) (fire|hard|crazy|good|great|perfect)\b|"
                              r"\bi\s+(don'?t|do not|didn'?t)\s+like\b|\bi hate\b|\b(it|this)('?s| is) (trash|bad|weak|mid|poor)\b", low):
        liked = not (re.search(r"\b(don'?t|do not|didn'?t|hate|trash|weak|mid|poor)\b", low) or
                     (re.search(r"\bbad\b", low) and not re.search(r"\bnot (that |too )?bad\b", low)))
        f = re.search(r"[\w#@\-\.]+\.mp3|\b\w+_\d{2,3}BPM_[\w#@\-]+", m)
        return {"mode": "rate", "args": {"file": f.group(0) if f else "latest", "liked": liked, "reason": m[:200]}, "notes": notes}
    if links and re.search(r"\b(add|put|save|include)\b.{0,40}\b(references?|library|refs?|genre|profile)\b|"
                           r"\breference (songs?|tracks?)\b|\bas a reference\b", low):
        g_ = _genres_in_text(text)
        return {"mode": "addref", "args": {"urls": links, "genre": g_[0] if g_ else "",
                                           "force": bool(re.search(r"\b(anyway|force|i'?m sure)\b", low))},
                "notes": ["the team confirms each song (official? genre? instruments?) before it joins the library"]}
    if not links and re.search(r"\binstruments?\b", low) and re.search(r"\b(check|verify|test|list|show|genres?)\b", low) \
            and not re.search(r"\b(make|create|generate|produce|cook|build|swap|beat)\b", low):
        return {"mode": "instrcheck", "args": {}, "notes": ["the team listens to every reference song for its instruments"]}
    if not makes and not links and re.search(r"\b(check|critique|review|rate it|is it good|how (is|does) it sound|what'?s wrong|"
                                             r"why (is|does) it|which (one|version|take) is|compare|listen to)\b", low):
        f = re.findall(r"[\w#@\-\.]+\.mp3|\b\w+_\d{2,3}BPM_[\w#@\-\*]+|\b\w+\*", m)
        g = _genres_in_text(text)
        return {"mode": "check", "args": {"file": ",".join(f) if f else "latest", "genre": " ".join(g[:1])}, "notes": notes}
    if not links and re.search(r"\b(learn|study|calibrate|update)\b.*\bstyles\b|\bstyle library\b", low):
        return {"mode": "styles", "args": {}, "notes": ["the team learns each style from real songs"]}
    if not links and re.search(r"\b(learn|study|calibrate|update)\b.*\bgenres?\b|\bgenre library\b|\bsweet spots?\b", low):
        return {"mode": "genres", "args": {}, "notes": ["the team learns each genre's sweet spot from real songs"]}
    if links and re.search(r"\b(example|examples|learn( from)?|study (this|it)|teach|reference for)\b", low) \
            and not re.search(r"\b(make|create|generate|produce|cook|build)\b", low):
        kind = ("swap" if re.search(r"\b(instrument|instruments)\b", low) else
                "restyle" if re.search(r"\b(genre|restyle|style|version|swap)\b", low) else "remix")
        return {"mode": "learn", "args": {"url": links[0], "kind": kind, "said": str(text)[:200]},
                "notes": ["the team studies your example - nothing is made"]}
    if links and len(low.split()) <= 8 and re.search(r"\b(this (one )?too|also this|and this|another (one|example)|same here|this as well|one more example)\b", low):
        try:
            kind = open(os.path.join(LOG_DIR, "last_learn_kind.txt"), encoding="utf-8").read().strip() or "restyle"
        except Exception:
            kind = ""
        if kind:   # right after 'good ... example <link>': more examples of the same kind
            return {"mode": "learn", "args": {"url": links[0], "kind": kind, "said": str(text)[:200]},
                    "notes": [f"another example to learn from (same kind as the last one: {kind})"]}
    order = re.search(r"\b(make|create|generate|produce|cook|give me|build|like|beat|instrumental|remake|restyle|swap|"
                      r"replace|change|turn|convert|remix|lock|version)\b", low)
    if links and not order:
        if re.search(r"\b(what|which|genre|bpm|tempo|key|analy[sz]e|tell me|check|look|research|study|learn|info|about|who)\b", low):
            return {"mode": "analyze", "args": {"search_query": links[0]}, "notes": ["the Researcher studies the song - nothing is made"]}
        return {"mode": "help", "args": {}, "notes": ["a link without an instruction"]}
    genres = _genres_in_text(text)
    instruments = _instruments_in_text(text)
    moods = sorted((w for w in _MOODS if re.search(rf"\b{w}\b", low)), key=lambda w: re.search(rf"\b{w}\b", low).start())   # in the order they were said: the first one leads
    if re.search(r"\bmy style\b", low):
        moods.append("my style")
    tags = ", ".join(instruments + moods)
    wants_beat = bool(re.search(r"\b(beat|beats|instrumental)\b", low))
    if links and not wants_beat and (genres or len(links) >= 2) and (re.search(r"\bchange\b.{0,25}\bgenre|\bgenre\b.{0,25}\b(to|into|of|like)\b", low) or re.search(r"\b(remake|restyle|turn (it|this|the song|that) into|"
                           r"convert|genre of|style of|as an? [\w &-]+ (song|version|remix|track)|to the genre|into an? [\w &-]+ (song|version|remix|track)|"
                           r"(make|turn|do|flip|redo) (this|my|the|that) (song|track)|(this|my|the|that) (song|track) (in|as|into)\b|"
                           r"\bremix\b|\bmake it\b)\b", low)):
        args = {"song_query_or_file": links[0], "target_genre_tags": ", ".join(genres + ([tags] if tags else [])) or ""}
        if len(links) >= 2:
            args["style_song"] = links[1]
            notes.append("genre taken from the 2nd link")
        return {"mode": "restyle", "args": args, "notes": notes}
    if links and re.search(r"\b(swap|replace|change|new)\s+(the\s+)?(instruments?|instrumentation|beat|sound)|same (beat|song|vocals?)|"
                           r"keep (the )?(vocals?|beat|rap)|with (only )?(different|other) instruments", low):
        new = ", ".join(instruments + genres + moods) or re.sub(r"(?i).*\bwith\b", "", text).strip()[:120]
        return {"mode": "swap", "args": {"song_query_or_file": links[0], "new_instruments": new}, "notes": notes}
    # ---- Mode 1: a beat
    a = {"reference_audio_path": forced_ref or (links[0] if links else song_ref)}
    if song_ref:
        notes.append(f"reference song by name: {song_ref} (its official audio is searched)")
    if not links and re.search(r"\b(from scratch|no reference|no guide|without (a )?(reference|guide)|original idea|my own idea)\b", low):
        a["genre_guide"] = False
        notes.append("from scratch - no guide song")
    t = re.search(r"\b(one|two|three|[123])\s+(versions?|takes?|variations?|options?|tries)\b", low)
    a["takes"] = _NUM[t.group(1)] if t else 1
    if not t:
        notes.append("1 version (no number of versions in the message)")
    many = re.search(r"\b(two|three|[23])\s+(?:[^\W\d][\w&-]*\s+){0,5}beats\b|\bone\s+[\w&-]+\s*(,|and)\s*(one\s+)?[\w&-]+", low)
    tg = []
    if many:
        for p in [p for p in re.split(r",|/|;|:|\band\b|\bone\b|\bbeats?\b", text) if p.strip()]:
            for g in _genres_in_text(p)[:1]:   # per piece, so trap + drill + phonk all count
                if g not in tg:
                    tg.append(g)
        nb = re.search(r"\b(two|three|[23])\s+(?:[^\W\d][\w&-]*\s+){0,5}beats\b", low)   # '3 dark melodic beats' (moods from the click builder)
        if len(tg) < 2 and nb and not t:
            a["takes"] = _NUM[nb.group(1)]
            notes = [x for x in notes if not x.startswith("1 version")] + [f"{a['takes']} versions"]
    if many:
        if len(tg) >= 2:
            a["take_genres"] = [g.title() for g in tg[:3]]
            a["takes"] = len(a["take_genres"])
            notes = [n for n in notes if not n.startswith("1 version")] + ["one take per genre: " + ", ".join(a["take_genres"])]
    if "take_genres" not in a:
        if genres:
            a["genre"] = " ".join(genres[:2])
        elif links:
            notes.append("genre: identified from the link (internet + listening)")
    if tags:
        a["prompt_tags"] = tags
    if links:
        if re.search(r"lock it tight|lock (it )?(really )?tight|very close|exactly like|exact copy", low):
            a["melody_strength"] = 0.85
        elif re.search(r"\block(ed)?\b|same (melody|notes|chords)|follow it closely|exact melody|keep the melody", low):
            a["melody_strength"] = 0.72
        else:   # MooNxShaDoOW 16 Dec: a reference is MEASURED only (tempo + key) - the composer writes its own notes
            notes.append("the link's tempo + key are measured, the studio writes its own notes")
    if re.search(r"best quality|high quality|highest quality|\bhq\b|max(imum)? quality|take your time|top quality", low):
        a["quality"] = "best"
    if re.search(r"\b(quick|fast|asap|hurry|just one try)\b", low):
        a["auditions"] = 1
        notes.append("quick: no auditions")
    if re.search(r"no (fx|effects|riser|risers)|without (fx|effects)|\bclean beat\b|plain beat", low):
        a["dj_fx"] = False
    if re.search(r"hook first|start with the hook|begin with the hook", low):
        a["verse_bars"] = 0
    elif re.search(r"short verses?|hook early|early hook|less lyrics|fewer lyrics", low):
        a["verse_bars"] = 8
    elif re.search(r"long verses?", low):
        a["verse_bars"] = 16
    vb = re.search(r"\b(\d{1,2})[- ]?bars?\s+verses?", low)
    if vb:
        a["verse_bars"] = int(vb.group(1))
    b = re.search(r"\b(\d{2,3})\s*bpm\b", low)
    if b:
        a["bpm"] = max(50, min(220, int(b.group(1))))                         # (what the Mixer allows too)
        if a["bpm"] != int(b.group(1)):
            notes.append(f"{b.group(1)} bpm is outside 50-220: {a['bpm']} bpm")
    k = (re.search(r"(?i)\b(?:in|key(?: of)?)\s+([A-G](?:#|b|♯|♭)?)\s*(minor|major|min|maj)\b", text)
         or re.search(r"\b([A-G](?:#|b|♯|♭)?)\s*([Mm]inor|[Mm]ajor)\b", text))
    if k:
        a["musical_key"] = f"{k.group(1)[:1].upper()}{k.group(1)[1:]} {'minor' if k.group(2).lower().startswith('min') else 'major'}"
    else:   # short form, as the file names write it: 'in F#m', 'key Cm', 'in Bb' (capital note letter only - not 'in a')
        k = re.search(r"\b(?i:in|key(?: of)?)\s+([A-G](?:#|b|♯|♭)?)(m)?(?=[\s,.;!]|$)", text)
        if k:
            a["musical_key"] = f"{k.group(1)} {'minor' if k.group(2) else 'major'}"
    if not links and not genres and not tags and not re.search(r"\bbeat|instrumental|music|song|track\b", low):
        return {"mode": "help", "args": {}, "notes": ["not a music request I recognise"]}
    return {"mode": "beat", "args": a, "notes": notes}


_SELFTEST = [   # real messages from MooNxShaDoOW's sessions -> what the studio must understand
    ("another take", "again", {}),
    ("make it better another take", "again", {"better": True}),
    ("make a beat like Guns N' Roses - Welcome To The Jungle", "beat", {"reference_audio_path": "Guns N' Roses - Welcome To The Jungle"}),
    ("make another rage beat", "beat", {"genre": "rage"}),
    ("redo it with less bass", "revise", {}),
    ("make a rage beat like https://youtu.be/5y6az3rJEy4 lock it, best quality", "beat", {"genre": "rage", "melody_strength": 0.72, "quality": "best", "takes": 1}),
    ("make a beat like https://www.youtube.com/watch?v=xFYQQPAOz7Y lock it, best quality", "beat", {"melody_strength": 0.72, "quality": "best"}),
    ("make a trap beat like https://youtu.be/5y6az3rJEy4, follow it closely, best quality", "beat",   # the Create page's
     {"genre": "trap", "melody_strength": 0.72, "quality": "best", "reference_audio_path": "https://youtu.be/5y6az3rJEy4"}),   # toggle (19 Dec)
    ("make a beat like https://youtu.be/5y6az3rJEy4, follow it closely", "beat", {"melody_strength": 0.72, "reference_audio_path": "https://youtu.be/5y6az3rJEy4"}),
    ("3 beats: rock, trap, jazz", "beat", {"takes": 3}),
    ("3 beats: trap, drill, phonk", "beat", {"takes": 3}),
    ("make 2 trap beats", "beat", {"takes": 2, "genre": "trap"}),
    ("make 2 happy chill hip hop beats, best quality", "beat", {"takes": 2, "genre": "hip hop", "quality": "best"}),   # 19 Dec: 2 moods + a
    ("make 3 aggressive energetic boom bap beats with piano", "beat", {"takes": 3, "genre": "boom bap"}),            # 2-word genre made 1
    ("make a beat like https://youtu.be/AAA westcoast 90's hiphop style", "beat", {"genre": "g-funk"}),
    ("change https://youtu.be/AAA genre to https://youtu.be/BBB genre", "restyle", {"style_song": "https://youtu.be/BBB"}),
    ("remake https://youtu.be/AAA as a trap song", "restyle", {"target_genre_tags": "trap"}),
    ("swap the instruments of https://youtu.be/AAA to oud and darbuka", "swap", {}),
    ("what genre is https://youtu.be/AAA?", "analyze", {}),
    ("research this https://youtu.be/AAA", "analyze", {}),
    ("John Legend All Of Me Official Reggae Version a good genre swap example let them learn from it https://youtu.be/AAA", "learn", {"kind": "restyle"}),
    ("https://youtu.be/AAA good swap example", "learn", {}),
    ("good instrument swap example https://youtu.be/AAA", "learn", {"kind": "swap"}),
    ("learn the genres", "genres", {}),
    ("learn the styles", "styles", {}),
    ("genre library", "genres", {}),
    ("check the genre instruments", "instrcheck", {}),
    ("add https://www.youtube.com/watch?v=abc to the trap references", "addref", {"genre": "trap"}),
    ("make a trap beat from scratch", "beat", {"genre_guide": False}),
    ("make a beat like https://youtu.be/AAA in the style of drill", "beat", {"genre": "drill"}),
    ("check it", "check", {}),
    ("i like it", "rate", {"liked": True}),
    ("i don't like it the drums are weak", "rate", {"liked": False}),
    ("fire, not bad at all", "rate", {"liked": True}),
    ("make it darker and give me space for my vocals", "revise", {}),
    ("make a trap beat In F Minor", "beat", {"musical_key": "F minor"}),
    ("make a beat in Bb minor", "beat", {"musical_key": "Bb minor"}),
    ("make a drill beat in F#m", "beat", {"musical_key": "F# minor"}),
    ("hook first trap beat with piano", "beat", {"verse_bars": 0}),
    ("make a dark trap beat quick no effects", "beat", {"auditions": 1, "dj_fx": False}),
    ("is everything ok", "doctor", {}),
]


def _selftest() -> str:
    """Replays real messages through the router + a health check. Proves an update didn't break anything."""
    ok, bad = 0, []
    for msg, mode, want in _SELFTEST:
        try:
            r = _route(msg)
            miss = [f"{k}={r['args'].get(k)!r} (want {v!r})" for k, v in want.items() if r["args"].get(k) != v]
            if r["mode"] != mode:
                miss.insert(0, f"mode {r['mode']} (want {mode})")
        except Exception as e:
            miss = [f"crashed: {e}"]
        if miss:
            bad.append(f"FAIL '{msg[:50]}': " + "; ".join(miss))
        else:
            ok += 1
    parts = [f"SELF-TEST: {ok}/{len(_SELFTEST)} messages understood correctly"] + bad
    parts.append(studio_doctor())
    return "\n".join(parts)
