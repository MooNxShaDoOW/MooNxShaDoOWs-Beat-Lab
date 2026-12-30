"""MooNxShaDoOW's Beat Lab - studio part 09: the critic's verdict, stem export, the cache, vocal cleaning, Mode 2 limits.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
def _evaluate(mp3: str, chk: dict, mode: str, genre_hint: str = "", ref: str = "") -> dict:
    """Mode-aware judgement of a finished take: measured numbers + AI listening. Never fails the generation.
    `ref` = the song the beat should sound like (Mode 1 with a link)."""
    _stop_point()
    if _comp is not None and isinstance(chk, dict) and "dna" not in chk and genre_hint:
        g_dna = _comp.genre_of(str(genre_hint))
        if g_dna:
            chk["dna"] = {"genre": g_dna}   # reference only (no note-level checks for AI audio / remixes)
    if _cr is not None:
        _cr._STATE["anchors"] = _example_anchors()
        _cr._STATE["lift_want"] = max(1.5, float(_mix_profile().get("lift", 3.5)) - 0.5)
        if isinstance(chk, dict) and "ticks" not in chk:
            chk["ticks"] = _ticks(mp3)   # the team's ear for clicky ticks (MooNxShaDoOW 17 Dec)
        try:
            ev_ = _cr.evaluate(mp3, chk, genre_hint, mode, FFMPEG, ref_path=ref or None)
            ev_["ticks"] = chk.get("ticks") or {}
            return ev_
        except Exception as e:
            _warn(f"AI critic skipped ({type(e).__name__}: {str(e)[-80:]})")
    warns = [t for l, t in _tc._verdicts(chk) if l == "WARN"] if not chk.get("error") else [chk["error"]]
    return {"name": os.path.basename(mp3), "mode": mode, "verdict": "BAD" if len(warns) >= 2 else "WEAK" if warns else "GOOD",
            "score": _tc.take_score(chk), "problems": [("warn", w) for w in warns], "works": [], "lines": [], "tips": [],
            "listened": False}

def _critique_line(ev: dict) -> str:
    if _cr is not None:
        return _cr.format_critique(ev, full=False)
    return f"critique: {ev['verdict']}" + (f" - {ev['problems'][0][1]}" if ev["problems"] else "")

def _stems_for(mp3: str) -> str:
    return os.path.join(BEATS_DIR, "stems", os.path.splitext(os.path.basename(mp3))[0])

def _export_beat_stems(stems: dict, mp3: str, out_dir: str = "", voice: bool = False) -> str:
    """Settings -> 'Save stems with each new beat' (18 Dec; off by default - MooNxShaDoOW keeps only the MP3, other users may
    want them): drums / bass / melody as 320 kbps MP3s in beats\\stems\\<beat name>\\. One shared gain for all
    three, so they keep their balance and add back up to the beat; the loudest peaks at -1 dBFS."""
    out_dir = out_dir or _stems_for(mp3)
    os.makedirs(out_dir, exist_ok=True)
    xs = {}
    for name_, key_ in (("drums", "drums"), ("bass", "bass"), ("melody", "harmony_all")) + ((("vocals", "vocals"),) if voice else ()):
        p_ = stems.get(key_)
        if p_ and os.path.exists(p_):
            xs[name_], _sr = sf.read(p_, dtype="float32", always_2d=True)
    if not xs:
        return ""
    pk = max(float(np.abs(x).max()) for x in xs.values()) + 1e-9
    g = (10 ** (-1 / 20)) / pk
    for name_, x in xs.items():
        tmp_ = os.path.join(out_dir, f".{name_}.tmp.wav")
        sf.write(tmp_, x * g, 44100, subtype="FLOAT")
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", tmp_, "-b:a", "320k",
                        "-metadata", f"title={os.path.splitext(os.path.basename(mp3))[0]} - {name_}",
                        os.path.join(out_dir, f"{name_}.mp3")], check=True)   # (subprocess.run hides its window - see top)
        os.remove(tmp_)
    return out_dir

def _stems_dir_for(name: str) -> str:
    """Kept stems go to beats/stems; otherwise a temp folder that is deleted after the self-check."""
    if KEEP_STEMS:
        return os.path.join(BEATS_DIR, "stems", name)
    return tempfile.mkdtemp(prefix="stems_check_")

def _drop_take(mp3: str) -> None:
    """A take that isn't kept goes, and its saved stems with it."""
    for gone, p in ((os.remove, mp3), (shutil.rmtree, _stems_for(mp3))):
        try:
            if os.path.exists(p) and (gone is os.remove or KEEP_STEMS):
                gone(p)
        except OSError as e:
            _warn(f"a take that isn't used could not be removed ({str(e)[-60:]})")


