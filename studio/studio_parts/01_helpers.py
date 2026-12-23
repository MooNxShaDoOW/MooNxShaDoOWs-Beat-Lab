"""MooNxShaDoOW's Beat Lab - studio part 01: helpers: audio analysis, the vocal separator, the second ear (Audiobox), guide instrumentals.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
# ---------- helpers ----------

def _warn(msg: str):
    _WARNINGS.append(msg)

def _take_warnings() -> str:
    if not _WARNINGS:
        return ""
    out = "\nWARNING (tell the user): " + "; ".join(_WARNINGS)
    _WARNINGS.clear()
    return out

def _finish(text: str) -> str:
    """Put warnings directly under the first line (SUCCESS / ERROR) so the model can't miss them."""
    w = _take_warnings().strip()
    if not w:
        return text
    first, _, rest = text.partition("\n")
    return f"{first}\n{w}\n{rest}" if rest else f"{first}\n{w}"

def _safe_slug(text: str, prefix: str = "track") -> str:
    ascii_part = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_")[:32]
    h = hashlib.md5(text.encode("utf-8", errors="ignore")).hexdigest()[:8]
    return f"{ascii_part}_{h}" if ascii_part else f"{prefix}_{h}"

def _name_part(text: str, fallback: str, limit: int = 40) -> str:
    """'g-funk' -> 'GFunk', 'arabic trap' -> 'ArabicTrap', 'GFunk' stays 'GFunk'."""
    words = [w for w in re.split(r"[^a-zA-Z0-9]+", str(text)) if w]
    s = "".join(w[0].upper() + w[1:] for w in words)
    return s[:limit] or fallback

_GENRE_WORDS = [
    (r"g-?funk", "GFunk"), (r"arabic|khaleeji|oud|qanun|ney|darbuka|maqam", "Arabic"),
    (r"slavic|balalaika|domra|bayan", "Slavic"), (r"drill", "Drill"), (r"trap|808", "Trap"),
    (r"boom ?bap", "BoomBap"), (r"hip ?hop|rap", "HipHop"), (r"synthwave|retrowave", "Synthwave"),
    (r"hard rock|rock|metal", "Rock"), (r"jazz", "Jazz"), (r"r&b|rnb|soul", "RnB"), (r"pop", "Pop"),
    (r"house|techno|edm", "EDM"), (r"lo-?fi", "LoFi"), (r"country", "Country"), (r"reggaeton|latin", "Latin"),
]

def _guess_genre(text: str) -> str:
    """Short file-name genre from free text: 'oud, darbuka, hard rock, synthwave' -> 'ArabicRock'."""
    found = []
    for pat, name in _GENRE_WORDS:
        if re.search(rf"(?i)\b({pat})\b", text) and name not in found:
            found.append(name)
    if not found and _comp is not None:   # the composer's genres (phonk, rage, plugg...) when the old list misses them
        g_ = _comp.genre_of(text)
        if g_:
            found.append(_genre_file_part(g_))
    if not found and _comp is not None:   # a swap names instruments: 'piano and strings' -> 'PianoStrings'
        try:
            ins_ = _comp.asked_instruments(text)
            if ins_:
                found.append("".join(_genre_file_part(i_) for i_ in ins_[:2]))
        except Exception:
            pass
    return "".join(found[:2])

