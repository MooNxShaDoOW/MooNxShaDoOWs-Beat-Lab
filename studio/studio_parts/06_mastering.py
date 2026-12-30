"""MooNxShaDoOW's Beat Lab - studio part 06: mastering: safe level, de-smear, 808 tuning, release curves, adaptive mix, stem_and_master.

Not a module of its own: studio_mcp.py loads every part, in order, into ONE shared namespace, so the parts
use each other's names freely (and `import studio_mcp as S` still reaches everything). Edit here; the line
numbers in error messages point to this file."""
_FIXES = []   # repairs made by the last master (reported to the user)
_FIXES_PRE = []   # what was put right in the mix before mastering, in words


def _mix_line() -> str:
    """The report's line about the mix: what was put right in it ("" = nothing). A step that ran twice is told once."""
    return "in the mix: " + "; ".join(dict.fromkeys(_FIXES_PRE)) if _FIXES_PRE else ""

def _hook_bus_gain(secs, verse_gain=0.76, rise=0.08) -> str:
    """Level automation for the whole mix AFTER compression (compressors would flatten a stem-level lift):
    verses at verse_gain, hooks at full level; the level rises over `rise` seconds BEFORE the hook (0.08 = a cut;
    smooth genres glide in over the last bar) and falls in 80 ms after it."""
    hook = "+".join(f"(clip((t-{a - rise + 0.08:.3f})/{rise:.3f},0,1)*clip(({b:.3f}-t)/0.08,0,1))" for a, b in secs)
    return f"asetnsamples=n=128,volume='{verse_gain}+{1 - verse_gain:.2f}*({hook})':eval=frame"

# Mastering polish on the mix bus: bass below 120 Hz folded to mono (tight on club systems and phones), the air above
# 6 kHz slightly wider, the middle untouched. Linkwitz-Riley splits sum back flat (tested: 0.0 dB change on pink noise).
def _master_bands() -> str:
    """The master's band polish: bass below 120 Hz always mono; a narrow take gets a GENTLE side lift (at most +15% in the
    mids, +20% in the air) - focus and detail first, never an echoey wash."""
    w = _STAGE.get("width_in")
    # target: the reference's / genre's own width (releases ~0.2-0.45), else ~0.24; side level sized to the gap, max 1.8x
    tgt = float(min(0.45, max(0.24, _STAGE.get("width_target") or 0.24)))
    if w is not None and 0.02 < w < tgt - 0.02:
        # GENTLE only: the side signal of an AI take holds its reverb tails and smear - boosting it made instruments
        # sound 'echoing, not in place, detail missing' (MooNxShaDoOW, khaleeji 12/15). Focus beats a width number.
        cap_m, cap_a = _mix_profile().get("side", (MASTER_SIDE_MID_MAX, MASTER_SIDE_AIR_MAX))
        mid = float(min(cap_m, max(1.0, tgt / w)))
        hi = float(min(cap_a, mid * 1.05))
    elif w is not None and w > tgt + MASTER_WIDE_OVER:
        # TOO WIDE: an AI take's side signal is mostly reverb tails and smear - 'instruments echoing, not in place'
        # (MooNxShaDoOW 12/15). Pull it in gently (pure side level, no tone change), never below MASTER_SIDE_MIN.
        mid = float(max(MASTER_SIDE_MIN, 1.0 - 0.6 * (w - tgt)))
        hi = mid
        _STAGE["width_narrowed"] = (round(w, 2), round(mid, 2))
    else:
        mid, hi = 1.0, 1.05
    return MASTER_BANDS.replace("lowpass=f=6000,lowpass=f=6000[mb_mid]", f"lowpass=f=6000,lowpass=f=6000,stereotools=mlev=1.0:slev={mid:.2f}[mb_mid]") \
                       .replace("stereotools=mlev=1.0:slev=1.10[mb_hi]", f"stereotools=mlev=1.0:slev={hi:.2f}[mb_hi]")


MASTER_BANDS = ("asplit=3[mb_l][mb_m][mb_h];"
                "[mb_l]lowpass=f=120,lowpass=f=120,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1[mb_lo];"
                "[mb_m]highpass=f=120,highpass=f=120,lowpass=f=6000,lowpass=f=6000[mb_mid];"
                "[mb_h]highpass=f=6000,highpass=f=6000,stereotools=mlev=1.0:slev=1.10[mb_hi];"
                "[mb_lo][mb_mid][mb_hi]amix=inputs=3:normalize=0,")   # no bus 'glue': stems are compressed already


COMPOSED_VERSE_BUS = 0.62     # composed beats: everything outside the hooks sits ~3.3 dB lower on the bus (a release moves ~3.5 dB)
MASTER_MAX_GR = 3.0          # the gentle master: at most 3 dB of peak limiting (more audibly dulls the take)
_PER_INSTRUMENT_ONLY = True   # MooNxShaDoOW's rule: every tone move goes to ONE instrument; nothing is EQ'd across the whole mix


class _SkipBusEq(Exception):
    pass


CALM_LUFS = -14.0
PUNCHY_VERSE_BUS = 0.80   # the composer lowers the verses itself now (variety 14); the bus adds ~2 dB, not 4: hooks hit the limiter less


def _punchy_target(genre: str) -> float:
    """The loudness a beat is finished at (LUFS): near the genre's own records, -12.4 at most, -13.4 at least. The old master aimed at
    -10.5 and landed on -12 to -13.4 anyway, after squashing."""
    try:
        lu_ = (_comp.ref_targets(genre) or {}).get("lufs")
    except Exception:
        lu_ = None
    if _ADAPT.get("calm"):   # variety 16 (23 Dec, MooNxShaDoOW: "some of them are way too loud"): one calm level for every beat, the level
        return CALM_LUFS     # Spotify and YouTube play at anyway - and room left for the voice that goes on top
    return round(max(-13.4, min(-12.4, (float(lu_) if lu_ is not None else -13.0) + 0.5)), 1)


def _punchy_chain(gain: float, ceil: float, repairs=(), aligned: bool = False) -> str:
    """The sub (under 120 Hz) has its own slow limiter, so a long 808 can't push the drums and the melody down; what still sticks out is
    drum hits a few milliseconds long: clipped at 4x sample rate (no aliasing), the body of the beat isn't turned down for them; the last
    limiter only catches leftovers. The top (hats, over 5 kHz) has a soft limit of its own.
    aligned (24 Dec, variety 32): a limiter looks ahead and hands its sound on late. The deep part of every kick and 808 landed 16 ms after the kick's own
    hit, and where the bands met there were 11 dB holes at 120 Hz and 5 kHz. Older beats keep the master they were made with."""
    on_time = ":latency=1" if aligned else ""
    c_, sub_ = 10 ** (ceil / 20), 10 ** ((SAFE_TP_MAX - 4.0) / 20)
    air_ = 10 ** ((SAFE_TP_MAX - 8.0) / 20)   # his rule: hats quiet and soft - without this the unsquashed hats came out 4 dB louder
    rep = "".join(r + "," for r in repairs)
    return (f"[0:a]{rep}volume={gain:.2f}dB,aresample=176400,acrossover=split=120 5000:order=4th[lo][mid][hi];"
            f"[lo]alimiter=limit={sub_:.4f}:attack=12:release=160:level=false{on_time}[lo2];[hi]alimiter=limit={air_:.4f}:attack=0.5:release=45:level=false{on_time}[hi2];"
            f"[lo2][mid][hi2]amix=inputs=3:normalize=0,"
            f"asoftclip=type=hard:threshold={c_:.4f},alimiter=limit={c_:.4f}:attack=2:release=60:level=false,aresample=44100,"
            f"alimiter=limit={c_:.4f}:attack=1:release=40:level=false,aformat=sample_fmts=flt,asplit=2[o][m];"
            f"[m]ebur128=peak=true:framelog=quiet,anullsink")