def _take_over(better: str, first: str) -> str:
    """The better take gets the first one's name, and its stems too. -> its path. When a player holds the first one open, the better one keeps its own name."""
    if not better or os.path.normcase(better) == os.path.normcase(first):
        return first
    try:
        os.replace(better, first)
    except OSError:
        _warn(f"the first try is open in another program, so the better one is kept as '{os.path.basename(better)}'")
        return better
    if KEEP_STEMS and os.path.isdir(_stems_for(better)):
        try:
            shutil.rmtree(_stems_for(first), ignore_errors=True)
            os.replace(_stems_for(better), _stems_for(first))
        except OSError as e:
            _warn(f"the stems of the better take are in '{os.path.basename(_stems_for(better))}' ({str(e)[-60:]})")
    if _cr is not None:
        _cr.rename_source(better, first)
    return first


def _drop_temp_stems(path: str) -> None:
    if not KEEP_STEMS and path and os.path.basename(path).startswith("stems_check_"):
        shutil.rmtree(path, ignore_errors=True)

def _dir_size(p: str) -> int:
    t = 0
    for root, _, files in os.walk(p):
        for f in files:
            try: t += os.path.getsize(os.path.join(root, f))
            except OSError: pass
    return t

def _prune_cache() -> None:
    """Delete the studio's own temp files: cache entries older than CACHE_MAX_DAYS, then oldest first above CACHE_MAX_GB."""
    try:
        if not os.path.isdir(REF_CACHE_DIR):
            return
        now = time.time()
        items = []
        for n in os.listdir(REF_CACHE_DIR):
            fp = os.path.join(REF_CACHE_DIR, n)
            mt = os.path.getmtime(fp)
            sz = _dir_size(fp) if os.path.isdir(fp) else os.path.getsize(fp)
            if now - mt > CACHE_MAX_DAYS * 86400:
                shutil.rmtree(fp, ignore_errors=True) if os.path.isdir(fp) else os.remove(fp)
            else:
                items.append((mt, sz, fp))
        total = sum(sz for _, sz, _ in items)
        for mt, sz, fp in sorted(items):
            if total <= CACHE_MAX_GB * 1e9:
                break
            shutil.rmtree(fp, ignore_errors=True) if os.path.isdir(fp) else os.remove(fp)
            total -= sz
        _drop_left_work(now - 3600)   # leftovers from crashed runs
    except Exception as e:
        _warn(f"cache cleanup skipped ({str(e)[-80:]})")

def _parse_seed(seed) -> int:
    """Random unless a real seed was given. Typical made-up seeds (42, 1234, ...) count as 'not given'."""
    try:
        v = int(float(seed)) if seed is not None and str(seed).strip() != "" else -1
    except ValueError:
        v = -1
    return v if v >= 1000 and v not in _PLACEHOLDER_SEEDS else random.randint(1, 2147483647)

def _resolve_song(song_query_or_file) -> tuple[str, str]:
    """Return (local_audio_path, title) for a link, '<Artist> - <Song>' text or local file."""
    raw = str(song_query_or_file or "").strip()
    local = resolve_audio(raw) if raw and not raw.startswith(("http://", "https://")) else ""
    if local and "_pure_beat_ref" not in os.path.basename(local):
        return local, os.path.splitext(os.path.basename(local))[0]
    q = _pick_query(raw)
    if not q:
        raise ValueError("give the YouTube link, '<Artist> - <Song>', or a local file. Generic text like 'Official Audio' alone is not a song. DO NOT RETRY: pass the user's YouTube link exactly as they wrote it, or ask them for it.")
    return _download_yt_audio(q, trim_intro=False)   # remixes keep the full song, intro included


