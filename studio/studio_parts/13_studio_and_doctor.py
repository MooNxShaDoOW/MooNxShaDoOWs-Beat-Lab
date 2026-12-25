"""MooNxShaDoOW's Beat Lab - studio part 13: the two tools (studio, studio_doctor), the sync job and the examples you teach it.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
@mcp.tool()
async def studio(request: str = "", message: str = "", text: str = "") -> str:
    """USE THIS for EVERY user message - call it again even when the message repeats an earlier one (never answer from
    an earlier reply). Pass the user's message EXACTLY as written (links included) - do not rewrite it, do not add genres
    or settings, never send a request the user did not write. The studio works out what to do (beat, beat like a link,
    lock, best quality, versions, swap instruments, change genre, another take, make it better, check it, research,
    learn the genres, add a reference song, "make it darker", health check) and runs it. Then show the result in its
    words: song positions like 1:21, clock times like 4:28 PM. If it replies with help, show it and wait for the user."""
    import anyio   # the heavy work runs in a worker thread: the studio stays free to receive a newer request
    return await anyio.to_thread.run_sync(lambda: _studio_sync(request, message, text), abandon_on_cancel=True)


def _tidy_after_job(t0: float) -> None:
    """After every job: delete the studio's OWN big temp files (downloads, stems, guides) except the ones the last
    beat/swap/restyle request uses, so 'another take' stays fast. Anything deleted is simply downloaded again if needed.
    Never touches the beats folder or anything of the user's. Small .json lookups (research, genres) are kept."""
    if _CALIB.get("running"):
        return   # the genre library is downloading/measuring in the background - tidy next time
    try:
        try:
            last = open(_LAST_REQ_FILE, encoding="utf-8").read()
        except Exception:
            last = ""
        keep = [re.sub(r"[^a-zA-Z0-9]+", "_", u.rstrip(".,:;!?)'\"")).strip("_")[:32]
                for u in re.findall(r"https?://\S+", last)]
        freed = 0
        if os.path.isdir(REF_CACHE_DIR):
            for n_ in os.listdir(REF_CACHE_DIR):
                fp = os.path.join(REF_CACHE_DIR, n_)
                try:
                    if n_.endswith(".json") or any(k and k in n_ for k in keep) or os.path.getmtime(fp) >= t0 - 5:
                        continue
                    sz = _dir_size(fp) if os.path.isdir(fp) else os.path.getsize(fp)
                    shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
                    freed += sz
                except Exception:
                    pass   # in use / locked - next job tries again
        tmp = tempfile.gettempdir()
        for n_ in os.listdir(tmp):   # this studio's work folders left behind by a stopped or crashed job
            if n_.startswith(("stems_check_", "remix_", "demucs_stems_", "balance_", "split_", "ref_inspect_", "mix_split_", "exact_restyle_",
                              "style_guide_")):
                fp = os.path.join(tmp, n_)
                try:
                    if os.path.getmtime(fp) < t0 - 5:
                        sz = _dir_size(fp) if os.path.isdir(fp) else os.path.getsize(fp)
                        shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
                        freed += sz
                except Exception:
                    pass
        if freed > 50e6:
            with open(os.path.join(LOG_DIR, "generation_log.txt"), "a", encoding="utf-8") as fh:
                fh.write(f"{_stamp()} tidy: freed {freed / 1e9:.2f} GB of studio temp files\n")
    except Exception:
        pass


def _studio_sync(request: str = "", message: str = "", text: str = "") -> str:
    """USE THIS FIRST for every music message - and for "is everything ok?" (runs the health check). Pass the user's message EXACTLY as written (links included) -
    do not rewrite it, do not add genres or settings. The studio itself works out what to do (beat like a link,
    lock, best quality, versions, one genre per beat, short verses, swap instruments, change genre, check it,
    like/dislike) and runs it. Then report the result to the user."""
    _WARNINGS.clear()
    msg = _first_filled(request, message, text) or ""
    if not str(msg).strip():
        return _finish("ERROR: pass the user's message as `request`. DO NOT RETRY without it.")
    # the chat model sometimes sends the SAME request twice: join the running job instead of cancelling it
    norm = re.sub(r"\s+", " ", str(msg).strip().lower())
    # (23 Dec: but not a job he just STOPPED - asking again gave its "stopped" answer back and made nothing)
    if _JOB.get("busy") and _JOB.get("msg") == norm and _JOB.get("mine") == _JOB["id"]:
        _JOB["done"].wait(timeout=3600)
        return "(same request as the one already running - its result:)\n" + str(_JOB.get("result") or "")
    # 23 Dec: the Mixer's and the Export window's own orders are not sentences - "mute the arp" was refused as an instrument we don't have
    rg_ = "" if str(msg).startswith(("mixer edit {", "pro export {")) else ("" if _style_in(msg)[0] else _removed_genre_asked(msg)) or _removed_instrument_asked(_style_in(_wishes_in(msg)["text"])[1])
    if rg_:
        return _finish(rg_)
    _JOB["id"] += 1   # any older job still running (the user stopped it) quits at its next step
    _CUR_JOB.id = _JOB["id"]
    done_ = threading.Event()
    _JOB.update(msg=norm, busy=True, result=None, done=done_, mine=_CUR_JOB.id)
    t0 = time.time()
    out = ""
    try:
        out = _compact_for_chat(_studio_run(msg))
    except _Cancelled:
        out = "STOPPED: the beat was stopped (temp files cleaned up)."
    finally:
        if _JOB.get("done") is done_:                                        # still the newest job (stopped or not)
            _JOB["busy"] = False
            _JOB["result"] = out
            if _JOB["id"] == _CUR_JOB.id:
                _tidy_after_job(t0)
        done_.set()                                                           # whoever waits for this job never waits for nothing
    return out