def _punchy_master(mix_wav: str, final_wav: str, mp3_out: str, meta_args: list) -> None:
    """23 Dec (MooNxShaDoOW's trap: "hooks don't lift, +1.4 dB"): the old limiter took the hooks' lift (7 -> 1 dB), the punch (10 -> 6.6)
    and the drum peaks. Same loudness, same safe peaks (under SAFE_TP_MAX), same quiet hats - far less squashing."""
    _FIXES.clear()
    meas = _tc.measure_master(mix_wav, FFMPEG)
    if meas.get("lufs") is None:
        meas["lufs"] = _loud_stats(mix_wav)[0]                                # (once more, another way: without a number the beat came out 3 dB louder and flatter)
    if meas.get("lufs") is None:
        raise RuntimeError("the mix couldn't be measured")
    target = _punchy_target(_ADAPT.get("genre") or _CUR_GENRE.get("name") or "")
    repairs = []
    if meas.get("clicks", 0) > 0:
        repairs.append("adeclick=w=55:o=75")
        _FIXES.append(f"removed {meas['clicks']} click(s)/pop(s) at {', '.join(_tc.mmss(t) for t in meas['click_times'][:4])}")
    if meas.get("phase", 1.0) < 0.15:
        repairs.append("stereotools=slev=0.75")
        _FIXES.append(f"narrowed the stereo a little - it was phasey (correlation {meas['phase']:.2f}) and would thin out on phones")
    gain, ceil = max(-8.0, min(20.0, target - meas["lufs"])) + 0.8, SAFE_TP_MAX - 0.7

    def _run(g, c):
        err = subprocess.run([FFMPEG, "-y", "-hide_banner", "-nostats", "-i", mix_wav, "-filter_complex", _punchy_chain(g, c, repairs, bool(_ADAPT.get("aligned"))), "-map", "[o]",
                              "-c:a", "pcm_f32le", final_wav], check=True, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        lu_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
        return float(lu_[-1]) if lu_ else _lufs_tp(final_wav)[0]
    got = None
    for _ in range(4):
        got = _run(gain, ceil)
        if got is None or abs(target - got) <= 0.25 or gain >= 20.0:
            break
        gain = min(20.0, gain + max(-3.0, min(2.5, (target - got) * 1.25)))
    for k_ in range(4):   # the MP3 overshoots the WAV a little: settle the ceiling, never the gain
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", final_wav, *meta_args, *MP3_ARGS, mp3_out], check=True, capture_output=True)
        _, tp = _lufs_tp(mp3_out)
        if tp is None or tp <= SAFE_TP_MAX - 0.05 or k_ == 3:
            break
        ceil -= tp - SAFE_TP_MAX + 0.2
        got = _run(gain, ceil)
    _FIXES.append(f"punchy master: {gain:+.1f} dB to {got:.1f} LUFS - the bass and the drum peaks are limited on their own, so the hooks keep "
                  "their lift and the drums their hit")
    _STAGE["punchy_master"] = {"gain_db": round(gain, 1), "lufs": got, "target": target, "ceiling_db": round(ceil, 2), "mp3_peak": tp}
    if _ADAPT.get("master_wav"):   # Pro export: the finished master before it becomes an MP3
        shutil.copyfile(final_wav, _ADAPT["master_wav"])


def _bass_back(inputs, mix_, mix_wav: str, work_dir: str, want: float, kick: bool = True) -> None:
    """24 Dec (variety 32): the beat left the composer with the record's low end and the instruments' compressors moved it - a trap beat went from 78% to
    86% (muddy), a phonk beat from 55% to 43%. The finished mix is read again and only the bass's own low end is moved back (3 dB at most)."""
    share = lambda: _tc.mix_share(mix_wav, "bass", FFMPEG)
    if _ADAPT.get("few_left"):
        return _few_back(inputs, mix_, mix_wav, work_dir, want, share) if kick else None
    if _ADAPT.get("low_both") is not None:
        return _low_back(inputs, mix_, mix_wav, work_dir, want, float(_ADAPT["low_both"]) if kick else None, share)
    first = now = share()
    if first <= 0.02 or abs(first - want) < 0.03:
        return
    y, sr = sf.read(inputs[1], dtype="float32", always_2d=True)
    from scipy.signal import butter, sosfiltfilt
    low = sosfiltfilt(butter(2, 120.0, "lp", fs=sr, output="sos"), y, axis=0).astype("float32")
    db, new = 0.0, os.path.join(work_dir, "bass_back.wav")
    for _ in range(3):
        step = 10 * np.log10((want / (1 - want)) / max(1e-3, now / max(1e-3, 1 - now)))
        nxt = max(-float(_ADAPT.get("bass_room") or 3.0), min(3.0, db + step))
        if abs(nxt - db) < 0.2:
            break
        db = nxt
        sf.write(new, y + low * (10 ** (db / 20) - 1), sr, subtype="FLOAT")
        mix_([inputs[0], new, inputs[2]])
        now = share()
        if abs(now - want) < 0.02:
            break
    kick_db = 0.0
    if not db and not kick:
        return
    if kick and _ADAPT.get("bass_room", 3.0) > 3.0 and now - want > 0.04:              # variety 34: still heavy - then it was the kick's deep end all along (four on the floor)
        d, sr = sf.read(inputs[0], dtype="float32", always_2d=True)
        deep = sosfiltfilt(butter(2, 110.0, "lp", fs=sr, output="sos"), d, axis=0).astype("float32")
        nd, nb_ = os.path.join(work_dir, "kick_back.wav"), new if db else inputs[1]
        for _ in range(3):
            step = 10 * np.log10((want / (1 - want)) / max(1e-3, now / max(1e-3, 1 - now)))
            nxt = max(-6.0, min(0.0, kick_db + step))
            if abs(nxt - kick_db) < 0.2:
                break
            kick_db = nxt
            sf.write(nd, d + deep * (10 ** (kick_db / 20) - 1), sr, subtype="FLOAT")
            mix_([nd, nb_, inputs[2]])
            now = share()
            if abs(now - want) < 0.03:
                break
    _STAGE["bass_back"] = {"before": round(first, 3), "after": round(now, 3), "want": round(want, 3), "db": round(db, 1), **({"kick_db": round(kick_db, 1)} if kick_db else {})}
    _FIXES_PRE.append(f"the bass's low end {db:+.1f} dB{f', the kick {kick_db:+.1f} dB' if kick_db else ''}: the mix had moved it from the record it aims at ({first * 100:.0f}% -> {now * 100:.0f}%, aim {want * 100:.0f}%)")


def _few_back(inputs, mix_, mix_wav: str, work_dir: str, want: float, share) -> None:
    """Version 64: _bass_back for a beat with parts left out. What is left steps forward (9 dB at most) before the low end gives way (6 dB at most), and kick and bass
    keep their balance: turning only the bass down took 24 dB off it and left the kick alone."""
    first = now = share()
    if first <= 0.02 or first - want < 0.03:
        return
    from scipy.signal import butter, sosfiltfilt
    (d, sr), (y, _), (m, _) = (sf.read(p, dtype="float32", always_2d=True) for p in inputs[:3])
    lp = butter(2, 120.0, "lp", fs=sr, output="sos")
    deep, low = (sosfiltfilt(lp, x, axis=0).astype("float32") for x in (d, y))
    nd, nb, nm = (os.path.join(work_dir, n) for n in ("few_drums.wav", "few_bass.wav", "few_rest.wav"))
    need = 0.0
    for _ in range(4):
        step = 10 * np.log10((now / max(1e-3, 1 - now)) / (want / (1 - want)))
        nxt = float(np.clip(need + step, 0.0, 15.0))
        if abs(nxt - need) < 0.3:
            break
        need = nxt
        up, down = min(9.0, need * .6), min(6.0, need - min(9.0, need * .6))
        sf.write(nm, m * 10 ** (up / 20), sr, subtype="FLOAT")
        for p, x, l_ in ((nd, d, deep), (nb, y, low)):
            sf.write(p, x + l_ * (10 ** (-down / 20) - 1), sr, subtype="FLOAT")
        mix_([nd, nb, nm])
        now = share()
        if abs(now - want) < 0.03:
            break
    if need:
        _STAGE["bass_back"] = {"before": round(first, 3), "after": round(now, 3), "want": round(want, 3), "db": round(-down, 1), "rest_db": round(up, 1)}
        _FIXES_PRE.append(f"parts were left out: the others step forward {up:+.1f} dB and the low end gives way {-down:+.1f} dB ({first * 100:.0f}% -> {now * 100:.0f}% of the sound, aim {want * 100:.0f}%)")


def _low_back(inputs, mix_, mix_wav: str, work_dir: str, want: float, beside, share) -> None:
    """Version 58: _bass_back for a beat whose kick and bass share the low end (aims.LOW). The chains lift the drums some 3 dB and the tone step turns only the bass down, so
    the two are heard one by one as they leave the mix: first the bass takes its place beside the kick (10 dB at most), then what is too much or too little goes from
    both. beside: dB, the bass against the kick; None = their balance is right already."""
    import aims as AIMS_
    from scipy.signal import butter, sosfiltfilt
    first = now = share()
    if first <= 0.02:
        return
    (d, sr), (y, _) = (sf.read(p, dtype="float32", always_2d=True) for p in inputs[:2])
    lp = butter(2, 120.0, "lp", fs=sr, output="sos")
    low, deep = (sosfiltfilt(lp, x, axis=0).astype("float32") for x in (y, d))
    new, nd, up, both, was = os.path.join(work_dir, "bass_back.wav"), os.path.join(work_dir, "low_back.wav"), 0.0, 0.0, None
    if beside is not None:
        alone, none = [], os.path.join(work_dir, "silence.wav")
        sf.write(none, np.zeros_like(d), sr, subtype="FLOAT")                 # (as long as the beat: the mix ends with its first lane)
        pair = ([none, inputs[1], none], [inputs[0], none, none])
        mix_.ahead(*pair)
        for files in pair:
            mix_(files)
            alone.append(sf.read(mix_wav, dtype="float32", always_2d=True)[0])
        was = AIMS_.apart(*alone, sr)
        up = float(np.clip(beside - was, 0.0, 10.0)) if was is not None else 0.0
    for i in range(4):
        if i or up:
            sf.write(new, y + low * (10 ** ((up + both) / 20) - 1), sr, subtype="FLOAT")
            sf.write(nd, d + deep * (10 ** (min(0.0, both) / 20) - 1), sr, subtype="FLOAT")
            mix_([nd, new, inputs[2]])
            now = share()
        step = 10 * np.log10((want / (1 - want)) / max(1e-3, now / max(1e-3, 1 - now)))
        nxt = max(-7.0, min(3.0, both + step))
        if abs(now - want) < 0.02 or abs(nxt - both) < 0.2 or i == 3:
            break
        both = nxt
    if not up and not both:
        if beside is not None:
            mix_(inputs)
        return
    k_ = min(0.0, both)
    _STAGE["bass_back"] = {"before": round(first, 3), "after": round(now, 3), "want": round(want, 3), "db": round(up + both, 1), **({"kick_db": round(k_, 1)} if k_ else {}),
                           **({"beside": [round(was, 1), beside]} if was is not None else {})}
    _FIXES_PRE.append(f"the low end of the bass {up + both:+.1f} dB{f', of the kick {k_:+.1f} dB' if k_ else ''}: the two share it as on the genre's records ({first * 100:.0f}% -> {now * 100:.0f}% of the sound, aim {want * 100:.0f}%)")


def _backbeat_back(lanes, mix_, mix_wav: str, work_dir: str, S, by_hand: float) -> None:
    """Version 54: the hit on 2 and 4 is set again in the finished mix (backbeat.after_mix)."""
    import backbeat as BACK_
    new = os.path.join(work_dir, "backbeat_back.wav")

    def write(y, sr):
        sf.write(new, y.astype("float32"), sr, subtype="FLOAT")
        return new

    def mixed(files):
        if files != state:
            mix_(files)
        state[:] = [None]                                                     # (the drum file changes under the same name)
        return mix_wav
    state = list(lanes)
    if BACK_.calm(S) and "kick" not in (getattr(S, "own_drums", None) or {}):
        box_ = os.path.join(work_dir, "unknock.wav")

        def write_box(y, sr):
            sf.write(box_, y.astype("float32"), sr, subtype="FLOAT")
            return box_
        k_ = BACK_.unknock(S, lanes, mixed, lambda p: sf.read(p, dtype="float32", always_2d=True), write_box)
        if k_:
            lanes[0] = box_
            _STAGE["unknock"] = {"before": k_[0], "after": k_[1], "db": -k_[2]}
            _FIXES_PRE.append(f"the kick's hollow middle -{k_[2]:.1f} dB: it knocked like a hand on a box, the thump and the click stay ({k_[0]:.1f} -> {k_[1]:.1f} dB)")
    got = BACK_.after_mix(S, lanes, mixed, lambda p: sf.read(p, dtype="float32", always_2d=True), write, by_hand)
    if got:
        _STAGE["backbeat"] = {"before": got[0], "after": got[1], "db": got[2]}
        _FIXES_PRE.append(f"the hit on 2 and 4 {got[2]:+.1f} dB: the mix had lifted it over the beat ({got[0]:.1f} -> {got[1]:.1f} dB)")


def _stand_back(lanes, mix_, mix_wav: str, work_dir: str, S) -> None:
    """Version 59: no drum hit stands out like a hand on a box (backbeat.stand_back)."""
    import backbeat as BACK_
    new, none = os.path.join(work_dir, "stand_back.wav"), os.path.join(work_dir, "silence.wav")
    read = lambda p: sf.read(p, dtype="float32", always_2d=True)

    def write(y, sr):
        sf.write(new, y.astype("float32"), sr, subtype="FLOAT")
        return new

    def mixed(files):
        mix_(files)
        return mix_wav

    def alone(drums):
        if not os.path.isfile(none) or sf.info(none).frames != sf.info(drums).frames:
            sf.write(none, np.zeros((sf.info(drums).frames, 2), np.float32), sf.info(drums).samplerate, subtype="FLOAT")
        return mixed([drums, none, none])
    got = BACK_.stand_back(S, lanes, mixed, alone, read, write)
    now = lanes[0] if not got else new
    for n in range(2):                                                        # the soft taps, held against the big hits as they come out
        x, sr = read(now)
        t_ = BACK_.softer_taps(S, x, sr, read(alone(now))[0])
        if not t_:
            break
        now = os.path.join(work_dir, f"taps{n}.wav")
        sf.write(now, t_[0], sr, subtype="FLOAT")
        if not n:
            _STAGE["taps"] = {"many": t_[1], "db": round(t_[2], 1)}
            _FIXES_PRE.append(f"{t_[1]} soft taps {t_[2]:.0f} dB down: they had come out as loud as the big hits")
    mixed([now] + list(lanes[1:]))
    if got:
        _STAGE["stand_back"] = got
        say = {"kick": "the kick", "back": "the snare and the clap"}
        _FIXES_PRE.append("no hand on a box, 250-2500 Hz against the whole music: " + ", ".join(f"{say[k]} {max(a - b for a, b in zip(v[0], v[1])):.0f} dB less" for k, v in got.items()))


def _drums_free(fc: str, drums_w: str) -> str:
    """Version 67: the compressor over the whole kit becomes one gain (drums_free.steady): no hit turns another one down."""
    import drums_free as FREE_
    m = re.search(r"\[0:a\][^;]*?(acompressor=[^,\[;]*)", fc)
    if not m:
        return fc
    out = subprocess.run([FFMPEG, "-v", "error", "-i", drums_w, "-af", m[1], "-ac", "2", "-ar", "44100", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    y, sr = sf.read(drums_w, dtype="float32", always_2d=True)
    if sr != 44100 or y.shape[1] != 2:
        return fc
    return fc[:m.start(1)] + f"volume={FREE_.steady(y, np.frombuffer(out, np.float32).reshape(-1, 2)):.2f}dB" + fc[m.end(1):]


def _drum_room(lanes, mix_, mix_wav: str, work_dir: str, S) -> None:
    """Version 67: room under the ceiling is made in the drums themselves, the same for every hit, before a limiter would flatten the hard ones (drums_free.under)."""
    import drums_free as FREE_
    whole, sr = sf.read(mix_wav, dtype="float32", always_2d=True)
    if sr != 44100:
        return
    none = os.path.join(work_dir, "silence.wav")
    if not os.path.isfile(none) or sf.info(none).frames != sf.info(lanes[0]).frames:
        sf.write(none, np.zeros((sf.info(lanes[0]).frames, 2), np.float32), sf.info(lanes[0]).samplerate, subtype="FLOAT")
    mix_([lanes[0], none, none])
    kit = sf.read(mix_wav, dtype="float32", always_2d=True)[0]
    n = min(len(kit), len(whole))
    others = whole[:n] - kit[:n]
    new, took = FREE_.under(S, kit[:n], others, _comp._k_weight, _punchy_target(S.genre), SAFE_TP_MAX - .6, SAFE_TP_MAX - 4.0)
    import aims as AIMS_
    if AIMS_.heard(S)[0]:                                                     # version 72, modern g-funk: is the melody still heard, now that the bass has its share?
        mix_([none, none, lanes[2]])
        mel = sf.read(mix_wav, dtype="float32", always_2d=True)[0]
        m_ = min(n, len(mel))
        up = AIMS_.melody_up(S, mel[:m_], others[:m_] + new[:m_] - mel[:m_])   # (with the drums as they are now: the kick has just come down)
        if up:
            others[:m_] += mel[:m_] * (10 ** (up / 20) - 1)
            _STAGE["melody_up"] = up
            _FIXES_PRE.append(f"the melody parts {up:+.1f} dB: the bass had covered them, on the records they are heard further in front")
    if _ADAPT.get("backbeat"):
        import backbeat as BACK_
        look = BACK_.last_look(S, new, others, sr, _ADAPT["backbeat"][1])
        if look:
            new = look[0]
            _STAGE["last_look"] = {"before": look[1], "after": look[2]}
            _FIXES_PRE.append(f"the hit on 2 and 4 was heard too far over the beat: {look[1]:.1f} -> {look[2]:.1f} dB, the kick under it stays")
    whole[:n] = others + new
    sf.write(mix_wav, whole, sr, subtype="FLOAT")
    if took:
        _STAGE["drum_room"] = took
        _FIXES_PRE.append("room for the drums: " + ", ".join(f"{'the kick' if k == 'kick' else 'the snare and the clap'} {-(v[1] + v[2]):.0f} dB and its deep end {-v[0]:.0f}, every hit alike" for k, v in took.items()) + ", so the soft hits stay softer than the hard ones")


def _soft_landing(mix_wav: str, S) -> None:
    """Version 67: a hook's first beat doesn't jump at the listener (landing.py): its volume is set lower, nothing is squeezed."""
    import landing as LAND_
    x, sr = sf.read(mix_wav, dtype="float32", always_2d=True)
    if sr != 44100:
        return
    g, did = LAND_.gain(S, x, _comp._k_weight)
    if g is None:
        return
    sf.write(mix_wav, x * g[:, None], sr, subtype="FLOAT")
    _STAGE["landing"] = did
    _FIXES_PRE.append("the hooks land softly: " + ", ".join([f"the first beat {-did['first']:.1f} dB, back within a bar"] * bool(did["first"]) + [f"the whole hook {-did['hook']:.1f} dB"] * bool(did["hook"])))


def _width_back(inputs, mix_, mix_wav: str, work_dir: str, want: float) -> None:
    """Version 57: the finished mix came out narrower than its record (aims.wide_back): the instruments' sides come up, 5 dB at most, until it is as wide."""
    import aims as AIMS_
    wide = lambda: _tc.mix_share(mix_wav, "width", FFMPEG)
    first = now = wide()
    if first <= 0.01 or first >= want - 0.02:
        return
    y, sr = sf.read(inputs[2], dtype="float32", always_2d=True)
    k, new = 1.0, os.path.join(work_dir, "width_back.wav")
    for _ in range(2):
        k = min(1.78, k * (want / now) ** 1.15)
        sf.write(new, AIMS_.wider(y, k, sr), sr, subtype="FLOAT")
        mix_([inputs[0], inputs[1], new])
        now = wide()
        if now >= want - 0.015 or k >= 1.77:
            break
    _STAGE["width_back"] = {"before": round(first, 3), "after": round(now, 3), "want": want, "sides_db": round(20 * float(np.log10(k)), 1)}
    _FIXES_PRE.append(f"the instruments' sides {20 * np.log10(k):+.1f} dB: the mix had made the beat narrower than its record ({first:.2f} -> {now:.2f}, aim {want:.2f})")


def _bass_body(inputs, mix_, mix_wav: str, work_dir: str, aim) -> None:
    """Version 58 (aims.body): the finished mix had almost only the deepest part of its bass, a rumble without a note: its octave comes in until it is as full as real ones."""
    import aims as AIMS_
    least, want = aim
    full = lambda: AIMS_.body_db(*sf.read(mix_wav, dtype="float32", always_2d=True))
    first = now = full()
    if first is None or first >= least:
        return
    y, sr = sf.read(inputs[1], dtype="float32", always_2d=True)
    deep, up = AIMS_.octave(y, sr)
    new, k, was = os.path.join(work_dir, "bass_body.wav"), 0.35, (0.0, first)
    for _ in range(3):
        sf.write(new, AIMS_.fuller(y, deep, up, k), sr, subtype="FLOAT")
        mix_([inputs[0], new, inputs[2]])
        now = full()
        if abs(now - want) < 0.4 or now <= was[1] or k >= 0.7 and now < want:
            break
        k, was = min(0.7, max(0.1, k + (want - now) * (k - was[0]) / (now - was[1]))), (k, now)
    if now <= first:                                                          # nothing down there to lift: as it was
        mix_(inputs)
        return
    _STAGE["bass_body"] = {"before": round(first, 1), "after": round(now, 1), "want": want, "k": round(k, 2)}
    _FIXES_PRE.append(f"the bass got more body: its deepest notes sound an octave higher too ({first:.1f} -> {now:.1f} dB, real songs {least:.1f} dB and up)")


def _top_back(inputs, mix_, mix_wav: str, work_dir: str, want: float) -> None:
    """Version 64: a mix that came out darker than its record gets its bite back, above all from the instruments (a shelf from 2 kHz, 5 dB at most); the top of the
    drums follows at half of that, so the hats stay soft."""
    first = now = _tc.tone_shares(mix_wav, FFMPEG)[1]
    if first <= 1e-5 or first >= want * .95:
        return
    (d, sr), (m, _) = (sf.read(inputs[i], dtype="float32", always_2d=True) for i in (0, 2))
    from scipy.signal import butter, sosfiltfilt
    top_m, top_d = sosfiltfilt(butter(1, 2000.0, "hp", fs=sr, output="sos"), m, axis=0).astype("float32"), sosfiltfilt(butter(1, 4500.0, "hp", fs=sr, output="sos"), d, axis=0).astype("float32")
    nd, nm, db = os.path.join(work_dir, "drums_top.wav"), os.path.join(work_dir, "melody_top.wav"), 0.0
    for _ in range(3):
        nxt = float(np.clip(db + 12 * np.log10(want / max(now, 1e-5)), 0.0, 5.0))
        if abs(nxt - db) < 0.3:
            break
        db = nxt
        sf.write(nm, m + top_m * (10 ** (db / 20) - 1), sr, subtype="FLOAT")
        sf.write(nd, d + top_d * (10 ** (db / 40) - 1), sr, subtype="FLOAT")
        mix_([nd, inputs[1], nm])
        now = _tc.tone_shares(mix_wav, FFMPEG)[1]
        if now >= want * .95:
            break
    if db:
        _STAGE["top_back"] = {"before": round(first, 4), "after": round(now, 4), "want": round(want, 4), "db": round(db, 1)}
        _FIXES_PRE.append(f"the instruments' highs {db:+.1f} dB, the drums' {db / 2:+.1f} dB: the mix was darker than its record ({first * 100:.1f}% -> {now * 100:.1f}%, aim {want * 100:.1f}%)")


def _worn_tape(wav: str, drive: float, loud=()) -> None:
    """Version 49 (genre_ways.tape): everything over about 150 Hz goes through one soft curve together, at 4x sample rate (no aliasing) and at the level it had.
    loud: the hooks (s) - their level says where the curve begins. In pieces, so a long beat doesn't fill the memory."""
    from scipy.signal import resample_poly
    y, sr = sf.read(wav, dtype="float32", always_2d=True)
    deep = _comp._onepole(_comp._onepole(y, 150.0, "lp"), 150.0, "lp").astype("float32")
    top = y - deep
    part = np.concatenate([top[int(a * sr):int(b * sr)] for a, b in loud] or [top])
    level = 4 * float(np.sqrt(np.mean((part if len(part) else top) ** 2, dtype=np.float64)))
    if level < 1e-6:
        return
    out, size, pad = np.empty_like(top), sr * 20, 512
    for i in range(0, len(top), size):
        a = max(0, i - pad)
        up = resample_poly(top[a:i + size + pad], 4, 1, axis=0)
        out[i:i + size] = resample_poly(np.tanh(up / level * drive) * (level / drive), 1, 4, axis=0)[i - a:i - a + len(top[i:i + size])]
    out *= float(np.sqrt(np.mean(top ** 2, dtype=np.float64) / (np.mean(out ** 2, dtype=np.float64) + 1e-12)))
    sf.write(wav, deep + out, sr, subtype="FLOAT")
    _STAGE["tape"] = drive
    _FIXES_PRE.append("a worn tape over the whole mix, the deep bass stays clean: the genre's own grit" if drive >= 3
                      else "a touch of tape over the whole mix, the deep bass stays clean: it holds the parts together, as on the genre's records")


def _two_pass_master(fc: str, inputs: list, mp3_out: str, meta_args: list, work_dir: str, bus_gain: str = "") -> None:
    """Pass 1: mix (EQ/compression) to a float WAV without loudness normalisation.
    Measure it: loudness, clicks/pops, phase. Pass 2: exact gain to the target loudness + only the repairs
    that are needed (de-click, phase-safe width) + limiter -> one MP3 encode."""
    _stop_point()
    if _ADAPT.get("composed") and _ADAPT.get("even_db"):                      # the same gain on every lane, in the filters' own floating point: nothing clips
        fc = re.sub(r"\[(\d):a\]", rf"[\1:a]volume={float(_ADAPT['even_db']):.2f}dB,", fc)
    m = re.search(r"loudnorm=I=(-?[\d.]+)", fc)
    target = float(_mix_profile().get("lufs", -11.0))   # per genre: dance -10, hip hop -11, jazz/acoustic -14 (dynamics matter)
    fc_mix = re.sub(r",loudnorm=[^\[]*?\[out\]", "," + (bus_gain + "," if bus_gain else "") + _master_bands()
                    + ("anull[out]" if _ADAPT.get("composed") and _ADAPT.get("punchy_master") else "alimiter=limit=0.97:level=false[out]"), fc)
    mix_wav = os.path.join(work_dir, "mix_pass1.wav")
    base_ = fc_mix
    last_ = list(inputs)
    kept_, n_ = {}, iter(range(1, 1000))
    def mix_(files, ahead=False):
        """Mixes these lanes into mix_wav. A mix that was made a moment ago (the same files, unchanged, through the same filters) is taken from the last few instead of made again."""
        key = (fc_mix, *((p, os.stat(p).st_size, os.stat(p).st_mtime_ns) for p in files))
        made = kept_.get(key)
        if made is None:
            made = os.path.join(work_dir, f"mix_{next(n_)}.wav")
            cmd = [FFMPEG, "-y", "-v", "error"]
            for p in files:
                cmd += ["-i", p]
            subprocess.run(cmd + ["-filter_complex", fc_mix, "-map", "[out]", "-c:a", "pcm_f32le", made], check=True, capture_output=True)
            kept_[key] = made
        if ahead:                                                             # (made side by side with another one, for later)
            return
        last_[:] = files
        shutil.copyfile(made, mix_wav)
        while len(kept_) > 4:
            try:
                os.remove(kept_.pop(next(iter(kept_))))
            except OSError:
                pass
    mix_.ahead = lambda *sets: [t.join() for t in [threading.Thread(target=mix_, args=(f, True)) for f in sets] if not t.start()]
    mix_(inputs)
    _stop_point()
    if _ADAPT.get("composed") and _ADAPT.get("wide_aim") and len(inputs) == 3:
        want_, db_, was_ = float(_ADAPT["wide_aim"]), 0.0, 0.0                # version 46: the instruments step forward, out of the drums' shadow (a pop record's
        for _ in range(3):                                                  # drums stick out less than ours did, and they are what stands in the middle)
            now_ = _tc.mix_share(mix_wav, "width", FFMPEG)
            was_ = was_ or now_
            if now_ <= 0 or now_ >= want_ - 0.02 or db_ >= float(_ADAPT.get("forward") or 3.0) - 0.05:
                break
            db_ = min(float(_ADAPT.get("forward") or 3.0), db_ + max(0.5, 24 * float(np.log10(want_ / now_))))
            fc_mix = re.sub(r"(weights=[\d.]+ [\d.]+ )([\d.]+)", lambda q_: q_[1] + f"{float(q_[2]) * 10 ** (db_ / 20):.3f}", base_, count=1)
            mix_(inputs)
        if db_:
            _STAGE["forward"] = {"db": round(db_, 1), "width_was": round(was_, 3)}
            _FIXES_PRE.append(f"the instruments {db_:+.1f} dB: the drums stood in front of them, and the beat came out narrower than its record")
    if _ADAPT.get("composed") and _ADAPT.get("bass_aim") and len(inputs) == 3:
        try:
            _bass_back(inputs, mix_, mix_wav, work_dir, float(_ADAPT["bass_aim"]))
        except Exception as e:
            _warn(f"the low end couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(inputs)
    if _ADAPT.get("composed") and _ADAPT.get("backbeat") and len(inputs) == 3:
        lanes_ = list(last_)
        try:
            _backbeat_back(lanes_, mix_, mix_wav, work_dir, *_ADAPT["backbeat"])
            import backbeat as BACK_
            if _ADAPT.get("bass_aim") and BACK_.calm(_ADAPT["backbeat"][0]) and {"backbeat", "unknock"} & set(_STAGE):
                was_, said_ = _STAGE.get("bass_back"), [q for q in _FIXES_PRE if q.startswith(("the bass's low end", "the low end of the bass"))]
                _bass_back(list(last_), mix_, mix_wav, work_dir, float(_ADAPT["bass_aim"]), kick=False)   # version 56: quieter drums leave the bass on top: once more, and not at the kick's cost
                now_ = _STAGE.get("bass_back")
                if was_ and now_ is not was_:                                 # one line for both rounds
                    for k in ("db", "kick_db"):
                        now_[k] = round(now_.get(k, 0.0) + was_.get(k, 0.0), 1)
                    now_["before"] = was_["before"]
                    _FIXES_PRE[:] = [q for q in _FIXES_PRE if q not in said_]
        except Exception as e:
            _warn(f"the backbeat couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(lanes_)
    if _ADAPT.get("composed") and _ADAPT.get("no_knock") is not None and len(inputs) == 3:
        lanes_ = list(last_)
        try:
            _stand_back(lanes_, mix_, mix_wav, work_dir, _ADAPT["no_knock"])
        except Exception as e:
            _warn(f"the drum hits couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(lanes_)
    if _ADAPT.get("composed") and _ADAPT.get("bass_body") and len(inputs) == 3:   # after all that sets the low end, so nothing takes it away again
        lanes_ = list(last_)
        try:
            _bass_body(lanes_, mix_, mix_wav, work_dir, _ADAPT["bass_body"])
        except Exception as e:
            _warn(f"the bass's body couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(lanes_)
    if _ADAPT.get("composed") and _ADAPT.get("top_aim") and len(inputs) == 3:
        lanes_ = list(last_)
        try:
            _top_back(lanes_, mix_, mix_wav, work_dir, float(_ADAPT["top_aim"]))
        except Exception as e:
            _warn(f"the highs couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(lanes_)
    if _ADAPT.get("composed") and _ADAPT.get("wide_back") and len(inputs) == 3:
        lanes_ = list(last_)
        try:
            _width_back(lanes_, mix_, mix_wav, work_dir, float(_ADAPT["wide_back"]))
        except Exception as e:
            _warn(f"the width couldn't be checked after the mix ({str(e)[-60:]})")
            mix_(lanes_)
    if _ADAPT.get("composed") and _ADAPT.get("free") is not None and _ADAPT.get("punchy_master") and len(inputs) == 3:
        lanes_ = list(last_)
        try:
            _drum_room(lanes_, mix_, mix_wav, work_dir, _ADAPT["free"])
        except Exception as e:
            _warn(f"no room could be made for the drums ({str(e)[-60:]})")
            mix_(lanes_)
        try:
            _soft_landing(mix_wav, _ADAPT["free"])
        except Exception as e:                                                # (written only at the very end: the mix is as it was)
            _warn(f"the hooks' first beats couldn't be checked ({str(e)[-60:]})")
    if _ADAPT.get("composed") and _ADAPT.get("tape"):
        try:
            _worn_tape(mix_wav, float(_ADAPT["tape"]), _ADAPT.get("hook_secs") or ())
        except Exception as e:                                                # the file is only written at the very end: the mix is as it was
            _warn(f"the tape couldn't run ({str(e)[-60:]})")
    if _ADAPT.get("composed") and _ADAPT.get("punchy_master"):
        try:
            _punchy_master(mix_wav, os.path.join(work_dir, "mix_final.wav"), mp3_out, meta_args)
            return
        except Exception as e:
            _warn(f"the punchy master couldn't run ({str(e)[-80:]}) - used the usual one, which is a little flatter")
    _FIXES.clear()
    meas = _tc.measure_master(mix_wav, FFMPEG)
    comp_ = bool(_ADAPT.get("composed"))   # real samples (no AI smear): they take a firmer limiter without dulling
    max_gr = 7.0 if comp_ else MASTER_MAX_GR
    if comp_:   # composed beats: at most -10.5 LUFS keeps the verse/hook contrast the composer built (17 Dec: was -12,
        target = min(target, CALM_LUFS if _ADAPT.get("calm") else -10.5)   # which held every genre under its references - trap releases sit near -8)
    gain = max(-8.0, min(20.0 if comp_ else 10.0, target - meas["lufs"])) if meas.get("lufs") is not None else 0.0
    repairs = []
    if meas.get("clicks", 0) > 0:
        repairs.append("adeclick=w=55:o=75")
        _FIXES.append(f"removed {meas['clicks']} click(s)/pop(s) at {', '.join(_tc.mmss(t) for t in meas['click_times'][:4])}")
    if meas.get("phase", 1.0) < 0.15:
        repairs.append("stereotools=slev=0.75")
        _FIXES.append(f"narrowed the stereo a little - it was phasey (correlation {meas['phase']:.2f}) and would thin out on phones")
    # tone of the FINISHED mix: measured, but NEVER EQ'd across the whole mix (MooNxShaDoOW: each instrument is adjusted on its
    # own - a bus EQ would dull the guitar along with the hats). Tone moves happen per instrument, before the mix.
    try:
        if _PER_INSTRUMENT_ONLY:
            raise _SkipBusEq()
        b, h = _tc.tone_shares(mix_wav, FFMPEG)
        g_low, g_high = _tone_targets(b, h, _TONE_ACTIVE or None, mix=True)   # toward the reference's tone when there is one
        g_low = max(-10.0, min(3.0, g_low + _ADAPT.get("low_db", 0.0)))      # + what earlier beats of this genre taught
        g_high = max(-6.0, min(5.0, g_high + _ADAPT.get("high_db", 0.0)))
        if h <= 0.05 and g_high < 0:        # inside the release range (2.8-7% highs): never darken it further
            g_high = 0.0
        if h < RELEASE_RANGE["high_min"]:   # darker than any release -> bring the air back
            g_high = max(g_high, min(4.0, 10 * np.log10(0.032 / max(h, 1e-4)) * 0.6))
        if abs(g_low) >= 0.5 or abs(g_high) >= 0.5:
            repairs.append(f"bass=g={g_low:.1f}:f=100:w=0.6,treble=g={g_high:.1f}:f=5000:w=0.6")
            _FIXES.append(f"balanced the tone (lows {g_low:+.1f} dB, highs {g_high:+.1f} dB; was {b * 100:.0f}% bass, "
                          f"{h * 100:.1f}% highs" + ("; matched to the reference song" if _TONE_ACTIVE else "") + ")")
            _STAGE["mix_tone_fix"] = {"low_db": round(g_low, 1), "high_db": round(g_high, 1), "mix_bass": b, "mix_high": h}
    except _SkipBusEq:
        pass
    except Exception as e:
        _warn(f"mix tone check skipped ({str(e)[-60:]})")
    if not _PER_INSTRUMENT_ONLY:
        try:
            gl_, gh_ = (_STAGE.get("mix_tone_fix") or {}).get("low_db", 0.0), (_STAGE.get("mix_tone_fix") or {}).get("high_db", 0.0)
            req = _release_eq(mix_wav, gl_, gh_, mids_only=bool(_TONE_ACTIVE))
            if req:
                repairs.append(req)
                moves = ", ".join(f"{f / 1000:g}k {g:+.1f}" if f >= 1000 else f"{f} {g:+.1f}" for f, g in _STAGE["release_eq"].items())
                _FIXES.append(f"matched the tone to typical releases ({moves} dB)")
        except Exception as e:
            _warn(f"release EQ skipped ({str(e)[-60:]})")
    if abs(gain) >= 1.0:
        _FIXES.append(f"set the level ({gain:+.1f} dB to {target:.1f} LUFS)")
    final_wav = os.path.join(work_dir, "mix_final.wav")
    # GENTLE MASTER: never squash more than MASTER_MAX_GR dB of peaks to win loudness - heavy fast limiting is what
    # dulled clean takes (take 0.96 -> master 0.85). A dynamic take settles a little quieter (never under -12.5 LUFS).
    try:
        st_ = _tc._decode_stereo(mix_wav, FFMPEG)
        pk_db = 20 * np.log10(float(np.max(np.abs(st_))) + 1e-9)
    except Exception:
        pk_db = None
    gain_cap = None
    if pk_db is not None and meas.get("lufs") is not None:
        over = pk_db + gain - 20 * np.log10(0.84)   # dB the limiter would have to take off the loudest peak
        if over > max_gr:
            floor_gain = max(target - (0.7 if comp_ else 1.5), -13.4) - meas["lufs"]   # up to 1.5 dB under the genre's level, never below -13.4
            g_new = max(floor_gain, gain - (over - max_gr))
            if g_new < gain - 0.2:
                _FIXES.append(f"gentle master: {gain - g_new:.1f} dB less squashing (peaks limited {max_gr:.0f} dB at most), "
                              f"{meas['lufs'] + g_new:.1f} LUFS instead of {target:.1f}")
                _STAGE["gentle_master"] = {"less_db": round(gain - g_new, 1), "lufs": round(meas["lufs"] + g_new, 1)}
                gain = g_new
                gain_cap = g_new
                target = meas["lufs"] + g_new
    ceil_ = [0.84]
    def _limit(g):
        # two stages: a slow, smooth limiter shaves the big peaks, then the fast one at 4x sample rate catches the rest
        # (the peaks between samples that MP3 decoding would otherwise reveal)
        chain = repairs + [f"volume={g:.2f}dB", "aresample=176400",
                           "alimiter=limit=0.93:level=false:attack=10:release=180",
                           "alimiter=limit=0.84:level=false:attack=3:release=60", "aresample=44100"]
        if comp_:   # composed beats have clipped drums (dense highs): catch what the down-sampling brings back
            chain += [f"alimiter=limit={ceil_[0]:.3f}:level=false:attack=1:release=40"]
        # 22 Dec (speed): the loudness + true-peak reading is taken in the SAME ffmpeg run, on exactly the samples written
        # (32-bit float both ways) - one decode and one process less per round; the result is identical
        fc_ = "[0:a]" + ",".join(chain) + ",aformat=sample_fmts=flt,asplit=2[o][m];[m]ebur128=peak=true:framelog=quiet,anullsink"
        err_ = subprocess.run([FFMPEG, "-y", "-hide_banner", "-nostats", "-i", mix_wav, "-filter_complex", fc_, "-map", "[o]",
                               "-c:a", "pcm_f32le", final_wav], check=True, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        lu_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", err_)
        pk_ = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err_)
        if not lu_:                                                   # an ffmpeg that prints nothing: measure the file
            return _lufs_tp(final_wav)
        return float(lu_[-1]), (None if not pk_ or pk_[-1] == "-inf" else float(pk_[-1]))
    # SPEED (12/16): every adjustment round is judged on the float WAV with ONE quick loudness + true-peak pass; the MP3
    # is encoded once at the end (before: an MP3 encode + decode + a full click scan in every round)
    # composed: aim the peaks under the safe-level limit right here (19 Dec: the safe check turned a -13 master down
    # to -14.8 afterwards - the limiter keeps the loudness, a plain turn-down loses it)
    tp_lim = (SAFE_TP_MAX - 0.6) if comp_ else -1.0
    for attempt in range(6 if comp_ else 3):
        got, tp = _limit(gain)
        if comp_ and tp is not None and tp > tp_lim and ceil_[0] > 0.45:
            # composed: lowering the GAIN only made it quieter (the limiter's output peaks stayed the same) - lower the
            # final ceiling instead, the loudness stays
            ceil_[0] = max(0.45, ceil_[0] * 10 ** (-(tp - tp_lim + 0.15) / 20))
            continue
        if tp is not None and tp > -1.0:
            gain -= (tp + 1.2)
            if attempt == 0:
                _FIXES.append(f"lowered {tp + 1.2:.1f} dB so the MP3 cannot clip")
        elif got is not None and got < target - 0.4 and attempt < (5 if comp_ else 2):
            gain += min(3.0, target - got)   # the limiter ate some level: push a bit more (to -11, or to the gentle floor)
        else:
            break
    # 19 Dec: peaky drums (boom bap) spent every round lowering the ceiling, then the safe-level check (true peak
    # under -2 dB) turned it down again: -14.8 LUFS, under the -13.4 floor. Catch up: a little more gain, the final
    # ceiling settles so the true peak stays under SAFE_TP_MAX - kept only when it is louder AND safe; at most +4 dB.
    if comp_:
        floor_, tp_ok = -13.4, tp_lim
        g0, c0 = gain, ceil_[0]                                       # (got, tp: the last round's own reading - same file)
        for _ in range(4):
            if got is None or tp is None or got >= floor_ - 0.2 or gain - g0 >= 4.0:
                break
            g_try, c_keep = gain + min(1.5, floor_ - got, 4.0 - (gain - g0)), ceil_[0]
            got2 = tp2 = None
            for _k in range(3):
                got2, tp2 = _limit(g_try)
                if tp2 is None or tp2 <= tp_ok or ceil_[0] <= 0.45:
                    break
                ceil_[0] = max(0.45, ceil_[0] * 10 ** (-(tp2 - tp_ok + 0.15) / 20))
            if got2 is None or tp2 is None or tp2 > tp_ok or got2 <= got + 0.1:
                ceil_[0] = c_keep
                _limit(gain)   # no safe gain left: keep the last good master
                break
            _FIXES.append(f"level catch-up: {got:.1f} -> {got2:.1f} LUFS (true peak {tp2:.1f})")
            gain, got, tp = g_try, got2, tp2
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", final_wav, *meta_args, *MP3_ARGS, mp3_out], check=True, capture_output=True)
    _, tp_mp3 = _lufs_tp(mp3_out)
    for _ in range(3 if comp_ else 0):   # the MP3 decode overshoots the WAV: settle the ceiling, not the gain
        if tp_mp3 is None or tp_mp3 <= SAFE_TP_MAX - 0.1 or ceil_[0] <= 0.45:
            break
        ceil_[0] = max(0.45, ceil_[0] * 10 ** (-(tp_mp3 - SAFE_TP_MAX + 0.25) / 20))
        _limit(gain)
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", final_wav, *meta_args, *MP3_ARGS, mp3_out], check=True, capture_output=True)
        _, tp_mp3 = _lufs_tp(mp3_out)
    if tp_mp3 is not None and tp_mp3 > -0.5:   # rare: the MP3 decode still overshoots -> once more, a little lower
        gain -= (tp_mp3 + 0.8)
        _limit(gain)
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", final_wav, *meta_args, *MP3_ARGS, mp3_out], check=True, capture_output=True)
    # 19 Dec (recent beats: boom bap -13.7, pop -14.1 LUFS): settling the MP3's peaks lowered the ceiling after the
    # catch-up, so the level slipped under the -13.4 floor again. One more step on the FINAL MP3: a little more gain at
    # the same ceiling - kept only when it is louder and the MP3's true peak is still safe; otherwise the safe master stays.
    if comp_:
        lu_mp3, tp_mp3 = _lufs_tp(mp3_out)
        if lu_mp3 is not None and tp_mp3 is not None and lu_mp3 < -13.6 and tp_mp3 <= SAFE_TP_MAX:
            keep_wav = final_wav + ".keep.wav"
            keep_mp3 = mp3_out + ".keep.mp3"
            shutil.copyfile(final_wav, keep_wav)
            shutil.copyfile(mp3_out, keep_mp3)
            c_keep = ceil_[0]
            room_ = SAFE_TP_MAX - 0.25 - tp_mp3                               # the safe headroom the MP3 still has
            ceil_[0] = min(0.84, ceil_[0] * 10 ** (max(0.0, room_) / 20))     # the ceiling goes back up into it
            g_try = gain + min(1.5, -13.3 - lu_mp3)
            _limit(g_try)
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", final_wav, *meta_args, *MP3_ARGS, mp3_out], check=True, capture_output=True)
            lu2, tp2 = _lufs_tp(mp3_out)
            if lu2 is not None and tp2 is not None and tp2 <= SAFE_TP_MAX and lu2 > lu_mp3 + 0.1:
                _FIXES.append(f"level catch-up on the MP3: {lu_mp3:.1f} -> {lu2:.1f} LUFS (true peak {tp2:.1f})")
                gain = g_try
            else:
                ceil_[0] = c_keep
                os.replace(keep_wav, final_wav)
                os.replace(keep_mp3, mp3_out)
            for p_ in (keep_wav, keep_mp3):
                if os.path.exists(p_):
                    os.remove(p_)
    if _ADAPT.get("master_wav"):   # Pro export: the finished master before it becomes an MP3
        shutil.copyfile(final_wav, _ADAPT["master_wav"])

def _lufs_tp(path: str):
    """(integrated loudness LUFS, true peak dBFS) in ONE ffmpeg pass."""
    try:
        err = subprocess.run([FFMPEG, "-hide_banner", "-i", path, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        lu = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
        pk = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
        return (float(lu[-1]) if lu else None,
                (None if not pk or pk[-1] == "-inf" else float(pk[-1])))
    except Exception:
        return None, None


# ---- SAFE LEVEL (MooNxShaDoOW 18 Dec: 'make sure all of our beats are at a safe volume, not hurting listeners').
# Streaming turns everything to about -14 LUFS (Spotify, YouTube) / -16 (Apple), so hotter masters gain nothing there -
# but players that don't normalise (web, smart TVs) play them at full blast. Spotify's own advice for masters louder
# than -14 LUFS: true peak under -2 dB. And no stretch of a song may jump out far above the rest (a sudden blast).
# Every finished file passes this check; a file over a limit is turned DOWN just enough - never up, never squashed.
SAFE_LUFS_MAX = -10.0     # the whole song, integrated
SAFE_TP_MAX = -2.0        # true peak after MP3 encoding
SAFE_SHORT_MAX = -7.0     # the loudest 3 seconds (short-term loudness)


def _loud_stats(path: str):
    """(integrated LUFS, true peak dBTP, loudest short-term LUFS) in one ffmpeg pass; Nones when it can't measure."""
    try:
        err = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true:framelog=info", "-f", "null", "-"],
                             capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
        lu = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
        pk = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
        st = [float(x) for x in re.findall(r"\bS:\s*(-?[\d.]+)", err) if float(x) > -70]
        return (float(lu[-1]) if lu else None, (None if not pk or pk[-1] == "-inf" else float(pk[-1])), (max(st) if st else None))
    except Exception:
        return None, None, None


LOUD_LUFS, LOUD_TP = -10.0, -1.0   # the louder copy (an extra of the export): never past this loudness or these peaks


def _louder(src: str, out_mp3: str, encode) -> tuple:
    """The louder copy of a finished beat: one gain, then a limiter at 4x the sample rate that takes at most MASTER_MAX_GR dB off the highest peaks, so
    nothing is squashed. A beat with high peaks ends up a little under LOUD_LUFS rather than flat. encode(wav, mp3) writes the MP3. -> (LUFS, true peak)"""
    lu, tp, smax = _loud_stats(src)
    if lu is None or tp is None:
        raise RuntimeError("The loudness of this beat couldn't be measured. Try the export again.")
    ceil = LOUD_TP - 0.3
    gain = max(0.0, min(LOUD_LUFS - lu, ceil - tp + MASTER_MAX_GR, SAFE_SHORT_MAX - smax if smax is not None else 99.0))
    wav, got = out_mp3 + ".loud.wav", (None, None)
    try:
        for k_ in range(5):   # the MP3 overshoots the WAV a little: settle the ceiling, never the gain
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", src, "-map", "0:a", "-af", f"volume={gain:.2f}dB,aresample=176400,"
                            f"alimiter=limit={10 ** (ceil / 20):.4f}:attack=5:release=120:level=false:latency=1,aresample=44100", "-c:a", "pcm_f32le", wav],
                           check=True, capture_output=True)
            encode(wav, out_mp3)
            got = _loud_stats(out_mp3)[:2]
            if got[1] is None or got[1] <= LOUD_TP:
                break
            ceil -= got[1] - LOUD_TP + 0.1
            if k_ == 3:
                gain -= 1.0
    finally:
        if os.path.exists(wav):
            os.remove(wav)
    if got[0] is None or got[1] is None or got[1] > LOUD_TP:
        raise RuntimeError("The louder copy didn't come out clean. Export without it and use the normal beat.")
    return got


def _safe_level(mp3_path: str, sure: bool = False) -> dict:
    """Checks a finished file against the safe-level limits and, only when it breaks one, turns it down (tags kept).
    sure: a little lower than the peak limit, because turning down means encoding again, and that moves a peak by up to 0.3 dB."""
    lu, tp, smax = _loud_stats(mp3_path)
    out = {"lufs": lu, "true_peak": tp, "short_max": smax, "cut_db": 0.0}
    g, why = 0.0, []
    if lu is not None and lu > SAFE_LUFS_MAX:
        g = min(g, SAFE_LUFS_MAX - lu); why.append(f"{lu:.1f} LUFS")
    if tp is not None and tp > SAFE_TP_MAX:
        g = min(g, SAFE_TP_MAX - (0.3 if sure else 0.0) - tp); why.append(f"peaks {tp:.1f} dB")
    if smax is not None and smax > SAFE_SHORT_MAX:
        g = min(g, SAFE_SHORT_MAX - smax); why.append(f"loudest stretch {smax:.1f} LUFS")
    if g < -0.2:
        tmp_ = mp3_path + ".safe.mp3"
        try:
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mp3_path, "-map", "0:a", "-map_metadata", "0", "-id3v2_version", "3",
                            "-metadata", "encoded_by=MooNxShaDoOW's Beat Lab",   # (ffmpeg drops this one when it copies tags)
                            "-af", f"volume={g:.2f}dB", *MP3_ARGS, tmp_], check=True, capture_output=True)
            os.replace(tmp_, mp3_path)
            out["cut_db"] = round(g, 1)
            note = f"safe level: turned down {abs(g):.1f} dB ({', '.join(why)} - limits {SAFE_LUFS_MAX:.0f} LUFS, peaks {SAFE_TP_MAX:.0f} dB, loudest stretch {SAFE_SHORT_MAX:.0f} LUFS)"
            _FIXES.append(note)
            _REMIX_STAGE["safe"] = note
        except Exception as e:
            try:
                os.remove(tmp_)
            except OSError:
                pass
            _warn(f"safe-level check couldn't adjust the file ({str(e)[-60:]})")
    return out


DESMEAR_AF = ("asplit=2[l][h];[l]lowpass=f=5500,lowpass=f=5500[lo];"
              "[h]highpass=f=5500,highpass=f=5500,afftdn=nr=10:nf=-45:tn=1,deesser=i=0.35:m=0.5:f=0.5[hi];"
              "[lo][hi]amix=inputs=2:normalize=0")


def _pcm(path, sr=22050, seconds=None, ffmpeg=None):
    _stop_point()
    cmd = [ffmpeg or FFMPEG, "-v", "error", "-i", path] + (["-t", str(seconds)] if seconds else []) + ["-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, dtype=np.float32).copy(), sr

def _stft_mag(y, n=2048, hop=512):
    if len(y) < n:
        y = np.pad(y, (0, n - len(y)))
    w = np.hanning(n).astype(np.float32)
    idx = np.arange(0, len(y) - n + 1, hop)
    fr = np.stack([y[i:i + n] * w for i in idx], axis=1)
    return np.abs(np.fft.rfft(fr, axis=0)), np.fft.rfftfreq(n, 1.0)

def _band_energy(y, sr, lo, hi=None):
    S, f = _stft_mag(y, 2048, 1024); f = f * sr
    return float((S[(f >= lo) & (f < (hi or sr / 2))] ** 2).sum())


def _hiss(y, sr):
    S, f = _stft_mag(y, 2048, 1024); f = f * sr
    b = S[(f >= 5500) & (f < 11000)] + 1e-10
    e = b.mean(axis=0); b = b[:, e >= np.median(e)] if (e >= np.median(e)).any() else b
    return float(np.mean(np.exp(np.mean(np.log(b), axis=0)) / np.mean(b, axis=0)))

def _medfilt(a, k, axis):
    from numpy.lib.stride_tricks import sliding_window_view
    pad = [(0, 0)] * a.ndim; pad[axis] = (k // 2, k // 2)
    return np.median(sliding_window_view(np.pad(a, pad, mode="edge"), k, axis=axis), axis=-1)

def _tonal_share(y, sr, lo=250.0):
    """Harmonic-vs-percussive split by median filtering (Fitzgerald HPSS): share of energy that is tonal."""
    S, f = _stft_mag(y, 1024, 512)
    S = S[f * sr >= lo]   # above the kick / 808 tone: what's tonal up here is melody bleeding into the drums
    H = _medfilt(S, 17, 1); Pm = _medfilt(S, 17, 0)
    mh = (H > 2.0 * Pm); E = S ** 2
    return float(E[mh].sum() / (E.sum() + 1e-12))

GLITCH_DROP_DB, GLITCH_JUMP_MAD = 30, 7   # calibrated: a human-made beat scores 0


def _instrument_quality(raw_wav: str, drums_w: str, bass_w: str, other_w: str) -> dict:
    """The Engineer listens to EACH instrument after the split - separation quality differs per instrument:
    bass: sound above 450 Hz = other instruments bleeding in; drums: tonal (pitched) share = melody bleeding in;
    melody: top-end hiss vs the original take = AI/separation smear. Fixes each weak one with its own tool."""
    out, lines = {}, []
    yb, sr_ = _pcm(bass_w, 22050, 120)
    yr, _ = _pcm(raw_wav, 22050, 120)
    # bleed = the bass stem's sound above 450 Hz, compared with the take's own sound up there
    out["bass_bleed"] = _band_energy(yb, sr_, 450.0) / (_band_energy(yr, sr_, 450.0) + 1e-12)
    yd, _ = _pcm(drums_w, 22050, 60)
    out["drum_tonal"] = _tonal_share(yd, sr_)
    ym, _ = _pcm(other_w, 22050, 120)
    out["melody_hiss"], out["take_hiss"] = _hiss(ym, sr_), _hiss(yr, sr_)
    # bass: bleed above 450 Hz -> clean it (before the 808 harmonics are added on purpose)
    if out["bass_bleed"] > 0.08:
        tmp = bass_w[:-4] + "_clean.wav"
        # gentle (one-pole) roll-off: removes the bleed, keeps the 808's knock / the bass guitar's string definition
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", bass_w, "-af", "lowpass=f=900:p=1", tmp], check=True, capture_output=True)
        os.replace(tmp, bass_w)
        lines.append(f"bass - carries {out['bass_bleed'] * 100:.0f}% of the take's sound above 450 Hz (other instruments bleeding in) "
                     "-> gently rolled off above 900 Hz (keeps its knock)")
    else:
        lines.append(f"bass - clean ({out['bass_bleed'] * 100:.1f}% of the take's sound above 450 Hz)")
    # drums: melody bleeding into the drum stem -> keep the hits, turn the tonal bleed down
    # drums: reported only - a gate/expander would choke the hits' tails (MooNxShaDoOW: no choked instruments)
    lines.append(f"drums - {out['drum_tonal'] * 100:.0f}% tonal sound above 250 Hz"
                 + (" (some melody bleed - left untouched, gating would choke the hits)" if out["drum_tonal"] > 0.55 else " (clean hits)"))
    out["melody_smear"] = out["melody_hiss"] > max(0.22, out["take_hiss"] * 1.25)
    lines.append(f"melody - top-end hiss {out['melody_hiss']:.2f} vs the take's {out['take_hiss']:.2f}"
                 + (" -> de-smear" if out["melody_smear"] else " (clean)"))
    _STAGE["instr_quality"] = lines
    return out


def _desmear(path: str) -> None:
    """AI 'smear' = metallic hiss/ringing in the melody's top end. Clean ONLY the melody's band above 5.5 kHz
    (noise tracking + de-harsh); everything below, and the drums' crisp hats, stay untouched."""
    tmp = path[:-4] + "_ds.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-filter_complex", DESMEAR_AF, "-c:a", "pcm_f32le", tmp],
                   check=True, capture_output=True)
    os.replace(tmp, path)


def _punch_layer(drums_w: str, bpm: float) -> int:
    """Real-drum punch under the AI drums: a short beater click on every clear kick and a crack on every clear
    snare, synthesised here (no samples needed), placed exactly on the AI's own hits. Returns hits reinforced."""
    y, sr = sf.read(drums_w, dtype="float32", always_2d=True)
    m = y.mean(axis=1)
    hop = 256
    n = len(m) // hop
    if n < 50:
        return 0
    F = np.abs(np.fft.rfft(m[:n * hop].reshape(n, hop) * np.hanning(hop), axis=1))
    fr = np.fft.rfftfreq(hop, 1 / sr)
    def onsets(lo, hi, min_gap):
        e = np.log1p(F[:, (fr >= lo) & (fr < hi)].sum(1) * 100)
        d = np.maximum(0, np.diff(e, prepend=e[0]))
        thr = d.mean() + 3.5 * d.std()   # only clear, confident hits
        out, last = [], -10 ** 9
        for i in np.where(d > thr)[0]:
            if i - last >= min_gap:
                out.append(i)
                last = i
        return out
    beat = 60.0 / float(bpm or 120)
    kicks = onsets(0, 150, int(0.45 * beat * sr / hop))
    snares = [i for i in onsets(1500, 5000, int(1.6 * beat * sr / hop))   # backbeat spacing
              if all(abs(i - k) > int(0.04 * sr / hop) for k in kicks)]   # not a kick's own click
    rng = np.random.default_rng(3)
    t_c = np.arange(int(0.010 * sr)) / sr
    click = (np.sin(2 * np.pi * 2600 * t_c) * 0.6 + rng.standard_normal(len(t_c)) * 0.4) * np.exp(-t_c / 0.0022)
    t_s = np.arange(int(0.12 * sr)) / sr
    crack = rng.standard_normal(len(t_s)) * np.exp(-t_s / 0.035) + 0.5 * np.sin(2 * np.pi * 200 * t_s) * np.exp(-t_s / 0.025)
    crack = np.convolve(crack, np.ones(3) / 3, mode="same")   # take the fizz off the top
    pk = np.max(np.abs(m)) + 1e-9
    def lay(idx, sample, rel):
        k = 0
        for i in idx:
            s0 = i * hop
            seg = np.abs(m[s0:s0 + int(0.03 * sr)])
            if not len(seg):
                continue
            g = rel * float(seg.max()) / (np.abs(sample).max() + 1e-9)
            e = min(len(y), s0 + len(sample))
            y[s0:e] += (sample[:e - s0] * g)[:, None]
            k += 1
        return k
    nk = lay(kicks, click, 0.22)
    ns = lay(snares, crack, 0.18)
    sf.write(drums_w, y, sr, subtype="FLOAT")   # float stem: the master limits peaks
    return nk + ns


def _shift_cents(path: str, cents: float) -> None:
    r = 2 ** (cents / 1200.0)
    sr_ = int(sf.info(path).samplerate)
    tmp = path[:-4] + "_tune.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-af", f"asetrate={sr_ * r:.3f},aresample={sr_},atempo={1 / r:.6f}",
                    "-c:a", "pcm_f32le", tmp], check=True, capture_output=True)
    os.replace(tmp, path)


def _tune_bass(bass_w: str, melody_w: str):
    """808 in tune WITH THE MELODY: AI bass often sits a little off the chords' tuning, which reads as mud.
    A song may be off concert pitch as a whole (fine) - only the bass-vs-melody difference is corrected."""
    b = _tc.tuning_cents(bass_w, 50, 400, FFMPEG)   # the 808's harmonics carry the same tuning, with finer resolution
    m = _tc.tuning_cents(melody_w, 200, 2000, FFMPEG)
    if b is None or m is None:
        return None
    diff = (b - m + 50) % 100 - 50
    if abs(diff) <= 15:
        return None
    keep = bass_w[:-4] + "_pretune.wav"
    shutil.copyfile(bass_w, keep)
    try:
        _shift_cents(bass_w, -max(-40.0, min(40.0, diff)))
        b2 = _tc.tuning_cents(bass_w, 50, 400, FFMPEG)
        after = abs((b2 - m + 50) % 100 - 50) if b2 is not None else 99
        if 8 < after < abs(diff) - 5:   # closer but not there yet -> one more, smaller step
            rest = (b2 - m + 50) % 100 - 50
            _shift_cents(bass_w, -rest)
            b3 = _tc.tuning_cents(bass_w, 50, 400, FFMPEG)
            after = abs((b3 - m + 50) % 100 - 50) if b3 is not None else 99
        if after >= abs(diff) - 5:   # not clearly closer to the melody -> put the original back (do no harm)
            os.replace(keep, bass_w)
            return None
        return round(diff, 1)
    finally:
        if os.path.exists(keep):
            os.remove(keep)


SAT_808 = ("[0:a]asplit=2[d][w];[w]volume=14dB,asoftclip=type=tanh,volume=-14dB,"
           "highpass=f=140,highpass=f=140,lowpass=f=1600,volume=8dB[h];[d][h]amix=inputs=2:normalize=0")


def _saturate_808(bass_w: str) -> None:
    """Phones can't play sub-bass: blend in the 808's own harmonics (140 Hz-1.6 kHz, parallel tanh saturation)
    so the bass line is heard on small speakers. The sub itself stays clean."""
    tmp = bass_w[:-4] + "_sat.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", bass_w, "-filter_complex", SAT_808, "-c:a", "pcm_f32le", tmp],
                   check=True, capture_output=True)
    os.replace(tmp, bass_w)


# Version 43: how high the bass may sound in the master, Hz. The chains cut every bass at 210-280 Hz: right for the sub under an 808, but it took the strings,
# the growl and the fingers from every other bass, and from the 808 the harmonics blended in above for phones.
BASS_TOP = {"808": 1000}
BASS_TOP_REST = 3500


def _bass_top(S) -> int:
    """This beat's bass top, or 0: a beat of version 42 or older keeps the master it was made with."""
    if ((getattr(S, "replay", None) or {}).get("variety") or 1) < 43:
        return 0
    return BASS_TOP.get(S.inst.get("bass"), BASS_TOP_REST)


def _gentle(fc: str) -> str:
    """Version 49: the compressors on the groups hold back. Squeezed hard, the instruments blur into each other; held against real instrumentals of
    four genres, 8 of 12 finished beats came nearer with this and 3 went farther. The limiter at the end stays as it is."""
    return re.sub(r"acompressor=threshold=(-?[\d.]+)dB:ratio=[\d.]+", lambda m: f"acompressor=threshold={float(m[1]) + 4:g}dB:ratio=1.8", fc)


def _open_bass(fc: str, top: int) -> str:
    return re.sub(r"(\[1:a\][^;]*?lowpass=f=)\d+", rf"\g<1>{int(top)}", fc, count=1) if top else fc


def _fx_pick(seed) -> set:
    """Which DJ touches this beat gets (23 Dec: every beat had all of them, the same way): none to two."""
    r_ = random.Random(f"{seed or 1}:touches")
    return set(r_.sample(("intro", "outro", "impact"), r_.choice((0, 1, 1, 2))))


def _hat_rolls(drums_w: str, secs: list, bpm: float) -> int:
    """Trap hat roll in the 2-beat drum drop before each hook: 16ths speeding up to 32nds, getting louder,
    landing on the hook's first beat. Synthesised (bright, short noise hits), matched to the beat's own hats."""
    y, sr = sf.read(drums_w, dtype="float32", always_2d=True)
    beat = 60.0 / float(bpm)
    rng = np.random.default_rng(11)
    L = int(0.03 * sr)
    t_ = np.arange(L) / sr
    hat = rng.standard_normal(L) * np.exp(-t_ / 0.006)
    hat = hat - np.convolve(hat, np.ones(6) / 6, mode="same")   # keep only the sizzle (high-pass)
    hat /= np.abs(hat).max() + 1e-9
    F = np.fft.rfft(y.mean(axis=1))
    fr = np.fft.rfftfreq(len(y), 1 / sr)
    hi = np.fft.irfft(F * (fr > 7000), n=len(y))
    done = 0
    for a, _b in secs:
        g0 = int((a - 2 * beat) * sr)
        if g0 <= int(4 * beat * sr):
            continue
        ref = hi[g0 - int(4 * beat * sr):g0]
        lvl = float(np.percentile(np.abs(ref), 99.5)) if len(ref) else 0.0
        if lvl <= 1e-4:
            continue   # no hats in this beat -> no roll
        steps = [i * beat / 4 for i in range(4)] + [beat + i * beat / 8 for i in range(8)]
        for j, st in enumerate(steps):
            s0 = g0 + int(st * sr)
            e = min(len(y), s0 + L)
            g = lvl * (0.45 + 0.55 * j / (len(steps) - 1))
            y[s0:e] += (hat[:e - s0] * g)[:, None]
        done += 1
    if done:
        sf.write(drums_w, y, sr, subtype="FLOAT")   # float stem: no need to turn it down, the master limits peaks
    return done


_RELEASE_CURVE_SEED = [12.4, 11.2, 10.7, 7.5, 9.1, 7.4, 5.7, 4.1, 1.8, 0.3, -1.8, -2.8, -4.9, -6.8, -7.3, -9.0, -9.4, -11.3, -15.6]
# ^ median third-octave tone shape (160 Hz-10 kHz) of 14 real releases MooNxShaDoOW linked (measured 2026-12-15)
_CUR_GENRE = {"name": ""}   # the genre of the take being made (for the genre's own tone target)
_RELEASE_SPREAD = [3.2, 5.1, 2.7, 4.8, 2.3, 3.6, 2.4, 1.9, 2.5, 2.1, 1.5, 2.4, 2.2, 3.1, 4.4, 2.9, 2.6, 2.3, 1.9]
# ^ how much those releases differ per band (interquartile range, dB): inside it, a mix is 'like a release'.
RELEASE_CURVES_FILE = os.path.join(LOG_DIR, "release_curves.json")


def _release_curve() -> np.ndarray:
    """Target tone shape: the genre's own reference songs when the library has them; otherwise the measured seed
    (counts as 5 songs) + every release linked since."""
    if _STAGE.get("song_curve"):   # 22 Dec: a beat like a song is mastered toward THAT song's tone, not the genre's
        return np.array(_STAGE["song_curve"], dtype=float)
    g_refs = [r["curve"] for r in _good(_genre_lib().get(_CUR_GENRE.get("name") or "")) if r.get("curve")]
    if len(g_refs) >= 2:
        return np.median(np.array(g_refs, dtype=float), axis=0)
    rows = [_RELEASE_CURVE_SEED] * 5
    try:
        if os.path.exists(RELEASE_CURVES_FILE):
            rows += [v["curve"] for v in _json.load(open(RELEASE_CURVES_FILE, encoding="utf-8")).values()]
    except Exception:
        pass
    return np.median(np.array(rows, dtype=float), axis=0)


def _release_eq(mix_wav: str, g_low: float = 0.0, g_high: float = 0.0, mids_only: bool = False) -> str:
    """Mastering-engineer move: compare the mix's tone shape with typical releases and nudge only the bands that sit
    clearly outside the spread real releases have (per band), at most +-2 dB. Returns an ffmpeg filter or ''."""
    c = _tc.spectral_curve(mix_wav, FFMPEG)
    if not c:
        return ""
    dev = np.array(c) - _release_curve()
    dev = np.convolve(np.pad(dev, 1, mode="edge"), np.ones(3) / 3, mode="valid")   # broad moves only
    corr = -np.sign(dev) * np.clip(np.abs(dev) - np.array(_RELEASE_SPREAD), 0, 2.0)   # only outside the normal spread
    fq = np.array(_tc.CURVE_BANDS)
    if g_high < 0 or _STAGE.get("desmear"):   # the top was just tamed (harsh/smear) -> never boost it back
        corr[fq >= 4000] = np.minimum(corr[fq >= 4000], 0)
    if g_high > 0:
        corr[fq >= 4000] = np.maximum(corr[fq >= 4000], 0)
    if g_low < 0:                             # never fight the bass decision either
        corr[fq <= 250] = np.minimum(corr[fq <= 250], 0)
    if g_low > 0:
        corr[fq <= 250] = np.maximum(corr[fq <= 250], 0)
    if mids_only:   # with a link its tone leads the lows/highs; the mids' clarity still aims at release level
        corr[(fq < 250) | (fq > 4000)] = 0
    if np.abs(corr).max() < 0.5:
        return ""
    ents = ["entry(0,0)", "entry(120,0)"] + [f"entry({f},{g:.2f})" for f, g in zip(_tc.CURVE_BANDS, corr)] + ["entry(14000,0)", "entry(24000,0)"]
    _STAGE["release_eq"] = {f: round(float(g), 1) for f, g in zip(_tc.CURVE_BANDS, corr) if abs(g) >= 0.5}
    return "firequalizer=gain_entry='" + ";".join(ents) + "'"


def _apply_stem_tone(drums_w, bass_w, other_w, g_low, g_high, melody_high=None, drums_high=None):
    jobs = {bass_w: f"bass=g={g_low:.1f}:f=110:w=0.7",
            other_w: f"treble=g={g_high if melody_high is None else melody_high:.1f}:f=6000:w=0.6",   # lows are the bass's job
            drums_w: f"treble=g={g_high if drums_high is None else drums_high:.1f}:f=6000:w=0.6"}
    for path, af in jobs.items():
        tmp = path[:-4] + "_tone.wav"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-af", af, "-c:a", "pcm_f32le", tmp], check=True, capture_output=True)
        os.replace(tmp, path)

def _stemless_master(raw_wav: str, mp3_out: str, meta_args: list, hooks=None, bpm: float = 0.0, tone=None) -> None:
    """Master the take AS ONE MIX - no stem separation (separation leaves faint metallic artifacts = 'smear').
    Transparent: no EQ across the instruments (MooNxShaDoOW's rule - tone moves are per instrument); hook lift (level
    automation sized to the take, checked after the master), the DJ's intro swell, pre-hook dip and sub impact (level moves
    and a sub hit - nothing filtered, no noise), mono bass below 120 Hz, width sized to the target, loudness and peaks."""
    eq = ""   # transparent: no EQ across the whole mix - a tone move would hit every instrument at once
    if tone and (abs(tone[0]) >= 0.5 or abs(tone[1]) >= 0.5):
        _STAGE["stemless_tone_skipped"] = (round(tone[0], 1), round(tone[1], 1))
    bus = ""
    work = tempfile.mkdtemp(prefix="stemless_")
    src = raw_wav
    try:
        if hooks and bpm:
            secs, _ = _hook_sections(hooks[0], hooks[1], bpm, float(sf.info(raw_wav).duration))
            # no stem arrangement lift here, so the level automation carries the lift: sized from the take's OWN lift so
            # the hooks land HOOK_LIFT_TARGET dB over the verses (a fixed -3 dB fell short when the take's hooks were quiet)
            vg = min(0.70, _ADAPT.get("verse_gain", 0.76))
            try:
                nat = _natural_lift(raw_wav, hooks, bpm)
                if nat is not None:
                    need = float(_mix_profile().get("lift", HOOK_LIFT_TARGET)) - nat
                    vg = float(np.clip(10 ** (-need / 20.0), VERSE_GAIN_MIN, VERSE_GAIN_MAX))
                    if "verse_gain" in _ADAPT:   # the team review / lessons asked for lower verses: that still wins
                        vg = max(VERSE_GAIN_MIN, min(vg, float(_ADAPT["verse_gain"])))
                    _STAGE["lift_plan"] = {"take_db": round(nat, 1), "verse_db": float(round(20 * np.log10(vg), 1))}
            except Exception:
                pass
            bus = _hook_bus_gain(secs, vg)
            _STAGE["bus_env"] = bus
            try:   # the DJ's transitions, ADDED on top (riser, sub impact) - nothing in the take is filtered
                src = os.path.join(work, "take_fx.wav")
                shutil.copyfile(raw_wav, src)
                fx = _dj_adds(src, secs, 240.0 / float(bpm))
                if fx:
                    _STAGE["dj_fx"] = fx
            except Exception as e:
                src = raw_wav
                _warn(f"transitions skipped ({str(e)[-60:]})")
        fc = f"[0:a]highpass=f=28,{eq}loudnorm=I=-10.5:TP=-0.8:LRA=7,alimiter=limit=0.86:level=false[out]"
        _two_pass_master(fc, [src], mp3_out, meta_args, work, bus)
        _safe_level(mp3_out)
        if hooks and bpm and bus:
            try:   # CHECK the lift on the finished master: the limiter squeezes the louder hooks and eats some of it
                got = _natural_lift(mp3_out, hooks, bpm)
                lt_ = float(_mix_profile().get("lift", HOOK_LIFT_TARGET))
                if got is not None and got < lt_ - 0.5 and vg > VERSE_GAIN_MIN + 0.01:
                    vg2 = float(max(VERSE_GAIN_MIN, vg * 10 ** (-(lt_ - got) / 20.0)))
                    fixes_ = list(_FIXES)
                    _two_pass_master(fc, [src], mp3_out, meta_args, work, _hook_bus_gain(secs, vg2))
                    _STAGE["bus_env"] = _hook_bus_gain(secs, vg2)
                    got2 = _natural_lift(mp3_out, hooks, bpm)
                    _FIXES[:] = list(dict.fromkeys(fixes_ + list(_FIXES)))
                    lp = _STAGE.setdefault("lift_plan", {})
                    lp.update(first_db=round(got, 1), verse_db=float(round(20 * np.log10(vg2), 1)),
                              after_db=None if got2 is None else round(got2, 1))
                elif got is not None:
                    _STAGE.setdefault("lift_plan", {})["after_db"] = round(got, 1)
            except Exception as e:
                _warn(f"lift check skipped ({str(e)[-60:]})")
        _STAGE["stemless"] = True
    finally:
        shutil.rmtree(work, ignore_errors=True)


# ADAPTIVE MIX: different genres need different finishing - per family (a genre can override). side = max side lift
# (mids, air); lift = dB the hooks rise over the verses; build = what leads into a hook ('riser' = noise sweep, right
# for dance drops; 'dip' = the last beat ducks; '' = nothing); impact = a sub hit on the hook's first beat; lufs = the
# loudness target (the gentle master may settle up to 1.5 dB under it to keep clarity).
MIX_PROFILE = {"pop": dict(side=(1.25, 1.30), lift=3.5, build="dip",   impact=True,  lufs=-10.5), 
    "hiphop":      dict(side=(1.15, 1.20), lift=3.5, build="dip",   impact=True,  lufs=-11.0),
    "rock":        dict(side=(1.20, 1.25), lift=3.0, build="dip",   impact=False, lufs=-11.0),
    "rnb":         dict(side=(1.15, 1.20), lift=2.5, build="dip",   impact=False, lufs=-12.0),
    "jazz":        dict(side=(1.10, 1.15), lift=2.0, build="",      impact=False, lufs=-13.0),
}
MIX_GENRE = {   # genres that finish differently from their family
    "lo-fi": dict(lift=2.0, build="", impact=False, lufs=-12.5),
    "drill": dict(impact=True), "trap": dict(impact=True, lufs=-9.5),   # trap releases sit near -8 LUFS (his references)
}
MIX_DEFAULT = dict(side=(1.15, 1.20), lift=3.5, build="dip", impact=True, lufs=-11.0)


def _mix_profile(genre: str = "") -> dict:
    """The finishing settings for this genre (family profile + the genre's own overrides)."""
    g = genre or _CUR_GENRE.get("name") or ""
    p = dict(MIX_DEFAULT)
    p.update(MIX_PROFILE.get(_gs_fam(g), {}))
    p.update(MIX_GENRE.get(g, {}))
    try:   # MooNxShaDoOW 17 Dec: follow the references - the loudness target is the genre's reference median, kept between
        lu_ = (_comp.ref_targets(g) or {}).get("lufs") if _comp is not None else None   # -12.5 and -9.5 LUFS (clean)
        if lu_ is not None:
            p["lufs"] = round(max(-12.5, min(SAFE_LUFS_MAX, float(lu_))), 1)   # never hotter than the safe limit
    except Exception:
        pass
    p["genre"] = g
    return p


MASTER_SIDE_MID_MAX = 1.15           # at most +15% side level in the mids (more = echoey, smeared, instruments out of place)
MASTER_SIDE_AIR_MAX = 1.20           # at most +20% in the air above 6 kHz
MEL_VERSE_MIN = 0.55                 # the melody stem in the verses: never below -5 dB...
MEL_VERSE_MIN_MELODIC = 0.70         # ...and never below -3 dB where the lead instruments carry the genre
MELODIC_FAMILIES = {"jazz"}   # the studio's genres where the lead instruments carry the genre
STEM_BUS_VERSE_MIN = 0.89            # stems already arranged: the bus adds at most -1 dB to the verses
MASTER_WIDE_OVER = 0.08              # a take this much WIDER than the target gets its side gently pulled in...
MASTER_SIDE_MIN = 0.82               # ...to at most -18% side level (focus, less echo - still stereo)
REMIX_MEL_WIDTH = 0.38               # a remix's melody bed narrower than this is widened (on its own) toward it


HOOK_LIFT_TARGET = 3.5                 # dB the hooks should stand over the verses (the team wants +3 or more)
VERSE_GAIN_MIN, VERSE_GAIN_MAX = 0.56, 0.92   # verses -5 dB at most (they must stay alive), -0.7 dB at least


def _natural_lift(wav: str, hooks, bpm: float):
    """How much louder the take's hooks already are than its verses (dB) - the checker's own measurement."""
    y = _tc._decode_mono(wav, FFMPEG, 11025)
    sec = 11025
    env = np.array([np.sqrt(np.mean(y[i:i + sec] ** 2) + 1e-12) for i in range(0, len(y) - sec, sec)])
    if len(env) < 20:
        return None
    db = 20 * np.log10(env + 1e-9)
    intro = int(np.argmax(db > np.percentile(db, 90) - 6))
    bar = 240.0 / int(bpm)
    hl = int((16 if bar < 2 else 8) * bar)
    mask = np.zeros(len(db), bool)
    for h in hooks:
        mask[int(h):int(h) + hl] = True
    verse = np.zeros(len(db), bool)
    verse[intro:] = True
    verse &= ~mask
    if not mask.any() or not verse.any():
        return None
    return float(np.mean(db[mask]) - np.mean(db[verse]))


def _dj_adds(mix_wav: str, secs: list, bar: float) -> list:
    """Transitions for a take mastered as one mix - LEVEL moves and a sub hit only, no added noise and no filter:
    an intro swell (the first bars rise from -9 dB), a pre-hook dip (the last beat before each hook ducks -5 dB, then
    the hook lands at full level) and a sub impact on each hook's first beat. The old white-noise riser is gone: the
    listening model heard it as smear (khaleeji 12/15: clarity 0.92 -> 0.56 exactly where the risers played)."""
    y, sr = sf.read(mix_wav, dtype="float32", always_2d=True)
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    n, done = len(y), []
    rms = float(np.sqrt(np.mean(y ** 2))) + 1e-9
    beat = bar / 4.0
    h1 = min(a for a, _ in secs) if secs else 0.0
    T = int(min(4 * bar, max(0.0, h1 - bar)) * sr)   # intro swell
    if T > int(2 * sr) and not _ADAPT.get("clean_fx"):
        g = (10 ** (np.linspace(-9.0, 0.0, T) / 20.0)).astype(np.float32)[:, None]
        y[:T] *= g
        done.append("intro swell")
    prof = _mix_profile()
    build = "" if _ADAPT.get("clean_fx") else prof.get("build", "dip")
    if build == "riser":   # dance genres: a 2-bar noise sweep is part of the drop (felt more than heard)
        rng = np.random.default_rng(7)
        for a, _b in secs:
            L_ = int(2 * bar * sr)
            s0 = int(a * sr) - L_
            if s0 < 0 or s0 + L_ > n:
                continue
            noise = rng.standard_normal((L_, 2)).astype(np.float32)
            dark = noise.copy()
            for _ in range(3):
                c_ = np.cumsum(np.pad(dark, ((40, 0), (0, 0))), axis=0)
                dark = (c_[40:] - c_[:-40]) / 40
            dark *= np.sqrt(np.mean(noise ** 2)) / (np.sqrt(np.mean(dark ** 2)) + 1e-9)
            ramp = np.linspace(0, 1, L_, dtype=np.float32)[:, None]
            r = (dark * (1 - ramp) + noise * ramp) * ramp ** 2.5
            r *= 0.06 * rms / (np.sqrt(np.mean(r ** 2)) + 1e-9)
            f_ = int(0.01 * sr)
            r[-f_:] *= np.linspace(1, 0, f_, dtype=np.float32)[:, None]
            y[s0:s0 + L_] += r
            done.append("riser")
    for a, _b in (secs if build == "dip" else []):   # pre-hook dip: the last beat before the hook
        e0 = int(a * sr)
        s0 = e0 - int(beat * sr)
        if s0 <= 0 or e0 > n:
            continue
        L_ = e0 - s0
        k = max(1, int(0.03 * sr))
        g = np.full(L_, 10 ** (-5.0 / 20.0), dtype=np.float32)
        g[:k] = np.linspace(1.0, g[k], k)          # 30 ms into the dip
        g[-k:] = np.linspace(g[-k - 1], 1.0, k)    # and back up right at the hook
        y[s0:e0] *= g[:, None]
        done.append("pre-hook dip")
    L = int(0.7 * sr)
    t = np.arange(L) / sr
    hit = (np.sin(2 * np.pi * np.cumsum(80 * np.exp(-t * 2.2) + 35) / sr) * np.exp(-t * 5.5)).astype(np.float32)
    hit *= 0.6 * rms / (np.sqrt(np.mean(hit[: int(0.2 * sr)] ** 2)) + 1e-9)
    for a, _b in (secs if prof.get("impact", True) else []):   # no sub hit in jazz, folk, acoustic, rock...
        s0 = int(a * sr)
        if s0 + L <= n:
            y[s0:s0 + L] += hit[:, None]
            done.append("impact")
    sf.write(mix_wav, y, sr, subtype="FLOAT")
    return sorted(set(done))


def stem_and_master(raw_wav: str, mp3_out: str, meta_args: list, save_stems_to: str = "", hooks=None, bpm: float = 0.0, tone=None):
    if _ADAPT.get("stemless"):
        try:
            _stemless_master(raw_wav, mp3_out, meta_args, hooks, bpm, tone)
            return True
        except Exception as e:
            _warn(f"stemless master failed ({str(e)[-80:]}), used the stem master")
    stem_dir = tempfile.mkdtemp(prefix="demucs_stems_")
    _TONE_ACTIVE.clear()
    if _TONE_REF.get("for") == raw_wav:
        _TONE_ACTIVE.update(_TONE_REF)
    try:
        stems = _split_6stems_or_4stems(raw_wav, stem_dir)
        drums_w, bass_w, other_w = stems["drums"], stems["bass"], stems["harmony_all"]
        mb_ = float(_STAGE.get("mel_boost_db") or 0.0)
        if mb_ > 0.1 and os.path.exists(other_w):   # the balance check found the lead instruments buried
            y_, sr_ = sf.read(other_w, dtype="float32", always_2d=True)
            sf.write(other_w, y_ * (10 ** (mb_ / 20.0)), sr_, subtype="FLOAT")
            _FIXES_PRE.append(f"raised the lead instruments (oud/strings - the melody part) {mb_:+.1f} dB - they were buried "
                              f"under the drums; drums and bass untouched")
        iq_ = {}
        if all(os.path.exists(p) for p in (drums_w, bass_w, other_w)) and not _ADAPT.get("composed"):
            try:   # each instrument's own quality, each fixed with its own tool
                iq_ = _instrument_quality(raw_wav, drums_w, bass_w, other_w)
            except Exception as e:
                _warn(f"per-instrument check skipped ({str(e)[-60:]})")
        if all(os.path.exists(p) for p in (drums_w, bass_w, other_w)):
            tags_blob = " ".join(meta_args)
            is_hiphop = bool(re.search(r"(?i)\b(trap|drill|hip\s*hop|rap|808|plugg|rage|phonk|boom\s*bap|g-funk|reese|grime|jersey)\b", tags_blob))
            try:   # 808 in tune with the melody (a composed beat is in tune by construction)
                dt = None if _ADAPT.get("composed") else _tune_bass(bass_w, other_w)
                if dt:
                    _STAGE["bass_tune"] = dt
                    _FIXES_PRE.append(f"tuned the bass {-dt:+.0f} cents - it sat {abs(dt):.0f} cents {'sharp' if dt > 0 else 'flat'} of the melody")
            except Exception as e:
                _warn(f"bass tuning skipped ({str(e)[-60:]})")
            lib_ = _slib()
            genre_ = (_CUR_GENRE.get("name") or "").lower()
            use_lib = bool(lib_ and bpm and lib_.uses_samples(genre_) and not _ADAPT.get("clean_fx") and not _ADAPT.get("composed"))
            var_ = None
            if use_lib:
                try:   # one variant per beat: every take and re-master of this beat uses the same kit + 808
                    var_ = _SLIB.get("variant")
                    if not var_ or var_.get("genre") != genre_:
                        var_ = dict(lib_.next_variant(genre_), genre=genre_)
                        _SLIB["variant"] = var_
                    _STAGE["sample_variant"] = var_["label"]
                except Exception as e:
                    _warn(f"variant pick skipped ({str(e)[-60:]})")
            if use_lib:
                try:   # MooNxShaDoOW's signature 808 under the AI bass line - in the song's own tuning, glides left to the AI
                    cents_ = _tc.tuning_cents(other_w, 200, 2000, FFMPEG) or 0.0
                    r8 = _sl.layer_808(lib_, bass_w, float(bpm), genre_, float(cents_), var_)
                    if r8.get("notes"):
                        _STAGE["sample_808"] = r8
                        _FIXES_PRE.append(f"signature 808 ('{r8['flavour']}') played under {r8['notes']} clear bass notes, in tune "
                                          f"with the melody - slides left to the AI")
                    elif r8.get("skipped"):
                        _STAGE["sample_808_skipped"] = r8["skipped"]
                except Exception as e:
                    _warn(f"signature 808 skipped ({str(e)[-80:]})")
            top_ = int(_ADAPT.get("bass_top") or 0)
            if is_hiphop and not _ADAPT.get("clean_fx") and top_ in (0, BASS_TOP["808"]):   # (any other bass has harmonics of its own, and now they are heard)
                try:
                    _saturate_808(bass_w)
                    _STAGE["sat_808"] = True
                    _FIXES_PRE.append("808 harmonics blended in so the bass is heard on phone speakers")
                except Exception as e:
                    _warn(f"808 saturation skipped ({str(e)[-60:]})")
            try:
                if not _ADAPT.get("composed") and _dereverb_melody(other_w):
                    _STAGE["dereverb"] = True
                    _FIXES_PRE.append(f"pulled the melody's reverb tails back ({int(SEP_DRY_MIX * 100)}% dry) - instruments in place, less echo; drums and bass untouched")
            except Exception as e:
                _warn(f"reverb remover skipped ({str(e)[-60:]})")
            harsh = bool(tone and tone[1] <= -1.5)   # raw take came out over-bright = AI smear in the top end
            smear = (harsh or bool(_ADAPT.get("desmear")) or bool(iq_.get("melody_smear"))) and not _ADAPT.get("composed")
            if smear:
                try:
                    _desmear(other_w)
                    _STAGE["desmear"] = True
                    _FIXES_PRE.append("de-smeared the melody's top end (AI hiss/ringing above 5.5 kHz) - drums untouched")
                except Exception as e:
                    smear = False
                    _warn(f"de-smear skipped ({str(e)[-80:]})")
            t_low = (tone[0] if tone else 0.0) + _ADAPT.get("low_db", 0.0)    # lessons / team revisions, per instrument
            t_high = (tone[1] if tone else 0.0) + _ADAPT.get("high_db", 0.0)
            if abs(t_low) >= 0.5 or abs(t_high) >= 0.5:
                try:   # with the smear cleaned, the melody needs only half the treble cut (keeps its air)
                    d_high = min(0.0, t_high) if _ADAPT.get("composed") and _ADAPT.get("hats_stay") else t_high
                    _apply_stem_tone(drums_w, bass_w, other_w, t_low, t_high, melody_high=t_high * 0.5 if smear else None, drums_high=d_high)
                    _FIXES_PRE.append(f"tone per instrument: bass lows {t_low:+.1f} dB; melody highs "
                                      f"{(t_high * 0.5 if smear else t_high):+.1f} dB; drum highs {d_high:+.1f} dB (no EQ on the mix)")
                except Exception as e:
                    _warn(f"tone fix skipped ({str(e)[-80:]})")
            try:   # the release mid-range match: on the MELODY only (drums and bass keep their own sound)
                req_ = _release_eq(raw_wav, t_low, t_high, mids_only=True)
                if req_:
                    tmp_ = other_w[:-4] + "_rel.wav"
                    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", other_w, "-af", req_, "-c:a", "pcm_f32le", tmp_],
                                   check=True, capture_output=True)
                    os.replace(tmp_, other_w)
                    moves_ = ", ".join(f"{f / 1000:g}k {g:+.1f}" if f >= 1000 else f"{f} {g:+.1f}" for f, g in _STAGE["release_eq"].items())
                    _FIXES_PRE.append(f"melody's mids matched to typical releases ({moves_} dB) - drums and bass untouched")
            except Exception as e:
                _warn(f"release EQ skipped ({str(e)[-60:]})")
            if use_lib:
                try:   # MooNxShaDoOW's signature kick under the AI kicks, signature snare + real-sounding clap under the backbeat
                    rd_ = _sl.layer_drums(lib_, drums_w, float(bpm), genre_, var_)
                    if rd_:
                        _STAGE["sample_drums"] = rd_
                        _FIXES_PRE.append(f"signature kit '{rd_['kit']}' layered under {rd_['kicks']} kicks and {rd_['snares']} snares/claps")
                except Exception as e:
                    _warn(f"signature kit skipped ({str(e)[-80:]})")
            if _ADAPT.get("punch_layer") and bpm and not _ADAPT.get("clean_fx") and not _STAGE.get("sample_drums"):
                try:
                    nh = _punch_layer(drums_w, bpm)
                    if nh:
                        _STAGE["punch_layer"] = nh
                        _FIXES_PRE.append(f"layered a real-drum click/crack under {nh} kicks and snares for punch")
                except Exception as e:
                    _warn(f"punch layer skipped ({str(e)[-80:]})")
            if hooks and bpm:
                try:   # give the hooks their own feel (fuller/brighter/wider) + a drum drop right before each
                    if _ADAPT.get("composed"):   # the composer already arranged verses / hooks / drops
                        secs_a = _hook_sections(hooks[0], hooks[1], bpm, float(sf.info(raw_wav).duration))[0]
                    else:
                        secs_a = _arrange_hooks(FFMPEG, drums_w, bass_w, other_w, hooks[0], hooks[1], bpm, float(sf.info(raw_wav).duration))
                    fx = []
                    if not _ADAPT.get("no_fx"):
                        try:
                            _ADAPT["fx_pick"] = _fx_pick(_ADAPT.get("seed")) if _ADAPT.get("calm") and _ADAPT.get("dj") != "on" else None   # (his Mixer: DJ touches On = all of them)
                            fx = list(_dj_touches(bass_w, other_w, secs_a, 240.0 / float(bpm), float(hooks[0])) or [])
                        except Exception as e:
                            _warn(f"DJ touches skipped ({str(e)[-80:]})")
                    if _ADAPT.get("calm") and not _ADAPT.get("hat_rolls") and random.Random(f"{_ADAPT.get('seed') or 1}:roll").random() > 0.2:
                        _ADAPT["hat_rolls"] = "off"   # 23 Dec: the same made-up roll came before every hook of 8 genres - now 1 beat in 5
                    rolls_ = _ADAPT.get("hat_rolls")   # the Mixer: 'on' / 'off' / None = the genre decides (hip hop family: on)
                    try:   # hat rolls are their own setting - switching the DJ touches off doesn't take them away
                        if ((is_hiphop and rolls_ != "off") or rolls_ == "on") and not _ADAPT.get("clean_fx") \
                                and (not _ADAPT.get("no_fx") or rolls_ == "on") and _hat_rolls(drums_w, secs_a, float(bpm)):
                            fx.append("hat roll")
                    except Exception as e:
                        _warn(f"hat rolls skipped ({str(e)[-80:]})")
                    if fx:
                        _STAGE["dj_fx"] = fx
                except Exception as e:
                    _warn(f"hook arrangement skipped ({str(e)[-80:]})")
            if save_stems_to:
                os.makedirs(save_stems_to, exist_ok=True)
                shutil.copyfile(drums_w, os.path.join(save_stems_to, "drums.wav"))
                shutil.copyfile(bass_w, os.path.join(save_stems_to, "bass.wav"))
                shutil.copyfile(other_w, os.path.join(save_stems_to, "melody.wav"))
            is_oriental = bool(re.search(r"(?i)\b(oud|qanun|ney|darbuka|riqq|buzuq|mirwas|arabic|khaleeji|oriental|tarab|maqam)\b", tags_blob))
            is_trap = bool(re.search(r"(?i)\b(slavic|balalaika|domra|bayan|accordion|trap|drill|hip\s*hop|rap|808|g-funk|reese)\b", tags_blob))
            fc = ORIENTAL_TRAP_FC if (is_oriental and is_trap) else ORIENTAL_FC if is_oriental else TRAP_FC if is_trap else DEFAULT_FC
            fc = _punch(_open_bass(fc, top_))
            fc = _gentle(fc) if _ADAPT.get("gentle") else fc
            if _ADAPT.get("composed") and _ADAPT.get("free") is not None:
                try:
                    fc = _drums_free(fc, drums_w)
                except Exception as e:
                    _warn(f"the kit kept its compressor ({str(e)[-60:]})")
            if _rp is not None and bpm and not _ADAPT.get("composed") and not _ADAPT.get("no_tag"):
                try:   # MooNxShaDoOW's producer tag: ends where the beat drops in (the drums get 6+ dB louder on a bar line)
                    tg_, tgn_ = _rp.load_tag(os.path.join(STUDIO_DIR, "samples"))
                    if tg_ is not None:
                        dsr_ = sf.info(drums_w).samplerate
                        d_, _ = sf.read(drums_w, dtype="float32", always_2d=True)
                        te_ = _rp.drop_time(d_, dsr_, float(bpm), min_t=len(tg_) / 44100 + 0.3)
                        st_ = _rp.place_tag(other_w, tg_ if dsr_ == 44100 else _rp.load_tag(os.path.join(STUDIO_DIR, "samples"), dsr_)[0], te_ - 0.03)
                        if st_ is not None:
                            _STAGE["producer_tag"] = f"producer tag '{tgn_}' at {_mmss(st_)}, ending as the beat drops ({_mmss(te_)})"
                except Exception as e:
                    _warn(f"producer tag skipped ({str(e)[-60:]})")
            bus = ""
            if _ADAPT.get("composed") and _ADAPT.get("hook_secs") and not _ADAPT.get("calm"):   # (variety 16: the mix is already even)
                # composed beats: the stems carry the composer's section moves, but the stem compressors smooth them out -
                # the real hook boundaries (every hook, not just two) go on the bus AFTER compression, like the AI path
                smooth_ = _ADAPT.get("genre") in getattr(_comp, "SMOOTH_GENRES", ())
                # smooth genres (r&b / lo-fi): verses only ~1.4 dB under the hook, the level glides up over the last bar
                bus = _hook_bus_gain(_ADAPT["hook_secs"], 0.85 if smooth_ else PUNCHY_VERSE_BUS if _ADAPT.get("punchy_master") else COMPOSED_VERSE_BUS,
                                     rise=(240.0 / float(_ADAPT.get("bpm") or 90)) if smooth_ else 0.08)
            if hooks and bpm and not _ADAPT.get("composed"):
                secs, _ = _hook_sections(hooks[0], hooks[1], bpm, float(sf.info(raw_wav).duration))
                # the stems were ALREADY arranged (verses lighter, hooks fuller): only a light bus move on top, never a
                # second full duck - stacked, the lead instruments ended up ~-11 dB in the verses (a whisper)
                bus = _hook_bus_gain(secs, max(STEM_BUS_VERSE_MIN, float(_ADAPT.get("verse_gain", 0.76))))
            _two_pass_master(fc, [drums_w, bass_w, other_w], mp3_out, meta_args, stem_dir, bus)
            _ADAPT["master_cut"] = _safe_level(mp3_out).get("cut_db") or 0.0
            return True
    except Exception as e:
        _warn(f"stem mastering failed ({str(e)[-120:]}), used simple master")
    finally:
        shutil.rmtree(stem_dir, ignore_errors=True)
    subprocess.run([FFMPEG, "-y", "-i", raw_wav, "-af", f"highpass=f=30,loudnorm=I={CALM_LUFS if _ADAPT.get('calm') else -10.5}:TP=-2.0:LRA=7,alimiter=limit=0.79:level=false", *meta_args, *MP3_ARGS, mp3_out], check=True)
    _safe_level(mp3_out)
    return False

def _sidechain_vocal_master(vox_path: str, drm_path: str, bas_path: str, mel_path: str, out_mp3: str, dur: float, fade: float = 2.5,
                            vocal_gain_db: float = 0.0):
    # The vocal now really ducks the melody bed (sidechaincompress keyed by the vocal).
    # WIDTH, per instrument: only the melody bed is widened (sized from its own width); vocal, drums and bass stay centred.
    wide = ""
    try:
        w_m = float(_tc.mix_profile(mel_path, FFMPEG).get("width") or 0.0)
        if 0.02 < w_m < REMIX_MEL_WIDTH:
            cap_ = min(1.5, _mix_profile(_SPEC_CTX.get("genre") or "").get("side", (1.15, 1.2))[0] + 0.15)
            slev = float(min(cap_, REMIX_MEL_WIDTH / w_m))   # gentle, per genre: more side = echoey, smeared AI artifacts
            wide = f",stereotools=mlev=1.0:slev={slev:.2f}"
            _REMIX_STAGE["widened"] = {"melody_width": round(w_m, 2), "side": round(slev, 2)}
    except Exception:
        pass
    def fc_(bass_w=1.08, kick_db=1.6):
        return (f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,highpass=f=100,equalizer=f=260:t=q:w=1.3:g=-2.0,"
                f"equalizer=f=3400:t=q:w=1.3:g=2.4,acompressor=threshold=-19dB:ratio=2.5:attack=6:release=65:makeup=2.0,volume={1.8 + float(vocal_gain_db):.1f}dB,asplit=2[v][vkey];"
                f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,equalizer=f=65:t=q:w=1.2:g={kick_db:.2f},acompressor=threshold=-15dB:ratio=2.6:attack=10:release=80:makeup=1.3[d];"
                "[2:a]aformat=sample_rates=44100:channel_layouts=stereo,highpass=f=35,lowpass=f=320,equalizer=f=75:t=q:w=1.2:g=1.6[b];"
                f"[3:a]aformat=sample_rates=44100:channel_layouts=stereo,equalizer=f=3100:t=q:w=1.4:g=-2.5{wide}[m0];"
                "[m0][vkey]sidechaincompress=threshold=0.05:ratio=2:attack=15:release=220:makeup=1[m];"   # gentler (18 Dec): it pressed the hooks flat
                f"[v][d][b][m]amix=inputs=4:weights=1.15 1.05 {bass_w:.3f} 0.95:normalize=0,alimiter=limit=0.97:level=false[out]")
    fc = fc_()
    # TWO passes (MooNxShaDoOW 18 Dec: 'flat energy' - the one-pass loudnorm rode the level and pressed the hooks down to the
    # verses: 0.7 dB of movement, 4 LU range). Pass 1: the mix as it is. Measure it. Pass 2: ONE fixed gain to the
    # target + a limiter that only catches peaks - the verse/hook contrast the arrangement built stays.
    work_ = tempfile.mkdtemp(prefix="remix_master_")
    mix_wav = os.path.join(work_, "mix_pass1.wav")
    try:
        subprocess.run([FFMPEG, "-y", "-v", "error", "-t", str(dur), "-i", vox_path, "-t", str(dur), "-i", drm_path, "-t", str(dur), "-i", bas_path,
                        "-t", str(dur), "-i", mel_path, "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_f32le", mix_wav],
                       check=True, capture_output=True)
        # the FINISHED remix's low end vs the genre's records (18 Dec: the backing was aimed, then the vocal on top + the
        # ducked melody left 10% bass in a boom bap remix, 37% in a drill one) - only the backing's bass + kick move
        lift_ = _remix_low_lift(mix_wav, _SPEC_CTX.get("genre") or "")
        if lift_.get("db", 0) >= 0.5:
            subprocess.run([FFMPEG, "-y", "-v", "error", "-t", str(dur), "-i", vox_path, "-t", str(dur), "-i", drm_path, "-t", str(dur), "-i", bas_path,
                            "-t", str(dur), "-i", mel_path, "-filter_complex", fc_(1.08 * 10 ** (lift_["db"] / 20), 1.6 + min(3.0, lift_["db"] / 2)),
                            "-map", "[out]", "-c:a", "pcm_f32le", mix_wav], check=True, capture_output=True)
            try:
                lift_["after"] = round(float(_tc.mix_profile(mix_wav, FFMPEG).get("bass") or 0), 3)
            except Exception:
                pass
            _REMIX_STAGE["low_end"] = lift_
        lu_, _ = _lufs_tp(mix_wav)
        gain_ = max(-8.0, min(14.0, REMIX_LUFS - lu_)) if lu_ is not None else 0.0
        # 19 Dec (Gin and Juice trap remix, -14.4 LUFS, 4 LU): the limiter at 0.75 squashed the bass-heavy mix toward
        # -10.5, the MP3's true peaks then broke -2 dB and the safe-level check turned the whole file down ~4 dB. Now:
        # at most ~4 dB of limiting, a 4x-oversampled limiter, its ceiling settled on the MP3's own true peak (not the
        # gain), then a careful catch-up to the -13.4 floor - kept only when louder AND under the peak limit.
        # 19 Dec, round 2 (N.W.A plugg -15.0 LUFS with 2.8 LU, Ms. Jackson -16.7): a big 808 / sub hits the peak limit long
        # before the music is loud (the loudness meter hardly counts the sub). Like a mastering engineer: the sub (under
        # 120 Hz) gets its OWN gentle limiter first, so it can't eat the headroom; then the 4x-oversampled limiter, its
        # ceiling settled at EVERY gain on the MP3's own true peak; then the catch-up to the floor, re-settled each step.
        pre_tp_ = None
        try:   # the peaks ABOVE the sub (it has its own limiter now): a boosted 808 no longer caps the whole remix's level
            e_ = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", mix_wav, "-af", "highpass=f=120:poles=2,ebur128=peak=true",
                                 "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
            pk_ = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e_)
            pre_tp_ = float(pk_[-1]) if pk_ else None
        except Exception:
            pre_tp_ = None
        if pre_tp_ is not None and lu_ is not None:
            gain_ = min(gain_, (SAFE_TP_MAX - 0.6) - pre_tp_ + 6.0)   # at most ~6 dB into the limiters
        ceil_ = [10 ** ((SAFE_TP_MAX - 0.6) / 20)]
        sub_ = 10 ** ((SAFE_TP_MAX - 5.0) / 20)                       # the sub's own peak limit (~-7 dBFS)

        def _render(g_):
            fc_m = (f"[0:a]volume={g_:.2f}dB,acrossover=split=120:order=4th[lo][hi];"
                    f"[lo]alimiter=limit={sub_:.4f}:attack=12:release=160:level=false:latency=1[lo2];"   # (latency=1, 24 Dec: the sub came 12 ms late)
                    # two stages at 4x (a slow one shaves the big peaks, a fast one the rest), back to 44.1 kHz, then a last
                    # fast limiter catches what the down-sampling brings back (bright, harsh highs) - like the composed beats.
                    # Without it each new MP3 peak pushed the ceiling down and the whole remix got quieter.
                    f"[lo2][hi]amix=inputs=2:normalize=0,aresample=176400,"
                    f"alimiter=limit={min(0.95, ceil_[0] * 1.12):.4f}:attack=10:release=180:level=false,"
                    f"alimiter=limit={ceil_[0]:.4f}:attack=3:release=60:level=false,aresample=44100,"
                    f"alimiter=limit={ceil_[0]:.4f}:attack=1:release=40:level=false,"
                    f"afade=t=out:st={max(0.0, float(dur) - fade):.2f}:d={fade:.2f}[out]")
            subprocess.run([FFMPEG, "-y", "-v", "error", "-i", mix_wav, "-filter_complex", fc_m, "-map", "[out]", *MP3_ARGS, out_mp3],
                           check=True, capture_output=True)
            return _lufs_tp(out_mp3)

        def _settled(g_):
            got, tp = _render(g_)
            for _ in range(4):   # the MP3 decode overshoots: settle the ceiling, not the gain
                if tp is None or tp <= SAFE_TP_MAX - 0.1 or ceil_[0] <= 0.45:
                    break
                ceil_[0] = max(0.45, ceil_[0] * 10 ** (-(tp - SAFE_TP_MAX + 0.25) / 20))
                got, tp = _render(g_)
            return got, tp

        got_, tp_ = _settled(gain_)
        g0_ = gain_
        for _ in range(4):   # under ~-11.5 LUFS: more gain, peaks re-settled each time, kept only if louder AND safe
            if got_ is None or tp_ is None or got_ >= -11.8 or gain_ - g0_ >= 5.0:
                break
            c_keep, g_try = ceil_[0], gain_ + min(2.0, -11.5 - got_, 5.0 - (gain_ - g0_))
            got2, tp2 = _settled(g_try)
            if got2 is None or tp2 is None or tp2 > SAFE_TP_MAX - 0.1 or got2 <= got_ + 0.1:
                ceil_[0] = c_keep
                got_, tp_ = _render(gain_)   # keep the last good master
                break
            _FIXES.append(f"remix level catch-up: {got_:.1f} -> {got2:.1f} LUFS (true peak {tp2:.1f})")
            gain_, got_, tp_ = g_try, got2, tp2
        _REMIX_STAGE["master"] = {"lufs_in": lu_, "gain_db": round(gain_, 2), "target": REMIX_LUFS,
                                  "lufs_out": got_, "true_peak": tp_, "ceiling": round(ceil_[0], 3)}
        _safe_level(out_mp3, sure=True)
    finally:
        shutil.rmtree(work_, ignore_errors=True)



def _remix_low_lift(mix_wav: str, genre: str) -> dict:
    """How much the remix's bass + kick should come up (dB, at most +6) so the finished mix's low end reaches the
    genre's reference records (their median, 4 points of slack). {} when it's already there or the genre is unknown."""
    g = (genre or "").strip().lower()
    try:
        T = float(((_comp.ref_targets(g) or {}) if _comp is not None and g else {}).get("bass") or 0)
        s_ = float(_tc.mix_profile(mix_wav, FFMPEG).get("bass") or 0)
    except Exception:
        return {}
    if T <= 0 or s_ <= 0.005 or s_ >= T - 0.06:
        return {}
    want = T - 0.04
    G = want * (1 - s_) / (s_ * (1 - want))
    db = float(min(6.0, 10 * np.log10(max(G, 1.0))))
    return {"genre": g, "before": round(s_, 3), "target": round(T, 3), "db": round(db, 2)}
