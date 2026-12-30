"""Pro export (23 Dec): a finished beat for a music program (FL Studio, Ableton, Logic, Cubase, Reaper...).
Writes the MIDI itself (no extra library), the 24-bit WAV stems and a short read-me. pro_export() in 07_beats drives it."""
import bisect
import os
import re
import struct
import subprocess
import time
import uuid

import numpy as np

SR = 44100
HEADROOM = 10 ** (-5 / 20)      # the studio's mix peaks at -1 dBFS; stems and mix leave here at -6 dBFS, all by the same amount
PPQ = 480
PART_LABEL = {"kick": "Kick", "snare": "Snare", "clap": "Clap", "hats": "Hats", "percussion": "Percussion", "crash": "Crash",
              "cowbell": "Cowbell", "scratches": "Scratches", "vocal chops": "Vocal chops", "bass": "Bass", "chords": "Chords",
              "lead": "Lead", "counter": "Counter melody", "pad": "Pad", "double": "Layer", "arp": "Arp", "vinyl": "Vinyl"}
ORDER = list(PART_LABEL)
GM_DRUM = {"kick": 36, "snare": 38, "clap": 39, "hat": 42, "ohat": 46, "rim": 37, "crash": 49, "cowbell": 56}
GM_HAND = {"tambourine": 54, "shaker": 70, "conga": 63, "bongos": 60, "darbuka": 60, "rim": 37}   # what plays "perc" in this beat
GM_TIME = {"shaker": 70, "tamb": 54}                                          # a timekeeper that isn't a hat
SCRATCH, SCRATCH_S = 29, 0.45                                                 # the drum map's scratch, on a track of its own
BEND = 24               # the pitch bend range (semitones) of every track with slides: the widest slide is two octaves
MELODIC = ("bass", "chords", "lead", "counter", "pad", "double", "arp")


