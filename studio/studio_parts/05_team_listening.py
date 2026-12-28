"""MooNxShaDoOW's Beat Lab - studio part 05: the team's listening: sections, the specialists and the DJ.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""


def _master_cleared() -> bool:
    """True when two independent checks say the master did NOT damage the take: the clarity control (the take with only
    the master's level moves) scored as low as the beat (= loudness bias of the listening model), or the second ear
    (Meta Audiobox) rates the beat's production quality as high as the take's."""
    cc, bb = _STAGE.get("control_body_cl"), _STAGE.get("beat_body_cl")
    if cc is not None and bb is not None and cc <= bb + 0.05:
        return True
    at = _STAGE.get("aes_take")
    ab = _STAGE.get("aes_beat")
    return bool(at and ab and ab.get("PQ", 0) >= at.get("PQ", 0) - 0.3)


SIG_MIN_SHARE = 0.6   # a signature instrument should be heard in at least 60% of the body's sections
BASS_PRESENT_SHARE = 0.12   # a bass part is playing when 40-250 Hz holds at least 12% of a section's energy


def _is_bass_part(name: str) -> bool:
    n = str(name).lower()
    return "bass" in n and "drum" not in n and "kick" not in n


def _low_share_by_section(path: str, starts: list, win: float = 10.0) -> dict:
    """{section start: share of its energy in 40-250 Hz} - how the bass is checked (measured, not guessed)."""
    sr = 11025
    y = _tc._decode_mono(path, FFMPEG, sr)
    out = {}
    for t in starts:
        seg = y[int(t * sr):int((t + win) * sr)]
        if len(seg) < sr:
            continue
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        f = np.fft.rfftfreq(len(seg), 1.0 / sr)
        tot = float(S[f >= 40].sum()) + 1e-12
        out[t] = float(S[(f >= 40) & (f < 250)].sum()) / tot
    return out


def _energy_curve(path: str, step: float = 2.0, seconds=None) -> np.ndarray:
    """Loudness (dB) every 2 s - the shape of the arrangement (verses, hooks, breaks)."""
    y = _tc._decode_mono(path, FFMPEG, 11025, seconds)
    n = int(step * 11025)
    k = len(y) // n
    if k < 4:
        return np.zeros(0)
    return 20 * np.log10(np.sqrt(np.mean(y[:k * n].reshape(k, n) ** 2, axis=1)) + 1e-6)


def _baseline_embs(genre: str, lib: dict) -> list:
    """'Typical music' for the specialists = the library's songs from OTHER families (MooNxShaDoOW's library is mostly Arabic:
    measured against itself, the oud never stands out in an Arabic genre). Falls back to the whole library."""
    fam = _gs_fam(genre)
    other = [np.asarray(r["emb"], dtype=np.float64) for g, v in lib.items() if _gs_fam(g) != fam or not fam
             for r in _good(v) if r.get("emb")]
    if len(other) >= 10:
        return other
    return [np.asarray(r["emb"], dtype=np.float64) for v in lib.values() for r in _good(v) if r.get("emb")]


def _genre_instr_ear(genre: str, names: list) -> dict:
    """The Instrument Specialist's yardstick, per genre: how strongly the listening model hears each instrument in the
    genre's OWN reference songs vs in typical music (the whole library). A section 'has' the instrument when it sounds at
    least halfway from typical toward the genre's references. {name: threshold}, or {name: None} when the ear can't
    tell that instrument apart in this genre (then it is not judged - no false alarm)."""
    lib = _genre_lib()
    refs = [np.asarray(r["emb"], dtype=np.float64) for r in _good(lib.get(genre)) if r.get("emb")]
    allr = _baseline_embs(genre, lib)
    if len(refs) < 3 or len(allr) < 10:
        return {}
    T = _cr.embed_text([_cr.INSTRUMENTS[n] for n in names])
    if T is None:
        return {}
    unit = lambda e: e / (np.linalg.norm(e) + 1e-9)
    out = {}
    for n, t in zip(names, T):
        g = np.array([float(np.dot(t, unit(e))) for e in refs if len(e) == len(t)])
        a = np.array([float(np.dot(t, unit(e))) for e in allr if len(e) == len(t)])
        if len(g) < 3 or len(a) < 10:
            continue
        out[n] = None if (g.mean() - a.mean()) < 0.5 * (a.std() + 1e-9) else float(a.mean() + 0.5 * (g.mean() - a.mean()))
    return out


def _ticks(mp3: str) -> dict:
    """MooNxShaDoOW 17 Dec: 'the clicking is annoying'. Sharp high ticks (hats, crackle, rims): how many per second and how far
    they stick out - of the high end (spikiness) and of the whole mix. Measured on 30 s from the body of the track; ticks found there must be found in one of two
    other places too: in a breakdown, with kick and bass out on purpose, the plainest hats stand alone."""
    try:
        raw = subprocess.run([FFMPEG, "-v", "error", "-i", mp3, "-ac", "1", "-ar", "44100", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        first = _ticks_at(x, 0.3)
        bad = lambda t: 2 if _is_clicky(t) else 1 if _is_ticky(t) else 0
        if not bad(first) or len(x) < 44100 * 90:
            return first
        return sorted([first, _ticks_at(x, 0.5), _ticks_at(x, 0.7)], key=bad)[1]
    except Exception:
        return {}


def _ticks_at(x, share: float) -> dict:
    """_ticks on the 30 s that begin at this share of the beat."""
    try:
        sr, n, hop = 44100, 1024, 256
        a = int(len(x) * share)
        seg = x[a:a + sr * 30]
        if len(seg) < sr * 10:
            return {}
        fr = np.lib.stride_tricks.sliding_window_view(seg, n)[::hop]
        F = np.abs(np.fft.rfft(fr * np.hanning(n), axis=1)) ** 2
        fq = np.fft.rfftfreq(n, 1 / sr)
        hi, tot = F[:, fq > 5000].sum(1), F.sum(1)
        on = np.maximum(0, np.diff(np.log(hi + 1e-12), prepend=0))
        hits = np.where(on > on.mean() + 2 * on.std())[0]
        if len(hits) < 3:
            return {"rate": 0.0, "spike_db": 0.0, "out_db": -60.0}
        return {"rate": round(len(hits) / (len(seg) / sr), 1),
                "spike_db": round(float(10 * np.log10(np.median(hi[hits]) / (np.median(hi) + 1e-12))), 1),
                "out_db": round(float(10 * np.log10(np.median(hi[hits]) / (np.median(tot) + 1e-12))), 1)}
    except Exception:
        return {}


CLICKY = {"rate": 4.0, "spike_db": 27.0, "loud_out_db": -7.0}   # from MooNxShaDoOW's ratings (17 Dec): his clicky beats crossed these


def _is_clicky(t: dict) -> bool:
    return bool(t) and ((t.get("rate", 0) >= CLICKY["rate"] and t.get("spike_db", 0) >= CLICKY["spike_db"]
                         and t.get("out_db", 0) >= -16.0)   # (23 Dec: heard at all: his clicky beats had them at -12; plain drums over dark keys, choir or organ read "30-35 dB" at -19 / -22)
                        or t.get("out_db", -99) >= CLICKY["loud_out_db"])


def _is_ticky(t: dict) -> bool:
    """The milder level: steady ticks (6+/s) that stick out 11 dB+ - MooNxShaDoOW heard these in drill/phonk/plugg/g-funk and
    (17 Dec) at 12-13 dB in trap + r&b, while the lo-fi (5/s) and the piano swap (8.6 dB) he liked stay below it."""
    return bool(t) and not _is_clicky(t) and t.get("rate", 0) >= 6.0 and t.get("spike_db", 0) >= 11.0 and t.get("out_db", 0) >= -20.0   # (heard: -12 to -17 dB; official trap instrumentals have theirs at -11 to -20)


_GENERIC_WORDS = {"bass", "synth", "lead", "drums", "drum", "sound", "kit", "the", "a"}


def _in_lineup(core: list, lineup, bass=True) -> list:
    """Only the genre's typical instruments that are really IN this beat (MooNxShaDoOW 18 Dec: a phonk beat got 5/10 for
    'vocal chops missing' - the composer never plays vocal chops, so it can't be missing). A name counts when one of its
    own words (not 'bass' / 'synth' / 'lead' ...) is in the composer's line-up; bass parts count when there's a bass
    (bass=False: it was left out on purpose, so nobody misses it)."""
    try:
        import genre_instruments as gi_
        names = {str(gi_.NAMES.get(v, v)).lower() for v in lineup if v} | {str(v).lower() for v in lineup if v}
    except Exception:
        names = {str(v).lower() for v in lineup if v}
    blob = " ".join(names).replace("_", " ")
    keep = []
    for c in core or []:
        if _is_bass_part(c):
            keep += [c] if bass else []
            continue
        words = [w for w in re.findall(r"[a-z0-9]+", c.lower()) if w not in _GENERIC_WORDS]
        if words and any(w in blob or w.rstrip("s") in blob or (len(w) >= 5 and w[:4] in blob) for w in words):
            keep.append(c)
    return keep


def _sounding(notes, t0: float, t1: float) -> bool:
    """Is a part clearly playing between t0 and t1? notes: [(start, length)] - 3+ notes, or 3+ seconds of sound."""
    ov = [min(t1, a + d) - max(t0, a) for a, d in notes if a < t1 and a + d > t0]
    return len(ov) >= 3 or sum(ov) >= 3.0


def _bare_word(t) -> str:
    """'SILENT - nothing plays for 55 seconds.' -> 'silent: nothing plays for 55 seconds'"""
    a, _, b = t.partition(" - ")
    return f"{a.lower()}: {b.rstrip('.')}"


def _plays(S, core) -> dict:
    """{instrument name: [(start, length)]} - when each of the beat's instruments really plays (from the arrangement)."""
    out = {}
    for c in core or []:
        if _is_bass_part(c):
            continue
        out[c] = sorted((float(n[0]), float(n[2])) for p, i in (getattr(S, "inst", None) or {}).items()
                        if i and _in_lineup([c], [i]) for n in (S.notes.get(p) or []))
    return out


