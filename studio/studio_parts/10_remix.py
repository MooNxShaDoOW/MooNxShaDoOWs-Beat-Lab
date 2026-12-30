"""MooNxShaDoOW's Beat Lab - studio part 10: Mode 2A/2B: swaps and remixes in a new genre (your vocals stay), check / rate / revise.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
def _vocal_remix_core(song_query_or_file, style_tags, output_name: str, seed, mode: str, strength_override=None, name_suffix: str = "",
                      force_cover: bool = False, _carry: list | None = None) -> str:
    """Shared engine for Mode 2A ('swap': keep the original groove and drums pattern, new instruments)
    and Mode 2B ('restyle': keep only melody/chords/vocals, new genre arrangement). Original vocals on top.
    Both are played by the studio's composer with its real instruments - nothing else."""
    lim_ = _mode2_limits(style_tags, mode)
    if lim_:
        return _finish(lim_)
    force_cover = False   # the AI 'cover' engine is retired
    bad_ = _folder_trouble()
    if bad_:
        return _finish(bad_)
    real_src, title = _resolve_song(song_query_or_file)
    _LAST_SRC["path"] = real_src
    real_dur = float(librosa.get_duration(path=real_src))
    full_dur = int(max(MIN_DUR, min(REMIX_MAX_DUR, round(real_dur))))   # the whole song, ending included
    if real_dur > REMIX_MAX_DUR:
        _warn(f"song is {int(real_dur)}s, remix covers the first {REMIX_MAX_DUR}s")
    y, sr = librosa.load(real_src, sr=22050, duration=45)
    raw_bpm = round(float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0]), 1)
    work_dir = tempfile.mkdtemp(prefix=f"remix_{mode}_")
    try:
        orig = _cached_split(real_src)
        try:   # the cleanest vocal the installed models can give (vocal-only models + leftover-music cleanup)
            orig = _clean_vocals(real_src, orig)
        except Exception as e:
            _warn(f"clean vocal pass skipped ({str(e)[-80:]}) - used the standard vocal")
        y_inst, _ = librosa.load(orig["harmony_all"], sr=22050, duration=45)
        y_drm, _  = librosa.load(orig["drums"], sr=22050, duration=45)
        y_bas, _  = librosa.load(orig["bass"], sr=22050, duration=45)
        y_vox, _  = librosa.load(orig["vocals"], sr=22050, duration=45)
        key_str = _detect_key(y_inst, sr)
        src_genre, src_how = _detect_genre(title, orig["harmony_all"])
        src_genre, src_how = _measured_genre(orig, src_genre, src_how)
        bpm, _ = _analyze_rhythm_and_pitch(y_drm, y_bas, y_inst, y_vox, sr, raw_bpm)
        bpm = _robust_bpm(real_src, orig["drums"], bpm) or bpm
        if _rp is not None:
            try:   # the exact tempo (a grid at 99 under a 100.00 BPM song drifts ~2 s by the end)
                bpm = _rp.refine_tempo(orig["drums"], 44100, float(bpm))
            except Exception as e:
                _warn(f"exact tempo skipped ({str(e)[-60:]})")
        bpm_int = int(round(bpm))
        if str(style_tags).strip().lower().startswith("surprise"):   # no genre asked: a genre the song is NOT
            # picked ONCE per remix: an automatic remake keeps it (a phonk build once got a 'GFunk' file name)
            style_tags = _SURPRISE_PICK.get("g") or _surprise_genre(src_genre, bpm)
            _SURPRISE_PICK["g"] = style_tags
            _SPEC_CTX["core"] = _wanted_instruments(style_tags)
            _GENRE_EVIDENCE["picked"] = style_tags

        seed_val = _parse_seed(seed)
        style_text = style_tags if isinstance(style_tags, str) else ", ".join(map(str, style_tags))
        _SPEC_CTX["genre"] = next(iter(_genres_in_text(style_text)), "") or src_genre   # the Instrument Specialist's yardstick
        _REMIX_STAGE.pop("groove", None)   # this remix's own groove only
        _REMIX_STAGE.pop("lineup", None)
        exs_ = _examples_for(mode, style_text)
        push_ = list(dict.fromkeys(w for ex in exs_ for w in (ex.get("push") or []) if w not in style_text))[:3]
        if push_:
            style_text += ", " + ", ".join(push_)   # the direction of MooNxShaDoOW's good examples
        if mode == "restyle":   # the new genre's instruments, played its way (a swap uses the instruments MooNxShaDoOW named)
            g_r = next((x for x in _genres_in_text(style_text) if x in INSTRUMENT_GUIDE), "")
            moved = list(dict.fromkeys(k for ex in exs_ for k in ((ex.get("instr_moves") or {}).get("in") or [])
                                       if k not in GENRE_AVOID.get(g_r, []) and k not in VOICE_LIKE))
            first = [c for c in _genre_instruments(g_r) if c["name"] in moved] if g_r else []
            add_r = _instr_prompt(first + [c for c in _genre_instruments(g_r) if c not in first], style_text) if g_r else []
            if add_r:   # Instrument Specialist: right after the first words (MooNxShaDoOW's own words stay first)
                head_, _, rest_ = style_text.partition(", ")
                style_text = head_ + ", " + ", ".join(add_r) + (", " + rest_ if rest_ else "")
            style_text, gv_r = _add_groove(style_text, g_r, after=1 + len(add_r))   # the new genre's rhythm, stated firmly
            if gv_r:
                _REMIX_STAGE["groove"] = gv_r
        gen_raw_wav = os.path.join(work_dir, "generated.wav")
        strength = REMIX_STRENGTH[mode] if strength_override is None else float(strength_override)
        keep_orig_drums = False
        new = None
        g_comp = _comp.genre_of(style_text) if (_comp is not None and _rc is not None and mode == "restyle") else None
        _REMIX_STAGE.pop("tempo", None)
        if g_comp:   # does the song's tempo fit the new genre? (18 Dec: boom bap at 115, drill at 93 - no drums can fix that)
            fit_ = _tempo_fit(float(bpm), g_comp)
            _REMIX_STAGE["tempo"] = fit_
            if fit_["stretch"] != 1.0:
                try:   # the vocal (and every stem) gently faster / slower - pitch unchanged
                    orig = _stretch_stems(orig, fit_["stretch"], work_dir)
                    bpm = float(bpm) * fit_["stretch"]
                    bpm_int = int(round(bpm))
                    full_dur = int(round(full_dur / fit_["stretch"]))
                    real_dur = real_dur / fit_["stretch"]
                except Exception as e:
                    _warn(f"tempo stretch skipped ({str(e)[-80:]}) - built at the song's own tempo")
                    fit_.update(stretch=1.0, fits=fit_["fits_unstretched"])
            if not fit_["fits"]:
                _warn(fit_["advice"])
        hooks_hint_ = None   # 19 Dec: the song's choruses from its synced lyrics (the Researcher) - where the hooks really are
        try:
            th_h = _RESEARCH.get("thread")
            if th_h is not None:
                th_h.join(timeout=15)
            st_h = ((_RESEARCH.get("song") or {}).get("structure") or {})
            k_h = float((_REMIX_STAGE.get("tempo") or {}).get("stretch") or 1.0) or 1.0
            if st_h.get("chorus_spans") and abs(float(st_h.get("duration") or 0) - float(real_dur) * k_h) <= 8.0:
                hooks_hint_ = [(float(a_) / k_h, float(b_) / k_h) for a_, b_ in st_h["chorus_spans"]]   # the stretched timeline
        except Exception:
            hooks_hint_ = None
        if g_comp:
            # MODE 2B, COMPOSED (MooNxShaDoOW 16 Dec): the studio PLAYS the new genre with real instruments on the song's own
            # tempo, chords and structure - the AI backing of a trap remix didn't sound like trap
            try:
                new, desc_c, S_c, var_c = _rc.build_backing(orig, bpm, key_str, float(full_dur), g_comp,
                                                            os.path.join(STUDIO_DIR, "samples"), _slib(), os.path.join(work_dir, "composed"),
                                                            FFMPEG, seed=seed_val if isinstance(seed_val, int) and seed_val >= 0 else None,
                                                            words=style_text, hooks_hint=hooks_hint_)
                method = "composed"
                method_line = f"method: composed - {desc_c[:400]}"
                _REMIX_STAGE["song_hooks"] = list(getattr(S_c, "song_hooks", []) or [])
                _REMIX_STAGE["composed"] = {"genre": g_comp, "variant": var_c.get("label", ""),
                                            "checks": [("OK " if o_ else "FIX ") + r_ for o_, r_ in S_c.checks]}
            except Exception as e:
                new = None
                _warn(f"composed remix failed ({str(e)[-100:]})")
        words_2a = style_tags if isinstance(style_tags, str) else ", ".join(map(str, style_tags))
        if new is None and mode == "swap" and _comp is not None and _rc is not None:
            # MODE 2A, COMPOSED (MooNxShaDoOW 16 Dec): the song's own drums + bass stay (the real groove); the instruments he
            # named replay its chords and melody loop - only if the studio has those instruments
            try:
                asked_ = _comp.asked_instruments(words_2a, _ins.available(os.path.join(STUDIO_DIR, "samples"), FFMPEG))
                if asked_:
                    lineup_ = _orig_lineup(orig.get("harmony_all"))   # what the original plays - each gets a close replacement
                    _REMIX_STAGE["lineup"] = list(lineup_)
                    new, desc_c, S_c, var_c = _rc.build_backing(orig, bpm, key_str, float(full_dur), src_genre or "hip hop",
                                                                os.path.join(STUDIO_DIR, "samples"), _slib(), os.path.join(work_dir, "composed"),
                                                                FFMPEG, seed=seed_val if isinstance(seed_val, int) and seed_val >= 0 else None,
                                                                words=words_2a, swap=True, orig_instruments=lineup_, hooks_hint=hooks_hint_)
                    method = "composed"
                    keep_orig_drums = True
                    method_line = f"method: composed - {desc_c[:400]}"
                    _REMIX_STAGE["song_hooks"] = list(getattr(S_c, "song_hooks", []) or [])
                    _REMIX_STAGE["composed"] = {"genre": src_genre or "hip hop", "variant": "the song's own drums",
                                                "checks": [("OK " if o_ else "FIX ") + r_ for o_, r_ in S_c.checks]}
                else:
                    _warn("none of the instruments asked for are in the studio's kit")
            except Exception as e:
                new = None
                _warn(f"composed swap failed ({str(e)[-100:]})")
        if new is None:   # nothing else can play it - say so
            raise RuntimeError("the composer couldn't play this remix - " + ("; ".join(_WARNINGS[-2:]) or "unknown reason"))

        default_name = f"{_name_part(title, 'Song', 32)}_{_guess_genre(style_tags if isinstance(style_tags, str) else ' '.join(map(str, style_tags))) or 'New'}_Remix"
        safe_out = (re.sub(r"[^a-zA-Z0-9_-]+", "_", re.sub(r"(?i)\.mp3$", "", str(output_name or ""))).strip("_") or default_name) + name_suffix
        final_mp3 = _unique_path(os.path.join(BEATS_DIR, f"{safe_out}.mp3"))
        stems_folder = _stems_dir_for(os.path.splitext(os.path.basename(final_mp3))[0])
        drums_src = orig["drums"] if keep_orig_drums else new["drums"]
        _gv_keep = _REMIX_STAGE.get("groove")
        _cp_keep = _REMIX_STAGE.get("composed") if method == "composed" else None
        _hk_keep = _REMIX_STAGE.get("song_hooks") if method == "composed" else None
        _tf_keep = _REMIX_STAGE.get("tempo")
        _REMIX_STAGE.clear()
        if _tf_keep:
            _REMIX_STAGE["tempo"] = _tf_keep
        if _cp_keep:
            _REMIX_STAGE["composed"] = _cp_keep
        if _hk_keep:
            _REMIX_STAGE["song_hooks"] = _hk_keep
        if orig.get("vocals_report"):
            _REMIX_STAGE["vocals_report"] = orig["vocals_report"]
        if _gv_keep:
            _REMIX_STAGE["groove"] = _gv_keep   # the groove was planned before this point
        _REMIX_STAGE["examples"] = exs_
        _REMIX_STAGE.update(mode=mode, method=method_line, said=_remix_meeting(mode, title, src_genre, style_text, bpm_int, key_str, keep_orig_drums))
        # the ORIGINAL song is the yardstick: its own vocal/drum lock + drum steadiness, and do the new instruments
        # still play its chords/melody? (released songs can measure "off the beat" in absolute numbers)
        ref_ = {"drums_original": bool(keep_orig_drums)}
        try:
            ref_["vocal_lock_ref"], ref_["steadiness_ref"] = _tc.lock_of(orig["drums"], orig["vocals"], FFMPEG)
            hm_ = _tc.harmony_match(orig["harmony_all"], new["harmony_all"], FFMPEG)
            if hm_:
                ref_["harmony_match"], ref_["harmony_base"] = hm_
        except Exception as e:
            _warn(f"original-song comparison skipped ({str(e)[-60:]})")
        _REMIX_STAGE["ref"] = ref_
        if _carry:
            _REMIX_STAGE["review"] = list(_carry)
        hm_gap = (ref_["harmony_match"] - ref_["harmony_base"]) if "harmony_match" in ref_ else None
        if method == "complete" and hm_gap is not None and hm_gap < 0.08 and mode == "restyle":
            # a GENRE swap: the vocal-locked take has the better groove, a rebuild on the original chords keeps the
            # harmony - make both, the team judges both and keeps the better (see _remix_takes)
            _REMIX_STAGE["try_cover"] = (f"the vocal-locked take ignores the original chords ({ref_['harmony_match']:.2f} vs chance "
                                         f"{ref_['harmony_base']:.2f}) - also building one on the original chords to compare")
        elif method == "complete" and hm_gap is not None and hm_gap < 0.08:
            # PRODUCER, before the master: the new instruments ignored the song's chords -> it won't feel like the
            # same song. A new seed of the same method rarely fixes that; rebuild FOLLOWING the original backing.
            _checkpoint(getattr(_CUR_JOB, "id", 0))
            note_ = (f"Producer (complained): the new instruments ignore the original chords/melody "
                     f"({ref_['harmony_match']:.2f} vs chance {ref_['harmony_base']:.2f}) -> rebuilt following the original backing")
            _log_line_remix(note_)
            return _vocal_remix_core(song_query_or_file, style_tags, output_name, seed_val, mode, strength_override, name_suffix,
                                     force_cover=True, _carry=[note_])
        # PRODUCER, before the master: plays with the arrangement on the song's own bar grid - a drop before each hook,
        # phrase-end moments with the real kit, (2B) hooks lift. How much: the words MooNxShaDoOW used (remix_producer.freedom_from).
        if _rp is not None and bpm_int:
            try:
                fr_ = _rp.freedom_from(style_text, default=1)
                kit_ = "classic"
                lib_ = _slib()
                if lib_ is not None:
                    try:
                        kit_ = (lib_.pick(style_text if mode == "restyle" else (src_genre or style_text)) or {}).get("kit") or "classic"
                    except Exception:
                        kit_ = "classic"
                d_new, b_new, mv_ = _rp.producer_pass(orig["vocals"], drums_src, new["bass"], os.path.join(work_dir, "producer"),
                                                      float(bpm), mode, lib_, kit_, fr_, seed=int(seed_val or 0) % 100000,
                                                      hooks=_REMIX_STAGE.get("song_hooks") if method == "composed" else None)
                drums_src, new["bass"] = d_new, b_new
                # MooNxShaDoOW's producer tag: in the first stretch where nobody sings, ending on a beat right before the voice
                tg_, tgn_ = _rp.load_tag(os.path.join(STUDIO_DIR, "samples"), sf.info(new["harmony_all"]).samplerate)
                if tg_ is not None:
                    v_, vsr_ = sf.read(orig["vocals"], dtype="float32", always_2d=True)
                    d_, _ = sf.read(drums_src, dtype="float32", always_2d=True)
                    bpm_g = float(bpm_int)
                    while bpm_g < 100:
                        bpm_g *= 2
                    bt_, _ = _rp.beat_grid(d_, vsr_, bpm_g, song_bpm=float(bpm_int))
                    te_ = _rp.vocal_free_end(v_, vsr_, len(tg_) / vsr_, bt_)
                    if te_ is not None:
                        mel_tag = os.path.join(work_dir, "producer", "melody_tag.wav")
                        shutil.copyfile(new["harmony_all"], mel_tag)
                        st_ = _rp.place_tag(mel_tag, tg_, te_)
                        if st_ is not None:
                            new["harmony_all"] = mel_tag
                            mv_ = list(mv_) + [f"producer tag '{tgn_}' at {int(st_ // 60)}:{int(st_ % 60):02d} (no vocal there)"]
                    else:
                        mv_ = list(mv_) + ["no producer tag: the vocal never leaves room for it without covering the singer"]
                _REMIX_STAGE["producer_moves"] = (["strict", "normal", "special"][fr_], kit_, mv_)
            except Exception as e:
                _warn(f"producer pass skipped ({str(e)[-80:]})")
        # ENGINEER, before the master: is the kept vocal clear over the NEW backing? (pro releases: about +2..+11 dB)
        vox_gain = 0.0
        try:
            vp = _tc.vocal_presence(orig["vocals"], [drums_src, new["bass"], new["harmony_all"]], REMIX_VOX_LIFT_DB, FFMPEG)
            vs_ex = [ex["vocal"]["over_db"] for ex in exs_ if ex.get("vocal")]
            ex_v = float(np.median(vs_ex)) if vs_ex else None   # all matching examples count, not just the newest
            if ex_v is None:
                ex_v = _example_vocal(mode)
            if vp and vp["over_db"] < NO_VOICE_DB:                            # an instrumental: there is nobody to turn up, and nothing "buried"
                _warn("no singing was found in this song, so the remix has none either")
            elif vp and ex_v is not None:   # MooNxShaDoOW's example sets the target (kept inside what releases do)
                tgt = max(2.0, min(12.0, float(ex_v)))
                if abs(vp["over_db"] - tgt) > 2.5:
                    vox_gain = round(max(-6.0, min(4.0, tgt - vp["over_db"])), 1)
                vp2 = _tc.vocal_presence(orig["vocals"], [drums_src, new["bass"], new["harmony_all"]], REMIX_VOX_LIFT_DB + vox_gain, FFMPEG) if vox_gain else vp
                _REMIX_STAGE["vocal"] = {"before": vp, "after": vp2 or vp, "gain": vox_gain}
            elif vp:
                if vp["over_db"] < 2.0 or vp["masked"] > 0.45:
                    vox_gain = round(min(4.0, max(1.0, 4.0 - vp["over_db"])), 1)
                elif vp["over_db"] > 9.0:
                    vox_gain = round(max(-6.0, min(-1.0, 6.0 - vp["over_db"])), 1)   # the middle of what releases do (+2..+11): at +9 the beat was gone
                vp2 = _tc.vocal_presence(orig["vocals"], [drums_src, new["bass"], new["harmony_all"]], REMIX_VOX_LIFT_DB + vox_gain, FFMPEG) if vox_gain else vp
                _REMIX_STAGE["vocal"] = {"before": vp, "after": vp2 or vp, "gain": vox_gain}
        except Exception as e:
            _warn(f"vocal balance check skipped ({str(e)[-60:]})")
        os.makedirs(stems_folder, exist_ok=True)
        shutil.copyfile(orig["vocals"], os.path.join(stems_folder, "vocals.wav"))
        shutil.copyfile(drums_src, os.path.join(stems_folder, "drums.wav"))
        shutil.copyfile(new["bass"], os.path.join(stems_folder, "bass.wav"))
        shutil.copyfile(new["harmony_all"], os.path.join(stems_folder, "melody.wav"))
        made_ = os.path.join(work_dir, "finished_" + os.path.basename(final_mp3))
        _sidechain_vocal_master(orig["vocals"], drums_src, new["bass"], new["harmony_all"], made_, float(full_dur),
                                fade=6.0 if real_dur > REMIX_MAX_DUR else 2.5, vocal_gain_db=vox_gain)   # longer fade when the song had to be cut
        _name_remix(made_, title, g_comp or src_genre, _short_key(key_str), bpm)
        final_mp3 = _deliver(made_, final_mp3)
        ok, why = _verify_audio_quality(final_mp3)
        if not ok:
            _warn(f"final mix quality check: {why}")
        chk = _check(final_mp3, stems_folder)
        chk.update(_REMIX_STAGE.get("ref") or {})
        _LAST_CHECK.update(_REMIX_STAGE.get("ref") or {})
        vs_ = _REMIX_STAGE.get("vocal")
        if vs_:
            chk.update(vocal_over_db=vs_["after"]["over_db"], vocal_masked=vs_["after"]["masked"], vocal_fix_db=vs_["gain"] or None)
            _LAST_CHECK.update(vocal_over_db=chk["vocal_over_db"], vocal_masked=chk["vocal_masked"], vocal_fix_db=chk["vocal_fix_db"])
        backing_wav = ""
        if _cr is not None:   # the new instrumental without vocals, so the critic judges the genre of the BEAT
            try:
                backing_wav = os.path.join(work_dir, "backing_for_critic.wav")
                parts_ = ([] if keep_orig_drums else [drums_src]) + [new["bass"], new["harmony_all"]]
                cmd_ = [FFMPEG, "-y", "-v", "error"]
                for p_ in parts_:
                    cmd_ += ["-i", p_]
                subprocess.run(cmd_ + ["-filter_complex", f"amix=inputs={len(parts_)}:normalize=0", "-t", str(full_dur), "-ac", "1",
                                       "-ar", "48000", backing_wav], check=True, capture_output=True)
            except Exception:
                backing_wav = ""
        _SPEC_CTX.pop("backing_segs", None)
        if backing_wav and _cr is not None:   # 19 Dec: the Instrument Specialist listens to the new instruments WITHOUT
            try:                              # the vocal on top ('trap hi-hats missing in 22 of 23 sections' under a rapper)
                _SPEC_CTX["backing_segs"] = (os.path.basename(final_mp3), _cr.segment_embs(backing_wav, FFMPEG))
            except Exception:
                pass
        if KEEP_STEMS:                                                        # as Settings says: small MP3s, not four huge WAVs
            _export_beat_stems({"vocals": orig["vocals"], "drums": drums_src, "bass": new["bass"], "harmony_all": new["harmony_all"]}, final_mp3, stems_folder, voice=True)
            for k_ in ("vocals", "drums", "bass", "melody"):
                try:
                    os.remove(os.path.join(stems_folder, k_ + ".wav"))
                except OSError:
                    pass
        _drop_temp_stems(stems_folder)
        _LAST_FILE["path"] = final_mp3
        if _cr is not None:   # lets the critic judge "still the same song?" and the genre of the new beat
            _cr.remember_source(final_mp3, real_src, FFMPEG, backing_path=backing_wav or None)
        return _finish((f"SUCCESS\nfile: {final_mp3}\nsource_title: {title}\n" + (f"source_genre: {src_genre} ({src_how})\n" if src_genre else "") + f"bpm: {bpm_int}\nmusical_key: {key_str}\n"
                + "".join(f"hook {i_ + 1}: {_mmss(a_)} (the song's own chorus)\n" for i_, (a_, b_) in enumerate((_REMIX_STAGE.get("song_hooks") or [])[:3]))
                + f"duration_sec: {full_dur}\nseed: {seed_val}\n{method_line}\nengine: the studio composer + real instruments (no AI audio)\n"
                + (f"producer: {'; '.join(_REMIX_STAGE['producer_moves'][2][:6])}\n" if _REMIX_STAGE.get("producer_moves") else "") + (f"stems: {stems_folder}\n" if KEEP_STEMS else "") + f"{_tc.short_line(chk)}"))
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