def _safe(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w .#()+-]", "", str(s))).strip()


def _sec(n: str) -> str:
    return re.sub(r"(\d+)$", r" \1", str(n)).capitalize()      # "verse1" -> "Verse 1"


def info(S, name: str, comp) -> dict:
    """Tempo, key and sections as a musician reads them."""
    key = f"{comp.NAMES[S.tonic]}{'m' if str(S.key).endswith('m') else ''}"
    bpm = round(float(S.bpm), 3)
    b_ = f"{bpm:g}"
    return {"name": name, "bpm": bpm, "key": key, "genre": __import__("styles").shown(S) or S.genre, "tag": f"{b_}BPM {key}",
            "sections": [(n, b0, nb) for n, b0, nb in S.sections], "bar_s": float(S.bar_s), "duration": float(S.duration)}


def wav24(path: str, x, sr: int = SR) -> None:
    """24-bit PCM stereo, never clipped by the file format. (Stems and their mix get their room together, before this: _fit_parts in 07_beats.)"""
    import soundfile as sf
    x = np.asarray(x, np.float32)
    pk = float(np.abs(x).max()) if len(x) else 0.0
    sf.write(path, x / pk * 0.999 if pk > 0.999 else x, sr, subtype="PCM_24")


def write_stems(parts: dict, folder: str, inf: dict, S, pretty=str) -> list:
    """One WAV per instrument, all from 0:00 and the same length: '03 Hats - 94BPM Fm.wav'."""
    os.makedirs(folder, exist_ok=True)
    done = []
    for i, k in enumerate(sorted(parts, key=lambda p: ORDER.index(p) if p in ORDER else 99), 1):
        nm = PART_LABEL.get(k, k.title())
        inst = (getattr(S, "inst", None) or {}).get(k)
        if k in MELODIC and inst:
            nm += f" ({pretty(inst)})"
        fn = f"{i:02d} {_safe(nm)} - {inf['tag']}.wav"
        wav24(os.path.join(folder, fn), parts[k] * HEADROOM)
        done.append(fn)
    return done


# ---------------------------------------------------------------- to sell or send: title and cover
SEND = "Ready to send"          # their folder in an export
COVER_MB, COVER_SIDE, COVER_OUT = 10, 8000, 1400


def file_title(title: str) -> str:
    """A title as a file name: any language, without what Windows doesn't allow."""
    return re.sub(r"\s+", " ", re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', "", str(title or ""))).strip(" .")[:60].strip(" .")


def spaced(part: str) -> str:
    """The genre in a beat's file name, as people write it: DriftPhonk -> Drift Phonk, UKDrill -> UK Drill, GFunk -> G-Funk."""
    part = str(part or "").replace("_", " ")
    return {"GFunk": "G-Funk", "LoFi": "Lo-Fi", "RB": "R&B"}.get(part) or re.sub(r"(?<=[a-zA-Z])(?=[A-Z][a-z])", " ", part)


def clean_title(title: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", str(title or ""))).strip()[:100]


def _picture(data: bytes) -> tuple:
    """(width, height) of a JPG or PNG, read from its first bytes; (0, 0) for anything else."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR" and len(data) > 24:
        return struct.unpack(">II", data[16:24])
    if data[:3] != b"\xff\xd8\xff":
        return 0, 0
    i = 2
    while i + 9 < len(data):
        k = data[i + 1]
        if data[i] != 0xFF or k == 0xFF:
            i += 1
        elif 0xC0 <= k <= 0xCF and k not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        else:
            i += 2 if k == 0x01 or 0xD0 <= k <= 0xD9 else 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return 0, 0


def cover_save(data: bytes, folder: str, ffmpeg: str) -> str:
    """Checks a cover picture and keeps it as a clean JPG (at most 1400 pixels wide, nothing hidden in it). -> its number for the export"""
    if len(data) > COVER_MB * 1024 * 1024:
        raise ValueError("That picture is over 10 MB. Pick a smaller one.")
    w, h = _picture(data)
    if not w or not h:
        raise ValueError("That isn't a JPG or PNG picture. Pick another file.")
    if max(w, h) > COVER_SIDE:
        raise ValueError("That picture is too large. Pick one under 8000 x 8000 pixels.")
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):                                              # covers of a week ago: long exported
        p = os.path.join(folder, f)
        if re.fullmatch(r"[0-9a-f]{32}\.jpg(\.part\.jpg)?", f) and time.time() - os.path.getmtime(p) > 7 * 86400:
            os.remove(p)
    tok = uuid.uuid4().hex
    out = os.path.join(folder, tok + ".jpg")
    fit = f"scale=w='min({COVER_OUT},iw)':h='min({COVER_OUT},ih)':force_original_aspect_ratio=decrease,format=yuvj420p"
    r = subprocess.run([ffmpeg, "-y", "-v", "error", "-f", "image2pipe", "-c:v", "png" if data[:1] == b"\x89" else "mjpeg", "-i", "pipe:0", "-map_metadata", "-1",
                        "-frames:v", "1", "-vf", fit, "-q:v", "3", "-f", "image2", "-c:v", "mjpeg", out + ".part.jpg"], input=data, capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode or not os.path.isfile(out + ".part.jpg") or not os.path.getsize(out + ".part.jpg"):
        raise ValueError("That picture can't be opened. Pick another file.")
    os.replace(out + ".part.jpg", out)
    return tok


def cover_file(folder: str, tok: str) -> str:
    """The picture behind a number, '' when there is none."""
    p = os.path.join(folder, f"{tok}.jpg")
    return p if re.fullmatch(r"[0-9a-f]{32}", str(tok or "")) and os.path.isfile(p) else ""


# ---------------------------------------------------------------- MIDI
def _vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def _meta(kind: int, data: bytes) -> bytes:
    return bytes([0xFF, kind]) + _vlq(len(data)) + data


def _track(events) -> bytes:
    """events: (tick, order, bytes) -> one MTrk chunk."""
    body, last = b"", 0
    for t, _o, data in sorted(events, key=lambda e: (e[0], e[1])):
        body += _vlq(max(0, t - last)) + data
        last = max(last, t)
    body += _vlq(0) + _meta(0x2F, b"")
    return b"MTrk" + struct.pack(">I", len(body)) + body


def _tick(t: float, bpm: float) -> int:
    return max(0, int(round(t * bpm / 60.0 * PPQ)))


def _note_events(notes, ch: int, bpm: float) -> list:
    """notes: (start s, midi, length s, velocity 0-1). The same key never overlaps itself (stuck notes in some programs)."""
    ev, by = [], {}
    for t, m, d, v in notes:
        a = _tick(t, bpm)
        by.setdefault(int(round(m)), []).append([a, max(a + 1, _tick(t + d, bpm)), v])
    for m, L in by.items():
        if not 0 <= m <= 127:
            continue
        L.sort()
        keep = []
        for n in L:
            if keep and n[0] == keep[-1][0]:                                  # struck twice at once: one, the longer
                keep[-1][1] = max(keep[-1][1], n[1])
                keep[-1][2] = max(keep[-1][2], n[2])
                continue
            if keep:
                keep[-1][1] = min(keep[-1][1], n[0])
            keep.append(n)
        for a, b, v in keep:
            ev.append((a, 1, bytes([0x90 | ch, m, max(1, min(127, int(round(v * 127))))])))
            ev.append((max(b, a + 1), 0, bytes([0x80 | ch, m, 0])))
    return ev


def _hand_drum(S, comp) -> str:
    """The hand percussion this beat plays. Every beat knows it since it was first played; for an older one: the way the renderer picks it."""
    if hasattr(S, "perc_kind"):
        return S.perc_kind or "rim"
    d = getattr(S, "design", None) or {}
    named = [k for k in comp.INS.HAND_PERC if re.search(rf"\b{k[:5]}", str(getattr(S, "words", "") or "").lower())]
    first = {"r&b": "shaker", "g-funk": "tambourine", "boom bap": "tambourine", "lo-fi": "shaker", "hip hop": "tambourine", "trap": "conga", "plugg": "conga", "pop": "tambourine"}
    return (named or [d.get("hand") or (d.get("house") or {}).get("hands") or first.get(S.genre) or "rim"])[0]


def _whistle(S, comp, p) -> bool:
    try:
        return p not in ("chords", "pad") and S.inst.get(p) == "gfunk_whistle" and comp.gfunk_on(S)
    except Exception:
        return False


def _octave(S, comp, p) -> int:
    o = ((getattr(S, "design", None) or {}).get("oct") or {}).get(p, 0) if p in ("lead", "counter") else 0
    if _whistle(S, comp, p):
        import gfunk_voice
        o = gfunk_voice.octave(S.notes[p], o)
    return o


def _parts(S, comp, mute=()) -> dict:
    """part -> [(t, midi, length, velocity)] as it sounds (the lead's / counter's octave of this beat included)."""
    out = {}
    for p in MELODIC:
        ns = (S.notes.get(p) or [])
        if ns and p not in mute:
            o = _octave(S, comp, p)
            out[p] = [(n[0], n[1] + o, n[2], n[3]) for n in ns]
    grp = getattr(comp, "DRUM_GROUP", {})
    hits = [(t, p, min(1.0, float(v))) for t, p, v in S.drums if v > 0 and grp.get(p, "perc") not in mute]
    hand, time_ = _hand_drum(S, comp), GM_TIME.get(((getattr(S, "design", None) or {}).get("timekeeper") or {}).get("kind"), GM_DRUM["hat"])

    def key(p, v):
        if p == "hat":
            return time_
        if p != "perc":
            return GM_DRUM[p]
        if hand == "conga":
            return 64 if S.genre == "drill" else 62 if v < 0.3 else 63        # a low drum; a muted touch; the open tone
        return GM_HAND.get(hand, 37)
    dr = [(t, key(p, v), 0.1, v) for t, p, v in hits if p == "perc" or p in GM_DRUM]
    if dr:
        out["drums"] = dr
    sc = [(t, SCRATCH, SCRATCH_S, v) for t, p, v in hits if p == "scratch"]
    if sc:
        out["scratches"] = sc
    return out


def _slides(S, comp, p) -> list:
    """What slides in a part: [(note start, [(seconds after it, semitones off the note), ...])], every note that bends. The curves are the renderer's
    (composer.render, _articulate, _slide_out; gfunk_voice for the whistle)."""
    notes, out = sorted(S.notes.get(p) or [], key=lambda n: n[0]), []
    if _whistle(S, comp, p):
        import gfunk_voice as V
        d_ = getattr(S, "design", None) or {}
        how = d_.get("whistle") or V.design(S.seed, getattr(S, "alt", 0), (getattr(S, "replay", None) or {}).get("recent"))
        new = [b * S.bar_s - 0.03 for x, b0, nb in S.sections if x.startswith("hook") for b in (b0, b0 + nb)]
        for t, ns, pitch, at in V.pitches(notes, how, 0, ((d_.get("shape") or {}).get(p) or {"len": 1.0})["len"], new):
            for i, n in enumerate(ns):
                bit = pitch[at[i]:at[i + 1]][::int(0.01 * V.SR)] - n[1]
                out.append((t + n[0], [(k * 0.01, float(x)) for k, x in enumerate(bit)]))
        return out
    inst, art = S.inst.get(p), (getattr(S, "art", None) or {}).get(p) or {}
    hold = comp._holds(S) if p == "bass" else {}
    ends = p == "bass" and (inst == "808" or getattr(S, "v13", False))        # which basses are heard sliding out of a note
    own = {"moog_bass": (7, 0.05), "gfunk_whistle": (7, 0.11), "talkbox": (5, 0.07)}.get(inst) if getattr(S, "v41", False) or inst != "moog_bass" else None
    for i, n in enumerate(notes):
        t, m, d = n[0], n[1], n[2]
        a, to = art.get(round(t, 3)) or {}, n[4] if p == "bass" and len(n) > 4 and ends else None
        prev = notes[i - 1] if i else None
        g0, gs = a["glide"][:2] if a.get("glide") else (0.0, 0.0)
        came = 0.0
        if not g0 and own and prev and t - prev[0] - prev[2] <= 0.06 and abs(prev[1] - m) <= own[0]:   # joined notes of one gliding voice
            came = prev[1] - m
        fall = a.get("fall") if p != "bass" else None
        if not (g0 or came or fall or (to is not None and to != m)):
            continue
        g, h = hold.get(round(t, 3)) or (min(0.18, d * 0.4), 0.0)
        pts = []
        for k in range(int(d / 0.01) + 2):
            x = min(k * 0.01, d)                                              # (the last one: where the slide arrives)
            y = g0 * max(0.0, 1 - x / max(1e-3, gs / 1000.0)) ** 2 + (came * max(0.0, 1 - x / own[1]) if came else 0.0)
            if to is not None:
                y += (to - m) * min(1.0, max(0.0, (x - (d - h - g)) / max(g, 1e-3)))
            if fall:
                y -= fall[0] * min(1.0, max(0.0, (x - (d - fall[1])) / fall[1])) ** 1.6
            pts.append((max(0.0, min(x, d - 0.003)), float(y)))
        out.append((t, pts))
    return out


def _bends(S, comp, p, ch: int, bpm: float) -> list:
    """The slides of a part as pitch bends, back to the middle for the next note. A bend moves the whole channel, so a note that sounds together with another one
    stays straight (the bass is one voice)."""
    notes = sorted(S.notes.get(p) or [], key=lambda n: n[0])
    starts = [n[0] for n in notes]
    curves, out, now = {}, [], 0
    for t, pts in _slides(S, comp, p):
        i = min(range(max(0, bisect.bisect_left(starts, t) - 2), min(len(starts), bisect.bisect_left(starts, t) + 2)), key=lambda j: abs(starts[j] - t))
        n = notes[i]
        near = notes[max(0, i - 8):i] + notes[i + 1:i + 9]
        if p != "bass" and any(abs(x[0] - n[0]) < 0.03 or (x[0] < n[0] and x[0] + x[2] > n[0] + 0.06) for x in near):
            continue
        curves[i] = pts

    def bend(t, semis):
        nonlocal now
        v = max(-8192, min(8191, int(round(semis / BEND * 8192))))
        if v != now and (v == 0 or abs(v - now) >= 3):
            out.append((_tick(t, bpm), 0.5, bytes([0xE0 | ch, (v + 8192) & 0x7F, (v + 8192) >> 7])))
            now = v
    for i, t in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else 1e9
        for x, y in curves.get(i) or [(0.0, 0.0)]:
            if t + x < end - 0.001:
                bend(t + x, y)
    if not out:
        return []
    out.append((_tick(notes[-1][0] + notes[-1][2] + 0.5, bpm), 0.5, bytes([0xE0 | ch, 0, 64])))
    rpn = [(101, 0), (100, 0), (6, BEND), (38, 0), (101, 127), (100, 127)]    # "the bend range is ...", for every program that listens
    return [(0, -0.5, bytes([0xB0 | ch, c, v])) for c, v in rpn] + out


def _muted(S, comp) -> set:
    try:
        return {k for k, v in comp.mix_gains(S).items() if v <= 0}
    except Exception:
        return set()


def write_midi(S, folder: str, inf: dict, comp, pretty=None) -> list:
    """One file with everything (a track each, section markers, tempo and key), and one file per instrument to drag in."""
    os.makedirs(folder, exist_ok=True)
    bpm = float(S.bpm)
    parts = _parts(S, comp, _muted(S, comp))
    minor = str(S.key).endswith("m")
    fifths = {0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6, 1: -5, 8: -4, 3: -3, 10: -2, 5: -1}[(int(S.tonic) + (3 if minor else 0)) % 12]
    head = [(0, 0, _meta(0x51, struct.pack(">I", int(round(60e6 / bpm)))[1:])), (0, 0, _meta(0x58, bytes([4, 2, 24, 8]))),
            (0, 0, _meta(0x59, struct.pack(">bB", fifths, 1 if minor else 0)))]
    marks = []
    for n, b0, _nb in inf["sections"]:
        marks.append((_tick(b0 * inf["bar_s"], bpm), 0, _meta(0x06, _sec(n).encode("ascii", "ignore"))))

    def label(p):
        inst = (getattr(S, "inst", None) or {}).get(p)
        return "Drums" if p == "drums" else PART_LABEL[p] + (f" ({pretty(inst) if pretty else str(inst).replace('_', ' ')})" if inst else "")

    def head_track(title):
        return _track([(0, -1, _meta(0x03, title.encode("ascii", "ignore")))] + head + marks)

    def part_track(p, ch):
        return _track([(0, -1, _meta(0x03, label(p).encode("ascii", "ignore")))] + _note_events(parts[p], ch, bpm)
                      + (_bends(S, comp, p, ch, bpm) if p in MELODIC else []))
    chans = [c for c in range(16) if c != 9]
    order = [p for p in ("drums", "scratches") + MELODIC if p in parts]
    tracks = [part_track(p, 9 if p in ("drums", "scratches") else chans[i % 15]) for i, p in enumerate(order)]
    done = []

    def save(fn, trks):
        with open(os.path.join(folder, fn), "wb") as fh:
            fh.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(trks), PPQ) + b"".join(trks))
        done.append(fn)
    save(f"00 Full beat - {inf['tag']}.mid", [head_track(inf["name"])] + tracks)
    for i, (p, tr) in enumerate(zip(order, tracks), 1):
        save(f"{i:02d} {_safe(label(p))} - {inf['tag']}.mid", [head_track(label(p)), tr])
    return done


def write_readme(path: str, inf: dict) -> None:
    mm = lambda s: "{}:{:02d}".format(*divmod(int(round(s)), 60))              # rounded, like the times in the app
    L = [inf.get("title") or f"{inf['name']}", f"made with MooNxShaDoOW's Beat Lab", ""]
    if inf.get("title"):
        L[1:1] = [f"The beat in Beat Lab: {inf['name']}"]
    if inf.get("bpm"):
        L += [f"Tempo: {inf['bpm']:g} BPM (set your project to exactly this)", f"Key:   {inf['key']}"]
    if inf.get("genre"):
        L.append(f"Genre: {inf['genre']}")
    if inf.get("sections"):
        L += [f"Length: {mm(inf['duration'])}, 4/4, 44.1 kHz", "", "Sections:"]
    for n, b0, nb in inf.get("sections") or []:
        L.append(f"  {mm(b0 * inf['bar_s']):>5}  bar {b0 + 1:<4} {_sec(n)} ({nb} bars)")
    L += ["", "What's here:"]
    if inf.get("stems"):
        L.append(f"  Stems - {len(inf['stems'])} instruments, 24-bit WAV. Put them all at bar 1: they line up and add up to the unmastered mix.")
    if inf.get("mix"):
        L.append("  Unmastered mix - peaks at -6 dB, for your own mix or a mastering engineer.")
    if inf.get("master"):
        L.append("  Master - the finished beat as a 24-bit WAV.")
    if inf.get("midi"):
        L.append("  MIDI - the notes of the beat, to play with your own sounds (how each sound is played and mixed is in the stems). 'Full beat' has all parts; the others are one part each.")
        L.append("         Drums use the General MIDI layout (kick C1, snare D1, hat F#1), scratches have their own track. Vocal chops are only in the stems.")
        L.append(f"         Slides are pitch bends over {BEND} semitones: if they sound too small or too wide, set your instrument's bend range to {BEND}.")
    if inf.get("mp3"):
        L.append(f"  {SEND} - the finished beat as an MP3{' with your cover' if inf.get('cover') else ''}.")
    if inf.get("notag"):
        L.append(f"  {SEND}, 'no tag' - the same master without the producer tag, MP3 and WAV: for whoever buys the beat.")
    if inf.get("loud"):
        lu, tp = inf["loud"]
        L.append(f"  {SEND}, 'louder' - an extra: {lu:.1f} LUFS, peaks at most {tp:.1f} dB. The normal beat (about -14 LUFS) is the better master:")
        L.append("         Spotify and YouTube turn loud songs down to that level anyway, and a voice fits on it.")
    if inf.get("quick") and (inf.get("stems") or inf.get("mix")):
        L += ["", f"The changes you made after mastering ({', '.join(inf['quick'])}) are in the stems and the mix too,",
              "as far as they are tone, width and level. The punch and loudness part of them is only in the master."]
    if inf.get("stems") or inf.get("mix"):
        L += ["", "The stems and the unmastered mix come before mastering, so the producer tag, the DJ touches (filters, impacts,",
              "hat rolls) and the final tone and loudness are only in the master."]
    L += ["", "Rights: Beat Lab asks for no money and no credit. Its sounds are CC0 (free for any use) or made by the studio itself.",
          "Not covered by that: sounds you imported, a recorded voice, and the original vocals of a remixed song."]
    with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write("\n".join(L) + "\n")