HEARD_DB = -10.0   # next to all the music: a part this strong is plainly there, whatever the listening model makes of it


def _strengths(S, core) -> dict:
    """{instrument name: how loud it stands next to the rest of the music, dB} - measured when the beat was mixed."""
    at = getattr(S, "place", None) or {}
    out = {}
    for c in core or []:
        v = [at[p] for p, i in (getattr(S, "inst", None) or {}).items() if i and at.get(p) is not None and not _is_bass_part(c) and _in_lineup([c], [i])]
        if v:
            out[c] = max(v)
    return out


def _specialists(mp3: str, mode: str, ev: dict, core=None, ref: str = "", orig: str = "", genre: str = "",
                 backing_segs=None, plays=None, lineup=None, strong=None) -> dict:
    """The four specialists, for every mode, after the team's review. Each listens to the finished track SECTION BY
    SECTION (10 s) and reports one clear finding; the Head of Quality turns everything into ONE grade + ONE fix.
      Arranger (Mode 2): does the remix follow the song's arrangement (its quiet and loud parts).
      Instrument Specialist: the signature instruments - heard in how much of the track, and where they drop out.
      Reference Matcher: section by section, how close to the reference (Mode 1) or the original song (Mode 2) -
               the weakest sections named.
    Never fails the delivery: a specialist that can't listen stays quiet."""
    out = {"lines": [], "flags": []}
    lineup_ = [v for v in (lineup or []) if v]
    if _cr is None:
        return out
    try:
        segs = _cr.segment_embs(mp3, FFMPEG)
    except Exception:
        segs = []
    body = segs[1:-1] if len(segs) > 4 else segs   # not the intro/outro (filtered or fading by design)
    # --- Instrument Specialist
    core = [c for c in (core or []) if c in _cr.INSTRUMENTS][:4]
    full_body = body
    if backing_segs:   # a remix: the new instruments heard on their own, not under the singer (19 Dec)
        body = backing_segs[1:-1] if len(backing_segs) > 4 else list(backing_segs)
    if core and body:
        try:
            _instr_base()
        except Exception:
            pass
        heard = [(t, _cr.instrument_scores(f, top=10, z_min=0.3)) for t, f in body]
        low_by_t = {}
        if any(_is_bass_part(c) for c in core):
            try:   # the listening model can't pick a bass out of a dense mix - the low end is MEASURED instead
                low_by_t = _low_share_by_section(mp3, [t for t, _ in body])
            except Exception:
                low_by_t = {}
        try:
            ear = _genre_instr_ear(genre, [c for c in core if not _is_bass_part(c)]) if genre else {}
        except Exception:
            ear = {}
        T_ = {}
        if ear:
            try:
                T_ = dict(zip([c for c in ear], _cr.embed_text([_cr.INSTRUMENTS[c] for c in ear])))
            except Exception:
                T_ = {}
        all_heard, all_body = heard, body
        plays_bass = next((v for v in lineup_ if "bass" in v or v in ("808", "reese")), "")   # the bass by its own name: a bass guitar was reported as "808 bass" and "sub bass"
        if plays_bass:
            import genre_instruments as gi_
            first_ = next((c for c in core if _is_bass_part(c)), None)
            core = [c for c in core if not _is_bass_part(c) or c == first_]
        for c in core:
            how_ = ""
            heard, body = all_heard, all_body
            if (plays or {}).get(c) is not None and not _is_bass_part(c):   # 23 Dec: the drill piano was "missing in 18 of 19
                on_ = plays[c]                                             # sections" - it answers the lead in a few places only
                keep_ = [_sounding(on_, t, t + 10.0) for t, _ in all_body]
                heard = [h for h, k in zip(all_heard, keep_) if k]
                body = [b for b, k in zip(all_body, keep_) if k]
                if len(heard) < 6:
                    out["lines"].append(f"OK     Instrument Specialist: {c} - plays in {len(heard)} of {len(all_heard)} sections on purpose "
                                        "(not judged: too little to go by)")
                    continue
                how_ = ""
                import genre_instruments as gi_
                real_ = [str(gi_.NAMES.get(v, v)).lower() for v in lineup_ if _in_lineup([c], [v])]
                if real_ and c.lower() not in real_:                       # 23 Dec: a soft electric piano was "the piano is missing"
                    out["lines"].append(f"OK     Instrument Specialist: {real_[0]} plays here, not a {c} - not judged as one")
                    continue
                if c.lower().endswith("pad"):                              # 28 Dec: the notes are there, and a pad is a bed that lies under the rest
                    out["lines"].append(f"OK     Instrument Specialist: {c} - plays under the rest in {len(heard)} of {len(all_heard)} sections, as a pad should")
                    continue
                if (strong or {}).get(c, -99.0) >= HEARD_DB:                 # a drill piano 1 dB over the rest was "missing in 6 of 17 sections"
                    out["lines"].append(f"OK     Instrument Specialist: {c} - plays in {len(heard)} of {len(all_heard)} sections, clearly heard (measured)")
                    continue
            if _is_bass_part(c) and low_by_t:
                miss = [t for t, _ in heard if low_by_t.get(t, 0.0) < BASS_PRESENT_SHARE]
                how_ = " (measured in the low end)"
            elif c in ear and ear[c] is None:
                out["lines"].append(f"OK     Instrument Specialist: {c} - not judged: the listening model can't tell it apart in "
                                    f"{genre} songs (no false alarm)")
                continue
            elif c in ear and c in T_:
                miss = [t for t, f in body if float(np.dot(T_[c], f)) < ear[c]]
                how_ = f" (judged against the {genre} reference songs)"
                if len(miss) == len(body) and len(body) > 3:   # never once: the ear can't pick it out of this mix (18 Dec:
                    out["lines"].append(f"OK     Instrument Specialist: {c} - the ear couldn't pick it out in any section "   # the
                                        "(it IS in the beat - not counted)")          # distorted synth played, 'missing 19/19')
                    continue
            else:
                miss = [t for t, h in heard if c not in h]
                if len(miss) == len(heard):   # the uncalibrated ear never picked it out - not proof it's missing
                    out["lines"].append(f"OK     Instrument Specialist: {c} - the ear didn't pick it out in any section; "
                                        "not counted (no genre references to judge against)")
                    continue
            share = 1.0 - len(miss) / len(heard)
            ok = share >= SIG_MIN_SHARE
            if plays_bass and _is_bass_part(c):
                c = str(gi_.NAMES.get(plays_bass) or plays_bass.replace("43", "")).lower().replace("_", " ")
            where = (" - missing at " + ", ".join(_mmss(t) for t in miss[:5]) + (" ..." if len(miss) > 5 else "")) if miss else ""
            out["lines"].append(f"{'OK    ' if ok else 'MISSED'} Instrument Specialist: {c} heard in {share * 100:.0f}% of the sections{how_}{where}")
            if not ok:
                out["flags"].append(("instrument", f"the {c} is missing in {len(miss)} of {len(heard)} sections"))
    body = full_body
    if backing_segs and core:
        out["lines"].append("       (Instrument Specialist listened to the new instruments without the vocal)")
    # --- Reference Matcher
    target = ref or orig
    if target and body and os.path.exists(target):
        try:
            R = [f for _, f in _cr.segment_embs(target, FFMPEG)]
        except Exception:
            R = []
        if R:
            base = ev.get("ref_base_sim")
            base = 0.5 if base is None else float(base)
            sims = []
            for t, f in body:
                sm = max(float(np.dot(f, r)) for r in R)   # the closest moment anywhere in the reference
                sims.append((t, float(np.clip((sm - base) / max(1e-6, 1 - base), 0, 1) * 100)))
            med = float(np.median([p for _, p in sims]))
            weak = sorted([x for x in sims if x[1] < med - 15], key=lambda x: x[1])[:3]
            who = "the reference" if ref else "the original song"
            out["lines"].append(f"{'OK    ' if not weak else 'MISSED'} Reference Matcher: each 10 s section vs its closest moment in {who} - "
                                f"typical section {med:.0f}% (higher than the whole-song similarity, which compares overall sound)"
                                + ("; drifts most at " + ", ".join(f"{_mmss(t)} ({p:.0f}%)" for t, p in weak) if weak else
                                   " - no section drifts away"))
            out["ref_sections"] = [(round(t), round(p)) for t, p in sims]
            if weak:
                out["flags"].append(("reference", f"{_mmss(weak[0][0])} drifts furthest from {who} ({weak[0][1]:.0f}%)"))
    # --- Arranger (Mode 2: the remix keeps the song's arrangement)
    if orig and mode in ("swap", "restyle") and os.path.exists(orig):
        try:
            a_, b_ = _energy_curve(orig, seconds=REMIX_MAX_DUR), _energy_curve(mp3)
            n_ = min(len(a_), len(b_))
            if n_ >= 8:
                c_ = float(np.corrcoef(a_[:n_], b_[:n_])[0, 1])
                d_ = (b_[:n_] - b_[:n_].mean()) - (a_[:n_] - a_[:n_].mean())
                i_ = int(np.argmax(np.abs(d_)))
                ok = c_ >= 0.6
                out["lines"].append(f"{'OK    ' if ok else 'MISSED'} Arranger: the remix follows the song's quiet and loud parts "
                                    f"(match {c_:.2f}; 0.6+ = same arrangement)"
                                    + ("" if ok else f"; biggest change at {_mmss(i_ * 2.0)} ({d_[i_]:+.0f} dB vs the song)"))
                if not ok:
                    out["flags"].append(("arrangement", f"the remix doesn't follow the song's arrangement (match {c_:.2f})"))
        except Exception:
            pass
    # --- Head of Quality: ONE grade, ONE fix
    sc = float(ev.get("score10") or 5)
    team = _team_avg(ev)
    grade = 0.5 * sc + 0.5 * team
    why = []
    sm_ = _STAGE.get("song_match") if mode == "beat" else None
    if sm_:   # 22 Dec (MooNxShaDoOW: "a song like should be judged by how similar to the real deal it is"): half the grade
        grade = 0.5 * float(sm_["score"]) + 0.25 * sc + 0.25 * team
        ok_ = sm_["score"] >= 5.0
        out["lines"].append(f"{'OK    ' if ok_ else 'MISSED'} Head of Quality - sounds like the linked song: {sm_['score']:g}/10 "
                            f"(closeness {sm_['sim']:.2f}" + (f", a typical {sm_['genre']} song {sm_['base']:.2f}" if sm_.get("base") is not None else "")
                            + ") - half of the grade")
        if not ok_:
            why.append(("song", f"doesn't sound like the linked song yet ({sm_['score']:g}/10 - less like it than a typical "
                                 f"{sm_['genre']} song)"))
    aes_b = None
    aes_no = ""
    if _aes_ready():   # the second ear (Meta Audiobox Aesthetics) - an independent quality rating
        bp_ = _STAGE.get("aes_beat_path")
        aes_no = "" if bp_ and bp_[0] == mp3 else _aes_wait()
        if aes_no:
            out["lines"].append(f"OK     Head of Quality's second ear: not asked this time - {aes_no}"
                                + ("" if _aes_votes() else "; it only reports, the grade is the same without it"))
    if _aes_ready() and not aes_no:
        try:
            bp_ = _STAGE.get("aes_beat_path")
            aes_b = (_STAGE["aes_beat"] if bp_ and bp_[0] == mp3 and os.path.exists(mp3) and bp_[1] == os.path.getmtime(mp3)
                     else _aes_score([mp3], 75)[mp3]["avg"])
            at_ = _STAGE.get("aes_take") if mode == "beat" else None
            ok_ = aes_b.get("PQ", 0) >= (at_.get("PQ", 0) - 0.3 if at_ else 6.5)
            out["lines"].append(f"{'OK    ' if ok_ else 'MISSED'} Head of Quality's second ear (Meta Audiobox, 1-10): production quality "
                                + (f"take {at_['PQ']:.1f} -> beat {aes_b['PQ']:.1f}" if at_ else f"{aes_b['PQ']:.1f}")
                                + f", enjoyment {aes_b.get('CE', 0):.1f}, usefulness {aes_b.get('CU', 0):.1f}"
                                + ("" if _aes_votes() else " (reporting only - not voting)"))
            out["aes"] = {"beat": aes_b, "take": at_}
            if mode == "beat":
                _STAGE["aes_beat"] = aes_b
            if _aes_votes():
                grade += float(np.clip((aes_b.get("PQ", AES_PQ_REF) - AES_PQ_REF) / 2.0, -0.5, 0.5))
                if at_ and aes_b.get("PQ", 0) < at_.get("PQ", 0) - 0.5:
                    why.append(("quality", f"the master lowered production quality (take {at_['PQ']:.1f} -> beat {aes_b['PQ']:.1f})"))
        except Exception as e:
            if isinstance(e, subprocess.TimeoutExpired):
                out["lines"].append("OK     Head of Quality's second ear: gave up after 75 s (the PC is busy) - it rests for half an hour")
            else:
                _warn(f"second ear skipped ({str(e)[-60:]})")
    tb, bb = _STAGE.get("take_body_cl"), _STAGE.get("beat_body_cl")
    cc = _STAGE.get("control_body_cl")
    biased = cc is not None and bb is not None and cc <= bb + 0.05   # the control (only louder) scored as low: loudness bias
    if mode == "beat" and tb is not None and bb is not None and bb < tb - 0.12 and not biased and not _master_cleared():
        grade -= 1.0
        why.append(("clarity", f"the mix lost clarity (take {tb:.2f} -> beat {bb:.2f}) - the biggest audible problem"))
    tk_ = ev.get("ticks") or {}
    uc_ = ((_cr._STATE.get("user_choices") or {}) if mode == "beat" else {}) if _cr is not None else {}
    if tk_ and "clicky" in uc_:   # he turned the hats up / the vinyl or drive on: his choice, not a fault (19 Dec)
        out["lines"].append(f"OK     Head of Quality's ear for clicks: {tk_.get('rate')} ticks/s, {tk_.get('spike_db')} dB - "
                            f"your Mixer choice ({uc_['clicky']}), not counted")
        tk_ = {}
    if _is_clicky(tk_):   # the sound MooNxShaDoOW hates most: it outranks every other fix
        grade -= 1.5
        why.insert(0, ("clicks", f"sharp clicky ticks ({tk_.get('rate')}/s, sticking out {tk_.get('spike_db')} dB) - soften or thin out the hats / crackle / rims"))
        out["lines"].append(f"MISSED Head of Quality's ear for clicks: {tk_.get('rate')} sharp ticks per second, "
                            f"{tk_.get('spike_db')} dB above the rest of the high end (limit {CLICKY['rate']}/s and {CLICKY['spike_db']} dB)")
    elif _is_ticky(tk_):
        grade -= 0.5
        why.append(("ticks", f"ticky hats ({tk_.get('rate')}/s, {tk_.get('spike_db')} dB) - softer or fewer would be easier on the ear"))
        out["lines"].append(f"MISSED Head of Quality's ear for clicks: ticky - {tk_.get('rate')} ticks/s, {tk_.get('spike_db')} dB "
                            "(milder than clicky, still noticeable)")
    elif tk_:
        out["lines"].append(f"OK     Head of Quality's ear for clicks: {tk_.get('rate')} ticks/s, {tk_.get('spike_db')} dB - not clicky")
    for tag_, txt_ in out["flags"]:
        grade -= 0.5
        why.append((tag_, txt_))
    # 23 Dec: the grade had drifted away from his ears. In the 31 tracks he rated he never gave more than 8.5 and our 8 was his 7.5; since then
    # half of all beats read 10/10 on the critic's side. So: what is still wrong costs something, and the top is hard to reach.
    cost_ = min(1.0, 0.5 * sum(1 for p_ in (ev.get("problems") or []) if p_[0] not in ("clarity", "clicky", "drums")))
    if cost_:
        grade -= cost_
    if grade > 7.5:
        grade = 7.5 + 0.6 * (grade - 7.5)
    if ev.get("verdict") == "BAD":
        grade = min(grade, 5.0)
    bare_ = [p_ for p_ in ev.get("problems") or [] if p_[0] in ("silent", "nearly_empty", "bare")]
    if bare_:                                                                 # it outranks every detail
        grade = min(grade, 6.0 if bare_[0][0] == "bare" else 3.5)
        why.insert(0, (bare_[0][0], _bare_word(bare_[0][1])))
    grade = float(np.clip(round(grade * 2) / 2, 1, 10))
    probs = ev.get("problems") or []
    if mode == "beat" and _master_cleared():   # the 'clarity' complaint is the listening model's loudness bias
        probs = [p_ for p_ in probs if p_[0] != "clarity"] or probs[:0]
    def _short(p_):   # 'CLARITY - it sounds low quality / artifact-y (typical AI ...) (score ...)' -> 'clarity: it sounds low quality / artifact-y'
        head_, _, rest_ = p_.partition(" - ")
        rest_ = re.split(r" \(|; |\. ", rest_.strip())[0].strip().rstrip(".")
        return f"{head_.strip().lower()}: {rest_}" if rest_ else head_.strip().rstrip(".").lower()
    fix = why[0][1] if why else (_short(probs[0][1]) if probs else "")
    out["grade"], out["fix"] = grade, fix
    out["lines"].append(f"Head of Quality: {grade:g}/10" + (f" - biggest fix: {fix}" if fix else " - nothing important left to fix"))
    ev["specialists"] = out
    return out


