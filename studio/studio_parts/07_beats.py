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
        return _finish(f"ERROR: {e}")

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
        step("Request", f'"{req_[:300]}"')
    link_ = any(x_.startswith(("the link", "the linked song")) for x_ in rs_)
    step("Researcher", ("studied the link and the genre - see THE RESEARCHER" if link_ else
                        f"nothing new to look up - the {g} DNA from the stored research"))
    plan_ = [f"{((getattr(S, 'design', None) or {}).get('style') or '') + ' - ' if (getattr(S, 'design', None) or {}).get('style') else ''}{g} at {S.bpm:g} BPM in {S.key}"]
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
    final_mp3_ = ""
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
        stl_n = (getattr(S, "design", None) or {}).get("style") or ""
        part_ = {"uk drill": "UKDrill", "ny drill": "NYDrill", "pluggnb": "PluggnB"}.get(stl_n) or _genre_file_part(stl_n or g) or "Beat"
        n_h_ = sum(1 for n_, _b, _n in S.sections if n_.startswith("hook"))
        final_name = (f"{part_}_{bpm_t}BPM_{_short_key(key_txt)}"
                      + (f"_Hook1@{h1}s_Hook2@{h2}s" if n_h_ >= 2 else (f"_Hook1@{h1}s" if n_h_ == 1 else "_NoHook")))
        if project:                                                           # an edit: the original's name + _mix
            final_name = re.sub(r"(_mix(_\d{6})?)+$", "", project["name"]) + "_mix"
        final_mp3 = final_mp3_ = _unique_path(os.path.join(work if (project or {}).get("master_wav") else BEATS_DIR, f"{final_name}.mp3"))
        final_name = os.path.splitext(os.path.basename(final_mp3))[0]
        desc = _comp.describe(S, best["used"])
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
        _ADAPT["even_db"] = float(getattr(S, "even_db", 0.0) or 0.0)          # version 46: a quiet pop mix reaches the master at the usual level (twice.py)
        import twice as TWICE_
        _ADAPT["wide_aim"], _ADAPT["forward"] = TWICE_.wide_aim(S), TWICE_.FORWARD
        _ADAPT["bass_top"] = _bass_top(S)                                     # version 43: the bass keeps its strings and its growl
        import tuning as TUNE_
        with TUNE_.as_of((getattr(S, "replay", None) or {}).get("variety") or 1):
            _ADAPT["bass_room"] = float(TUNE_.get("mix.bass_room_db", (getattr(S, "design", None) or {}).get("style"), S.genre)) if TUNE_.now() >= 34 else 3.0   # (a pop beat on an 808 stayed at 76% bass, aim 56%)
        _ADAPT["sub_hit"] = (getattr(S, "oneoff", None) or {}).get("sub")
        _ADAPT["genre"], _ADAPT["bpm"] = S.genre, float(S.bpm)   # the master's hook move depends on the genre (smooth ones glide)
        _PRE_STEMS[raw] = best["stems"]
        if (project or {}).get("master_wav"):
            _ADAPT["master_wav"] = project["master_wav"]
        _stop_point()
        # his rule may leave one hook or none: no hook processing where there is no hook
        stem_and_master(raw, final_mp3, meta_args, hooks=(h1, h2) if n_h_ >= 1 else None, bpm=bpm_t, tone=tone)
        _tmark("mastering")
        _stop_point()
        if (project or {}).get("master_wav"):                                 # Pro export: only the master was wanted
            return {"master_wav": project["master_wav"], "cut_db": float(_ADAPT.get("master_cut") or 0.0)}
        if KEEP_STEMS:                                                        # the user's setting (off by default)
            try:
                _STAGE["stems"] = _export_beat_stems(best["stems"], final_mp3)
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
        if follow and follow.get("layout"):                                   # his choice: the song's own hook places
            chk["follow_hooks"] = True
        dna_ = [(o_, r_.replace("genre DNA - ", "")) for o_, r_ in getattr(S, "checks", []) if r_.startswith("genre DNA")]
        chk["dna"] = {"genre": g, "style": (getattr(S, "design", None) or {}).get("style") or "", "ok": sum(1 for o_, _ in dna_ if o_), "n": len(dna_),
                      "missing": [r_ for o_, r_ in dna_ if not o_], "passed": [r_ for o_, r_ in dna_ if o_]}
        if _cr is not None:
            _cr._STATE["composed"] = True
            _cr._STATE["style"] = chk["dna"]["style"]
            _cr._STATE["quality_used"] = False
            _cr._STATE["level_lo"] = -15.5 if _ADAPT.get("calm") else _genre_level_lo(g)
            try:   # what the user set on purpose in the Mixer is judged as his choice, not a fault
                _cr._STATE["user_choices"] = _comp.user_choices(S)
                if _ADAPT.get("calm"):   # his rule of 23 Dec: hooks fuller, not louder - a small step is right, not a fault
                    _cr._STATE["user_choices"] = dict({"flat_hooks": "on purpose: hooks stay level so a voice fits"}, **_cr._STATE["user_choices"])
                if g in ("lo-fi", "r&b"):                                     # 23 Dec: judged "flat" for not being exciting - these genres are calm
                    _cr._STATE["user_choices"].setdefault("energy", f"on purpose: {g} is calm")
                _cr._STATE["outside"] = [_pretty(x) for x in _comp.outside_instruments(S)]   # the drift note (19 Dec)
                _cr._STATE["outside_who"] = "the song's" if like else "your"   # a beat like a song: the song chose them
                import my_sounds as ms_                                       # + his own drums / 808 (20 Dec)
                nm_ = ms_.names(os.path.join(STUDIO_DIR, "samples"))
                _cr._STATE["outside"] += [f"{nm_.get(i_, i_)} ({ms_.PART_NAMES.get(p_, p_)})"
                                          for p_, i_ in (getattr(S, "own_drums", None) or {}).items()]
            except Exception as e:
                _cr._STATE["user_choices"] = {}
                _cr._STATE["outside"] = []
                _warn(f"Mixer choices not passed to the judge ({str(e)[-60:]})")
        ev = _evaluate(final_mp3, chk, "beat", g, "")   # his Mixer choices stay with the judges until the team has listened
        _stop_point()
        # MooNxShaDoOW 17 Dec: Head of Quality matched his ears best (+0.95) but composed beats never got one - now they do
        for k_ in ("take_body_cl", "beat_body_cl", "control_body_cl", "aes_take", "aes_beat_path"):
            _STAGE.pop(k_, None)   # those belong to AI takes (a stale value would fake a clarity loss)
        try:
            core_ = [d["name"] for d in (_genre_instruments(g) or [])][:6]
            core_ = _in_lineup(core_, list((getattr(S, "inst", None) or {}).values()))[:4]   # only what this beat plays
            sp_ = _specialists(final_mp3, "beat", ev, core=core_, genre=g, plays=_plays(S, core_),
                              lineup=[i_ for p_, i_ in (getattr(S, "inst", None) or {}).items() if i_ and S.notes.get(p_)])
        except Exception as e:
            sp_ = {}
            _warn(f"specialists skipped ({str(e)[-60:]})")
        finally:
            if _cr is not None:
                _cr._STATE.pop("user_choices", None)
                _cr._STATE.pop("level_lo", None)
        _tmark("team listen")
        _stop_point()                                                         # the last one: from here on the beat is finished and stays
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
            + ([f"hook 1: {_mmss(h1)} (start singing the hook here)"] if n_h_ >= 1 else ["hooks: none (your song rule)"]) \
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
        if ref_note:
            lines.append(ref_note)
        if tag_note:
            lines.append(tag_note)
        if fx_:
            lines.append("DJ touches: " + ", ".join(fx_))
        if getattr(S, "rules", None):
            lines.append("your song rules: " + ", ".join(f"{k_} {v_}" for k_, v_ in S.rules.items()))
        if getattr(S, "mix_used", None):
            lines.append("your mixer: " + ", ".join(f"{k_} {v_ if v_ == 'muted' else ('%+g dB' % v_)}" for k_, v_ in S.mix_used.items()))
        if project and project.get("note"):
            lines.append(project["note"])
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
                     _comp.PRODUCER_KNOWLEDGE]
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
        _save_project(final_name, S, var, sp_.get("grade"))
        return {"file": final_mp3, "chk": chk, "ev": ev, "text": "\n".join(lines), "bpm": bpm_t, "key": key_txt}
    except _Cancelled:                                                        # stopped after its MP3 was written: an unfinished beat isn't kept
        try:
            if final_mp3_ and os.path.isfile(final_mp3_):
                os.remove(final_mp3_)
        except OSError:
            pass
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
    quality: "best" ONLY when the user asks for best / high / max quality, "HQ" or "take your time" - the full model with
    50 steps: cleaner and closer to the reference, about 3-5x slower. Empty = fast (default).
    auditions: raw takes the studio tries before mixing, keeping the one the critic likes best (default 3 fast / 2 best
    quality; 1 = no auditions, "quick"). dj_fx: false = no riser / impact / filter sweeps ("no effects")."""
    _CUR_JOB.id = getattr(_CUR_JOB, "id", 0) or _JOB["id"]
    _WARNINGS.clear()
    _QUALITY["on"] = bool(re.search(r"(?i)best|high|max|hq|slow|full|quality", str(quality or "")))
    best_q_ = bool(_QUALITY["on"])                                            # 23 Dec: "Best quality" = the team plays 3 of its drafts, his ears pick
    if _QUALITY["on"] and not _quality_model():
        _QUALITY["on"] = False
        if not _comp.genre_of(f"{genre} {prompt_tags}"):                      # (the old AI engine's full model: not needed for a composed beat)
            _warn(f"best quality needs the full model - double-click {os.path.join(STUDIO_DIR, 'add_best_quality.bat')} once; made it in fast mode")
    _prune_cache()
    prompt_tags = _first_filled(prompt_tags, instruments, style) or genre
    reference_audio_path = _first_filled(reference_audio_path, reference)
    tmp_files = []   # temp files of every take, removed at the end even after an error
    try:
        bad_ = _folder_trouble()
        if bad_:
            return _finish(bad_)
        tags_str = prompt_tags if isinstance(prompt_tags, str) else " ".join(map(str, prompt_tags))
        # ---- THE STUDIO COMPOSES (default for its genres): real instruments, no AI audio. The AI engine is used only
        # for genres the composer doesn't play yet, a note-locked remake of a song (Mode 2A) or "AI version".
        comp_g = _comp.genre_of(f"{genre} {tags_str} {style if isinstance(style, str) else ''}") if _comp is not None else None
        lock_ = bool(str(melody_strength).strip()) and float(melody_strength or 0) >= 0.58
        want_ai = bool(re.search(r"(?i)\bai\b|ai version|old engine|ace[- ]?step", f"{quality} {tags_str}"))
        # several genres in one request ('3 beats: drill, phonk, r&b'): each one composed too, when the composer plays all
        # of them (MooNxShaDoOW 17 Dec: they went to the old AI engine - slower and not our instruments)
        tg_comp = [g_c for g_c in ([_comp.genre_of(str(g_)) for g_ in (take_genres or [])] if _comp is not None else []) if g_c]
        multi_c = len(tg_comp) >= 2
        # MooNxShaDoOW 17 Dec, "ace out": the old AI engine is retired - EVERY beat is composed with the studio's real instruments
        # 19 Dec: 'follow it closely' with a link = the song's chord loop + layout (never its melody) - no AI engine needed
        retired_note = ("the old AI engine is retired - a link only gives the tempo and key, the melody is never copied"
                        if (want_ai or (lock_ and not reference_audio_path)) else "")
        if retired_note:
            _warn(retired_note)
        if not comp_g and not multi_c and len(tg_comp) == 1:
            comp_g = tg_comp[0]
        ref_src_, ref_title_ = "", ""
        if reference_audio_path and _comp is not None:   # the linked song is downloaded ONCE for the genre + the measuring
            _STAGE["pre_marks"] = [("start", time.time())]
            try:
                ref_src_ = resolve_audio(reference_audio_path)
                ref_title_ = os.path.basename(str(reference_audio_path)) if ref_src_ else ""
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
                ask_ = "" if YT_BLOCKED_ASK in why_ or "MP3 file" in why_ else "\nWhat you can do: " + YT_BLOCKED_ASK
                return _finish("ERROR: Nothing was made - the song you linked couldn't be downloaded, and the beat has to follow it "
                               "(the team doesn't make a generic genre beat instead).\n"
                               f"Why: {why_[:400]}{ask_}")
        if not comp_g and not multi_c and reference_audio_path:
            try:   # no genre named: the linked song's own genre, if the studio plays it
                det_, _ln = _genre_from_song(ref_src_ or reference_audio_path, ref_title_ if ref_src_ else "")
                if _STAGE.get("pre_marks"):
                    _STAGE["pre_marks"].append(("song's genre", time.time()))
                comp_g = _comp.genre_of(str(det_))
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
        if _comp is not None:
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
                        src_, title_ = (resolve_audio(reference_audio_path), os.path.basename(str(reference_audio_path))) \
                            if resolve_audio(reference_audio_path) else _download_yt_audio(q_)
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
        tags_str = prompt_tags if isinstance(prompt_tags, str) else " ".join(map(str, prompt_tags))
        genre_part = _name_part(genre, "", 24) if str(genre).strip() and len(str(genre)) <= 24 else ""
        genre_part = genre_part or _guess_genre(f"{genre} {tags_str} {inspiration_source}") or "Beat"
        strength = float(melody_strength) if str(melody_strength).strip() else 0.0
        bpm_val = float(bpm) if bpm not in (None, "") else None
        key_val = str(musical_key).strip()
        dur = max(120, _clamp_dur(float(duration_sec) if str(duration_sec).strip() else 210))  # MooNxShaDoOW's 3:30 format
        guide_ = None
        _GUIDE.pop("novox", None)
        if not reference_audio_path and str(genre_guide).lower() not in ("false", "0", "no", "off") and not take_genres:
            try:   # no link: a real song of the genre guides the beat - the team replicates the genre's best
                guide_ = _pick_genre_guide(f"{genre} {tags_str}", dur)
            except Exception as e:
                _warn(f"genre guide skipped ({str(e)[-60:]})")
            if guide_:
                reference_audio_path = guide_[1]
                try:   # the guide WITHOUT its singer: a voice reworked into 'an instrument' warps the melody every second
                    with GPU_LOCK:
                        reference_audio_path = _guide_instrumental(guide_[1])
                except Exception as e:
                    _warn(f"guide's vocals not removed ({str(e)[-60:]}) - used the full song")
                if strength <= 0.0:
                    strength = GUIDE_STRENGTH
                _RESEARCH.setdefault("notes", []).append(
                    f"no link - guided by '{guide_[0]}' from the {guide_[2]} library (its sound and groove, not its notes; "
                    "nothing to set - it's automatic)")
        _GUIDE["on"] = bool(guide_)
        _GUIDE["label"] = f"the {guide_[2]} guide song '{guide_[0]}'" if guide_ else ""
        seed_val = _parse_seed(seed)

        ref_title = ""
        ref_path = resolve_audio(reference_audio_path)
        ref_full, ref_mode = ref_path, ""
        if reference_audio_path and not ref_path:
            # A YouTube link or '<Artist> - <Song>' was given instead of a file: fetch + analyze it here.
            q = _pick_query(reference_audio_path)
            if not q:
                return _finish("ERROR: reference_audio_path is not a file, link or song name: " + str(reference_audio_path))
            src, ref_title = _download_yt_audio(q)
            with GPU_LOCK:
                a = _build_clean_ref_and_analyze(src)
            ref_path = a["reference_audio_path"]
            if strength <= 0.0:
                strength = LINK_STRENGTH
            ref_full = ref_path
            if strength >= 0.7 and a.get("melody_ref"):
                ref_path = a["melody_ref"]      # locked: follow the notes, let the genre decide the drums
                ref_mode = "melody + chords + bass (original drums left out so the genre's own groove is used)"
            if strength >= 0.58:   # syncing notes only works at the original tempo and key
                if bpm_val and abs(bpm_val - a["bpm"]) > 2:
                    _warn(f"bpm {bpm_val:g} replaced by the reference's {a['bpm']} so the notes stay in sync")
                bpm_val, key_val = a["bpm"], a["musical_key"]
            else:
                bpm_val = bpm_val or a["bpm"]
                key_val = key_val or a["musical_key"]
        elif ref_path and "_pure_beat_ref" not in ref_path:
            # Local song file: analyze it and use its clean (vocal-free) guide.
            with GPU_LOCK:
                a = _build_clean_ref_and_analyze(ref_path)
            ref_path = a["reference_audio_path"]
            ref_title = re.sub(r"(?i)\s*([\(\[]\s*\d{1,2}\s*[\)\]]|-\s*copy)\s*$", "",
                               os.path.splitext(os.path.basename(str(reference_audio_path)))[0]).strip()   # 'Song (1).mp3' = 'Song'
            if strength <= 0.0:
                strength = LINK_STRENGTH
            ref_full = ref_path
            if strength >= 0.7 and a.get("melody_ref"):
                ref_path = a["melody_ref"]      # locked: follow the notes, let the genre decide the drums
                ref_mode = "melody + chords + bass (original drums left out so the genre's own groove is used)"
            if strength >= 0.58:
                if bpm_val and abs(bpm_val - a["bpm"]) > 2:
                    _warn(f"bpm {bpm_val:g} replaced by the reference's {a['bpm']} so the notes stay in sync")
                bpm_val, key_val = a["bpm"], a["musical_key"]
            else:
                bpm_val = bpm_val or a["bpm"]
                key_val = key_val or a["musical_key"]
        detected_line = ""
        genre_guessed = False
        if ref_path and not take_genres and not _genres_in_text(f"{genre} {tags_str}"):
            det, how = _detect_genre(ref_title, ref_full, str(reference_audio_path or ""))   # + what the internet says
            if det:
                genre = det
                genre_part = _genre_file_part(det) or genre_part
                detected_line = f"detected_genre: {det} ({how})\n"
                genre_guessed = True
        bpm_val = bpm_val or _style_bpm(genre, prompt_tags)
        key_val = key_val or random.choice(DEFAULT_KEYS)
        bpm_int = int(round(bpm_val))
        short_key = _short_key(key_val)
        if ref_path and os.path.exists(str(ref_path)):
            try:   # a guide shorter than the beat would cut the beat short (a cover follows its guide's length)
                rl_ = float(librosa.get_duration(path=ref_path))
                if rl_ < float(dur) - 3:
                    ref_path = _extend_guide(ref_path, float(dur), float(bpm_val))
                    tmp_files.append(ref_path)
                    _RESEARCH.setdefault("notes", []).append(
                        f"the guide song is {int(rl_) // 60}:{int(rl_) % 60:02d} - extended to {int(dur) // 60}:{int(dur) % 60:02d} "
                        "(your 3:30 format) by continuing from its middle with a smooth crossfade")
            except Exception as e:
                _warn(f"couldn't extend the guide to {int(dur)}s ({str(e)[-60:]})")

        n_takes = max(1, min(3, int(float(takes)) if str(takes).strip() else 1))
        tag_text = prompt_tags if isinstance(prompt_tags, str) else ", ".join(map(str, prompt_tags))
        tg = take_genres if isinstance(take_genres, list) else re.split(r"\s*(?:,|/|\band\b|;)\s*", str(take_genres or ""))
        tg = [str(x).strip() for x in tg if str(x).strip()][:3]
        if len(tg) >= 2:
            n_takes = len(tg)
        user_bpm = bool(bpm not in (None, "") or ref_path)
        try:
            vb = int(float(verse_bars)) if str(verse_bars).strip() else None
        except ValueError:
            vb = None

        ref_family = ""
        # only compare families when the USER named a genre - a genre found from the link itself IS the link's genre
        if ref_path and strength >= 0.6 and not genre_guessed and (len(tg) >= 2 or _genres_in_text(f"{genre} {tags_str}")):
            rg, _how = _detect_genre(ref_title, ref_full, str(reference_audio_path or ""))   # same sources as the first check
            fam = {g["name"]: g["family"] for g in _gs.GENRES}
            ref_family = fam.get(rg.split(" ")[0] if rg else "", "") or next((fam[n] for n in fam if rg.startswith(n)), "")
        eased = []

        def _take_strength(t):
            """A different-family genre ('rock' from a hip-hop song) needs room: ease the note lock to 0.55
            so the melody/chords stay but the new genre's sound comes through."""
            if not ref_family or strength < 0.6:
                return strength
            g = tg[t] if len(tg) >= 2 else genre
            fams = {_gs_fam(n) for n in _genres_in_text(str(g))}
            if fams and ref_family not in fams:
                if str(g) not in eased:
                    eased.append(str(g))
                return 0.55
            return strength

        def _double_time(g_name, tags_t, b):
            """A song measured at 78 BPM in a genre that lives at 140-160 (drill, rage, trap) is the same groove
            counted at half speed -> use 156 for the model and the file name (lyrics are still counted at 78)."""
            prof = _style_match(f"{g_name} {tags_t}")
            typical = [bb for _, bb, r, _f in prof if r]
            if typical and b * 1.6 <= typical[0] and b * 2 <= 180:
                return int(round(b * 2))
            return b

        def _take_style(t):
            """(genre, tags, file-name part, bpm) for take t - its own genre when take_genres is used."""
            if len(tg) < 2:
                return genre, tag_text, genre_part, _double_time(genre, tag_text, bpm_int)
            g = tg[t]
            others = [o for o in tg if o.lower() != g.lower()]
            tags_t = tag_text
            for o in others + tg:   # drop the genre words; the take's own genre goes in front via the caption
                tags_t = re.sub(rf"(?i)\b{re.escape(o)}\b", "", tags_t)
            tags_t = re.sub(r"\s*,\s*(,\s*)+", ", ", tags_t).strip(" ,")
            b = bpm_int if user_bpm else int(round(_style_bpm(g, tags_t)))
            return g, tags_t, (_genre_file_part(g) or _name_part(g, "Beat", 24)), _double_time(g, tags_t, b)
        use_a2a = bool(ref_path and strength > 0.0)
        ref_prof = {}
        _REF_CLAMP["note"] = ""
        if ref_full and os.path.exists(ref_full):
            try:
                ref_prof = _release_safe(_tc.mix_profile(ref_full, FFMPEG))
                _remember_release_curve(ref_full)
            except Exception as e:
                _warn(f"reference mix profile skipped ({str(e)[-60:]})")
            if _cr is not None:
                pass   # a linked song is a reference for THIS beat - not proof MooNxShaDoOW likes it (no taste learning)

        def _ref_for_take(t):
            """The reference's sound only guides takes in the reference's own genre family (not 'rock from a trap song')."""
            return ref_prof if (ref_prof and _take_strength(t) == strength) else {}
        results = []
        _SLIB.pop("variant", None)   # a new beat gets its own signature-kit variant (all takes of it share one)
        genre_hint = f"{genre} {tag_text}"   # includes a detected genre when the user gave only a link
        remakes = {"left": 1 if _QUALITY["on"] else AUTO_REMAKE_MAX}   # best quality: at most 1 remake (GPU time/heat)

        def _model_bpm(genre_t, tags_t, bpm_t):
            """Hip-hop between 105 and 135 BPM is felt at HALF speed (trap at 123 = 61.5 half-time). Telling the
            model '123' makes it drift into a house four-on-the-floor; tell it the half-time tempo instead."""
            fams = {f for _, _, _, f in _style_match(f"{genre_t} {tags_t}")}
            if "hiphop" in fams and "electronic" not in fams and 105 <= bpm_t <= 135:
                return round(bpm_t / 2.0, 1)
            return bpm_t

        plan_text = [[]]
        res_card = [""]

        def make_one(t, retry=False, lock_boost=0.0):
            res_card[0] = ""
            _STAGE.clear()
            _STAGE["t_start"] = time.time()
            _STAGE["t_marks"] = [("start", time.time())]
            _FIXES_PRE.clear()
            if lock_boost:
                _STAGE["lock_boost"] = lock_boost
            genre_t, tags_t, part_t, bpm_t = _take_style(t)
            stamp = time.strftime('%m%d_%H%M%S') + f"_{t}"
            wav_raw = os.path.join(tempfile.gettempdir(), f"{part_t}_{stamp}_raw.wav")
            mp3_tmp = os.path.join(tempfile.gettempdir(), f"{part_t}_{stamp}.mp3")
            tmp_files.extend([wav_raw, mp3_tmp])
            rp = _ref_for_take(t)
            _CUR_GENRE["name"] = next(iter(_genres_in_text(genre_t)), "")
            _RP_SRC["label"] = _GUIDE["label"] or "the link"
            if not rp and _CUR_GENRE["name"]:
                gp_ = _genre_profile(_CUR_GENRE["name"])
                if gp_:   # no link: the genre's sweet spot (its reference songs) is the target
                    rp = gp_
                    n_refs = len(_good(_genre_lib().get(_CUR_GENRE["name"])))
                    _RP_SRC["label"] = f"the {_CUR_GENRE['name']} sweet spot ({n_refs} reference song{'s' if n_refs != 1 else ''})"
            lean = bool(rp and genre_guessed and len(tg) < 2 and _take_strength(t) >= 0.6)
            rich_tags = _style_caption(genre_t, tags_t, rp, lean=lean)   # genre profile first + production target (the reference's sound)
            if lean:
                _STAGE["caption_mode"] = "lean (locked to the link; guessed genre's instrument words left out)"
            _TONE_REF.clear()
            if rp:
                _TONE_REF.update(rp, **{"for": wav_raw})
            m_bpm = _model_bpm(genre_t, tags_t, bpm_t)
            if m_bpm != bpm_t:
                rich_tags += f", half-time feel ({bpm_t} bpm counted double-time)"
                _STAGE["model_bpm"] = m_bpm
            th = _RESEARCH.get("thread")
            if th is not None:
                th.join(timeout=90)   # usually finished long ago - it ran during the download + analysis
                _RESEARCH["thread"] = None
                sr = _RESEARCH.get("song") or {}
                named = _RESEARCH.get("named") or ""
                same_lane = not named or genre_guessed or not sr.get("genre") or _gs_fam(named) == _gs_fam(sr.get("genre"))
                if sr.get("instruments") and same_lane and len(tg) < 2:
                    _RESEARCH["instr"] = sr["instruments"]
                    rich_tags += ", " + ", ".join(sr["instruments"])   # the song's real instruments, into the prompt
                    sr.setdefault("notes", []).append("-> the song's instruments go into the prompt")
                elif sr.get("instruments"):
                    sr.setdefault("notes", []).append(f"-> you asked for {named}, so the song's own instruments are left out")
                rx_ = sr.get("remix") or {}
                if rx_.get("found"):
                    moves_, push_ = _remix_moves(rx_, float(bpm_t), genre_t, rp or {})
                    if rx_.get("structure"):
                        sr.setdefault("notes", []).append(_structure_note(rx_["structure"], "the original's"))
                    if moves_:
                        sr.setdefault("notes", []).append("what the remixer changed vs the original: " + "; ".join(moves_))
                        _STAGE["remix_moves"] = {"moves": moves_, "push": push_}
                    if push_:
                        _RESEARCH["remix_push"] = push_
                        rich_tags += ", " + ", ".join(push_)   # follow the remix's direction and take it a step further
                        sr.setdefault("notes", []).append("-> we follow the remix's direction and push it further: " + ", ".join(push_))
                    elif not moves_:
                        sr.setdefault("notes", []).append("-> the remix keeps the original's sound; we aim at the remix and lift the quality")
                st_ = sr.get("structure") or {}
                if st_.get("verse1_lines") and 8 <= st_["verse1_lines"] <= 32 and vb is None:
                    _RESEARCH["verse_lines"] = int(round(st_["verse1_lines"] / 4.0) * 4)
                    sr.setdefault("notes", []).append(f"-> verse length follows the song: {_RESEARCH['verse_lines']} bars before the hook")
                _RESEARCH["notes"] = list(sr.get("notes") or []) + list(_RESEARCH.get("notes") or [])
            elif _RESEARCH.get("instr") or _RESEARCH.get("remix_push"):   # a 2nd take or a remake: same song, same plan
                rich_tags += ", " + ", ".join((_RESEARCH.get("instr") or []) + (_RESEARCH.get("remix_push") or []))
            # learn from itself: repeated complaints about this genre family change this take's settings
            fam_t = _gs_fam(_genres_in_text(genre_t)[0]) if _genres_in_text(genre_t) else ""
            fam_t = fam_t or next((f for _, _, _, f in _style_match(f"{genre_t} {tags_t}")), "")
            _STAGE["family"] = fam_t
            les, les_notes = _lessons_for(fam_t, bool(rp)) if fam_t else ({}, [])
            _ADAPT.clear()
            _ADAPT.update(les)
            _ADAPT["no_fx"] = bool(re.search(r"^(false|0|no|off|none)$|\bno\b|without|plain|clean", str(dj_fx).strip().lower()))
            if les.get("caption"):
                rich_tags += ", " + ", ".join(les["caption"])
            core_i = _genre_instruments(_CUR_GENRE["name"]) if not _RESEARCH.get("instr") else []
            _STAGE["instr_core"] = core_i
            add_i = _instr_prompt(core_i, f"{tags_t} {rich_tags}", k=3) if core_i else []   # 3 max: stacked parts smear a mix
            if add_i:
                # INSTRUMENT SPECIALIST: the signature instruments go RIGHT AFTER the genre - the engine weighs early words
                # most, and a beat locked to a song otherwise drowns them (rock 12/15: guitar asked for last, never heard)
                head_, _, rest_ = rich_tags.partition(", ")
                rich_tags = head_ + ", " + ", ".join(add_i) + (", " + rest_ if rest_ else "")
                _STAGE["instr_first"] = list(add_i)
                if t == 0 and not retry:
                    _RESEARCH.setdefault("notes", []).append(
                        f"-> the {_CUR_GENRE['name']} palette (reference songs + producer guides): "
                        + ", ".join(d["name"] for d in core_i))
            rich_tags, gv_ = _add_groove(rich_tags, _CUR_GENRE["name"], after=1 + len(add_i))
            if gv_:
                _STAGE["groove"] = gv_
            if les_notes:
                _STAGE["lessons"] = les_notes
                _FIXES_PRE.append("learned from earlier beats: " + "; ".join(les_notes))
            full_prompt = f"{int(round(m_bpm))} bpm, {key_val}, {rich_tags}, instrumental"
            take_seed = seed_val if (t == 0 and not retry) else random.randint(1, 2147483647)
            lock_t = max(0.01, min(0.92, _take_strength(t) + lock_boost + les.get("lock_plus", 0.0)))
            if _QUALITY["on"] and use_a2a and lock_t < 0.7:
                # the guide is a compressed YouTube upload: follow its melody and groove, copy a bit less of its texture
                # (gentle: de-smear, section repair and release EQ clean the rest - the beat must stay very similar)
                lock_t = round(lock_t * 0.95, 3)
                _STAGE["guide_eased"] = lock_t
            my_job = getattr(_CUR_JOB, "id", 0)
            def _gen(path, sd):
                _checkpoint(my_job)
                if use_a2a:
                    return _generate_checked(path, sd, task="audio2audio", audio_duration=float(dur), prompt=full_prompt,
                                             ref_audio_input=ref_path, ref_audio_strength=lock_t)
                return _generate_checked(path, sd, task="text2music", audio_duration=float(dur), prompt=full_prompt)
            a_txt = str(auditions or "").strip().lower()
            user_set_takes = bool(a_txt)
            try:
                n_aud = 1 if re.search(r"quick|fast|none|no\b|off", a_txt) else int(float(a_txt)) if a_txt else None
            except ValueError:
                n_aud = None
            if n_aud is None:
                # lessons may add an audition only in fast mode (a best-quality take costs ~35 s each)
                n_aud = 2 if _QUALITY["on"] else 2 + int(les.get("auditions_plus", 0))
            if retry:
                n_aud = 1   # a remake is already compared with the first try - no second round of auditions
            n_aud = max(1, min(4, n_aud))
            # ---- PRE-PRODUCTION MEETING: the team plans the beat before anything is generated
            try:
                plan, said = _preproduction(genre_t, tags_t, bpm_t, rp, ref_full if (use_a2a and _take_strength(t) == strength) else "",
                                            vb, les_notes, n_aud, _ADAPT.get("no_fx"), _QUALITY["on"])
            except Exception as e:
                plan, said = {"caption": [], "adapt": {}}, []
                _warn(f"team meeting skipped ({str(e)[-60:]})")
            _ADAPT.update(plan.get("adapt") or {})
            meet_vb = plan.get("verse_bars")
            _STAGE["team_plan"] = [f"{r_}: {x_}" for r_, x_ in said]
            plan_text[0] = said
            with GPU_LOCK:
                torch.cuda.empty_cache()
                _tmark("research + plan")
                take_seed = _gen(wav_raw, take_seed)
                # auditions: like a producer, try a few ideas and keep the best one (judged BEFORE the slow mixing)
                # never settle for a smeared take: keep auditioning (up to 4) until one is release-clean
                max_takes = n_aud if (user_set_takes or retry) else (4 if _QUALITY["on"] else min(4, n_aud + 1))
                if (n_aud > 1 or max_takes > 1) and _cr is not None:
                    ref_a = ref_full if (use_a2a and _take_strength(t) == strength) else None
                    try:
                        bar = _cr.clarity_bar(ref_a, FFMPEG)
                        anch_ = _example_anchors().get(_CUR_GENRE["name"]) or []
                        ins_ = [d["name"] for d in (_STAGE.get("instr_core") or [])]
                        avd_ = [] if _RESEARCH.get("instr") else _genre_avoid(_CUR_GENRE["name"])
                        avd_ = [x for x in avd_ if x.split()[0].lower() not in f"{tags_t}".lower()]   # unless MooNxShaDoOW asked for it
                        sc0, cl0 = _cr.audition_score(wav_raw, ref_a, FFMPEG, detail=True, anchors=anch_, instruments=ins_, avoid=avd_)
                        tone_pen = []   # TONE: a take far from the target's brightness/weight loses a little (clarity still rules)
                        p0 = _tone_penalty(wav_raw, rp)
                        sc0 -= p0
                        aes_pq = []
                        if _aes_votes():   # the second ear votes: production quality (clean / smear / mix)
                            try:
                                pq0 = float(_aes_score([wav_raw])[wav_raw]["avg"]["PQ"])
                                sc0 += AES_AUD_W * (pq0 - 6.5)
                                aes_pq.append(round(pq0, 1))
                            except Exception as e:
                                _warn(f"second ear skipped ({str(e)[-60:]})")
                        tone_pen.append(round(p0, 2))
                        if cl0 is None:
                            raise RuntimeError("the critic can't listen right now - no point making extra takes")
                        scores, clars = [sc0], [cl0]
                        best_i, best_seed = 0, take_seed
                        seeds_aud = {}
                        i = 1
                        while i < n_aud or (clars[best_i] < bar and i < max_takes):
                            # AUTO BEST QUALITY: two fast takes far under the clean bar -> the rest on the best-quality engine
                            if (not _QUALITY["on"] and i >= 2 and max(clars) < bar - AUTO_HQ_GAP and not user_set_takes
                                    and _quality_model()):
                                _QUALITY["on"] = True
                                max_takes = max(max_takes, i + 2)
                                _STAGE["auto_hq"] = {"fast_best": round(max(clars), 2), "bar": round(bar, 2)}
                                _FIXES_PRE.append(f"the fast takes stayed smeared (best clarity {max(clars):.2f}, bar {bar:.2f}) - "
                                                  "switched the next auditions to the best-quality engine")
                            alt = wav_raw[:-4] + f"_aud{i}.wav"
                            tmp_files.append(alt)
                            sd = _gen(alt, random.randint(1, 2147483647))
                            sc_i, cl_i = _cr.audition_score(alt, ref_a, FFMPEG, detail=True, anchors=anch_, instruments=ins_, avoid=avd_)
                            p_i = _tone_penalty(alt, rp)
                            sc_i -= p_i
                            if aes_pq:
                                try:
                                    pq_i = float(_aes_score([alt])[alt]["avg"]["PQ"])
                                    sc_i += AES_AUD_W * (pq_i - 6.5)
                                    aes_pq.append(round(pq_i, 1))
                                except Exception:
                                    aes_pq.append(None)
                            tone_pen.append(round(p_i, 2))
                            scores.append(sc_i); clars.append(cl_i if cl_i is not None else 0.0)
                            # clean first: a take under the release-clean bar never beats one above it
                            if (clars[-1] >= bar, scores[-1]) > (clars[best_i] >= bar, scores[best_i]):
                                best_i, best_seed = i, sd
                            seeds_aud[i] = sd
                            i += 1
                        if max(clars) < bar:   # none clean: the clearest takes first (drill 12/15 kept 0.35 over 0.66)
                            near_ = [k for k in range(len(clars)) if clars[k] >= max(clars) - AUD_NEAR_CLARITY]
                            pick_ = max(near_, key=lambda k: scores[k])
                            if pick_ != best_i:
                                best_i = pick_
                                best_seed = take_seed if pick_ == 0 else seeds_aud.get(pick_, best_seed)
                                _STAGE["aud_clear_pick"] = True
                        if best_i:
                            os.replace(wav_raw[:-4] + f"_aud{best_i}.wav", wav_raw)
                            take_seed = best_seed
                        n_done = len(scores)
                        why = ("" if n_done <= n_aud else
                               f" - kept going because the takes weren't release-clean (clarity bar {bar:.2f})")
                        if any(tone_pen):
                            _STAGE["tone_pen"] = tone_pen
                        if aes_pq:
                            _STAGE["aes_aud"] = aes_pq
                        _STAGE["auditions"] = {"n": n_done, "scores": [round(x, 3) for x in scores],
                                               "clarity": [round(x, 2) for x in clars], "kept": best_i + 1, "bar": round(bar, 2)}
                        _FIXES_PRE.append(f"auditioned {n_done} takes and kept #{best_i + 1} (clarity {clars[best_i]:.2f}){why}")
                    except _Cancelled:
                        raise
                    except Exception as e:
                        _warn(f"auditions skipped ({str(e)[-80:]})")
                _tmark("takes + auditions")
                # ENGINEER: one smeared stretch in an otherwise clean take -> re-render only those bars, keep if cleaner
                if _cr is not None and _engine_name().startswith("ACE-Step 1.5"):
                    try:
                        _checkpoint(my_job)
                        _REF_FOR_BAR["path"] = ref_full if (use_a2a and _take_strength(t) == strength) else None
                        _repaint_worst(wav_raw, full_prompt, bpm_t, float(dur))
                    except _Cancelled:
                        raise
                    except Exception as e:
                        _warn(f"section repair skipped ({str(e)[-80:]})")
                # long intros (producer's take: 10 of 17 beats waited ~32 s) -> keep a 2-bar lead-in only
                try:
                    cut = _tc.intro_cut(wav_raw, _tc.felt_bpm(bpm_t), ffmpeg=FFMPEG)
                    if cut > 1.0:
                        trimmed = wav_raw[:-4] + "_trim.wav"
                        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{cut:.3f}", "-i", wav_raw,
                                        "-af", "afade=t=in:d=0.03", "-c:a", "pcm_f32le", trimmed], check=True, capture_output=True)
                        os.replace(trimmed, wav_raw)
                        _STAGE["intro_cut_sec"] = round(cut, 1)
                        _FIXES_PRE.append(f"shortened a {cut:.0f}s slow intro to a 2-bar lead-in")
                except Exception as e:
                    _warn(f"intro trim skipped ({str(e)[-60:]})")
                # the beat's drop lands just before 30 s -> repeat a few build-up bars so Hook 1 sits ON the drop
                try:
                    ins, pad = _tc.hook_pad(wav_raw, bpm_t, _tc.felt_bpm(bpm_t))
                    if pad > 0:
                        padded = wav_raw[:-4] + "_pad.wav"
                        fc = (f"[0:a]asplit=2[a][b];[a]atrim=0:{ins + pad:.4f},asetpts=N/SR/TB[p];"
                              f"[b]atrim={ins:.4f},asetpts=N/SR/TB[q];[p][q]acrossfade=d=0.03:c1=tri:c2=tri[o]")
                        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_raw, "-filter_complex", fc, "-map", "[o]",
                                        "-c:a", "pcm_f32le", padded], check=True, capture_output=True)
                        os.replace(padded, wav_raw)
                        trimmed = wav_raw[:-4] + "_trim.wav"   # keep the beat at its length (3:30): the end gives the time back
                        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_raw, "-t", f"{float(dur):.3f}", "-c:a", "pcm_f32le", trimmed],
                                       check=True, capture_output=True)
                        os.replace(trimmed, wav_raw)
                        _STAGE["hook_pad"] = {"at": ins, "sec": pad}
                        _FIXES_PRE.append(f"the drop came at {ins + pad + (240.0 / _tc.felt_bpm(bpm_t)):.0f}s (before the 30 s minimum) - "
                                          f"added {pad:.0f}s of build-up so Hook 1 lands on it")
                except Exception as e:
                    _warn(f"hook padding skipped ({str(e)[-60:]})")
                h1, h2 = _detect_hooks(wav_raw, bpm_t)
                is_hh = "hiphop" in {f for _, _, _, f in _style_match(f"{genre_t} {tags_t}")}
                felt = _tc.felt_bpm(bpm_t, is_hh)
                # hooks are placed for SINGING: after the user's verse length, or a standard verse
                # (16 lines hip-hop, 8 lines other genres), nudged onto a natural section start when one is near
                v_len = vb if vb is not None else (_RESEARCH.get("verse_lines") or meet_vb or (16 if is_hh else 8))
                if vb is None:   # no verse length asked for: keep Hook 1 by ~1:00 (A&R), never before 0:30 (MooNxShaDoOW's rule)
                    bar_s = 240.0 / float(felt or 90)
                    v_cap = max(8, int((56.0 / bar_s) // 4 * 4))
                    if v_len > v_cap:
                        _FIXES_PRE.append(f"A&R: {v_len}-bar verse would put Hook 1 after 1:00 -> {v_cap} bars")
                        v_len = v_cap
                intro_end = 0.0
                try:
                    h1, h2, intro_end = _tc.place_hooks(wav_raw, bpm_t, felt, max(0, min(32, v_len)), ffmpeg=FFMPEG,
                                                        h1_max=None if vb is not None else 62.0)
                except Exception as e:
                    _warn(f"verse length not applied ({str(e)[-60:]})")
                try:   # ARRANGER: the hook marker goes where the take's music really changes - the same test the critic uses
                    h1, h2 = _place_hooks_on_sections(wav_raw, h1, h2, float(dur), h1_max=None if vb is not None else 62.0)
                except Exception as e:
                    _warn(f"arranger skipped ({str(e)[-60:]})")
                final_name = f"{part_t}_{bpm_t}BPM_{short_key}_Hook1@{h1}s_Hook2@{h2}s"
                final_mp3 = _unique_path(os.path.join(BEATS_DIR, f"{final_name}.mp3"))
                final_name = os.path.splitext(os.path.basename(final_mp3))[0]
                stems_folder = _stems_dir_for(final_name)
                meta_args = _beat_tags(genre_t, short_key, bpm_t, rich_tags[:180])
                _checkpoint(my_job)
                tone = _tone_fix(wav_raw, apply=False, ref=rp or None)   # measured here, applied per stem (kick keeps its punch)
                try:   # the take's stereo width sizes the master's widening (toward the reference's / genre's width)
                    _STAGE["width_in"] = float(_tc.mix_profile(wav_raw, FFMPEG).get("width"))
                except Exception:
                    _STAGE.pop("width_in", None)
                if rp and rp.get("width") is not None:
                    _STAGE["width_target"] = float(rp["width"])
                _fade_out(wav_raw, 8.0)                 # a clean, DJ-friendly ending instead of a hard cut
                au_m = _STAGE.get("auditions") or {}
                _STAGE.pop("take_body_cl", None)
                try:   # the take's own clarity (its body) - measured on EVERY take, auditions or not (a remake has none)
                    _STAGE["take_body_cl"] = _body_clarity(wav_raw, bpm_t, h1, keep_as="take")
                except Exception:
                    pass
                cl_k = au_m["clarity"][au_m["kept"] - 1] if au_m.get("clarity") else _STAGE.get("take_body_cl")
                bar_k = au_m["bar"] - 0.02 if au_m.get("bar") is not None else STEMLESS_MIN_CLARITY
                if cl_k is not None and not _ADAPT.get("stemless"):
                    clean_ = cl_k >= min(bar_k, STEMLESS_MIN_CLARITY)
                    if clean_ and _sep_on() and _gs_fam(_CUR_GENRE.get("name") or "") in MELODIC_FAMILIES:
                        try:   # BALANCE: a clean take can still bury its lead instruments under the drums
                            if _balance_check(wav_raw, bpm_t, h1):
                                clean_ = False   # rebuild from the parts with the lead raised (new separator + reverb remover)
                        except Exception as e:
                            _warn(f"balance check skipped ({str(e)[-60:]})")
                    if clean_:   # clean already: don't rebuild it from separated instruments
                        _ADAPT["stemless"] = True
                        _STAGE["stemless_why"] = (f"the take is clean (clarity {cl_k:.2f}) - mastered straight "
                                                  "from it, transparently (loudness, peaks, mono bass, width - no EQ across the "
                                                  "instruments); separating and rebuilding them would only cost clarity")
                _tmark("bar repairs + checks")
                stem_and_master(wav_raw, mp3_tmp, meta_args, save_stems_to=stems_folder, hooks=(h1, h2), bpm=bpm_t, tone=tone)
                _tmark("mastering")
                secs, _ = _hook_sections(h1, h2, bpm_t, float(dur))
            shutil.move(mp3_tmp, final_mp3)
            _STAGE["hooks"] = {"hook1": h1, "hook2": h2, "sections": [[round(a, 1), round(b, 1)] for a, b in secs]}
            chk = _check(final_mp3, stems_folder)
            if rp and rp.get("bass") is not None:
                chk["ref_bass"] = float(rp["bass"])
            # ---- THE TEAM REVIEWS IT BEFORE DELIVERY and fixes what a mix can fix (re-master from the same take)
            hint_in = f"{genre_t} {tags_t}" if len(tg) >= 2 else genre_hint
            ref_in = ref_full if (use_a2a and _take_strength(t) == strength and not _GUIDE["on"]) else ""   # a guide isn't 'the link'
            if _cr is not None:
                _cr._STATE["quality_used"] = bool(_QUALITY["on"])
                _cr._STATE["dj_fx"] = list(_STAGE.get("dj_fx") or [])
                _cr._STATE["composed"] = bool(_ADAPT.get("composed"))
                if not _cr._STATE["composed"]:
                    _cr._STATE["style"] = ""
            ev_t = _evaluate(final_mp3, chk, "beat", hint_in, ref_in)
            _tmark("team listen")
            try:   # choked notes: did the MIX cut instruments off (more than the raw take had)?
                yt_, sr_c = _pcm(wav_raw, 22050); yf_, _ = _pcm(final_mp3, 22050)
                n_take = len(_isolated(_choke_times(yt_, sr_c)))
                env_ = _STAGE.get("bus_env") or ""
                if env_:   # the same level moves the master made (pure gain) - a dip is arrangement, not a choke
                    ctl_c = wav_raw[:-4] + "_chokectl.wav"
                    try:
                        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_raw, "-af", env_, "-c:a", "pcm_f32le", ctl_c],
                                       check=True, capture_output=True)
                        yc_, _ = _pcm(ctl_c, 22050)
                        n_take = max(n_take, len(_isolated(_choke_times(yc_, sr_c))))
                    finally:
                        if os.path.exists(ctl_c):
                            os.remove(ctl_c)
                n_beat = len(_isolated(_choke_times(yf_, sr_c)))
                hs_ = [x for a_, b_ in (_hook_sections(h1, h2, bpm_t, float(dur))[0]) for x in (a_, b_)]
                bar_c = 240.0 / float(bpm_t or 120)
                beat_ts = [t for t in _isolated(_choke_times(yf_, sr_c))
                           if not any(-bar_c - 0.3 <= t - x <= 0.3 for x in hs_)]   # pre-hook dips + hook edges
                _STAGE["chokes"] = {"take": n_take, "beat": len(beat_ts), "beat_raw": n_beat}
            except Exception:
                _STAGE.pop("chokes", None)
            try:   # clarity of the take vs the finished beat, measured on the same part (the body)
                _STAGE["bpm_t"], _STAGE["h1"] = bpm_t, h1
                if _STAGE.get("take_body_cl") is None:
                    _STAGE["take_body_cl"] = _body_clarity(wav_raw, bpm_t, h1)
                _STAGE["beat_body_cl"] = _body_clarity(final_mp3, bpm_t, h1, keep_as="beat")
                if _STAGE["beat_body_cl"] is not None and _STAGE["take_body_cl"] is not None \
                        and _STAGE["beat_body_cl"] < _STAGE["take_body_cl"] - 0.08:
                    # CONTROL: the take made just as loud with pure gain (float WAV - nothing clipped, nothing else done).
                    # If it scores as low as the master, the listening model is marking LOUDNESS, not real damage.
                    ctl = wav_raw[:-4] + "_control.wav"
                    try:
                        lu_t = _tc.measure_master(wav_raw, FFMPEG).get("lufs")
                        lu_b = chk.get("lufs")
                        if lu_t is not None and lu_b is not None:
                            env_ = _STAGE.get("bus_env") or ""   # same quieter verses as the master (pure gain)
                            af_ = (env_ + "," if env_ else "") + f"volume={lu_b - lu_t:.2f}dB"
                            if env_:   # level the control to the beat's loudness AFTER the verse dip
                                tmp_ = ctl[:-4] + "_env.wav"
                                subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_raw, "-af", env_, "-c:a", "pcm_f32le", tmp_],
                                               check=True, capture_output=True)
                                lu_e = _tc.measure_master(tmp_, FFMPEG).get("lufs")
                                os.remove(tmp_)
                                if lu_e is not None:
                                    af_ = env_ + f",volume={lu_b - lu_e:.2f}dB"
                            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_raw, "-af", af_,
                                            "-c:a", "pcm_f32le", ctl], check=True, capture_output=True)
                            _STAGE["control_body_cl"] = _body_clarity(ctl, bpm_t, h1)
                    except Exception as e:
                        _warn(f"clarity control skipped ({str(e)[-60:]})")
                    finally:
                        if os.path.exists(ctl):
                            os.remove(ctl)
                if _aes_ready() and _STAGE["beat_body_cl"] is not None and _STAGE["take_body_cl"] is not None \
                        and _STAGE["beat_body_cl"] < _STAGE["take_body_cl"] - 0.08:   # only when the clarity question is open
                    try:   # the second ear on the take AND the beat: did the master really cost quality?
                        r_ = _aes_score([wav_raw, final_mp3])
                        _STAGE["aes_take"], _STAGE["aes_beat"] = r_[wav_raw]["avg"], r_[final_mp3]["avg"]
                        _STAGE["aes_beat_path"] = (final_mp3, os.path.getmtime(final_mp3))
                    except Exception as e:
                        _warn(f"second ear skipped ({str(e)[-60:]})")
                elif _aes_ready() and _STAGE.get("aes_take") is None:
                    try:
                        _STAGE["aes_take"] = _aes_score([wav_raw])[wav_raw]["avg"]
                    except Exception as e:
                        _warn(f"second ear skipped ({str(e)[-60:]})")
            except Exception:
                _STAGE.pop("take_body_cl", None); _STAGE.pop("beat_body_cl", None)
            try:
                _tmark("clarity + second ear")
                rev, rev_notes = _team_revisions(ev_t, chk)
                _checkpoint(my_job)
                if rev and _STAGE.get("stemless") and set(rev) <= _CLEAN_MASTER_IGNORES:
                    # a CLEAN take is mastered without any tone change across the mix (MooNxShaDoOW's rule), so these asks
                    # can't change it: a re-master gave the identical beat every time (11% of re-masters won at all)
                    _STAGE["review_skipped"] = sorted(rev)
                    rev = {}
                if rev and os.path.exists(wav_raw):
                    before, fixes_before, adapt_before = _team_avg(ev_t), list(_FIXES), dict(_ADAPT)
                    stage_keys_ = ("punch_layer", "desmear", "release_eq", "mix_tone_fix", "sat_808", "bass_tune", "dj_fx", "stemless", "instr_quality",
                                   "gentle_master", "lift_plan", "width_narrowed", "bus_env", "arr_levels", "dereverb", "aes_beat", "aes_beat_path", "review_skipped",
                                   "sample_drums", "sample_808", "sample_808_skipped", "sample_variant")
                    stage_before = {k_: _STAGE.get(k_) for k_ in stage_keys_}
                    for k_ in stage_keys_:   # the re-master records only what IT does
                        _STAGE.pop(k_, None)
                    _ADAPT.update(rev)
                    mp3_rev = os.path.join(tempfile.gettempdir(), final_name + "_rev.mp3")   # same name pattern: BPM etc. readable
                    tmp_files.append(mp3_rev)
                    with GPU_LOCK:
                        stem_and_master(wav_raw, mp3_rev, meta_args, hooks=(h1, h2), bpm=bpm_t, tone=tone)
                    chk2 = _check(mp3_rev, "")
                    if rp and rp.get("bass") is not None:
                        chk2["ref_bass"] = float(rp["bass"])
                    ev2 = _evaluate(mp3_rev, chk2, "beat", hint_in, ref_in)
                    after = _team_avg(ev2)
                    cl_b = (ev_t.get("aspects") or {}).get("clarity")
                    cl_a = (ev2.get("aspects") or {}).get("clarity")
                    better = (after > before + 0.05 and ev2.get("score", 0) >= ev_t.get("score", 0) - 0.05
                              and (cl_a is None or cl_b is None or cl_a >= cl_b - REV_MAX_CLARITY_LOSS))
                    if rev.get("stemless") and cl_a is not None and cl_b is not None:
                        # the clarity fix: a clearly cleaner beat wins if the team and critic don't score it clearly lower
                        better = better or (cl_a >= cl_b + 0.10 and after >= before - 0.3 and ev2.get("score", 0) >= ev_t.get("score", 0) - 0.05)
                        # MooNxShaDoOW's rule - clear, top-tier sound first: a clearly cleaner master wins unless the team really hates it
                        better = better or (cl_a >= cl_b + 0.12 and after >= before - 1.5 and ev2.get("verdict") != "BAD")
                    if better:
                        os.replace(mp3_rev, final_mp3)
                        chk, ev_t = _check(final_mp3, stems_folder), ev2
                        ev_t["name"] = os.path.basename(final_mp3)
                        try:   # the DELIVERED mix's clarity - the report and the Head of Quality judge what MooNxShaDoOW gets
                            _STAGE["beat_body_cl"] = _body_clarity(final_mp3, bpm_t, h1, keep_as="beat")
                        except Exception:
                            pass
                        if rp and rp.get("bass") is not None:
                            chk["ref_bass"] = float(rp["bass"])
                    else:
                        _FIXES[:] = fixes_before
                        _ADAPT.clear(); _ADAPT.update(adapt_before)
                        for k_, v_ in stage_before.items():   # the delivered (first) mix's facts, not the rejected one's
                            if v_ is None:
                                _STAGE.pop(k_, None)
                            else:
                                _STAGE[k_] = v_
                    _STAGE["team_revision"] = {"changes": rev_notes, "team_before": round(before, 1), "team_after": round(after, 1), "kept": better,
                                               "clarity": [round(cl_b, 2), round(cl_a, 2)] if (cl_a is not None and cl_b is not None) else None,
                                               "critic_before": round(float(ev_t.get("score", 0) if not better else 0), 2),
                                               "critic_dropped": (not better) and after > before + 0.05}
                    _FIXES_PRE.append("team review before delivery: " + "; ".join(rev_notes) +
                                      f" -> team {before:.1f} -> {after:.1f}/10, " + ("delivered the revised mix" if better else "the first mix was better, kept it"))
            except _Cancelled:
                raise
            except Exception as e:
                _warn(f"team revision skipped ({str(e)[-80:]})")
            if os.path.exists(wav_raw):
                os.remove(wav_raw)
            _STAGE["seconds_total"] = round(time.time() - _STAGE.pop("t_start", time.time()), 1)
            _drop_temp_stems(stems_folder)
            all_fixes = list(dict.fromkeys(list(_FIXES_PRE) + list(_FIXES)))
            fixes = ("auto-fixes: " + "; ".join(all_fixes) + "\n") if all_fixes else ""
            try:
                plan = _tc.lyrics_plan(h1, h2, felt, float(chk.get("duration") or dur), intro_end,
                                       hook_len_sec=secs[0][1] - secs[0][0])
            except Exception:
                plan = ""
            try:
                _STAGE["instr_check"] = _instr_check(final_mp3, _STAGE.get("instr_core") or [])
            except Exception:
                pass
            try:   # the specialists listen to the DELIVERED beat; the Head of Quality gives one grade + one fix
                core_n = [d["name"] for d in (_STAGE.get("instr_core") or _genre_instruments(_CUR_GENRE["name"]) or [])][:3]
                _specialists(final_mp3, "beat", ev_t, core=core_n, ref=ref_in, genre=_CUR_GENRE["name"])
            except Exception as e:
                _warn(f"specialists skipped ({str(e)[-60:]})")
            try:
                report = _session_report(plan_text[0] or [], ev_t, chk, h1, v_len, rp, n_aud, _ADAPT.get("no_fx"))
                sd = os.path.join(LOG_DIR, "sessions")
                os.makedirs(sd, exist_ok=True)
                rp_file = os.path.join(sd, os.path.splitext(os.path.basename(final_mp3))[0] + ".txt")
                with open(rp_file, "w", encoding="utf-8") as fh:
                    fh.write(report + "\n" + (_cr.format_critique(ev_t) if _cr is not None else ""))
                # compact card for the chat (small context); everything else lives in the report file
                pnl = ev_t.get("panel") or []
                card = []
                hq_ = ev_t.get("specialists") or {}
                if hq_.get("grade") is not None:
                    card.append(f"Head of Quality: {hq_['grade']:g}/10" + (f" - biggest fix: {hq_['fix']}" if hq_.get("fix") else ""))
                if ev_t.get("ref_similarity") is not None:   # Mode 1 from a reference: how close it sounds, in %
                    card.append(f"Similarity to the reference: {ev_t['ref_similarity']}% (0% = an unrelated song, 100% = the song itself)")
                song = (_RESEARCH.get("song") or {}).get("notes") or []
                if song:
                    card.append("Researcher: " + song[0])
                if pnl:
                    card.append(f"TEAM {_team_avg(ev_t):.1f}/10 - " + " | ".join(f"{p_[0]} {p_[1]}" for p_ in pnl))
                    vd = _cr._team_verdict(pnl) if _cr is not None else ""
                    if "Next step" in vd:
                        card.append(vd[vd.index("Next step"):].split(". Other suggestions")[0])
                tr_ = _STAGE.get("team_revision")
                if tr_:
                    card.append(f"Team review: {len(tr_['changes'])} fix(es), {tr_['team_before']} -> {tr_['team_after']} - "
                                + ("revised mix delivered" if tr_["kept"] else "first mix kept (critic's score dropped)" if tr_.get("critic_dropped") else "first mix kept"))
                uri = "file:///" + _uparse.quote(rp_file.replace("\\", "/"), safe=":/")
                card.append(f"Full team report: [{os.path.basename(rp_file)}]({uri})")
                wl_ = _word_copy(rp_file)
                if wl_:
                    card.append(wl_)
                res_card[0] = "\n".join(card)
            except Exception as e:
                report = ""
                _warn(f"session report skipped ({str(e)[-60:]})")
            return {"file": final_mp3, "chk": chk, "ev": ev_t, "genre": genre_t, "bpm": bpm_t, "report": report, "card": res_card[0], "text": fixes + (f"genre: {genre_t}\n" if len(tg) >= 2 else "") + f"file: {final_mp3}\nlength: {_mmss(chk.get('duration') or dur)}\nhook 1: {_mmss(h1)} (start singing the hook here)\nhook 2: {_mmss(h2)}\nhook_sections: {_mmss(secs[0][0])}-{_mmss(secs[0][1])} and {_mmss(secs[1][0])}-{_mmss(secs[1][1])} (fuller, brighter, wider; drums drop out for 2 beats right before each)\n" + (f"lyrics_plan: {plan}\n" if plan else "") + f"seed: {take_seed}\n" + (f"stems: {stems_folder}\n" if KEEP_STEMS else "") + _tc.short_line(chk)}

        for t in range(n_takes):
            _stop_point()
            res = make_one(t)
            g_t, tags_t, _, _ = _take_style(t)
            hint_t = f"{g_t} {tags_t}" if len(tg) >= 2 else genre_hint
            ev = res.get("ev") or _evaluate(res["file"], res["chk"], "beat", hint_t, ref_full if (use_a2a and _take_strength(t) == strength) else "")
            req = {"genre": g_t, "prompt_tags": tags_t, "bpm": res.get("bpm", bpm_int), "key": key_val, "reference": ref_title,
                   "melody_strength": strength, "detected": detected_line.strip(), "take": t + 1}
            stage1, fixes1 = dict(_STAGE), list(_FIXES)
            note = ""
            if ev["verdict"] == "BAD" and remakes["left"] > 0:
                remakes["left"] -= 1
                # remake strategy depends on WHAT was wrong: a wrong vibe/groove with a reference song means the
                # beat drifted from the original -> follow it more closely; anything else -> just a new seed
                tags_bad = {tg_ for tg_, _ in ev["problems"]}
                boost = 0.13 if (use_a2a and "vibe" in tags_bad and _take_strength(t) >= 0.6) else 0.0
                res2 = make_one(t, retry=True, lock_boost=boost)
                ev2 = res2.get("ev") or _evaluate(res2["file"], res2["chk"], "beat", hint_t, ref_full if (use_a2a and _take_strength(t) == strength) else "")
                first_issue = ev["problems"][0][1].split(" - ")[0] if ev["problems"] else "bad"
                keep2 = ev2["score"] > ev["score"]
                _write_report(res2["file"], "beat", dict(req, retry=True), res2["chk"], ev2, keep2)
                _STAGE.clear(); _STAGE.update(stage1); _FIXES[:] = fixes1
                _write_report(res["file"], "beat", req, res["chk"], ev, not keep2, "first try")
                if keep2:
                    os.remove(res["file"])
                    clean = re.sub(r"_\d{6}(\.mp3)$", r"\1", res2["file"])
                    if clean != res2["file"] and not os.path.exists(clean):
                        os.replace(res2["file"], clean)
                        res2["text"] = res2["text"].replace(res2["file"], clean)
                        res2["file"] = clean
                        ev2["name"] = os.path.basename(clean)
                    res, ev = res2, ev2
                    note = (f"\nauto-remade: the first try was BAD ({first_issue}); this remake scored better"
                            + (f" (followed the original more closely: lock {min(0.92, _take_strength(t) + boost):.2f})" if boost else ""))
                else:
                    os.remove(res2["file"])
                    note = f"\nauto-remade once ({first_issue}); the remake was not better, kept the first"
            else:
                _write_report(res["file"], "beat", req, res["chk"], ev, True)
            # compact reply for the chat model (small context): facts + the report; the long critique lives in the report file
            short = res["text"].split("\nseed:")[0] if res.get("report") else res["text"] + "\n" + _critique_line(ev)
            short = re.sub(r"^auto-fixes:[^\n]*\n", "", short) if res.get("report") else short
            results.append((ev["score"], short + f"\nverdict: {ev['verdict']} {ev.get('score10', '?')}/10" + note
                            + ("\n" + res.get("card", "") if res.get("card") else "")))
        head = "SUCCESS\n" + (f"reference_title: {ref_title}\nmelody_strength: {strength}\n" if ref_title else "")
        if ref_mode:
            head += f"locked_to: {ref_mode}\n"
        if eased:
            head += (f"note_lock_eased: {', '.join(eased)} used 0.55 instead of {strength} - that genre is far from the reference's, "
                     f"so the melody stays but the new genre's sound can come through\n")
        head_bpm = _take_style(0)[3] if len(tg) < 2 else bpm_int   # double-time aware (e.g. 156, not 78)
        eng = _engine_name() + (f" - BEST QUALITY ({_quality_model()}, {QUALITY_STEPS} steps)" if _QUALITY["on"] else " - fast (turbo, 8 steps)")
        head += detected_line + f"bpm: {head_bpm}\nmusical_key: {key_val}\nengine: {eng}\n"
        if n_takes == 1:
            return _finish(head + results[0][1])
        best = max(range(n_takes), key=lambda i: results[i][0])
        head += (f"BEST TAKE (tell the user to listen to this one first): take {best + 1}\n" if len(tg) < 2 else
                 f"one take per genre: {', '.join(tg)} (highest critique score: take {best + 1})\n")
        return _finish(head + "\n".join(f"--- take {i + 1}{' (BEST)' if i == best else ''} ---\n{r[1]}" for i, r in enumerate(results)))
    except _Cancelled:
        return "STOPPED: the beat was stopped (temp files cleaned up)."
    except Exception as e:
        return _finish(f"ERROR: {e}\n{traceback.format_exc()[-600:]}")
    finally:
        _QUALITY["on"] = False   # never leaks into the next request
        _ADAPT.clear()
        for p in tmp_files:
            if p and os.path.exists(p):
                try: os.remove(p)
                except OSError: pass


