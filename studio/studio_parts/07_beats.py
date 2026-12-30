"""MooNxShaDoOW's Beat Lab - studio part 07: Mode 1 beats: the composed beat and generate_Instrumental_Track.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
_GENERIC_Q = re.compile(r"(?i)^\s*[<\[(]?\s*(official|audio|music|video|lyrics?|radio edit|song|title|artist|[-–_\s<>()\[\]])*\s*$")

def _first_filled(*vals):
    """First non-empty value (models sometimes use other parameter names)."""
    for v in vals:
        if isinstance(v, list) and any(str(x).strip() for x in v):
            return v
        if v is not None and not isinstance(v, list) and str(v).strip():
            return v
    return ""

def _pick_query(*candidates) -> str:
    """Prefer a YouTube link; ignore placeholders like 'Official Audio' or '<Artist - Song Title Official Audio>'."""
    vals = [str(c).strip() for c in candidates if c and str(c).strip()]
    for v in vals:
        m = re.search(r"https?://\S+", v)
        if m:
            return m.group(0).rstrip(").,'\"")
    for v in vals:
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", v):
            return f"https://www.youtube.com/watch?v={v}"
    vals = [v for v in vals if not _GENERIC_Q.match(v) and "<" not in v]
    return max(vals, key=len) if vals else ""

# ---------- tools ----------


def fetch_and_analyze_song(search_query: str = "", query: str = "") -> str:
    """Download a song from a YouTube URL or search text (official audio) and analyze it. Returns the REAL title plus bpm, musical_key, duration_sec, reference_audio_path, vocals_path."""
    _WARNINGS.clear()
    q = _pick_query(search_query, query)
    if not q:
        return "ERROR: provide search_query: the YouTube link, or '<Artist> - <Song>'. Generic text like 'Official Audio' alone is not a song. DO NOT RETRY: pass the user's YouTube link exactly as they wrote it, or ask them for it."
    try:
        src, title = _download_yt_audio(q)
        with GPU_LOCK:
            a = _build_clean_ref_and_analyze(src)
        a["genre"], a["genre_how"] = _detect_genre(title, a.get("reference_audio_path", ""))
        return _format_analysis(title, src, a)
    except Exception as e:
        return _finish("ERROR: " + __import__("plain_errors").say(e))

LIKE_MAX_S = 150         # beat like a song: no new round of takes once playing them would pass this many seconds
COMPOSE_AUDITIONS = 2   # composed takes rendered per beat; the critic keeps the one it likes best


def _session_story(g, S, best, cands, var, tone, tag_note, fx_, chk, ev, sp_, tm_, ref_note, follow, project, rs_) -> list:
    """The session in order, for the report (21 Dec). Every step says who did what and what came out of it."""
    st, n = [], [0]

    def step(who, what):
        n[0] += 1
        st.append(f"{n[0]}. {who}: {what}")
    try:
        with open(os.path.join(LOG_DIR, "last_request.txt"), encoding="utf-8") as fh_:
            req_ = fh_.read().strip()
    except Exception:
        req_ = ""
    if project:
        step("Request", f"re-play of {project.get('name', 'a beat')} with the Mixer edits")
    elif req_:
        step("Request", f'"{_song_file.words(req_, LOG_DIR)[:300]}"')
    link_ = any(x_.startswith(("the link", "the linked song")) for x_ in rs_)
    step("Researcher", ("studied the link and the genre - see THE RESEARCHER" if link_ else
                        f"nothing new to look up - the {_shown(S) or g} DNA from the stored research"))
    plan_ = [f"{_shown(S) + ' - ' if _shown(S) else ''}{g} at {S.bpm:g} BPM in {S.key}"]
    rules_ = getattr(S, "rules", None) or {}
    if rules_:
        plan_.append("your song rules kept (" + ", ".join(f"{k_} {v_}" for k_, v_ in rules_.items()) + ")")
    nh_ = sum(1 for n_, _b, _n in S.sections if n_.startswith("hook"))
    plan_.append(f"{nh_} hook{'s' if nh_ != 1 else ''}, {len(S.sections)} sections")
    if follow and (follow.get("prog") or follow.get("layout")):
        plan_.append("following the linked song's " + " and ".join(k_ for k_ in ("chords", "layout") if follow.get({"chords": "prog", "layout": "layout"}[k_])))
    step("Team meeting (Producer + Composer)", "; ".join(plan_))
    mx_ = getattr(S, "mix_used", None) or {}
    uc_ = {}
    try:
        uc_ = _comp.user_choices(S) or {}
    except Exception:
        pass
    if mx_ or uc_:
        why_ = []
        for x_ in [f"{k_} {v_ if v_ == 'muted' else ('%+g dB' % v_)}" for k_, v_ in mx_.items()] + [str(v_) for v_ in uc_.values()]:
            if x_ not in why_:
                why_.append(x_)
        if "your Mixer settings were left out" in (ref_note or ""):   # 22 Dec (MooNxShaDoOW: "mixer gets ignored in beat like")
            why_ = [x_.replace("your instruments", "the song's instruments") for x_ in why_]
            step("The linked song (your Mixer is left out)", "the team judged these as the song's own choices, not faults: "
                 + ", ".join(why_[:10]))
        else:
            step("Your Mixer", "the team judged these as your choice, not a fault: " + ", ".join(why_[:10]))
    if len(cands) > 1:
        sc_ = ", ".join(f"#{i_ + 1} {c_['score']:.3f}" if c_.get("score") is not None else f"#{i_ + 1} -" for i_, c_ in enumerate(cands))
    kit_ = str((best.get("var") or {}).get("label") or var.get("label") or "-").replace("(variants rotate each beat)", "").strip()
    if len(cands) > 1:
        step("Composer + Critic", f"composed {len(cands)} takes, each on a different kit + 808 ({sc_}); the critic kept #{cands.index(best) + 1} "
                                  f"({kit_})")
    else:
        step("Composer", f"composed the beat and played it on real instruments ({kit_})")
    m_ = ["mastered"]
    m_.append("tone fixed per instrument toward the genre" if tone else ("no automatic tone fix - your Mixer volumes are final" if mx_ else "no tone fix needed"))
    if getattr(S, "aim_note", ""):
        m_.append(S.aim_note)
    if getattr(S, "held_back", None) or getattr(S, "stands_out", None) is not None or getattr(S, "place_error", ""):
        import in_place as _ip
        m_.append(_ip.say(S)[:1].lower() + _ip.say(S)[1:])
    step("Engineer", "; ".join(m_))
    pn_ = _comp.producer_note(S) if hasattr(_comp, "producer_note") else ""
    if pn_:
        step("Producer", pn_.replace("Producer: ", "", 1))
    if fx_:
        step("DJ", "added " + ", ".join(fx_))
    if tag_note:
        step("Producer", tag_note)
    try:
        cl_ = re.sub(r"(?i)^check:\s*", "", str(_tc.short_line(chk)))
    except Exception:
        cl_ = "check: " + ("problems found" if chk.get("error") else "done")
    step("Final check", f"{cl_}; {chk['dna']['ok']}/{chk['dna']['n']} genre DNA traits")
    if sp_.get("grade") is not None:
        step("Head of Quality", f"{sp_['grade']:g}/10" + (f" - biggest fix: {sp_['fix']}" if sp_.get("fix") else ""))
    pnl_ = ev.get("panel") or []
    if pnl_:
        step("The team listened", f"{_team_avg(ev):.1f}/10 - " + ", ".join(f"{p_[0]} {p_[1]}" for p_ in pnl_)
             + (f"; critic: {ev.get('verdict')}" if ev.get("verdict") else ""))
    if _WARNINGS:
        step("Problems on the way", "; ".join(str(w_) for w_ in _WARNINGS))
    else:
        step("Problems on the way", "none")
    if len(tm_) >= 2:
        tot_ = tm_[-1][1] - tm_[0][1]
        step("Time", ", ".join(f"{tm_[i_ + 1][0]} {tm_[i_ + 1][1] - tm_[i_][1]:.0f}s" for i_ in range(len(tm_) - 1))
             + f" - total {int(tot_ // 60)}:{int(tot_ % 60):02d}")
    return st


_PREFETCH = {}   # 22 Dec (speed): the next beat of a several-genre request, composed + played early (key -> Future)


def _prefetch_key(g, words, bpm_val, key_val, vb, dur, like):
    return (str(_comp.genre_of(g) or g), str(words), str(bpm_val), str(key_val), str(vb), round(float(dur), 1), bool(like))


def _speed_plan_cached() -> dict:
    """The plan this beat was started with (no new measuring)."""
    return dict((_STAGE.get("speed") or {}))


def _speed_plan() -> dict:
    """How much may run side by side on this PC right now (speed.py); 'light' / 'balanced' / 'best' from Settings."""
    try:
        import speed as _spd
        return _spd.plan(str((_sp.CFG or {}).get("speed_profile") or "balanced"))
    except Exception:
        return {"workers": 1, "prefetch": False, "why": ""}


def _genre_level_lo(genre) -> float:
    """The quietest level that is still normal for the genre (LUFS). The master presses less on purpose in the dynamic genres (boom bap,
    g-funk, r&b, lo-fi: their own reference songs sit at -13.5 to -17) - the judge must not call that a fault (23 Dec: he did)."""
    try:
        v_ = sorted(float((x_.get("profile_beat") or x_.get("profile") or {})["lufs"]) for x_ in (_genre_lib().get(genre) or {}).get("refs") or []
                    if (x_.get("profile_beat") or x_.get("profile") or {}).get("lufs") is not None)
        return max(-16.0, min(-13.5, v_[len(v_) // 2] - 0.5)) if len(v_) >= 4 else -13.5
    except Exception:
        return -13.5


def _team_draft(genre, make, keep=1, like=False, seed=None) -> list:
    """The team's meeting before a beat is played (team_room.py, 23 Dec): many drafts on paper, the experts agree on one.
    [(S, seed)] - `keep` different ones. A beat like a song is judged by its closeness to the song instead."""
    if not like:
        try:
            import team_room as _tr
            seeds_ = iter([seed] if seed else [])
            got_ = _tr.meeting(make, drafts=_tr.DRAFTS, keep=keep, new_seed=lambda: next(seeds_, None) or random.randint(1, 2147483647))
            return [(S_, sd_) for S_, sd_, _v in got_]
        except Exception as e:
            _warn(f"the team couldn't hold its meeting ({str(e)[-70:]}) - played the first draft")
    out_ = []
    for _ in range(max(1, keep)):
        sd_ = seed or random.randint(1, 2147483647)
        seed = None
        out_.append((make(sd_), sd_))
    return out_


def _prefetch_beat(g, words, bpm_val, key_val, vb, dur, follow=None, like=False) -> None:
    """Start composing + playing the NEXT beat in the background while this one is mastered and listened to (mastering
    mostly waits on ffmpeg and the GPU, so the CPU is free). Only when the PC has room right now; same beat either way:
    the same steps in the same order, just earlier."""
    if float(dur or 0) > 300.5:                                               # (a long beat waits its turn)
        return
    try:
        import speed as _spd
        if not _spd.still_room():
            return
    except Exception:
        return
    from concurrent.futures import ThreadPoolExecutor
    lib = _slib()
    samples = os.path.join(STUDIO_DIR, "samples")
    gg = _comp.genre_of(g) or "trap"
    pf_ = _comp.like_prefs() if like else _comp.user_prefs(gg)
    var = dict(lib.next_variant(gg, pf_), genre=gg) if lib is not None else {}
    hooks_pick = random.choice((2, 3))
    seed_ = random.randint(1, 2147483647)
    avail = _ins.available(samples, FFMPEG)

    def _job():
        S, seed_b = _team_draft(gg, lambda sd_: _comp.compose(gg, bpm_val, key_val, sd_, words, vb, float(dur), avail, follow=follow,
                                                              hooks_pick=hooks_pick, **({"prefs": _comp.like_prefs()} if like else {})), 1, like, seed_)[0]
        return {"S": S, "seed": seed_b, "var": var, "hooks_pick": hooks_pick,
                "out": _comp.render(S, samples, lib, var, FFMPEG)}
    ex_ = ThreadPoolExecutor(max_workers=1)
    _PREFETCH[_prefetch_key(gg, words, bpm_val, key_val, vb, dur, like)] = ex_.submit(_job)
    ex_.shutdown(wait=False)


def _composed_beat(*a, **kw) -> dict:
    """22 Dec (MooNxShaDoOW: "optimize it for faster workloads, same quality"): measure before changing anything. When
    <logs>/profile_on exists, each beat is timed function by function into <logs>/profile/ (off otherwise: no cost)."""
    flag_ = os.path.join(LOG_DIR, "profile_on")
    try:                                                                  # the file must say "on" (writing "off" stops it)
        on_ = os.path.exists(flag_) and open(flag_, encoding="utf-8", errors="ignore").read(8).strip().lower().startswith("on")
    except OSError:
        on_ = False
    if not on_:
        return _composed_beat_run(*a, **kw)
    import cProfile, pstats, io as _io
    pr_ = cProfile.Profile()
    t0_ = time.time()
    try:
        return pr_.runcall(_composed_beat_run, *a, **kw)
    finally:
        try:
            out_ = _io.StringIO()
            st_ = pstats.Stats(pr_, stream=out_)
            out_.write(f"beat: {a[0] if a else kw.get('genre_name')}  total {time.time() - t0_:.1f} s\n\n== by total time inside ==\n")
            st_.sort_stats("tottime").print_stats(35)
            out_.write("\n== by cumulative time ==\n")
            st_.sort_stats("cumulative").print_stats(60)
            d_ = os.path.join(LOG_DIR, "profile")
            os.makedirs(d_, exist_ok=True)
            with open(os.path.join(d_, time.strftime("%Y%m%d_%H%M%S") + f"_{a[0] if a else 'beat'}.txt".replace("&", "n").replace(" ", "")),
                      "w", encoding="utf-8") as fh_:
                fh_.write(out_.getvalue())
        except Exception:
            pass


def _folder_trouble() -> str:
    """Why a finished beat couldn't be saved ("" = it can). Asked before the work starts: a write-protected folder or a full
    disk came out as a long ffmpeg command after the whole beat was made."""
    try:
        os.makedirs(BEATS_DIR, exist_ok=True)
        p_ = os.path.join(BEATS_DIR, f"_check_{os.getpid()}_{time.time_ns()}.tmp")
        open(p_, "wb").close()                                                # (not tempfile.mkstemp: on Windows it tries again for ever in such a folder)
        os.remove(p_)
    except OSError:
        return (f"ERROR: Nothing was made - the studio can't save in the beats folder ({BEATS_DIR}).\n"
                "What you can do: choose another folder in Settings - Beats folder, or allow this one in Windows Security - Controlled folder access.")
    try:
        free_ = min(shutil.disk_usage(d_).free for d_ in (BEATS_DIR, tempfile.gettempdir()))
    except OSError:
        return ""
    return "" if free_ >= 5e8 else (f"ERROR: Nothing was made - the disk is almost full ({free_ / 1e6:.0f} MB free).\n"
                                      "What you can do: free some space, then try again.")


def _song_match(sim: float, base) -> float:
    """0-10: how much a take sounds like the linked song. 5 = as close as a typical song of the genre."""
    bu_ = base if base is not None else 0.6
    return float(np.clip(5.0 + 5.0 * (sim - bu_) / max(0.05, 1.0 - bu_), 0.0, 10.0))


def _beat_done(made: str, goes_to: str, work: str) -> str:
    """A finished beat (and its kept stems) goes from the work folder into the beats folder. Returns the file."""
    final = _deliver(made, goes_to)
    kept = os.path.join(work, "kept_stems")
    if os.path.isdir(kept):
        try:
            shutil.copytree(kept, _stems_for(final), dirs_exist_ok=True)
            _STAGE["stems"] = _stems_for(final)
        except Exception as e:
            _STAGE.pop("stems", None)
            _warn(f"stems not saved ({str(e)[-60:]})")
    return final


def _composed_beat_run(genre_name: str, words: str, bpm_val, key_val: str, vb, dur: float, n_aud: int = COMPOSE_AUDITIONS,
                   ref_note: str = "", no_fx: bool = False, project: dict = None, follow: dict = None, like: bool = False,
                   after_play=None, song_ref: str = None) -> dict:
    """THE STUDIO COMPOSES AND PLAYS (no AI audio): the composer writes the beat, the real instruments play it, the
    signature kit + 808 variant drive it, then the studio's own mastering, check and critique finish it. ~1 minute."""
    import soundfile as _sf_
    t_start = time.time()
    pre_ = _STAGE.pop("pre_marks", None)   # the research before composing (song download, genre, measuring)
    sg_ = _STAGE.pop("song_genre", None)   # how the linked song's genre was found (the report keeps it)
    _STAGE.clear()
    if sg_:
        _STAGE["song_genre"] = sg_
    whole_ = False   # its MP3 is written, but not in the beats folder yet
    _STAGE["t_start"] = t_start
    _STAGE["t_marks"] = pre_ + [("composing starts", t_start)] if pre_ else [("start", t_start)]
    _FIXES_PRE.clear()
    _ADAPT.clear()
    _ADAPT.update(composed=True, no_fx=bool(no_fx))
    samples = os.path.join(STUDIO_DIR, "samples")
    lib = _slib()
    if lib is not None:
        lib.ensure_built()
    avail = _ins.available(samples, FFMPEG)
    _mine_words()
    g = _comp.genre_of(genre_name) or "trap"
    if project:                                                               # the per-beat Mixer: THIS beat, re-played
        g = project["S"].genre
        n_aud = 1
    _CUR_GENRE["name"] = g
    # 22 Dec (MooNxShaDoOW: "beat like a song should ignore the Mixer and try its best to match the requested song"):
    # a beat that follows a link is made with the genre's own defaults - his Mixer settings shape his own beats only
    pf_ = _comp.like_prefs() if like else _comp.user_prefs(g)
    # 22 Dec (speed): this beat may already have been composed and played while the previous one was mastered
    early_ = None if project else _PREFETCH.pop(_prefetch_key(g, words, bpm_val, key_val, vb, dur, like), None)
    if early_ is not None:
        try:
            early_ = early_.result()                                              # (waits if it's still playing)
        except Exception as e:
            early_ = None
            _warn(f"the early start of this beat failed - made it the normal way ({str(e)[-60:]})")
    if early_ is not None:
        var = early_["var"]
    else:
        var = dict(project["var"]) if project else (dict(lib.next_variant(g, pf_), genre=g) if lib is not None else {})
    _SLIB["variant"] = var
    try:                                                                  # 22 Dec: a hot graphics card cools first
        import speed as _spd
        waited_ = _spd.cool_down(45.0, stop=_stop_point)
    except Exception:
        waited_ = 0.0
    sp_ = _speed_plan()
    if float(dur or 0) > 300.5:                                               # a long beat fills twice the memory: one take at a time
        sp_ = dict(sp_, workers=1, prefetch=False)
        try:
            fits_ = dur if project else _spd.fits(float(dur))
        except Exception:
            fits_ = dur
        if fits_ < dur:
            _warn(f"made this beat about {int(fits_) // 60}:{int(fits_) % 60:02d} long - {int(dur) // 60}:{int(dur) % 60:02d} needs more free memory than this PC has right now "
                  f"(closing other programs helps)")
            dur = fits_
    _STAGE["speed"] = {k_: sp_.get(k_) for k_ in ("workers", "prefetch", "cores", "ram_free_gb", "cpu_busy", "gpu_temp", "profile", "why")}
    if waited_ >= 1.0:
        _STAGE["speed"]["cooled_s"] = round(waited_)
    if early_ is not None:
        _STAGE["speed"]["started_early"] = True
    work = tempfile.mkdtemp(prefix="composed_")
    try:
        cands = []
        hooks_pick = early_["hooks_pick"] if early_ is not None else random.choice((2, 3))   # 20 Dec: 2 or 3 hooks decided once -
        takes_ = []                                                           # every take shares it (the critic picks the better
        song_emb_ = None                                                      # take, never the hook count)
        if like and song_ref and _cr is not None and not project:
            # 22 Dec (MooNxShaDoOW: "a song like should be judged by how similar to the real deal it is"): the takes are
            # compared with the linked song's own instrumental (its vocals removed), and the closest one is kept
            try:
                song_emb_ = _cr.embed_audio(song_ref, FFMPEG)
            except Exception as e:
                _warn(f"the linked song couldn't be listened to for the comparison ({str(e)[-60:]})")
        song_base_ = None
        if song_emb_ is not None:
            n_aud = max(int(n_aud), 4)                                        # more takes to choose the closest from
            try:   # how close a typical song of this genre is to the linked song (his examples + the genre library)
                b_ = np.asarray(song_emb_, dtype=np.float64)
                b_ = b_ / (np.linalg.norm(b_) + 1e-9)
                an_ = [np.asarray(a_, dtype=np.float64) for a_ in (_example_anchors().get(g) or [])]
                an_ = [float(a_ @ b_ / (np.linalg.norm(a_) + 1e-9)) for a_ in an_ if a_.shape == b_.shape]
                song_base_ = float(np.median(an_)) if an_ else None
            except Exception:
                song_base_ = None
        lk0_ = (follow or {}).get("like") if like else None
        round1_ = random.sample(["sparse", "light", "medium", "full"], 4) if song_emb_ is not None and lk0_ is not None else []
        n_new_ = max(1, int(n_aud)) - (1 if early_ is not None else 0)
        drafts_ = [] if project or like or n_new_ < 1 else _team_draft(
            g, lambda sd_: _comp.compose(g, bpm_val, key_val, sd_, words, vb, float(dur), avail, follow=follow, hooks_pick=hooks_pick), n_new_)
        for i in range(max(1, int(n_aud))):
            _stop_point()
            fol_i = dict(follow, like=dict(lk0_, density=round1_[i % 4],                     # each take another fullness,
                                           **({"piano": "grand_piano"} if i % 2 and lk0_.get("solo") else {}))) if round1_ else follow   # half on the grand
            if project:
                S, seed_ = project["S"], project["S"].seed
            elif i == 0 and early_ is not None:
                S, seed_ = early_["S"], early_["seed"]
            elif drafts_:                                                     # the drafts the team agreed on
                S, seed_ = drafts_.pop(0)
            else:
                seed_ = random.randint(1, 2147483647)
                S = _comp.compose(g, bpm_val, key_val, seed_, words, vb, float(dur), avail, follow=fol_i, hooks_pick=hooks_pick,
                                  **({"prefs": _comp.like_prefs()} if like else {}))
            # MooNxShaDoOW 16 Dec: 'let the team pick which fits the work' - every audition plays a DIFFERENT kit + 808
            # from the genre's pool, and the critic keeps the combination that sounds best for THIS beat
            var_i = var if i == 0 or lib is None else dict(lib.next_variant(g, pf_), genre=g)
            takes_.append([S, seed_, var_i, early_["out"] if (i == 0 and early_ is not None) else (project or {}).get("out")])
        _stop_point()
        def _play_takes(new_):
            todo_ = [t_ for t_ in new_ if t_[3] is None]
            if len(todo_) > 1 and sp_.get("workers", 1) > 1:                      # 22 Dec (speed): takes played side by side
                from concurrent.futures import ThreadPoolExecutor
                with ThreadPoolExecutor(max_workers=min(len(todo_), int(sp_["workers"]))) as ex_:
                    for t_, o_ in zip(todo_, list(ex_.map(lambda t: _comp.render(t[0], samples, lib, t[2], FFMPEG), todo_))):
                        t_[3] = o_
            for i, t_ in enumerate(new_, start=len(cands)):
                S, seed_, var_i, out = t_
                t_[3] = None                                                      # (the audio is on disk below: free the memory)
                if out is None:
                    _stop_point()
                    out = _comp.render(S, samples, lib, var_i, FFMPEG)
                _stop_point()
                raw = os.path.join(work, f"take{i + 1}_mix.wav")
                _sf_.write(raw, out["mix"], 44100, subtype="FLOAT")
                stems = {}
                for k_, key_ in (("drums", "drums"), ("bass", "bass"), ("melody", "harmony_all")):
                    p_ = os.path.join(work, f"take{i + 1}_{k_}.wav")
                    _sf_.write(p_, out[k_], 44100, subtype="FLOAT")
                    stems[key_] = p_
                sc = None
                sim_ = None
                if song_emb_ is not None:
                    try:
                        e_ = np.asarray(_cr.embed_audio(raw, FFMPEG), dtype=np.float64)
                        b_ = np.asarray(song_emb_, dtype=np.float64)
                        sim_ = float(e_ @ b_ / ((np.linalg.norm(e_) * np.linalg.norm(b_)) + 1e-9))
                    except Exception as e:
                        _warn(f"a take couldn't be compared with the song ({str(e)[-60:]})")
                if sim_ is not None:
                    sc = sim_
                elif _cr is not None and n_aud > 1:
                    try:
                        sc = _cr.audition_score(raw, None, FFMPEG, detail=True, anchors=_example_anchors().get(g) or [],
                                                instruments=[v for v in out["used"].values()], avoid=[], composed=True)
                    except Exception as e:
                        _warn(f"critic skipped a composed take ({str(e)[-60:]})")
                cands.append({"score": (sc[0] if isinstance(sc, tuple) else sc), "S": S, "used": out["used"], "raw": raw, "stems": stems,
                              "seed": seed_, "var": var_i, "song_sim": sim_})

        t_play_ = time.time()
        _play_takes(takes_)
        if round1_:
            # 22 Dec (MooNxShaDoOW: "a song like should be judged by how similar to the real deal it is", yes to "retry if it
            # scores under 5"): the closest take is varied - same sounds with other drums, same drums with other sounds, a
            # neighbouring fullness - and the closest of all is kept. No new round after LIKE_MAX_S seconds.
            order_ = list(_comp.DENSITY)
            rounds_ = 1
            while rounds_ < 3:
                top_ = max((c_ for c_ in cands if c_.get("song_sim") is not None), key=lambda c_: c_["song_sim"], default=None)
                spent_ = time.time() - t_play_
                if top_ is None or _song_match(top_["song_sim"], song_base_) >= 5.0 or spent_ * (rounds_ + 0.8) / rounds_ > LIKE_MAX_S:
                    break
                _stop_point()
                d0_ = getattr(top_["S"], "density", None) or "light"
                near_ = [order_[k_] for k_ in (order_.index(d0_) - 1, order_.index(d0_) + 1) if 0 <= k_ < len(order_)]
                pins_ = {k_: v_ for k_, v_ in top_["S"].inst.items() if v_ and k_ in ("chords", "lead", "counter", "pad", "double", "arp", "bass")}
                next_ = []
                for how_ in ("drums", "sounds", "fullness"):
                    lk_ = dict(lk0_, density=random.choice(near_) if how_ == "fullness" else d0_)
                    if how_ != "sounds":
                        lk_["pins"] = pins_
                    seed_ = random.randint(1, 2147483647)
                    S_ = _comp.compose(g, bpm_val, key_val, seed_, words, vb, float(dur), avail, follow=dict(follow, like=lk_),
                                       hooks_pick=hooks_pick, prefs=_comp.like_prefs())
                    var_i = dict(lib.next_variant(g, pf_), genre=g) if how_ == "drums" and lib is not None else top_["var"]
                    next_.append([S_, seed_, var_i, None])
                _play_takes(next_)
                rounds_ += 1
            _STAGE["song_rounds"] = rounds_
        for c_ in cands:                                                      # 23 Dec: the ears decide; the team's paper marks break near-ties
            vd_ = (getattr(c_["S"], "team", None) or {}).get("verdict") or {}
            tm_v = vd_["paper"] - len(vd_.get("faults") or ()) if vd_.get("paper") is not None else vd_.get("total")   # (a failed g-funk check: a small minus here, the ears decide)
            if len(cands) > 1 and c_["score"] is not None and tm_v is not None and c_.get("song_sim") is None:
                c_["score"] = float(c_["score"]) + 0.05 * (float(tm_v) - 8.0)
        best = max(cands, key=lambda c: c["score"] if c["score"] is not None else -1e9)
        var = best.get("var") or var
        _SLIB["variant"] = var
        if len(cands) > 1:
            _STAGE["auditions"] = {"n": len(cands), "scores": [round(c["score"], 3) if c["score"] is not None else 0.0 for c in cands],
                                   "kept": cands.index(best) + 1}
        if best.get("song_sim") is not None:
            sims_ = [c_["song_sim"] for c_ in cands if c_.get("song_sim") is not None]
            base_ = song_base_
            sim_b = best["song_sim"]
            match_ = _song_match(sim_b, base_)
            _STAGE["song_match"] = {"score": round(match_, 1), "sim": round(sim_b, 3), "base": None if base_ is None else round(base_, 3),
                                    "takes": [round(x_, 3) for x_ in sims_], "kept": cands.index(best) + 1, "genre": g}
            ref_note = (f"sounds like the linked song: {match_:.1f}/10 (closeness {sim_b:.2f}"
                        + (f"; a typical {g} song: {base_:.2f}" if base_ is not None else "")
                        + f"; the closest of {len(sims_)} takes: " + ", ".join(f"{x_:.2f}" for x_ in sims_) + ")\n" + (ref_note or ""))
        _tmark("compose + play")
        _stop_point()
        S, raw = best["S"], best["raw"]
        try:
            if not project:
                _comp.remember(S)   # the next beat avoids this one's shape, layout, tempo, key and chords
                import idea_memory as IM_
                IM_.remember(S)     # and its ideas stay in the long memory
        except Exception:
            pass
        if after_play is not None:                                            # the next beat may start playing now
            try:
                after_play()
            except Exception as e:
                _warn(f"next beat's early start skipped ({str(e)[-60:]})")
        F_ = getattr(S, "feel", None) or {}                                   # his 'Sound & feel': the master's part of it
        _ADAPT["no_fx"] = bool(_ADAPT.get("no_fx")) or F_.get("dj") == "off"
        _ADAPT["dj"] = F_.get("dj")
        _ADAPT["hat_rolls"] = F_.get("hat_rolls")
        bpm_t = int(round(S.bpm))
        key_txt = f"{_comp.NAMES[S.tonic]} {'minor' if S.key.endswith('m') else 'major'}"
        h1, h2 = int(S.hook1), int(S.hook2)
        stl_n = _shown(S)
        part_ = {"uk drill": "UKDrill", "ny drill": "NYDrill", "pluggnb": "PluggnB", "90s g-funk": "NinetiesGFunk"}.get(stl_n) or _genre_file_part(stl_n or g) or "Beat"
        n_h_ = sum(1 for n_, _b, _n in S.sections if n_.startswith("hook"))
        final_name = (f"{part_}_{bpm_t}BPM_{_short_key(key_txt)}"
                      + (f"_Hook1@{h1}s_Hook2@{h2}s" if n_h_ >= 2 else (f"_Hook1@{h1}s" if n_h_ == 1 else "_NoHook")))
        if project:                                                           # an edit: the original's name + _mix
            final_name = re.sub(r"(_mix(_\d{6})?)+$", "", project["name"]) + "_mix"
        goes_to = _unique_path(os.path.join(BEATS_DIR, f"{final_name}.mp3"))
        final_name = os.path.splitext(os.path.basename(goes_to))[0]
        final_mp3 = os.path.join(work, f"{final_name}.mp3")                   # made and judged here; it goes into the beats folder when it is finished
        desc = _comp.describe(S, best["used"])
        if (S.replay or {}).get("era") and desc.startswith(S.genre + " at "):        # (a style that is the genre as it was: "90s g-funk")
            desc = f"{S.replay['era']} (a {S.genre} style)" + desc[len(S.genre):]
        meta_args = _beat_tags(stl_n or g, _short_key(key_txt), bpm_t, f"composed by the studio: {desc[:150]}")
        rp = _genre_profile(g) or None
        lkS_ = (((getattr(S, "replay", None) or {}).get("follow") or {}).get("like") or {})   # (a Mixer re-play keeps it too)
        if lkS_.get("tone"):   # 22 Dec: a beat like a song is mastered toward that song (inside release range), at the genre's loudness
            keep_note = _REF_CLAMP.get("note", "")
            rp = dict(rp or {}, **_release_safe(dict(lkS_["tone"])))
            _REF_CLAMP["note"] = keep_note
        own_ = getattr(S, "own_aim", None) if not lkS_ else None
        if own_:   # 24 Dec: this beat's own record of the genre, with its real top end (lo-fi records are dark: 0.5% highs, the floor was 2.8%)
            rp = dict(rp or {}, bass=min(RELEASE_RANGE["bass_max"], own_["bass"]), high=own_["high"], width=own_["width"], real_top=True)
        if lkS_.get("curve"):
            _STAGE["song_curve"] = list(lkS_["curve"])
        _TONE_REF.clear()
        if rp:
            _TONE_REF.update(rp, **{"for": raw})
        tone = None
        try:
            # his own volumes (the Mixer) are final: the automatic tone fix would pull them back toward the genre
            tone = None if getattr(S, "mix_used", None) else _tone_fix(raw, apply=False, ref=rp)   # per instrument (no mix EQ)
        except Exception:
            tone = None
        tag_note = ""
        if _rp is not None and not (getattr(S, "prefs", None) or {}).get("no_tag"):   # MooNxShaDoOW's producer tag ("shadow", dry): ends right as verse 1 drops in, the melody ducks under it
            try:
                tg_, tgn_ = _rp.load_tag(samples)
                if tg_ is not None:
                    v1_ = next((b0_ * S.bar_s for n_, b0_, _ in S.sections if n_ == "verse1"), None)
                    if v1_ and v1_ * 44100 > len(tg_) + 0.3 * 44100:
                        st_ = _rp.place_tag(best["stems"]["harmony_all"], tg_, v1_ - 0.03)
                        if st_ is not None:
                            tag_note = f"producer tag '{tgn_}' at {_mmss(st_)}, ending as the beat drops ({_mmss(v1_)})"
                            _STAGE["producer_tag"] = tag_note
            except Exception as e:
                _warn(f"producer tag skipped ({str(e)[-60:]})")
        _ADAPT["hook_secs"] = [(b0_ * S.bar_s, (b0_ + nb_) * S.bar_s) for n_, b0_, nb_ in S.sections if n_.startswith("hook")]
        _ADAPT["punchy_master"] = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 15   # older beats re-play with their own master
        _ADAPT["calm"] = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 16            # level sections, -14 LUFS, few touches
        _ADAPT["seed"] = S.seed
        _ADAPT["bass_aim"] = getattr(S, "bass_aim", None)                     # the low end the finished mix is brought back to (variety 32)
        _ADAPT["aligned"] = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 32   # the bands of the master arrive together
        _ADAPT["gentle"] = ((getattr(S, "replay", None) or {}).get("variety") or 1) >= 49   # softer compressors on the groups
        import drums_free as FREE_
        _ADAPT["free"] = S if FREE_.on(S) else None                           # version 67: every drum plays by itself, in the last mix too
        import backbeat as BACK_
        own53_ = "snare" in (getattr(S, "own_drums", None) or {})
        vol53_ = _comp.mix_gains(S).get("snare", 1.0) if BACK_.on(S) else 1.0
        _ADAPT["backbeat"] = (S, vol53_) if BACK_.on(S) and S.replay["variety"] >= 54 and not own53_ and vol53_ > 0 else None
        _ADAPT["no_knock"] = S if BACK_.no_knock(S) else None                    # version 59: no hit stands out like a hand on a box
        _ADAPT["tape"] = __import__("genre_ways").tape(S)                         # version 49, phonk: the whole mix on a worn tape
        _ADAPT["even_db"] = float(getattr(S, "even_db", 0.0) or 0.0)          # version 46: a quiet pop mix reaches the master at the usual level (twice.py)
        import twice as TWICE_
        _ADAPT["wide_aim"], _ADAPT["forward"] = TWICE_.wide_aim(S), TWICE_.FORWARD
        _ADAPT["wide_back"] = __import__("aims").wide_back(S)   # (pop and house too, after their instruments stepped forward)
        _ADAPT["low_both"] = __import__("aims").low_balance(S) if not (getattr(S, "feel", None) or {}).get("punch") else None   # version 58: kick and bass keep their balance
        _ADAPT["bass_body"] = __import__("aims").body(S) if S.inst.get("bass") != "808" or _comp.made_808(S, getattr(S, "own_drums", None)) else None   # version 58: a bass with only its deepest part gets its octave (a picked 808 stays as picked)
        _ADAPT["bass_top"] = _bass_top(S)                                     # version 43: the bass keeps its strings and its growl
        import tuning as TUNE_
        with TUNE_.as_of(TUNE_.of(getattr(S, "replay", None) or {})):
            _ADAPT["bass_room"] = float(TUNE_.get("mix.bass_room_db", (getattr(S, "design", None) or {}).get("style"), S.genre)) if TUNE_.now() >= 34 else 3.0   # (a pop beat on an 808 stayed at 76% bass, aim 56%)
        import left_out as LEFT_
        if LEFT_.master_aim(S) is not None:                                   # version 64: parts left out - the low end comes down as far as it takes, the kick's too
            _ADAPT["low_both"], _ADAPT["bass_body"] = None, None
        _ADAPT["few_left"] = LEFT_.master_aim(S) is not None
        _ADAPT["hats_stay"] = __import__("aims").heard(S)[1] < 0 and not (getattr(S, "feel", None) or {}).get("tone")   # version 72: modern g-funk's hats aren't brightened again
        _ADAPT["top_aim"] = __import__("aims").top_aim(S)                     # version 64: as bright as three quarters of its record
        _ADAPT["sub_hit"] = (getattr(S, "oneoff", None) or {}).get("sub")
        _ADAPT["genre"], _ADAPT["bpm"] = S.genre, float(S.bpm)   # the master's hook move depends on the genre (smooth ones glide)
        _PRE_STEMS[raw] = best["stems"]
        quick_ = _quick_steps((project or {}).get("quick"))                   # "darker", "more bass"... made earlier: put on the new master again
        if (project or {}).get("master_wav") or quick_:
            _ADAPT["master_wav"] = (project or {}).get("master_wav") or os.path.join(work, "master_src.wav")
        _stop_point()
        # his rule may leave one hook or none: no hook processing where there is no hook
        stem_and_master(raw, final_mp3, meta_args, hooks=(h1, h2) if n_h_ >= 1 else None, bpm=bpm_t, tone=tone)
        if quick_:
            _quick_on_master(final_mp3, _ADAPT["master_wav"], quick_, meta_args)
        whole_ = True
        _tmark("mastering")
        _stop_point()
        if (project or {}).get("master_wav"):                                 # Pro export: only the master was wanted
            return {"master_wav": project["master_wav"], "cut_db": float(_ADAPT.get("master_cut") or 0.0)}
        if KEEP_STEMS:                                                        # the user's setting (off by default)
            try:
                _export_beat_stems(best["stems"], final_mp3, os.path.join(work, "kept_stems"))
                _STAGE["stems"] = _stems_for(goes_to)
            except Exception as e:
                _warn(f"stems not saved ({str(e)[-60:]})")
        sd_ = os.path.join(work, "check_stems")   # the groove is measured on the real drum part, not the full mix
        os.makedirs(sd_, exist_ok=True)
        try:
            shutil.copyfile(best["stems"]["drums"], os.path.join(sd_, "drums.wav"))
        except Exception:
            sd_ = ""
        chk = _check(final_mp3, sd_)
        chk["composed"] = True                                                # the judges: its drums are written on a grid (a half-time switch isn't drift)
        chk["stands_out"] = getattr(S, "stands_out", None) or []               # an instrument out of line costs points (in_place.py)
        if _ADAPT.get("calm"):
            chk["level_lo"] = -15.5                                           # ... and -14 LUFS is the level we chose
        if getattr(S, "form_plan", None):                                     # the form that was meant: every judge reads it (club_form.py)
            _tc.follow_plan(chk, S.form_plan, final_mp3, FFMPEG)
        chk["variety"] = int((getattr(S, "replay", None) or {}).get("variety") or 1)
        if follow and follow.get("layout"):                                   # his choice: the song's own hook places
            chk["follow_hooks"] = True
        dna_ = [(o_, r_.replace("genre DNA - ", "")) for o_, r_ in getattr(S, "checks", []) if r_.startswith("genre DNA")]
        chk["dna"] = {"genre": g, "style": (getattr(S, "design", None) or {}).get("style") or "", "ok": sum(1 for o_, _ in dna_ if o_), "n": len(dna_),
                      "missing": [r_ for o_, r_ in dna_ if not o_], "passed": [r_ for o_, r_ in dna_ if o_]}
        if (getattr(S, "design", None) or {}).get("pop"):                     # plain pop from version 49 has six kinds, from slow piano songs to electro
            import rnbpop as RP_
            chk["dna"]["bpm"] = list(RP_.TEMPO)
        if _cr is not None:
            _cr._STATE["composed"] = True
            _cr._STATE["style"] = chk["dna"]["style"]
            _cr._STATE["modern"] = bool((getattr(S, "own_aim", None) or {}).get("modern"))   # version 72: held against the modern records it was made like
            _cr._STATE["quality_used"] = False
            _cr._STATE["level_lo"] = -15.5 if _ADAPT.get("calm") else _genre_level_lo(g)
            try:   # what the user set on purpose in the Mixer is judged as his choice, not a fault
                _cr._STATE["user_choices"] = _comp.user_choices(S)
                bpm_ask_ = (getattr(S, "replay", None) or {}).get("bpm")
                if bpm_ask_:                                                  # a tempo somebody asked for is no fault of the beat
                    _cr._STATE["user_choices"].setdefault("tempo", f"on purpose: {float(bpm_ask_):.0f} BPM was asked for")
                import left_out as left_
                _cr._STATE["left"] = left_.heard(S)
                if _ADAPT.get("calm"):   # his rule of 23 Dec: hooks fuller, not louder - a small step is right, not a fault
                    _cr._STATE["user_choices"] = dict({"flat_hooks": "on purpose: hooks stay level so a voice fits"}, **_cr._STATE["user_choices"])
                if g in ("lo-fi", "r&b"):                                     # 23 Dec: judged "flat" for not being exciting - these genres are calm
                    _cr._STATE["user_choices"].setdefault("energy", f"on purpose: {g} is calm")
                if any(m_ in ("sad", "ease", "love", "air", "bitter") for m_ in getattr(S, "mood_is", None) or ()):   # a soft mood that was asked for is no lack of bite
                    _cr._STATE["user_choices"].setdefault("energy", "on purpose: the mood that was asked for is a soft one")
                _cr._STATE["outside"] = [_pretty(x) for x in _comp.outside_instruments(S)]   # the drift note (19 Dec)
                _cr._STATE["outside_who"] = "the song's" if like else "your"   # a beat like a song: the song chose them
                import my_sounds as ms_                                       # + his own drums / 808 (20 Dec)
                nm_ = ms_.names(os.path.join(STUDIO_DIR, "samples"))
                _cr._STATE["outside"] += [f"{nm_.get(i_, i_)} ({ms_.PART_NAMES.get(p_, p_)})"
                                          for p_, i_ in (getattr(S, "own_drums", None) or {}).items()]
            except Exception as e:
                _cr._STATE["user_choices"] = {}
                _cr._STATE["outside"] = []
                _cr._STATE.pop("left", None)
                _warn(f"Mixer choices not passed to the judge ({str(e)[-60:]})")
        ev = _evaluate(final_mp3, chk, "beat", g, "")   # his Mixer choices stay with the judges until the team has listened
        _stop_point()
        # MooNxShaDoOW 17 Dec: Head of Quality matched his ears best (+0.95) but composed beats never got one - now they do
        for k_ in ("take_body_cl", "beat_body_cl", "control_body_cl", "aes_take", "aes_beat_path"):
            _STAGE.pop(k_, None)   # those belong to AI takes (a stale value would fake a clarity loss)
        try:
            core_ = [d["name"] for d in (_genre_instruments(g) or [])][:6]
            off_ = __import__("left_out").muted(S)                             # (a part that was left out isn't missing)
            in_ = {p_: i_ for p_, i_ in (getattr(S, "inst", None) or {}).items() if i_ and p_ not in off_}
            core_ = _in_lineup(core_, list(in_.values()), "bass" not in off_)[:4]                 # only what this beat plays
            sp_ = _specialists(final_mp3, "beat", ev, core=core_, genre=g, plays=_plays(S, core_), strong=_strengths(S, core_),
                              lineup=[i_ for p_, i_ in in_.items() if S.notes.get(p_)])
        except Exception as e:
            sp_ = {}
            _warn(f"specialists skipped ({str(e)[-60:]})")
        finally:
            if _cr is not None:
                _cr._STATE.pop("user_choices", None)
                _cr._STATE.pop("level_lo", None)
                _cr._STATE.pop("left", None)
        _tmark("team listen")
        _stop_point()                                                         # the last one: from here on the beat is finished and stays
        if project is None:
            for q_ in getattr(S, "not_done", None) or []:
                _warn(q_)
        final_mp3, whole_ = _beat_done(final_mp3, goes_to, work), False
        final_name = os.path.splitext(os.path.basename(final_mp3))[0]
        _save_project(final_name, S, var, sp_.get("grade"), quick=quick_, came_from=(project or {}).get("name") or "")   # at once (and complete at the end): closed during the report, the Mixer could never open it
        req = {"genre": g, "prompt_tags": words, "bpm": bpm_t, "key": key_txt, "engine": "studio composer", "seed": best["seed"],
               "reference_note": ref_note or None,                       # 22 Dec: which song a 'like' beat followed
               "producer_checks": [("OK  " if ok_ else "FIX ") + r_ for ok_, r_ in getattr(S, "checks", [])],
               "producer_drum_moments": list(getattr(S, "moves", [])),
               "sections": [(n_, round(b0_ * S.bar_s, 1), round(nb_ * S.bar_s, 1)) for n_, b0_, nb_ in S.sections]}
        try:
            _write_report(final_mp3, "beat", req, chk, ev, True, "composed")
        except Exception as e:
            _warn(f"report skipped ({str(e)[-60:]})")
        hs_ = [(b0_ * S.bar_s, (b0_ + nb_) * S.bar_s) for n_, b0_, nb_ in S.sections if n_.startswith("hook")]
        secs = hs_ if len(hs_) >= 2 or n_h_ < 2 else _hook_sections(h1, h2, bpm_t, float(chk.get("duration") or dur))[0]
        ck_ = getattr(S, "checks", [])
        tm_ = _STAGE.get("t_marks") or []
        took = time.time() - t_start
        fx_ = _STAGE.get("dj_fx")
        lines = [f"file: {final_mp3}", f"length: {_mmss(chk.get('duration') or dur)}"] \
            + ([f"hook 1: {_mmss(h1)} (start singing the hook here)"] if n_h_ >= 1 else ["hooks: none" + (" (your song rule)" if (getattr(S, "rules", None) or {}).get("hooks") == 0 else "")]) \
            + ([f"hook 2: {_mmss(h2)}"] if n_h_ >= 2 else []) \
            + [f"hook {i_ + 3}: {_mmss(a_)}" for i_, (a_, _b) in enumerate(hs_[2:4])] \
            + ([f"hook_sections: " + " and ".join(f"{_mmss(a_)}-{_mmss(b_)}" for a_, b_ in secs[:4])] if secs else []) + [
                 f"composed: {desc}",
                 f"genre DNA: {chk['dna']['ok']}/{chk['dna']['n']} {stl_n or g} traits" + (" - missing: " + "; ".join(chk['dna']['missing']) if chk['dna']['missing'] else " (" + "; ".join(chk['dna']['passed'][:3]) + ")"),
                 f"producer checks: {sum(1 for o_, _ in ck_ if o_)}/{len(ck_)} passed"
                 + ("" if all(o_ for o_, _ in ck_) else " - to fix: " + "; ".join(r_ for o_, r_ in ck_ if not o_)),
                 f"signature variant: {var.get('label', '-').replace('(variants rotate each beat)', '')}"
                 + (f"(picked by the team: best of {len(cands)} kit + 808 combinations)" if len(cands) > 1 else ""),
                 f"made in {int(took // 60)}:{int(took % 60):02d} (" + ", ".join(f"{tm_[i + 1][0]} {tm_[i + 1][1] - tm_[i][1]:.0f}s" for i in range(len(tm_) - 1)) + ")"]
        if sp_.get("grade") is not None:
            lines.insert(1, f"Head of Quality: {sp_['grade']:g}/10" + (f" - biggest fix: {sp_['fix']}" if sp_.get("fix") else " - nothing important left to fix"))
        import why
        lines[2:2] = why.lines(S, project)                    # the choices of this beat, in a sentence or two
        if ref_note:
            lines.append(ref_note)
        if tag_note:
            lines.append(tag_note)
        if fx_:
            lines.append("DJ touches: " + ", ".join(fx_))
        if _mix_line():
            lines.append(_mix_line())
        if getattr(S, "rules", None):
            lines.append("your song rules: " + ", ".join(f"{k_} {v_}" for k_, v_ in S.rules.items()))
        if getattr(S, "mix_used", None):
            lines.append("your mixer: " + ", ".join(f"{k_} {v_ if v_ == 'muted' else ('%+g dB' % v_)}" for k_, v_ in S.mix_used.items()))
        if project and project.get("note"):
            lines.append(project["note"])
        if quick_:
            lines.append("quick changes kept: " + "; ".join(", ".join(_quick_words(x_["do"])) for x_ in quick_))
        if getattr(S, "aim_note", ""):
            lines.append(S.aim_note)   # the mix balance moved toward the genre's reference songs
        if getattr(S, "held_back", None) or getattr(S, "stands_out", None) is not None or getattr(S, "place_error", ""):
            import in_place as _ip
            lines.append(_ip.say(S))
        if getattr(S, "dense", None):
            import density as _dn
            lines.append(_dn.say(S))
        if hasattr(_comp, "producer_note") and _comp.producer_note(S):
            lines.append(_comp.producer_note(S))   # how the producer balanced the parts (variety 5)
        if _STAGE.get("auditions"):
            au = _STAGE["auditions"]
            lines.append(f"auditioned {au['n']} compositions, kept #{au['kept']} (critic {', '.join(str(x) for x in au['scores'])})")
        lines.append(_tc.short_line(chk))
        try:   # the full session (team meeting, genre DNA, producer checks, critique) -> TXT + Word; the chat gets links
            import genre_dna as _gd_
            sd = os.path.join(LOG_DIR, "sessions")
            os.makedirs(sd, exist_ok=True)
            rp_file = os.path.join(sd, os.path.splitext(os.path.basename(final_mp3))[0] + ".txt")
            body = ["=== STUDIO SESSION REPORT (New beat - composed by the studio, real instruments) ==="] + lines
            # 21 Dec (MooNxShaDoOW: "where is the researcher"): team member #1 gets his own part in every report -
            # how he read the request, what he looked up, what he found about a linked song, where the genre DNA comes from
            rs_ = []
            for n_ in list(_RESEARCH.get("notes") or []):
                rs_.append("read / looked up: " + str(n_))
            for n_ in list((_RESEARCH.get("song") or {}).get("notes") or [])[:6]:
                if ("read / looked up: " + str(n_)) not in rs_:
                    rs_.append("the linked song: " + str(n_))
            if ref_note:
                rs_ += ["the link, measured: " + x_.strip() for x_ in str(ref_note).splitlines() if x_.strip()]
            if not rs_:
                rs_.append("no link and no unknown words this time - nothing new to look up; the beat stands on the stored "
                           f"{g} research below")
            src_dna_ = list((S.dna if stl_n else _gd_.dna(g)).get("sources") or [])
            rs_.append(f"the {g} genre DNA comes from web research" + (f" ({len(src_dna_)} sources: " + ", ".join(src_dna_) + ")" if src_dna_ else ""))
            body += ["", "THE RESEARCHER (team member #1 - what was read, looked up and found)"] + ["  " + x_ for x_ in rs_]
            # 21 Dec (MooNxShaDoOW: "make sure reports include what happened in team session and everything after"):
            # the whole session in order - request, plan, composing + auditions, mastering, the team's listen, problems, time
            body += ["", "WHAT HAPPENED (the session, step by step)"] + ["  " + x_ for x_ in _session_story(
                g, S, best, cands, var, tone, tag_note, fx_, chk, ev, sp_, tm_, ref_note, follow, project, rs_)]
            body += ["", "THE GENRE DNA (the team's reference - genre_dna.py)", _gd_.guide_text(g, S.dna if stl_n else None),
                     "  sources: " + ", ".join((S.dna if stl_n else _gd_.dna(g)).get("sources") or [])]
            body += ["", "THE PRODUCER'S KNOWLEDGE (composer.PRODUCER_KNOWLEDGE - every beat is built and checked against it)",
                     __import__("club_form").knows(S) or __import__("genre_ways").knows(S) or _comp.PRODUCER_KNOWLEDGE]
            body += ["", "PRODUCER CHECKS (structure + genre DNA)"] + [("  OK   " if o_ else "  FIX  ") + r_ for o_, r_ in ck_]
            body += ["", "SECTIONS"] + [f"  {n_:8s} {_mmss(b0_ * S.bar_s)}  ({nb_ * S.bar_s:.0f}s)" for n_, b0_, nb_ in S.sections]
            if sp_.get("lines"):
                body += ["", "SPECIALISTS - Instrument Specialist, Reference Matcher, Head of Quality"] + ["  " + l_ for l_ in sp_["lines"]]
            with open(rp_file, "w", encoding="utf-8") as fh:
                fh.write("\n".join(body) + "\n\n" + (_cr.format_critique(ev) if _cr is not None else _critique_line(ev)) + "\n")
            uri = "file:///" + _uparse.quote(rp_file.replace("\\", "/"), safe=":/")
            lines.append(f"Full team report: [{os.path.basename(rp_file)}]({uri})")
            wl_ = _word_copy(rp_file)
            if wl_:
                lines.append(wl_)
        except Exception as e:
            _warn(f"session report skipped ({str(e)[-60:]})")
        _save_project(final_name, S, var, sp_.get("grade"), quick=quick_, came_from=(project or {}).get("name") or "")
        return {"file": final_mp3, "chk": chk, "ev": ev, "text": "\n".join(lines), "bpm": bpm_t, "key": key_txt}
    except _Cancelled:                                                        # stopped: an unfinished beat isn't kept (it goes with the work folder)
        raise
    except Exception:
        if whole_ and not (project or {}).get("master_wav"):                  # the beat itself is done, only the listening afterwards failed: it isn't lost
            try:
                _beat_done(final_mp3, goes_to, work)
            except Exception as e:
                _warn(f"the beat couldn't be saved ({str(e)[-60:]})")
        raise
    finally:
        for p_ in list(_PRE_STEMS):
            if p_.startswith(work):
                _PRE_STEMS.pop(p_, None)
        shutil.rmtree(work, ignore_errors=True)
        _ADAPT.clear()