_URL_RE = re.compile(r"https?://\S+")
_REMIX_STAGE = {}
NO_VOICE_DB = -30.0   # what a separator leaves in the vocal track of a song without a singer; a quiet singer is 10 to 15 dB under the music


def _renamed(txt: str, was: str, now: str) -> str:
    """A take's answer after it got its new name (its stems folder too)."""
    return txt if was == now else txt.replace(was, now).replace(_stems_for(was), _stems_for(now))



def _log_line_remix(text: str) -> None:
    try:
        with open(os.path.join(LOG_DIR, "generation_log.txt"), "a", encoding="utf-8") as fh:
            fh.write(f"{_stamp()} remix review: {text}\n")
    except Exception:
        pass
REMIX_LUFS = -10.5   # remix master: one fixed gain to this (composed backing - the verse/hook contrast stays)
REMIX_VOX_LIFT_DB = 3.0   # the remix master lifts the vocal ~3 dB over its raw stem (EQ, compressor, +1.8 dB) and ducks the melody


def _tempo_feel(style: str, bpm: float) -> str:
    """A vocal-locked remix keeps the song's tempo. If the target genre lives at about half (reggae at 75 under a
    136 BPM song) or double that tempo, play it the way producers do: a half-time / double-time feel over the same grid."""
    g = next((x for x in _gs.GENRES if x["name"] in _genres_in_text(style)), None)
    if not g or not g.get("bpm") or not bpm:
        return ""
    r = float(bpm) / float(g["bpm"])
    if 1.55 <= r <= 2.5:
        return f"half-time {g['name']} feel at {bpm:.0f} bpm (grooves like {bpm / 2:.0f} bpm)"
    if 0.4 <= r <= 0.65:
        return f"double-time {g['name']} feel at {bpm:.0f} bpm (grooves like {bpm * 2:.0f} bpm)"
    return ""