# ================================================================ THE MIXER (18 Dec, MooNxShaDoOW: "advanced customisation for
# experts" - every beat can be re-played with other volumes, other instruments or a new melody for one part; every genre
# keeps the user's own instruments, volumes and song rules in logs/mixer.json; ours stay the default)
PROJECTS_DIR = os.path.join(LOG_DIR, "projects")
PREVIEW_DIR = os.path.join(LOG_DIR, "previews")
_NOT_MELODIC = set(getattr(_comp, "BASS_SOUNDS", ())) | {"reese", "moog_bass", "cowbell808"}


def _save_project(name: str, S, var: dict, grade=None) -> None:
    """Everything that re-plays this beat (its notes, sounds, form, kit + 808) - the per-beat Mixer opens it."""
    try:
        import pickle
        os.makedirs(PROJECTS_DIR, exist_ok=True)
        tmp = os.path.join(PROJECTS_DIR, name + ".pkl.tmp")
        with open(tmp, "wb") as fh:
            pickle.dump({"v": 1, "S": S, "var": dict(var or {}), "grade": grade, "t": time.time()}, fh)
        os.replace(tmp, os.path.join(PROJECTS_DIR, name + ".pkl"))
    except Exception as e:
        _warn(f"the Mixer can't edit this beat later ({str(e)[-60:]})")