def generate_Instrumental_Track(
    genre: str = "",
    prompt_tags: str | list = "",
    bpm: float | int | str | None = None,
    musical_key: str = "",
    duration_sec: int | float | str = "",   # "" = his Mixer song length (or 3:30) - 20 Dec pm: a 210 default overrode the Mixer
    seed: int | str | None = -1,
    reference_audio_path: str = "",
    melody_strength: float | int | str = 0.0,
    inspiration_source: str = "",
    takes: int | str = 1,
    style: str | list = "",
    instruments: str | list = "",
    reference: str = "",
    take_genres: str | list = "",
    verse_bars: int | str = "",
    quality: str = "",
    auditions: int | str = "",
    dj_fx: bool | str = True,
    genre_guide: bool | str = True,
) -> str:
    """MODE 1 / MODE 2A. Generate ONE pure instrumental (no vocals). Saves the FINAL file itself as
    <Genre>_<BPM>BPM_<Key>_Hook1@Xs_Hook2@Ys.mp3 in Desktop/beats - no renaming needed.
    genre: short genre name for the file, e.g. 'GFunk', 'ArabicTrap' - ONLY if the user named a genre. If the user gave only a link/song ("make a beat like <link>"), leave genre and prompt_tags EMPTY: the tool identifies the song's genre itself. prompt_tags: ONLY instruments/style words the user actually said (no artist names). If the user named a genre, do NOT add "my style" genres (trap, slavic, arabic, rock...) - only add them when the user says "my style" or leaves the style open.
    reference_audio_path: a local file, OR the user's YouTube link / '<Artist> - <Song>' directly - the tool downloads and analyzes it itself
    (no need to call fetch_and_analyze_song first). Leave bpm and musical_key empty to take them from the reference.
    melody_strength: 0 = from scratch; 0.72 (with a link) = Follow it closely: the beat plays the song's chord loop and
    follows its layout - its melody is never copied. "follow it closely" / "lock it" / "same chords" = 0.72.
    verse_bars: how many lines (bars) the user wants to write before each hook. "short verses" / "8 bar verses" /
    "hook early" = 8; "hook first" / "start with the hook" = 0; "16 bar verses" = 16. Empty = standard (16 hip-hop, 8 other genres).
    take_genres: when the user wants several beats in DIFFERENT genres ("3 beats: one rock, one trap, one jazz"),
    ONE call with take_genres = ["Rock", "Trap", "Jazz"] - each take gets its own genre (takes = number of genres).
    takes: 1 unless the user's CURRENT message asks for versions; 1-3 versions with different seeds in one call (each saved as its own file), so the user can keep the best.
    quality: "best" ONLY when the user asks for best / high / max quality, "HQ" or "take your time" - the team plays 3 of its
    drafts and keeps the one it likes best. Empty = the usual number (Settings).
    auditions: how many drafts are played (1-4; "quick" = 1). dj_fx: false = no riser / impact / filter sweeps ("no effects").
    seed, inspiration_source, genre_guide: still accepted, without effect."""
    _CUR_JOB.id = getattr(_CUR_JOB, "id", 0) or _JOB["id"]
    _WARNINGS.clear()
    gone_ = _composer_missing()
    if gone_:
        return _finish(gone_)
    best_q_ = bool(re.search(r"(?i)best|high|max|hq|slow|full|quality", str(quality or "")))   # 23 Dec: "Best quality" = the team plays 3 of its drafts, the ears pick
    _prune_cache()
    prompt_tags = _first_filled(prompt_tags, instruments, style) or genre
    reference_audio_path = _first_filled(reference_audio_path, reference)
    try:
        bad_ = _folder_trouble()
        if bad_:
            return _finish(bad_)
        tags_str = prompt_tags if isinstance(prompt_tags, str) else " ".join(map(str, prompt_tags))
        # ---- THE STUDIO COMPOSES every beat: real instruments, no AI audio.
        comp_g = _comp.genre_of(f"{genre} {tags_str} {style if isinstance(style, str) else ''}")
        lock_ = bool(str(melody_strength).strip()) and float(melody_strength or 0) >= 0.58
        want_ai = bool(re.search(r"(?i)\bai\b|ai version|old engine|ace[- ]?step", f"{quality} {tags_str}"))
        # several genres in one request ('3 beats: drill, phonk, r&b'): one beat for each
        tg_comp = [g_c for g_c in [_comp.genre_of(str(g_)) for g_ in (take_genres or [])] if g_c]
        multi_c = len(tg_comp) >= 2
        # 19 Dec: 'follow it closely' with a link = the song's chord loop + layout (never its melody) - no AI engine needed
        retired_note = ("the old AI engine is retired - a link only gives the tempo and key, the melody is never copied"
                        if (want_ai or (lock_ and not reference_audio_path)) else "")
        if retired_note:
            _warn(retired_note)
        if not comp_g and not multi_c and len(tg_comp) == 1:
            comp_g = tg_comp[0]
        ref_src_, ref_title_ = "", ""
        if reference_audio_path:   # the linked song is downloaded ONCE for the genre + the measuring
            _STAGE["pre_marks"] = [("start", time.time())]
            try:
                ref_src_ = resolve_audio(reference_audio_path)
                ref_title_ = os.path.basename(ref_src_)                       # (the file that is used, not the words it was found by)
                if not ref_src_:
                    ref_src_, ref_title_ = _download_yt_audio(_pick_query(reference_audio_path))
                _STAGE["pre_marks"].append(("song download", time.time()))
            except Exception as e:
                # 21 Dec (MooNxShaDoOW: "a beat like <link>, follow it closely" came out as a plain g-funk beat - YouTube's bot
                # check blocked the download and the only warning never reached the app's card). The link IS the request:
                # without the song there's nothing to follow - the team never falls back to a generic genre beat. It asks
                # for the song another way (Spotify / Apple Music / Deezer / SoundCloud link, or an MP3).
                _WARNINGS.clear()
                why_ = str(e).strip()
                if isinstance(e, _song_file.SongError):
                    return _finish("ERROR: Nothing was made. " + why_)
                ask_ = "" if YT_BLOCKED_ASK in why_ or "MP3 file" in why_ else "\nWhat you can do: " + YT_BLOCKED_ASK
                return _finish("ERROR: Nothing was made - the song you linked couldn't be downloaded, and the beat has to follow it "
                               "(the team doesn't make a generic genre beat instead).\n"
                               f"Why: {why_[:400]}{ask_}")
        if not comp_g and not multi_c and reference_audio_path:
            try:   # no genre named: the linked song's own genre, if the studio plays it
                det_, _ln = _genre_from_song(ref_src_ or reference_audio_path, ref_title_ if ref_src_ else "", club=True)
                if _STAGE.get("pre_marks"):
                    _STAGE["pre_marks"].append(("song's genre", time.time()))
                comp_g = _comp.genre_of(str(det_))
                own_ = "" if comp_g and det_ != "dance pop" else _style_in(f"make a {det_} beat")[0]   # house and the like are styles here: such a song came out as hip hop
                if isinstance(own_, str) and own_:
                    comp_g = __import__("styles").STYLES[own_]["parent"]
                    _comp.WISHES = dict(_comp.WISHES or {}, style=own_)
                _STAGE["song_genre"] = {"genre": comp_g, "how": str(_ln).strip()}
                if comp_g and re.search(r"AI listened|closest library genre", str(_ln)):                  # 22 Dec fail-safe: a guess by ear says so
                    _warn(f"The song's genre couldn't be confirmed online (MusicBrainz, Apple Music and Deezer had no answer) - "
                          f"it was picked by ear: {comp_g}. Wrong? Ask again with the genre in it, e.g. 'a trap beat like <link>'.")
            except Exception as e:
                _warn(f"genre of the song not found ({str(e)[-60:]})")
        if not comp_g and not multi_c:
            comp_g = "hip hop"
            if reference_audio_path:
                _warn("The song's genre couldn't be found - made it as hip hop. Ask again with the genre in it to change it.")
        bpm_c = float(bpm) if bpm not in (None, "") else None
        key_c = str(musical_key or "").strip()
        ref_note = ""
        follow_ = None
        song_len_ = None
        song_src_ = None
        if reference_audio_path:   # a reference only MEASURES: tempo + key (never its notes) - copyright-safe
            try:
                if ref_src_:
                    src_, title_ = ref_src_, ref_title_
                else:
                    q_ = _pick_query(reference_audio_path)
                    src_ = resolve_audio(reference_audio_path)
                    src_, title_ = (src_, os.path.basename(src_)) if src_ else _download_yt_audio(q_)
                song_src_ = src_
                with GPU_LOCK:
                    a_ = _build_clean_ref_and_analyze(src_)
                if _STAGE.get("pre_marks"):
                    _STAGE["pre_marks"].append(("song measured", time.time()))
                bpm_c = bpm_c or float(a_["bpm"])
                key_c = key_c or str(a_["musical_key"])
                try:                                                     # its length too: the beat runs as long as the song
                    song_len_ = float(sf.info(src_).duration)
                except Exception:
                    song_len_ = None
                ref_note = f"reference: tempo {a_['bpm']} and key {a_['musical_key']} measured from '{title_}' - its notes are never used"
                if lock_ and _rc is not None:   # Follow it closely: its chord loop + where its parts fall (never the melody)
                    try:
                        with GPU_LOCK:
                            follow_ = _rc.song_blueprint(_cached_split(src_), float(a_["bpm"]), str(a_["musical_key"]))
                        got_ = [w_ for k_, w_ in (("prog", "its chord progression"), ("layout", "its song layout (where the verses and hooks fall)")) if follow_.get(k_)]
                        ref_note += ("\nfollowing the song closely: " + " and ".join(got_) + " - the melody is the studio's own, never copied"
                                     if got_ else "\nfollow it closely: the song's chords and layout weren't clear enough to follow - made it in its tempo and key")
                        if _STAGE.get("pre_marks"):
                            _STAGE["pre_marks"].append(("song's chords + layout", time.time()))
                    except Exception as e:
                        follow_ = None
                        _warn(f"the song's chords and layout couldn't be read ({str(e)[-60:]}) - made it in its tempo and key")
            except Exception as e:
                return _finish("ERROR: Nothing was made - the song you linked couldn't be measured, and the beat has to follow it "
                               "(the team doesn't make a generic genre beat instead).\n"
                               f"Why: {str(e).strip()[-200:]}\nWhat you can do: try again, or " + YT_BLOCKED_ASK[0].lower() + YT_BLOCKED_ASK[1:])
        try:
            vb_c = int(float(verse_bars)) if str(verse_bars).strip() else None
        except ValueError:
            vb_c = None
        a_txt = str(auditions or "").strip().lower()
        n_c = 1 if re.search(r"quick|fast|none|no\b|off", a_txt) else (max(1, min(4, int(float(a_txt)))) if re.match(r"^\d", a_txt) else 3 if best_q_ else COMPOSE_AUDITIONS)
        no_fx_ = bool(re.search(r"^(false|0|no|off|none)$|\bno\b|without|plain|clean", str(dj_fx).strip().lower()))
        words_ = f"{tags_str} {' '.join(map(str, instruments)) if isinstance(instruments, list) else instruments}"
        song_ref_ = None
        solo_ = False
        if song_src_:   # the linked song without its vocals: what the beat is compared with
            try:
                song_ref_ = _song_instrumental(song_src_)
            except Exception as e:
                _warn(f"the song's instrumental couldn't be made for the comparison ({str(e)[-60:]})")
        if song_src_ and not _comp.asked_instruments(words_):   # his named instruments win
            try:   # a beat like a song: the song's own kinds of instruments (read about + heard), on the studio's sounds
                s_ins_, s_how_ = _song_instruments(song_src_, genre=comp_g or "")
                if s_ins_:
                    solo_ = True
                    words_ += " " + " ".join(s_ins_)
                    ref_note += f"\nthe song's instruments, played on the studio's own sounds: {s_how_}"
            except Exception as e:
                _warn(f"the song's instruments couldn't be found ({str(e)[-60:]}) - the genre's usual ones were used")
        if song_src_:   # 22 Dec (MooNxShaDoOW: "vocal chops dont help in making it similar it sounds slop"): no genre add-ons
            said_ = words_.lower()                                        # (kept when he names them or the song is known for them)
            rd_ = " ".join((_RESEARCH.get("song") or {}).get("instruments") or []).lower()
            ex_ = [k_ for k_, rx_ in (("chops", r"vocal chop|chopped vocal"), ("scratch", r"scratch|turntabl"), ("cowbell", r"cowbell"))
                   if re.search(rx_, said_ + " " + (rd_ if k_ != "chops" else ""))]
            like_d = {"solo": solo_, "extras": ex_}
            if song_ref_:   # the mix and the master aim at the song's own instrumental, not the genre in general
                try:
                    pr_ = _tc.mix_profile(song_ref_, FFMPEG)
                    like_d["aim"] = {"bass": round(min(0.72, float(pr_["bass"])), 4), "width": round(float(pr_["width"]), 4),
                                     "punch_db": round(float(pr_["punch_db"]), 2)}
                    like_d["tone"] = {k_: round(float(pr_[k_]), 4) for k_ in ("bass", "high", "width", "punch_db")}
                    cv_ = _tc.spectral_curve(song_ref_, FFMPEG)
                    if cv_:
                        like_d["curve"] = [float(v_) for v_ in cv_]
                except Exception as e:
                    _warn(f"the song's own mix balance couldn't be measured ({str(e)[-60:]}) - the genre's was used")
            try:   # how the song's instrument is PLAYED: how often, how short, how high, how bright (never its notes)
                lo_, hi_ = (_comp.GENRES.get(comp_g) or {}).get("chord_reg") or (50, 70)
                ply_ = _rc.playing_style(_cached_split(song_src_)["harmony_all"], float(a_["bpm"]), (lo_ + hi_) / 2) if _rc is not None else {}
                if ply_:
                    like_d["play"] = ply_
                    ref_note += ("\nplayed the way the song plays it: " + {"pulse": "steady repeated chords", "stabs": "chord stabs",
                                 "held": "held chords"}[ply_["style"]] + f" ({ply_['per_bar']:g} hits a bar, "
                                 + ("short" if ply_.get("short", 1.0) < 0.7 else "ringing")
                                 + (f", around note {_comp.NAMES[ply_['mid'] % 12]}{ply_['mid'] // 12 - 1}" if ply_.get("mid") else "")
                                 + f", {'bright' if ply_.get('bright') else 'warm'}: fall {ply_.get('drop_db', 0):g} dB, top {ply_['bright_db']:g} dB)")
            except Exception as e:
                _warn(f"how the song's instrument is played couldn't be measured ({str(e)[-60:]})")
            follow_ = dict(follow_ or {}, like=like_d)
            ref_note += ("\nleft out, so it stays close to the song: the genre's own add-ons (vocal chops, DJ scratches, extra "
                         "percussion) and voice-like leads (talk box, choir)" + (f" - kept: {', '.join(ex_)}" if ex_ else ""))
        outs = []
        plan_g = tg_comp[:3] if multi_c else [comp_g] * max(1, min(3, int(float(takes)) if str(takes).strip() else 1))
        _PREFETCH.clear()
        for gi_, g_t in enumerate(plan_g):
            _stop_point()
            stl_ = _comp.WISHES.get("styles") if _comp.WISHES else None    # a list of styles: one per beat
            if stl_:
                _comp.WISHES["style"] = stl_[gi_] if gi_ < len(stl_) else ""
            with GPU_LOCK:
                like_ = bool(reference_audio_path)                       # a beat like a song: the song decides, not the Mixer
                len_r_ = (song_len_ if like_ and song_len_ else None) or (None if like_ else (_comp.user_prefs(g_t).get("rules") or {}).get("length"))   # his song length (the Mixer)
                res_ = _composed_beat(g_t, words_, bpm_c, key_c, vb_c, max(120.0, min(300.0 if like_ else 600.0, float(duration_sec) if str(duration_sec).strip() else float(len_r_ or MAX_DUR))),   # (the Mixer goes to 10:00; past 5:00 without hooks)
                                      n_c, ref_note + ("\nyour Mixer settings were left out: this beat follows the song" if like_ else ""),
                                      no_fx_, follow=follow_, like=like_, song_ref=song_ref_ if like_ else None,
                                      after_play=(None if gi_ + 1 >= len(plan_g) or stl_
                                                  else (lambda g_n=plan_g[gi_ + 1], l_=like_: _speed_plan_cached().get("prefetch") and _prefetch_beat(
                                                      g_n, words_, bpm_c, key_c, vb_c,
                                                      max(120.0, min(300.0 if l_ else 600.0, float(duration_sec) if str(duration_sec).strip()
                                                          else float((song_len_ if l_ and song_len_ else None) or (None if l_ else (_comp.user_prefs(g_n).get("rules") or {}).get("length")) or MAX_DUR))),
                                                      follow_, l_))))
            ev_ = res_["ev"]
            outs.append((f"genre: {g_t}\n" if multi_c else "") + res_["text"] + f"\nverdict: {ev_['verdict']} {ev_.get('score10', '?')}/10\n" + _critique_line(ev_))
        head_ = (f"SUCCESS\nengine: the studio's composer + real instruments (no AI audio)\n"
                 + (f"one beat per genre: {', '.join(plan_g)}\n" if multi_c else f"bpm: {res_['bpm']}\nmusical_key: {res_['key']}\n"))
        return _finish(head_ + "\n".join(outs if len(outs) == 1 else [f"--- take {i + 1} ---\n{o}" for i, o in enumerate(outs)]))
    except _Cancelled:
        return "STOPPED: the beat was stopped (temp files cleaned up)."
    except Exception as e:
        return _finish("ERROR: " + __import__("plain_errors").say(e))
    finally:
        _ADAPT.clear()   # never leaks into the next request


