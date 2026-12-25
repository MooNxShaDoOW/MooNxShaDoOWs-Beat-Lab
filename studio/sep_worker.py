"""AI Music Studio - the new instrument separator (RoFormer family, via the audio-separator package).

Runs in its OWN Python environment (.sep_venv) so it can never break the studio's packages.
The studio calls it as a helper program:

  python sep_worker.py --probe                       pick + download the models, test them, write logs/sep_models.json
  python sep_worker.py --stems IN.wav OUT_DIR        -> OUT_DIR/drums.wav bass.wav vocals.wav other.wav
  python sep_worker.py --dereverb IN.wav OUT.wav     -> the dry (no reverb) version of IN

Prints one JSON line at the end: {"ok": true, ...} or {"ok": false, "error": "..."}.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import studio_paths as _sp
    LOG_DIR = _sp.LOG_DIR
except Exception:
    LOG_DIR = os.path.join(HERE, "logs")
MODEL_DIR = os.path.join(HERE, "sep_models")
CFG_PATH = os.path.join(LOG_DIR, "sep_models.json")

# tried in this order; the first that loads AND gives drums + bass wins
STEM_CANDIDATES = ["BS-Roformer-SW.ckpt", "htdemucs_ft.yaml"]
DEREVERB_CANDIDATES = ["deverb_bs_roformer_8_384dim_10depth.ckpt",
                       "dereverb_mel_band_roformer_anvuew_sdr_19.1729.ckpt"]
# VOCAL-ONLY models (Mode 2's clean vocal): RoFormer models trained only on vocals/instrumental leak less of the song's
# melody into the vocal than a 6-stem model. Newest/best first; the probe keeps the first two that work here.
VOCAL_CANDIDATES = ["bs_roformer_vocals_resurrection_unwa.ckpt", "model_bs_roformer_ep_317_sdr_12.9755.ckpt",
                    "vocals_mel_band_roformer.ckpt", "mel_band_roformer_kim_ft_unwa.ckpt",
                    "model_mel_band_roformer_ep_3005_sdr_11.4360.ckpt", "model_bs_roformer_ep_368_sdr_12.9628.ckpt"]


def _out(d):
    print(json.dumps(d), flush=True)


def _stem_name(path):
    b = os.path.basename(path)
    if "_(" in b and ")" in b:
        return b.split("_(", 1)[1].split(")", 1)[0].strip().lower()
    return os.path.splitext(b)[0].lower()


def _separator(out_dir):
    from audio_separator.separator import Separator
    return Separator(output_dir=out_dir, model_file_dir=MODEL_DIR, output_format="WAV", log_level=40)


def _load_checked(s, model):
    """Loads a model only when its files are the tested ones (checked_files.py). One that isn't on the list is never downloaded; a model somebody put here by hand still works."""
    import checked_files as CF
    here = os.path.isfile(os.path.join(MODEL_DIR, model))
    if CF.known(model):
        s.download_model_files(model)                                     # (only what is missing; nothing is opened yet)
        CF.model(os.path.join(MODEL_DIR, model))
        for f in os.listdir(MODEL_DIR):
            if f.endswith((".yaml", ".yml")) and CF.known(f):
                CF.model(os.path.join(MODEL_DIR, f))
    elif not here:
        raise RuntimeError(f"{model} has no fingerprint in locks/files.json, so it isn't downloaded")
    s.load_model(model_filename=model)