_SURPRISE_USED = set()   # genres already used in this run of remixes (named or picked)
_SURPRISE_PICK = {}      # this remix's picked genre (kept for its automatic remake)
_SURPRISE_POOL = ["drill", "trap", "phonk", "rage", "plugg", "g-funk", "boom bap", "lo-fi", "r&b"]   # the composer plays these


def _surprise_genre(src_genre: str, bpm: float = 0.0) -> str:
    """A genre for a remix nobody named: one the composer plays well, never the song's own, never one already used -
    and, when possible, one whose tempo range fits the song (the vocal keeps its tempo: x0.5 / x1 / x2 only)."""
    src = str(src_genre or "").lower()
    pool = [g for g in _SURPRISE_POOL if g != src and g not in _SURPRISE_USED] or [g for g in _SURPRISE_POOL if g != src]
    if bpm:
        try:
            import genre_dna as _gd_
            fits = [g for g in pool if any(_gd_.dna(g)["bpm"][0] - 4 <= bpm * k <= _gd_.dna(g)["bpm"][1] + 4 for k in (0.5, 1, 2))]
            pool = fits or pool
        except Exception:
            pass
    g = random.choice(pool)
    _SURPRISE_USED.add(g)
    return g


_FP_FAMILY = {"trap", "drill", "phonk", "rage", "plugg", "g-funk", "boom bap", "lo-fi", "hip hop", "r&b", "rap"}


def _measured_genre(stems: dict, genre: str, how: str) -> tuple:
    """The Researcher MEASURES the song's genre from its separated drums, bass and melody (hat rolls, 3+3+2 drill
    hats, 808 sub depth, tempo, how dark the melody is) - the listening model judges the overall colour and once
    called a dark trap song 'lo-fi'. A confident measurement decides within the hip-hop family it can measure;
    other genres (rock, pop...) keep what the internet/listening found."""
    _GENRE_EVIDENCE.clear()
    if _gf is None or not all(stems.get(k) and os.path.exists(stems[k]) for k in ("drums", "bass", "harmony_all")):
        return genre, how
    if genre and genre not in _FP_FAMILY and _gs_fam(genre) not in ("hip hop", "r&b"):
        return genre, how
    try:
        g, conf, ev, _f = _gf.detect(stems["drums"], stems["bass"], stems["harmony_all"])
    except Exception as e:
        _warn(f"genre measurement skipped ({str(e)[-80:]})")
        return genre, how
    if not g:
        _GENRE_EVIDENCE.update(text=f"measured: no clear genre ({ev}) - kept {genre or 'unknown'}")
        return genre, how
    # a well-documented song's genre (the Researcher found it on Wikipedia / MusicBrainz) wins over the drum measurement
    # (18 Dec: Ice Cube 1994, Wikipedia 'g-funk', was measured 'lo-fi' and remixed from the wrong starting point)
    th_ = _RESEARCH.get("thread")
    if th_ is not None:
        th_.join(timeout=30)
    doc_ = str((_RESEARCH.get("song") or {}).get("genre") or "").lower()
    if doc_ and doc_ in _FP_FAMILY and g != doc_:
        _GENRE_EVIDENCE.update(text=f"documented as {doc_} (internet); the drums measured like {g} - the documented genre is kept")
        return doc_, "the song's documented genre (internet)" + (f"; measured {g}" if g else "")
    if g == genre:
        _GENRE_EVIDENCE.update(text=f"measured: {g}, confirms it - {ev}")
        return genre, f"{how} + measured ({ev})" if how else f"measured ({ev})"
    _GENRE_EVIDENCE.update(text=f"measured: {g} (sure {int(conf * 100)}%) - {ev}"
                                + (f"; the listening model said {genre}, measurement wins" if genre else ""))
    return g, f"measured by the Researcher ({ev})" + (f"; listening model said {genre}" if genre else "")