# ================================================================ THE MIXER (18 Dec, MooNxShaDoOW: "advanced customisation for
# experts" - every beat can be re-played with other volumes, other instruments or a new melody for one part; every genre
# keeps the user's own instruments, volumes and song rules in logs/mixer.json; ours stay the default)
PROJECTS_DIR = os.path.join(LOG_DIR, "projects")
PREVIEW_DIR = os.path.join(LOG_DIR, "previews")
_NOT_MELODIC = set(getattr(_comp, "BASS_SOUNDS", ())) | {"reese", "moog_bass", "cowbell808"}


def _save_project(name: str, S, var: dict, grade=None, quick=None, came_from: str = "") -> None:
    """Everything that re-plays this beat (its notes, sounds, form, kit + 808) - the per-beat Mixer opens it.
    quick: the quick changes on its master (_quick_steps). came_from: the beat it is a version of."""
    try:
        import pickle
        os.makedirs(PROJECTS_DIR, exist_ok=True)
        tmp = os.path.join(PROJECTS_DIR, name + ".pkl.tmp")
        with open(tmp, "wb") as fh:
            pickle.dump({"v": 1, "S": S, "var": dict(var or {}), "grade": grade, "t": time.time(),
                         **({"quick": quick} if quick else {}), **({"from": came_from} if came_from else {})}, fh)
        os.replace(tmp, os.path.join(PROJECTS_DIR, name + ".pkl"))
    except Exception as e:
        _warn(f"the Mixer can't edit this beat later ({str(e)[-60:]})")