def _load_project(beat: str):
    import pickle
    p = os.path.join(PROJECTS_DIR, os.path.splitext(os.path.basename(str(beat)))[0] + ".pkl")
    if not os.path.isfile(p):
        return None
    try:
        with open(p, "rb") as fh:
            return pickle.load(fh)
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
        return _gi_.NAMES.get(inst) or str(inst).replace("_", " ")
    except Exception:
        return str(inst).replace("_", " ")


def mixer_choices() -> dict:
    """What the Mixer can offer on THIS PC: melodic instruments, basses, drum kits, 808s (id + readable name)."""
    samples = os.path.join(STUDIO_DIR, "samples")
    avail = sorted(_ins.available(samples, FFMPEG)) if _ins is not None else []
    lib = _slib()
    mel = [x for x in avail if x not in _NOT_MELODIC]
    bass = ["808"] + [x for x in getattr(_comp, "BASS_SOUNDS", ()) if x != "808" and x in avail]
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


def mixer_defaults(genre: str) -> dict:
    """The studio's OWN choices for a genre (what 'Restore our defaults' goes back to) - shown next to his."""
    g = _comp.genre_of(genre) or "trap"
    P_, D_ = _comp.GENRES[g], _comp.GD.dna(g)
    FALL = {"double": ["strings", "choir", "organ_soft", "synth_pad", "epiano_soft"], "arp": ["pluck", "bell", "glock", "harp", "epiano_bell", "xylo"]}
    out = {"chords": list(D_.get("chords_pref") or P_["chords"]), "lead": list(D_.get("lead_pref") or P_["lead"]),
           "counter": list(P_["counter"]), "pad": list(P_["pad"]), "double": list(D_.get("double_pref") or FALL["double"]),
           "arp": list(D_.get("arp_pref") or FALL["arp"]), "bass": [P_["bass"]]}
    if D_.get("lead_force"):
        out["lead"] = [D_["lead_force"]] + [x for x in out["lead"] if x != D_["lead_force"]]
    # 22 Dec: what the studio really reaches for - never the sounds it won't pick by itself (the metal-ringing bells,
    # harpsichord, tremolo strings), and the recorded acoustic guitar in place of the modelled nylon one
    for r_ in [r_ for r_ in out if r_ != "bass"]:
        out[r_] = list(dict.fromkeys(_comp.REAL_FOR.get(x, x) for x in out[r_] if x not in _comp.NOT_AUTO))
    lib = _slib()
    try:
        pool = ((lib.signature().get("pools") or {}).get(lib._key(g)) or {}) if lib is not None else {}
        out["kit"], out["808"] = list(pool.get("kit") or []), list(pool.get("808") or [])
    except Exception:
        out["kit"], out["808"] = [], []
    long_ = P_["half"] or P_["drums"] in ("boombap", "hiphop", "gfunk", "lofi")   # composer._form: who gets 16-bar verses
    form = {"bpm": list(D_["bpm"]), "verse_bars": [8, 16 if long_ else 12], "length": 210, "hooks": [2, 3],
            "intro": "on", "outro": "on", "bridge": "sometimes", "key": "changes"}   # what 'Default' means (shown in the Mixer)
    return {"genre": g, "inst": out, "rules": form, "feel": _comp.feel_defaults(g), "own": _comp.genre_own(g)}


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
    """Read / change the user's own Mixer file. reset='all' or a genre name = back to the studio's defaults there."""
    f = _comp.prefs_file()
    if update and update.get("genre") not in (None, "", "all") and not _comp.genre_of(update["genre"]):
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
    if not isinstance(d.get("all", {}), dict):
        d.pop("all")
    if reset:
        if reset == "all":
            d = {"genres": {}}
        else:
            d["genres"].pop(_comp.genre_of(reset) or reset, None)
            if d.get("_name"):
                d["_changed"] = True
    if update:
        if d.get("_name"):
            d["_changed"] = True   # loaded from a saved file, then edited: the Mixer shows 'name (changed)'
        g = update.get("genre") or "all"
        tgt = d.setdefault("all", {}) if g == "all" else d["genres"].setdefault(_comp.genre_of(g) or g, {})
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