def _remix_meeting(mode, title, src_genre, style, bpm, key, orig_drums) -> list:
    """Pre-production for 2A/2B: what each member plans for THIS song before anything is generated."""
    said = []
    th = _RESEARCH.get("thread")
    if th is not None:
        th.join(timeout=60)
        _RESEARCH["thread"] = None
    for nt in ((_RESEARCH.get("song") or {}).get("notes") or [])[:2] + (_RESEARCH.get("notes") or [])[:1]:
        said.append(("Researcher", nt))
    if src_genre:
        said.append(("Researcher", f"the original '{title[:60]}' is {src_genre}, {bpm} BPM, {key}"))
    tf_ = _REMIX_STAGE.get("tempo") or {}
    if tf_.get("note"):
        said.append(("Producer", tf_["note"]))
    if _GENRE_EVIDENCE.get("text"):
        said.append(("Researcher", _GENRE_EVIDENCE["text"]))
    if _GENRE_EVIDENCE.get("picked"):
        said.append(("Producer", f"no genre was asked - I picked {_GENRE_EVIDENCE['picked']} (the song is {src_genre or 'another genre'})"))
    if mode == "swap":
        said.append(("Producer", f"keep the original groove{' and its real drums' if orig_drums else ''}, replace the instruments with: {style}"
                                 " - it must still feel like the same song"))
        if _REMIX_STAGE.get("lineup"):
            said.append(("Instrument Specialist", "the original plays " + ", ".join(_REMIX_STAGE["lineup"])
                          + " - each one gets a close replacement in the same job, so the song stays itself"))
        said.append(("Rapper", "the original drums stay, so the flow stays locked" if orig_drums else
                               f"the new drums must stay on the vocal's {bpm} BPM grid - checked by the vocal/drum lock"))
        said.append(("A&R", "people who know the song should recognise it in the first seconds"))
    else:
        sig = next((x["caption"] for x in _gs.GENRES if x["name"] in _genres_in_text(style)), "")
        feel = _tempo_feel(style, bpm)
        try:
            import genre_dna as _gd_
            g_m = _comp.genre_of(style) if _comp is not None else None
            if g_m:
                said.append(("Producer", f"the {g_m} DNA I build to: " + "; ".join(_gd_.dna(g_m)["traits"][:3])))
                av_ = _gd_.dna(g_m).get("avoid") or []
                if av_:
                    said.append(("Rapper", f"for {g_m} the pocket must not have: {av_[0]}"))
        except Exception:
            pass
        said.append(("Producer", f"rebuild the whole backing as {style} in {key}" + (f" ({sig})" if sig else "")
                     + f"; {feel or f'at {bpm} BPM'} - the vocal's tempo stays; melody and chords stay so the song is recognisable"))
        said.append(("Rapper", f"the new drums must land on the vocal's {bpm} BPM grid - checked by the vocal/drum lock"))
        said.append(("A&R", f"must clearly read as {style} while the hook stays the one people know"))
    exs_m = _REMIX_STAGE.get("examples") or []
    for ex in exs_m:
        said.append(("Producer", f"learned from your example '{ex['title'][:60]}'" + (": " + "; ".join(ex["moves"][:3]) if ex.get("moves") else
                                 f": a {ex.get('target_genre') or ex.get('genre')} sound with {ex.get('profile', {}).get('bass', 0) * 100:.0f}% bass")))
    vs_m = [ex["vocal"]["over_db"] for ex in exs_m if ex.get("vocal")]
    if vs_m:
        tgt_m = max(2.0, min(12.0, float(np.median(vs_m))))
        said.append(("Engineer", f"your examples put the vocal {', '.join(f'{v:+.1f}' for v in vs_m)} dB over the backing - "
                                 f"aiming at {tgt_m:+.1f} dB (never under +2, so it can't get buried)"))
    said.append(("Singer", "the original vocal stays untouched - it must sit clearly on top of the new instruments, not get buried"))
    said.append(("Engineer", "the vocal ducks the new melody; I check the vocal level against real releases (+2..+11 dB over the backing) before the master"))
    said.append(("DJ", "keep the original's intro and ending; fade out cleanly"))
    return said


def _remix_report(ev: dict, chk: dict, extra: str = "") -> str:
    """The team's write-up for a 2A/2B remix: meeting -> build -> review -> plan vs result -> final panel."""
    mode = _REMIX_STAGE.get("mode", "swap")
    L = ["=== STUDIO SESSION REPORT (" + ("Remix - swap instruments" if mode == "swap" else "Remix - new genre, the song's vocals") + ") ==="]
    L.append("1) TEAM MEETING - what each member planned BEFORE generation")
    L += [f"   {r_} ({'looked up' if r_ == 'Researcher' else 'plans'}): {x_}" for r_, x_ in _REMIX_STAGE.get("said") or []] or ["   (no meeting)"]
    L.append("2) BUILD")
    L.append(f"   Producer (did): {_REMIX_STAGE.get('method', '')}")
    vr_ = _REMIX_STAGE.get("vocals_report")
    if vr_:
        L.append(f"   Engineer (did): clean vocal - {', '.join(vr_.get('models') or ['cached'])}; music left where nobody sings: "
                 f"{vr_.get('before_db')} dB -> {vr_.get('after_db')} dB (lower = cleaner; cleanup strength {vr_.get('strength', '-')}, picked automatically)")
    cp_ = _REMIX_STAGE.get("composed")
    if cp_:
        L.append(f"   Producer (did): played it with the studio's {cp_['genre']} kit '{cp_.get('variant', '')}' - checks: " + "; ".join(cp_["checks"]))
    L.append("   Engineer (did): vocal-ducked master, original vocal on top")
    if _REMIX_STAGE.get("groove"):
        L.append(f"   Producer (planned): the new genre's groove stated in the prompt - '{_REMIX_STAGE['groove']}'")
    pm_ = _REMIX_STAGE.get("producer_moves")
    if pm_:
        L.append(f"   Producer (did, {pm_[0]} freedom, kit '{pm_[1]}'): " + ("; ".join(pm_[2]) or "nothing needed"))
    wd_ = _REMIX_STAGE.get("widened")
    if wd_:
        L.append(f"   Engineer (did): widened the melody instruments only (they were {wd_['melody_width']:.2f} wide, side x{wd_['side']:.2f}) "
                 "- vocal, drums and bass stay centred")
    tf_ = _REMIX_STAGE.get("tempo") or {}
    if tf_.get("stretch", 1.0) != 1.0:
        L.append(f"   Producer (did): vocal and stems {abs(tf_['stretch'] - 1) * 100:.0f}% {'faster' if tf_['stretch'] > 1 else 'slower'} "
                 f"(pitch kept) - {tf_['song_bpm']:.0f} -> {tf_['song_bpm'] * tf_['stretch']:.0f} BPM, inside {tf_['genre']}'s {tf_['range'][0]}-{tf_['range'][1]}")
    elif tf_ and not tf_.get("fits"):
        L.append(f"   Producer (warned): {tf_['note']}")
    le_ = _REMIX_STAGE.get("low_end")
    if le_:
        L.append(f"   Engineer (did): low end {le_['before'] * 100:.0f}% -> {le_.get('after', 0) * 100:.0f}% (the {le_['genre']} records sit at "
                 f"{le_['target'] * 100:.0f}%) - bass +{le_['db']:.1f} dB and kick, vocal untouched")
    L.append("3) TEAM REVIEW BEFORE DELIVERY - who complained, and the fix")
    for rv in _REMIX_STAGE.get("review") or []:
        L.append("   " + rv)
    vs_ = _REMIX_STAGE.get("vocal")
    if vs_ and vs_["gain"]:
        b_, a_ = vs_["before"], vs_["after"]
        why = "buried" if vs_["gain"] > 0 else "pasted on top"
        L.append(f"   Singer (complained): vocal {why} ({b_['over_db']:+.1f} dB, covered {b_['masked'] * 100:.0f}%) -> "
                 f"Engineer: vocal {vs_['gain']:+.1f} dB -> now {a_['over_db']:+.1f} dB, covered {a_['masked'] * 100:.0f}%")
    elif not _REMIX_STAGE.get("review"):
        L.append("   nobody asked for changes - the vocal balance was already right")
    if extra:
        L.append("   " + extra.strip())
    L.append("4) PLAN vs RESULT - each member's goal, checked by measurement")
    def mark(ok):
        return "OK    " if ok else "MISSED"
    tags = {t for t, _ in ev.get("problems", [])}
    vo, vm = chk.get("vocal_over_db"), chk.get("vocal_masked")
    if vo is not None:
        L.append(f"   {mark(2 <= vo <= 13 and (vm or 0) <= 0.45)} Singer: vocal clear - {vo:+.1f} dB over the backing, covered {(vm or 0) * 100:.0f}% (pro: +2..+11 dB, 11-40%)")
    lk, lk_ref = chk.get("vocal_lock"), chk.get("vocal_lock_ref")
    if chk.get("drums_original"):
        L.append("   OK     Rapper: flow on the drums - the original drums are kept, so the flow is exactly as recorded")
    elif lk is not None and lk_ref is not None:
        L.append(f"   {mark(lk >= lk_ref - 0.012)} Rapper: flow on the new drums - lock {lk:.3f} vs {lk_ref:.3f} on the original")
    hm, hb = chk.get("harmony_match"), chk.get("harmony_base")
    if hm is not None and hb is not None:
        L.append(f"   {mark(hm - hb >= 0.08)} A&R/Producer: still the same song - new instruments follow the original chords/melody "
                 f"{hm:.2f} (chance {hb:.2f}; same chords score about +0.15 or more above chance)")
    elif mode == "swap":
        L.append(f"   {mark('same' not in tags)} A&R/Producer: still the same song")
    else:
        L.append(f"   {mark('vibe' not in tags)} A&R/Producer: reads as the new genre")
    lu = chk.get("lufs")
    if lu is not None:
        L.append(f"   {mark(-13.5 <= lu <= -8.5)} Engineer: loudness {lu:.1f} LUFS (streaming/club range -13.5 to -8.5)")
    sp_ = ev.get("specialists") or {}
    if sp_.get("lines"):
        L.append("4b) SPECIALISTS - Arranger, Instrument Specialist, Reference Matcher, Head of Quality")
        L += ["   " + x for x in sp_["lines"]]
    L.append("5) FINAL PANEL - what each member says about the delivered remix")
    word = {"+": "likes", "-": "problem", ">": "suggests"}
    for p_ in ev.get("panel") or []:
        L.append(f"   {p_[0]} {p_[1]}/10:")
        notes = [x for x in p_[3] if x[0] != "+"][:2] + [x for x in p_[3] if x[0] == "+"][:2]
        L += [f"      {word[k]}: {t_}" for k, t_ in notes]
    try:
        L.append("6) " + _cr._team_verdict(ev.get("panel") or []))
    except Exception:
        pass
    L.append("=== END OF REPORT ===")
    return "\n".join(L) + "\n"


_SPEC_CTX = {}   # the remix request's instruments, for the specialists


def _wanted_instruments(text: str) -> list:
    """The instruments a remix asks for: named ones ('oud and darbuka'), else the target genre's signature parts."""
    low = f" {str(text or '').lower()} "
    names = list(_cr.INSTRUMENTS) if _cr is not None else []
    named = [n for n in names if re.search(rf"\b{re.escape(n)}\b", low)]
    named += [n for n in names if n not in named and len(n.split()) > 1 and re.search(rf"\b{re.escape(n.split()[-1])}\b", low)
              and n.split()[-1] not in ("bass", "drums", "synth", "guitar")]   # 'darbuka' -> 'darbuka'; not every 'bass'
    if named:
        return named[:4]
    g = next(iter(_genres_in_text(text)), "")
    return [d["name"] for d in (_genre_instruments(g) or [])][:3] if g else []