_LAST_REQ_FILE = os.path.join(LOG_DIR, "last_request.txt")
_KEEP_RE = re.compile(r"^(SUCCESS|ERROR|WARNING|warning|studio understood|engine:|file:|length:|hook \d:|hook_sections:|"
                      r"Head of Quality:|Similarity to the reference|verdict:|Full team report:|Word report:|--- take|"
                      r"reference_title:|bpm:|musical_key:|source_title:)", re.I)


def _compact_for_chat(text: str) -> str:
    """MooNxShaDoOW 16 Dec: Bionic's context is small - the chat gets the essentials only (rating, hook timing, file, and the
    paths of the TXT + Word reports); the team's full meeting, checks and critique live in those reports."""
    try:
        t = str(text or "")
        if "file:" not in t or not re.search(r"(?m)^(Full team report:|Word report:)", t):
            return t   # questions, help, errors, checks: unchanged
        out = []
        for ln in t.splitlines():
            s_ = ln.strip()
            if not s_:
                continue
            if s_.startswith("TEAM VERDICT") or re.match(r"^TEAM \d", s_):
                m_ = re.search(r"(\d+(?:\.\d)?)/10", s_)
                st_ = re.search(r"strongest: ([^;.]+)", s_)
                wk_ = re.search(r"weakest: ([^;.]+)", s_)
                if m_ and not any(x.startswith("team rating:") for x in out[-6:]):
                    out.append(f"team rating: {m_.group(1)}/10" + (f" - strongest: {st_.group(1).strip()}" if st_ else "")
                               + (f"; weakest: {wk_.group(1).strip()}" if wk_ else ""))
                continue
            if s_.startswith("Next step"):
                out.append(s_[:160])
                continue
            if _KEEP_RE.match(s_):
                out.append(s_ if not s_.startswith("verdict:") else s_[:60])
        out.append("(the full team meeting, checks and critique are in the TXT / Word report)")
        return "\n".join(out)
    except Exception:
        return text


def _swap_genre(req: str, genre: str) -> str:
    """'remix <link> make it rage' + 'drill' -> 'remix <link> make it drill' (links untouched)."""
    parts = re.split(r"(https?://\S+)", str(req or ""))
    for i in range(0, len(parts), 2):
        t, _ = _normalize_request(parts[i])
        for g in sorted(_genres_in_text(t), key=len, reverse=True):
            t = re.sub(rf"(?i)\b{re.escape(g)}\b", " ", t)
        parts[i] = t
    out = re.sub(r"\s+", " ", "".join(parts)).strip()
    return f"{out} {genre}"