def _mx_my_ids(body: dict) -> list:
    """The user's own sounds a settings body uses (my_... ids, in every genre and role)."""
    out = []
    for sec in [body.get("all") or {}] + list((body.get("genres") or {}).values()):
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
        if s.get("type") == "drum":                                            # 20 Dec: a drum travels as its recipe too
            out[sid] = {"name": s.get("name", sid), "type": "drum", "part": s.get("part", ""), "kit": s.get("kit", ""),
                        "recipe": s.get("recipe") or {}}
            continue
        out[sid] = ({"name": s.get("name", sid), "type": "variant", "base": s.get("base", ""), "recipe": s.get("recipe") or {}}
                    if s.get("type") == "variant" else {"name": s.get("name", sid), "type": "import"})
    return out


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
        elif nm.lower() in by_name and _ins is not None and _ins.get(by_name[nm.lower()], samples, FFMPEG) is not None:
            remap[sid] = by_name[nm.lower()]                                  # he has a sound of the same name
        else:
            missing.append(nm)
    for sec in [body.get("all") or {}] + list((body.get("genres") or {}).values()):
        for role, w in list(((sec or {}).get("inst") or {}).items()):
            sec["inst"][role] = {remap.get(k, k): v for k, v in w.items()}
    return body, rebuilt, missing