def _team_avg(ev: dict) -> float:
    p_ = ev.get("panel") or []
    return float(np.mean([x[1] for x in p_])) if p_ else float(ev.get("score10") or 5)


def _dj_touches(bass_w: str, melody_w: str, secs: list, bar: float, h1: float) -> list:
    """What a DJ/producer adds between sections: a noise riser that builds into each hook, a sub 'impact' on the
    hook's first beat, the intro opening up from a filtered sound, and the outro closing down. Numpy only."""
    done = []
    y, sr = sf.read(melody_w, dtype="float32", always_2d=True)
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    n = len(y)
    rms_m = float(np.sqrt(np.mean(y ** 2))) + 1e-9
    def lp(x, k):   # 3x box filter = soft low-pass, delay compensated
        for _ in range(3):
            c = np.cumsum(np.pad(x, ((k, 0), (0, 0))), axis=0)
            x = (c[k:] - c[:-k]) / k
        return np.roll(x, -int(1.5 * (k - 1)), axis=0)
    rng = np.random.default_rng(7)
    # 1) riser - ONLY for genres whose drops are built on one (dance): elsewhere the ear hears the noise as smear
    #    (khaleeji 12/15: the 2 bars before Hook 1 measured clarity 0.18). Other genres get the drum drop-out before the hook.
    riser_ok = _mix_profile().get("build") == "riser" and not _ADAPT.get("clean_fx")
    for a, _b in (secs if riser_ok else []):   # 2 bars of noise, darker -> brighter, quiet -> louder
        L = int(2 * bar * sr)
        s0 = int(a * sr) - L
        if s0 < 0 or s0 + L > n:
            continue
        noise = rng.standard_normal((L, 2)).astype(np.float32)
        dark = lp(noise.copy(), 40)
        dark *= np.sqrt(np.mean(noise ** 2)) / (np.sqrt(np.mean(dark ** 2)) + 1e-9)
        ramp = np.linspace(0, 1, L, dtype=np.float32)[:, None]
        r = (dark * (1 - ramp) + noise * ramp) * ramp ** 2.5
        r *= 0.15 * rms_m / (np.sqrt(np.mean(r ** 2)) + 1e-9)   # felt more than heard
        f = int(0.01 * sr)
        r[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
        y[s0:s0 + L] += r
        done.append("riser")
    pick_ = _ADAPT.get("fx_pick")                                             # variety 16: this beat's own few touches (None = all, as before)
    T = int(min(4 * bar, max(0.0, h1 - bar)) * sr)   # 3) intro opens up
    if T > 2 * sr and (pick_ is None or "intro" in pick_):
        d = lp(y[:T].copy(), 60)
        w = (np.linspace(1, 0, T, dtype=np.float32) ** 1.5)[:, None]
        y[:T] = d * w + y[:T] * (1 - w)
        done.append("intro filter")
    T2 = int(4 * bar * sr)   # 4) outro closes down
    if n > 3 * T2 and (pick_ is None or "outro" in pick_):
        d = lp(y[-T2:].copy(), 60)
        w = np.linspace(0, 1, T2, dtype=np.float32)[:, None]
        y[-T2:] = y[-T2:] * (1 - w) + d * w
        done.append("outro filter")
    sf.write(melody_w, y, sr, subtype="FLOAT")
    yb, srb = sf.read(bass_w, dtype="float32", always_2d=True)   # 2) impact on each hook's first beat (sub)
    if yb.shape[1] == 1:
        yb = np.repeat(yb, 2, axis=1)
    rms_b = float(np.sqrt(np.mean(yb ** 2))) + 1e-9
    L = int(0.7 * srb)
    t = np.arange(L) / srb
    sb_ = _ADAPT.get("sub_hit") or {"from": 80, "fall": 2.2, "hz": 35, "len": 5.5}   # (variety 32: never the same hit twice)
    hit = (np.sin(2 * np.pi * np.cumsum(sb_["from"] * np.exp(-t * sb_["fall"]) + sb_["hz"]) / srb) * np.exp(-t * sb_["len"])).astype(np.float32)
    hit[-600:] *= np.linspace(1, 0, 600, dtype=np.float32)
    hit *= 1.2 * rms_b / (np.sqrt(np.mean(hit[: int(0.2 * srb)] ** 2)) + 1e-9)
    if pick_ is not None:
        hit = hit * 0.5
    for a, _b in secs if pick_ is None or "impact" in pick_ else []:
        s0 = int(a * srb)
        if s0 + L <= len(yb):
            yb[s0:s0 + L] += hit[:, None]
            done.append("impact")
    sf.write(bass_w, yb, srb, subtype="FLOAT")
    return sorted(set(done))
