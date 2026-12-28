"""Record your voice over a beat: the takes, and the files made from them. Everything stays on this PC.

<beats>/My Voice/<beat>/Takes/Take 1.wav      the recording as it came from the microphone, never changed
<beats>/My Voice/<beat>/Takes/takes.json      where each take starts in the beat, and its sliders
<beats>/My Voice/<beat>/Take 1 - mix.mp3 ...  what Save makes: always a new file, the beat itself is only read

The page sends sound and numbers; names of files are made here. A recording is read as WAV and written again, so only sound reaches the disk."""
import io
import json
import os
import re
import subprocess
import threading
import time
import wave

import safe_files as SF

MAX_BYTES, MAX_SEC, MAX_TAKES = 110 * 1024 * 1024, 660, 200
LIMITS = {"shift": (-500.0, 500.0, 0.0), "volume": (-24.0, 24.0, 0.0)}   # ms (+ = later), dB
WHAT = {"voice": ".wav", "mix_mp3": ".mp3", "mix_wav": ".wav"}
LOCK = threading.Lock()
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class VoiceError(Exception):
    """A sentence for people."""


NO_BEAT = "That beat isn't there anymore."
NO_TAKE = "That recording isn't there anymore."
NO_SOUND = "Nothing was recorded. Check your microphone, then try again."
TOO_LONG = "That recording is too long. 11 minutes is the most."
MIX_BAD = "The files couldn't be made. Try again."
SAYS = (NO_BEAT, NO_TAKE, NO_SOUND, TOO_LONG, MIX_BAD)


def folder(beats: str, beat: str) -> str:
    """The beat's voice folder; the beat has to be an MP3 right in the beats folder."""
    n = str(beat or "")
    if n != os.path.basename(n) or re.search(r'[\\/:*?"<>|\x00-\x1f]', n) or not n.lower().endswith(".mp3") or not os.path.isfile(os.path.join(beats, n)):
        raise VoiceError(NO_BEAT)
    return os.path.join(beats, "My Voice", n[:-4].rstrip(". ") or "beat")


def _num(v, lo, hi, other):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return other
    return min(hi, max(lo, v)) if v == v else other


def _book(d: str) -> dict:
    b = SF.read(os.path.join(d, "Takes", "takes.json"), {})
    return b if isinstance(b, dict) and isinstance(b.get("takes"), dict) else {"takes": {}}


def _write(d: str, b: dict):
    SF.write(os.path.join(d, "Takes", "takes.json"), b)


def _wav(d: str, n) -> str:
    if not re.fullmatch(r"\d{1,4}", str(n)):
        raise VoiceError(NO_TAKE)
    return os.path.join(d, "Takes", "Take %d.wav" % int(n))


def takes(beats: str, beat: str) -> list:
    d = folder(beats, beat)
    b, out = _book(d)["takes"], []
    if not os.path.isdir(os.path.join(d, "Takes")):
        return out
    for f in os.listdir(os.path.join(d, "Takes")):
        m = re.fullmatch(r"Take (\d{1,4})\.wav", f)
        if m:
            t = b.get(m.group(1)) if isinstance(b.get(m.group(1)), dict) else {}
            out.append({"n": int(m.group(1)), "start": _num(t.get("start"), -30, 3600, 0.0), "secs": _num(t.get("secs"), 0, 3600, 0.0), **_sliders(t),
                        "ts": int(os.path.getmtime(os.path.join(d, "Takes", f)))})
    return sorted(out, key=lambda t: t["n"])


def _sliders(t: dict) -> dict:
    return {**{k: _num(t.get(k), *v) for k, v in LIMITS.items()}, "lowcut": t.get("lowcut") is True, "even": t.get("even") is True}


def add(beats: str, beat: str, data: bytes, start, sliders: dict) -> dict:
    """A new take. start = where in the beat its first sample belongs (seconds, below 0 = in the count-in)."""
    d = folder(beats, beat)
    if len(data) > MAX_BYTES:
        raise VoiceError(TOO_LONG)
    try:
        with wave.open(io.BytesIO(data)) as w:
            ch, width, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
            pcm = w.readframes(n)
    except (wave.Error, EOFError, RuntimeError, ValueError) as e:
        raise VoiceError(NO_SOUND) from e
    n = len(pcm) // max(1, ch * width)
    if ch != 1 or width not in (2, 3) or not 8000 <= rate <= 192000 or n < rate * 0.3 or not any(pcm):
        raise VoiceError(NO_SOUND)
    if n > rate * MAX_SEC:
        raise VoiceError(TOO_LONG)
    with LOCK:
        have = takes(beats, beat)
        if len(have) >= MAX_TAKES:
            raise VoiceError(MIX_BAD)
        os.makedirs(os.path.join(d, "Takes"), exist_ok=True)
        b = _book(d)
        k = max([t["n"] for t in have] + [int(x) for x in b["takes"] if x.isdigit()] + [0]) + 1   # a number is used once, also after a take was put away
        p = _wav(d, k)
        with wave.open(p + ".part", "wb") as w:
            w.setnchannels(1), w.setsampwidth(width), w.setframerate(rate)
            w.writeframes(pcm[:n * width])
        os.replace(p + ".part", p)
        b["takes"][str(k)] = {"start": _num(start, -30, 3600, 0.0), "secs": round(n / rate, 3), **_sliders(sliders or {})}
        _write(d, b)
    return next(t for t in takes(beats, beat) if t["n"] == k)