@_mx_locked
def mixer_presets(action: str = "list", name: str = "", text: str = "", by: str = "") -> dict:
    """list | save <name> | load <name> | default | undo | import <text> (a shared file's contents) | reveal <name>."""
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
                    g_ = sorted((d.get("genres") or {}).keys())
                    items.append({"name": f[:-5], "by": str(d.get("made_by") or "")[:40], "t": os.path.getmtime(fp),
                                  "genres": g_, "all": bool(d.get("all"))})
    now = mixer_settings()
    return {"ok": True, "presets": items, "active": now.get("_name") or "", "changed": bool(now.get("_changed")),
            "custom": bool(now.get("all") or now.get("genres")), "undo": os.path.isfile(prev), "picked": nm,
            "folder": folder, "settings": now, "rebuilt": rebuilt_, "missing": missing_, "uses_mine": _mx_uses_mine(now)}


def _mx_uses_mine(settings: dict) -> list:
    """His own sounds the live settings use, for the Share warning: [{name, type}]."""
    try:
        import my_sounds as ms_
        have = ms_.load(os.path.join(STUDIO_DIR, "samples"))["sounds"]
        return [{"name": have[k].get("name", k), "type": have[k].get("type", "")} for k in _mx_my_ids(_comp.clean_settings(settings)) if k in have]
    except Exception:
        return []