def _at_most_three(msg):
    """'make 5 beats: trap, drill, phonk, crunk, detroit' -> the first three (23 Dec: five made one phonk beat). Everything else stays as typed."""
    t = str(msg or "")
    rx = r"(?i)(?<![\w.:#/-])(four|five|six|seven|eight|nine|ten|twenty|[4-9]|[1-9]\d)(\s+(?:[^\W\d][\w&-]*\s+){0,5}beats)\b"
    if re.search(r"https?://", t) or not re.search(rx, t):
        return t
    names = re.search(r":\s*(.+)$", t)
    want = [x.strip() for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", names.group(1)) if x.strip()] if names and "," in names.group(1) else []
    if 2 <= len(want) <= 3:                                                   # (he named two or three: that many)
        return re.sub(rx, lambda m: str(len(want)) + m.group(2), t, count=1)
    t = re.sub(rx, lambda m: "3" + m.group(2), t, count=1)
    return t[: t.index(":")] + ": " + ", ".join(want[:3]) if want else t


def _style_in(msg):
    """A style named in the request (styles.py) -> (what, the sentence with the parent genre in its place).
    what: '' none; 'detroit' a style; ('trap', 'Florida') = no style of its own yet, its closest genre; ['detroit', '', ..] = one per beat of a list."""
    t = str(msg or "")
    try:
        import styles as _sty
    except Exception:
        return "", t
    if re.search(r"(?i)\b(remix|swap|restyle)\b", t):
        return "", t
    parts = re.split(r"(https?://\S+)", t)
    words = " ".join(parts[::2])
    m = re.search(r":\s*(.+)$", words)                                         # '3 beats: detroit, jerk, trap'
    if m and "," in m.group(1):
        toks = [x for x in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", m.group(1)) if x.strip()][:3]
        got = [(n_, _sty.STYLES[n_]["parent"]) if n_ else ("", _comp.genre_of(x)) for x in toks for n_ in (_sty.find(x),)]
        if len(got) >= 2 and all(g for _, g in got) and any(n_ for n_, _ in got):
            return [n_ for n_, _ in got], words[: m.start()] + ": " + ", ".join(g for _, g in got)
    n = _sty.find(t)
    if n:
        rx, g_ = _sty.STYLES[n]["words"], _sty.STYLES[n]["parent"]
    else:
        near = _sty.nearest(t)
        if not near:
            return "", t
        rx, g_, n = next(k for k, v in _sty.NEAREST.items() if v == near), near[0], near
    rx = rf"(?i)(?<![\w-])(?:{rx})(?:\s+rap)?(?![\w-])"
    own_ = _genres_in_text(re.sub(rx, " ", words))
    if isinstance(n, tuple) and own_:                                         # 'a florida drill beat': he named the genre himself
        return "", t
    done = False
    for i in range(0, len(parts), 2):
        if own_:                                                              # 'detroit trap beat': the style decides which genre it lives in
            for x in own_:
                parts[i] = re.sub(rf"(?i)(?<![\w-]){re.escape(x)}(?![\w-])", " ", parts[i])
        if not done and re.search(rx, parts[i]):
            parts[i], done = re.sub(rx, f" {g_} ", parts[i], count=1), True
            parts[i] = re.sub(rx, " ", parts[i]) if not re.search(rx, g_) else parts[i]
    return n, re.sub(r"[ ]+", " ", "".join(parts)).strip()


def _wishes_in(msg) -> dict:
    """What the sentence leaves out or fixes: "no drums", "without hooks", "no piano", "2 minutes" (wishes.py)."""
    try:
        import wishes as _w
        return _w.read(msg, getattr(_comp, "WORDS", {}))
    except Exception as e:
        _warn(f"the words 'no ...' weren't read ({str(e)[-60:]})")
        return {"prefs": {}, "text": str(msg or ""), "said": []}


def _studio_run(msg: str) -> str:
    if _comp is not None:
        _comp.WISHES = {}                                                     # each request starts clean
    if str(msg).startswith("mixer edit {"):   # the app's Mixer: {"beat": name, "changes": {...}}
        try:
            pl_ = _json.loads(str(msg)[len("mixer edit "):])
        except ValueError:
            return _finish("ERROR: the Mixer sent a broken request.")
        return edit_beat(pl_.get("beat", ""), pl_.get("changes") or {})
    if str(msg).startswith("pro export {"):   # the app's Export window: {"beat": name, "what": [stems, midi, master, mix]}
        try:
            pl_ = _json.loads(str(msg)[len("pro export "):])
        except ValueError:
            return _finish("ERROR: the export request was broken.")
        return pro_export(pl_.get("beat", ""), pl_.get("what"))
    if re.match(r"(?i)\s*(?:please\s+)?(?:delete|erase|trash|throw away|get rid of)\b", str(msg)) and not re.search(r"https?://|\b(make|create)\b", str(msg), re.I):
        return ("studio understood: help | nothing was deleted and nothing was made. The studio never deletes beats by request - "   # 23 Dec: it made a NEW beat
                "to remove one, open it in the Library, press Show in folder and delete the file there.")
    few_ = _at_most_three(msg)
    r = _route(few_)
    if few_ != msg:
        msg = few_
        r["notes"] = list(r["notes"]) + ["3 beats at a time is the most - ask again for more"]
        _warn("3 beats at a time is the most - made the first 3, ask again for the rest")
    if r["mode"] == "again":   # "another take" / "again" / "one more" -> the last beat/swap/restyle request, new seed
        try:
            last = open(_LAST_REQ_FILE, encoding="utf-8").read().strip()
        except Exception:
            last = ""
        if not last:
            return "studio understood: again | but there is no earlier request to repeat yet - tell me what to make."
        better_ = bool(r["args"].get("better")) or bool(re.search(r"(?i)\b(better|improve\w*|best|higher|hq)\b", str(msg)))
        new_g = r["args"].get("genre") or ""
        if new_g:   # 'again but drill': the same song/request, the genre swapped
            last = _swap_genre(last, new_g)
            try:
                with open(_LAST_REQ_FILE, "w", encoding="utf-8") as f_:
                    f_.write(last)
            except Exception:
                pass
        msg = last + (" best quality" if better_ and not re.search(r"(?i)best|high|max|hq|quality", last) else "")
        r = _route(msg)
        r["notes"].insert(0, f"another take of: {last[:120]}" + (f" (now as {new_g})" if new_g else "")
                          + (" (aiming higher: best quality)" if better_ else ""))
    elif r["mode"] in ("beat", "restyle", "swap"):
        try:
            with open(_LAST_REQ_FILE, "w", encoding="utf-8") as f_:
                f_.write(str(msg).strip())
        except Exception:
            pass
    if r["mode"] == "beat" and _comp is not None:                             # 23 Dec: "no drums" was ignored and "no piano" added a piano
        w_ = _wishes_in(msg)
        if w_["said"]:
            r2_ = _route(w_["text"])
            if r2_["mode"] == "beat":
                r2_["notes"] = list(r2_["notes"]) + ["understood: " + ", ".join(w_["said"])]
                r, msg = r2_, w_["text"]
                _comp.WISHES = w_["prefs"]
                if r["args"].get("reference_audio_path") and set(w_["prefs"]) - {"mute", "no_tag"}:
                    _warn("a beat like a song keeps the song's own form and sounds - only 'no drums / no <part>' and 'no tag' were applied")
    st_, st_text = _style_in(msg) if r["mode"] in ("beat", "help") and _comp is not None else ("", msg)
    if st_:                                                                   # 23 Dec: Detroit, Jersey club, jerk ... came out as plain hip hop
        r3_ = _route(st_text)
        if r3_["mode"] == "beat":
            r3_["notes"] = [n_ for n_ in list(r["notes"]) + list(r3_["notes"]) if n_ != "not a music request I recognise"]
            r3_["notes"] = list(dict.fromkeys(r3_["notes"]))
            if isinstance(st_, tuple):
                r3_["notes"].append(f"{st_[1]} has no style of its own here yet - made as {st_[0]}, its closest")
                _warn(f"{st_[1]} has no style of its own in Beat Lab yet - this is a {st_[0]} beat, its closest relative")
            elif isinstance(st_, list):
                r3_["args"]["take_genres"] = [x.strip() for x in st_text.rsplit(":", 1)[1].split(",")]
                r3_["args"]["takes"], r3_["args"]["genre"] = len(st_), ""
                _comp.WISHES = dict(_comp.WISHES or {}, styles=st_)
                r3_["notes"].append("styles: " + ", ".join(x or g_ for x, g_ in zip(st_, r3_["args"]["take_genres"])))
            else:
                _comp.WISHES = dict(_comp.WISHES or {}, style=st_)
                r3_["notes"].append(f"style: {st_}")
            r, msg = r3_, st_text
    a = r["args"]
    _RESEARCH["notes"] = []
    _RESEARCH["song"] = {}
    _RESEARCH["instr"] = []
    _RESEARCH["remix_push"] = []
    _RESEARCH["verse_lines"] = None
    _RESEARCH["thread"] = None
    _RESEARCH["named"] = (a.get("genre") or "").split(" ")[0] if r["mode"] == "beat" else ""
    links_ = re.findall(r"https?://\S+", str(msg))
    _RESEARCH["ticket"] = ticket_ = object()   # this request's ticket: a late result from an earlier one is ignored
    if links_ and r["mode"] in ("beat", "restyle", "swap"):
        def _bg(u=links_[0].rstrip(".,:;!?)'\""), tk=ticket_):   # the Researcher studies the song WHILE it downloads
            try:
                res_ = _research_song(u)
            except Exception as e:
                res_ = {"notes": [f"song research skipped ({str(e)[-50:]})"], "instruments": []}
            if _RESEARCH.get("ticket") is tk:
                _RESEARCH["song"] = res_
        th = threading.Thread(target=_bg, daemon=True)
        th.start()
        _RESEARCH["thread"] = th
    if r["mode"] in ("beat", "restyle", "swap"):
        try:   # the Researcher works first: loose wording + unknown styles looked up online
            sref_ = _song_ref(msg) if r["mode"] == "beat" and not links_ else ""
            rs = _research_style(msg.replace(sref_, " ") if sref_ else msg)   # a reference song's title is not a style
            _RESEARCH["notes"] = rs["notes"]   # the song notes are added when the background research is done
            if rs["genre"] and r["mode"] == "beat" and not a.get("take_genres"):
                a["genre"] = rs["genre"]   # the researched style beats a word match
            if rs["sounds"]:
                key = "prompt_tags" if r["mode"] == "beat" else ("target_genre_tags" if r["mode"] == "restyle" else "new_instruments")
                a[key] = ", ".join([x for x in [a.get(key, "")] + rs["sounds"] if x])
        except Exception as e:
            _warn(f"research skipped ({str(e)[-60:]})")
    shown = ", ".join(f"{k}={v}" for k, v in a.items() if v not in ("", None, []))
    head = f"studio understood: {r['mode']} | {shown}" + (f" | {'; '.join(r['notes'])}" if r["notes"] else "") + "\n"
    if _HEALTH["warns"] and not _HEALTH["shown"] and r["mode"] != "doctor":
        _HEALTH["shown"] = True
        head += "start-up check: " + "; ".join(_HEALTH["warns"][:4]) + "\n"
    if r["mode"] == "beat":
        return head + generate_Instrumental_Track(**a)
    if r["mode"] == "swap":
        return head + swap_instruments_remix(**a)
    if r["mode"] == "restyle":
        return head + restyle_song_exact_melody(**a)
    if r["mode"] == "multiremix":
        try:
            with open(_LAST_REQ_FILE, "w", encoding="utf-8") as f_:
                f_.write(str(msg).strip())
        except Exception:
            pass
        _SURPRISE_USED.clear()
        _SURPRISE_USED.update(a["genres"])
        outs = []
        for i in range(a["n"]):
            g_ = a["genres"][i] if i < len(a["genres"]) else "surprise"
            _SURPRISE_PICK.clear()
            o_ = restyle_song_exact_melody(song_query_or_file=a["song"], target_genre_tags=g_)
            outs.append((f"--- take {i + 1} of {a['n']} ---\n" if a["n"] > 1 else "") + o_)
        return head + "\n\n".join(outs)
    if r["mode"] == "check":
        return head + check_track(**a)
    if r["mode"] == "rate":
        return head + rate_track(**a)
    if r["mode"] == "analyze":
        return head + _research_link(a.get("search_query", ""))
    if r["mode"] == "learn":
        return head + _learn_example(**a)
    if r["mode"] == "genres":
        return head + _genre_library_status(start=True)
    if r["mode"] == "styles":
        return head + _learn_styles()
    if r["mode"] == "instrcheck":
        return head + _instrument_report()
    if r["mode"] == "addref":
        outs = []
        for u in a["urls"][:5]:
            try:
                outs.append(_add_reference(u, a.get("genre", ""), a.get("force", False)))
            except _Cancelled:
                raise
            except Exception as e:
                outs.append(f"NOT ADDED: {u} ({str(e)[-80:]})")
        return head + "\n\n".join(outs)
    if r["mode"] == "revise":
        return head + revise_track(**a)
    if r["mode"] == "doctor":
        return head + studio_doctor()
    if r["mode"] == "selftest":
        return head + _selftest()
    return head + ("I can: make a beat (optionally 'like <link>', 'best quality', '2 versions', "
                   "'3 beats: drill, trap, phonk', 'short verses', 'from scratch'), swap a song's instruments, remake a song "
                   "in a new genre, 'another take' / 'make it better', check a beat, 'research <link>', "
                   "'add <link> to the <genre> references', 'learn the genres', 'check the genre instruments'.\n"
                   "SHOW THIS TO THE USER AND WAIT - do not send a new request yourself.")


EXAMPLES_FILE = os.path.join(LOG_DIR, "examples.json")   # versions MooNxShaDoOW SAID are good - the team learns from them


def _learn_example(url: str = "", kind: str = "restyle", said: str = "") -> str:
    """MooNxShaDoOW called a song a good example: study it like a producer - the original (if there is one) and what changed,
    the version's own sound, how loud the vocal sits over the new backing - and keep it for future swaps/restyles."""
    try:
        with open(os.path.join(LOG_DIR, "last_learn_kind.txt"), "w", encoding="utf-8") as fh:
            fh.write(kind)
    except Exception:
        pass
    base = fetch_and_analyze_song(search_query=url)
    if base.startswith("ERROR"):
        return base
    g = re.search(r"^genre: ([^(\n]+)", base, re.M)
    b = re.search(r"^bpm: ([\d.]+)", base, re.M)
    t = re.search(r"^title: (.+)$", base, re.M)
    srcf = re.search(r"^source_file: (.+)$", base, re.M)
    vox = re.search(r"^vocals_path: (.+)$", base, re.M)
    back = re.search(r"^reference_audio_path: (.+)$", base, re.M)
    ex = {"url": url, "title": (t.group(1).strip() if t else url)[:100], "kind": kind, "said": said[:200], "t": int(time.time()),
          "bpm": float(b.group(1)) if b else None, "genre": g.group(1).strip() if g else ""}
    try:
        ex["profile"] = {k: round(float(v), 3) for k, v in _tc.mix_profile(srcf.group(1).strip(), FFMPEG).items()
                         if k in ("bass", "high", "width", "lufs", "punch_db")} if srcf else {}
    except Exception:
        ex["profile"] = {}
    try:   # the example's sound fingerprint: the critic's ear for this genre (its word labels miss some genres)
        if _cr is not None and srcf:
            e_ = _cr.embed_audio(srcf.group(1).strip(), FFMPEG)
            if e_ is not None:
                ex["emb"] = [round(float(v), 4) for v in e_]
        # its instruments, heard on the backing alone (the vocal would cover them up)
        bk_ = back.group(1).strip() if back and back.group(1).strip() and os.path.exists(back.group(1).strip()) else ""
        ex["instruments"] = (_cr.instruments_of(bk_, FFMPEG) if (bk_ and _cr is not None) else {}) or _instr_from_emb(ex.get("emb"))
    except Exception:
        pass
    try:   # how loud the vocal sits over the new backing (the Engineer's yardstick for future remixes)
        if vox and back and vox.group(1).strip() and os.path.exists(vox.group(1).strip()):
            vp = _tc.vocal_presence(vox.group(1).strip(), [back.group(1).strip()], 0.0, FFMPEG)
            if vp:
                ex["vocal"] = vp
    except Exception:
        pass
    sr = {}
    try:
        sr = _research_song(url)
    except Exception:
        pass
    rx = sr.get("remix") or {}
    vk = re.search(r"(?i)\b([a-z&-]+)\s+version\b", ex["title"])
    if rx.get("kind", "").endswith("version") and vk:
        ex["target_genre"] = vk.group(1).lower()   # 'reggae version' -> reggae
    else:
        ex["target_genre"] = (_genres_in_text(ex["title"]) or [ex["genre"]])[0]
    ex["family"] = _gs_fam(ex["target_genre"]) or _gs_fam(ex["genre"])
    if rx.get("instruments") and ex.get("instruments"):   # how the swap changed the instruments
        o_ = [k for k in rx["instruments"] if k not in VOICE_LIKE]
        v_ = [k for k in ex["instruments"] if k not in VOICE_LIKE]
        ex["instr_moves"] = {"in": [k for k in v_ if k not in o_][:4], "out": [k for k in o_ if k not in v_][:4], "kept": [k for k in v_ if k in o_][:4]}
    if rx.get("found"):
        moves, push = _remix_moves(rx, ex["bpm"] or 0.0, ex.get("target_genre") or ex["genre"], ex["profile"])
        ex.update(original=rx.get("title") or rx.get("base"), orig_bpm=rx.get("bpm"), moves=moves, push=push)
    else:
        ex.update(original=rx.get("base") or "", moves=[], push=[])
    try:
        data = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
        data = [d for d in data if d.get("url") != url] + [ex]
        _json.dump(data[-30:], open(EXAMPLES_FILE, "w", encoding="utf-8"), indent=1)
    except Exception as e:
        return f"ERROR: couldn't save the example ({e})"
    L = [f"LEARNED from your example ({'genre swap' if kind == 'restyle' else 'instrument swap' if kind == 'swap' else 'remix'}): {ex['title']}"]
    if ex.get("original"):
        L.append(f"  original: {ex['original']}" + (f" ({ex.get('orig_bpm')} BPM)" if ex.get("orig_bpm") else " (not found online - learned from the version itself)"))
    L.append(f"  the version: {ex['target_genre'] or ex['genre']}, {ex['bpm']:.0f} BPM" if ex.get("bpm") else f"  the version: {ex['target_genre']}")
    if ex["moves"]:
        L.append("  what it changed: " + "; ".join(ex["moves"]))
    im_ = ex.get("instr_moves") or {}
    if im_.get("in") or im_.get("out"):
        L.append("  instruments: " + (f"brought in {', '.join(im_['in'])}" if im_.get("in") else "")
                 + ("; " if im_.get("in") and im_.get("out") else "") + (f"dropped {', '.join(im_['out'])}" if im_.get("out") else "")
                 + (f"; kept {', '.join(im_['kept'])}" if im_.get("kept") else ""))
    if ex.get("vocal"):
        L.append(f"  vocal over the new backing: {ex['vocal']['over_db']:+.1f} dB (covered {ex['vocal']['masked'] * 100:.0f}%) - "
                 "the Engineer will aim remixes there")
    p_ = ex.get("profile") or {}
    if p_:
        L.append(f"  its sound: {p_.get('bass', 0) * 100:.0f}% bass, {p_.get('high', 0) * 100:.1f}% highs, width {p_.get('width', 0):.2f}")
    L.append(f"  the team will use it in future {'genre swaps (remake ... as ' + (ex['target_genre'] or 'a genre') + ')' if kind == 'restyle' else 'instrument swaps'}"
             f" - {len(data[-30:])} example(s) learned so far")
    return "\n".join(L)


def _examples_for(mode: str, target_text: str) -> list:
    """The learned examples that fit this job: same kind (genre swap / instrument swap), same target genre first."""
    try:
        data = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
    except Exception:
        return []
    kind = "restyle" if mode == "restyle" else "swap"
    fam = next((_gs_fam(gn) for gn in _genres_in_text(target_text)), "")
    tgt = _norm_words(target_text)
    def score(d):
        return (2 if d.get("target_genre") and d["target_genre"] in tgt else 1 if fam and d.get("family") == fam else 0,
                1 if d.get("kind") == kind else 0, d.get("t", 0))
    pool = [d for d in data if d.get("kind") in (kind, "restyle", "swap", "remix")]
    pool.sort(key=score, reverse=True)
    return [d for d in pool if score(d)[0] > 0][:2]   # only examples of the same target genre / family steer the sound


def _example_vocal(mode: str):
    """The vocal level of MooNxShaDoOW's examples of this kind - general mixing know-how, used for any genre."""
    try:
        data = _json.load(open(EXAMPLES_FILE, encoding="utf-8")) if os.path.exists(EXAMPLES_FILE) else []
    except Exception:
        return None
    kind = "restyle" if mode == "restyle" else "swap"
    v = [d["vocal"]["over_db"] for d in data if d.get("vocal") and d.get("kind") in (kind, "remix")]
    return float(np.median(v)) if v else None


def _research_link(url: str) -> str:
    """'research <link>': the measured facts + everything the Researcher finds online, compact for the chat."""
    base = fetch_and_analyze_song(search_query=url)
    if base.startswith("ERROR") or not str(url).startswith(("http://", "https://")):
        return base
    keep = [l for l in base.splitlines() if l.split(":")[0] in ("title", "bpm", "musical_key", "duration_sec", "genre", "feel")]
    L = ["SONG FACTS (measured):"] + ["  " + l for l in keep]
    notes = list(_RESEARCH.get("notes") or [])   # the music-video check lands here during the download
    try:
        sr = _research_song(url)
    except Exception as e:
        sr = {"notes": [f"song research failed ({str(e)[-60:]})"]}
    notes += [n for n in sr.get("notes") or [] if n not in notes]
    rx = sr.get("remix") or {}
    if rx.get("found"):
        try:
            g = re.search(r"^genre: ([^(\n]+)", base, re.M)
            b = re.search(r"^bpm: ([\d.]+)", base, re.M)
            srcf = re.search(r"^source_file: (.+)$", base, re.M)
            prof = _tc.mix_profile(srcf.group(1).strip(), FFMPEG) if srcf else {}
            moves, push = _remix_moves(rx, float(b.group(1)) if b else 0.0, (g.group(1).strip() if g else ""), prof)
            if rx.get("structure"):
                notes.append(_structure_note(rx["structure"], "the original's"))
            notes.append("what the remixer changed vs the original: " + ("; ".join(moves) if moves else "the sound stays close to the original"))
            if push:
                notes.append("a beat 'like' this remix would push: " + ", ".join(push))
        except Exception as e:
            notes.append(f"remix comparison skipped ({str(e)[-50:]})")
    L.append("RESEARCHER (looked up online):")
    L += ["  - " + n for n in notes] or ["  - nothing extra found online"]
    L.append("Next: Create -> Beat like a song with this link uses all of this: its tempo, key and feel. Turn on "
             "Follow it closely to also play its chords and follow its layout (the song's melody is never copied - the studio writes its own).")
    return "\n".join(L)


def _lab_play(name, swap=None):
    """For the listening lab: a saved beat's parts, played in memory (nothing is saved). swap = {part: instrument}"""
    import copy as _copy
    pj = _load_project(name)
    if not pj:
        return None, ""
    S, var = _copy.deepcopy(pj["S"]), dict(pj.get("var") or {})
    if (swap or {}).get("_replay"):                                          # "_replay": {"variety": 28} = the same beat, written again with a newer step
        S = _comp.compose(**dict(S.replay, **swap["_replay"]))
        swap = {k: v for k, v in swap.items() if k != "_replay"}
    for k in [x for x in (swap or {}) if x.startswith("_")]:                # "_v25": true = with a newer mix step switched on
        setattr(S, k[1:], swap[k])
    S.inst.update({k: v for k, v in (swap or {}).items() if S.inst.get(k)})
    lib = _slib()
    if lib is not None:
        lib.ensure_built()
    _mine_words()
    out = _comp.render(S, os.path.join(STUDIO_DIR, "samples"), lib, var, FFMPEG, stems=True)
    return out["parts"], {"genre": S.genre, "style": (S.design or {}).get("style"), "bpm": round(S.bpm), "inst": dict(S.inst), "dens": (S.design or {}).get("density"), "chords": (S.design or {}).get("chords")}


@mcp.tool()
def studio_doctor() -> str:
    """Health check of the whole studio: music server, models, YouTube downloader age, critic, GPU, disk space,
    internet. Use when something fails, before a long session, or when the user asks 'is everything ok'.
    Report each WARN line and its fix to the user."""
    out = []
    def ok(t): out.append("OK   " + t)
    def warn(t, fix): out.append(f"WARN {t} -> {fix}")
    try:   # the makers' listening lab: only when a job file was put in <logs>/ear_lab
        if os.path.isfile(os.path.join(LOG_DIR, "ear_lab", "job.json")) and os.path.isfile(os.path.join(STUDIO_DIR, "ear_lab.py")):
            import importlib
            import ear_lab as _el
            importlib.reload(_el)
            ok(_el.run(_cr, LOG_DIR, BEATS_DIR, FFMPEG, _lab_play))
    except Exception as e:
        warn(f"listening lab: {str(e)[-150:]}", "nothing to do - it's only a measuring tool")
    # the composer: it makes every beat, remix and swap (the old AI engine is retired)
    if _comp is None or _rc is None:
        warn("composer not loaded", "open Setup -> Repair (it re-checks every step and puts back what's missing)")
    else:
        kit_ = composer_instrument_names()
        (ok(f"composer ready: {len(_comp.GENRES)} genres, {len(kit_)} instruments in the kit") if len(kit_) >= 12
         else warn(f"composer kit has only {len(kit_)} instruments", "open Setup -> Repair (it re-checks every step and puts back what's missing)"))
    if os.path.isdir(ACE15_DIR):   # only on PCs that still have the retired engine's files
        out.append("INFO old AI engine (ACE-Step) retired - not used; its folder can be removed to free disk space")
    # tools
    ok("ffmpeg") if os.path.exists(FFMPEG) else warn("ffmpeg not found", "open Setup -> Repair (it re-checks every step and puts back what's missing)")
    if os.path.exists(YTDLP):
        try:
            v = subprocess.run([YTDLP, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
            d = time.strptime(v[:10], "%Y.%m.%d")
            age = int((time.time() - time.mktime(d)) / 86400)
            (ok(f"YouTube downloader yt-dlp {v} ({age} days old)") if age <= 45 else
             warn(f"yt-dlp {v} is {age} days old - YouTube changes often and old versions stop working",
                  f"double-click {os.path.join(STUDIO_DIR, 'update_ytdlp.bat')}"))
        except Exception:
            warn("yt-dlp version unknown", f"double-click {os.path.join(STUDIO_DIR, 'update_ytdlp.bat')}")
    else:
        warn("yt-dlp missing", f"double-click {os.path.join(STUDIO_DIR, 'update_ytdlp.bat')}")
    ok("Node.js (needed by yt-dlp for YouTube)") if os.path.exists(NODE_EXE) else warn("Node.js missing", "open Setup -> Repair (it adds the studio's own Node.js - YouTube downloads need it)")
    # critic
    if _cr is None:
        warn("AI critic not loaded", "open Setup -> Repair (it re-checks every step and puts back what's missing)")
    else:
        st = getattr(_cr, "_STATE", {})
        (warn(f"AI critic error: {str(st.get('error'))[:120]}", "open Setup -> Repair (it re-checks every step and puts back what's missing)") if st.get("error")
         else ok(f"AI critic ready ({st.get('model_id') or 'loads on first use'})"))
    # GPU
    g = _gpu_stats()
    if g:
        (ok(f"GPU {g[0]:.1f}/{g[1]:.0f} GB used, {g[2]:.0f} C") if g[2] < GPU_HOT_C else
         warn(f"GPU is hot ({g[2]:.0f} C)", "let it cool; the studio pauses by itself before the next beat"))
    else:
        out.append("INFO GPU stats unavailable (nvidia-smi not found)")
    # disk
    try:
        free = shutil.disk_usage(os.path.splitdrive(STUDIO_DIR)[0] + os.sep if os.path.splitdrive(STUDIO_DIR)[0] else STUDIO_DIR).free / 1e9
        ok(f"disk {os.path.splitdrive(STUDIO_DIR)[0] or '/'} {free:.0f} GB free") if free >= 15 else warn(f"disk {os.path.splitdrive(STUDIO_DIR)[0] or '/'} only {free:.0f} GB free",
            "free some space - Health -> Folder -> Check the folder, then empty _to_delete")
    except Exception:
        pass
    try:   # the program folder stays free of junk (MooNxShaDoOW 17 Dec) - tidy_studio.py knows what the program no longer uses
        import tidy_studio as _td
        j_ = _td.found()
        b_ = _td.size_of(_td.BIN) if os.path.isdir(_td.BIN) else 0
        (warn(f"{len(j_)} unused item(s) in the studio folder ({_td.gb(sum(s for *_, s in j_))})",
              "Health -> Folder -> Check the folder") if j_ else ok("studio folder clean"))
        if b_ > 1e9:
            warn(f"_to_delete holds {_td.gb(b_)}", "Health -> Folder -> empty it (type DELETE)")
    except Exception:
        pass
    ok(f"beats folder ({len([f for f in os.listdir(BEATS_DIR) if f.lower().endswith('.mp3')])} MP3s)") if os.path.isdir(BEATS_DIR) \
        else warn("beats folder missing", f"create {BEATS_DIR}")
    lib_ = _slib()
    if lib_ is None:
        warn("sample library not loaded", "open Setup -> Repair (it re-checks every step and puts back what's missing)")
    else:
        st_ = lib_.status()
        kits_ = st_.get("kick", 0)
        (ok(f"sample library: {kits_} signature kits, {st_.get('808', 0)} 808 notes, {len(st_.get('_packs', []))} free instrument packs")
         if kits_ and st_.get("808") else warn("signature kit / 808 samples missing", "unzip the Beat Lab release again over its folder (your beats are kept)"))
        if not (st_.get("rhodes") and st_.get("nylon_guitar")):   # v2 keys + v3 modelled instruments
            out.append(f"INFO studio-made keys/synths/choir being built now ({lib_.ensure_built()} sounds)")
    # internet: the Researcher's sources (Wikipedia, MusicBrainz)
    for name_, url_ in (("Wikipedia (Researcher)", "https://en.wikipedia.org/w/api.php?action=opensearch&search=hip%20hop&limit=1&format=json"),
                        ("MusicBrainz (genre lookup)", "https://musicbrainz.org/ws/2/genre/all?limit=1&fmt=json"),
                        ("Apple Music catalogue (song length)", "https://itunes.apple.com/search?term=drake&entity=song&limit=1"),
                        ("Deezer catalogue (song length)", "https://api.deezer.com/search?q=drake&limit=1"),
                        ("LRCLIB synced lyrics (song structure)", "https://lrclib.net/api/search?track_name=hello&artist_name=adele")):
        try:
            _web_json(url_, timeout=8)
            ok(f"internet: {name_}")
        except Exception as e:
            warn(f"internet: {name_} not reachable ({type(e).__name__}: {str(e)[:90]})",
                 "check the internet / firewall for python.exe; the studio still works by listening")
    bad = [l for l in out if l.startswith("WARN")]
    return ("ALL GOOD\n" if not bad else f"{len(bad)} THING(S) TO FIX\n") + "\n".join(out)


def _portable_copy_refresh():
    """MooNxShaDoOW 16 Dec: a RECENT copy of the studio must always be on D: (to move it to another PC). At start-up, when
    the newest portable zip is older than a day or any studio code / rules file changed since, make a fresh one in the
    background (D:\\ai_studio_backups\\portable, the 5 newest kept). Never blocks or fails the studio."""
    try:
        import export_studio as _ex
        root = getattr(_sp, "BACKUP_DIR", "")
        if not root or not os.path.isdir(os.path.dirname(root.rstrip("\\/")) or root):
            return
        port = os.path.join(root, "portable")
        zips = sorted(f for f in (os.listdir(port) if os.path.isdir(port) else []) if f.startswith("ai_studio_export_") and f.endswith(".zip"))
        newest = os.path.getmtime(os.path.join(port, zips[-1])) if zips else 0.0
        changed = max([os.path.getmtime(os.path.join(STUDIO_DIR, f)) for f in _ex.CODE + _ex.RULES + _ex.BATS
                       if os.path.isfile(os.path.join(STUDIO_DIR, f))] + [0.0])
        if newest and time.time() - newest < 86400 and changed <= newest:
            return
        time.sleep(90)   # let the music server and the critic load first
        z, n, size = _ex.export(out_dir=port)
        _log_line_remix(f"portable copy refreshed: {z} ({n} files, {size / 1e6:.0f} MB)")
    except Exception as e:
        try:
            _log_line_remix(f"portable copy skipped ({str(e)[-80:]})")
        except Exception:
            pass