QUICK_NAMES = {"dark": "Darker", "bright": "Brighter", "bass_up": "More bass", "bass_down": "Less bass", "pocket": "Emptier verses", "hooks": "Bigger hooks",
               "punch": "Punchier drums", "louder": "Louder", "quieter": "Quieter", "wide": "Wider"}


def _quick_words(do: dict) -> list:
    return [QUICK_NAMES[k_].lower() + (" (a little)" if v_ < 1 else " (a lot)" if v_ > 1 else "") for k_, v_ in do.items()]


def _quick_on_master(mp3: str, master_wav: str, steps: list, meta_args: list) -> None:
    """The quick changes of the beat this one comes from, on its new master: the MP3 and the master WAV. _ADAPT["master_cut"] = how much
    the finished MP3 had to be turned down."""
    from_wav = os.path.isfile(master_wav)
    new_ = master_wav + ".quick.wav"
    _quick_apply(master_wav if from_wav else mp3, new_, steps, float(_ADAPT.get("master_cut") or 0.0) if from_wav else 0.0)
    os.replace(new_, master_wav)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", master_wav, "-map", "0:a", *meta_args, *MP3_ARGS, mp3], check=True, capture_output=True)
    _ADAPT["master_cut"] = _safe_level(mp3).get("cut_db") or 0.0


def _fit_parts(out: dict, room: float) -> None:
    """Room for the loudest stem: one stem can be louder than the mix (two parts can cancel each other). All by the same amount, so the stems still add up to the mix."""
    parts = out.get("parts") or {}
    top = max(float(np.abs(x_).max()) if len(x_) else 0.0 for x_ in [out["mix"], *parts.values()]) * room
    if top > 0.999:
        for k_ in parts:
            parts[k_] = parts[k_] * (0.999 / top)
        out["mix"] = out["mix"] * (0.999 / top)


def _quick_parts(out: dict, steps: list, room: float) -> None:
    """The quick changes on a rendered beat's stems and mix, before mastering."""
    parts = out.get("parts") or {}
    for k_ in parts:
        parts[k_] = _quick_sound(parts[k_], steps)
        _stop_point()
    out["mix"] = _quick_sound(out["mix"], steps)
    _fit_parts(out, room)


# all a beat project is made of. A pickle can name any function to run when it is opened: whatever isn't on this list is refused
PROJECT_PARTS = {("composer", "Song"), ("numpy", "dtype"), ("numpy", "ndarray")} \
    | {(m_, n_) for m_ in ("numpy.core.multiarray", "numpy._core.multiarray") for n_ in ("scalar", "_reconstruct")} \
    | {(m_, "_frombuffer") for m_ in ("numpy.core.numeric", "numpy._core.numeric")} \
    | {(m_, n_) for m_ in ("builtins", "__builtin__") for n_ in ("set", "frozenset", "complex", "bytearray", "range", "slice")}


def _open_project(fh):
    import importlib
    import pickle

    class Reader(pickle.Unpickler):
        def find_class(self, module, name):
            if (module, name) not in PROJECT_PARTS:
                raise pickle.UnpicklingError(f"not part of a beat: {module}.{name}")
            if module == "composer":
                return _comp.Song
            if module.startswith(("numpy.core.", "numpy._core.")):   # numpy 2 moved these: a project opens with either
                for m_ in ("numpy._core.", "numpy.core."):
                    try:
                        return getattr(importlib.import_module(m_ + module.rsplit(".", 1)[1]), name)
                    except (ImportError, AttributeError):
                        pass
            return super().find_class(module, name)
    return Reader(fh).load()


def _load_project(beat: str):
    p = os.path.join(PROJECTS_DIR, os.path.splitext(os.path.basename(str(beat)))[0] + ".pkl")
    if not os.path.isfile(p):
        return None
    try:
        with open(p, "rb") as fh:
            return _open_project(fh)
    except Exception:
        return None


def _mine_words() -> dict:
    """The user's own sounds (id -> his name), and the composer learns their names as words he can type."""
    try:
        m_ = _ins.mine(os.path.join(STUDIO_DIR, "samples")) if _ins is not None else {}
    except Exception:
        m_ = {}
    if _comp is not None:
        _comp.MINE_WORDS = {str(v).lower(): k for k, v in m_.items() if str(v).strip()}
    return m_