def _unique_path(path: str) -> str:
    """Never overwrite anything in beats/ - add a time suffix instead."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    return f"{base}_{time.strftime('%H%M%S')}{ext}"

def _short_key(musical_key: str) -> str:
    m = re.match(r"\s*([A-Ga-g])\s*([#b]?)\s*(major|minor|maj|min|m)?", str(musical_key))
    if not m:
        return "C"
    root = m.group(1).upper() + (m.group(2) or "")
    q = (m.group(3) or "").lower()
    return root + ("m" if q in ("minor", "min", "m") else "")

def _clamp_dur(seconds: float) -> int:
    return int(max(MIN_DUR, min(MAX_DUR, round(float(seconds)))))

def resolve_audio(path_or_name: str) -> str:
    """Exact path, then exact file name, then a fuzzy match only if exactly one file matches."""
    if not path_or_name:
        return ""
    norm = os.path.normpath(str(path_or_name).strip().strip('"'))
    if os.path.isfile(norm):
        return norm
    target = os.path.basename(norm).lower()
    stem = os.path.splitext(target)[0]
    fuzzy = []
    for folder in SEARCH_DIRS:
        if not os.path.isdir(folder):
            continue
        for fn in os.listdir(folder):
            low = fn.lower()
            if not low.endswith((".mp3", ".wav", ".flac")):
                continue
            if low == target or os.path.splitext(low)[0] == stem:
                return os.path.join(folder, fn)
            if len(stem) >= 4 and stem in low:
                fuzzy.append(os.path.join(folder, fn))
    if len(fuzzy) == 1:
        return fuzzy[0]
    if len(fuzzy) > 1:
        _warn(f"'{path_or_name}' matched {len(fuzzy)} files; pass the full path")
    return ""

def _verify_audio_quality(audio_path: str) -> tuple[bool, str]:
    try:
        y, sr = librosa.load(audio_path, sr=22050, duration=30)
        if len(y) < sr * 5:
            return False, "Audio too short"
        rms = float(np.sqrt(np.mean(y ** 2)))
        if rms < 0.008:
            return False, f"Audio near-silent (RMS={rms:.4f})"
        cent = float(librosa.feature.spectral_centroid(y=y, sr=sr).mean())
        if cent < 220.0:
            return False, f"Sub-audible rumble only (centroid={cent:.1f}Hz)"
        return True, "OK"
    except Exception as e:
        return False, str(e)

def _detect_key(y_mel, sr):
    chroma = librosa.feature.chroma_cqt(y=y_mel, sr=sr).mean(axis=1)
    notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    maj_prof = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    min_prof = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    best_score, best_key = -1.0, "C major"
    for i in range(12):
        maj_cor = np.corrcoef(chroma, np.roll(maj_prof, i))[0, 1]
        min_cor = np.corrcoef(chroma, np.roll(min_prof, i))[0, 1]
        if maj_cor > best_score:
            best_score, best_key = maj_cor, f"{notes[i]} major"
        if min_cor > best_score:
            best_score, best_key = min_cor, f"{notes[i]} minor"
    return best_key

def _analyze_rhythm_and_pitch(y_drm, y_bas, y_mel, y_vox, sr, raw_bpm):
    onset_env = librosa.onset.onset_strength(y=y_drm, sr=sr)
    pulse = librosa.beat.plp(onset_envelope=onset_env, sr=sr)
    try:   # onset autocorrelation incl. the double-time beat (librosa's tracker gave 144 for an 86 BPM song)
        bpm_cand = _tc.estimate_tempo(y_drm, sr)
    except Exception:
        tempo_drm, _ = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr)
        bpm_cand = float(np.atleast_1d(tempo_drm)[0]) if np.atleast_1d(tempo_drm)[0] > 45 else raw_bpm
    bpm = round(bpm_cand, 1)

    syncopation = float(np.std(pulse) / (np.mean(pulse) + 1e-6))
    if syncopation > 0.72:
        rhythm_desc = "syncopated / off-beat groove with dynamic percussion accents"
    elif bpm >= 118:
        rhythm_desc = "driving upbeat four-on-the-floor / energetic fast groove"
    elif bpm <= 82:
        rhythm_desc = "slow heavy half-time ballad groove with wide rhythmic spacing"
    else:
        rhythm_desc = "steady mid-tempo rhythmic pocket"

    y_lead = y_vox if float(np.mean(librosa.feature.rms(y=y_vox))) > 0.012 else y_mel
    f0 = librosa.yin(y_lead, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=sr)
    valid_f0 = f0[(f0 > librosa.note_to_hz("C2") + 2) & (f0 < librosa.note_to_hz("C6") - 5)]
    if len(valid_f0) > 15:
        low_hz = float(np.percentile(valid_f0, 10))
        high_hz = float(np.percentile(valid_f0, 90))
        span_semitones = round(12.0 * np.log2(high_hz / max(1.0, low_hz)), 1)
        pitch_desc = f"lead range {librosa.hz_to_note(low_hz)}-{librosa.hz_to_note(high_hz)} ({span_semitones} semitones)"
    else:
        pitch_desc = "mid-register melodic contour"

    bas_cent = float(librosa.feature.spectral_centroid(y=y_bas, sr=sr).mean())
    bass_desc = "deep sub-bass" if bas_cent < 160 else "punchy mid-bass"
    return bpm, f"{rhythm_desc}; {pitch_desc}; {bass_desc}"

def _run_demucs(model: str, device: str, out_dir: str, audio_path: str):
    subprocess.run([DEMUCS_PY, "-m", "demucs", "-n", model, "-d", device, "-o", out_dir, audio_path],
                   check=True, capture_output=True, text=True, encoding="utf-8", errors="ignore")

SEP_PY = os.path.join(STUDIO_DIR, ".sep_venv", "Scripts", "python.exe")   # the new separator's own environment
SEP_CFG = os.path.join(_sp.LOG_DIR, "sep_models.json")                    # written by install_separator.bat / its A/B test
SEP_DRY_MIX = 0.65   # melody: 65% reverb-removed + 35% original (fully dry sounds unnatural)


def _sep_cfg() -> dict:
    try:
        return _json.load(open(SEP_CFG, encoding="utf-8"))
    except Exception:
        return {}


def _sep_on() -> bool:
    c = _sep_cfg()
    return bool(c.get("use") and c.get("stems") and os.path.exists(SEP_PY))


def _addon_run(py: str, script: str, args: list, timeout: int, cpu_ok: bool = True) -> dict:
    """Run an add-on (own environment) as a helper program. If the GPU is full (the music engine keeps its models
    loaded), retry ONCE on the CPU - slower, never a conflict with the engine."""
    last = ""
    for cpu in ((False, True) if cpu_ok else (False,)):
        env = dict(os.environ)
        if cpu:
            env["CUDA_VISIBLE_DEVICES"] = ""
        r = subprocess.run([py, os.path.join(STUDIO_DIR, script)] + list(args), capture_output=True, text=True,
                           encoding="utf-8", errors="ignore", timeout=timeout, env=env,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        lines = [l for l in (r.stdout or "").strip().splitlines() if l.startswith("{")]
        js = _json.loads(lines[-1]) if lines else {}
        if js.get("ok"):
            if cpu:
                _warn(f"{script}: GPU was full - ran on the CPU")
            return js
        last = js.get("error") or (r.stderr or "")[-200:] or "no result"
        if cpu or not re.search(r"(?i)out of memory|CUDA|cudnn|CUBLAS", last):
            break
    raise RuntimeError(last)


def _sep_call(args: list, timeout: int) -> dict:
    # NO CPU retry: separating a whole beat on the CPU took so long that Bionic's 10-minute limit cut the request
    # (drill 12/15). GPU full -> the caller falls back to Demucs (fast) / skips the reverb remover.
    return _addon_run(SEP_PY, "sep_worker.py", args, timeout, cpu_ok=False)


SEP_MAX_LEFTOVER_DB = -20.0   # the new separator's parts must add back up to the take within this (else: Demucs)


def _sep_leftovers_db(audio_path: str, stems: dict):
    """How much of the take is missing when the separated parts are added back up (dB vs the take; lower = faithful)."""
    try:
        m, sr = librosa.load(audio_path, sr=22050, mono=True, duration=240)
        tot = None
        for k in ("drums", "bass", "vocals", "other"):
            if stems.get(k) and os.path.exists(stems[k]):
                y, _ = librosa.load(stems[k], sr=22050, mono=True, duration=240)
                tot = y if tot is None else tot[:min(len(tot), len(y))] + y[:min(len(tot), len(y))]
        n = min(len(m), len(tot))
        r = m[:n] - tot[:n]
        return float(10 * np.log10((np.mean(r ** 2) + 1e-12) / (np.mean(m[:n] ** 2) + 1e-12)))
    except Exception:
        return None


def _new_sep_stems(audio_path: str, out_dir: str) -> dict:
    """RoFormer separation (cleaner stems = less smear when a take is rebuilt), in its own environment."""
    js = _sep_call(["--stems", audio_path, out_dir], 240)
    return dict(js["stems"])


def _dereverb_melody(path: str) -> bool:
    """The melody part's reverb tails pulled back (the 'echoing, not in place' sound) - ON THE MELODY ONLY,
    blended so it stays natural. Returns True if applied."""
    c = _sep_cfg()
    if not (c.get("use") and c.get("dereverb") and os.path.exists(SEP_PY)):
        return False
    dry = path[:-4] + "_dry.wav"
    try:
        _sep_call(["--dereverb", path, dry], 180)
        a, sr = sf.read(dry, dtype="float32", always_2d=True)
        b, _ = sf.read(path, dtype="float32", always_2d=True)
        n = min(len(a), len(b))
        sf.write(path, SEP_DRY_MIX * a[:n] + (1 - SEP_DRY_MIX) * b[:n], sr, subtype="FLOAT")
        return True
    finally:
        if os.path.exists(dry):
            os.remove(dry)


AES_PY = os.path.join(STUDIO_DIR, ".aes_venv", "Scripts", "python.exe")   # Head of Quality's second ear (Meta Audiobox)
if not os.path.exists(AES_PY):   # 18 Dec, slim_studio.py: the second ear moved into the separator's env (same PyTorch)
    AES_PY = os.path.join(STUDIO_DIR, ".sep_venv", "Scripts", "python.exe")
AES_CFG = os.path.join(_sp.LOG_DIR, "aes_models.json")
AES_AUD_W = 0.20     # audition score per production-quality point (only once MooNxShaDoOW let it vote)
AES_PQ_REF = 7.0     # the grade moves +-0.5 around this production quality (voting only)


def _aes_cfg() -> dict:
    try:
        return _json.load(open(AES_CFG, encoding="utf-8"))
    except Exception:
        return {}


def _aes_ready() -> bool:
    return bool(_aes_cfg().get("ok") and os.path.exists(AES_PY))


def _aes_votes() -> bool:
    return _aes_ready() and bool(_aes_cfg().get("use"))


_AES_REST = {"until": 0.0}      # after a time-out the second ear rests: waiting for it again on every beat only costs time
AES_REST_S = 1800.0


def _aes_wait() -> str:
    """Why the second ear isn't asked right now ("" = ask it). 23 Dec: with a game running it couldn't get the graphics card and
    every beat waited its full 3 minutes for a number that is only reported."""
    if time.time() < _AES_REST["until"]:
        return "it was too slow on the last beat (the PC is busy)"
    try:
        import speed as _spd
        return _spd.gpu_taken()
    except Exception:
        return ""


def _aes_score(paths: list, timeout: int = 0) -> dict:
    """{path: {"avg": {PQ, CE, CU, PC}, "slices": [[t, {...}], ...]}} - 1-10, higher PQ/CE/CU = better."""
    _stop_point()
    try:
        return _addon_run(AES_PY, "aes_worker.py", ["--score"] + list(paths), timeout or 120 + 60 * len(paths))["files"]
    except subprocess.TimeoutExpired:
        _AES_REST["until"] = time.time() + AES_REST_S
        raise


MEL_REL_MIN_DB = -6.0     # melodic genres: the lead instruments (melody part) at least this loud vs the drums...
MEL_REL_AIM_DB = -3.0     # ...and raised toward this when they're buried (max +MEL_BOOST_MAX_DB)
MEL_BOOST_MAX_DB = 6.0


def _balance_check(wav: str, bpm: float, h1: float) -> bool:
    """Split the take once (kept for the rebuild) and measure the melody part (oud, qanun, strings...) against the drums
    over the body. True = the lead instruments are buried -> rebuild with the melody raised (a level move on ONE part)."""
    cdir = tempfile.mkdtemp(prefix="balance_")
    st = _split_6stems_or_4stems(wav, cdir)
    _STAGE["sep_cache"] = {"src": wav, "mtime": os.path.getmtime(wav), "dir": cdir, "stems": dict(st)}
    def rms(p):
        y, sr = librosa.load(p, sr=22050, mono=True)
        bar = 240.0 / float(bpm or 120)
        a, b = int(max(0.0, float(h1 or 0) - bar) * sr), int(max(len(y) / sr - 16.0, 1.0) * sr)
        y = y[a:b] if b > a + sr else y
        return float(np.sqrt(np.mean(y ** 2)) + 1e-9)
    rel = float(20 * np.log10(rms(st["other"]) / rms(st["drums"])))
    buried = rel < MEL_REL_MIN_DB
    boost = float(min(MEL_BOOST_MAX_DB, MEL_REL_AIM_DB - rel)) if buried else 0.0
    _STAGE["balance"] = {"rel_db": round(rel, 1), "boost_db": round(boost, 1)}
    if buried:
        _STAGE["mel_boost_db"] = boost
    return buried


GUIDE_INST_DIR = os.path.join(STUDIO_DIR, "cache", "guide_instrumentals")


def _guide_instrumental(path: str) -> str:
    """A genre guide song with the singer removed (drums + bass + instruments), made once per song and kept.
    MooNxShaDoOW 12/15: the melody 'filtered every second, no identity', oud almost silent - the engine was reworking the
    guide's VOICE into an instrument."""
    os.makedirs(GUIDE_INST_DIR, exist_ok=True)
    h = hashlib.md5(f"{os.path.abspath(path)}|{os.path.getsize(path)}".encode("utf-8", "ignore")).hexdigest()[:16]
    out = os.path.join(GUIDE_INST_DIR, f"{h}.wav")
    if os.path.exists(out) and os.path.getsize(out) > 100000:
        _GUIDE["novox"] = "reused"
        return out
    work = tempfile.mkdtemp(prefix="split_")
    try:
        st = _split_6stems_or_4stems(path, work)
        parts = [st[k] for k in ("drums", "bass", "other") if st.get(k) and os.path.exists(st[k])]
        if len(parts) < 3:
            raise RuntimeError("separation gave no instrument parts")
        ys = [sf.read(p_, dtype="float32", always_2d=True) for p_ in parts]
        n = min(len(y) for y, _ in ys)
        mix = sum(y[:n] for y, _ in ys)
        pk = float(np.max(np.abs(mix))) + 1e-9
        sf.write(out + ".tmp.wav", mix / max(1.0, pk / 0.97), ys[0][1], subtype="FLOAT")
        os.replace(out + ".tmp.wav", out)
        _GUIDE["novox"] = "made"
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _split_6stems_or_4stems(audio_path: str, out_dir: str) -> dict:
    pre_ = _PRE_STEMS.get(audio_path)
    if pre_ and all(os.path.exists(v) for v in pre_.values()):   # a composed beat: its parts were rendered separately
        os.makedirs(out_dir, exist_ok=True)
        st = {}
        for k, v in pre_.items():
            st[k] = os.path.join(out_dir, f"{k}.wav")
            shutil.copyfile(v, st[k])
        st["other"] = st["harmony_all"]
        return st
    sc_ = _STAGE.get("sep_cache") or {}
    if sc_.get("src") == audio_path and os.path.exists(audio_path) and sc_.get("mtime") == os.path.getmtime(audio_path) \
            and all(os.path.exists(v) for v in sc_.get("stems", {}).values() if isinstance(v, str)):
        os.makedirs(out_dir, exist_ok=True)   # already split by the balance check: reuse (no second separation)
        st = {}
        for k, v in sc_["stems"].items():
            if isinstance(v, str) and k != "harmony_all":
                st[k] = os.path.join(out_dir, f"{k}.wav")
                shutil.copyfile(v, st[k])
        st["harmony_all"] = st["other"]
        return st
    """vocals / drums / bass / other with the 4-stem htdemucs model (lighter on the GPU than the 6-stem one).
    GPU first, CPU if the GPU is busy or out of memory."""
    in_name = os.path.splitext(os.path.basename(audio_path))[0]
    last = ""
    if _sep_on():
        try:
            st = _new_sep_stems(audio_path, os.path.join(out_dir, "roformer", in_name))
            lo_ = _sep_leftovers_db(audio_path, st)   # do the parts add back up to the take? (A/B 12/15: one beat lost -14 dB)
            if lo_ is not None and lo_ > SEP_MAX_LEFTOVER_DB:
                raise RuntimeError(f"its parts lost too much of the take ({lo_:.1f} dB left over, limit {SEP_MAX_LEFTOVER_DB:g})")
            st["harmony_all"] = st["other"]
            _STAGE["separator"] = _sep_cfg().get("stems")
            return st
        except Exception as e:
            _warn(f"new separator failed ({str(e)[-80:]}) - used Demucs")
    for device in ("cuda", "cpu"):
        try:
            _run_demucs("htdemucs", device, out_dir, audio_path)
            sdir = os.path.join(out_dir, "htdemucs", in_name)
            stems = {k: os.path.join(sdir, f"{k}.wav") for k in ("vocals", "drums", "bass", "other")}
            if all(os.path.exists(v) for v in stems.values()):
                stems["harmony_all"] = stems["other"]
                if device == "cpu":
                    _warn("Demucs ran on CPU (GPU busy or out of memory) - slower but fine")
                return stems
        except Exception as e:
            last = str(e)[-160:]
    raise RuntimeError(f"stem separation failed on GPU and CPU: {last}")

