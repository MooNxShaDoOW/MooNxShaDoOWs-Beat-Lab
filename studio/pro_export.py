"""Pro export (23 Dec): a finished beat for a music program (FL Studio, Ableton, Logic, Cubase, Reaper...).
Writes the MIDI itself (no extra library), the 24-bit WAV stems and a short read-me. pro_export() in 07_beats drives it."""
import os
import re
import struct

import numpy as np

SR = 44100
HEADROOM = 10 ** (-5 / 20)      # the studio's mix peaks at -1 dBFS; stems and mix leave here at -6 dBFS, all by the same amount
PPQ = 480
PART_LABEL = {"kick": "Kick", "snare": "Snare", "clap": "Clap", "hats": "Hats", "percussion": "Percussion", "crash": "Crash",
              "cowbell": "Cowbell", "scratches": "Scratches", "vocal chops": "Vocal chops", "bass": "Bass", "chords": "Chords",
              "lead": "Lead", "counter": "Counter melody", "pad": "Pad", "double": "Layer", "arp": "Arp", "vinyl": "Vinyl"}
ORDER = list(PART_LABEL)
GM_DRUM = {"kick": 36, "snare": 38, "clap": 39, "hat": 42, "ohat": 46, "rim": 37, "perc": 63, "crash": 49, "cowbell": 56}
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
    return {"name": name, "bpm": bpm, "key": key, "genre": S.genre, "tag": f"{b_}BPM {key}",
            "sections": [(n, b0, nb) for n, b0, nb in S.sections], "bar_s": float(S.bar_s), "duration": float(S.duration)}


def wav24(path: str, x, sr: int = SR) -> None:
    """24-bit PCM stereo, never clipped by the file format."""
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


def _parts(S) -> dict:
    """part -> [(t, midi, length, velocity)] as it sounds (the lead's / counter's octave of this beat included)."""
    oct_ = (getattr(S, "design", None) or {}).get("oct") or {}
    out = {}
    for p in MELODIC:
        ns = (S.notes.get(p) or [])
        o = oct_.get(p, 0) if p in ("lead", "counter") else 0
        if ns:
            out[p] = [(n[0], n[1] + o, n[2], n[3]) for n in ns]
    dr = [(t, GM_DRUM[p], 0.1, min(1.0, float(v))) for t, p, v in S.drums if p in GM_DRUM and v > 0]
    if dr:
        out["drums"] = dr
    return out


def _muted(S, comp) -> set:
    try:
        return {k for k, v in comp.mix_gains(S).items() if v <= 0}
    except Exception:
        return set()


def write_midi(S, folder: str, inf: dict, comp) -> list:
    """One file with everything (a track each, section markers, tempo and key), and one file per instrument to drag in."""
    os.makedirs(folder, exist_ok=True)
    bpm = float(S.bpm)
    parts = _parts(S)
    mute = _muted(S, comp)
    grp = getattr(comp, "DRUM_GROUP", {})
    if "drums" in parts:
        dead = {GM_DRUM[p] for p in GM_DRUM if grp.get(p, "perc") in mute}
        parts["drums"] = [n for n in parts["drums"] if n[1] not in dead]
    parts = {p: n for p, n in parts.items() if n and p not in mute}
    minor = str(S.key).endswith("m")
    fifths = {0: 0, 7: 1, 2: 2, 9: 3, 4: 4, 11: 5, 6: 6, 1: -5, 8: -4, 3: -3, 10: -2, 5: -1}[(int(S.tonic) + (3 if minor else 0)) % 12]
    head = [(0, 0, _meta(0x51, struct.pack(">I", int(round(60e6 / bpm)))[1:])), (0, 0, _meta(0x58, bytes([4, 2, 24, 8]))),
            (0, 0, _meta(0x59, struct.pack(">bB", fifths, 1 if minor else 0)))]
    marks = []
    for n, b0, _nb in inf["sections"]:
        marks.append((_tick(b0 * inf["bar_s"], bpm), 0, _meta(0x06, _sec(n).encode("ascii", "ignore"))))

    def label(p):
        inst = (getattr(S, "inst", None) or {}).get(p)
        return "Drums" if p == "drums" else PART_LABEL[p] + (f" ({str(inst).replace('_', ' ')})" if inst else "")

    def head_track(title):
        return _track([(0, -1, _meta(0x03, title.encode("ascii", "ignore")))] + head + marks)

    def part_track(p, ch):
        return _track([(0, -1, _meta(0x03, label(p).encode("ascii", "ignore")))] + _note_events(parts[p], ch, bpm))
    chans = [c for c in range(16) if c != 9]
    order = [p for p in ("drums",) + MELODIC if p in parts]
    tracks = [part_track(p, 9 if p == "drums" else chans[i % 15]) for i, p in enumerate(order)]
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
    mm = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    L = [f"{inf['name']}", f"made with MooNxShaDoOW's Beat Lab", "",
         f"Tempo: {inf['bpm']:g} BPM (set your project to exactly this)", f"Key:   {inf['key']}", f"Genre: {inf['genre']}",
         f"Length: {mm(inf['duration'])}, 4/4, 44.1 kHz", "", "Sections:"]
    for n, b0, nb in inf["sections"]:
        L.append(f"  {mm(b0 * inf['bar_s']):>5}  bar {b0 + 1:<4} {_sec(n)} ({nb} bars)")
    L += ["", "What's here:"]
    if inf.get("stems"):
        L.append(f"  Stems - {len(inf['stems'])} instruments, 24-bit WAV. Put them all at bar 1: they line up and add up to the unmastered mix.")
    if inf.get("mix"):
        L.append("  Unmastered mix - peaks at -6 dB, for your own mix or a mastering engineer.")
    if inf.get("master"):
        L.append("  Master - the finished beat as a 24-bit WAV.")
    if inf.get("midi"):
        L.append("  MIDI - every note, to play with your own sounds. 'Full beat' has all parts; the others are one part each.")
        L.append("         Drums use the General MIDI layout (kick C1, snare D1, hat F#1). 808 glides, scratches and vocal chops are only in the stems.")
    L += ["", "The stems and the unmastered mix come before mastering, so the producer tag, the DJ touches (filters, impacts,",
          "hat rolls) and the final tone and loudness are only in the master."]
    with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write("\n".join(L) + "\n")