def _pretty(inst: str) -> str:
    if str(inst).startswith("my_"):
        return _mine_words().get(inst) or str(inst)[3:].replace("_", " ")
    try:
        import genre_instruments as _gi_
        inst = "808_cowbell" if inst == "cowbell808" else re.sub(r"(?<=[a-z])(?:7|41|43)(?=_|$)", "", str(inst))   # a newer make of the same instrument
        return _gi_.NAMES.get(inst) or inst.replace("_", " ")
    except Exception:
        return str(inst).replace("_", " ")


def mixer_choices() -> dict:
    """What the Mixer can offer on THIS PC: melodic instruments, basses, drum kits, 808s (id + readable name)."""
    samples = os.path.join(STUDIO_DIR, "samples")
    avail = sorted(_ins.available(samples, FFMPEG)) if _ins is not None else []
    lib = _slib()
    mel = [x for x in avail if x not in _NOT_MELODIC]
    bass = ["808"] + [x for x in dict.fromkeys(tuple(getattr(_comp, "BASS_SOUNDS", ())) + ("moog_bass", "reese")) if x != "808" and x in avail]
    try:
        import genre_instruments as gi_
        fam_, feel_ = gi_.family_of, gi_.FEEL.get
    except Exception:
        fam_, feel_ = (lambda x: "Yours"), (lambda x, d="": d)
    try:                                                                  # 20 Dec: his own drum sounds, per part
        import my_sounds as ms_
        own_d = {p_: [{"id": i_, "name": n_, "mine": True} for i_, n_ in v_] for p_, v_ in ms_.drums_of(samples).items()}
    except Exception:
        own_d = {}
    return {"melodic": [{"id": x, "name": _pretty(x), "fam": fam_(x), "feel": feel_(x, "")} for x in mel],
            "bass": [{"id": x, "name": "808" if x == "808" else _pretty(x)} for x in bass],
            "kit": [{"id": x, "name": x.replace("_", " ")} for x in (lib.kits() if lib is not None else [])],
            "808": [{"id": x, "name": x.replace("_", " ")} for x in (lib.flavours808() if lib is not None else [])],
            "drums": {p_: v_ for p_, v_ in own_d.items() if p_ != "808"}, "my808": own_d.get("808", [])}


def _shown(S) -> str:
    import styles as sy_
    return sy_.shown(S)