def _word_copy(rp_file: str) -> str:
    """MooNxShaDoOW's Word copy of a session report (Arabic RTL layout, tables, score bars) in logs/sessions/word/.
    The .txt report itself is never changed. Returns a card line, or '' if the copy couldn't be made."""
    try:
        import report_to_word as _rw
        out = _rw.to_word(rp_file, os.path.join(os.path.dirname(rp_file), "word"))
        uri = "file:///" + _uparse.quote(out.replace("\\", "/"), safe=":/")
        return f"Word report: [{os.path.basename(out)}]({uri})"
    except Exception as e:
        _warn(f"Word copy of the report skipped ({str(e)[-60:]})")
        return ""


def _remix_card(path: str, ev: dict, chk: dict, extra: str = "") -> str:
    """Saves the full report next to the beat reports; returns the compact card for the chat."""
    if "specialists" not in ev:
        try:   # the specialists listen to the delivered remix against the ORIGINAL song
            bk_ = _SPEC_CTX.pop("backing_segs", None)
            _specialists(path, _SPEC_CTX.get("mode") or _REMIX_STAGE.get("mode", "swap"), ev,
                         core=_SPEC_CTX.get("core") or [], orig=_LAST_SRC.get("path") or "",
                         genre=_SPEC_CTX.get("genre") or "",
                         backing_segs=bk_[1] if bk_ and bk_[0] == os.path.basename(path) else None)
        except Exception as e:
            _warn(f"specialists skipped ({str(e)[-60:]})")
    try:
        report = _remix_report(ev, chk, extra)
        sd = os.path.join(LOG_DIR, "sessions")
        os.makedirs(sd, exist_ok=True)
        rp_file = os.path.join(sd, os.path.splitext(os.path.basename(path))[0] + ".txt")
        with open(rp_file, "w", encoding="utf-8") as fh:
            fh.write(report)
            try:
                fh.write("\n" + (_cr.format_critique(ev) if _cr is not None else ""))
            except Exception:
                pass
        card = []
        hq_ = ev.get("specialists") or {}
        if hq_.get("grade") is not None:
            card.append(f"Head of Quality: {hq_['grade']:g}/10" + (f" - biggest fix: {hq_['fix']}" if hq_.get("fix") else ""))
        song = (_RESEARCH.get("song") or {}).get("notes") or []
        if song:
            card.append("Researcher: " + song[0])
        pnl = ev.get("panel") or []
        if pnl:
            card.append(f"TEAM {_team_avg(ev):.1f}/10 - " + " | ".join(f"{p_[0]} {p_[1]}" for p_ in pnl))
            vd = _cr._team_verdict(pnl) if _cr is not None else ""
            if "Next step" in vd:
                card.append(vd[vd.index("Next step"):].split(". Other suggestions")[0])
        vs_ = _REMIX_STAGE.get("vocal")
        rv_ = ["Producer: rebuilt following the original chords"] if _REMIX_STAGE.get("review") else []
        if vs_ and vs_["gain"]:
            rv_.append(f"Singer asked, Engineer moved the vocal {vs_['gain']:+.1f} dB")
        if rv_:
            card.append("Team review: " + "; ".join(rv_))
        uri = "file:///" + _uparse.quote(rp_file.replace("\\", "/"), safe=":/")
        card.append(f"Full team report: [{os.path.basename(rp_file)}]({uri})")
        wl_ = _word_copy(rp_file)
        if wl_:
            card.append(wl_)
        return "\n".join(card)
    except Exception as e:
        _warn(f"session report skipped ({str(e)[-60:]})")
        return ""

def _split_two_links(song, tags, style_song):
    """'change <link A> to the genre of <link B>': the model may put both links in one field.
    Returns (song, tags, style_song) with the second link moved to style_song."""
    s_txt = str(song or "")
    links = [m.group(0).rstrip(").,'\"") for m in _URL_RE.finditer(s_txt)]
    if len(links) >= 2 and not style_song:
        return links[0], tags, links[1]
    t_txt = tags if isinstance(tags, str) else " ".join(map(str, tags or []))
    m = _URL_RE.search(t_txt)
    if m and not style_song:
        rest = (t_txt[:m.start()] + t_txt[m.end():]).strip(" ,;")
        return song, rest, m.group(0).rstrip(").,'\"")
    return song, tags, style_song

def _genre_from_song(style_song: str, title_hint: str = "", club: bool = False) -> tuple:
    """Download the style song, take its instrumental (no vocals) and identify its genre.
    Returns (genre, report line)."""
    local = resolve_audio(style_song)
    if local:   # already downloaded (the "beat like <link>" research downloads once and shares the file)
        src, title = local, (title_hint or os.path.splitext(os.path.basename(local))[0])   # the song's REAL title (the researcher looks it up)
    else:
        q = _pick_query(style_song)
        if not q:
            raise RuntimeError(f"the style song '{style_song}' is not a link or song name")
        src, title = _download_yt_audio(q, trim_intro=False)
    with GPU_LOCK:
        st = _cached_split(src)
    guide = os.path.join(tempfile.gettempdir(), f"style_guide_{int(time.time())}.wav")
    try:
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", st["drums"], "-i", st["bass"], "-i", st["harmony_all"],
                        "-filter_complex", "amix=inputs=3:normalize=0", "-t", "120", "-ac", "1", "-ar", "48000", guide],
                       check=True, capture_output=True)
        det, how = _detect_genre(title, guide, backing=True, club=club, drums=st["drums"] if club else "")
    finally:
        if os.path.exists(guide):
            os.remove(guide)
    if not det:
        raise RuntimeError(f"could not identify the genre of '{title}' (the AI critic is not available). "
                           "DO NOT RETRY: ask the user to name the genre instead.")
    return det, f"style_from: {title} -> {det} ({how})\n"

def _remix_takes(song, tags, output_name, seed, mode, takes, cover_strength):
    """takes=1: one remix. takes 2-3: several versions; every take is judged by the AI critic for this mode
    (2A: still the same song + rap on the drums; 2B: new genre + rap on the beat). A BAD take is remade once."""
    n = max(1, min(3, int(float(takes)) if str(takes).strip() else 1))
    base = float(cover_strength) if str(cover_strength).strip() else REMIX_STRENGTH[mode]
    crit_mode = "swap" if mode == "swap" else "restyle"
    hint = tags if isinstance(tags, str) else " ".join(map(str, tags))
    _SPEC_CTX.clear()
    _SPEC_CTX.update(mode=crit_mode, core=_wanted_instruments(hint))   # what the Instrument Specialist listens for
    if n == 1:
        runs = [dict(strength_override=base)]
    else:
        levels = {2: [base - 0.1, base + 0.1], 3: [base - 0.1, base, base + 0.1]}[n]
        runs = [dict(strength_override=round(max(0.3, min(0.98, lv)), 2)) for lv in levels]
        for r in runs:
            r["name_suffix"] = f"_s{int(r['strength_override'] * 100)}"

    def one(kw, first_seed):
        _LAST_FILE["path"] = ""
        no_compare = kw.get("_no_compare")
        kw = {k: v for k, v in kw.items() if k != "_no_compare"}
        txt = _vocal_remix_core(song, tags, output_name, first_seed, mode, **kw)
        if not txt.startswith("SUCCESS") or not _LAST_FILE["path"]:
            return txt, None, ""
        path = _LAST_FILE["path"]
        if _cr is not None:   # the remix has no DJ touches / best-quality flag - don't inherit the last beat's
            _cr._STATE["dj_fx"] = []
            _cr._STATE["quality_used"] = False
            _cr._STATE["composed"] = bool(_REMIX_STAGE.get("composed"))
            _cr._STATE["style"], _cr._STATE["modern"] = "", False
        ev_ = _evaluate(path, dict(_LAST_CHECK), crit_mode, hint)
        _write_report(path, crit_mode, {"song": str(song), "style": hint, "takes": n, **kw}, dict(_LAST_CHECK), ev_, True)
        ev_["_chk"], ev_["_stage"] = dict(_LAST_CHECK), dict(_REMIX_STAGE)   # this take's own numbers + team notes
        if ev_["_stage"].get("try_cover") and not kw.get("force_cover") and not no_compare:
            # the team tries BOTH methods and keeps the better (groove locked to the vocal vs the original's chords)
            kw_b = dict(kw, force_cover=True, name_suffix=str(kw.get("name_suffix", "")) + "_alt")
            txt_b, ev_b, path_b = one(kw_b, -1)
            if ev_b is not None:
                first_why = ev_["_stage"].get("try_cover") or ""
                a_s, b_s = (ev_["score"], _team_avg(ev_)), (ev_b["score"], _team_avg(ev_b))
                pick_b = b_s > a_s
                verdict_ = (f"Producer: compared both methods - vocal-locked take (critic {a_s[0]:.2f}, team {a_s[1]:.1f}) vs rebuilt on "
                            f"the original chords (critic {b_s[0]:.2f}, team {b_s[1]:.1f}) -> kept the "
                            + ("chord-following rebuild" if pick_b else "vocal-locked take"))
                if pick_b:
                    path = _take_over(path_b, path)
                    txt_b = _renamed(txt_b, path_b, path)
                    txt, ev_ = txt_b, ev_b
                    ev_["name"] = os.path.basename(path)
                elif path_b and os.path.exists(path_b) and path_b != path:
                    _drop_take(path_b)
                why_ = first_why
                ev_["_stage"]["review"] = ([f"Producer (complained): {why_}"] if why_ else []) + \
                    [r_ for r_ in (ev_["_stage"].get("review") or []) if not r_.startswith("Producer (complained): the new instruments ignore")] + [verdict_]
                ev_["_stage"]["compared"] = True
        return txt, ev_, path

    outs, remakes = [], AUTO_REMAKE_MAX
    for i, kw in enumerate(runs):
        txt, ev, path = one(kw, seed if (n == 1 and i == 0) else -1)
        if ev is None:
            outs.append((-99.0, txt))
            continue
        note = ""
        if ev["verdict"] == "BAD" and remakes > 0:
            remakes -= 1
            st_ = ev.get("_stage") or {}
            # the first take already needed the cover rebuild -> go straight to it (no wasted complete-mode render)
            kw2 = dict(kw, force_cover=True) if (st_.get("review") or "cover" in str(st_.get("method", ""))) else dict(kw)
            if st_.get("compared"):   # remake with the method that won - no second comparison (2 more renders)
                kw2 = dict(kw, _no_compare=True)
                if "cover" in str(st_.get("method", "")):
                    kw2["force_cover"] = True
            tag0 = ev["problems"][0][0] if ev["problems"] else ""
            if crit_mode == "restyle" and kw2.get("force_cover"):
                cur_s = float(kw.get("strength_override") or base)
                if tag0 in ("vibe", "vibe_partial"):     # the new genre didn't come through -> follow the original LESS
                    kw2["strength_override"] = round(max(0.5, cur_s - 0.2), 2)
                elif tag0 == "same":                     # lost the song -> follow the original MORE
                    kw2["strength_override"] = round(min(0.95, cur_s + 0.1), 2)
            knob_ = (f", remade following the original {'less' if kw2['strength_override'] < float(kw.get('strength_override') or base) else 'more'}"
                     f" (strength {kw2['strength_override']:.2f})") if kw2.get("strength_override") is not None and \
                    kw2.get("strength_override") != kw.get("strength_override") else ""
            txt2, ev2, path2 = one(kw2, -1)
            first_issue = (ev["problems"][0][1].split(" - ")[0] if ev["problems"] else "bad") + knob_
            if ev2 is not None and ev2["score"] > ev["score"]:
                path = _take_over(path2, path)       # give the better remake the intended file name
                txt2 = _renamed(txt2, path2, path)
                txt, ev = txt2, ev2
                ev["name"] = os.path.basename(path)
                note = f"\nauto-remade: the first try was BAD ({first_issue}); this remake scored better"
            else:
                if path2 and os.path.exists(path2) and path2 != path:
                    _drop_take(path2)
                note = f"\nauto-remade once ({first_issue}); the remake was not better, kept the first"
        _REMIX_STAGE.clear(); _REMIX_STAGE.update(ev.get("_stage") or {})
        card = _remix_card(path, ev, ev.get("_chk") or {}, note.strip())
        crit_ = _critique_line(ev)
        if card:   # the card carries the team - keep only the critic's first line (Bionic's memory is small)
            crit_ = crit_.splitlines()[0] if crit_ else ""
        outs.append((ev["score"], txt.rstrip() + "\n" + crit_ + note + ("\n" + card if card else "")))
    if n == 1:
        return outs[0][1]
    best = max(range(len(outs)), key=lambda i: outs[i][0])
    head = f"BEST TAKE (tell the user to listen to this one first): take {best + 1}\n\n"
    return head + "\n\n".join(f"--- take {i + 1}{' (BEST)' if i == best else ''} ---\n{t}" for i, (_, t) in enumerate(outs))