def stems(in_wav, out_dir, model):
    import numpy as np
    import soundfile as sf
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix="sep_", dir=out_dir)
    try:
        s = _separator(work)
        _load_checked(s, model)
        files = [f if os.path.isabs(f) else os.path.join(work, f) for f in s.separate(in_wav)]
        parts = {}
        for f in files:
            n = _stem_name(f)
            key = ("drums" if "drum" in n else "bass" if "bass" in n else
                   "vocals" if "vocal" in n and "instrument" not in n and "no" not in n else "other")
            y, sr = sf.read(f, dtype="float32", always_2d=True)
            if key in parts:   # guitar + piano + other... all become the melody stem
                a, _ = parts[key]
                L = min(len(a), len(y))
                parts[key] = (a[:L] + y[:L], sr)
            else:
                parts[key] = (y, sr)
        if "drums" not in parts or "bass" not in parts:
            raise RuntimeError(f"model gave no drums/bass stems: {sorted(parts)}")
        sr0 = parts["drums"][1]
        L = min(len(v[0]) for v in parts.values())
        for k in ("drums", "bass", "vocals", "other"):
            y = parts[k][0][:L] if k in parts else np.zeros((L, 2), dtype="float32")
            sf.write(os.path.join(out_dir, f"{k}.wav"), y, sr0, subtype="FLOAT")
        return {"ok": True, "model": model, "stems": {k: os.path.join(out_dir, f"{k}.wav")
                                                      for k in ("drums", "bass", "vocals", "other")}}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def split_all(in_audio, out_dir, model, dvb_model=""):
    """For LISTENING: every part the model gives, each in its own file (+ the melody with its reverb pulled back)."""
    import soundfile as sf
    os.makedirs(out_dir, exist_ok=True)
    work = tempfile.mkdtemp(prefix="sep_", dir=out_dir)
    try:
        s = _separator(work)
        _load_checked(s, model)
        files = [f if os.path.isabs(f) else os.path.join(work, f) for f in s.separate(in_audio)]
        out, other = {}, None
        os.makedirs(os.path.join(out_dir, "details"), exist_ok=True)
        for f in files:
            n = _stem_name(f).replace(" ", "_")
            # the model's guesses for melodic instruments (guitar / piano / other) go to details\ - your khaleeji
            # instruments don't fit those boxes, so they're split across them; melody.wav has them together
            sub = "" if n in ("drums", "bass", "vocals") else "details"
            dst = os.path.join(out_dir, sub, f"{n}.wav")
            shutil.move(f, dst)
            out[n] = dst
        mel = [out[k] for k in out if k not in ("drums", "bass", "vocals")]
        if mel:   # the melody part as the studio uses it (guitar + piano + other) and its less-reverb version
            ys = [sf.read(p, dtype="float32", always_2d=True) for p in mel]
            L = min(len(y) for y, _ in ys)
            m = sum(y[:L] for y, _ in ys)
            other = os.path.join(out_dir, "melody.wav")
            sf.write(other, m, ys[0][1], subtype="FLOAT")
            out["melody"] = other
            if dvb_model:
                try:
                    dry = os.path.join(out_dir, "_dry.wav")
                    dereverb(other, dry, dvb_model)
                    a, sr = sf.read(dry, dtype="float32", always_2d=True)
                    n2 = min(len(a), L)
                    sf.write(os.path.join(out_dir, "melody_less_reverb.wav"), 0.65 * a[:n2] + 0.35 * m[:n2], sr, subtype="FLOAT")
                    os.remove(dry)
                    out["melody_less_reverb"] = os.path.join(out_dir, "melody_less_reverb.wav")
                except Exception as e:
                    print(f"  (reverb remover skipped: {str(e)[-120:]})", flush=True)
        return {"ok": True, "out_dir": out_dir, "parts": sorted(out)}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def dereverb(in_wav, out_wav, model):
    work = tempfile.mkdtemp(prefix="dvb_", dir=os.path.dirname(os.path.abspath(out_wav)))
    try:
        s = _separator(work)
        _load_checked(s, model)
        files = [f if os.path.isabs(f) else os.path.join(work, f) for f in s.separate(in_wav)]
        names = {f: _stem_name(f).replace(" ", "").replace("-", "") for f in files}
        dry = [f for f, n in names.items() if n in ("noreverb", "dry", "noecho")] or \
              [f for f, n in names.items() if "reverb" not in n and "echo" not in n]
        if not dry:
            raise RuntimeError(f"no dry stem among {list(names.values())}")
        shutil.move(dry[0], out_wav)
        return {"ok": True, "model": model, "out": out_wav}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def vocal_only(in_wav, out_wav, model):
    """One vocal-only model: the song -> its vocal stem."""
    work = tempfile.mkdtemp(prefix="voc_", dir=os.path.dirname(os.path.abspath(out_wav)))
    try:
        s = _separator(work)
        _load_checked(s, model)
        files = [f if os.path.isabs(f) else os.path.join(work, f) for f in s.separate(in_wav)]
        names = {f: _stem_name(f).replace(" ", "").replace("-", "") for f in files}
        voc = [f for f, n in names.items() if "vocal" in n and "instrument" not in n and not n.startswith("no")]
        if not voc:
            raise RuntimeError(f"no vocal stem among {list(names.values())}")
        shutil.move(voc[0], out_wav)
        return {"ok": True, "model": model, "out": out_wav}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def vocals_clean(in_audio, out_wav, models):
    """The cleanest vocal: every vocal-only model separates it, then a MIN-MAGNITUDE ensemble keeps, per time and
    frequency, the quietest of their answers (with the best model's phase) - what one model let through from the
    instruments and the other didn't gets dropped. Writes a float WAV."""
    import numpy as np
    import soundfile as sf
    from scipy.signal import stft, istft
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="vc_", dir=os.path.dirname(os.path.abspath(out_wav)))
    try:
        outs, used = [], []
        for m in models:
            try:
                p = os.path.join(tmp, f"v{len(outs)}.wav")
                vocal_only(in_audio, p, m)
                outs.append(sf.read(p, dtype="float32", always_2d=True))
                used.append(m)
            except Exception as e:
                print(f"  vocal model {m} failed: {str(e)[-160:]}", flush=True)
        if not outs:
            raise RuntimeError("no vocal model worked")
        sr = outs[0][1]
        L = min(len(y) for y, _ in outs)
        if len(outs) == 1:
            y = outs[0][0][:L]
        else:
            y = np.zeros((L, outs[0][0].shape[1]), np.float32)
            for c in range(y.shape[1]):
                specs = [stft(o[0][:L, min(c, o[0].shape[1] - 1)], sr, nperseg=2048, noverlap=1536)[2] for o in outs]
                mag = np.min(np.stack([np.abs(S) for S in specs]), axis=0)
                Z = mag * np.exp(1j * np.angle(specs[0]))
                _, x = istft(Z, sr, nperseg=2048, noverlap=1536)
                y[:, c] = x[:L] if len(x) >= L else np.pad(x, (0, L - len(x)))
        sf.write(out_wav, y, sr, subtype="FLOAT")
        return {"ok": True, "models": used, "out": out_wav}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def probe_vocals():
    """Pick the vocal-only models that work on this PC (downloads them the first time) -> sep_models.json "vocals"."""
    import numpy as np
    import soundfile as sf
    tmp = tempfile.mkdtemp(prefix="vprobe_")
    try:
        sr = 44100
        t = np.arange(int(sr * 10)) / sr
        f0 = 220 * (1 + 0.01 * np.sin(2 * np.pi * 5 * t))                    # a sung tone with vibrato + harmonics
        ph = 2 * np.pi * np.cumsum(f0) / sr
        voice = sum((0.3 / k) * np.sin(k * ph) for k in range(1, 8)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t) ** 2)
        band = 0.15 * np.sin(2 * np.pi * 110 * t) + 0.1 * np.sin(2 * np.pi * 330 * t) + np.sin(2 * np.pi * 55 * t) * np.exp(-((t % 0.5) * 18))
        test = os.path.join(tmp, "probe.wav")
        sf.write(test, np.stack([voice + band, voice + band], 1).astype("float32") * 0.5, sr)
        ok, errs = [], {}
        for m in VOCAL_CANDIDATES:
            if len(ok) >= 2:
                break
            try:
                vocal_only(test, os.path.join(tmp, "v.wav"), m)
                ok.append(m)
                print(f"  vocal model OK: {m}", flush=True)
            except Exception as e:
                errs[m] = str(e)[-200:]
                print(f"  vocal model {m} not available: {str(e)[-120:]}", flush=True)
        cfg = _cfg()
        cfg["vocals"] = ok
        cfg.setdefault("errors", {}).update(errs)
        json.dump(cfg, open(CFG_PATH, "w", encoding="utf-8"), indent=1)
        return {"ok": bool(ok), "vocals": ok}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def probe():
    """Pick the best models that actually work on this PC (downloads them the first time)."""
    import numpy as np
    import soundfile as sf
    os.makedirs(LOG_DIR, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="sep_probe_")
    try:
        sr = 44100
        t = np.arange(int(sr * 12)) / sr
        kick = np.sin(2 * np.pi * 55 * t) * np.exp(-((t % 0.5) * 18))           # a kick every half second
        bass = 0.4 * np.sin(2 * np.pi * 82.4 * t)
        lead = 0.25 * np.sin(2 * np.pi * 440 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t))
        y = np.stack([kick + bass + lead, kick + bass + 0.8 * lead], 1).astype("float32") * 0.5
        test = os.path.join(tmp, "probe.wav")
        sf.write(test, y, sr)
        cfg = {"use": False, "stems": None, "dereverb": None, "errors": {}}
        try:
            old = json.load(open(CFG_PATH, encoding="utf-8"))
            cfg["use"] = bool(old.get("use"))          # keep the user's on/off choice
            if old.get("vocals"):
                cfg["vocals"] = old["vocals"]           # and the vocal models picked by --probe-vocals
        except Exception:
            pass
        for m in STEM_CANDIDATES:
            try:
                stems(test, os.path.join(tmp, "st"), m)
                cfg["stems"] = m
                print(f"  separator OK: {m}", flush=True)
                break
            except Exception as e:
                cfg["errors"][m] = str(e)[-200:]
                print(f"  separator {m} failed: {str(e)[-200:]}", flush=True)
        for m in DEREVERB_CANDIDATES:
            try:
                dereverb(test, os.path.join(tmp, "dry.wav"), m)
                cfg["dereverb"] = m
                print(f"  reverb remover OK: {m}", flush=True)
                break
            except Exception as e:
                cfg["errors"][m] = str(e)[-200:]
                print(f"  reverb remover {m} failed: {str(e)[-200:]}", flush=True)
        try:
            import torch
            cfg["gpu"] = bool(torch.cuda.is_available())
        except Exception:
            cfg["gpu"] = False
        json.dump(cfg, open(CFG_PATH, "w", encoding="utf-8"), indent=1)
        return {"ok": bool(cfg["stems"]), **cfg}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _cfg():
    try:
        return json.load(open(CFG_PATH, encoding="utf-8"))
    except Exception:
        return {}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--stems", nargs=2, metavar=("IN", "OUT_DIR"))
    ap.add_argument("--dereverb", nargs=2, metavar=("IN", "OUT"))
    ap.add_argument("--split-all", nargs=2, metavar=("IN", "OUT_DIR"))
    ap.add_argument("--vocals", nargs=2, metavar=("IN", "OUT"))
    ap.add_argument("--probe-vocals", action="store_true")
    ap.add_argument("--model", default="")
    a = ap.parse_args()
    try:
        if a.probe:
            r_ = probe()
            _out(r_)
            if not r_.get("ok"):
                sys.exit(1)   # the installer stops here instead of running the A/B test
        elif a.stems:
            _out(stems(a.stems[0], a.stems[1], a.model or _cfg().get("stems") or STEM_CANDIDATES[0]))
        elif a.split_all:
            c_ = _cfg()
            _out(split_all(a.split_all[0], a.split_all[1], a.model or c_.get("stems") or STEM_CANDIDATES[0], c_.get("dereverb") or ""))
        elif a.probe_vocals:
            r_ = probe_vocals()
            _out(r_)
            if not r_.get("ok"):
                sys.exit(1)
        elif a.vocals:
            _out(vocals_clean(a.vocals[0], a.vocals[1], [a.model] if a.model else (_cfg().get("vocals") or VOCAL_CANDIDATES[:2])))
        elif a.dereverb:
            _out(dereverb(a.dereverb[0], a.dereverb[1], a.model or _cfg().get("dereverb") or DEREVERB_CANDIDATES[0]))
        else:
            ap.print_help()
    except Exception as e:
        traceback.print_exc(file=sys.stderr)
        _out({"ok": False, "error": str(e)[-300:]})
        sys.exit(1)