def _cached_split(audio_path: str) -> dict:
    """Demucs stems of a source song, cached per file (size + mtime) so extra takes and re-runs skip the split."""
    st = os.stat(audio_path)
    key = _safe_slug(f"{os.path.basename(audio_path)}_{st.st_size}_{int(st.st_mtime)}", "src")
    cdir = os.path.join(REF_CACHE_DIR, "stems_" + key)
    names = ("vocals", "drums", "bass", "harmony_all")
    cached = {k: os.path.join(cdir, f"{k}.wav") for k in names}
    if all(os.path.exists(v) for v in cached.values()):
        return cached
    tmp = tempfile.mkdtemp(prefix="split_")
    try:
        with GPU_LOCK:
            stems = _split_6stems_or_4stems(audio_path, tmp)
        os.makedirs(cdir, exist_ok=True)
        for k in names:                                                       # (whole or not there: a stopped copy is never reused)
            shutil.copyfile(stems[k], cached[k] + ".part")
            os.replace(cached[k] + ".part", cached[k])
        return cached
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _song_instrumental(audio_path: str) -> str:
    """The linked song without its vocals (Demucs drums + bass + melodic parts summed), cached next to its stems -
    what a 'beat like a song' is compared with (22 Dec)."""
    st_ = _cached_split(audio_path)
    out_ = os.path.join(os.path.dirname(st_["drums"]), "no_vocals.wav")
    if os.path.exists(out_):
        return out_
    parts_ = [sf.read(st_[k], dtype="float32", always_2d=True) for k in ("drums", "bass", "harmony_all")]
    sr_ = parts_[0][1]
    n_ = min(len(y_) for y_, _ in parts_)
    ch_ = max(y_.shape[1] for y_, _ in parts_)
    mix_ = np.zeros((n_, ch_), dtype=np.float32)
    for y_, _ in parts_:
        mix_ += y_[:n_] if y_.shape[1] == ch_ else np.repeat(y_[:n_, :1], ch_, axis=1)
    pk_ = float(np.max(np.abs(mix_))) or 1.0
    sf.write(out_ + ".tmp.wav", mix_ / max(1.0, pk_ / 0.98), sr_, subtype="FLOAT")
    os.replace(out_ + ".tmp.wav", out_)
    return out_

VOX_BLEED_ALPHA = 0.35   # how hard the leftover-music cleanup pushes (0 = off); higher = cleaner but thinner vocal
VOX_ALPHAS = ((0.2, 0.2), (0.35, 0.2), (0.6, 0.2), (1.0, 0.15), (1.6, 0.1), (2.5, 0.06))   # (strength, floor), gentle -> firm
VOX_LEAK_TARGET = -40.0  # dB of music left where nobody sings: clean enough, stop there
VOX_KEEP_DB = 1.0        # the singing itself may lose at most this much level