def swap_instruments_remix(song_query_or_file: str = "", new_instruments: str | list = "",
                           output_name: str = "", seed: int | str | None = -1,
                           instruments: str | list = "", genre: str | list = "", style: str | list = "",
                           song: str = "", url: str = "", youtube_url: str = "",
                           takes: int | str = 1, cover_strength: float | str = "", style_song: str = "",
                           genre_from_song: str = "") -> str:
    """MODE 2A, one call does everything. Same song, same beat/groove and the singer's real vocals, but played on NEW instruments.
    song_query_or_file: the user's YouTube link exactly as given, '<Artist> - <Song>', or a local file.
    new_instruments: ONLY the instruments/style the user asked for. output_name: '<SongName>_<Style>_Remix' (optional).
    style_song: when the user says "same beat but with the sound/genre of THAT song/link", put the second link here.
    takes: 1 unless the user's CURRENT message asks for N versions (never reuse a number from an earlier request); N versions = ONE call with takes=N (never several calls). 2-3 makes versions from looser to closer to the original (files end in _s80, _s90, _s98...). cover_strength: 0-1, only if the user gives one."""
    _WARNINGS.clear()
    _prune_cache()
    try:
        song_q = _first_filled(song_query_or_file, url, youtube_url, song)
        tags = _first_filled(new_instruments, instruments, style, genre)
        song_q, tags, style_q = _split_two_links(song_q, tags, _first_filled(style_song, genre_from_song))
        style_line = ""
        if style_q:   # "same song with the instruments/genre of <this other song>"
            det, style_line = _genre_from_song(style_q)
            tags = f"{det}, {tags}" if tags else det
        if not tags:
            return "ERROR: new_instruments is required (e.g. 'oud, darbuka'). DO NOT RETRY without it: use the instruments the user asked for."
        return _finish(style_line + _remix_takes(song_q, tags, output_name, seed, "swap", takes, cover_strength))
    except Exception as e:
        return _finish("ERROR: " + __import__("plain_errors").say(e))

def restyle_song_exact_melody(song_query_or_file: str = "", target_genre_tags: str | list = "",
                              output_name: str = "", seed: int | str | None = -1,
                              genre: str | list = "", style: str | list = "", target_genre: str | list = "",
                              song: str = "", url: str = "", youtube_url: str = "",
                              takes: int | str = 1, cover_strength: float | str = "", style_song: str = "",
                              genre_from_song: str = "") -> str:
    """MODE 2B, one call does everything. Keep the singer's real vocals and the melody/chords, rebuild the whole backing in a NEW genre.
    song_query_or_file: the user's YouTube link exactly as given, '<Artist> - <Song>', or a local file.
    target_genre_tags: ONLY the genre the user asked for.
    style_song: when the user says "change this song to the genre of THAT song/link", put the second link here
    (leave target_genre_tags empty) - the tool identifies that song's genre itself. output_name: '<SongName>_<NewGenre>_Remix' (optional).
    takes: 1 unless the user's CURRENT message asks for N versions (never reuse a number from an earlier request); N versions = ONE call with takes=N (never several calls). 2-3 makes versions from looser to closer to the original (files end in _s70, _s80, _s90...). cover_strength: 0-1, only if the user gives one."""
    _WARNINGS.clear()
    _prune_cache()
    try:
        song_q = _first_filled(song_query_or_file, url, youtube_url, song)
        tags = _first_filled(target_genre_tags, genre, target_genre, style)
        song_q, tags, style_q = _split_two_links(song_q, tags, _first_filled(style_song, genre_from_song))
        style_line = ""
        if style_q:   # "change this song to the genre of <that song>"
            det, style_line = _genre_from_song(style_q)
            tags = f"{det}, {tags}" if tags else det
        if not tags:
            return "ERROR: target_genre_tags is required (e.g. 'trap'), or style_song = a link whose genre to copy. DO NOT RETRY without it."
        return _finish(style_line + _remix_takes(song_q, tags, output_name, seed, "restyle", takes, cover_strength))
    except Exception as e:
        return _finish("ERROR: " + __import__("plain_errors").say(e))

def _find_beats(raw: str) -> list:
    """Comma-separated names / 'latest' / wildcards like 'Ether_Synthwave_Remix*' -> existing files in Desktop/beats."""
    import glob
    out = []
    raw = str(raw or "")
    one_ = raw.lower().endswith(".mp3") and os.path.isfile(os.path.join(BEATS_DIR, os.path.basename(raw)))   # ('Love, Lost.mp3' is one beat)
    for nm in [x.strip() for x in ([raw] if one_ else raw.split("|" if "|" in raw else ",")) if x.strip()]:
        if nm.lower() in ("latest", "last", "newest"):
            mp3s = [os.path.join(BEATS_DIR, f) for f in os.listdir(BEATS_DIR) if f.lower().endswith(".mp3")]
            fp = [max(mp3s, key=os.path.getmtime)] if mp3s else []
        elif "*" in nm or "?" in nm:
            fp = sorted(glob.glob(os.path.join(BEATS_DIR, nm if nm.lower().endswith(".mp3") else nm + ".mp3")))
        else:
            one = resolve_audio(nm if nm.lower().endswith((".mp3", ".wav", ".flac")) else nm + ".mp3") or resolve_audio(nm)
            fp = [one] if one else []
        out.append((nm, fp))
    return out

def check_track(file: str = "latest", track: str = "", path: str = "", genre: str = "") -> str:
    """Check AND critique a finished beat or remix: an AI critic listens to it and explains in plain words why it may
    sound bad (muddy, thin, wrong vibe, rap off the beat, doesn't feel like the original, flat energy...) and what
    to ask for next; plus measured facts (320 kbps, loudness, clipping, groove, hooks).
    Use when the user says: check it / is it good / why is it bad / what's wrong with it / compare versions / which is best.
    file: file name in Desktop/beats, 'latest', a wildcard like 'Ether_Synthwave_Remix*', or several names separated by commas.
    genre: optional, the genre the user wanted (otherwise read from the file name).
    Report the 'Why it may sound bad' and 'Try next' lines to the user in your own short words."""
    _WARNINGS.clear()
    raw = _first_filled(file, track, path) or "latest"
    reports, scored = [], []
    for nm, fps in _find_beats(raw):
        if not fps:
            reports.append(f"CHECK ?: '{nm}' not found in Desktop/beats")
            continue
        for fp in fps[:6]:
            r = _check(fp, _stems_for(fp))
            ev = _evaluate(fp, r, "check", str(genre or ""))
            crit = _cr.format_critique(ev) if _cr is not None else _critique_line(ev)
            try:   # the specialists too: the genre's signature instruments (from the request or the file name) + one grade
                g_ = next(iter(_genres_in_text(str(genre or "") or re.sub(r"(?<=[a-z])(?=[A-Z])", " ", os.path.basename(fp).split("_")[0]))), "")
                sp_ = _specialists(fp, "check", ev, core=[d["name"] for d in (_genre_instruments(g_) or [])][:3] if g_ else [], genre=g_)
                if sp_.get("lines"):
                    crit = "\n".join(["SPECIALISTS:"] + ["  " + x for x in sp_["lines"]]) + "\n" + crit
            except Exception as e:
                _warn(f"specialists skipped ({str(e)[-60:]})")
            reports.append(crit + "\n" + _tc.format_report(r))
            scored.append((ev["score"], os.path.basename(fp), ev["verdict"]))
    if len(scored) > 1:
        best = max(scored)
        reports.insert(0, f"BEST OF THESE: {best[1]} (critique {best[2]})")
    return _finish("\n\n".join(reports))

_LIKE_WORDS = r"(?i)^\s*(true|yes|y|1|like|liked|love|loved|good|great|keep|fire|nice|best)\b"
_DISLIKE_WORDS = r"(?i)^\s*(false|no|n|0|dislike|disliked|hate|hated|bad|poor|trash|weak|meh|didn'?t like|don'?t like)\b"