def mixer_info(beat: str) -> dict:
    """One beat's Mixer: its parts (instrument + volume), kit + 808, and what each can become."""
    pj = _load_project(beat)
    if not pj:
        return {"ok": False, "why": "This beat was made before the Mixer existed, so it can't be re-played. Make a new beat and open the Mixer on that one."}
    S = pj["S"]
    U = _comp.mix_gains(S)
    db = lambda v: None if v <= 0 else round(20 * float(np.log10(v)), 1)
    parts = []
    for role in _comp.INST_ROLES:
        if role == "bass" or (S.notes.get(role) and S.inst.get(role)):
            parts.append({"part": role, "inst": S.inst.get(role), "name": "808" if S.inst.get(role) == "808" else _pretty(S.inst.get(role)),
                          "db": db(U.get(role, 1.0)), "new": bool(getattr(S, "replay", None))})
    for p_ in ("kick", "snare", "hats", "perc", "crash"):
        parts.append({"part": p_, "inst": None, "db": db(U.get(p_, 1.0)), "new": False})
    sec = [(n, round(b0 * S.bar_s), round(nb * S.bar_s)) for n, b0, nb in S.sections]
    return {"ok": True, "genre": S.genre, "bpm": round(S.bpm), "key": S.key, "sections": sec, "parts": parts, "secs": round(float(S.duration), 1),
            "kit": (pj.get("var") or {}).get("kit"), "808": "made" if _comp.made_808(S) else (pj.get("var") or {}).get("808"),
            "has_made_808": bool((getattr(S, "design", None) or {}).get("bass808")),
            "reroll": bool(getattr(S, "replay", None)), "choices": mixer_choices(),
            "own_drums": dict(getattr(S, "own_drums", None) or {}),            # his drum sounds in this beat (20 Dec)
            "own": {r_: [x for x in _comp.genre_own(S.genre) if _comp.role_fits(x, r_)] for r_ in _comp.SOUND_PARTS},   # Shuffle draws here
            "sound": {p_: {"tone": ((getattr(S, "design", None) or {}).get("tone") or {}).get(p_),
                           "shape": ((getattr(S, "design", None) or {}).get("shape") or {}).get(p_)} for p_ in _comp.SOUND_PARTS},
            "extras": {k_: n_ for k_, n_ in ((k_, sum(1 for _, p_, _ in S.drums if p_ == part_)) for k_, part_ in EDIT_EXTRAS.items()) if n_}}