def _vocal_leak_db(path: str):
    """How much is left in the vocal where nobody sings: the level of its quiet stretches vs its sung level (dB).
    Lower = cleaner (pure vocal ~ -45 dB or less; music leaking behind the singer ~ -25 dB)."""
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    hop = int(0.1 * sr)
    n = len(m) // hop
    if n < 20:
        return None
    r = 20 * np.log10(np.sqrt((m[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    top = np.percentile(r, 90)
    quiet = r[r < top - 30]
    gaps = np.sort(r)[: max(3, n // 10)] if len(quiet) < 3 else quiet
    return round(float(np.mean(gaps) - top), 1)


def _np_stft(x, n=2048, hop=512):
    w = np.hanning(n).astype(np.float32)
    pad = np.pad(x, (n // 2, n // 2 + n))
    fr = np.lib.stride_tricks.sliding_window_view(pad, n)[::hop]
    Z = np.empty((len(fr), n // 2 + 1), np.complex64)                         # (in pieces and in single precision: ten minutes took 8 GB)
    for a in range(0, len(fr), 1024):
        Z[a:a + 1024] = np.fft.rfft(fr[a:a + 1024] * w, axis=1)
    return Z, len(x)


def _np_istft(Z, L, n=2048, hop=512):
    w = np.hanning(n).astype(np.float32)
    fr = np.fft.irfft(Z, n=n, axis=1) * w
    out = np.zeros(hop * (len(fr) - 1) + n, np.float64)
    norm = np.zeros_like(out)
    for i, f in enumerate(fr):
        out[i * hop:i * hop + n] += f
        norm[i * hop:i * hop + n] += w ** 2
    out /= np.maximum(norm, 1e-8)
    return out[n // 2:n // 2 + L].astype(np.float32)


def _clean_vocals(src: str, orig: dict) -> dict:
    """Mode 2's vocal, as clean as possible (MooNxShaDoOW 16 Dec: "without taking some of the real song melody behind the
    singer"): 1) vocal-only RoFormer models (in the separator's own environment) + a min-magnitude ensemble,
    2) the leftover music cleanup: where the separated instruments are much louder than the vocal at that time and
    frequency, the vocal is turned down there (a soft Wiener-style mask). Cached next to the song's stems.
    Without a card only 2). Returns orig with "vocals" replaced (+ "vocals_report"), or orig unchanged when the models aren't installed."""
    models = _gfx.has_card() and bool(_sep_cfg().get("vocals")) and os.path.exists(SEP_PY)     # (without a card: hours. The cleanup alone then)
    if not models and _gfx.has_card():
        return orig
    out = os.path.join(os.path.dirname(orig["vocals"]), "vocals_clean.wav")
    rep = {"before_db": _vocal_leak_db(orig["vocals"])}
    if not os.path.exists(out):
        raw = out[:-4] + "_models.wav"
        if models:
            with GPU_LOCK:
                rep["models"] = _sep_call(["--vocals", src, raw], 900).get("models")
        v, sr = sf.read(raw if models else orig["vocals"], dtype="float32", always_2d=True)
        inst = None
        for k in ("drums", "bass", "harmony_all"):
            x, sr2 = sf.read(orig[k], dtype="float32", always_2d=True)
            if sr2 != sr:
                continue
            n_ = min(len(v), len(x))
            inst = x[:n_] if inst is None else inst[:n_] + x[:n_]
        if inst is not None and VOX_BLEED_ALPHA > 0:
            # AUTOMATIC strength: try gentle -> firm, keep the firmest that still leaves the singing itself intact
            # (sung level drops <= VOX_KEEP_DB) and stop as soon as the leftover music is down to VOX_LEAK_TARGET
            n_ = min(len(v), len(inst))
            specs = []
            for ch in range(v.shape[1]):
                V, L_ = _np_stft(v[:n_, ch])
                I, _ = _np_stft(inst[:n_, min(ch, inst.shape[1] - 1)])
                specs.append((V, np.abs(V) ** 2, np.abs(I) ** 2, L_))
            k_ = np.ones(5) / 5

            def _apply(step):
                alpha, floor = step
                y = np.zeros((n_, v.shape[1]), np.float32)
                for ch, (V, pv, pi, L_) in enumerate(specs):
                    mask = pv / (pv + alpha * pi + 1e-12)
                    mask = np.apply_along_axis(lambda r_: np.convolve(r_, k_, "same"), 0, mask)
                    y[:, ch] = _np_istft(V * np.maximum(floor, mask), L_)
                return y

            def _sung_db(x):
                m = x.mean(axis=1)
                hop = int(0.1 * sr)
                r = np.sqrt((m[: len(m) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9
                return 20 * np.log10(np.percentile(r, 90))

            base_sung = _sung_db(v)
            best, chosen = v, 0.0
            for i_, alpha in enumerate(VOX_ALPHAS):
                y = _apply(alpha)
                tmp_ = out[:-4] + "_try.wav"
                sf.write(tmp_, y, sr, subtype="FLOAT")
                leak = _vocal_leak_db(tmp_)
                os.remove(tmp_)
                if base_sung - _sung_db(y) > VOX_KEEP_DB:
                    break                                               # it started eating the voice: keep the last one
                best, chosen = y, f"{i_ + 1}/{len(VOX_ALPHAS)}"
                if leak is not None and leak <= VOX_LEAK_TARGET:
                    break
            v = best
            rep["strength"] = chosen
        sf.write(out[:-4] + "_new.wav", v, sr, subtype="FLOAT")
        os.replace(out[:-4] + "_new.wav", out)                                # (a full drive left half a vocal under this name, and the next remix took it)
        try:
            os.remove(raw)
        except OSError:
            pass
    rep["after_db"] = _vocal_leak_db(out)
    o2 = dict(orig)
    o2["vocals"] = out
    o2["vocals_report"] = rep
    return o2


def _instruments_in_text(text: str) -> list:
    """Instrument names in a request: the composer's own names (piano, strings, ...) plus the wider profile list.
    Longest first, and a matched name is used up - 'grand piano' doesn't also count as 'piano'."""
    names = set(INSTRUMENT_PROFILES)
    try:
        import genre_instruments as gi_
        names |= set(gi_.NAMES.values())
    except Exception:
        pass
    left, found = str(text or ""), []
    for k in sorted(names, key=len, reverse=True):
        rx = re.compile(rf"(?i)(?<![\w-]){re.escape(k)}(?![\w-])")
        if rx.search(left):
            found.append(k)
            left = rx.sub(" ", left)
    pos = {k: str(text).lower().find(k.lower()) for k in found}
    return sorted(found, key=lambda k: pos[k])   # in the order the user wrote them


# OFF (MooNxShaDoOW 18 Dec, first real run): the listening model can't NAME instruments inside a mixed music stem - it heard
# oud, balalaika, fiddle and qanun in a boom bap rap song, and the swap rebuilt the song around a band that never was.
LINEUP_BY_NAME = False


def _orig_lineup(path: str) -> list:
    """The ORIGINAL's melodic instruments (MooNxShaDoOW 17 Dec: 'if a track has 7 instruments it should replace all 7 with close
    calls'): the critic's ear on the song's music stem (no vocals, drums or bass), every 20 s; an instrument counts when
    it is heard in a quarter of the stretches, or very clearly once. Strongest/most present first, at most 6.
    Cached per song - a second take doesn't listen again. [] when the ear can't listen."""
    if not LINEUP_BY_NAME or _cr is None or _comp is None or not path or not os.path.exists(path):
        return []
    cache_p = os.path.join(LOG_DIR, "orig_lineup.json")
    json = _json
    try:
        st_ = os.stat(path)
        key_ = f"{os.path.basename(os.path.dirname(path))}/{os.path.basename(path)}:{st_.st_size}"
    except OSError:
        key_ = path
    try:
        with open(cache_p, encoding="utf-8") as fh_:
            cache_ = json.load(fh_)
    except Exception:
        cache_ = {}
    if key_ in cache_:
        return list(cache_[key_])
    try:
        segs = _cr.segment_listen(path, FFMPEG, win=20.0) or []
    except Exception as e:
        _warn(f"couldn't list the original's instruments ({str(e)[-80:]})")
        return []
    cnt, best = {}, {}
    for s_ in segs:
        for k, z in (s_.get("heard") or {}).items():
            if k in _comp.SWAP_ROLE:
                cnt[k] = cnt.get(k, 0) + 1
                best[k] = max(best.get(k, 0.0), float(z))
    n_ = max(1, len(segs))
    keep = [k for k in cnt if cnt[k] >= max(1, round(0.25 * n_)) or best[k] >= 1.5]
    keep.sort(key=lambda k: (-cnt[k], -best[k]))
    keep = keep[:6]
    if segs:   # only cache a real listen
        cache_[key_] = keep
        try:
            if len(cache_) > 200:
                cache_ = dict(list(cache_.items())[-150:])
            with open(cache_p, "w", encoding="utf-8") as fh_:
                json.dump(cache_, fh_)
        except Exception:
            pass
    return keep


def composer_instrument_names() -> list:
    """The instruments the composer can play on THIS PC, in English (genre_instruments.NAMES)."""
    try:
        avail = set(_ins.available(os.path.join(STUDIO_DIR, "samples"), FFMPEG))
    except Exception:
        avail = set()
    import genre_instruments as gi_
    return [n for i, n in gi_.NAMES.items() if i in avail] + [n for i, n in _mine_words().items() if i in avail]


def _mode2_limits(style_tags, mode: str) -> str:
    """Mode 2 only within what the composer plays: a remix needs one of its genres, a swap one of its instruments."""
    gone_ = _composer_missing(remix=True)
    if gone_:
        return gone_
    words = style_tags if isinstance(style_tags, str) else ", ".join(map(str, style_tags or []))
    gens = ", ".join(_comp.GENRES)
    if mode == "restyle" and not _comp.genre_of(words):
        return f"NOT MADE: name the genre to remix into - the studio plays: {gens}."
    if mode == "swap":
        try:
            avail = _ins.available(os.path.join(STUDIO_DIR, "samples"), FFMPEG)
        except Exception:
            avail = []
        if not _comp.asked_instruments(words, avail):
            return ("NOT MADE: name the instruments to swap in - the studio's kit has: "
                    + ", ".join(composer_instrument_names()) + ".")
    return ""


def _ref_emb(r: dict):
    """A reference's embedding for judging: the beat-only one (no rapper) when it was measured by the SAME critic model
    as the full song - the same song in the same model is always clearly alike (cosine > 0.3). MooNxShaDoOW 17 Dec: the
    beat-only re-measure fell back to another CLAP model (same song scored -0.02 against itself), so those can't be
    compared with beats the studio's critic hears - the full-song embedding is used for them until re-measured."""
    eb, ef = r.get("emb_beat"), r.get("emb")
    if eb and ef and len(eb) == len(ef):
        a, b = np.asarray(eb, dtype=np.float64), np.asarray(ef, dtype=np.float64)
        if float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)) > 0.3:
            return eb
        return ef
    return ef or eb
