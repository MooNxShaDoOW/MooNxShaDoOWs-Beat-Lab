"""The listening lab (23 Dec) - for the makers of the studio, nobody else needs it. It answers "what does the ear hear differently when ...?" with numbers instead of a guess.

Put <logs>/ear_lab/job.json there: {"files": ["a beat.mp3", ...], "chains": {"as it is": "", "brighter": "treble=g=3:f=6000"}} (chains are ffmpeg audio filters) and
run a health check. Every file is heard through every chain (nothing is written to the beats folder) and the listening marks go to result.json. The job is renamed
when it is done, so it runs once. Without a job file this does nothing at all."""
import json
import os
import subprocess
import time

import numpy as np


def _marks(CR, y):
    import torch
    wins = CR._windows(y, 6)
    model, proc = CR._load()
    with CR._LOCK, torch.no_grad():
        try:
            inp = proc(audios=wins, sampling_rate=CR.CLAP_SR, return_tensors="pt")
        except TypeError:
            inp = proc(audio=wins, sampling_rate=CR.CLAP_SR, return_tensors="pt")
        f = model.get_audio_features(**inp)
    f = getattr(f, "pooler_output", f).cpu().numpy()
    e = CR._norm(CR._norm(f).mean(axis=0))
    g = CR.genre_scores(e)
    return {**{k: round(v, 3) for k, v in CR.aspect_scores(e).items()}, "top": [[k, round(float(v), 2)] for k, v in list(g.items())[:3]]}


def run(CR, log_dir, beats_dir, ffmpeg, play=None):
    """-> one line for the health report, or ''"""
    d = os.path.join(log_dir, "ear_lab")
    job = os.path.join(d, "job.json")
    if CR is None or not os.path.isfile(job):
        return ""
    with open(job, encoding="utf-8") as f:
        J = json.load(f)
    os.replace(job, os.path.join(d, "job_done.json"))
    out, t0 = {"started": time.strftime("%Y-%m-%d %H:%M"), "marks": {}}, time.time()
    for n in J.get("files") or []:
        p = os.path.join(beats_dir, os.path.basename(str(n)))
        if not os.path.isfile(p):
            p = os.path.join(d, os.path.basename(str(n)))
        if not os.path.isfile(p):
            continue
        out["marks"][n] = {}
        for name, af in (J.get("chains") or {"as it is": ""}).items():
            cmd = [ffmpeg, "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(CR.CLAP_SR), "-f", "f32le", "-"]
            r = subprocess.run(cmd, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            y = np.frombuffer(r.stdout, dtype=np.float32).copy()
            out["marks"][n][name] = _marks(CR, y) if len(y) else {"error": r.stderr.decode("utf-8", "replace")[-200:]}
        with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as f:
            json.dump(dict(out, seconds=round(time.time() - t0)), f, indent=1)
    for name, m in (J.get("mixes") or {}).items():                            # stems put together: {"name": {"dir": an export folder, "parts": {file: dB}, "lufs_gain": dB, "af": chain}}
        base = os.path.join(beats_dir, str(m.get("dir") or ""))
        if not os.path.abspath(base).startswith(os.path.abspath(beats_dir)):
            continue
        y = None
        for f_, db in (m.get("parts") or {}).items():
            r = subprocess.run([ffmpeg, "-v", "error", "-i", os.path.join(base, f_)] + (["-af", m["part_af"][f_]] if (m.get("part_af") or {}).get(f_) else [])
                               + ["-ac", "1", "-ar", str(CR.CLAP_SR), "-f", "f32le", "-"], capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            x = np.frombuffer(r.stdout, dtype=np.float32) * 10 ** (float(db) / 20)
            y = x.copy() if y is None else (lambda n_: y[:n_] + x[:n_])(min(len(y), len(x)))
        if y is None or not len(y):
            out["marks"][name] = {"mix": {"error": "nothing to hear"}}
            continue
        if m.get("rms_db") is not None:                                       # everything at the same level: the ear likes loud
            y = y * 10 ** ((float(m["rms_db"]) - 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)) / 20)
        out["marks"][name] = {"mix": _marks(CR, y.astype(np.float32))}
    if J.get("share_model"):                                                  # the ear itself in pieces, so a maker can work away from this PC
        import glob
        big = [p for p in glob.glob(os.path.join(CR.MODEL_DIR, "**", "pytorch_model.bin"), recursive=True)]
        if big:
            with open(big[0], "rb") as f:
                i = 0
                while True:
                    b = f.read(380 * 1024 * 1024)
                    if not b:
                        break
                    with open(os.path.join(d, f"model.part{i}"), "wb") as o:
                        o.write(b)
                    i += 1
    todo = [(n_, w_, sw_) for n_ in J.get("beats") or [] for w_, sw_ in (J.get("ways") or {"": J.get("swap")}).items()]   # ways: {"old": {}, "new": {"_v25": true}}
    for name, way, swap in todo if play else []:
        parts, info = play(name, swap)
        name += f" [{way}]" if way else ""
        if not parts:
            continue
        import scipy.signal as sg
        if J.get("save"):                                                     # its first seconds, to listen to: <beat> [way].wav next to the result
            import soundfile as sf
            y = sum(np.asarray(x, dtype=np.float32)[:int(float(J["save"]) * 44100)] for x in parts.values())
            sf.write(os.path.join(d, "".join(c if c.isalnum() or c in " _-[]" else "_" for c in os.path.splitext(name.replace(".mp3", ""))[0]) + ".wav"),
                     y * (0.8 / (float(np.abs(y).max()) + 1e-9)), 44100, subtype="PCM_16")
        if J.get("save_parts"):                                               # ... and every instrument on its own
            import soundfile as sf
            q = os.path.join(d, "parts", "".join(c if c.isalnum() or c in " _-" else "_" for c in os.path.splitext(name.replace(".mp3", ""))[0]))
            os.makedirs(q, exist_ok=True)
            top = max(float(np.abs(np.asarray(x)).max()) for x in parts.values()) + 1e-9
            for k, x in parts.items():
                sf.write(os.path.join(q, f"{k}.flac"), np.asarray(x, dtype=np.float32) * (0.9 / top), 44100, subtype="PCM_24")
        P = {k: sg.resample_poly(np.asarray(x, dtype=np.float32).mean(1), 160, 147).astype(np.float32) for k, x in parts.items()}
        out["marks"][name] = {"_info": info, "_rms": {k: round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), 1) for k, x in P.items()}}
        for v_, m in (J.get("variants") or {}).items():
            keep = [k for k in P if k not in (m.get("drop") or []) and (not m.get("only") or k in m["only"])]
            if not keep:
                continue
            y = sum(P[k] * 10 ** (float((m.get("db") or {}).get(k, 0)) / 20) for k in keep)
            y = y * 10 ** ((float(m.get("rms_db", -16)) - 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9)) / 20)
            out["marks"][name][v_] = _marks(CR, y.astype(np.float32))
        with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as f:
            json.dump(dict(out, seconds=round(time.time() - t0)), f, indent=1)
    if J.get("genres"):                                                       # and how each genre's records score
        out["genres"] = {g: CR.genre_base(g) for g in J["genres"]}
        with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as f:
            json.dump(dict(out, seconds=round(time.time() - t0)), f, indent=1)
    with open(os.path.join(d, "result.json"), "w", encoding="utf-8") as f:
        json.dump(dict(out, seconds=round(time.time() - t0)), f, indent=1)
    return f"listening lab: {len(out['marks'])} files heard in {time.time() - t0:.0f} s"
