"""AI Music Studio - the Head of Quality's second ear: Meta Audiobox Aesthetics (0.1B model).
Scores audio 1-10 on four axes: PQ production quality, CE content enjoyment, CU content usefulness,
PC production complexity (descriptive, not good/bad). Runs in its OWN environment (.aes_venv).

  python aes_worker.py --probe            download + test, write logs/aes_models.json
  python aes_worker.py --score A.wav [B.mp3 ...]   -> per file: average + every 10 s slice
Prints one JSON line: {"ok": true, "files": {path: {"avg": {...}, "slices": [[t, {...}], ...]}}}
"""
import argparse
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import studio_paths as _sp
    LOG_DIR, FFMPEG = _sp.LOG_DIR, _sp.FFMPEG
except Exception:
    LOG_DIR, FFMPEG = os.path.join(HERE, "logs"), "ffmpeg"
CFG_PATH = os.path.join(LOG_DIR, "aes_models.json")
SR = 16000      # decoded to 16 kHz mono float - small and fast; the predictor resamples as it needs
SLICE = 10.0
AXES = ("PQ", "CE", "CU", "PC")


def _out(d):
    print(json.dumps(d), flush=True)


def _decode(path):
    import subprocess
    import numpy as np
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    return np.frombuffer(raw, dtype="float32").copy()


_PRED = {}


def _offline_if_cached():
    """19 Dec (a friend's log: retries to huggingface.co on a network that resets it): Setup downloaded the model - when
    its files are on disk, load them without asking the internet first."""
    import glob
    hub = os.environ.get("HF_HUB_CACHE") or os.path.join(os.environ.get("HF_HOME") or os.path.join(os.path.expanduser("~"), ".cache", "huggingface"), "hub")
    if glob.glob(os.path.join(hub, "models--facebook--audiobox-aesthetics", "snapshots", "*", "*")):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")


MODEL, MODEL_AT = "facebook/audiobox-aesthetics", "9b1dd8e5df9af7216e836a98974fe3b82c56ded6"


def _tested_model():
    """The folder of the model: one fixed version, its weights checked (checked_files.py) before they are opened."""
    from huggingface_hub import snapshot_download
    import checked_files
    want = dict(repo_id=MODEL, revision=MODEL_AT, allow_patterns=["config.json", "model.safetensors"])
    try:
        d = snapshot_download(local_files_only=True, **want)
        if not os.path.exists(os.path.join(d, "model.safetensors")):
            raise FileNotFoundError("model.safetensors")
    except Exception:
        d = snapshot_download(**want)
    checked_files.model(os.path.join(d, "model.safetensors"), MODEL)
    return d


def _predictor():
    if "p" not in _PRED:
        if "huggingface_hub" not in sys.modules:   # the setting is read when the hub library is first imported
            _offline_if_cached()
        from audiobox_aesthetics import infer
        here = _tested_model()
        kind = infer.AesMultiOutput
        load = kind.from_pretrained
        kind.from_pretrained = lambda *_a, **k: load(here, **k)          # the checked files, not whatever is newest on the internet
        try:
            _PRED["p"] = infer.initialize_predictor()
        finally:
            kind.from_pretrained = load
    return _PRED["p"]


def score(paths):
    import numpy as np
    import torch
    pred = _predictor()
    out = {}
    for p in paths:
        y = _decode(p)
        n = int(SLICE * SR)
        items, times = [], []
        for i in range(0, max(1, len(y) - n // 2), n):
            seg = y[i:i + n]
            if len(seg) < SR * 3:
                break
            items.append({"path": torch.from_numpy(seg).unsqueeze(0), "sample_rate": SR})
            times.append(round(i / SR, 1))
        res = pred.forward(items) if items else []
        res = [json.loads(r) if isinstance(r, str) else dict(r) for r in res]
        sl = [[t, {k: round(float(r[k]), 3) for k in AXES if k in r}] for t, r in zip(times, res)]
        avg = {k: round(float(np.mean([s[1][k] for s in sl if k in s[1]])), 3) for k in AXES if sl and k in sl[0][1]}
        out[p] = {"avg": avg, "slices": sl}
    return out


def probe():
    import numpy as np
    import soundfile as sf
    import tempfile
    os.makedirs(LOG_DIR, exist_ok=True)
    cfg = {"use": False, "ok": False}
    try:
        cfg["use"] = bool(json.load(open(CFG_PATH, encoding="utf-8")).get("use"))   # keep the user's on/off choice
    except Exception:
        pass
    d = tempfile.mkdtemp(prefix="aes_probe_")
    t = os.path.join(d, "probe.wav")
    x = np.arange(int(44100 * 12)) / 44100
    sf.write(t, (0.3 * np.sin(2 * np.pi * 220 * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 2 * x))).astype("float32"), 44100)
    try:
        r = score([t])[t]
        cfg.update(ok=bool(r["avg"]), sample=r["avg"])
        try:
            import torch
            cfg["gpu"] = bool(torch.cuda.is_available())
        except Exception:
            cfg["gpu"] = False
    except Exception as e:
        cfg["error"] = str(e)[-300:]
    finally:
        try:
            os.remove(t); os.rmdir(d)
        except Exception:
            pass
    json.dump(cfg, open(CFG_PATH, "w", encoding="utf-8"), indent=1)
    return cfg


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--score", nargs="+")
    a = ap.parse_args()
    try:
        if a.probe:
            r_ = probe()
            _out(r_)
            if not r_.get("ok"):
                sys.exit(1)
        elif a.score:
            _out({"ok": True, "files": score(a.score)})
        else:
            ap.print_help()
    except SystemExit:
        raise
    except Exception as e:
        traceback.print_exc(file=sys.stderr)
        _out({"ok": False, "error": str(e)[-300:]})
        sys.exit(1)