def take_file(beats: str, beat: str, n) -> str:
    p = _wav(folder(beats, beat), n)
    if not os.path.isfile(p):
        raise VoiceError(NO_TAKE)
    return p


def keep(beats: str, beat: str, n, sliders: dict):
    """The sliders of a take, as they are now."""
    d = folder(beats, beat)
    take_file(beats, beat, n)
    with LOCK:
        b = _book(d)
        t = b["takes"].get(str(int(n)))
        b["takes"][str(int(n))] = {**(t if isinstance(t, dict) else {}), **_sliders(sliders or {})}
        _write(d, b)


def put_away(beats: str, beat: str, n):
    """Out of the list, into Takes/Removed: a recording is never deleted here."""
    p = take_file(beats, beat, n)
    d = os.path.join(os.path.dirname(p), "Removed")
    os.makedirs(d, exist_ok=True)
    os.replace(p, os.path.join(d, "%s %s.wav" % (os.path.basename(p)[:-4], time.strftime("%Y%m%d_%H%M%S"))))


def _new(path: str) -> str:
    a, e = os.path.splitext(path)
    i = 2
    while os.path.exists(path):
        path, i = "%s (%d)%s" % (a, i, e), i + 1
    return path


def _rate(ffmpeg: str, path: str) -> int:
    r = subprocess.run([ffmpeg, "-hide_banner", "-i", path], capture_output=True, timeout=30, creationflags=NOWIN)
    m = re.search(rb"Audio:.*?(\d{4,6}) Hz", r.stderr)
    return int(m.group(1)) if m else 44100


def graph(take: dict, rate: int, what: list) -> str:
    """ffmpeg's filter: the voice moved to its place in the beat; both files are as long as the beat."""
    at = int(round((take["start"] + take["shift"] / 1000.0) * rate))
    v = ["[1:a]aresample=%d:resampler=swr" % rate, "aformat=sample_fmts=fltp:channel_layouts=stereo"]
    if take["lowcut"]:
        v.append("highpass=f=90")
    if take["even"]:
        v.append("acompressor=threshold=0.063:ratio=3:attack=10:release=200:knee=4:makeup=3")   # the same as the page's
    v.append("volume=%.2fdB" % take["volume"])
    v.append("atrim=start_sample=%d,asetpts=PTS-STARTPTS" % -at if at < 0 else "adelay=%dS:all=1" % at)
    mix = [w for w in what if w != "voice"]
    g = [",".join(v) + "[v]", "[0:a]aformat=sample_fmts=fltp:sample_rates=%d:channel_layouts=stereo[b]" % rate]
    b, v, both = "[b]", "[v]", "voice" in what and mix
    if both:
        g += ["[b]asplit=2[b0][b1]", "[v]asplit=2[v0][v1]"]
        b, v = "[b1]", "[v1]"
    add_ = "amix=inputs=2:duration=first:normalize=0"
    if "voice" in what:                                                       # (the silenced beat only gives the length)
        g += [("[b0]" if both else b) + "volume=0[z]", "[z]" + ("[v0]" if both else v) + add_ + ",alimiter=limit=0.97:level=0:latency=1,aformat=channel_layouts=mono[voice]"]
    if mix:
        g.append(b + v + add_ + ",volume=-3dB,alimiter=limit=0.95:level=0:latency=1" + ("[%s]" % mix[0] if len(mix) == 1 else ",asplit=2" + "".join("[%s]" % w for w in mix)))
    return ";".join(g)


def save(beats: str, beat: str, n, sliders: dict, what, ffmpeg: str) -> list:
    """The voice alone and / or the mix, as new files. Returns their names."""
    d = folder(beats, beat)
    src = take_file(beats, beat, n)
    what = [w for w in WHAT if w in (what if isinstance(what, list) else [])]
    if not what:
        raise VoiceError(MIX_BAD)
    keep(beats, beat, n, sliders)
    t = next(x for x in takes(beats, beat) if x["n"] == int(n))
    bp = os.path.join(beats, beat)
    cmd = [ffmpeg, "-hide_banner", "-v", "error", "-nostdin", "-y", "-i", bp, "-i", src, "-filter_complex", graph(t, _rate(ffmpeg, bp), what)]
    made = []
    try:
        for w in what:
            tmp = os.path.join(d, ".%s-%d.part%s" % (w, threading.get_ident(), WHAT[w]))
            made.append((w, tmp))
            title = "%s (Take %d)" % (os.path.splitext(beat)[0], int(n))
            cmd += ["-map", "[%s]" % w, "-map_metadata", "0", "-metadata", "title=" + title] + (["-c:a", "libmp3lame", "-b:a", "320k"] if w == "mix_mp3" else ["-c:a", "pcm_s24le"]) + [tmp]
        r = subprocess.run(cmd, capture_output=True, timeout=300, creationflags=NOWIN)
        if r.returncode or not all(os.path.isfile(p) and os.path.getsize(p) > 1000 for _w, p in made):
            print("voice mix:", r.stderr.decode("utf-8", "replace")[-600:], flush=True)
            raise VoiceError(MIX_BAD)
        out = []
        with LOCK:
            for w, p in made:
                q = _new(os.path.join(d, "Take %d - %s%s" % (int(n), "voice" if w == "voice" else "mix", WHAT[w])))
                os.replace(p, q)
                out.append(os.path.basename(q))
        return out
    except subprocess.TimeoutExpired as e:
        raise VoiceError(MIX_BAD) from e
    finally:
        for _w, p in made:
            if os.path.exists(p):
                os.remove(p)