def edit_beat(beat: str, changes: dict) -> str:
    """Re-plays a beat with the Mixer's changes as a NEW beat (<name>_mix.mp3) - the original is never touched.
    changes: {"volume": {part: dB}, "mute": [parts], "inst": {role: instrument}, "kit": id, "808": id, "reroll": [parts]}"""
    import copy as _copy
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
    if ch.get("reroll") or ch.get("inst"):                                 # another sound or tune: whether it stands out is found out again
        S.turned_down, S.turns = None, 0
    if ch.get("volume"):
        vol = dict(ed.get("volume") or {})
        vol.update({k: max(-30.0, min(12.0, float(v))) for k, v in ch["volume"].items() if k in _comp.MIX_PARTS})
        ed["volume"] = vol
        notes.append("volumes " + ", ".join(f"{k} {float(v):+g} dB" for k, v in ch["volume"].items() if k in _comp.MIX_PARTS))
    if ch.get("mute") is not None:
        ed["mute"] = [m for m in ch["mute"] if m in _comp.MIX_PARTS]
        if ed["mute"]:
            notes.append("muted " + ", ".join(ed["mute"]))
    samples = os.path.join(STUDIO_DIR, "samples")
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
        if k_ == "808" and v_ == "made":                                      # back to the 808 built for this beat (23 Dec)
            if ed.pop("sample_808", None):
                notes.append("808: this beat's own again")
            continue
        made_ = k_ == "808" and _comp.made_808(S) is not None                  # (picking even the listed one replaces the built one)
        if v_ and lib is not None and (v_ != var.get(k_) or made_) and v_ in (lib.kits() if k_ == "kit" else lib.flavours808()):
            if k_ == "808":
                ed["sample_808"] = True
            notes.append(f"{k_}: {'made for this beat' if made_ else var.get(k_)} -> {v_}")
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
            S2 = _comp.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"],
                               set(rp["available"]) if rp.get("available") else None, rp["felt_bpm"], rp["freedom"], None,
                               prefs=rp["prefs"], recent=rp["recent"], alt=random.randint(1, 10 ** 6), form_hist=rp.get("form_hist"),
                               follow=rp.get("follow"), hooks_pick=rp.get("hooks_pick"), variety=rp.get("variety", 1), style=rp.get("style") or "")
            if S2.sections != S.sections or S2.chords != S.chords:
                _warn("the new take didn't line up with this beat - kept the old parts")
            else:
                for p_ in rr:
                    if p_ == "drums":
                        S.drums, S.moves = S2.drums, getattr(S2, "moves", [])
                        ed.pop("extras_by", None)                             # (new hits, at their own strength)
                    else:
                        S.notes[p_] = S2.notes[p_]
                        S.art = dict(getattr(S, "art", None) or {})           # ... and how they are played (pedal, vibrato, lifted fingers)
                        S.art[p_] = dict((getattr(S2, "art", None) or {}).get(p_) or {})
                notes.append("new " + ", ".join("drum pattern" if p_ == "drums" else f"{p_} melody" for p_ in rr))
    if not notes:
        return _finish("ERROR: nothing to change - move a slider, pick another instrument or press New on a part first.")
    S.mix_edit = ed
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
                              project={"S": S, "var": var, "name": name, "note": f"Mixer edit of {name}: " + "; ".join(notes)})
    ev_ = res_["ev"]
    return _finish(f"SUCCESS\nengine: the studio's composer + real instruments (no AI audio) - Mixer edit\nbpm: {res_['bpm']}\n"
                   f"musical_key: {res_['key']}\n" + res_["text"] + f"\nverdict: {ev_['verdict']} {ev_.get('score10', '?')}/10\n" + _critique_line(ev_))