def rate_track(file: str = "", liked: bool | str = "", reason: str = "", track: str = "", path: str = "",
               verdict: str = "", rating: str = "", why: str = "") -> str:
    """Remember the user's opinion of a track so the AI critic learns their taste (it then ranks future takes
    by it and explains new tracks by comparing them with tracks the user liked/disliked).
    Use whenever the user says they like / love / don't like / hate a track, or says why.
    file: file name in Desktop/beats, 'latest', a wildcard like 'Ether_Synthwave_Remix*', or names separated by commas.
    liked: true if they liked it, false if not. reason: the user's own words about why (optional, keep them as said)."""
    _WARNINGS.clear()
    if _cr is None:
        return _finish("ERROR: the AI critic is not installed (critic.py missing). DO NOT RETRY.")
    lv = liked if isinstance(liked, bool) else _first_filled(liked, verdict, rating)
    if not isinstance(lv, bool):
        lv = True if re.match(_LIKE_WORDS, str(lv)) else False if re.match(_DISLIKE_WORDS, str(lv)) else None
    if lv is None:
        return _finish("ERROR: say whether the user liked it (liked: true/false). Ask the user if unclear. DO NOT RETRY blindly.")
    out = []
    for nm, fps in _find_beats(_first_filled(file, track, path) or "latest"):
        if not fps:
            out.append(f"'{nm}' not found in Desktop/beats")
        for fp in fps[:10]:
            out.append(_cr.rate(fp, lv, _first_filled(reason, why), FFMPEG))
    return _finish("SUCCESS\n" + "\n".join(out) + "\nThe critic now uses this to rank takes and explain results.")

_REVISE_WORDS = (r"darker|warmer|brighter|more air|airier|crisper|more bass|heavier|bass (up|louder)|less bass|lighter bass|"
                 r"bass (down|quieter)|emptier verses?|verses? (emptier|sparser|cleaner)|(space|room) for (my |the )?(vocals?|voice|rap|bars)|"
                 r"vocal pocket|sparser verses?|bigger hooks?|hooks? (hit|stand out) (harder|more)|louder|quieter|softer|"
                 r"punch(y|ier)( drums)?|more punch|harder drums|drums? (hit|knock) harder|wider|more stereo")

# 22 Dec (MooNxShaDoOW: "refine / change my last beat - allow for more control"): every change can be asked for
# "a little" or "a lot" - the Change panel writes e.g. "make it a little darker, a lot more bass"
_LITTLE = r"(a little|a bit|slightly|a touch|little)"
_LOT = r"(a lot|much|way|very|lots|really)"


QUICK_CHANGES = ("dark", "bright", "bass_up", "bass_down", "pocket", "hooks", "punch", "louder", "quieter", "wide")


def _amounts(want: str) -> dict:
    """How strongly each change was asked for: 0.5 a little, 1 normal, 2 a lot (per comma / 'and' clause)."""
    out = {}
    for cl in re.split(r",|;|\band\b|\+", want):
        f = 0.5 if re.search(r"\b" + _LITTLE + r"\b", cl) else 2.0 if re.search(r"\b" + _LOT + r"\b", cl) else 1.0
        for key, rx in (("dark", r"darker|warmer"), ("bright", r"brighter|more air|airier|crisper"),
                        ("bass_up", r"more bass|heavier|bass (up|louder)"), ("bass_down", r"less bass|lighter bass|bass (down|quieter)"),
                        ("pocket", r"emptier|space for|room for|vocal pocket|sparser|verses? cleaner"),
                        ("hooks", r"bigger hook|hooks? (hit|stand out)"), ("punch", r"punch|harder drums|drums? (hit|knock) harder"),
                        ("louder", r"louder"), ("quieter", r"quieter|softer"), ("wide", r"wider|more stereo")):
            if re.search(rx, cl) and key not in out:
                out[key] = f
    return out


def _quick_graph(do: dict, hooks: list, whole: bool = True) -> str:
    """The filters of one quick change, [0:a] -> [out]. hooks: [(from s, to s)], every hook of the beat.
    whole=False: only what adds up (tone, width, verse and hook levels), so changed stems still make the changed mix."""
    lo = 2.0 * (do.get("bass_up", 0) - do.get("bass_down", 0))
    hi = 2.0 * do.get("bright", 0) - 2.5 * do.get("dark", 0)
    pocket, bigger, punch, wide = (do.get(k, 0) for k in ("pocket", "hooks", "punch", "wide"))
    chain = f"bass=g={lo:.1f}:f=100:w=0.6,treble=g={hi:.1f}:f=5000:w=0.6"
    if punch:
        if whole:
            chain += f",acompressor=threshold=-20dB:ratio={1 + 1.5 * punch:.2f}:attack=25:release=140:makeup={1 + 0.4 * punch:.2f}"
        chain += f",equalizer=f=4000:t=q:w=1.0:g={1.5 * punch:.2f}"
    if wide:   # widen only above ~150 Hz: the kick and 808 stay mono and solid
        # (only the side signal is touched: L += k*S, R -= k*S, S = (L-R)/2 high-passed - the middle stays exactly as it was)
        chain += (f",asplit=2[wa][wb];[wb]pan=mono|c0=0.5*c0-0.5*c1,highpass=f=150:p=2,volume={0.25 * wide:.3f},"
                  f"pan=stereo|c0=c0|c1=-1*c0[ws];[wa][ws]amix=inputs=2:normalize=0")
    dip = f"equalizer=f=1800:t=q:w=1.0:g={-min(6, 4 * pocket):.1f}" if pocket else ""
    if hooks and (pocket or bigger):
        hook = "+".join(f"(clip((t-{a:.3f})/0.08,0,1)*clip(({b:.3f}-t)/0.08,0,1))" for a, b in hooks)
        vchain = (dip + "," if dip else "") + f"volume={10 ** (-1.5 * bigger / 20) * 0.94 if bigger else 0.94:.3f}"
        return (f"[0:a]{chain},asetnsamples=n=128:p=0,asplit=2[v][h];[v]{vchain},volume='1-({hook})':eval=frame[vv];"
                f"[h]volume='{hook}':eval=frame[hh];[vv][hh]amix=inputs=2:normalize=0[out]")
    return f"[0:a]{chain}{',' + dip if dip else ''}[out]"


def _quick_says(do: dict, hooks: list) -> list:
    """The quick change in words, for the report."""
    how = lambda f: "a little " if f < 1 else "a lot " if f > 1 else ""
    out = []
    for k, sign, word, where in (("dark", -2.5, "darker", "above 5 kHz"), ("bright", 2.0, "brighter", "above 5 kHz"),
                                 ("bass_up", 2.0, "more bass", "under 100 Hz"), ("bass_down", -2.0, "less bass", "under 100 Hz")):
        if do.get(k):
            out.append(f"{how(do[k])}{word} ({sign * do[k]:+.1f} dB {where})")
    if do.get("punch"):
        out.append(f"{how(do['punch'])}punchier drums (slow-attack compression lets every hit through + {1.5 * do['punch']:.1f} dB snap at 4 kHz)")
    if do.get("wide"):
        out.append(f"{how(do['wide'])}wider (stereo sides +{round(25 * do['wide'])}%, the low end stays in the middle)")
    if do.get("pocket"):
        out.append(f"{how(do['pocket'])}vocal pocket {'in the verses' if hooks else 'in the whole beat'} (melody dipped {min(6, 4 * do['pocket']):.0f} dB at 1-3 kHz)")
    if do.get("hooks") and hooks:
        out.append(f"verses {1.5 * do['hooks']:.1f} dB lower so the {'hook hits' if len(hooks) == 1 else f'{len(hooks)} hooks hit'} harder")
    return out


def _quick_level(do: dict, base: float) -> float:
    """The loudness a quick change ends at: the beat's own, unless louder / quieter was asked for."""
    if "louder" in do:   # a beat that is already louder than -9 is never turned down for it
        return max(base, min(-9.0, base + {0.5: 0.5, 1.0: 1.0, 2.0: 2.0}.get(do["louder"], 1.0)))
    return base - {0.5: 0.75, 1.0: 1.5, 2.0: 3.0}.get(do["quieter"], 1.5) if "quieter" in do else base


def _quick_steps(steps) -> list:
    """Quick changes as they are stored with a beat, checked: [{"do": {change: strength}, "hooks": [[from, to], ...]}]."""
    out = []
    for x in steps if isinstance(steps, (list, tuple)) else []:
        try:
            do = {k: float(v) for k, v in x["do"].items() if k in QUICK_CHANGES and 0 < float(v) <= 2}
            hooks = [[float(a), float(b)] for a, b in x.get("hooks") or [] if 0 <= float(a) < float(b)]
        except (TypeError, ValueError, KeyError, AttributeError):
            continue
        if do:
            out.append({"do": do, "hooks": hooks, **({"reach": True} if x.get("reach") and "louder" in do else {})})
    return out


def _quick_apply(src: str, out_wav: str, steps: list, cut: float = 0.0) -> float:
    """Puts quick changes on a finished master, one after the other, as they were made. Two passes like the main master: render, MEASURE the
    loudness, then one fixed gain + limiter (a one-pass loudness filter rides the level and flattens the hooks). cut: what the finished file was turned down by after src.
    A step with "reach" gets as loud as it is meant to (the limiter took up to half of "louder" back); older ones play as they were made. -> loudness aimed at"""
    # 23 Dec: the level stays the beat's own. It was a fixed -11 LUFS from the older masters, so "darker" made a -14 beat 3 dB louder
    base = _tc.measure_master(src, FFMPEG).get("lufs")
    target = -14.0 if base is None or not -30 < base < -5 else float(base) + cut
    now, mid = src, out_wav + ".pass1.wav"
    try:
        for i, x in enumerate(steps):
            target = _quick_level(x["do"], target)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", now, "-filter_complex", _quick_graph(x["do"], x["hooks"]), "-map", "[out]", "-c:a", "pcm_f32le", mid],
                           check=True, capture_output=True)
            lu = _tc.measure_master(mid, FFMPEG).get("lufs")
            gain = max(-10.0, min(10.0, target - lu)) if lu is not None else 0.0
            step_wav = f"{out_wav}.{i}.wav"
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mid, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.79:level=false:attack=3:release=60",
                            "-c:a", "pcm_f32le", step_wav], check=True, capture_output=True)
            for _round in range(3 if x.get("reach") and "louder" in x["do"] and lu is not None else 0):   # (a little lower than the peak limit: what the MP3 adds to a peak would turn it all down again)
                got = _tc.measure_master(step_wav, FFMPEG).get("lufs")
                if got is None or (_round and target - got < 0.15) or gain > target - lu + 3:
                    break
                gain += max(0.0, target - got) * 1.3
                subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mid, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.75:level=false:attack=3:release=60",
                                "-c:a", "pcm_f32le", step_wav], check=True, capture_output=True)
            if now != src:
                os.remove(now)
            now = step_wav
        os.replace(now, out_wav)
    finally:
        for f in [mid] + [f"{out_wav}.{i}.wav" for i in range(len(steps))]:
            if os.path.exists(f):
                os.remove(f)
    return target


