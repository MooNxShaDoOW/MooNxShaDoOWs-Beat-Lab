"""MooNxShaDoOW's Beat Lab - studio part 05: the team's listening: sections, repairs, revisions, the specialists and the DJ.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
def _role_flags(d: dict, med: dict, bar_cl: float, core: list) -> list:
    """What each role hears wrong in one section: [(role, problem, prompt fix)]."""
    out = []
    if d.get("glitches", 0) >= 2 or d.get("drops", 0) >= 1 or d.get("chokes", 0) >= 1:
        what_ = ", ".join(x for x in (f"{d['drops']} dropout(s)" if d.get("drops") else "",
                                      f"{d['jumps']} sudden timbre jump(s)" if d.get("jumps") else "",
                                      f"{d['chokes']} choked note(s)" if d.get("chokes") else "") if x)
        out.append(("Engineer", f"glitchy ({what_})", "stable clean instruments, smooth continuous sound, no glitches, "
                                                       "sustained notes ring out naturally"))
    if d["clarity"] < bar_cl and d["clarity"] < med["clarity"] - 0.10:
        out.append(("Engineer", f"smeared (clarity {d['clarity']:.2f} vs {med['clarity']:.2f} elsewhere)",
                    "clean clear mix, crisp separated instruments"))
    if d["drums"] < med["drums"] - 0.12:
        drum_ = next((c["how"] for c in core if any(w in c["name"] for w in ("drum", "hi-hat", "break", "floor", "kick", "claps", "dembow", "amen"))), "")
        out.append(("Rapper", f"drums go soft (punch {d['drums']:.2f} vs {med['drums']:.2f})",
                    "punchy tight hard-hitting drums" + (f", {drum_}" if drum_ else "")))
    if core and d.get("palette") is not None:
        miss = [c for c in core if c["sig"] and c.get("hearable", True) and c["name"] not in d["heard"] and c["name"] in med.get("usual", [])]
        if miss:
            out.append(("Producer", "lost the " + ", ".join(c["name"] for c in miss[:2]) + " here",
                        ", ".join(c["how"] for c in miss[:2])))
    if d.get("off"):
        out.append(("Producer", "off-genre sound crept in: " + ", ".join(d["off"][:2]),
                    ", ".join(c["how"] for c in core[:2]) if core else "stay in the genre"))
    return out


def _add_glitches(path: str, secs_: list, span=None) -> None:
    try:
        gm = {int(round(g["t"])): g for g in _glitch_map(path, span=span)}
    except Exception as e:
        _warn(f"glitch check skipped ({str(e)[-60:]})")
        gm = {}
    for d in secs_:
        g = gm.get(int(round(d["t"]))) or {}
        d["glitches"], d["drops"], d["jumps"], d["chokes"] = (g.get("glitches", 0), g.get("drops", 0), g.get("jumps", 0),
                                                              g.get("chokes", 0))


def _listen_sections(path: str, core: list, avoid: list) -> tuple:
    """One detailed listen -> (sections, medians). 'usual' = instruments heard in most sections (the beat's own palette).
    Each section also gets its glitch count (dropouts + sudden timbre jumps)."""
    secs_ = _cr.segment_listen(path, FFMPEG, instruments=[c["name"] for c in core], avoid=avoid)
    if not secs_:
        return [], {}
    _add_glitches(path, secs_)
    med = {k: float(np.median([d[k] for d in secs_])) for k in ("clarity", "drums", "mix")}
    cnt = {}
    for d in secs_:
        for n in d["heard"]:
            cnt[n] = cnt.get(n, 0) + 1
    med["usual"] = [n for n, c in cnt.items() if c >= 0.4 * len(secs_)]
    return secs_, med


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


def _clarity_loss_map() -> list:
    """Where the mix lost clarity: [(time, take clarity, beat clarity)] for the sections that dropped most (>= 0.15)."""
    a, b = _STAGE.get("_cl_secs_take") or {}, _STAGE.get("_cl_secs_beat") or {}
    drops = sorted(((t, a[t], b[t]) for t in a if t in b and a[t] - b[t] >= 0.15), key=lambda x: x[2] - x[1])
    return drops[:5]


def _body_clarity(path: str, bpm: float, h1: float, keep_as: str = ""):
    """Median clarity of the beat's body - without the DJ's intentionally filtered intro (up to Hook 1's lead-in, max
    4 bars) and the filtered/fading outro (last 4 bars + 8 s). Comparable between the raw take and the finished beat.
    keep_as='take'/'beat' also keeps the section-by-section clarity (to find WHERE a mix lost it)."""
    secs_ = _cr.segment_listen(path, FFMPEG) if _cr is not None else []
    if not secs_:
        return None
    if keep_as:
        _STAGE[f"_cl_secs_{keep_as}"] = {round(d["t"]): float(d["clarity"]) for d in secs_}
    bar = 240.0 / float(bpm or 120)
    end = max(d["t"] for d in secs_) + 10.0
    a, b = min(4 * bar, max(0.0, float(h1 or 0) - bar)), end - max(4 * bar, 8.0)
    body = [d["clarity"] for d in secs_ if d["t"] >= a and d["t"] + 10.0 <= b] or [d["clarity"] for d in secs_]
    return float(np.median(body))


def _sec_score(d: dict) -> float:
    return (d["clarity"] + 0.5 * d["drums"] + 0.4 * d["mix"] + 0.6 * (d["palette"] or 0.0) - 0.3 * len(d.get("off") or [])
            - 0.25 * d.get("glitches", 0))


def _repaint_worst(wav_raw: str, prompt: str, bpm: float, dur: float) -> None:
    """The team's detailed listen, BEFORE mixing: every 10 s is judged by each role (Engineer: clarity, Rapper: drums,
    Producer: the genre's instruments / nothing off-genre). The worst sections (up to 2) are re-rendered with a fix
    aimed at what was heard (ACE-Step repaint) and kept only if a fresh listen proves that section got better."""
    dur = float(sf.info(wav_raw).duration)   # the take's real length
    _instr_base()
    core = _STAGE.get("instr_core") or []
    avoid = [] if _RESEARCH.get("instr") else _genre_avoid(_CUR_GENRE["name"])
    secs_, med = _listen_sections(wav_raw, core, avoid)
    secs_ = [d for d in secs_ if 4.0 <= d["t"] <= dur - 22.0]   # not the intro / the fade-out
    if len(secs_) < 4:
        return
    bar_cl = _cr.clarity_bar(_REF_FOR_BAR.get("path"), FFMPEG)
    flagged = [(d, _role_flags(d, med, bar_cl, core)) for d in secs_]
    flagged = [x for x in flagged if x[1]]
    _STAGE["listen"] = {"n": len(secs_), "flagged": [(_tc.mmss(d["t"]), [f"{r}: {p_}" for r, p_, _ in fl]) for d, fl in flagged]}
    if not flagged:
        _STAGE.setdefault("repaint", []).append(f"Team (listened): all {len(secs_)} sections pass every role's check - nothing to fix")
        try:   # a clean section can still drift from the reference
            _ref_repair(wav_raw, bpm, dur, [], core, avoid)
        except _Cancelled:
            raise
        except Exception as e:
            _warn(f"reference repair skipped ({str(e)[-60:]})")
        return
    bar = 240.0 / float(bpm or 120)
    done = []
    for d, fl in sorted(flagged, key=lambda x: _sec_score(x[0]))[:5]:
        if len(done) >= 3 or any(abs(d["t"] - t_) < 20 for t_ in done):
            continue
        a = max(0.0, np.floor(d["t"] / bar) * bar)
        b = min(dur - 8.0, a + np.ceil(10.0 / bar) * bar)
        if b - a < 6.0:
            continue
        fix = ", ".join(dict.fromkeys(f for _, _, f in fl))
        who = " + ".join(dict.fromkeys(r for r, _, _ in fl))
        what = "; ".join(p_ for _, p_, _ in fl)
        out = wav_raw[:-4] + "_repaint.wav"
        try:
            _repaint_window(out, random.randint(1, 2147483647), f"{prompt}, {fix}", dur, wav_raw, a, b, bar)
            new_, _m = _listen_sections_span(out, core, avoid, (a, b))
            old_ = [x for x in secs_ if x["t"] < b and x["t"] + 10 > a]
            o_sc, n_sc = float(np.mean([_sec_score(x) for x in old_])), float(np.mean([_sec_score(x) for x in new_])) if new_ else -9
            o_cl, n_cl = float(np.mean([x["clarity"] for x in old_])), float(np.mean([x["clarity"] for x in new_])) if new_ else 0
            o_gl, n_gl = sum(x.get("glitches", 0) for x in old_), sum(x.get("glitches", 0) for x in new_)
            if new_ and n_sc >= o_sc + 0.05 and n_cl >= o_cl - 0.01 and n_gl <= o_gl:   # clarity never pays; no new glitches
                os.replace(out, wav_raw)
                done.append(d["t"])
                _STAGE.setdefault("repaint", []).append(
                    f"{who} (did): {_tc.mmss(a)}-{_tc.mmss(b)} {what} -> re-rendered those bars asking for '{fix}' -> "
                    f"section score {o_sc:.2f} -> {n_sc:.2f}, kept")
                _FIXES_PRE.append(f"fixed {_tc.mmss(a)}-{_tc.mmss(b)} ({what})")
            else:
                _STAGE.setdefault("repaint", []).append(
                    f"{who} (tried): {_tc.mmss(a)}-{_tc.mmss(b)} {what} -> re-render scored {n_sc:.2f} vs {o_sc:.2f}, not better - kept the original bars")
        except _Cancelled:
            raise
        except Exception as e:
            _warn(f"section fix skipped ({str(e)[-60:]})")
        finally:
            if os.path.exists(out):
                try:
                    os.remove(out)
                except OSError:
                    pass
    try:   # what re-rendering couldn't fix: patch from a clean twin phrase (beats repeat)
        _patch_from_twins(wav_raw, bpm, dur, flagged, done, core, avoid)
    except _Cancelled:
        raise
    except Exception as e:
        _warn(f"twin patching skipped ({str(e)[-60:]})")
    try:   # REFERENCE MATCHER: a section that drifts from the song gets the twin phrase that sounds most like it
        _ref_repair(wav_raw, bpm, dur, done, core, avoid)
    except _Cancelled:
        raise
    except Exception as e:
        _warn(f"reference repair skipped ({str(e)[-60:]})")


def _profile48(y, sr):
    """Musical fingerprint of a stretch: average log energy in 48 bands (harmony + instrumentation)."""
    n = 2048
    if len(y) < n: return None
    w = np.hanning(n); idx = np.arange(0, len(y) - n, 1024)
    S = np.abs(np.fft.rfft(np.stack([y[i:i + n] * w for i in idx], 1), axis=0))
    f = np.fft.rfftfreq(n, 1 / sr); e = np.geomspace(60, 9000, 49)
    B = np.array([(S[(f >= a) & (f < b)] ** 2).sum() for a, b in zip(e[:-1], e[1:])])
    v = np.log(B + 1e-9); v -= v.mean()
    return v / (np.linalg.norm(v) + 1e-9)
def _twin(y, sr, a, b, bar, end, bad_spans, min_sim=0.9):
    """The cleanest bar-aligned copy of [a, b): 4/8/16 bars away, nearly the same music, not itself flagged."""
    tgt = _profile48(y[int(a * sr):int(b * sr)], sr)
    best = None
    for k in (8, -8, 4, -4, 16, -16):
        s0 = a + k * bar
        if s0 < 4 or s0 + (b - a) > end - 10: continue
        if any(s0 < q1 and s0 + (b - a) > q0 for q0, q1 in bad_spans): continue
        cand = _profile48(y[int(s0 * sr):int((s0 + b - a) * sr)], sr)
        if cand is None or tgt is None: continue
        sim = float(tgt @ cand)
        if sim >= min_sim and (best is None or sim > best[1]): best = (s0, sim)
    return best
REPAINT_CONTEXT_SEC = 30.0   # the music the engine hears on each side of a re-rendered section


def _repaint_window(out_wav: str, seed: int, prompt: str, dur: float, src_wav: str, a: float, b: float, bar: float) -> None:
    """Re-render [a, b) FAST: the engine gets only the section plus ~30 s of the take on each side (bar-aligned),
    not the whole 3:30 - about a third of the time, same model, steps and settings. The new bars are spliced back
    into the full take with 50 ms equal-power crossfades; everything else stays the original audio, sample for sample.
    Any problem -> the old full-length re-render."""
    k = max(1, int(np.ceil(REPAINT_CONTEXT_SEC / bar)))
    c0, c1 = max(0.0, a - k * bar), min(float(dur), b + k * bar)
    if c1 - c0 >= float(dur) - 20.0:
        return _ace15_generate(out_wav, seed, "repaint", prompt, dur, repaint_src=src_wav, repaint_span=(a, b))
    crop, rend = out_wav[:-4] + "_win.wav", out_wav[:-4] + "_winout.wav"
    try:
        y, sr = _read_wav44(src_wav)
        C0, C1 = int(round(c0 * sr)), min(len(y), int(round(c1 * sr)))
        _write_wav44(crop, y[C0:C1], sr)
        _ace15_generate(rend, seed, "repaint", prompt, (C1 - C0) / sr, repaint_src=crop, repaint_span=(a - c0, b - c0))
        r, _ = _read_wav44(rend)
        A, Bn, X = int(round(max(c0, a - 0.5) * sr)), int(round(min(c1, b + 0.5) * sr)), int(0.05 * sr)
        if len(r) < Bn - C0 or Bn - A <= 2 * X:
            raise RuntimeError("the engine returned a shorter window")
        seg = r[A - C0:Bn - C0]
        out = y.copy()
        out[A:Bn] = seg
        t = np.linspace(0, np.pi / 2, X)[:, None]
        out[A:A + X] = y[A:A + X] * np.cos(t) + seg[:X] * np.sin(t)
        out[Bn - X:Bn] = seg[-X:] * np.cos(t) + y[Bn - X:Bn] * np.sin(t)
        _write_wav44(out_wav, out, sr)
        _STAGE.setdefault("repaint_window", []).append(f"{_tc.mmss(c0)}-{_tc.mmss(c1)}")
    except _Cancelled:
        raise
    except Exception as e:
        _warn(f"fast section re-render fell back to the full take ({str(e)[-60:]})")
        _ace15_generate(out_wav, seed, "repaint", prompt, dur, repaint_src=src_wav, repaint_span=(a, b))
    finally:
        for f in (crop, rend):
            try:
                os.remove(f)
            except OSError:
                pass


def _read_wav44(path, ffmpeg=None):
    info = subprocess.run([ffmpeg or FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", "44100", "-"], check=True, capture_output=True)
    return np.frombuffer(info.stdout, dtype=np.float32).reshape(-1, 2).copy(), 44100

def _write_wav44(path, y, sr, ffmpeg=None):
    subprocess.run([ffmpeg or FFMPEG, "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-", "-c:a", "pcm_f32le", path],
                   input=np.ascontiguousarray(y, dtype=np.float32).tobytes(), check=True, capture_output=True)

def _splice_twin(src_wav, out_wav, a, b, s0, ffmpeg=None, xf=0.03):
    """Replace [a, b) with [s0, s0 + b - a) of the same take: exact length, 30 ms equal-power crossfades at both edges."""
    y, sr = _read_wav44(src_wav, ffmpeg)
    A, Bn, S0, X = int(a * sr), int(b * sr), int(s0 * sr), int(xf * sr)
    out = y.copy()
    seg = y[S0:S0 + (Bn - A)]
    out[A:Bn] = seg
    t = np.linspace(0, np.pi / 2, X)[:, None]
    fi, fo = np.sin(t), np.cos(t)
    out[A:A + X] = y[A:A + X] * fo + seg[:X] * fi                  # into the patch
    out[Bn - X:Bn] = seg[-X:] * fo + y[Bn - X:Bn] * fi              # back to the take
    _write_wav44(out_wav, out, sr, ffmpeg)


def _patch_from_twins(wav_raw: str, bpm: float, dur: float, flagged: list, done: list, core: list, avoid: list) -> None:
    """The producer's second tool when re-rendering didn't help: beats repeat, so copy the SAME phrase from 4/8/16 bars
    away (>= 90% the same music, itself clean) over a glitchy section or one where a signature instrument dropped out.
    Kept only if a re-listen proves fewer glitches, no clarity loss and no new glitches anywhere."""
    y22, sr22 = _pcm(wav_raw, 22050)
    bar = 240.0 / float(bpm or 120)
    bad_spans = [(d["t"], d["t"] + 10.0) for d, _ in flagged]
    n_ok = 0
    for d, fl in flagged:
        if n_ok >= 3 or any(abs(d["t"] - t_) < 10 for t_ in done):
            continue
        if not any(r in ("Engineer", "Producer") and ("glitchy" in p_ or "lost the" in p_) for r, p_, _ in fl):
            continue
        a = max(0.0, np.floor(d["t"] / bar) * bar)
        b = min(dur - 8.0, a + np.ceil(10.0 / bar) * bar)
        tw = _twin(y22, sr22, a, b, bar, dur, bad_spans)
        if not tw:
            continue
        out = wav_raw[:-4] + "_patch.wav"
        try:
            _splice_twin(wav_raw, out, a, b, tw[0])
            old_, _ = _listen_sections_span(wav_raw, core, avoid, (a, b))
            new_, _ = _listen_sections_span(out, core, avoid, (a, b))
            g_old, g_new = sum(x.get("glitches", 0) for x in old_), sum(x.get("glitches", 0) for x in new_)
            c_old = float(np.mean([x["clarity"] for x in old_])) if old_ else 0.0
            c_new = float(np.mean([x["clarity"] for x in new_])) if new_ else 0.0
            p_old = float(np.mean([x.get("palette") or 0 for x in old_])) if old_ else 0.0
            p_new = float(np.mean([x.get("palette") or 0 for x in new_])) if new_ else 0.0
            whole_old = sum(g["glitches"] for g in _glitch_map(wav_raw))
            whole_new = sum(g["glitches"] for g in _glitch_map(out))
            better = (g_new < g_old or p_new > p_old + 0.15) and c_new >= c_old - 0.01 and whole_new <= whole_old
            what = "; ".join(p_ for _, p_, _ in fl)
            k_ = int(round((tw[0] - a) / bar))
            if better:
                os.replace(out, wav_raw)
                n_ok += 1
                done.append(d["t"])
                _STAGE.setdefault("repaint", []).append(
                    f"Engineer (did): {_mmss(a)}-{_mmss(b)} {what} -> patched with the same phrase from {_mmss(tw[0])} "
                    f"({abs(k_)} bars {'later' if k_ > 0 else 'earlier'}, {tw[1] * 100:.0f}% the same music): glitches {g_old} -> {g_new}, "
                    f"clarity {c_old:.2f} -> {c_new:.2f}, kept")
                _FIXES_PRE.append(f"patched {_mmss(a)}-{_mmss(b)} from a clean twin phrase")
                y22, sr22 = _pcm(wav_raw, 22050)
            else:
                _STAGE.setdefault("repaint", []).append(
                    f"Engineer (tried): {_mmss(a)}-{_mmss(b)} patch from {_mmss(tw[0])} - not better (glitches {g_old} -> {g_new}, "
                    f"clarity {c_old:.2f} -> {c_new:.2f}) - kept the original bars")
        except _Cancelled:
            raise
        except Exception as e:
            _warn(f"twin patch skipped ({str(e)[-60:]})")
        finally:
            if os.path.exists(out):
                try:
                    os.remove(out)
                except OSError:
                    pass


REF_DRIFT = 0.04      # a section this far (closeness) under the take's typical section has drifted from the reference
REF_GAIN_MIN = 0.02   # a reference patch must bring the section at least this much closer
REF_CLEAN_KEEP = 0.90 # ...and may cost up to 0.05 clarity only if the section stays this clean (release-clean)


def _ref_repair(wav_raw: str, bpm: float, dur: float, done: list, core: list, avoid: list) -> None:
    """REFERENCE MATCHER (Mode 1 with a reference): find the take's sections that drift furthest from the reference
    and replace each with the bar-aligned phrase 4/8/16 bars away that is the same music (>= 85%) but sounds MORE like
    the reference. Kept only if a re-listen proves it is closer, no less clear and adds no glitches anywhere."""
    ref = _REF_FOR_BAR.get("path")
    if _cr is None or not ref or not os.path.exists(str(ref)):
        return
    R = [f for _, f in _cr.segment_embs(ref, FFMPEG)]
    T = _cr.segment_embs(wav_raw, FFMPEG)
    if len(R) < 3 or len(T) < 6:
        return
    def close(e):
        return max(float(np.dot(e, r)) for r in R) if e is not None else -1.0
    cl = [(t, close(f)) for t, f in T[1:-2]]   # not the intro / outro
    med = float(np.median([c for _, c in cl]))
    drift = sorted([x for x in cl if x[1] < med - REF_DRIFT and not any(abs(x[0] - d_) < 10 for d_ in done)],
                   key=lambda x: x[1])[:2]
    if not drift:
        _STAGE.setdefault("repaint", []).append("Reference Matcher (checked): no section of the take drifts from the reference")
        return
    bar = 240.0 / float(bpm or 120)
    y22, sr22 = _pcm(wav_raw, 22050)
    for t, _c in drift:
        a = max(0.0, np.floor(t / bar) * bar)
        b = min(dur - 8.0, a + np.ceil(10.0 / bar) * bar)
        if b - a < 6.0:
            continue
        c_old = close(_cr.embed_span(wav_raw, a, b, FFMPEG))
        tgt = _profile48(y22[int(a * sr22):int(b * sr22)], sr22)
        best = None
        for k in (8, -8, 4, -4, 16, -16):
            s0 = a + k * bar
            if s0 < 4 or s0 + (b - a) > dur - 10 or tgt is None:
                continue
            cand = _profile48(y22[int(s0 * sr22):int((s0 + b - a) * sr22)], sr22)
            if cand is None or float(tgt @ cand) < 0.85:
                continue
            c_k = close(_cr.embed_span(wav_raw, s0, s0 + (b - a), FFMPEG))
            if c_k >= c_old + REF_GAIN_MIN and (best is None or c_k > best[1]):
                best = (s0, c_k, float(tgt @ cand))
        if not best:
            _STAGE.setdefault("repaint", []).append(
                f"Reference Matcher (tried): {_mmss(a)}-{_mmss(b)} drifts from the reference - no matching phrase in the beat "
                f"sounds closer, kept the original bars")
            continue
        out = wav_raw[:-4] + "_refpatch.wav"
        try:
            _splice_twin(wav_raw, out, a, b, best[0])
            c_new = close(_cr.embed_span(out, a, b, FFMPEG))
            old_, _ = _listen_sections_span(wav_raw, core, avoid, (a, b))
            new_, _ = _listen_sections_span(out, core, avoid, (a, b))
            cl_o = float(np.mean([x["clarity"] for x in old_])) if old_ else 0.0
            cl_n = float(np.mean([x["clarity"] for x in new_])) if new_ else 0.0
            g_o = sum(g["glitches"] for g in _glitch_map(wav_raw))
            g_n = sum(g["glitches"] for g in _glitch_map(out))
            k_ = int(round((best[0] - a) / bar))
            clear_ok = cl_n >= cl_o - 0.01 or (cl_n >= REF_CLEAN_KEEP and cl_n >= cl_o - 0.05)   # still release-clean
            if c_new >= c_old + REF_GAIN_MIN and clear_ok and g_n <= g_o:
                os.replace(out, wav_raw)
                done.append(a)
                y22, sr22 = _pcm(wav_raw, 22050)
                _STAGE.setdefault("repaint", []).append(
                    f"Reference Matcher (did): {_mmss(a)}-{_mmss(b)} drifted from the reference -> patched with the phrase from "
                    f"{_mmss(best[0])} ({abs(k_)} bars {'later' if k_ > 0 else 'earlier'}, {best[2] * 100:.0f}% the same music): "
                    f"closeness {c_old:.2f} -> {c_new:.2f}, clarity {cl_o:.2f} -> {cl_n:.2f}, kept")
                _FIXES_PRE.append(f"brought {_mmss(a)}-{_mmss(b)} closer to the reference")
            else:
                _STAGE.setdefault("repaint", []).append(
                    f"Reference Matcher (tried): {_mmss(a)}-{_mmss(b)} patch from {_mmss(best[0])} - not better (closeness "
                    f"{c_old:.2f} -> {c_new:.2f}, clarity {cl_o:.2f} -> {cl_n:.2f}, glitches {g_o} -> {g_n}) - kept the original bars")
        finally:
            if os.path.exists(out):
                try:
                    os.remove(out)
                except OSError:
                    pass


def _listen_sections_span(path: str, core: list, avoid: list, span: tuple) -> tuple:
    secs_ = _cr.segment_listen(path, FFMPEG, span=span, instruments=[c["name"] for c in core], avoid=avoid)
    _add_glitches(path, secs_, span)
    return secs_, {}


AUD_NEAR_CLARITY = 0.10       # no clean take: only takes within this of the clearest compete on score
REV_MAX_CLARITY_LOSS = 0.05   # a re-master may cost at most this much clarity, whatever the team score says
_CLEAN_MASTER_IGNORES = {"low_db", "high_db", "desmear", "punch_layer", "pocket", "verse_mel", "verse_lp", "stemless",
                         "release_eq", "clean_fx"}   # what a clean (no-split) master never changes


def _team_revisions(ev: dict, chk: dict) -> tuple:
    """Turn the team's complaints into mix tools (no new generation needed). Returns (adapt changes, notes)."""
    adapt, notes = {}, []
    panel = ev.get("panel") or []
    tags = {t for t, _ in ev.get("problems", [])}
    def said(roles, word):
        return [p_[0] for p_ in panel if p_[0] in roles and any(k == "-" and word in t for k, t in p_[3])]
    who = said(("Singer", "Rapper"), "busy")
    if who:
        adapt.update(pocket=True, verse_mel=0.34, verse_lp=6500)
        notes.append(f"{' + '.join(who)}: verses too busy for a voice -> carved a vocal pocket in the verses")
    lift = chk.get("hook_lift_db")
    if lift is not None and lift < 3.0:
        adapt["verse_gain"] = max(0.60, _ADAPT.get("verse_gain", 0.76) - 0.08)
        notes.append(f"Listener + DJ: the hook didn't stand out (+{lift:.1f} dB) -> verses lower, hooks hit harder")
    mixnote = next((l for l in ev.get("lines", []) if l.startswith("mix vs ")), "")
    if "mix_ref" in tags or "mix vs a clean modern mix" in mixnote:
        hs_ = float(chk.get("high_share") or 0.0)
        if "brighter" in mixnote and hs_ > 0.07:   # only past what releases have - never dull a beat toward a dark upload
            adapt["high_db"] = _ADAPT.get("high_db", 0.0) - 2.0
            notes.append("Producer: brighter than the target -> darker top")
        elif "darker" in mixnote:
            adapt["high_db"] = _ADAPT.get("high_db", 0.0) + 1.5
            notes.append("Producer: darker than the target -> more air")
        if "heavier low end" in mixnote:
            adapt["low_db"] = _ADAPT.get("low_db", 0.0) - 1.5
            notes.append("Producer: heavier than the target -> lighter bass")
        elif "lighter low end" in mixnote:
            adapt["low_db"] = _ADAPT.get("low_db", 0.0) + 1.5
            notes.append("Producer: lighter than the target -> more bass")
    au_ = _STAGE.get("auditions") or {}
    raw_cl = (au_.get("clarity") or [None] * 9)[au_.get("kept", 1) - 1] if au_.get("clarity") else None
    fin_cl = (ev.get("aspects") or {}).get("clarity")
    if _STAGE.get("take_body_cl") is not None and _STAGE.get("beat_body_cl") is not None:
        raw_cl, fin_cl = _STAGE["take_body_cl"], _STAGE["beat_body_cl"]   # same part of the beat: no DJ-filter false alarm
    lost_clarity = raw_cl is not None and fin_cl is not None and fin_cl < raw_cl - 0.12
    if lost_clarity and _master_cleared():   # the control / second ear say the 'loss' is loudness bias, not damage
        lost_clarity = False                 # -> no pointless re-master (khaleeji 12/15: same 7.6 after one more minute)
    ch_ = _STAGE.get("chokes") or {}
    if ch_ and ch_.get("beat", 0) > ch_.get("take", 0) + 2:   # the mix choked instruments the take played freely
        lost_clarity = True
        notes.append(f"Engineer: the mix choked {ch_['beat'] - ch_['take']} note(s) the take played freely "
                     f"({ch_['take']} -> {ch_['beat']} cutoffs)")
    if lost_clarity:
        # find what costs clarity like an engineer would: a CLEAN master - no saturation, no noise riser / hat roll,
        # no punch layer, verses open. Kept only if the team and the critic score it at least as well.
        adapt.update(stemless=True, punch_layer=False)   # the riser + impact stay: they are added on top, nothing is filtered
        notes.append(f"Engineer: the mix lost clarity (take {raw_cl:.2f}, finished beat {fin_cl:.2f}) -> mastered straight from the take "
                     "(no stem split - separation leaves metallic artifacts), transparent: no EQ across the instruments; hook lift and polish")
    if "clarity" in tags and not _ADAPT.get("desmear") and not _STAGE.get("desmear") and not _STAGE.get("stemless"):
        adapt["desmear"] = True
        notes.append("Engineer: AI smear in the top end -> de-smeared the melody's top (drums keep their crisp hats)")
    weak_drums = "drums" in tags or said(("Producer", "DJ", "Rapper", "Engineer"), "punch")
    if weak_drums and not _ADAPT.get("punch_layer") and not lost_clarity:   # one direction per review
        adapt["punch_layer"] = True
        notes.append("Producer: the drums don't hit -> layered a real-drum click/crack under the kicks and snares")
    if "muddy" in tags and "low_db" not in adapt:
        adapt["low_db"] = _ADAPT.get("low_db", 0.0) - 2.0
        notes.append("Engineer: muddy low end -> bass down")
    if _STAGE.get("stemless_why") and not adapt.get("stemless"):
        # a clean take is mastered transparently: tone and drum fixes need the instruments separated (one at a time,
        # MooNxShaDoOW's rule) and separating would cost the clarity the take has - so they are NOT applied, and not claimed
        stem_only = [k for k in ("low_db", "high_db", "punch_layer") if k in adapt]
        if stem_only:
            for k in stem_only:
                adapt.pop(k, None)
            notes = [n_ for n_ in notes if not re.search(r"darker top|more air|lighter bass|more bass|bass down|click/crack", n_)]
            notes.append("Engineer: kept the clean take's transparent master - tone/drum fixes would need the instruments "
                         "separated, which costs more clarity than they'd gain")
    return adapt, notes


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
    they stick out - of the high end (spikiness) and of the whole mix. Measured on 30 s from the body of the track."""
    try:
        raw = subprocess.run([FFMPEG, "-v", "error", "-i", mp3, "-ac", "1", "-ar", "44100", "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32)
        sr, n, hop = 44100, 1024, 256
        a = int(len(x) * 0.3)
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
    return bool(t) and not _is_clicky(t) and t.get("rate", 0) >= 6.0 and t.get("spike_db", 0) >= 11.0 and t.get("out_db", 0) >= -24.0   # (heard: -12/-13 dB; -29 is barely audible)


_GENERIC_WORDS = {"bass", "synth", "lead", "drums", "drum", "sound", "kit", "the", "a"}


def _in_lineup(core: list, lineup) -> list:
    """Only the genre's typical instruments that are really IN this beat (MooNxShaDoOW 18 Dec: a phonk beat got 5/10 for
    'vocal chops missing' - the composer never plays vocal chops, so it can't be missing). A name counts when one of its
    own words (not 'bass' / 'synth' / 'lead' ...) is in the composer's line-up; bass parts count when there's a bass."""
    try:
        import genre_instruments as gi_
        names = {str(gi_.NAMES.get(v, v)).lower() for v in lineup if v} | {str(v).lower() for v in lineup if v}
    except Exception:
        names = {str(v).lower() for v in lineup if v}
    blob = " ".join(names).replace("_", " ")
    keep = []
    for c in core or []:
        if _is_bass_part(c):
            keep.append(c)
            continue
        words = [w for w in re.findall(r"[a-z0-9]+", c.lower()) if w not in _GENERIC_WORDS]
        if words and any(w in blob or w.rstrip("s") in blob or (len(w) >= 5 and w[:4] in blob) for w in words):
            keep.append(c)
    return keep


def _sounding(notes, t0: float, t1: float) -> bool:
    """Is a part clearly playing between t0 and t1? notes: [(start, length)] - 3+ notes, or 3+ seconds of sound."""
    ov = [min(t1, a + d) - max(t0, a) for a, d in notes if a < t1 and a + d > t0]
    return len(ov) >= 3 or sum(ov) >= 3.0


def _plays(S, core) -> dict:
    """{instrument name: [(start, length)]} - when each of the beat's instruments really plays (from the arrangement)."""
    out = {}
    for c in core or []:
        if _is_bass_part(c):
            continue
        out[c] = sorted((float(n[0]), float(n[2])) for p, i in (getattr(S, "inst", None) or {}).items()
                        if i and _in_lineup([c], [i]) for n in (S.notes.get(p) or []))
    return out


def _specialists(mp3: str, mode: str, ev: dict, core=None, ref: str = "", orig: str = "", genre: str = "",
                 backing_segs=None, plays=None, lineup=None) -> dict:
    """The four specialists, for every mode, after the team's review. Each listens to the finished track SECTION BY
    SECTION (10 s) and reports one clear finding; the Head of Quality turns everything into ONE grade + ONE fix.
      Arranger (Mode 2): does the remix follow the song's arrangement (its quiet and loud parts) - Mode 1 moves the
               hook markers before mastering (see _place_hooks_on_sections).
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