def _robust_bpm(mix_path: str, drums_path: str = "", fallback: float = 0.0) -> float:
    """Tempo over 150 s of the drums stem AND the full song (quiet intros fooled a 45 s drums-only reading:
    'Lose Yourself' came out 68 instead of 86). Drums win only when both agree."""
    try:
        b_mix = _tc.estimate_tempo(_tc._decode_mono(mix_path, FFMPEG, 22050, 150), 22050)
    except Exception:
        return fallback
    try:
        if drums_path and os.path.exists(drums_path):
            b_drm = _tc.estimate_tempo(_tc._decode_mono(drums_path, FFMPEG, 22050, 150), 22050)
            if abs(b_drm - b_mix) / b_mix < 0.04:
                return round(b_drm, 1)
    except Exception:
        pass
    return round(b_mix, 1)

def _extend_guide(path: str, dur: float, bpm: float) -> str:
    """Make a guide at least `dur` long: after it ends, continue from a bar-aligned point in its middle (the groove,
    not the intro) with a 2 s crossfade - repeated until long enough, then trimmed to `dur`."""
    rl = float(librosa.get_duration(path=path))
    bar = 240.0 / float(bpm or 120)
    off = max(bar, round(min(40.0, rl * 0.3) / bar) * bar)
    cur = path
    outs = []
    for i in range(6):
        if float(librosa.get_duration(path=cur)) >= dur:
            break
        nxt = os.path.join(tempfile.gettempdir(), f"guide_ext_{os.getpid()}_{i}.wav")
        subprocess.run([FFMPEG, "-y", "-i", cur, "-ss", f"{off:.3f}", "-i", path, "-filter_complex",
                        "[0:a][1:a]acrossfade=d=2:c1=tri:c2=tri[o]", "-map", "[o]", "-ar", "44100", "-ac", "2", nxt],
                       check=True, capture_output=True, text=True)
        outs.append(nxt)
        cur = nxt
    final = os.path.join(tempfile.gettempdir(), f"guide_ext_{os.getpid()}_{int(time.time())}.wav")
    subprocess.run([FFMPEG, "-y", "-i", cur, "-t", f"{dur:.2f}", "-ar", "44100", "-ac", "2", final], check=True, capture_output=True, text=True)
    for o in outs:
        try:
            os.remove(o)
        except OSError:
            pass
    return final