def _quick_sound(x, steps: list, sr: int = 44100):
    """The adding-up part of the quick changes on a stem or the unmastered mix (numpy, n x 2)."""
    for st in steps:
        r = subprocess.run([FFMPEG, "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "pipe:0", "-filter_complex", _quick_graph(st["do"], st["hooks"], False),
                            "-map", "[out]", "-ac", "2", "-ar", str(sr), "-f", "f32le", "pipe:1"], input=np.asarray(x, "<f4").tobytes(), check=True, capture_output=True)
        x = np.frombuffer(r.stdout, "<f4").reshape(-1, 2)
    return x


def _hook_places(name: str, src: str, pj=None) -> list:
    """Every hook of a beat [(from s, to s)]: its project knows them; else its report; else the file name (one or two)."""
    got = []
    if pj:
        S = pj["S"]
        got = [(b0 * S.bar_s, (b0 + nb) * S.bar_s) for n, b0, nb in S.sections if n.startswith("hook")]
    else:
        m = re.search(r"_(\d{2,3})BPM_.*?Hook1@(\d+)s(?:_Hook2@(\d+)s)?", name)
        if m:
            try:
                with open(os.path.join(LOG_DIR, "sessions", name + ".txt"), encoding="utf-8") as fh:
                    line = re.search(r"(?m)^hook_sections: (.+)$", fh.read())
                got = [(int(a) * 60 + int(b), int(c) * 60 + int(d)) for a, b, c, d in re.findall(r"(\d+):(\d\d)-(\d+):(\d\d)", line.group(1))] if line else []
            except OSError:
                pass
            got = got or _hook_sections(int(m.group(2)), int(m.group(3) or m.group(2)), int(m.group(1)), float(sf.info(src).duration))[0]
    out = []
    for a, b in sorted((float(a), float(b)) for a, b in got):   # two hooks in a row are one stretch
        if out and a <= out[-1][1] + 0.05:
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        elif b > a:
            out.append((a, b))
    return out


def revise_track(file: str = "latest", request: str = "", track: str = "", changes: str = "") -> str:
    """Change a FINISHED beat the way the user asks, using the team's mix tools - no new generation, the original
    file is kept. request: the user's words, e.g. 'darker', 'more bass', 'emptier verses' / 'space for my vocals',
    'bigger hooks', 'louder'. Saves '<name>_rev.mp3' and reports the team's score before and after."""
    _WARNINGS.clear()
    bad_ = _folder_trouble()
    if bad_:
        return _finish(bad_)
    want = str(_first_filled(request, changes) or "").lower()
    found = [fp for _, fps in _find_beats(_first_filled(file, track) or "latest") for fp in fps]
    if not found:
        return _finish("ERROR: that beat was not found in Desktop/beats. DO NOT RETRY - ask which file.")
    src = found[0]
    name = os.path.splitext(os.path.basename(src))[0]
    pj = _load_project(name)
    do = _amounts(want)
    hooks = _hook_places(name, src, pj) if "pocket" in do or "hooks" in do else []
    if "hooks" in do and not hooks:
        do.pop("hooks")
        if not do:
            return _finish("ERROR: This beat has no hook, so there is no hook to make bigger. Pick another change, like darker or more bass.")
        _warn("this beat has no hook, so 'bigger hooks' was left out")
    done = _quick_says(do, hooks)
    if not do:
        return _finish("ERROR: no change I know in that request. I can do: darker, brighter, more bass, less bass, "
                       "emptier verses (space for vocals), bigger hooks, punchier drums, louder, quieter, wider - each a little or a lot. DO NOT RETRY - ask the user.")
    step = _quick_steps([{"do": do, "hooks": [[round(a, 3), round(b, 3)] for a, b in hooks], "reach": True}])[0]
    out = _unique_path(os.path.join(BEATS_DIR, f"{name}_rev.mp3"))
    work_ = tempfile.mkdtemp(prefix="remix_rev_")
    try:
        wav_, made_ = os.path.join(work_, "changed.wav"), os.path.join(work_, os.path.basename(out))
        level = _quick_apply(src, wav_, [step])
        # the tags (name, album, BPM, key) are the original's
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", wav_, "-i", src, "-map", "0:a", "-map_metadata", "1", "-id3v2_version", "3",
                        "-metadata", "encoded_by=MooNxShaDoOW's Beat Lab", *MP3_ARGS, made_],
                       check=True, capture_output=True)
        _safe_level(made_, sure=True)
        if "louder" in do or "quieter" in do:                                 # (what the file has, not what was aimed at)
            level = _loud_stats(made_)[0] or level
            done.append(f"level {level:.1f} LUFS")
        out = _deliver(made_, out)
    finally:
        shutil.rmtree(work_, ignore_errors=True)
    new_ = os.path.splitext(os.path.basename(out))[0]
    if pj:   # the Mixer and the export play the beat again and put the change on it
        _save_project(new_, pj["S"], pj.get("var"), None, quick=_quick_steps(pj.get("quick")) + [step], came_from=name)
    r0, r1 = _check(src), _check(out)
    e0, e1 = _evaluate(src, r0, "check"), _evaluate(out, r1, "check")
    _LAST_FILE["path"] = out
    b0, b1 = _team_avg(e0), _team_avg(e1)
    verdict = ("the team prefers the NEW version" if b1 > b0 + 0.05 else
               "about the same to the team - pick by ear" if b1 >= b0 - 0.3 else
               "the team prefers the ORIGINAL - this change didn't help (both files are kept)")
    secs = hooks or _hook_places(name, src, pj)
    where = f"length: {_mmss(r1.get('duration') or 0)}\n" if r1.get("duration") else ""
    where += "hook_sections: " + " and ".join(f"{_mmss(a)}-{_mmss(b)}" for a, b in secs[:4]) + "\n" if secs else ""
    return _finish(f"SUCCESS\nfile: {out}\n{where}original kept: {src}\nchanges: " + "; ".join(done) +
                   f"\nteam before: {b0:.1f}/10 -> after: {b1:.1f}/10 - {verdict}\n" + _critique_line(e1))


# ---------------------------------------------------------------- remix tempo: does the song fit the new genre?
REMIX_STRETCH_MAX = 0.08   # up to 8% faster / slower: a voice still sounds natural (pitch kept)
_FIT_GENRES = ["trap", "drill", "rage", "plugg", "phonk", "boom bap", "hip hop", "g-funk", "lo-fi", "r&b", "pop"]


def _tempo_fit(song_bpm: float, genre: str) -> dict:
    """How the song's tempo (or its half / double) sits in the genre's range, the stretch (<= 8%) that brings it
    in, and - when even that can't - an honest note with the genres that DO fit this song (MooNxShaDoOW 18 Dec)."""
    import genre_dna as gd_

    def best(g):
        lo, hi = gd_.dna(g)["bpm"]
        out = None
        for k in (1.0, 2.0, 0.5):
            t = song_bpm * k
            want = min(max(t, lo), hi)
            r = want / t
            if out is None or abs(np.log(r)) < abs(np.log(out[1])):
                out = (k, r, lo, hi)
        return out
    k, r, lo, hi = best(genre)
    st = 1.0 if abs(r - 1) < 0.015 else max(1 - REMIX_STRETCH_MAX, min(1 + REMIX_STRETCH_MAX, r))
    after = song_bpm * k * st
    fits = lo - 2 <= after <= hi + 2
    if not fits:   # it can't get there anyway - don't bend the voice for nothing
        st, after = 1.0, song_bpm * k
    alts = []
    for g in _FIT_GENRES:
        if g == genre:
            continue
        k2, r2, lo2, hi2 = best(g)
        if abs(r2 - 1) <= REMIX_STRETCH_MAX:
            alts.append((abs(np.log(r2)), g))
    alts = [g for _, g in sorted(alts)][:3]
    feel = (f", played double-time ({after:.0f})" if k == 2.0 else f", played half-time ({after:.0f})" if k == 0.5 else "")
    if st != 1.0 and fits:
        note = (f"the song is {song_bpm:.0f} BPM; {genre} lives at {lo}-{hi} - I move the vocal {abs(st - 1) * 100:.0f}% "
                f"{'faster' if st > 1 else 'slower'} (same pitch) to {song_bpm * st:.0f} BPM{feel} so it sits in the pocket")
    elif fits:
        note = ""
    else:
        note = (f"heads-up: the song is {song_bpm:.0f} BPM and {genre} lives at {lo}-{hi} - even moved 8% the vocal can't sit "
                f"in a real {genre} pocket, so it will feel off-genre"
                + (f". Genres that fit this song: {', '.join(alts)}" if alts else ""))
    return {"song_bpm": round(song_bpm, 1), "genre": genre, "range": [lo, hi], "k": k, "stretch": round(st, 4),
            "bpm_after": round(after, 1), "fits": fits, "fits_unstretched": lo - 2 <= song_bpm * k <= hi + 2,
            "alternatives": alts, "note": note, "advice": note or ""}


_RUBBERBAND = {}


def _stretch_stems(orig: dict, ratio: float, work_dir: str) -> dict:
    """Every separated stem played `ratio` times as fast, pitch unchanged (rubberband when ffmpeg has it, else atempo).
    New files in work_dir - the cached stems stay as they are."""
    if "ok" not in _RUBBERBAND:
        try:
            r_ = subprocess.run([FFMPEG, "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
            _RUBBERBAND["ok"] = " rubberband " in (r_.stdout or "")
        except Exception:
            _RUBBERBAND["ok"] = False
    flt = f"rubberband=tempo={ratio:.5f}:pitchq=quality:formant=preserved" if _RUBBERBAND["ok"] else f"atempo={ratio:.5f}"
    out = dict(orig)
    d = os.path.join(work_dir, "stretched")
    os.makedirs(d, exist_ok=True)
    for k, p in orig.items():
        if not isinstance(p, str) or not os.path.isfile(p) or not re.search(r"\.(wav|flac|mp3)$", p, re.I):
            continue
        q = os.path.join(d, f"{k}.wav")
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", p, "-af", flt, "-c:a", "pcm_f32le", q], check=True, capture_output=True)
        out[k] = q
    return out