def pro_export(beat: str, what=None) -> str:
    """23 Dec (MooNxShaDoOW: "make it in a way that suits our layout and works best for pros"): a beat for FL Studio, Ableton,
    Logic...: <beats>/Pro Exports/<beat>/ with one 24-bit WAV per instrument, the MIDI, the WAV master and the mix before
    mastering. The beat is re-played from its saved project - the MP3 is never touched. what: some of stems / midi / master / mix."""
    import copy as _copy
    import pro_export as _px
    name = os.path.splitext(os.path.basename(str(beat)))[0]
    pj = _load_project(name)
    if not pj:
        return _finish("ERROR: this beat was made before the Mixer existed, so its parts can't be exported. Make a new beat and export that one.")
    want = [w for w in ("stems", "midi", "master", "mix") if w in (what or ("stems", "midi", "master", "mix"))]
    if not want:
        return _finish("ERROR: nothing was picked to export.")
    _STAGE["t_marks"] = [("start", time.time())]
    S, var = _copy.deepcopy(pj["S"]), dict(pj.get("var") or {})
    out_dir = os.path.join(BEATS_DIR, "Pro Exports", name)
    tmp = tempfile.mkdtemp(prefix="pro_export_")
    try:
        box = os.path.join(tmp, name)
        os.makedirs(box)
        info = _px.info(S, name, _comp)
        if "midi" in want:
            info["midi"] = _px.write_midi(S, os.path.join(box, "MIDI"), info, _comp)
            _tmark("MIDI")
        if set(want) & {"stems", "mix", "master"}:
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
                if "stems" in want:
                    info["stems"] = _px.write_stems(out.pop("parts"), os.path.join(box, "Stems"), info, S, _pretty)
                    _tmark("stems")
                if "mix" in want:
                    _px.wav24(os.path.join(box, f"{info['tag']} - Unmastered mix.wav"), out["mix"] * _px.HEADROOM)
                    info["mix"] = True
                if "master" in want:
                    mw = os.path.join(tmp, "master_src.wav")
                    r_ = _composed_beat(S.genre, "", None, "", None, float(S.duration), 1, "", False,
                                        project={"S": S, "var": var, "name": name, "out": out, "master_wav": mw})
                    if not os.path.isfile(mw):
                        raise RuntimeError("the WAV master wasn't made")
                    y_, sr_ = sf.read(mw, dtype="float32", always_2d=True)
                    _px.wav24(os.path.join(box, f"{info['tag']} - Master.wav"), y_ * 10 ** (r_["cut_db"] / 20.0), sr_)
                    info["master"] = True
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
                   f"export_stems: {len(info.get('stems') or [])}\nexport_mb: {mb:.0f}")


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
            base_name = f"{str(v.get('kit', '')).replace('_', ' ')} {ms_.PART_NAMES.get(v.get('part'), v.get('part', ''))}"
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
    ctx_kit = kit if part != "808" else "classic"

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
        base_ = ms_.drum_source(lib, part, kit, recipe, sr)                  # (with his Layer, if any)
        if base_ is None:
            return ""
        mine_ = ms_.process_drum(base_, recipe, kind)
        r_ = ms_.clean_recipe(recipe, kind)
        tk_ = ms_.drum_takes(mine_, float(r_.get("vary", 0.5)), 3, seed=7, part=part)   # his Hit variation, heard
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
        if lib_ is None or kit_ not in (lib_.flavours808() if part_ == "808" else lib_.kits()):
            return ""
        kind_ = "808" if part_ == "808" else "drum"
        r = ms_.clean_recipe(recipe, kind_)
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        h = hashlib.sha1(json.dumps([part_, kit_, r, genre], sort_keys=True).encode()).hexdigest()[:12]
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
        ok_ = lib is not None and kit_ in (lib.flavours808() if part_ == "808" else lib.kits())   # a real kit / 808 (the
        ok_ = ok_ and (lib.bass808(kit_, 24, 44100) is not None if part_ == "808"                 # library would quietly
                       else lib.drum(ms_.DRUM_PARTS[part_][0], kit_, 44100, ms_.DRUM_PARTS[part_][1]) is not None)   # use 'classic')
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


def mine_import(tok: str, name: str, kind: str = "auto") -> dict:
    import my_sounds as ms_
    _reserve_names(ms_)
    samples = os.path.join(STUDIO_DIR, "samples")
    tok = re.sub(r"[^a-z0-9]", "", str(tok).lower())[:24]
    d = os.path.join(_mine_dir(), "_incoming", tok)
    if not tok or not os.path.isdir(d):
        return {"ok": False, "why": "no files arrived"}
    paths = sorted(os.path.join(d, f) for f in os.listdir(d))
    try:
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