def _build_clean_ref_and_analyze(audio_path: str) -> dict:
    os.makedirs(REF_CACHE_DIR, exist_ok=True)
    st = os.stat(audio_path)
    stem_base = _safe_slug(f"{os.path.splitext(os.path.basename(audio_path))[0]}_{st.st_size}_{int(st.st_mtime)}", "ref")
    melody_guide_ref = os.path.join(REF_CACHE_DIR, f"{stem_base}_pure_beat_ref.wav")
    melody_only_ref = os.path.join(REF_CACHE_DIR, f"{stem_base}_melody_ref.wav")   # no drums: for "lock it"
    saved_vox = os.path.join(REF_CACHE_DIR, f"{stem_base}_vocals.wav")

    real_dur = float(librosa.get_duration(path=audio_path))
    full_dur = _clamp_dur(real_dur)
    if real_dur > MAX_DUR:
        _warn(f"source is {int(real_dur)}s, only the first {MAX_DUR}s are used")
    y, sr = librosa.load(audio_path, sr=22050, duration=45)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    raw_bpm = round(float(np.atleast_1d(tempo)[0]), 1)

    ref_stem_dir = tempfile.mkdtemp(prefix="ref_inspect_")
    long_bpm = 0.0
    y_inst_anal, y_drm_anal, y_bas_anal, y_vox_anal = y, y, y, y
    try:
        stems = _cached_split(audio_path)   # shared with the genre detection: the song is split once, not twice
        if os.path.exists(stems["harmony_all"]): y_inst_anal, _ = librosa.load(stems["harmony_all"], sr=22050, duration=45)
        if os.path.exists(stems["drums"]):       y_drm_anal, _  = librosa.load(stems["drums"], sr=22050, duration=45)
        long_bpm = _robust_bpm(audio_path, stems["drums"])
        if os.path.exists(stems["bass"]):        y_bas_anal, _  = librosa.load(stems["bass"], sr=22050, duration=45)
        if os.path.exists(stems["vocals"]):
            y_vox_anal, _ = librosa.load(stems["vocals"], sr=22050, duration=45)
            os.makedirs(os.path.dirname(saved_vox), exist_ok=True)
            shutil.copyfile(stems["vocals"], saved_vox)

        if not os.path.exists(melody_guide_ref) and all(os.path.exists(stems[k]) for k in ("harmony_all", "bass", "drums")):
            subprocess.run([
                FFMPEG, "-y", "-i", stems["harmony_all"], "-i", stems["bass"], "-i", stems["drums"],
                "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.0[out]",
                "-map", "[out]", "-t", str(full_dur), melody_guide_ref
            ], check=True, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        if not os.path.exists(melody_only_ref) and all(os.path.exists(stems[k]) for k in ("harmony_all", "bass")):
            # melody + chords + bass, WITHOUT the drums: "lock it" then follows the notes closely while the
            # genre profile decides the drums (with the drums in the guide the model drifted into other grooves)
            subprocess.run([
                FFMPEG, "-y", "-i", stems["harmony_all"], "-i", stems["bass"],
                "-filter_complex", "[0:a][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.0[out]",
                "-map", "[out]", "-t", str(full_dur), melody_only_ref
            ], check=True, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    except Exception as e:
        _warn(f"stem analysis failed ({str(e)[-120:]}), used full mix")
        y_inst_anal, _ = librosa.effects.hpss(y)
    finally:
        shutil.rmtree(ref_stem_dir, ignore_errors=True)

    if not os.path.exists(melody_guide_ref):
        melody_guide_ref = audio_path

    key_str = _detect_key(y_inst_anal, sr)
    bpm, feel = _analyze_rhythm_and_pitch(y_drm_anal, y_bas_anal, y_inst_anal, y_vox_anal, sr, raw_bpm)
    bpm = long_bpm or _robust_bpm(audio_path, "", bpm) or bpm
    return {
        "bpm": bpm, "musical_key": key_str, "duration_sec": full_dur,
        "reference_audio_path": melody_guide_ref,
        "melody_ref": melody_only_ref if os.path.exists(melody_only_ref) else "",
        "vocals_path": saved_vox if os.path.exists(saved_vox) else "",
        "feel": feel,
    }