def _style_defaults(style: str) -> dict:
    """The same for a style: its own sounds, tempo, form and feel, not its genre's."""
    import character as ch49_
    import choirs as ch_
    import keys as ky_
    import rnbpop as rp_
    import styles as sy_
    g = sy_.STYLES[style]["parent"]
    if style in sy_.OLD:
        return dict(mixer_defaults(g), genre=style, feel=_comp.feel_defaults(g, style))
    P_, D_, d = _comp.GENRES[g], sy_.dna(g, style), mixer_defaults(g, True)
    out = d["inst"]
    for r_ in ("chords", "lead", "double", "arp"):
        out[r_] = list(D_.get(r_ + "_pref") or out[r_])
    if D_.get("lead_force"):
        out["lead"] = [D_["lead_force"]] + out["lead"]
    no_ = set(_comp.NOT_AUTO) | set(D_.get("not_inst") or ()) | (set() if style in ch_.WHERE else set(ch_.VOICES))   # what it never picks by itself
    fits_ = lambda l_, r_: [x for x in dict.fromkeys(_comp.REAL_FOR.get(x, x) for x in l_ if x not in no_) if not ky_.unfit(r_, x, g, style)]
    for r_ in _comp.INST_ROLES:
        out[r_] = fits_(out[r_], r_) or fits_(_comp.FALL_ROLES.get(r_, ()), r_)
    out["bass"] = _comp.own_bass(g, style)
    felt_ = D_["bpm"][1] / (2 if P_["half"] else 1)                           # composer._form: a verse stays under 45 seconds
    d["rules"].update(bpm=list(D_["bpm"]), verse_bars=[8, max(8, min(20 if rp_.mine(g, style) else 24, int(45 * felt_ / 240) // 4 * 4))])
    own_ = list(dict.fromkeys(d["own"] + [x for r_ in _comp.INST_ROLES if r_ != "bass" for x in out[r_]]))
    return {"genre": style, "inst": out, "rules": d["rules"], "feel": _comp.feel_defaults(g, style), "own": own_, "character": ch49_.basis(g, style)}


def mixer_defaults(genre: str, for_style: bool = False) -> dict:
    """The studio's OWN choices for a genre or a style (what 'Restore our defaults' goes back to) - shown next to his. for_style: a style builds on it."""
    if _comp is None:
        raise RuntimeError(COMPOSER_GONE)
    if _comp.page_of(genre)[0] == "styles":
        return _style_defaults(_comp.page_of(genre)[1])
    g = _comp.genre_of(genre) or "trap"
    P_, D_ = _comp.GENRES[g], _comp.GD.dna(g)
    FALL = {"double": ["strings", "choir", "organ_soft", "synth_pad", "epiano_soft"], "arp": ["pluck", "bell", "glock", "harp", "epiano_bell", "xylo"]}
    out = {"chords": list(D_.get("chords_pref") or P_["chords"]), "lead": list(D_.get("lead_pref") or P_["lead"]),
           "counter": list(P_["counter"]), "pad": list(P_["pad"]), "double": list(D_.get("double_pref") or FALL["double"]),
           "arp": list(D_.get("arp_pref") or FALL["arp"]), "bass": _comp.own_bass(g, "")}
    if D_.get("lead_force"):
        out["lead"] = [D_["lead_force"]] + [x for x in out["lead"] if x != D_["lead_force"]]
    # 22 Dec: what the studio really reaches for - never the sounds it won't pick by itself (the metal-ringing bells,
    # harpsichord, tremolo strings), and the recorded acoustic guitar in place of the modelled nylon one
    for r_ in [r_ for r_ in out if r_ != "bass"]:
        out[r_] = list(dict.fromkeys(_comp.REAL_FOR.get(x, x) for x in out[r_] if x not in _comp.NOT_AUTO))
    if g == "g-funk":                                                         # its players since version 48
        import gfunk as GF_
        out.update({r_: list(v_) for r_, v_ in GF_.PLAYERS.items()})
    kinds_ = g == "pop" and not for_style                                     # plain pop's players since version 49: its six kinds together
    if kinds_:
        import rnbpop as RP_
        out.update({r_: list(v_) for r_, v_ in RP_.PLAYERS.items()})
    lib = _slib()
    try:
        pool = ((lib.signature().get("pools") or {}).get(lib._key(g)) or {}) if lib is not None else {}
        out["kit"], out["808"] = list(pool.get("kit") or []), list(pool.get("808") or [])
    except Exception:
        out["kit"], out["808"] = [], []
    long_ = P_["half"] or P_["drums"] in ("boombap", "hiphop", "gfunk", "lofi")   # composer._form: who gets 16-bar verses
    form = {"bpm": list(RP_.TEMPO if kinds_ else D_["bpm"]), "verse_bars": [8, 16 if long_ or kinds_ else 12], "length": 210, "hooks": [2, 3],
            "intro": "on", "outro": "on", "bridge": "sometimes", "key": "changes"}   # what 'Default' means (shown in the Mixer)
    import character as ch49_
    return {"genre": g, "inst": out, "rules": form, "feel": _comp.feel_defaults(g), "character": ch49_.basis(g),
            "own": list(dict.fromkeys(_comp.genre_own(g) + ([x for r_ in _comp.INST_ROLES if r_ != "bass" for x in out[r_]] if g == "g-funk" or kinds_ else [])))}


import functools
_MX_LOCK = threading.RLock()   # one Mixer change at a time: saves that crossed lost settings and could leave a broken file


def _mx_locked(fn):
    @functools.wraps(fn)
    def one_at_a_time(*a, **k):
        with _MX_LOCK:
            return fn(*a, **k)
    return one_at_a_time


@_mx_locked
def mixer_settings(update: dict = None, reset: str = "") -> dict:
    """Read / change the user's own Mixer file. reset='all' or the name of a genre or style = back to the defaults there, and only there."""
    if _comp is None:
        raise RuntimeError(COMPOSER_GONE)
    f = _comp.prefs_file()
    if update and not _comp.page_of(update.get("genre"))[0]:
        raise ValueError("unknown genre")
    try:
        with open(f, encoding="utf-8") as fh:
            d = _json.load(fh)
    except (FileNotFoundError, ValueError):
        d = {}
    except OSError:   # there, but not readable right now: never save an empty file over it
        if update or reset:
            raise
        d = {}
    d = d if isinstance(d, dict) else {}   # a damaged or hand-made file: what fits stays, the Mixer keeps working
    d["genres"] = {k: v for k, v in d["genres"].items() if isinstance(v, dict)} if isinstance(d.get("genres"), dict) else {}
    if "styles" in d:                                                         # (no empty one: a file without styles stays the file it was)
        d["styles"] = {k: v for k, v in d["styles"].items() if isinstance(v, dict)} if isinstance(d["styles"], dict) else {}
        if not d["styles"]:
            d.pop("styles")
    if not isinstance(d.get("all", {}), dict):
        d.pop("all")
    if reset:
        if reset == "all":
            d = {"genres": {}}
        else:
            box_, g = _comp.page_of(reset)
            d.get(box_ or "genres", {}).pop(g or reset, None)
            if not d.get("styles", True):
                d.pop("styles")
            if d.get("_name"):
                d["_changed"] = True
    if update:
        if d.get("_name"):
            d["_changed"] = True   # loaded from a saved file, then edited: the Mixer shows 'name (changed)'
        box_, g = _comp.page_of(update.get("genre"))
        tgt = d.setdefault("all", {}) if box_ == "all" else d.setdefault(box_, {}).setdefault(g, {})
        for k in ("inst", "volume", "mute", "rules", "feel"):
            if isinstance(update.get(k), list if k == "mute" else dict):
                tgt[k] = update[k]
        for k in [k for k, v in tgt.items() if v in ({}, [], None)]:
            tgt.pop(k)
    if reset or update:
        _mx_write(f, d)
    return d


# ---- SAVED MIXER SETTINGS (MooNxShaDoOW 19 Dec): named files in <beats folder>\Mixer Settings - load them in the Mixer,
# share them like beats (send the .json, the other person drops it into his folder or uses Import). The studio's own
# defaults are built in (no file): 'Studio defaults' in the list.
MIXER_FOLDER = "Mixer Settings"
MIXER_FILE_KIND = "MooNxShaDoOW's Beat Lab - Mixer settings"


def _mx_dir() -> str:
    return os.path.join(BEATS_DIR, MIXER_FOLDER)


def _mx_name(name) -> str:
    n = re.sub(r"[^\w\- ]", "", str(name or ""), flags=re.UNICODE).strip()
    return re.sub(r"\s+", " ", n)[:40]


def _mx_write(path: str, d: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        _json.dump(d, fh, indent=1, ensure_ascii=False)
    for i in range(20):   # Windows refuses it while something else (a beat reading its settings, a virus scanner) has the file open
        try:
            return os.replace(path + ".tmp", path)
        except PermissionError:
            if i == 19:
                raise
            time.sleep(0.05)


def _mx_read(path: str):
    try:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read(300_000)
        d = _json.loads(raw)
    except Exception:
        return None
    if not isinstance(d, dict) or not (isinstance(d.get("genres"), dict) or isinstance(d.get("all"), dict)):
        return None
    return d


def _mx_pages(body: dict) -> list:
    """Every page of a settings body: all genres, each genre, each style."""
    return [body.get("all") or {}] + list((body.get("genres") or {}).values()) + list((body.get("styles") or {}).values())


def _mx_my_ids(body: dict) -> list:
    """The user's own sounds a settings body uses (my_... ids, on every page and in every role)."""
    out = []
    for sec in _mx_pages(body):
        for w in ((sec or {}).get("inst") or {}).values():
            out += [k for k in (w or {}) if str(k).startswith("my_") and k not in out]
    return out


def _mx_share_sounds(body: dict) -> dict:
    """19 Dec: what a SAVED/shared settings file says about his own sounds - a Sound-editor sound travels as its recipe
    (no audio: the friend's studio rebuilds it from its own sounds); an imported sound travels as its NAME only."""
    import my_sounds as ms_
    have = ms_.load(os.path.join(STUDIO_DIR, "samples"))["sounds"]
    out = {}
    for sid in _mx_my_ids(body):
        s = have.get(sid)
        if not s:
            continue
        if s.get("type") == "drum" and not ms_.is_drum_file(s):                # 20 Dec: a drum travels as its recipe too
            out[sid] = {"name": s.get("name", sid), "type": "drum", "part": s.get("part", ""), "kit": s.get("kit", ""),
                        "recipe": s.get("recipe") or {}}
            continue
        out[sid] = ({"name": s.get("name", sid), "type": "variant", "base": s.get("base", ""), "recipe": s.get("recipe") or {}}
                    if s.get("type") == "variant" else {"name": s.get("name", sid), "type": "import"})
    return out


def _mx_drum_fits(body: dict, sid: str, ours: dict) -> bool:
    """Our sound of that name is the same drum the friend's settings play it as."""
    parts = {r_ for sec in _mx_pages(body) for r_, w in ((sec or {}).get("inst") or {}).items() if sid in (w or {})}
    return ours.get("type") == "drum" and parts == {ours.get("part")}


def _mx_take_sounds(body: dict, shared: dict) -> tuple:
    """A friend's settings file, on THIS PC: his recipes become sounds here, his imported sounds are matched by name
    to one of ours; the rest is missing (those parts play the genre's own sound). -> (body, rebuilt, missing)"""
    import my_sounds as ms_
    samples = os.path.join(STUDIO_DIR, "samples")
    mine = ms_.load(samples)["sounds"]
    by_name = {str(v.get("name", "")).strip().lower(): k for k, v in mine.items()}
    remap, rebuilt, missing = {}, [], []
    for sid in _mx_my_ids(body):
        s = shared.get(sid) if isinstance(shared, dict) else None
        nm = str((s or {}).get("name") or sid[3:].replace("_", " "))[:40]
        base_ok_ = _ins is not None and _ins.get(str((s or {}).get("base", "")), samples, FFMPEG) is not None
        if s and s.get("type") == "drum":                                     # 20 Dec: his drum, rebuilt from OUR kit
            lib_ = _slib()
            part_, kit_ = str(s.get("part", "")), str(s.get("kit", ""))
            have_kit = lib_ is not None and kit_ in (lib_.flavours808() if part_ == "808" else lib_.kits())
            same = by_name.get(nm.lower())
            if same and mine[same].get("type") == "drum" and mine[same].get("part") == part_ and mine[same].get("kit") == kit_ \
                    and mine[same].get("recipe") == ms_.clean_recipe(s.get("recipe"), "808" if part_ == "808" else "drum"):
                remap[sid] = same
            elif have_kit:
                r = ms_.save_drum(samples, part_, kit_, nm, s.get("recipe") or {})
                if r.get("ok"):
                    remap[sid] = r["id"]
                    rebuilt.append(r.get("name", nm))
                    by_name[r.get("name", nm).lower()] = r["id"]
                else:
                    missing.append(nm)
            else:
                missing.append(nm)
            continue
        if s and s.get("type") == "variant" and not str(s.get("base", "")).startswith("my_") and base_ok_:
            same = by_name.get(nm.lower())
            if same and mine[same].get("type") == "variant" and mine[same].get("base") == s.get("base") \
                    and mine[same].get("recipe") == ms_.clean_recipe(s.get("recipe")):
                remap[sid] = same
            else:
                r = ms_.save_variant(samples, str(s.get("base")), nm, s.get("recipe") or {})
                if r.get("ok"):
                    remap[sid] = r["id"]
                    rebuilt.append(nm)
                    by_name[nm.lower()] = r["id"]
        elif nm.lower() in by_name and (_mx_drum_fits(body, sid, mine[by_name[nm.lower()]])
                                        or _ins is not None and _ins.get(by_name[nm.lower()], samples, FFMPEG) is not None):
            remap[sid] = by_name[nm.lower()]                                  # he has a sound of the same name
        else:
            missing.append(nm)
    for sec in _mx_pages(body):
        for role, w in list(((sec or {}).get("inst") or {}).items()):
            sec["inst"][role] = {remap.get(k, k): v for k, v in w.items()}
    return body, rebuilt, missing


@_mx_locked
def mixer_presets(action: str = "list", name: str = "", text: str = "", by: str = "") -> dict:
    """list | save <name> | load <name> | default | undo | import <text> (a shared file's contents) | reveal <name>."""
    if _comp is None:
        raise RuntimeError(COMPOSER_GONE)
    folder, live = _mx_dir(), _comp.prefs_file()
    prev = os.path.join(os.path.dirname(live), "mixer_previous.json")
    nm = _mx_name(name)
    cur = mixer_settings()
    rebuilt_, missing_ = [], []

    def keep_previous():
        _mx_write(prev, cur)
    if action == "save":
        if not nm:
            return {"ok": False, "why": "give the settings a name"}
        body = _comp.clean_settings(cur)
        extra_ = {}
        try:
            snd_ = _mx_share_sounds(body)
            if snd_:
                extra_["my_sounds"] = snd_
        except Exception:
            pass
        _mx_write(os.path.join(folder, nm + ".json"), {"kind": MIXER_FILE_KIND, "version": 1, "name": nm,
                                                       "made_by": str(by or "")[:40], **body, **extra_})
        cur.update({"_name": nm, "_changed": False})
        _mx_write(live, cur)
    elif action == "load":
        d = _mx_read(os.path.join(folder, nm + ".json")) if nm else None
        if d is None:
            return {"ok": False, "why": "that settings file is missing or isn't Mixer settings"}
        keep_previous()
        _mx_write(live, {**_comp.clean_settings(d), "_name": nm, "_changed": False})
    elif action == "default":
        keep_previous()
        _mx_write(live, {"genres": {}})
    elif action == "undo":
        d = _mx_read(prev) if os.path.isfile(prev) else None
        if d is None:
            return {"ok": False, "why": "nothing to undo"}
        _mx_write(live, d)
        try:
            os.replace(prev, prev + ".used")
        except Exception:
            pass
    elif action == "import":
        try:
            d = _json.loads(str(text)[:300_000])
        except Exception:
            d = None
        if not isinstance(d, dict) or not (isinstance(d.get("genres"), dict) or isinstance(d.get("all"), dict)):
            return {"ok": False, "why": "that file isn't Mixer settings"}
        body = _comp.clean_settings(d)
        try:
            body, rebuilt_, missing_ = _mx_take_sounds(body, d.get("my_sounds") or {})
        except Exception:
            pass
        base = _mx_name(nm or d.get("name") or "Imported") or "Imported"
        out_n, i = base, 2
        while os.path.exists(os.path.join(folder, out_n + ".json")):
            out_n, i = f"{base} {i}", i + 1
        _mx_write(os.path.join(folder, out_n + ".json"), {"kind": MIXER_FILE_KIND, "version": 1, "name": out_n,
                                                          "made_by": str(d.get("made_by") or "")[:40], **body})
        nm = out_n
    elif action == "reveal":
        p = os.path.join(folder, nm + ".json") if nm else folder
        if not os.path.exists(p):
            os.makedirs(folder, exist_ok=True)
            p = folder
        if os.name == "nt":
            args = ["explorer.exe", "/select,", p] if p.endswith(".json") else ["explorer.exe", p]
            try:
                subprocess.Popen(args, creationflags=0x01000000)    # outside the Beat Lab's job (stays open after it)
            except OSError:
                subprocess.Popen(args)
    items = []
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder), key=str.lower):
            if f.lower().endswith(".json") and not f.startswith("."):
                fp = os.path.join(folder, f)
                d = _mx_read(fp)
                if d is not None:
                    g_ = sorted([*(d.get("genres") or {}), *(d["styles"] if isinstance(d.get("styles"), dict) else {})])
                    items.append({"name": f[:-5], "by": str(d.get("made_by") or "")[:40], "t": os.path.getmtime(fp),
                                  "genres": g_, "all": bool(d.get("all"))})
    now = mixer_settings()
    return {"ok": True, "presets": items, "active": now.get("_name") or "", "changed": bool(now.get("_changed")),
            "custom": bool(now.get("all") or now.get("genres") or now.get("styles")), "undo": os.path.isfile(prev), "picked": nm,
            "folder": folder, "settings": now, "rebuilt": rebuilt_, "missing": missing_, "uses_mine": _mx_uses_mine(now)}


def _mx_uses_mine(settings: dict) -> list:
    """His own sounds the live settings use, for the Share warning: [{name, type}]."""
    try:
        import my_sounds as ms_
        have = ms_.load(os.path.join(STUDIO_DIR, "samples"))["sounds"]
        return [{"name": have[k].get("name", k), "type": "import" if ms_.is_drum_file(have[k]) else have[k].get("type", "")} for k in _mx_my_ids(_comp.clean_settings(settings)) if k in have]
    except Exception:
        return []


def _own_sounds(S) -> dict:
    """part -> the sounds that are this beat's own kind: its style's when it has one, else its genre's (Shuffle and 'Other sound' draw here). Never one the user set to Never."""
    st_ = _shown(S) or (getattr(S, "replay", None) or {}).get("style") or ""
    st_ = st_ if _comp.page_of(st_)[0] == "styles" else ""
    try:
        d_ = mixer_defaults(st_ or S.genre)["inst"]
    except Exception:
        d_ = {}
    never_ = lambda x, r_: any(_comp._wnum(w_) == 0 for w_ in [(((getattr(S, "prefs", None) or {}).get("inst") or {}).get(r_) or {}).get(x, 1)])
    out = {}
    for r_ in tuple(_comp.INST_ROLES) + ("kit", "808"):
        l_ = list(d_.get(r_) or [])
        if r_ in _comp.SOUND_PARTS and (not st_ or len(set(l_)) < 3):
            l_ += [x for x in _comp.genre_own(S.genre) if _comp.role_fits(x, r_)]
        out[r_] = [x for x in dict.fromkeys(l_) if not never_(x, r_)]
    return out


def _new_take(S, rp: dict, parts: list) -> tuple:
    """New notes for some parts, on the same chords and form. -> ({part: the song that has them}, parts nothing new was found for). A take counts when the part
    is there and really is another one; of several the bass that lies on the kept kicks (or the kicks under a kept bass) as the beat's own did wins."""
    import bisect
    import collections
    grid = S.bar_s / 16
    hits = lambda X, p: collections.Counter((round(t / grid), q) for t, q, _v in X.drums if q in ("kick", "snare", "clap", "hat", "ohat", "perc")) if p == "drums" \
        else collections.Counter((round(n[0] / grid), n[1] % 12) for n in X.notes.get(p) or [])
    was = {p: hits(S, p) for p in parts}

    def other(X, p):                                                          # 2: clearly another one, 1: a little, 0: the same or gone
        now = hits(X, p)
        same = sum((now & was[p]).values()) / max(1, sum(now.values()), sum(was[p].values()))
        return 0 if not now or same > 0.95 else 1 if same > (0.9 if p == "drums" else 0.8) else 2

    def lock(drums, bass):
        k = sorted(t for t, q, _v in drums if q == "kick")
        near = lambda t: any(abs(k[i] - t) < 0.04 for i in (bisect.bisect_left(k, t) - 1, bisect.bisect_left(k, t)) if 0 <= i < len(k))
        return sum(near(n[0]) for n in bass) / max(1, len(bass))
    together = len({"drums", "bass"} & set(parts)) == 1 and S.notes.get("bass")
    goal = lock(S.drums, S.notes["bass"]) if together else 0.0
    takes, lined = [], False
    for _i in range(14):
        _stop_point()
        X = _comp.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"],
                          set(rp["available"]) if rp.get("available") else None, rp["felt_bpm"], rp["freedom"], None,
                          prefs=rp["prefs"], recent=rp["recent"], alt=random.randint(1, 10 ** 6), form_hist=rp.get("form_hist"),
                          aim=rp.get("aim"), oneoff=rp.get("oneoff"), beds=rp.get("beds"),   # (without them a few beats were written for another band)
                          follow=rp.get("follow"), hooks_pick=rp.get("hooks_pick"), variety=rp.get("variety", 1), style=rp.get("era") or rp.get("style") or "")
        if X.sections != S.sections or X.chords != S.chords:
            if _i > 2 and not lined:
                break
            continue
        lined = True
        if abs(float(getattr(X, "swing", 0) or 0) - float(getattr(S, "swing", 0) or 0)) > 0.05:   # r&b and pop: straight or swung is drawn again, and the parts that stay are not
            continue
        fit = min(goal, lock(X.drums if "drums" in parts else S.drums, X.notes["bass"] if "bass" in parts else S.notes["bass"])) if together else 0.0
        takes.append((sum(other(X, p) for p in parts), fit, X))
        if takes[-1][0] == 2 * len(parts) and fit >= goal - 0.05:
            break
    out = {}
    for _n, _f, X in sorted(takes, key=lambda x: (-x[0], -x[1])):             # all from one take when there is one
        for p in parts:
            if p not in out and other(X, p):
                out[p] = X
    return out, [p for p in parts if p not in out]


def mixer_info(beat: str) -> dict:
    """One beat's Mixer: its parts (instrument + volume), kit + 808, and what each can become."""
    if _comp is None:
        return {"ok": False, "why": COMPOSER_GONE}
    pj = _load_project(beat)
    if not pj:
        return {"ok": False, "why": "This beat was made before the Mixer existed, so it can't be re-played. Make a new beat and open the Mixer on that one."}
    S = pj["S"]
    U = _comp.mix_gains(S)
    db_ = {**((getattr(S, "prefs", None) or {}).get("volume") or {}), **((getattr(S, "mix_edit", None) or {}).get("volume") or {})}
    level = lambda p: {"db": round(max(-30.0, min(12.0, float(db_.get(p, 0.0)))), 1), "muted": U.get(p, 1.0) <= 0}   # (a muted part keeps its level: it comes back with it)
    parts = []
    for role in _comp.INST_ROLES:
        if role == "bass" or (S.notes.get(role) and S.inst.get(role)):
            parts.append({"part": role, "inst": S.inst.get(role), "name": "808" if S.inst.get(role) == "808" else _pretty(S.inst.get(role)),
                          **level(role), "new": role != "chords" and bool(getattr(S, "replay", None))})   # (a new take keeps the chords: it would mostly sound the same)
    for p_ in ("kick", "snare", "hats", "perc", "crash"):
        parts.append({"part": p_, "inst": None, **level(p_), "new": False})
    sec = [(n, round(b0 * S.bar_s), round(nb * S.bar_s)) for n, b0, nb in S.sections]
    return {"ok": True, "genre": S.genre, "bpm": round(S.bpm), "key": S.key, "sections": sec, "parts": parts, "secs": round(float(S.duration), 1),
            "kit": (pj.get("var") or {}).get("kit"), "808": "made" if _comp.made_808(S) else (pj.get("var") or {}).get("808"),
            "has_made_808": bool((getattr(S, "design", None) or {}).get("bass808")),
            "reroll": bool(getattr(S, "replay", None)), "choices": mixer_choices(),
            "quick": [[QUICK_NAMES[k_], v_] for x_ in _quick_steps(pj.get("quick")) for k_, v_ in x_["do"].items()],   # kept in the new version
            "own_drums": dict(getattr(S, "own_drums", None) or {}),            # his drum sounds in this beat (20 Dec)
            "own": _own_sounds(S),                                             # Shuffle draws here
            "sound": {p_: {"tone": ((getattr(S, "design", None) or {}).get("tone") or {}).get(p_),
                           "shape": ((getattr(S, "design", None) or {}).get("shape") or {}).get(p_)} for p_ in _comp.SOUND_PARTS},
            "extras": {k_: n_ for k_, n_ in ((k_, sum(1 for _, p_, _ in S.drums if p_ == part_)) for k_, part_ in EDIT_EXTRAS.items()) if n_}}


def _gone_sounds(S, avail) -> list:
    """One of the user's own sounds plays a part and isn't in the studio any more: that part stays silent, so it is said."""
    have = set(avail)
    return [f"the {role}'s sound isn't in My Sounds any more, so the {role} is silent - pick another sound for it in the Mixer" for role in _comp.INST_ROLES
            if S.notes.get(role) and str(S.inst.get(role) or "").startswith("my_") and S.inst[role] not in have]


def edit_beat(beat: str, changes: dict) -> str:
    """Re-plays a beat with the Mixer's changes as a NEW beat (<name>_mix.mp3) - the original is never touched.
    changes: {"volume": {part: dB}, "mute": [parts], "inst": {role: instrument}, "kit": id, "808": id, "reroll": [parts],
    "quick": "a little darker, more bass", "notes": {part: {section: changes}} (note_edit.py)}"""
    import copy as _copy
    gone_ = _composer_missing()
    if gone_:
        return _finish(gone_)
    name = os.path.splitext(os.path.basename(str(beat)))[0]
    pj = _load_project(name)
    if not pj:
        return _finish("ERROR: this beat was made before the Mixer existed, so it can't be re-played. Make a new beat and edit that one.")
    bad_ = _folder_trouble()
    if bad_:
        return _finish(bad_)
    S = _copy.deepcopy(pj["S"])
    var = dict(pj.get("var") or {})
    ch = changes or {}
    notes = []
    ed = dict(getattr(S, "mix_edit", None) or {})
    was_ = dict(getattr(S, "dice", None) or {})
    if ch.get("reroll") or ch.get("inst"):                                 # another sound or tune: whether it stands out is found out again
        S.turned_down, S.turns = None, 0
    S.mix_used = None                                                         # (what this version plays with is noted when it is played: a volume put back to 0 counted as set by hand for good)
    if ch.get("volume"):
        vol = dict(ed.get("volume") or {})
        vol.update({k: max(-30.0, min(12.0, float(v))) for k, v in ch["volume"].items() if k in _comp.MIX_PARTS})
        ed["volume"] = vol
        notes.append("volumes " + ", ".join(f"{k} {float(v):+g} dB" for k, v in ch["volume"].items() if k in _comp.MIX_PARTS))
    if ch.get("mute") is not None:
        off_ = [p_ for p_, v_ in _comp.mix_gains(S).items() if v_ <= 0]
        ed["mute"] = [m for m in ch["mute"] if m in _comp.MIX_PARTS]
        if ed["mute"]:
            notes.append("muted " + ", ".join(ed["mute"]))
        on_ = [p_ for p_ in off_ if p_ not in ed["mute"]]
        if on_:
            notes.append("unmuted " + ", ".join(on_))
    samples = os.path.join(STUDIO_DIR, "samples")
    if isinstance(ch.get("notes"), dict):                                     # a part that gets a new melody anyway needs none
        ch = dict(ch, notes={p_: c_ for p_, c_ in ch["notes"].items() if p_ not in (ch.get("reroll") or [])})
    if ch.get("notes"):                                                       # his own notes (note_edit.py); before a swap: they are the notes of this instrument
        import note_edit as NE_
        try:
            hand_ = NE_.apply(S, ch["notes"], lambda p_: NE_.player(S, p_, _ins, samples, FFMPEG))
        except NE_.NoteError as e:
            return _finish("ERROR: " + str(e.args[0]))
        if hand_:
            S.turned_down, S.turns = None, 0
            ed["notes"] = sorted(set(ed.get("notes") or []) | set(hand_))
            ed["swapped"] = sorted(set(ed.get("swapped") or []) | set(hand_))   # the judge: his pick, not a fault
            notes.append("notes by hand: " + ", ".join(f"{p_} ({n_})" for p_, n_ in hand_.items()))
    avail = _ins.available(samples, FFMPEG)
    for role, nm in (ch.get("inst") or {}).items():
        if role in _comp.INST_ROLES and nm and nm != S.inst.get(role):
            if (nm != "808" or role != "bass") and nm not in avail:
                _warn(f"{nm} isn't installed - {role} kept")
                continue
            notes.append(f"{role}: {_pretty(S.inst.get(role))} -> {_pretty(nm)}")
            S.inst[role] = nm
            k_ = _comp.fit_swap(S, role)
            if k_:
                notes[-1] += f" (moved {abs(k_) // 12} octave{'s' if abs(k_) > 12 else ''} {'down' if k_ < 0 else 'up'} to where it plays)"
            ed["swapped"] = sorted(set(ed.get("swapped") or []) | {role})   # the judge: his pick, not a fault
    for t_ in _gone_sounds(S, avail):
        _warn(t_)
    if isinstance(ch.get("sound"), dict):                                     # 22 Dec: a part's tone / touch / note length
        S.design = dict(getattr(S, "design", None) or {"oct": {}, "tone": {}, "space": 1.0, "width": 1.0, "swap_sides": False})
        S.design["tone"] = dict(S.design.get("tone") or {})
        S.design["shape"] = {k__: dict(v__) for k__, v__ in (S.design.get("shape") or {}).items()}
        snd_ = dict(ed.get("sound") or {})
        for p_, c_ in ch["sound"].items():
            if p_ not in _comp.SOUND_PARTS or not isinstance(c_, dict) or not S.notes.get(p_):
                continue
            tn_, tc_, nt_ = c_.get("tone"), c_.get("touch"), c_.get("notes")
            tn_ = tn_ if tn_ in _comp.SOUND_TONE else None
            tc_ = tc_ if tc_ in _comp.SOUND_TOUCH else None
            nt_ = nt_ if nt_ in _comp.SOUND_NOTES else None
            if not (tn_ or tc_ or nt_):
                continue
            _comp.apply_part_sound(S.design, p_, tn_, tc_, nt_)
            snd_[p_] = {k__: v__ for k__, v__ in (("tone", tn_), ("touch", tc_), ("notes", nt_)) if v__}
            notes.append(f"{p_} sound: " + ", ".join(v__ for v__ in (tn_, tc_, nt_ and nt_ + " notes") if v__))
            ed["swapped"] = sorted(set(ed.get("swapped") or []) | {p_})           # the judge: his pick, not a fault
        ed["sound"] = snd_
    lib = _slib()
    for k_ in ("kit", "808"):
        v_ = ch.get(k_)
        mine_ = k_ == "808" and bool(v_) and "808" not in (ch.get("drums") or {}) and bool((getattr(S, "own_drums", None) or {}).get("808"))
        if mine_ and (v_ == "made" or lib is not None and v_ in lib.flavours808()):   # (his own 808 sound goes first when a beat is played: it makes room for the one he picks now)
            ed["drums"] = dict(ed.get("drums") or {}, **{"808": ""})
        if k_ == "808" and v_ == "made":                                      # back to the 808 built for this beat (23 Dec)
            if ed.pop("sample_808", None) or mine_:
                notes.append("808: this beat's own again")
            continue
        made_ = k_ == "808" and _comp.made_808(S) is not None                  # (picking even the listed one replaces the built one)
        if v_ and lib is not None and (v_ != var.get(k_) or made_ or mine_) and v_ in (lib.kits() if k_ == "kit" else lib.flavours808()):
            if k_ == "808":
                ed["sample_808"] = True
            notes.append(f"{k_}: {'your own' if mine_ else 'made for this beat' if made_ else var.get(k_)} -> {v_}")
            var[k_] = v_
            ed["swapped"] = sorted(set(ed.get("swapped") or []) | {k_})
    if isinstance(ch.get("drums"), dict):                                     # 20 Dec: his own drum / 808 sounds, this beat
        import my_sounds as ms_
        have_ = ms_.load(samples)["sounds"]
        cur_ = dict(getattr(S, "own_drums", None) or {})
        dd_ = dict(ed.get("drums") or {})
        for p_, sid_ in ch["drums"].items():
            if p_ not in _comp.DRUM_ROLES + ("808",):
                continue
            sid_ = str(sid_ or "")
            if sid_ and not ((have_.get(sid_) or {}).get("type") == "drum" and have_[sid_].get("part") == p_):
                continue
            if sid_ == cur_.get(p_, ""):
                continue
            dd_[p_] = sid_
            nm_ = (have_.get(sid_) or {}).get("name", sid_)
            notes.append(f"{ms_.PART_NAMES.get(p_, p_)}: " + (f"your '{nm_}'" if sid_ else "the kit's own"))
            ed["swapped"] = sorted(set(ed.get("swapped") or []) | {p_})
        ed["drums"] = dd_
    if isinstance(ch.get("extras"), dict):                                    # 20 Dec: vocal chops / scratches / cowbell, this beat
        ex_ = dict(ed.get("extras") or {})
        for k_, how_ in ch["extras"].items():
            part_ = EDIT_EXTRAS.get(k_)
            mul_ = {"off": 0.0, "quieter": 0.5, "louder": 1.6}.get(how_)
            if not part_ or mul_ is None or not any(p_ == part_ for _, p_, _ in S.drums):
                continue
            S.drums = [(t_, p_, v_ * mul_) for t_, p_, v_ in S.drums if p_ != part_ or mul_ > 0]
            ex_[k_] = how_
            ed["extras_by"] = dict(ed.get("extras_by") or {}, **{part_: (ed.get("extras_by") or {}).get(part_, 1.0) * mul_})   # (all changes so far, multiplied)
            notes.append(f"{_comp.EXTRA_NAMES[k_]} {how_}")
        ed["extras"] = ex_
    rr = [p_ for p_ in (ch.get("reroll") or []) if p_ in tuple(_comp.INST_ROLES) + ("drums",)]
    if rr:
        rp = getattr(S, "replay", None)
        if not rp:
            _warn("a new melody needs a beat made with the Mixer - kept the old one")
        else:
            took_, same_ = _new_take(S, rp, rr)
            if same_:
                _warn("no new take was found for " + ", ".join(same_) + " - kept as before")
            for p_, S2 in took_.items():
                if p_ == "drums":
                    S.drums, S.moves = S2.drums, getattr(S2, "moves", [])
                    ed.pop("extras_by", None)                                 # (new hits, at their own strength)
                    for k_, how_ in (ed.get("extras") or {}).items():         # what he took out or turned down stays that way
                        part_, mul_ = EDIT_EXTRAS.get(k_), {"off": 0.0, "quieter": 0.5, "louder": 1.6}.get(how_, 1.0)
                        S.drums = [(t_, x_, v_ * mul_ if x_ == part_ else v_) for t_, x_, v_ in S.drums if x_ != part_ or mul_ > 0]
                        ed["extras_by"] = dict(ed.get("extras_by") or {}, **{part_: mul_})
                else:
                    oc_ = [((getattr(x_, "design", None) or {}).get("oct") or {}).get(p_, 0) for x_ in (S, S2)] if p_ in ("lead", "counter") else (0, 0)
                    S.notes[p_] = [(n_[0], n_[1] + oc_[1] - oc_[0]) + tuple(n_[2:]) for n_ in S2.notes[p_]] if oc_[0] != oc_[1] else S2.notes[p_]
                    S.art = dict(getattr(S, "art", None) or {})               # ... and how they are played (pedal, vibrato, lifted fingers)
                    S.art[p_] = dict((getattr(S2, "art", None) or {}).get(p_) or {})
                    if S.inst.get(p_) != S2.inst.get(p_):                     # written for the sound it had before: moved to where this one plays
                        _comp.fit_swap(S, p_)
            if took_:
                notes.append("new " + ", ".join("drum pattern" if p_ == "drums" else f"{p_} melody" for p_ in rr if p_ in took_))
    quick_ = _quick_steps(pj.get("quick"))
    if ch.get("quick"):                                                       # the quick changes picked with it: in the same render, stored with the beat
        do_ = _amounts(str(ch["quick"]).lower())
        hooks_ = _hook_places(name, "", pj) if "pocket" in do_ or "hooks" in do_ else []
        if "hooks" in do_ and not hooks_:
            do_.pop("hooks")
            _warn("this beat has no hook, so 'bigger hooks' was left out")
        if do_:
            quick_ = quick_ + _quick_steps([{"do": do_, "hooks": [[round(a_, 3), round(b_, 3)] for a_, b_ in hooks_], "reach": True}])
            notes.append(", ".join(_quick_words(do_)))
    if not notes and rr and getattr(S, "replay", None):
        return _finish("ERROR: No new take was found for that part. Pick another sound for it, or try another part.")
    if not notes:
        return _finish("ERROR: nothing to change - move a slider, pick another instrument or press New on a part first.")
    S.mix_edit = ed
    if set(rr) - {"drums"} or ch.get("mute") is not None or any(ch.get(k_) for k_ in ("inst", "sound", "notes")):   # the parts that stay are played as before (composer._Dice)
        if not was_:
                was_ = _comp.render(_copy.deepcopy(pj["S"]), samples, lib, dict(pj.get("var") or {}), FFMPEG, _dice=True)
        S.dice_kept = was_
    _RESEARCH["notes"] = []                                                   # nothing was looked up for this one (a line of the beat before stayed)
    _RESEARCH.pop("song", None)
    if ch.get("kit") or ch.get("808") or (ch.get("inst") or {}).get("bass"):
        var["label"] = f"kit '{var.get('kit')}'" + (f" + 808 '{var.get('808')}'" if S.inst.get("bass") == "808" and not _comp.made_808(S) else "")
    for t_ in _comp.extreme_mix(S):
        _warn(f"your mix: {t_} - your choice, not counted in the score")
    try:
        S.checks = _comp.producer_review(S)
    except Exception:
        pass
    with GPU_LOCK:
        res_ = _composed_beat(S.genre, "", None, "", None, float(S.duration), 1, "", False,
                              project={"S": S, "var": var, "name": name, "quick": quick_, "note": f"Mixer edit of {name}: " + "; ".join(notes)})
    ev_ = res_["ev"]
    return _finish(f"SUCCESS\nengine: the studio's composer + real instruments (no AI audio) - Mixer edit\nbpm: {res_['bpm']}\n"
                   f"musical_key: {res_['key']}\n" + res_["text"] + f"\nverdict: {ev_['verdict']} {ev_.get('score10', '?')}/10\n" + _critique_line(ev_))


def part_notes(beat: str, part: str) -> dict:
    """The notes of one part of a beat, for the note editor."""
    import note_edit as NE_
    pj = _load_project(beat) if _comp is not None else None
    if not pj:
        raise NE_.NoteError(NE_.BAD)
    S = pj["S"]
    nm_ = (S.inst or {}).get(part)
    return {"ok": True, **NE_.view(S, part, NE_.player(S, part, _ins, os.path.join(STUDIO_DIR, "samples"), FFMPEG)), "name": "808" if nm_ == "808" else _pretty(nm_)}


def hear_notes(beat: str, part: str, section: int, changes: dict, start: float = 0.0, secs: float = 30.0) -> str:
    """That part alone with the changes so far. -> a WAV in the previews folder ("" = nothing to hear). Nothing of the beat is written."""
    import note_edit as NE_
    pj = _load_project(beat) if _comp is not None else None
    if not pj or part not in NE_.PARTS or not pj["S"].notes.get(part) or not 0 <= int(section) < len(pj["S"].sections):
        raise NE_.NoteError(NE_.BAD)
    S, samples = pj["S"], os.path.join(STUDIO_DIR, "samples")
    if changes:
        NE_.apply(S, {part: changes}, lambda p_: NE_.player(S, p_, _ins, samples, FFMPEG))
    y = NE_.play(S, part, int(section), _comp, _ins, samples, FFMPEG, _slib(), pj.get("var"), max(0.0, float(start)), min(60.0, max(0.5, float(secs))))
    if y is None:
        return ""
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    old_ = sorted((f_ for f_ in os.listdir(PREVIEW_DIR) if re.fullmatch(r"notes_\d+\.wav", f_)), key=lambda f_: int(f_[6:-4]))
    for f_ in old_[:-4]:
        try:
            os.remove(os.path.join(PREVIEW_DIR, f_))
        except OSError:
            pass
    out = os.path.join(PREVIEW_DIR, f"notes_{time.time_ns()}.wav")
    sf.write(out, y, _comp.SR)
    return out


COVERS_DIR = os.path.join(LOG_DIR, "covers")
EXPORTS = ("stems", "midi", "master", "mix")          # for a music program: everything, unless something is picked
SELLING = ("mp3", "notag", "loud")                    # to sell or send: only when picked


def _send_mp3(audio: str, src_mp3: str, out: str, title: str = "", cover: str = "", tags=()) -> None:
    """An MP3 for the export: the tags of the beat itself, with the user's title and cover. audio == src_mp3: the sound is copied, not encoded again."""
    args = [FFMPEG, "-y", "-v", "error", "-i", audio] + (["-i", src_mp3] if src_mp3 else []) + (["-i", cover] if cover else [])
    args += ["-map", "0:a", "-map_metadata", "1" if src_mp3 else "-1", *tags, "-metadata", "encoded_by=MooNxShaDoOW's Beat Lab", "-id3v2_version", "3"]
    if title:
        args += ["-metadata", f"title={title}"]
    if cover:
        args += ["-map", f"{2 if src_mp3 else 1}:v", "-c:v", "copy", "-disposition:v:0", "attached_pic", "-metadata:s:v", "title=Album cover", "-metadata:s:v", "comment=Cover (front)"]
    subprocess.run(args + (["-c:a", "copy"] if audio == src_mp3 else list(MP3_ARGS)) + [out], check=True, capture_output=True)


def pro_export(beat: str, what=None, title: str = "", cover: str = "") -> str:
    """23 Dec (MooNxShaDoOW: "make it in a way that suits our layout and works best for pros"): a beat for FL Studio, Ableton,
    Logic...: <beats>/Pro Exports/<beat>/ with one 24-bit WAV per instrument, the MIDI, the WAV master and the mix before
    mastering. The beat is re-played from its saved project - the MP3 is never touched. what: some of EXPORTS (all of them when empty) and SELLING:
    mp3 = the beat with the user's title and cover, notag = the master without the producer tag, loud = a louder extra. mp3 and loud work without a project."""
    import copy as _copy
    import pro_export as _px
    name = os.path.splitext(os.path.basename(str(beat)))[0]
    want = [w for w in EXPORTS + SELLING if w in (what or EXPORTS)]
    if not want:
        return _finish("ERROR: nothing was picked to export.")
    replay = set(want) & {*EXPORTS, "notag"}                                  # these play the beat again
    gone_ = _composer_missing() if replay else ""
    if gone_:
        return _finish(gone_)
    pj = _load_project(name)
    if not pj and replay:
        return _finish("ERROR: this beat was made before the Mixer existed, so its parts can't be exported. Make a new beat and export that one.")
    src = os.path.join(BEATS_DIR, name + ".mp3")
    src = src if os.path.isfile(src) else ""
    if not src and {"mp3", "loud"} & set(want):
        return _finish("ERROR: The MP3 of this beat isn't in your beats folder any more. Put it back, then export again.")
    pic = _px.cover_file(COVERS_DIR, cover) if cover else ""
    if cover and not pic:
        return _finish("ERROR: The cover picture isn't there any more. Pick it again, then export.")
    title = _px.clean_title(title)
    _STAGE["t_marks"] = [("start", time.time())]
    S, var = (_copy.deepcopy(pj["S"]), dict(pj.get("var") or {})) if pj else (None, {})
    quick = _quick_steps((pj or {}).get("quick"))
    out_dir = os.path.join(BEATS_DIR, "Pro Exports", name)
    tmp = tempfile.mkdtemp(prefix="pro_export_")
    try:
        box = os.path.join(tmp, name)
        os.makedirs(box)
        m_ = re.match(r"(.+?)_(\d+)BPM_([A-G][#b]?m?)(?=_|$)", name)
        info = _px.info(S, name, _comp) if pj else dict({"name": name}, **({"bpm": float(m_.group(2)), "key": m_.group(3), "tag": f"{m_.group(2)}BPM {m_.group(3)}"} if m_ else {"tag": "Remix"}))
        info["title"], info["cover"] = title, bool(pic)
        send = os.path.join(box, _px.SEND)
        if set(want) & set(SELLING):
            os.makedirs(send)
            if pic:
                shutil.copyfile(pic, os.path.join(send, "Cover.jpg"))
        call_ = _px.file_title(title) or _px.file_title(_px.spaced(m_.group(1) if m_ else name))
        call_ = os.path.join(send, f"{call_} - {info['tag']}")
        tags_ = [] if src or not pj else _beat_tags(S.genre, info["key"], info["bpm"], "composed by the studio")
        if "mp3" in want:
            _send_mp3(src, src, call_ + ".mp3", title, pic)
            info["mp3"] = True
        if "midi" in want:
            info["midi"] = _px.write_midi(S, os.path.join(box, "MIDI"), info, _comp, _pretty)
            _tmark("MIDI")
        mw = ""
        if replay - {"midi"}:
            samples = os.path.join(STUDIO_DIR, "samples")
            with GPU_LOCK:
                lib = _slib()
                if lib is not None:
                    lib.ensure_built()
                _mine_words()
                _stop_point()
                out = _comp.render(S, samples, lib, var, FFMPEG, stems="stems" in want)
                _tmark("instruments played")
                _stop_point()
                master_ = {k_: v_ for k_, v_ in out.items() if k_ != "parts"}               # (the master is made from the beat as it was, the changes go on after)
                if quick and replay & {"stems", "mix"}:                       # "darker", "more bass"...: the stems and the mix get them too
                    _quick_parts(out, quick, _px.HEADROOM)
                    info["quick"] = [w_ for x_ in quick for w_ in _quick_words(x_["do"])]
                elif "stems" in want:
                    _fit_parts(out, _px.HEADROOM)
                if "stems" in want:
                    info["stems"] = _px.write_stems(out.pop("parts"), os.path.join(box, "Stems"), info, S, _pretty)
                    _tmark("stems")
                if "mix" in want:
                    _px.wav24(os.path.join(box, f"{info['tag']} - Unmastered mix.wav"), out["mix"] * _px.HEADROOM)
                    info["mix"] = True
                out = None

                def master(song, wav):
                    """The finished beat before it became an MP3, at the level of the MP3."""
                    r_ = _composed_beat(song.genre, "", None, "", None, float(song.duration), 1, "", False,
                                        project={"S": song, "var": var, "name": name, "out": master_, "master_wav": wav, "quick": quick})
                    if not os.path.isfile(wav):
                        raise RuntimeError("the WAV master wasn't made")
                    y_, sr_ = sf.read(wav, dtype="float32", always_2d=True)
                    _px.wav24(wav + ".done.wav", y_ * 10 ** (r_["cut_db"] / 20.0), sr_)
                    return wav + ".done.wav"
                if "master" in want:
                    mw = master(S, os.path.join(tmp, "master_src.wav"))
                    shutil.copyfile(mw, os.path.join(box, f"{info['tag']} - Master.wav"))
                    info["master"] = True
                    _stop_point()
                if "notag" in want:
                    S2 = _copy.copy(S)
                    S2.prefs = dict(getattr(S, "prefs", None) or {}, no_tag=True)
                    clean = master(S2, os.path.join(tmp, "notag_src.wav"))
                    shutil.copyfile(clean, call_ + " (no tag).wav")
                    _send_mp3(clean, src, call_ + " (no tag).mp3", title, pic, tags_)
                    info["notag"] = True
                    _stop_point()
        if "loud" in want:                                                    # from the master when it was just made, else from the MP3
            info["loud"] = _louder(mw or src, call_ + " (louder).mp3", lambda wav, mp3: _send_mp3(wav, src, mp3, title, pic))
            _tmark("louder copy")
        _px.write_readme(os.path.join(box, "Read me.txt"), info)
        _stop_point()
        os.makedirs(os.path.dirname(out_dir), exist_ok=True)
        final = out_dir
        k_ = 2
        while os.path.exists(final):                                          # an earlier export is never overwritten
            final, k_ = f"{out_dir} ({k_})", k_ + 1
        shutil.move(box, final)
        mb = sum(os.path.getsize(os.path.join(r, f)) for r, _d, fs in os.walk(final) for f in fs) / 1048576
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return _finish(f"SUCCESS\nexported: {name}\nexport_folder: {final}\nexport_has: {', '.join(want)}\n"
                   f"export_stems: {len(info.get('stems') or [])}\nexport_mb: {mb:.0f}"
                   + ("\nexport_loud: %.1f LUFS, true peak %.1f dB" % info["loud"] if info.get("loud") else ""))


def _genre_phrase(g: str, root: int, kind: str) -> list:
    """A 2-bar phrase in the genre's own feel: its tempo (felt half-time where the genre counts it that way), its
    scale (minor first where the genre leans minor), a chord, then a small melody. (start s, midi, length s)"""
    P_, D_ = _comp.GENRES[g], _comp.GD.dna(g)
    lo_, hi_ = D_.get("bpm") or P_["bpm"]
    bpm = (lo_ + hi_) / 2.0
    if P_.get("half"):
        bpm /= 2.0
    beat = 60.0 / bpm
    minor = (P_.get("scales") or ["minor"])[0] != "major"
    third, sev = (3, 10) if minor else (4, 11)
    held = kind == "sustain"
    ln = beat * (4.0 if held else 2.0)
    chord = [(0.0, root, ln), (0.0, root + third, ln), (0.0, root + 7, ln)]
    # the melody answers the chord from beat 2, in 8ths (held sounds: in quarters), and ends on the root
    mel = ([(1, 12), (2, sev), (3, 7), (4, third + 12), (5, 12)] if held else
           [(1, 12), (1.5, sev), (2, 7), (2.5, 5), (3, third + 12), (3.5, 12), (4, sev), (4.5, 12)])
    out = chord + [(beat * b, root + iv, beat * (0.95 if held else 0.45)) for b, iv in mel if beat * b < 3.0]
    return [(t, m, d) for t, m, d in out if t + 0.05 < 3.3]


def preview_sound(kind: str, name: str, genre: str = "", inst_=None, out_: str = "", gain_db: float = 0.0) -> str:
    """~1.5 s of any instrument, bass, kit or 808 (the Mixer's play button). Cached in logs/previews.
    With a genre (19 Dec: the picker's preview), an instrument plays a short phrase at that genre's tempo, in its scale."""
    if str(kind) == "extra":                                                 # 20 Dec: an extra's example (the Mixer's ▶)
        k_, _, lv_ = re.sub(r"[^\w-]", "", str(name))[:40].partition("-")
        return extra_preview(k_, lv_, genre)
    kind = str(kind) if str(kind) in ("inst", "bass", "kit", "808") else "inst"
    name = re.sub(r"[^\w-]", "", str(name))[:40]                            # a file name of its own, never a path
    if name.startswith("my_") and inst_ is None:                              # one of his DRUM sounds (20 Dec): its groove
        import my_sounds as ms_
        s_ = ms_.load(os.path.join(STUDIO_DIR, "samples"))["sounds"].get(name) or {}
        if s_.get("type") == "drum":
            return drum_preview(s_.get("part", ""), s_.get("kit", ""), s_.get("recipe") or {}, genre,
                                os.path.join(PREVIEW_DIR, f"drum_{name}_{int(ms_._stamp(os.path.join(STUDIO_DIR, 'samples')))}.wav"))
    g_ = (_comp.genre_of(str(genre or "")) if (_comp is not None and kind == "inst" and genre) else None)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    whistle_ = kind == "inst" and name == "gfunk_whistle" and g_ == "g-funk" and inst_ is None   # 25 Dec: the button plays the whistle the beats play (gfunk_voice.py)
    out = out_ or os.path.join(PREVIEW_DIR, f"{kind}_{name}" + (f"_{re.sub(r'[^a-z]', '', g_)}" if g_ else "") + ("_voice" if whistle_ else "")
                               + (f"_{int(_ins._mine_stamp(os.path.join(STUDIO_DIR, 'samples')))}" if name.startswith("my_") else "") + ".wav")
    if os.path.isfile(out) and inst_ is None:
        return out
    sr = 44100
    buf = np.zeros((int((3.4 if g_ else 1.6) * sr), 2), np.float32)
    samples = os.path.join(STUDIO_DIR, "samples")
    rng = random.Random(1)
    lib = _slib()
    if kind == "kit":
        if lib is None:
            return ""
        beat = 60.0 / 140
        for t, p_, fo, sfx in ((0, "kick", "kick", ""), (beat, "hat", "hat_closed", ""), (beat * 2, "snare", "snare", ""),
                               (beat * 2.5, "kick", "kick", ""), (beat * 3, "hat", "hat_closed", "")):
            y = lib.drum(fo, name, sr, sfx)
            if y is not None:
                _comp._place(buf, np.repeat(np.asarray(y, np.float32)[:, None], 2, 1) * (0.5 if p_ == "hat" else 1.0), t)
    elif kind == "808" or (kind == "bass" and name == "808"):
        y = lib.bass808(name if kind == "808" else "warm", 24, sr) if lib is not None else None
        if y is None:
            return ""
        y = np.asarray(y[:int(1.4 * sr)], np.float32)
        _comp._place(buf, np.repeat(y[:, None], 2, 1), 0.0)
    else:
        inst = inst_ if inst_ is not None else (_ins.get(name, samples, FFMPEG) if _ins is not None else None)
        if inst is None:
            return ""
        lo, hi = inst.range()
        root = 48 if kind == "bass" else 60
        while root < lo:
            root += 12
        while root > hi - 7:
            root -= 12
        if kind == "bass":
            seq = [(0.0, root, 0.5), (0.55, root + 7, 0.35), (0.95, root + 3, 0.55)]
        elif g_:
            seq = _genre_phrase(g_, root, getattr(inst, "kind", "decay"))
        else:
            seq = [(0.0, root, 1.4), (0.0, root + 3, 1.4), (0.0, root + 7, 1.4), (0.55, root + 12, 0.3), (0.9, root + 10, 0.3), (1.2, root + 7, 0.35)]
        if whistle_:                                                          # one voice, in its own place: the tune without the chord
            import gfunk_voice as GFV_
            tune_ = [(t, m + 64 - root, d * 1.9, 0.8) for t, m, d in seq if t > 0]
            for t, y in GFV_.play(tune_, GFV_.design(1)):
                _comp._place(buf, y, t)
            seq = []
        for t, m, d in seq:
            y = inst.render(m, 0.8, d, rng)
            if y is not None:
                _comp._place(buf, y, t)
    pk = float(np.abs(buf).max())
    if pk <= 1e-6:
        return ""
    f = int(0.05 * sr)
    buf[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(out, buf * (0.7 / pk) * min(1.4, 10 ** (gain_db / 20.0)), sr)   # (the Sound editor's Level is heard)
    return out


# ---------------------------------------------------------------- the user's own sounds (19 Dec): Sound editor + imports
def _mine_dir():
    return os.path.join(STUDIO_DIR, "samples", "_mine")


def mine_list() -> dict:
    import my_sounds as ms_
    samples = os.path.join(STUDIO_DIR, "samples")
    d = ms_.load(samples)["sounds"]
    out = []
    lib = _slib()
    for sid, v in d.items():
        sk_ = ms_.kind_of(v)
        if sk_ == "drum":
            plays = ms_.drum_hit(sid, samples, lib) is not None
            base_name = "" if ms_.is_drum_file(v) else f"{str(v.get('kit', '')).replace('_', ' ')} {ms_.PART_NAMES.get(v.get('part'), v.get('part', ''))}"
        elif sk_ == "808":
            plays = ms_.note_808(sid, samples, lib, 24) is not None
            base_name = f"808 {str(v.get('kit', '')).replace('_', ' ')}"
        else:
            plays = _ins.get(sid, samples, FFMPEG) is not None if _ins is not None else False
            base_name = _pretty(v.get("base", "")) if v.get("base") else ""
        out.append({"id": sid, "name": v.get("name") or sid, "type": v.get("type"), "base": v.get("base", ""),
                    "part": v.get("part", ""), "kit": v.get("kit", ""), "skind": sk_,
                    "base_name": base_name, "recipe": v.get("recipe") or {},
                    "kind": v.get("kind", ""), "files": v.get("files", 0), "made": v.get("made", ""), "plays": plays})
    out.sort(key=lambda x: x["name"].lower())
    return {"ok": True, "sounds": out, "sliders": {k: list(v) for k, v in ms_.RECIPE.items()},
            "sliders_by_kind": {k_: {k: list(v) for k, v in R_.items()} for k_, R_ in ms_.SLIDERS.items()},
            "drum_parts": list(ms_.DRUM_PARTS) + ["808"],
            "kits": lib.kits() if lib is not None else [], "flavours808": lib.flavours808() if lib is not None else []}


def _drum_base(base: str):
    """'drum:<part>:<kit>' (the Sound editor starting from a kit's drum, or an 808 flavour) -> (part, kit) or None."""
    import my_sounds as ms_
    m_ = re.fullmatch(r"drum:(\w+):([\w-]{1,40})", str(base or ""))
    if not m_ or (m_.group(1) not in ms_.DRUM_PARTS and m_.group(1) != "808"):
        return None
    return m_.group(1), m_.group(2)


def _drum_there(lib, part: str, kit: str) -> bool:
    """The kit (or 808 flavour, or his own recording) a drum starts from is on this PC."""
    import my_sounds as ms_
    if kit.startswith("my_"):
        return lib is not None and ms_.is_drum_file(ms_.load(os.path.join(STUDIO_DIR, "samples"))["sounds"].get(kit), part)
    return lib is not None and kit in (lib.flavours808() if part == "808" else lib.kits())


def drum_preview(part: str, kit: str, recipe: dict, genre: str = "", out: str = "") -> str:
    """A drum sound in a short groove (~3 s), so it's judged in place: the featured drum (through the recipe) at full
    level, the rest of the same kit quietly around it. An 808: a little bass line with the kit's kick."""
    import my_sounds as ms_
    lib = _slib()
    if lib is None:
        return ""
    sr = 44100
    g_ = _comp.genre_of(str(genre or "")) if (_comp is not None and genre) else None
    bpm = 90.0
    try:
        if g_:
            lo_, hi_ = _comp.GD.dna(g_)["bpm"]
            bpm = float((lo_ + hi_) / 2)
            if bpm > 120:
                bpm /= 2                                                          # trap / drill counted in half time
    except Exception:
        pass
    beat = 60.0 / bpm
    buf = np.zeros((int(8 * beat * sr) + sr, 2), np.float32)
    kind = "808" if part == "808" else "drum"
    ctx_kit = kit if part != "808" and not kit.startswith("my_") else "classic"

    def hit(fo, sfx=""):
        y = lib.drum(fo, ctx_kit, sr, sfx)
        return None if y is None else np.asarray(y, np.float32)
    ctx = {"kick": hit("kick"), "snare": hit("snare"), "hat": hit("hat_closed")}
    plan = []                                                                  # (time in beats, part)
    for bar in (0, 4):
        plan += [(bar + 0, "kick"), (bar + 1.5, "kick"), (bar + 2.5, "kick"), (bar + 1, "snare"), (bar + 3, "snare")]
        plan += [(bar + i * 0.5, "hat") for i in range(8)]
    if part == "808":
        for bar in (0, 4):
            for t_, m_, d_ in ((0, 24 + 9, 1.4), (1.5, 24 + 9, 0.9), (2.5, 24 + 4, 1.4)):
                base_ = ms_.drum_source(lib, "808", kit, recipe, sr, m_)      # (with his Layer, if any)
                if base_ is None:
                    continue
                y = ms_.process_drum(base_, recipe, "808")
                y = y[:int(d_ * beat * sr)].copy()
                f = min(len(y), int(0.02 * sr))
                if f:
                    y[-f:] *= np.linspace(1, 0, f)
                _comp._place(buf, np.repeat(y[:, None], 2, 1) * 0.9, (bar + t_) * beat)
    else:
        tk_ = ms_.drum_hits(os.path.join(STUDIO_DIR, "samples"), lib, part, kit, recipe, sr)   # (with his Layer, if any)
        if not tk_:
            return ""
        r_ = ms_.clean_recipe(recipe, kind)
        if len(tk_) == 1:
            tk_ = ms_.drum_takes(tk_[0], float(r_.get("vary", 0.5)), 3, seed=7, part=part)   # his Hit variation, heard
        feat = {"kick": [0, 1.5, 2.5], "snare": [1, 3], "clap": [1, 3], "hat": [i * 0.5 for i in range(8)],
                "ohat": [0.5, 1.5, 2.5, 3.5], "rim": [0.75, 2.25, 3.5]}[part]
        n_ = 0
        for bar in (0, 4):
            for t_ in feat:
                y_ = tk_[n_ % len(tk_)]
                n_ += 1
                _comp._place(buf, np.repeat(y_[:, None], 2, 1), (bar + t_) * beat)
    for t_, p_ in plan:
        if p_ == part or (part == "clap" and p_ == "snare") or (part == "ohat" and p_ == "hat"):
            continue                                                           # his sound is the one heard there
        y = ctx.get(p_)
        if y is not None:
            _comp._place(buf, np.repeat(y[:, None], 2, 1) * (0.22 if p_ == "hat" else 0.35), t_ * beat)
    pk = float(np.abs(buf).max())
    if pk <= 1e-6:
        return ""
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out = out or os.path.join(PREVIEW_DIR, "drum_preview.wav")
    lvl_ = 10 ** (float(ms_.clean_recipe(recipe, kind).get("level", 0.0)) / 20.0)
    sf.write(out, buf * (0.7 / pk) * min(1.4, lvl_), sr)                       # (the Level slider is heard)
    return out


EXTRA_FEATURED = {"chops": ("chop",), "scratch": ("scratch",), "cowbell": ("cowbell",), "groove": ("rim", "perc")}


def extra_preview(kind: str, level: str = "normal", genre: str = "", out: str = "") -> str:
    """An example of one EXTRA (vocal chops, DJ scratches, cowbell ticks, groove percussion) at a level: 4 bars of a
    hook made by the composer's own drum code with only that extra on - played up front, the kit quietly around it.
    'Off' plays it at Normal, so he can hear what he'd be turning on."""
    if _comp is None or kind not in _comp.EXTRAS:
        return ""
    lv = level if level in ("less", "normal", "more") else "normal"
    g = _comp.genre_of(str(genre or "")) or (_comp.EXTRA_HOME[kind] or ("phonk",))[0]
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out = out or os.path.join(PREVIEW_DIR, f"extra_{kind}_{lv}_{re.sub(r'[^a-z]', '', g)}.wav")
    if os.path.isfile(out):
        return out
    lib = _slib()
    if lib is None:
        return ""
    sr = _comp.SR
    P = _comp.GENRES[g]
    lo_, hi_ = _comp.GD.dna(g).get("bpm") or P["bpm"]
    bar_s = 240.0 / ((lo_ + hi_) / 2.0)
    xl = {k: "off" for k in _comp.EXTRAS}
    xl[kind] = lv
    feat = EXTRA_FEATURED[kind]
    hits = []
    for sd in range(40):                                                      # a take where the extra is heard (scratches are by chance)
        rng = random.Random(sd)
        plan = _comp.drum_plan(P["drums"], random.Random(sd + 100))
        hits = [(b * bar_s + s48 * bar_s / 48, p_, v_) for b in range(4)
                for p_, s48, v_ in _comp.drum_bar(P["drums"], rng, plan, b, b, 4, "hook1", 2, genre=g, extras=xl)]
        if any(p_ in feat for _, p_, _ in hits):
            break
    if not any(p_ in feat for _, p_, _ in hits):
        return ""
    samples = os.path.join(STUDIO_DIR, "samples")
    smp = {p_: lib.drum(fo_, "classic", sr, sfx_) for p_, (fo_, sfx_) in
           {"kick": ("kick", ""), "snare": ("snare", ""), "clap": ("clap", "_layered"), "hat": ("hat_closed", ""),
            "ohat": ("hat_open", ""), "rim": ("rim", "")}.items()}
    rng = random.Random(3)
    chops, scr, cow, hp = [], [], None, []
    if kind == "chops":                                                       # the same chops a beat uses: the choir, cut short
        ch_ = _ins.get("choir_aah", samples, FFMPEG) or _ins.get("choir", samples, FFMPEG)
        if ch_ is not None:
            for m_ in (49, 52, 56):
                y_ = ch_.render(m_, 0.8, 0.16, rng)
                if y_ is not None:
                    y_ = y_.mean(axis=1)[: int(0.2 * sr)].copy()
                    y_ *= np.exp(-np.arange(len(y_)) / (0.07 * sr))
                    chops.append(y_ / (np.abs(y_).max() + 1e-9))
    if kind == "scratch":
        try:
            scr = [_ins.scratch(rng.uniform(0.35, 0.6), rng) for _ in range(3)]
        except Exception:
            scr = []
    if kind == "cowbell":
        import glob
        cw = sorted(glob.glob(os.path.join(samples, "_packs", "VSCO2_CE", "*", "Percussion", "Cowbell1_Hit_v3*")))
        cow = _ins._decode(cw[0], FFMPEG).mean(axis=1) if cw else None
    if kind == "groove":
        try:
            k_ = {"r&b": "shaker", "g-funk": "tambourine", "boom bap": "tambourine", "lo-fi": "shaker",
                  "hip hop": "tambourine", "pop": "tambourine"}.get(g, "conga")
            hp = _ins.hand_perc(k_, samples, FFMPEG) or []
        except Exception:
            hp = []
    buf = np.zeros((int(4 * bar_s * sr) + sr, 2), np.float32)
    gain = {"kick": 0.85, "snare": 1.0, "clap": 0.9, "hat": 0.52, "ohat": 0.4, "rim": 0.42, "perc": 0.35, "crash": 0.4,
            "cowbell": 0.25, "scratch": 0.35, "chop": 0.5}
    pan = {"hat": 0.18, "ohat": -0.15, "perc": 0.3, "rim": -0.2, "scratch": 0.25, "chop": -0.2}
    n_, heard = 0, 0
    for t_, p_, v_ in hits:
        x = {"chop": chops[n_ % len(chops)] if chops else None, "scratch": scr[n_ % len(scr)] if scr else None,
             "cowbell": cow, "perc": hp[n_ % len(hp)] if hp else smp.get("rim")}.get(p_, smp.get(p_))
        if p_ in feat:
            n_ += 1
        if x is None:
            continue
        x = np.asarray(x, np.float32).copy()
        if p_ in ("hat", "ohat"):
            x = x[: int((0.12 if p_ == "hat" else 0.45) * sr)]
            x *= np.exp(-np.arange(len(x)) / ((0.035 if p_ == "hat" else 0.18) * sr))
        a_ = min(len(x), int(0.0015 * sr))
        x[:a_] *= np.linspace(0, 1, a_)
        heard += p_ in feat
        lvl = gain.get(p_, 0.4) * (1.6 if p_ in feat else 0.45)               # the extra up front, the kit around it
        _comp._place(buf, np.repeat((x * v_ * lvl)[:, None], 2, 1), t_, pan.get(p_, 0.0))
    pk = float(np.abs(buf).max())
    if pk <= 1e-6 or not heard:                                               # its sound isn't installed: no example (not a bare kit)
        return ""
    sf.write(out, buf * (0.7 / pk), sr)
    return out


EDIT_EXTRAS = {"chops": "chop", "scratch": "scratch", "cowbell": "cowbell"}   # extras a finished beat can still change


def mine_preview(base: str, recipe: dict, genre: str = "") -> str:
    """The Sound editor's live preview: the base sound through the recipe (not saved), a short phrase."""
    import glob
    import hashlib
    import json
    import my_sounds as ms_
    samples = os.path.join(STUDIO_DIR, "samples")
    db_ = _drum_base(base)
    if db_:                                                                   # a drum / an 808 (20 Dec)
        part_, kit_ = db_
        lib_ = _slib()
        if not _drum_there(lib_, part_, kit_):
            return ""
        kind_ = "808" if part_ == "808" else "drum"
        r = ms_.clean_recipe(recipe, kind_)
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        own_ = [ms_._stamp(samples)] if kit_.startswith("my_") else []        # (another sound may have had this id before)
        h = hashlib.sha1(json.dumps([part_, kit_, r, genre] + own_, sort_keys=True).encode()).hexdigest()[:12]
        out = os.path.join(PREVIEW_DIR, f"edit_{h}.wav")
        if os.path.isfile(out):
            return out
        for old in sorted(glob.glob(os.path.join(PREVIEW_DIR, "edit_*.wav")), key=os.path.getmtime)[:-40]:
            try:
                os.remove(old)                                                # only our own preview cache
            except OSError:
                pass
        return drum_preview(part_, kit_, r, genre, out)
    base = re.sub(r"[^\w-]", "", str(base))[:40]
    b = _ins.get(base, samples, FFMPEG) if _ins is not None else None
    if b is None:
        return ""
    r = ms_.clean_recipe(recipe)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    h = hashlib.sha1(json.dumps([base, r, genre], sort_keys=True).encode()).hexdigest()[:12]
    out = os.path.join(PREVIEW_DIR, f"edit_{h}.wav")
    if os.path.isfile(out):
        return out
    for old in sorted(glob.glob(os.path.join(PREVIEW_DIR, "edit_*.wav")), key=os.path.getmtime)[:-40]:
        try:
            os.remove(old)                                                    # only our own preview cache
        except OSError:
            pass
    return preview_sound("inst", base, genre or "trap", inst_=ms_.Variant(b, r), out_=out, gain_db=r.get("level", 0.0))


def _reserve_names(ms_):
    try:
        import genre_instruments as gi_
        ms_.RESERVED = {str(v).strip().lower() for v in gi_.NAMES.values()} | {str(k).lower() for k in getattr(_comp, "WORDS", {})}
    except Exception:
        pass


def mine_save(base: str, name: str, recipe: dict, sid: str = "") -> dict:
    import my_sounds as ms_
    _reserve_names(ms_)
    samples = os.path.join(STUDIO_DIR, "samples")
    db_ = _drum_base(base)
    if db_:                                                                   # a drum / an 808 of his own (20 Dec)
        part_, kit_ = db_
        lib = _slib()
        ok_ = _drum_there(lib, part_, kit_)                                   # a real kit / 808 (the library would quietly
        ok_ = ok_ and (lib.bass808(kit_, 24, 44100) is not None if part_ == "808"
                       else kit_.startswith("my_") or lib.drum(ms_.DRUM_PARTS[part_][0], kit_, 44100, ms_.DRUM_PARTS[part_][1]) is not None)   # use 'classic')
        if not ok_:
            return {"ok": False, "why": "pick one of the studio's drums to start from"}
        recipe = dict(recipe or {})
        if recipe.get("layer_kit") and recipe["layer_kit"] not in (lib.flavours808() if part_ == "808" else lib.kits()):
            recipe.pop("layer_kit", None)                                     # a layer must be one of the studio's kits too
        return ms_.save_drum(samples, part_, kit_, name, recipe, sid=str(sid or ""))
    base = re.sub(r"[^\w-]", "", str(base))[:40]
    if base.startswith("my_") or _ins is None or _ins.get(base, samples, FFMPEG) is None:
        return {"ok": False, "why": "pick one of the studio's sounds to start from"}
    return ms_.save_variant(samples, base, name, recipe, sid=str(sid or ""))


def mine_upload(tok: str, fname: str, data: bytes) -> dict:
    """One file of an import, into _mine/_incoming/<tok>/ (the browser sends them one by one)."""
    tok = re.sub(r"[^a-z0-9]", "", str(tok).lower())[:24]
    fn = os.path.basename(str(fname).replace("\\", "/"))
    fn = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", fn)[:120]
    if not tok or not fn.lower().endswith(("wav", "flac", "ogg", "mp3", "aif", "aiff", "m4a")):
        return {"ok": False, "why": "not an audio file"}
    d = os.path.join(_mine_dir(), "_incoming", tok)
    os.makedirs(d, exist_ok=True)
    if len(os.listdir(d)) >= 128:
        return {"ok": False, "why": "128 files at most"}
    with open(os.path.join(d, fn), "wb") as fh:
        fh.write(data)
    return {"ok": True}


def mine_guess(fname: str, data: bytes) -> dict:
    """Which drum a file he just picked probably is ("" = an instrument), so that button is lit already. Nothing is kept."""
    import my_sounds as ms_
    fn = os.path.basename(str(fname).replace("\\", "/"))[:120]
    ext = os.path.splitext(fn)[1].lower()
    if ext not in ms_.AUDIO_EXT:
        return {"ok": False, "why": "not an audio file"}
    x = None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        p = os.path.join(d, "sound" + ext)
        with open(p, "wb") as fh:
            fh.write(data)
        x, why = ms_._decoded(p, lambda f: _ins._decode(f, FFMPEG))
    part = "" if why else ms_.guess_drum(fn, x)
    if part and _ins.parse_note(fn)[0] is not None and not ms_.guess_drum(fn):   # C4.wav: a note, whatever it sounds like
        part = ""
    return {"ok": True, "part": part}


def mine_import(tok: str, name: str, kind: str = "auto") -> dict:
    """kind: how an instrument's notes end (auto / decay / sustain), or the drum the files are (kick, snare ...)."""
    import my_sounds as ms_
    _reserve_names(ms_)
    samples = os.path.join(STUDIO_DIR, "samples")
    tok = re.sub(r"[^a-z0-9]", "", str(tok).lower())[:24]
    d = os.path.join(_mine_dir(), "_incoming", tok)
    if not tok or not os.path.isdir(d):
        return {"ok": False, "why": "no files arrived"}
    paths = sorted(os.path.join(d, f) for f in os.listdir(d))
    try:
        if kind in ms_.DRUM_PARTS:
            import in_place
            lib, (fo_, sfx_) = _slib(), ms_.DRUM_PARTS[kind]
            kits_ = [lib.drum(fo_, k_, 44100, sfx_) for k_ in lib.kits()] if lib is not None else []
            return ms_.import_drum(samples, paths, name, kind, lambda p: _ins._decode(p, FFMPEG),
                                   lambda x: in_place.strength(x, _comp._k_weight), [k_ for k_ in kits_ if k_ is not None])
        rep = ms_.import_files(samples, paths, name, kind, measure=_ins.measure_midi,
                               decode=lambda p: _ins._decode(p, FFMPEG), parse=_ins.parse_note)
    finally:
        shutil.rmtree(d, ignore_errors=True)                                  # the copies we were sent (his originals stay where they are)
    return rep


def mine_remove(sid: str) -> dict:
    import my_sounds as ms_
    return ms_.remove(os.path.join(STUDIO_DIR, "samples"), re.sub(r"[^\w]", "", str(sid))[:60])


def mine_rename(sid: str, name: str) -> dict:
    import my_sounds as ms_
    _reserve_names(ms_)
    return ms_.rename(os.path.join(STUDIO_DIR, "samples"), re.sub(r"[^\w]", "", str(sid))[:60], name)
