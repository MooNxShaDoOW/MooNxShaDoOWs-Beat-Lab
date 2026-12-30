"""AI listening critic for the AI Music Studio.

Uses CLAP (laion/larger_clap_general, a sound- and music-trained audio<->text model) on the CPU to "listen" to a track:
  - which genre it actually sounds like (vs the genre that was asked for)
  - production impressions (mix, drums, energy, coherence, clarity) compared with the tracks MooNxShaDoOW LIKED
  - how close a remix still sounds to its original song
  - taste: which of MooNxShaDoOW's rated tracks it sounds closest to
It combines that with the measured numbers from trackcheck.py into a plain-language critique:
what is wrong, why it sounds that way, and what to ask for next.

Runs on the CPU so the GPU stays free for the music engine. Model is downloaded once to C:/ai_studio/models.
Run `python critic.py --selftest <file.mp3> ...` to test it on its own.
"""
import json
import os
import re
import subprocess
import sys
import threading
import time

import numpy as np

import club_form as CLUB_
import genre_ways as WAYS_
import judged_as as AS_
import safe_files as SF

# laion/larger_clap_music has broken published weights (equal scores for everything - known HF issue),
# so use the general CLAP (music + sound + speech); fall back to the original CLAP if it fails the sanity check.
MODEL_IDS = ["laion/larger_clap_general"]   # MooNxShaDoOW 17 Dec: ONLY this one - the reference library is measured with it;
# a silent fallback to another CLAP model made the beat-only references unreadable (same song -0.02 against itself)
STUDIO_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(STUDIO_DIR, "models", "clap")
FP16_FILE = os.path.join(MODEL_DIR, "clap_fp16.safetensors")   # 18 Dec (slim_studio.py): the same model at half size
LOG_DIR = os.path.join(STUDIO_DIR, "logs")
TASTE_FILE = os.path.join(LOG_DIR, "taste.json")        # MooNxShaDoOW's ratings + embeddings (small JSON)
SOURCES_FILE = os.path.join(LOG_DIR, "clap_sources.json")  # remix file -> embedding of its original song
RELEASES_FILE = os.path.join(LOG_DIR, "release_aspects.json")   # how REAL released songs score (every linked song)
# The marks of a beat are held against the real songs of its own genre (logs/genre_library.json, it comes with the studio). RELEASE_SEED is only for a sound without a genre,
# until 3 linked songs are measured.
QUALITY_ASPECTS = ("mix", "clarity", "drums")   # must beat the source; energy/groove are the link's character
# Composed beats are played from sampled instruments: the listening model scores them ~0.1 on 'clean recording' and
# 'punchy drums' whatever they sound like (44 of MooNxShaDoOW's ratings: no link, r ~ -0.15). Shown, never a problem.
# 24 Dec: 'groove' too. Every instrument moved up to 200 ms out of time, or the drums 3% faster than the band, scored HIGHER (.59 -> .64), a melody in the
# wrong key the same: it hears whether there are drums, not whether they play together. It was the "biggest fix" of half the beats and it was never true.
# (What it can't hear is checked on the notes themselves: the producer checks and the session player.)
INFO_ONLY = {"beat": ("clarity", "drums", "groove")}
INFO_WHY = {"groove": "info only; it can't hear timing or wrong notes (tested), so it isn't counted - those are checked on the notes themselves"}
# how much each problem counts towards the verdict (critical ones for the mode count 2)
MAJOR = {"glitch", "clicky", "phase", "level", "same", "offbeat", "flat_hooks", "taste"}


STUDIO_WAY = "on purpose: "   # a reason that starts with this is how the studio builds the genre, not something set in the Mixer


def _chosen(why) -> str:
    """'your Mixer choice (...)' - or, when nobody set it, that the beat is made that way on purpose (23 Dec)."""
    w = str(why)
    return w.rstrip(".") if w.startswith(STUDIO_WAY) else f"your Mixer choice ({w})"


def problem_weight(tag, mode):
    return 3.5 if tag in ("silent", "nearly_empty") else 1.5 if tag == "bare" else 2.0 if tag in CRITICAL.get(mode, ()) else 1.0 if tag in MAJOR else 0.5


def verdict_of(tags, mode):
    """GOOD / WEAK / BAD from the problems' weight - one small note no longer makes a beat WEAK
    (checked against MooNxShaDoOW's 44 ratings: BAD 4.9, WEAK 5.7, GOOD 6.9 on average)."""
    w = sum(problem_weight(t, mode) for t in tags)
    crit = set(tags) & set(CRITICAL.get(mode, ()))
    return "BAD" if (crit and w >= 2.5) or w >= 3 else "WEAK" if w >= 1 else "GOOD"
RELEASE_SEED = {"mix": 0.55, "clarity": 0.66, "drums": 0.55, "energy": 0.55, "groove": 0.55}
CLAP_SR = 48000
WIN_SEC = 10

_LOCK = threading.Lock()
FLOOR_STYLES = ("dance pop", "synth-pop", "drift phonk", "brazilian phonk", "jersey club", "house", "deep house", "tech house", "afro house")                      # a kick on every beat is what these styles are
_STATE = {"model": None, "proc": None, "error": None, "text_cache": {}}

sys.path.insert(0, STUDIO_DIR)
import genre_styles as _gs
GENRES = {g["name"]: g["clap"] for g in _gs.GENRES}          # label -> what the critic listens for
FAMILY = {g["name"]: g["family"] for g in _gs.GENRES}
GENRE_WORDS = [(g["pat"], g["name"]) for g in _gs.GENRES]     # request words -> label (specific first)

# (name, good description, bad description, what it means when it scores badly, what to ask for next)
ASPECTS = [
    ("mix", "a professionally mixed and mastered song with a clear, balanced sound",
     "a muddy, boomy, badly mixed song where the sounds mask each other",
     "the mix sounds cluttered/muddy - instruments fight for the same space",
     "Change my last beat -> Another take, or fewer instruments in the Mixer"),
    ("clarity", "a clean, high quality studio recording",
     "a noisy, distorted, low quality recording with digital artifacts",
     "it sounds rough / artifact-y (smeared or metallic highs)",
     "Change my last beat -> Another take"),
    ("drums", "a song with punchy, tight, powerful drums",
     "a song with weak, flat, buried drums",
     "the drums lack punch, so the beat doesn't hit",
     "Mixer -> Sound & feel -> Drum punch: Hard, or Change my last beat -> Another take"),
    ("energy", "an energetic, exciting, catchy song",
     "a dull, boring, repetitive song",
     "it sounds soft or muffled next to real songs - not much bite",   # (24 Dec: one bar looped all song long scored the same - it never heard "repetitive")
     "Change my last beat -> Brighter, or Mixer -> Sound & feel -> Drum punch: Hard"),
    ("groove", "a tight song where every instrument plays together in time",
     "a chaotic mess where the instruments clash and play out of time",
     "parts sound like they don't belong together (clashing or off-time)",
     "Change my last beat -> Another take (remixes: pick fewer instruments so the vocal has room)"),
]


# ---------------------------------------------------------------- model
def _load():
    """Load CLAP on the CPU once (downloads ~780 MB the first time). Returns (model, processor) or (None, None)."""
    with _LOCK:
        if _STATE["model"] is not None or _STATE["error"]:
            return _STATE["model"], _STATE["proc"]
        errors = []
        for mid in MODEL_IDS:
            try:
                model, proc = _load_one(mid)
                _STATE["model"], _STATE["proc"], _STATE["model_id"] = model, proc, mid
                _STATE["error"] = None
                break
            except Exception as e:   # no internet the first time, broken weights, ...
                errors.append(f"{mid}: {type(e).__name__}: {str(e)[:160]}")
        if _STATE["model"] is None:
            _STATE["error"] = " | ".join(errors)
        return _STATE["model"], _STATE["proc"]


MODEL_AT = {"laion/larger_clap_general": "ada0c23a36c4e8582805bb38fec3905903f18b41"}


def _load_one(mid, prefer_fp16=True):
    import torch
    from transformers import ClapModel, ClapProcessor, ClapConfig
    from huggingface_hub import hf_hub_download
    os.makedirs(MODEL_DIR, exist_ok=True)
    torch.set_num_threads(max(2, min(8, (os.cpu_count() or 4) // 2)))
    def _get(fn, *a):   # 19 Dec (a friend's log: dozens of 'connection forcibly closed' retries to huggingface.co on every
        try:            # start): Setup already downloaded the model - use the copy on disk, ask the internet only without one
            return fn(*a, cache_dir=MODEL_DIR, local_files_only=True)
        except Exception:
            return fn(*a, cache_dir=MODEL_DIR, **({"revision": MODEL_AT[mid]} if mid in MODEL_AT else {}))   # one fixed version
    proc = _get(ClapProcessor.from_pretrained, mid)
    cfg = _get(ClapConfig.from_pretrained, mid)
    model = ClapModel(cfg)
    if prefer_fp16 and os.path.exists(FP16_FILE):                       # the half-size copy, checked by slim_studio.py:
        from safetensors.torch import load_file                          # stored in half precision, computed in full
        sd = {k: (v.float() if v.is_floating_point() else v) for k, v in load_file(FP16_FILE).items()}
    else:
        import checked_files
        sd = torch.load(checked_files.model(_get(hf_hub_download, mid, "pytorch_model.bin"), mid), map_location="cpu", weights_only=True)
    res = model.load_state_dict(sd, strict=False)
    missing = [k for k in res.missing_keys if not k.endswith("position_ids")]
    if len(missing) > 5:
        raise RuntimeError(f"weights did not match ({len(missing)} missing, e.g. {missing[:3]})")
    model.eval()
    # sanity check: different descriptions must mean different things, and the scale must be trained
    with torch.no_grad():
        ti = proc(text=["heavy metal with distorted guitars", "a dog barking"], return_tensors="pt", padding=True)
        tf = model.get_text_features(**ti)
    tf = torch.nn.functional.normalize(getattr(tf, "pooler_output", tf), dim=-1)
    if float(tf[0] @ tf[1]) > 0.97 or float(model.logit_scale_t.detach().exp()) < 2.0:
        raise RuntimeError("gives meaningless results (broken weights)")
    return model, proc


def available():
    m, _ = _load()
    return m is not None


def warm_up_in_background():
    threading.Thread(target=_load, daemon=True).start()


def _decode(path, ffmpeg="ffmpeg", seconds=None):
    cmd = [ffmpeg, "-v", "error", "-i", path]
    if seconds:
        cmd += ["-t", str(seconds)]
    cmd += ["-ac", "1", "-ar", str(CLAP_SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def _windows(y, n=6):
    """n evenly spaced 10 s windows, skipping the first/last 5% (intro/fade)."""
    w = CLAP_SR * WIN_SEC
    if len(y) <= w:
        return [np.pad(y, (0, w - len(y)))]
    a, b = int(len(y) * 0.05), int(len(y) * 0.95) - w
    if b <= a:
        a, b = 0, len(y) - w
    starts = np.linspace(a, b, n).astype(int)
    return [y[s:s + w] for s in starts]


def _norm(v):
    v = np.asarray(v, dtype=np.float32)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


_EMB_CACHE = {}

def embed_audio(path, ffmpeg="ffmpeg", n=6):
    """Mean CLAP embedding of the track (unit vector), or None if CLAP is unavailable."""
    model, proc = _load()
    if model is None:
        return None
    try:
        st = os.stat(path)
        key = (os.path.abspath(path), st.st_size, int(st.st_mtime))
    except OSError:
        key = None
    if key in _EMB_CACHE:
        return _EMB_CACHE[key]
    emb = _embed_audio_uncached(path, ffmpeg, n)
    if key is not None:
        if len(_EMB_CACHE) > 64:
            _EMB_CACHE.clear()
        _EMB_CACHE[key] = emb
    return emb


def embed_like_records(path, ffmpeg="ffmpeg"):
    """The beat heard in the file format the reference songs were measured in (Opus, 128 kbit/s). The listening model hears the format too: held against the
    same songs, all of 43 beats came closer to their own genre this way, by .05 on average. None: this ffmpeg can't write it."""
    import tempfile
    try:
        with tempfile.TemporaryDirectory(prefix="ear_", ignore_cleanup_errors=True) as d:
            p = os.path.join(d, "beat.webm")
            subprocess.run([ffmpeg, "-v", "error", "-y", "-i", path, "-vn", "-c:a", "libopus", "-b:a", "128k", p], check=True, capture_output=True)
            return embed_audio(p, ffmpeg)
    except (OSError, subprocess.SubprocessError):
        return None


def _embed_audio_uncached(path, ffmpeg, n, gain_db=0.0):
    model, proc = _STATE["model"], _STATE["proc"]
    import torch
    y = _decode(path, ffmpeg)
    if gain_db:                                                               # (float: nothing clips)
        y = y * np.float32(10 ** (gain_db / 20))
    wins = _windows(y, n)
    with _LOCK, torch.no_grad():
        try:
            inp = proc(audios=wins, sampling_rate=CLAP_SR, return_tensors="pt")
        except TypeError:   # newer transformers renamed the argument
            inp = proc(audio=wins, sampling_rate=CLAP_SR, return_tensors="pt")
        feats = model.get_audio_features(**inp)
    feats = getattr(feats, "pooler_output", feats)
    return _norm(_norm(feats.cpu().numpy()).mean(axis=0))


def embed_text(texts):
    model, proc = _load()
    if model is None:
        return None
    import torch
    missing = [t for t in texts if t not in _STATE["text_cache"]]
    if missing:
        with _LOCK, torch.no_grad():
            inp = proc(text=missing, return_tensors="pt", padding=True)
            feats = model.get_text_features(**inp)
        feats = _norm(getattr(feats, "pooler_output", feats).cpu().numpy())
        for t, f in zip(missing, feats):
            _STATE["text_cache"][t] = f
    return np.stack([_STATE["text_cache"][t] for t in texts])


def _scale():
    m = _STATE["model"]
    try:
        return float(m.logit_scale_t.detach().exp().item())
    except Exception:
        return 30.0


def _softmax(x):
    x = np.asarray(x, dtype=np.float64)
    e = np.exp(x - x.max())
    return e / e.sum()


# ---------------------------------------------------------------- listening
def target_genres(text):
    """Genres named in a request / file name, e.g. 'DarkSlavicTrap' -> ['trap', 'slavic folk'] (one per family)."""
    t = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(text or ""))
    out, fams = [], set()
    for pat, g in GENRE_WORDS:
        if FAMILY[g] not in fams and re.search(pat, t, re.I):
            out.append(g)
            fams.add(FAMILY[g])
    return out


def genre_scores(emb):
    keys = list(GENRES)
    T = embed_text([f"{GENRES[k]}" for k in keys])
    p = _softmax(_scale() * (T @ emb))
    return dict(sorted(zip(keys, p.tolist()), key=lambda kv: -kv[1]))


# ---------------------------------------------------------------- instruments (what a song is played with)
INSTRUMENTS = {   # short name -> what the listening model is asked about
    "808 bass": "a deep distorted 808 bass", "sub bass": "a clean deep sub bass", "bass guitar": "an electric bass guitar line",
    "synth bass": "a funky synthesizer bass line", "upright bass": "an acoustic upright bass",
    "trap hi-hats": "fast rolling trap hi-hats", "drum machine": "a classic drum machine beat",
    "live drums": "a live acoustic drum kit", "sampled breakbeat": "a dusty sampled breakbeat with boom bap drums",
    "drill drums": "sliding drill drums with syncopated snares", "one drop drums": "reggae one drop drums with rimshots",
    "claps": "hand claps", "piano": "a piano", "electric piano": "a warm electric piano rhodes",
    "organ": "an organ", "synth lead": "a bright synthesizer lead melody", "whistle synth": "a high-pitched sliding g-funk minimoog whistle synth lead",
    "synth pad": "soft atmospheric synth pads", "distorted synth": "aggressive distorted synths",
    "plucks": "short plucked synth notes", "bells": "bell melodies", "strings": "orchestral strings",
    "violin": "a solo violin", "choir": "a choir", "brass": "brass horns", "saxophone": "a saxophone",
    "flute": "a flute", "acoustic guitar": "an acoustic guitar", "clean electric guitar": "a clean electric guitar",
    "skank guitar": "offbeat reggae skank guitar chops", "distorted guitar": "heavy distorted electric guitars",
    "harp": "a harp", "marimba": "a marimba", "steel drums": "caribbean steel drums",
    "vocal chops": "chopped vocal samples", "talkbox": "a talkbox voice", "vinyl samples": "soul samples with vinyl crackle",
    "scratches": "turntable scratching", "oud": "an oud", "darbuka": "darbuka hand drums", "sitar": "a sitar",
    "accordion": "an accordion", "kalimba": "a kalimba",
    "cowbell": "a distorted 808 cowbell melody", "dembow drums": "reggaeton dembow drum rhythm",
    "dancehall drums": "digital dancehall riddim drums", "log drum": "deep pitched log drum bass",
    "shakers": "shakers and shekere percussion", "congas": "congas and bongos", "talking drum": "a talking drum",
    "four on the floor": "a four on the floor house kick with offbeat open hi-hats", "synth stabs": "house chord stabs",
    "wobble bass": "a wobbling growling dubstep bass", "reese bass": "a dark detuned reese bass",
    "amen break": "fast chopped amen breakbeat drums", "gated drums": "80s drums with gated reverb snare",
    "arpeggiator": "a pulsing arpeggiated synthesizer", "supersaw": "a huge supersaw synth lead",
    "double kick": "fast double kick drums", "nylon guitar": "a spanish nylon string guitar",
    "rock drums": "a hard hitting rock drum kit with crash cymbals",
    "qanun": "a qanun zither", "ney": "a breathy ney flute", "riqq": "a riqq tambourine", "balalaika": "a balalaika",
    "jazz drums": "jazz drums with brushes and a swinging ride cymbal", "khaleeji percussion": "gulf arabic hand drums and group claps",
    "mizmar": "a loud mizmar reed horn", "santur": "a santur hammered dulcimer", "tabla": "a fast arabic tabla drum",
    "arabic keyboard": "an arabic keyboard synth playing quarter tones",
    "tuba": "a tuba and brass band oompah", "clarinet": "a clarinet",
    "pedal steel": "a crying pedal steel guitar", "fiddle": "a country fiddle", "banjo": "a picked banjo",
    "twang guitar": "a twangy telecaster electric guitar",
    # MooNxShaDoOW 18 Dec: the studio plays these now - the ear must know them too
    "vibraphone": "a vibraphone played with soft mallets", "tubular bells": "ringing tubular bells and chimes",
    "wurlitzer": "a wurlitzer electric piano", "wah guitar": "a funky wah-wah electric guitar",
    "chiptune lead": "an 8-bit video game chiptune synth melody",
}


def set_instrument_baseline(embs):
    """Calibrate the ear on a pool of real songs (all genres): how strongly each instrument description matches
    TYPICAL music. Some descriptions (e.g. 'an oud') match almost everything - without this they'd be 'heard' in
    every song. After this, an instrument counts only when a track has clearly MORE of it than typical music."""
    names = list(INSTRUMENTS)
    T = embed_text([INSTRUMENTS[n] for n in names])
    E = [np.asarray(e, dtype=np.float64) for e in embs if e is not None and len(e) == (T.shape[1] if T is not None else -1)]
    if T is None or len(E) < 20:
        return False
    E = np.stack([e / (np.linalg.norm(e) + 1e-9) for e in E])
    S = E @ T.T                                   # songs x instruments
    _STATE["instr_base"] = (S.mean(axis=0), S.std(axis=0) + 1e-6, len(E))
    return True


def instrument_scores(emb, top=6, z_min=0.6):
    """The instruments the listening model hears most, strongest first: {name: how clearly (z-score)}.
    With a baseline: how far ABOVE typical music each instrument is (per instrument), so always-on matches drop out."""
    if emb is None:
        return {}
    names = list(INSTRUMENTS)
    T = embed_text([INSTRUMENTS[n] for n in names])
    if T is None:
        return {}
    e = np.asarray(emb, dtype=np.float64)
    if e.shape[0] != T.shape[1]:
        return {}
    s = T @ (e / (np.linalg.norm(e) + 1e-9))
    base = _STATE.get("instr_base")
    if base is not None and len(base[0]) == len(s):
        s = s - base[0]   # minus what typical music scores for each instrument (the always-on matches drop out)
    z = (s - s.mean()) / (s.std() + 1e-9)
    order = np.argsort(-z)
    return {names[i]: round(float(z[i]), 2) for i in order[:top] if z[i] >= z_min}


def instruments_of(path, ffmpeg="ffmpeg", top=6):
    try:
        return instrument_scores(embed_audio(path, ffmpeg), top=top)
    except Exception:
        return {}


def aspect_scores(emb):
    """0..1 per aspect: probability CLAP prefers the 'good' description over the 'bad' one."""
    out = {}
    for name, good, bad, *_ in ASPECTS:
        T = embed_text([good, bad])
        out[name] = float(_softmax(_scale() * (T @ emb))[0])
    return out


# ---------------------------------------------------------------- the yardstick: real releases
def remember_release(name, aspects):
    """Every linked song is a real release - store how it scores, so 'clean' means 'as clean as a release'."""
    if not aspects:
        return
    try:
        with SF.changing(RELEASES_FILE):
            data = SF.read(RELEASES_FILE, {}, strict=True)
            data[str(name)[:120]] = {"aspects": {k: round(float(v), 3) for k, v in aspects.items()}, "t": int(time.time())}
            if len(data) > 40:
                for k in sorted(data, key=lambda k_: data[k_].get("t", 0))[:len(data) - 40]:
                    data.pop(k, None)
            SF.write(RELEASES_FILE, data)
    except Exception:
        pass


GENRE_BASE = {}   # genre -> (medians, how many songs, spread)


def genre_base(genre):
    """How the genre's own records score on the same marks - with their vocals taken out, like a beat. 23 Dec: "typical releases" were four songs, two of them
    counted twice and one of those hard rock (Welcome To The Jungle, energy 0.8): every calm beat was "flat and repetitive" next to it.
    -> (medians, number of songs, 20th percentiles) or (None, 0, None) with fewer than five measured songs."""
    g = str(genre or "").strip().lower()
    refs = [x for x in ((_read_json(os.path.join(LOG_DIR, "genre_library.json"), {}).get(g) or {}).get("refs") or [])
            if x.get("emb_beat") and not x.get("outlier") and x.get("emb_model") in MODEL_IDS]
    if len(refs) < 5:
        return None, 0, None
    key = (g, len(refs), str(refs[0].get("title")), str(refs[-1].get("title")))
    if key not in GENRE_BASE:
        rows = []
        for x in refs:
            e = np.asarray(x["emb_beat"], dtype=np.float32)
            rows.append(aspect_scores(e / (np.linalg.norm(e) + 1e-9)))
        GENRE_BASE[key] = ({k: float(np.median([q[k] for q in rows])) for k in rows[0]}, len(rows), {k: float(np.percentile([q[k] for q in rows], 20)) for k in rows[0]})
    return GENRE_BASE[key]


def low_of(genre):
    """How much of a beat may sit under 120 Hz before it is mud: the heavy fifth of the genre's own songs (rage has 77 to 95% there, and a beat with 85% was called muddy).
    Never under 85%, never over 92%; 85% where there are fewer than five measured songs."""
    refs = (_read_json(os.path.join(LOG_DIR, "genre_library.json"), {}).get(str(genre or "").strip().lower()) or {}).get("refs") or []
    lows = [x["profile_beat"]["bass"] for x in refs if (x.get("profile_beat") or {}).get("bass") is not None and not x.get("outlier")]
    return float(np.clip(np.percentile(lows, 80), .85, .92)) if len(lows) >= 5 else .85


#  the calm fifth of official instrumentals: as quiet in energy as that is still the genre. Its songs with the singer taken out read higher in these three
CALM = {"trap": .44, "hip hop": .38, "boom bap": .25}


def soft_under(genre, ref):
    """Under this mark a beat is called soft."""
    return min(ref - 0.15, CALM.get(str(genre or "").strip().lower(), 9.0))


def level_gap(genre, lufs):
    """How much quieter this beat is than the genre's own records without vocals (0-4 dB). The listening model likes loud - 6 dB more moved "energy" from 0.38 to
    0.53 on six beats - so a beat kept at -14 LUFS on purpose is heard at THEIR level before the two are compared."""
    refs = (_read_json(os.path.join(LOG_DIR, "genre_library.json"), {}).get(str(genre or "").strip().lower()) or {}).get("refs") or []
    ls = [x["profile_beat"]["lufs"] for x in refs if (x.get("profile_beat") or {}).get("lufs") is not None and not x.get("outlier")]
    if lufs is None or len(ls) < 5:
        return 0.0
    return float(np.clip(np.median(ls) - float(lufs), 0.0, 4.0))


def release_base():
    """Median aspect scores of the real releases measured so far (seeded until there are 3)."""
    data = _read_json(RELEASES_FILE, {})
    rows = [v["aspects"] for v in data.values() if v.get("aspects")]
    if len(rows) < 3:
        return dict(RELEASE_SEED), len(rows)
    return {k: float(np.median([r.get(k, RELEASE_SEED[k]) for r in rows])) for k in RELEASE_SEED}, len(rows)


def clarity_bar(ref_path=None, ffmpeg="ffmpeg"):
    """A take is 'release-clean' when its clarity is within 0.10 of a typical release - and, with a link,
    at least as clean as the upload itself (a link sets the vibe, never a lower bar)."""
    bar = release_base()[0]["clarity"] - 0.10
    if ref_path and os.path.exists(str(ref_path)):
        try:
            re_ = _ref_emb(ref_path, ffmpeg)
            if re_ is not None:
                bar = max(bar, aspect_scores(re_)["clarity"] - 0.05)
        except Exception:
            pass
    return bar


def segment_listen(path, ffmpeg="ffmpeg", win=10.0, span=None, instruments=None, avoid=None):
    """The team's detailed listen: every 10 s of the beat, one pass of the listening model, judged by each role.
    [{t, clarity, mix, drums, heard{instrument: z}, palette (share of the genre's instruments heard), off [..]}]"""
    pairs = _window_feats(path, ffmpeg, win, only_cached=bool(span))
    if span:   # only the stretches that overlap (t0, t1) - from the cache, else just those few windows
        pairs = ([(t, f) for t, f in pairs if t < span[1] and t + win > span[0]] if pairs
                 else _segment_embs_raw(path, ffmpeg, win, span))
    if not pairs:
        return []
    starts = [t * CLAP_SR for t, _ in pairs]
    F = [f for _, f in pairs]
    out = []
    for i, f in enumerate(F):
        asp = aspect_scores(f)
        heard = instrument_scores(f, top=8, z_min=0.3)
        out.append({"t": starts[i] / CLAP_SR, "clarity": float(asp.get("clarity", 0.0)), "mix": float(asp.get("mix", 0.0)),
                    "drums": float(asp.get("drums", 0.0)), "heard": heard,
                    "palette": (sum(1 for n in instruments if n in heard) / len(instruments)) if instruments else None,
                    "off": [n for n in (avoid or []) if n in list(heard)[:5]]})
    return out


_WIN_CACHE = {}


def _window_feats(path, ffmpeg="ffmpeg", win=10.0, only_cached=False):
    """[(start_sec, unit embedding)] of every whole `win` s stretch, computed ONCE per file version and reused by every
    listener (timeline, specialists, clarity checks): the listening model runs on the CPU, each pass costs ~20 s."""
    try:
        st = os.stat(path)
        key = (os.path.abspath(path), st.st_size, st.st_mtime, float(win))
    except OSError:
        key = None
    if key and key in _WIN_CACHE:
        return _WIN_CACHE[key]
    if only_cached:
        return []
    out = _segment_embs_raw(path, ffmpeg, win)
    if key and out:
        if len(_WIN_CACHE) > 24:
            _WIN_CACHE.clear()
        _WIN_CACHE[key] = out
    return out


def segment_embs(path, ffmpeg="ffmpeg", win=10.0):
    """[(start_sec, unit embedding)] for every whole 10 s stretch - the specialists' section-by-section ear."""
    return list(_window_feats(path, ffmpeg, win))


def _segment_embs_raw(path, ffmpeg="ffmpeg", win=10.0, span=None):
    model, proc = _load()
    if model is None:
        return []
    import torch
    y = _decode(path, ffmpeg)
    w = int(CLAP_SR * win)
    starts = list(range(0, max(1, len(y) - w + 1), w))
    if span:
        starts = [st for st in starts if st / CLAP_SR < span[1] and (st + w) / CLAP_SR > span[0]]
    starts = [st for st in starts if len(y[st:st + w]) == w]
    wins = [y[s:s + w] for s in starts]
    out = []
    with _LOCK, torch.no_grad():
        for i in range(0, len(wins), 8):
            try:
                inp = proc(audios=wins[i:i + 8], sampling_rate=CLAP_SR, return_tensors="pt")
            except TypeError:
                inp = proc(audio=wins[i:i + 8], sampling_rate=CLAP_SR, return_tensors="pt")
            f = model.get_audio_features(**inp)
            out.append(_norm(getattr(f, "pooler_output", f).cpu().numpy()))
    if not out:
        return []
    F = np.concatenate(out)
    return [(starts[i] / CLAP_SR, F[i]) for i in range(len(F))]


def embed_span(path, t0, t1, ffmpeg="ffmpeg"):
    """Unit embedding of one stretch [t0, t1) (its middle 10 s) - how a patch candidate sounds."""
    model, proc = _load()
    if model is None:
        return None
    import torch
    cmd = [ffmpeg, "-v", "error", "-ss", f"{max(0.0, float(t0)):.3f}", "-t", f"{max(0.5, float(t1) - float(t0)):.3f}", "-i", path,
           "-ac", "1", "-ar", str(CLAP_SR), "-f", "f32le", "-"]
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()
    w = int(CLAP_SR * WIN_SEC)
    if len(y) > w:
        s0 = (len(y) - w) // 2
        y = y[s0:s0 + w]
    else:
        y = np.pad(y, (0, w - len(y)))
    with _LOCK, torch.no_grad():
        try:
            inp = proc(audios=[y], sampling_rate=CLAP_SR, return_tensors="pt")
        except TypeError:
            inp = proc(audio=[y], sampling_rate=CLAP_SR, return_tensors="pt")
        f = model.get_audio_features(**inp)
    return _norm(getattr(f, "pooler_output", f).cpu().numpy())[0]


# ---------------------------------------------------------------- taste memory
def _read_json(p, default):
    """To look something up. Before a save: SF.read(..., strict=True) (safe_files.py)."""
    return SF.read(p, default)


def _taste(strict=False):
    return SF.read(TASTE_FILE, {"tracks": {}}, strict, lambda d: isinstance(d.get("tracks"), dict))


def rate(path, liked, reason="", ffmpeg="ffmpeg"):
    """Remember MooNxShaDoOW's verdict on a track (embedding + aspects + reason). Returns a short confirmation."""
    emb = embed_audio(path, ffmpeg)
    if emb is None:
        return f"could not listen ({_STATE['error']})"
    row = {
        "model": _STATE.get("model_id"), "liked": bool(liked), "reason": str(reason or "")[:300], "time": time.strftime("%Y-%m-%d %I:%M %p"),
        "emb": [round(float(x), 5) for x in emb], "aspects": {k: round(v, 4) for k, v in aspect_scores(emb).items()},
    }
    try:
        with SF.changing(TASTE_FILE):
            taste = _taste(strict=True)
            taste["tracks"][os.path.basename(path)] = row
            SF.write(TASTE_FILE, taste)
    except OSError as e:
        return f"not saved: the list of your ratings can't be opened right now - say it again in a moment ({e.strerror or e})"
    n_l = sum(1 for t in taste["tracks"].values() if t["liked"])
    return f"saved: {'LIKED' if liked else 'DISLIKED'} {os.path.basename(path)} ({n_l} liked / {len(taste['tracks']) - n_l} disliked on file)"


# the default mix target when no song is linked
# no-link target = a clean modern mix (NOT MooNxShaDoOW's taste - his taste only comes from what he says)
SEED_TASTE_PROFILE = {"bass": 0.55, "high": 0.035, "width": 0.30, "punch_db": 9.5, "movement_db": 3.5, "lufs": -11.0}   # typical of 13 real releases


def taste_profile():
    """The no-link mix target: a clean modern mix, adjusted only by tracks MooNxShaDoOW SAID he liked (when they carry a profile)."""
    profs = [v["profile"] for v in _taste_tracks().values() if v.get("liked") and v.get("profile")]
    out = {}
    for k, base in SEED_TASTE_PROFILE.items():
        vals = [base] * 3 + [float(p[k]) for p in profs if p.get(k) is not None]
        out[k] = float(np.median(vals))
    out["n_refs"] = len(profs)
    return out


def genre_mix_target(genre, variety=0):
    """The mix target for a genre: its reference songs' medians (the same numbers the composer aims at - composer.ref_targets),
    on top of the clean modern mix for anything they don't measure. None when the genre has under 5 measured songs.
    MooNxShaDoOW 18 Dec: phonk was aimed at 73% bass (its references) and then marked BAD for being heavier than a
    generic 55% mix - the studio argued with itself. Now both sides use the genre's own references."""
    g = (genre or "").strip().lower()
    if not g:
        return None
    try:
        import composer as _cmp
        T = _cmp.ref_targets(g)
    except Exception:
        T = {}
    if not T or "bass" not in T:
        return None
    out = dict(taste_profile())
    # 19 Dec: the top end too - 'darker top (1.5% vs 3.5%)' compared every genre with one generic mix; trap records
    # sit at 2.4%, phonk 1.5%, lo-fi 0.4%
    out.update({k: float(v) for k, v in T.items() if k in ("bass", "width", "punch_db", "high")})   # loudness stays the studio's
    if _STATE.get("modern"):                                                  # version 72: g-funk with today's sound is held against today's records
        import aims as _aims
        out.update({k: float(np.median([x["profile"][k] for x in _aims.MODERN.get(g) or []])) for k in ("bass", "width", "punch_db", "high") if _aims.MODERN.get(g)})
        if _aims.MODERN.get(g):
            lows_ = [x["profile"]["bass"] for x in _aims.MODERN[g]]
            out["bass_ok"] = (min(lows_), max(lows_))                         # anywhere those records are is right
    out["genre_refs"] = True                                                                  # safe level, not the refs'
    if int(variety or 0) >= 55:   # the same low end the composer aims at: the instrumentals', not that of songs with a singer
        import aims as _aims
        out["bass"] = out["bass"] if _STATE.get("modern") else _aims.bare(g, out["bass"])   # (the modern ones have no singer)
        if g in _aims.BARE and not _STATE.get("modern"):
            out["bass_ok"] = _aims.BARE[g][1]                                 # anywhere the instrumentals are is right
    try:   # 23 Dec: a style that leaves its low end lighter on purpose (styles.low) is measured against that, not its parent's records
        import styles as _sty
        if (_sty.STYLES.get(_STATE.get("style") or "") or {}).get("parent") == g and _sty.low(_STATE["style"]):
            out["bass"] = _sty.low(_STATE["style"])
            out.pop("bass_ok", None)
    except Exception:
        pass
    try:   # a style with five measured songs of its own is compared with those: house was "heavier than the pop references", and it should be
        import aims as _aims
        import styles as _sty
        s_ = _STATE.get("style") or ""
        R = _aims.style_refs(s_) if (_sty.STYLES.get(s_) or {}).get("parent") == g else []
        if len(R) >= 5:
            out.update({k: float(np.median([x["profile"][k] for x in R])) for k in ("bass", "width", "punch_db", "high")})
            out["of"] = s_
            out.pop("bass_ok", None)
    except Exception:
        pass
    return out


def _mix_notes(bp, target, what):
    """Producer notes: this beat's mix vs a target mix (the linked song, or MooNxShaDoOW's taste). Returns (notes, big)."""
    notes, big = [], []
    db = bp["bass"] - target["bass"]
    lo_, hi_ = target.get("bass_ok") or (1, 0)
    if abs(db) >= 0.08 and not lo_ <= bp["bass"] <= hi_:
        t = f"{'heavier' if db > 0 else 'lighter'} low end ({bp['bass'] * 100:.0f}% vs {target['bass'] * 100:.0f}%)"
        notes.append(t)
        if abs(db) >= 0.15:
            big.append(t)
    hr = (bp["high"] + 0.002) / (target["high"] + 0.002)
    by_design = hr > 1 and target["high"] < 0.028 and bp["high"] <= 0.08   # a dark upload: release-clear on purpose
    # 22 Dec (MooNxShaDoOW: keep the hats quiet and soft - they clicked - and stop marking it): a composed beat's darker
    # top comes from the hats he asked for, so it is his choice (like his Mixer settings) - said, never counted as a fault
    his_hats = hr < 1 and bool(_STATE.get("composed")) and bool(target.get("genre_refs"))
    if (hr >= 2 or hr <= 0.5) and not by_design:
        t = f"{'brighter' if hr > 1 else 'darker'} top ({bp['high'] * 100:.1f}% highs vs {target['high'] * 100:.1f}%)" \
            + (" - your quiet, soft hats (your choice)" if his_hats else "")
        notes.append(t)
        if (hr >= 3.5 or hr <= 0.3) and not his_hats:
            big.append(t)
    dw = bp["width"] - target["width"]
    if abs(dw) >= 0.15 and not (dw > 0 and target["width"] < 0.22 and bp["width"] <= 0.5):   # release width on purpose
        t = f"{'wider' if dw > 0 else 'narrower'} stereo ({bp['width']:.2f} vs {target['width']:.2f})"
        notes.append(t)
        if abs(dw) >= 0.3:
            big.append(t)
    dp = bp.get("punch_db", 0) - target.get("punch_db", 0)
    if abs(dp) >= 1.5:
        t = (f"{'cleaner, less squashed' if dp > 0 else 'more squashed, hits stick out less'} "
             f"(punch {bp['punch_db']:.1f} vs {target['punch_db']:.1f} dB)")
        notes.append(t)
        if abs(dp) >= 3.0 and not (dp > 0 and target.get("genre_refs")):   # cleaner than over-squashed releases: on purpose
            big.append(t)
    if bp.get("lufs") is not None and target.get("lufs") is not None and abs(bp["lufs"] - target["lufs"]) >= 2.5 \
            and not (_STATE.get("level_lo") and float(_STATE["level_lo"]) <= bp["lufs"] < target["lufs"]):   # (the calm level is our choice)
        notes.append(f"{'louder' if bp['lufs'] > target['lufs'] else 'quieter'} ({bp['lufs']:.1f} vs {target['lufs']:.1f} LUFS"
                     + (" - fine, the studio masters to -11" if what == "the original" else "") + ")")
    return notes, big


def remember_source(out_mp3, source_path, ffmpeg="ffmpeg", backing_path=None):
    """At remix time: store the original song's embedding (to judge "still the same song?") and the embedding of the
    NEW instrumental without vocals (to judge the genre - rap on top would always pull it towards hip hop)."""
    try:
        emb = embed_audio(source_path, ffmpeg)
        if emb is None:
            return
        entry = {"model": _STATE.get("model_id"), "emb": [round(float(x), 5) for x in emb]}
        has_backing = bool(backing_path and os.path.exists(backing_path))
        bk = embed_audio(backing_path, ffmpeg) if has_backing else None   # (listened to before the list is opened: nobody waits for it)
        if bk is not None:
            entry["backing"] = [round(float(x), 5) for x in bk]
        with SF.changing(SOURCES_FILE):
            data = SF.read(SOURCES_FILE, {}, strict=True)
            if not has_backing and _same_model(data.get(os.path.basename(out_mp3))) and "backing" in data[os.path.basename(out_mp3)]:
                entry["backing"] = data[os.path.basename(out_mp3)]["backing"]   # keep it when only renaming
            data[os.path.basename(out_mp3)] = entry
            if len(data) > 300:   # keep the file small
                data = dict(list(data.items())[-300:])
            SF.write(SOURCES_FILE, data)
    except Exception:
        pass


def _same_model(v):
    return isinstance(v, dict) and v.get("model") == _STATE.get("model_id")


def _taste_tracks():
    """MooNxShaDoOW's taste = ONLY what he actually said ("I like it", "poor", "best one"). Not file labels, not keeping or
    deleting files, not the songs he links (references for one beat, not proof he likes them)."""
    return {k: v for k, v in _taste()["tracks"].items()
            if _same_model(v) and v.get("source") != "reference" and v.get("reason") != "marked good in the file name"}


def rename_source(old_path, new_path):
    """A remake replaced a rejected take: move its stored original/backing data to the final file name."""
    try:
        o, n = os.path.basename(old_path), os.path.basename(new_path)
        with SF.changing(SOURCES_FILE):
            data = SF.read(SOURCES_FILE, {}, strict=True)
            if o in data:
                data[n] = data.pop(o)
                SF.write(SOURCES_FILE, data)
    except Exception:
        pass


def _taste_view(emb, name):
    tracks = {k: v for k, v in _taste_tracks().items() if k != name}
    if not tracks:
        return None
    sims = sorted(((float(np.dot(emb, np.asarray(v["emb"]))), k, v) for k, v in tracks.items()), key=lambda x: -x[0])
    liked = [s for s in sims if s[2]["liked"]]
    disliked = [s for s in sims if not s[2]["liked"]]
    base_aspects = {}
    if liked:
        for a in liked[0][2]["aspects"]:
            base_aspects[a] = float(np.mean([s[2]["aspects"].get(a, 0.5) for s in liked]))
    return {
        "closest_liked": liked[0] if liked else None,
        "closest_disliked": disliked[0] if disliked else None,
        "lean": (liked[0][0] if liked else 0.0) - (disliked[0][0] if disliked else 0.0),
        "liked_aspects": base_aspects, "n_liked": len(liked), "n_disliked": len(disliked),
    }


# ---------------------------------------------------------------- the critique
# What matters most in each studio mode (weights for the take score):
#   beat    = Mode 1 instrumental: must sound like the requested genre, good production
#   swap    = Mode 2A same beat, new instruments: must still BE the same song, rap tight on the drums
#   restyle = Mode 2B new genre: must sound like the NEW genre, rap still on the beat, song still recognisable
#   check   = a file checked later (no mode known)
MODE_WEIGHTS = {
    "beat":    {"genre": 1.0, "same": 0.0, "aspects": 1.0, "taste": 2.0, "lock": 0.0},
    "swap":    {"genre": 0.4, "same": 2.0, "aspects": 0.8, "taste": 1.0, "lock": 8.0},
    "restyle": {"genre": 1.0, "same": 0.8, "aspects": 0.8, "taste": 1.0, "lock": 8.0},
    "check":   {"genre": 0.8, "same": 1.0, "aspects": 1.0, "taste": 1.5, "lock": 6.0},
}
# problems that make a take BAD on their own, per mode
CRITICAL = {
    "beat": {"muddy", "thin", "vibe"},
    "swap": {"muddy", "thin", "same", "offbeat"},
    "restyle": {"muddy", "thin", "vibe", "offbeat"},
    "check": {"muddy", "thin", "vibe", "same", "offbeat", "level"},
}


_REF_CACHE = {}
_REF_PROF = {}


def _ref_profile(ref_path, ffmpeg):
    if ref_path not in _REF_PROF:
        sys.path.insert(0, STUDIO_DIR)
        import trackcheck as _tcm
        p = _tcm.mix_profile(ref_path, ffmpeg)
        try:   # how steady the ORIGINAL's pulse is (distorted 808 styles read "loose" by nature)
            p["steadiness"] = float(_tcm.analyze_track(ref_path, None, ffmpeg).get("steadiness"))
        except Exception:
            pass
        if len(_REF_PROF) > 20:
            _REF_PROF.clear()
        _REF_PROF[ref_path] = p
    return _REF_PROF[ref_path]


def _ref_emb(ref_path, ffmpeg):
    key = (ref_path, _STATE.get("model_id"))
    if key not in _REF_CACHE and len(_REF_CACHE) > 20:   # one entry per linked song; never grows without limit
        _REF_CACHE.clear()
    if key not in _REF_CACHE:
        try:
            _REF_CACHE[key] = embed_audio(ref_path, ffmpeg)
        except Exception:
            _REF_CACHE[key] = None
    return _REF_CACHE[key]


def audition_score(path, ref_path=None, ffmpeg="ffmpeg", detail=False, anchors=None, instruments=None, avoid=None,
                   composed=False):
    """Quick ear for picking between raw takes BEFORE mixing (a few seconds each): production quality as the listening
    model hears it, closeness to the linked song, and closeness to what MooNxShaDoOW likes."""
    emb = embed_audio(path, ffmpeg)
    if emb is None:
        return (0.0, None) if detail else 0.0
    asp = aspect_scores(emb)
    if composed:   # sampled instruments: 'clean' / 'punchy' don't separate good from bad compositions (see INFO_ONLY)
        sc = float(np.mean([v for k, v in asp.items() if k not in INFO_ONLY["beat"]]))
    else:
        sc = float(np.mean(list(asp.values()))) + 1.0 * asp["clarity"]   # clean sound counts double when picking an AI take
    if ref_path and os.path.exists(str(ref_path)):
        re_ = _ref_emb(ref_path, ffmpeg)
        if re_ is not None:
            sc += 2.5 * float(np.dot(emb, re_))   # 'like <link>' = very similar: closeness to the link weighs most
    if anchors:   # the genre's sweet spot: closest to its reference songs / MooNxShaDoOW's examples
        sc += 1.0 * max(float(np.dot(emb, np.asarray(x) / (np.linalg.norm(x) + 1e-9))) for x in anchors)
    if instruments:   # the genre's instruments (from its reference songs / MooNxShaDoOW's examples): don't drift away from them
        heard = instrument_scores(emb, top=8, z_min=0.3)
        sc += 0.6 * sum(1 for n in instruments if n in heard) / len(instruments)
    if avoid:   # instruments that don't belong in the genre: a take that brings them in loses points
        # off-genre sounds (e.g. an amen break in khaleeji) cost a take more: re-rendering bars rarely removes them
        top_ = list(instrument_scores(emb, top=8, z_min=0.6))
        sc -= 0.8 * sum(1 for n in avoid if n in top_)
    tv = _taste_view(emb, os.path.basename(path))
    if tv:
        sc += 0.5 * float(tv["lean"])
    return (sc, asp["clarity"]) if detail else sc


STOP = None   # the studio's stop point: Stop is noticed between the listening steps too (23 Dec)


def evaluate(path, numbers=None, genre_hint="", mode="check", ffmpeg="ffmpeg", ref_path=None):
    """Listen + measure. Returns {verdict, score, problems:[(tag,text)], works, lines, tips, listened}."""
    mode = mode if mode in MODE_WEIGHTS else "check"
    W = MODE_WEIGHTS[mode]
    name = os.path.basename(path)
    problems, works, tips, lines = [], [], [], []
    score = 0.0
    r = numbers or {}

    # --- measured facts (from trackcheck)
    if r:
        b, hi, w, st = r.get("bass_share", .3), r.get("high_share", .05), r.get("width", .5), r.get("steadiness", .5)
        ref_b = 0.0
        if ref_path and os.path.exists(str(ref_path)):
            try:
                ref_b = float(_ref_profile(ref_path, ffmpeg)["bass"])   # a heavy linked song -> heavy is the target
            except Exception:
                ref_b = 0.0
        mud = max(low_of(genre_hint), ref_b + 0.02)
        refp = {}
        if ref_b:
            try:
                refp = _ref_profile(ref_path, ffmpeg)
            except Exception:
                refp = {}
        if b > mud or (b > 0.75 and hi < 0.004 and ref_b < 0.85):   # heavy hip-hop low ends reach 73-93% bass and are fine
            problems.append(("muddy", f"MUDDY LOW END - {b * 100:.0f}% of the sound is under 120 Hz, so the bass/808 "
                                      "covers the melody and the top sounds dull."))
            tips.append("Change my last beat -> Less bass (or Brighter), or Another take")
        elif b < 0.10:
            problems.append(("thin", f"THIN - only {b * 100:.0f}% low end; the beat has no weight."))
            tips.append("Change my last beat -> More bass")
        else:
            works.append("tone balance (bass vs highs) is in a normal range")
        score -= 0.6 * max(0.0, b - mud) + 0.6 * max(0.0, 0.15 - b)
        ref_w = refp.get("width")
        # QUALITY beats the source: a narrow upload is no excuse - the floor is a typical release (median width ~0.2)
        # the floor follows the genre (18 Dec: a drill beat at 0.21 was 'too narrow' - drill references sit at 0.20,
        # rage at 0.12, boom bap at 0.11: mono 808s and centred drums are the sound, not a fault)
        floor_w = 0.22
        try:
            gt_w = (genre_mix_target(genre_hint) or {}).get("width")
            if gt_w:
                floor_w = min(0.22, 0.75 * float(gt_w))
        except Exception:
            pass
        try:   # a style is as wide as its own records: a neo soul beat at 0.18 was "narrow", and so is the middle one of the real songs
            import aims as _aims
            own_ = [float(x["profile"]["width"]) for x in _aims.style_refs(_STATE.get("style") or "")] if mode == "beat" and _STATE.get("style") else []
            if len(own_) >= 5:
                floor_w = min(floor_w, 0.85 * float(np.median(own_)), 0.9 * float(np.percentile(own_, 20)))   # (as wide as the narrow fifth of them is not a fault)
        except Exception:
            pass
        if w < floor_w:   # typical releases measure ~0.2-0.45 (median ~0.2)
            problems.append(("narrow", f"SMALL / NARROW - stereo width {w:.2f} (typical releases ~0.2-0.45"
                                       + (f"; the upload is {ref_w:.2f} - the goal is to beat it)" if ref_w is not None else ")")
                                       + ", close to mono."))
        elif ref_w is not None and w > ref_w + 0.05:
            works.append(f"wider than the upload (width {w:.2f} vs {ref_w:.2f})")
        score += 0.1 * min(w, 0.6)
        ref_st = refp.get("steadiness")
        st_min = 0.30 if r.get("drums_stem") else 0.12
        if ref_st is not None:
            st_min = min(st_min, 0.6 * ref_st)   # the original itself isn't rigid -> only flag a clearly looser beat
        if r.get("steadiness_ref") is not None:   # remix: the original song's own drums are the yardstick
            st_min = min(st_min, 0.85 * r["steadiness_ref"])
        if r.get("composed"):                                                 # written on one tempo: only a pattern that never repeats is loose
            st_min = min(st_min, 0.08 if mode == "beat" else 0.18)            # (23 Dec: a busy kick line on the grid read 0.17)
        if st < st_min and not r.get("drums_original"):
            problems.append(("loose", f"LOOSE GROOVE - steadiness {st:.2f}; the beat does not lock into one steady pulse."))
        score += 0.5 * st
        lk = r.get("vocal_lock")
        lk_ref = r.get("vocal_lock_ref")   # the ORIGINAL song's own vocal/drum lock - real releases can measure below 0
        if r.get("drums_original"):
            works.append("the original drums are kept - the flow sits exactly as recorded")
            lk = None
        if lk is not None:
            score += W["lock"] * (lk - lk_ref if lk_ref is not None else lk)
            if lk < (min(0.015, lk_ref - 0.012) if lk_ref is not None else 0.015):
                problems.append(("offbeat", f"RAP OFF THE BEAT - vocal/drum lock {lk:.3f}; the vocals drift against the drums."))
                tips.append("Swap instruments keeps the song's own drums - the rap fits those by definition")
            elif lk >= 0.028:
                works.append("vocals sit tight on the drums")
        exact_ = bool(_STATE.get("composed")) and mode == "beat"   # 19 Dec: a composed beat's markers ARE its sections
        for i, (h, sr_) in enumerate(zip((r.get("hooks") or ()) if mode not in ("swap", "restyle") else (), r.get("hook_starts") or []), 1):
            start, rise = sr_
            if exact_:
                # the studio wrote the hook's first bar into the name from its own arrangement - exact by construction.
                # The energy guess (it lands up to 4 s off on 3-hook beats and pre-hook drops) only reports here.
                works.append(f"hook {i} marker = the hook's first bar ({int(h) // 60}:{int(h) % 60:02d}, from the arrangement)")
                if rise > 0.12 and abs(start - h) > 3:
                    lines.append(f"hook {i}: the energy rise peaks near {int(start) // 60}:{int(start) % 60:02d} "
                                 f"(the hook itself starts at {int(h) // 60}:{int(h) % 60:02d})")
            elif rise > 0.12 and abs(start - h) > 3:
                problems.append(("hooks", f"HOOK {i} MARKER OFF - marked at {int(h) // 60}:{int(h) % 60:02d} but the section starts at ~{int(start) // 60}:{int(start) % 60:02d}; "
                                          f"sing from {int(start) // 60}:{int(start) % 60:02d}."))
            elif rise > 0.12:
                works.append(f"hook {i} marker lands on a section start ({int(h) // 60}:{int(h) % 60:02d})")
        if r.get("lufs") is not None and not (float(_STATE.get("level_lo") or -13.5) <= r["lufs"] <= -8.5):
            problems.append(("level", f"LEVEL - loudness {r['lufs']:.1f} LUFS is outside the normal range."))
        if r.get("true_peak") is not None and r["true_peak"] > 0.0:
            problems.append(("level", f"CLIPPING RISK - true peak {r['true_peak']:.1f} dBTP."))

    # --- AI listening (CLAP)
    if STOP:
        STOP()
    emb = None
    _STATE["drift"] = ""                                                    # this beat's own drift note only
    try:
        emb = embed_audio(path, ffmpeg)
    except Exception as e:
        _STATE["error"] = _STATE["error"] or f"{type(e).__name__}: {str(e)[:150]}"
    if STOP:
        STOP()
    if emb is not None:
        src_entry = _read_json(SOURCES_FILE, {}).get(name)
        src_entry = src_entry if _same_model(src_entry) else None
        backing = np.asarray(src_entry["backing"]) if src_entry and "backing" in src_entry else None
        g = genre_scores(backing if backing is not None else emb)
        top = list(g.items())[:3]
        if backing is not None:
            lines.append("genre judged on the new instrumental only (vocals left out)")
        wants = target_genres(genre_hint) or target_genres(name)
        style_ = AS_.asks(r, mode, _STATE, ref_path)                          # version 48: a style and a main genre are held against their own real songs, not against a word
        like_ = embed_like_records(path, ffmpeg) if style_ and int((r or {}).get("variety") or 0) >= 49 else None
        own_ = AS_.heard(emb if like_ is None else like_, style_) if style_ else None
        lines.append("sounds like: " + ", ".join(f"{k} {p * 100:.0f}%" for k, p in (own_["top"] if own_ else top)))
        if wants:
            rank, want = min((list(g).index(w_) + 1, w_) for w_ in wants)
            score += W["genre"] * AS_.mark(own_) if style_ else W["genre"] * (1.0 - (rank - 1) / len(g)) + W["genre"] * g[want]
            _bm = re.search(r"_(\d{2,3})BPM_", name)
            house_tempo = bool(_bm and 110 <= int(_bm.group(1)) <= 135)   # a kick on every beat only reads as house here
            if FAMILY.get(want) == "hiphop" and r.get("kick_pattern") == "every beat" and house_tempo and _STATE.get("style") not in FLOOR_STYLES:
                problems.append(("vibe", f"WRONG GROOVE - the kick hits on every beat (house / four-on-the-floor feel), "
                                         f"but {want} needs a half-time hip-hop groove."))
                tips.append("Change my last beat -> Another take (the studio also remakes it automatically)")
            elif FAMILY.get(want) == "hiphop" and house_tempo and _STATE.get("style") not in FLOOR_STYLES and 0.25 <= float(r.get("kick_beat") or 0) <= 0.4:
                problems.append(("groove_lean", f"GROOVE LEANS HOUSE - the kick lands on many beats "
                                                f"(every-beat score {float(r.get('kick_beat')):.2f}; half-time hip-hop is under 0.25)."))
            elif FAMILY.get(want) == "hiphop" and r.get("kick_pattern") == "half-time":
                works.append("half-time hip-hop groove (kick not on every beat)")
            near = [k for k, _ in top if FAMILY.get(k) == FAMILY.get(want)]
            # the listening model doesn't know every niche genre (rage, plugg, ...): if even the ORIGINAL song doesn't
            # read as `want`, judge "right vibe" by closeness to the original instead of by the genre word
            ref_e = _ref_emb(ref_path, ffmpeg) if ref_path and os.path.exists(str(ref_path)) else None
            ref_judged = False
            if ref_e is not None:
                gr = genre_scores(ref_e)
                topr = next(iter(gr.items()))
                # a beat made FROM a linked song (same genre family - the studio only passes the link then) is right
                # when it sounds like that song; the genre word is a guess and the listening model's labels are rough
                if True:
                    ref_judged = True
                    sim = float(np.dot(emb, ref_e))
                    others = [np.asarray(v["emb"]) for v in _taste_tracks().values()]
                    others = [o for o in others if float(np.dot(ref_e, o)) < 0.99]   # not the original itself
                    base_sim = float(np.mean([np.dot(emb, o) for o in others])) if others else 0.5
                    gap = sim - base_sim
                    ref_pct = float(np.clip((sim - base_sim) / max(1e-6, 1.0 - base_sim), 0.0, 1.0) * 100)
                    lines.append(f"similarity to the reference: {ref_pct:.0f}% (0% = sounds like an unrelated song, 100% = the song itself)")
                    _STATE["ref_base_sim"] = base_sim   # the Reference Matcher scores each section on the same scale
                    lines.append(f"vibe judged against the linked song: closeness {sim:.2f} (unrelated tracks {base_sim:.2f}); "
                                 f"genre labels: original {topr[0]} {topr[1] * 100:.0f}% / {want} {gr.get(want, 0) * 100:.0f}%")
                    if gap >= 0.05:
                        works.append("sounds close to the reference song")
                        score += W["genre"] * min(1.0, gap / 0.15)
                    else:
                        problems.append(("vibe", f"DOESN'T SOUND LIKE THE LINK - about as close to the original as to any "
                                                 f"random track (closeness {sim:.2f} vs {base_sim:.2f})."))
                        tips.append("Change my last beat -> Another take, or use Swap instruments to stay closer to the song")
            # judge by how close the scores are, not by rank: scores are often nearly tied (12% vs 10%)
            ratio = g[want] / (top[0][1] + 1e-9)
            anchors = [np.asarray(x, dtype=np.float32) for x in ((_STATE.get("anchors") or {}).get(want) or [])]
            anchor_judged = False
            if anchors and not ref_judged and rank != 1 and not style_:
                # the word labels can't hear some genres (a REAL reggae release scored 'neo soul'): MooNxShaDoOW's own
                # examples of the genre are the ear - closer to them than to unrelated tracks = it's that genre
                sim_ex = max(float(np.dot(emb, x / (np.linalg.norm(x) + 1e-9))) for x in anchors)
                oth = [np.asarray(v["emb"]) for v in _taste_tracks().values()]
                base_ = float(np.mean([np.dot(emb, o) for o in oth])) if oth else 0.5
                what_ = "unrelated tracks"
                se_ = _read_json(SOURCES_FILE, {}).get(name, {}).get("emb") if mode in ("restyle", "swap") else None
                if se_ is not None:   # a genre swap must move AWAY from the original's sound, towards the examples
                    so_ = float(np.dot(emb, np.asarray(se_)))
                    if so_ > base_:
                        base_, what_ = so_, "the original song's sound"
                lines.append(f"{want} judged against your {want} examples (the word labels miss it): closeness {sim_ex:.2f} "
                             f"({what_} {base_:.2f})")
                anchor_judged = True
                if sim_ex - base_ >= 0.05:
                    works.append(f"sounds like your {want} examples")
                    score += W["genre"] * min(1.0, (sim_ex - base_) / 0.15)
                else:
                    problems.append(("vibe", f"NOT {want.upper()} YET - not closer to your {want} examples than to {what_} "
                                             f"(closeness {sim_ex:.2f} vs {base_:.2f})."))
                    tips.append(f"Change my last beat -> Another take, or set {want}'s signature instruments to Always in the Mixer")
            outs_ = (_STATE.get("outside") or []) if mode == "beat" else []
            if outs_:   # 19 Dec: his sounds from outside the genre - where do they take the beat? (never a mark-down)
                lean_ = top[0][0] if rank != 1 and not (style_ and (own_ is None or own_["gap"] >= own_["lines"][0])) else want
                who_ = _STATE.get("outside_who") or "your"   # 22 Dec: a beat like a song - the song chose them
                if lean_ == want:
                    drift_ = f"{who_} instruments from outside {want} ({', '.join(outs_)}): it still sounds like {want}"
                else:
                    drift_ = (f"{who_} instruments ({', '.join(outs_)}) move this beat away from {want}: it now leans toward "
                              f"{lean_} ({want} {g[want] * 100:.0f}% vs {lean_} {g[lean_] * 100:.0f}%)")
                lines.append(drift_)
                _STATE["drift"] = drift_
            else:
                _STATE["drift"] = ""
            if ref_judged or anchor_judged:
                pass
            elif style_:
                score -= W["genre"] * AS_.say(own_, style_, problems, works, lines, tips)
            elif rank == 1:
                works.append(f"it clearly sounds like {want}")
            elif ratio >= 0.8:
                lines.append(f"asked for {want}: close ({want} {g[want] * 100:.0f}% vs top {top[0][0]} {top[0][1] * 100:.0f}%)")
            elif near and ratio >= 0.5:
                lines.append(f"asked for {want}: close - it sounds like {near[0]} (same family)")
                score -= 0.1 * W["genre"]
            elif ratio >= 0.5:
                problems.append(("vibe_partial", f"NOT QUITE {want.upper()} - it leans towards {top[0][0]} "
                                                 f"({want} {g[want] * 100:.0f}% vs {top[0][0]} {top[0][1] * 100:.0f}%)."))
                score -= 0.2 * W["genre"]
            else:
                problems.append(("vibe", f"WRONG VIBE - asked for {' / '.join(wants)}, but it sounds more like "
                                         f"{top[0][0]} ({want} {g[want] * 100:.0f}% vs {top[0][1] * 100:.0f}%)."))
                tips.append(f"Change my last beat -> Another take, or set {want}'s signature instruments to Always in the Mixer")

        asp = aspect_scores(emb)
        tv = _taste_view(emb, name)
        gb_ = (None, 0, None)
        if mode == "beat" and _STATE.get("composed") and not ref_path:          # a beat of a genre: that genre's records, without their singers
            try:
                gb_ = genre_base(genre_hint)
            except Exception:
                gb_ = (None, 0, None)
        if gb_[0]:
            try:
                gap_ = level_gap(genre_hint, r.get("lufs"))
                if gap_ >= 0.3:
                    asp = aspect_scores(_embed_audio_uncached(path, ffmpeg, 6, gap_))
            except Exception:
                pass
        base, n_rel = release_base()   # yardstick = real releases (not 'tracks you liked' - those were synthwave remixes)
        ref_asp = {}
        if ref_path and os.path.exists(str(ref_path)):
            re_ = _ref_emb(ref_path, ffmpeg)
            if re_ is not None:
                ref_asp = aspect_scores(re_)   # a gritty / distorted ORIGINAL scores low on "clean" too
                remember_release(os.path.basename(str(ref_path)), ref_asp)
        for nm, _good, _bad, meaning, tip in ASPECTS:
            v = asp[nm]
            ref = base.get(nm)
            if gb_[0]:
                ref = gb_[0][nm]
            if nm in INFO_ONLY.get(mode, ()):
                lines.append(f"{nm} (listening model): {v:.2f} - " + INFO_WHY.get(nm, "info only; sampled instruments always score low here, "
                                                                                "so it isn't counted for composed beats"))
                continue
            if nm in QUALITY_ASPECTS and nm in ref_asp:
                # a link sets the VIBE, never the quality bar: aim above the upload AND at least release level
                if ref_asp[nm] > (ref or 0):
                    ref = ref_asp[nm]
                if v > ref_asp[nm] + 0.05:
                    works.append(f"{nm}: {v:.2f} - better than the upload ({ref_asp[nm]:.2f})")
            elif nm in ref_asp and v >= ref_asp[nm] - 0.1:   # character (energy, groove) follows the link
                lines.append(f"{nm}: {v:.2f} - like the original ({ref_asp[nm]:.2f}), so not a fault here")
                continue
            score += W["aspects"] * (v - (ref if ref is not None else 0.5)) / len(ASPECTS)
            if (v < (soft_under(genre_hint, ref) if nm == "energy" and gb_[0] and mode == "beat" and not ref_asp else ref - 0.15)) if ref is not None else (v < 0.35):
                above_up = nm in QUALITY_ASPECTS and nm in ref_asp and ref == ref_asp[nm]
                cmp_txt = ((f" (score {v:.2f} vs {ref:.2f} - the upload itself; the goal is to beat it)" if above_up else
                            f" (score {v:.2f} vs {ref:.2f} " + (f"for real {genre_hint} songs without their vocals, {gb_[1]} measured)" if gb_[0] else
                                                                                 "for typical releases" + (f", {n_rel} measured)" if n_rel >= 3 else ", provisional)")))
                           if ref is not None else f" (score {v:.2f})")
                problems.append((nm, f"{nm.upper()} - {meaning}{cmp_txt}."))
                tips.append(tip)
            elif v >= 0.65:
                works.append(f"{nm}: sounds good ({v:.2f})")

        if gb_[0]:                                                            # the marks themselves, always in the report
            lines.append("listening marks (this beat / real " + str(genre_hint) + " songs, middle and weak ones): "
                         + ", ".join(f"{k_} {asp[k_]:.2f} / {gb_[0][k_]:.2f}, {gb_[2][k_]:.2f}" for k_ in ("energy", "groove", "mix", "drums", "clarity")))
        _STATE["genre_energy"] = gb_[0]["energy"] if gb_[0] else None
        _STATE["genre_soft"] = soft_under(genre_hint, gb_[0]["energy"]) if gb_[0] else None
        src = src_entry["emb"] if src_entry else None
        hm, hb = r.get("harmony_match"), r.get("harmony_base")
        if hm is not None and hb is not None and mode in ("swap", "restyle"):
            # same song = the new instruments still play the original chords/melody (timbre is MEANT to change)
            gap = hm - hb
            score += W["same"] * gap
            lines.append(f"same chords/melody as the original: {hm:.2f} (chance {hb:.2f})")
            if gap < 0.08:
                problems.append(("same", "DOESN'T FEEL LIKE THE ORIGINAL - the new instruments don't follow the original chords/melody."))
                tips.append("Change my last beat -> Another take - each take follows the original differently")
            elif gap > 0.15:
                works.append("the new instruments follow the original chords and melody")
            src = None
        if src is not None:
            sim = float(np.dot(emb, np.asarray(src)))
            others = [np.asarray(v["emb"]) for v in _taste_tracks().values()]
            base_sim = float(np.mean([np.dot(emb, o) for o in others])) if others else 0.5
            gap = sim - base_sim
            score += W["same"] * gap
            lines.append(f"same-song feel: {sim:.2f} (unrelated tracks: {base_sim:.2f})")
            if gap < 0.05:
                problems.append(("same", "DOESN'T FEEL LIKE THE ORIGINAL - it is about as close to the original song as "
                                         "to any random track, so it reads as 'random beat + same vocals'."))
                tips.append("use Swap instruments (same beat, new instruments) to keep the song's identity")
            elif gap > 0.15:
                works.append("still recognisably the same song")

        if tv:
            near_ = max((tv.get("closest_liked") or [0])[0], (tv.get("closest_disliked") or [0])[0])
            if near_ >= 0.85:   # stated taste only steers the score when the beat is genuinely close to something rated
                score += W["taste"] * tv["lean"]
            if tv["closest_liked"]:
                s_, k, v = tv["closest_liked"]
                lines.append(f"closest to a track you LIKED: {k} ({s_:.2f})")
            if tv["closest_disliked"]:
                s_, k, v = tv["closest_disliked"]
                why = f" - you said: \"{v['reason']}\"" if v.get("reason") else ""
                lines.append(f"closest to a track you DISLIKED: {k} ({s_:.2f}){why}")
                if tv["lean"] < -0.03 and (tv.get("closest_disliked") or [0])[0] >= 0.85:   # only a genuinely close match counts
                    problems.append(("taste", f"LIKE YOUR REJECTS - closer to {k} (disliked) than to anything you liked."))
        else:
            pass   # taste is learned only from what MooNxShaDoOW SAYS - never ask him to rate
    else:
        lines.append(f"AI listening unavailable ({_STATE['error'] or 'model not loaded'}); numbers only")

    # --- producer's ear on the MIX: compared with the linked song (or with MooNxShaDoOW's taste when there is none)
    mix_seen = {}
    try:
        sys.path.insert(0, STUDIO_DIR)
        import trackcheck as _tcm
        bp = _tcm.mix_profile(path, ffmpeg)
        mix_seen.update(bp)
        try:   # how busy verse 1 is in the voice range (what a rapper/singer actually has to sit on)
            h1_ = float((r.get("hooks") or [0])[0] or 0)
            v0 = max(3.0, float(r.get("intro_sec") or 0))
            if h1_ - v0 >= 10:
                mix_seen["mid_verse"] = _tcm.band_share(path, v0, h1_ - 1.0, ffmpeg=ffmpeg)
                mix_seen["mid_hook"] = _tcm.band_share(path, h1_ + 0.5, h1_ + 15.0, ffmpeg=ffmpeg)
            elif WAYS_.kind(r) and (r["form_plan"].get("verse_at") or [0, 0])[1] > 10:   # version 49: the verse comes after the hook, or there is no hook
                a_, z_ = r["form_plan"]["verse_at"]
                mix_seen["mid_verse"] = _tcm.band_share(path, a_ + 0.5, min(z_ - 1.0, a_ + 45.0), ffmpeg=ffmpeg)
                if h1_:
                    mix_seen["mid_hook"] = _tcm.band_share(path, h1_ + 0.5, h1_ + 15.0, ffmpeg=ffmpeg)
        except Exception:
            pass
        if ref_path and os.path.exists(str(ref_path)):
            target, what = _ref_profile(ref_path, ffmpeg), "the original"
        else:
            gt_ = genre_mix_target(genre_hint, (r or {}).get("variety"))
            target, what = (gt_, f"the {gt_.get('of') or genre_hint.strip().lower()} references") if gt_ else (taste_profile(), "a clean modern mix")
        notes, big = _mix_notes(bp, target, what)
        if notes:
            lines.append(f"mix vs {what}: " + "; ".join(notes))
        else:
            works.append(f"mix sits close to {what} (tone, width, punch)")
        if big and mode == "beat":
            problems.append(("mix_ref", f"SOUND DIFFERS FROM {what.upper()} - " + "; ".join(big) + "."))
            tips.append("the studio aims the sound at this target automatically - a new take should get closer")
        lines.append(f"mix numbers: bass {bp['bass'] * 100:.0f}%, highs {bp['high'] * 100:.1f}%, width {bp['width']:.2f}, "
                     f"punch {bp['punch_db']:.1f} dB, movement {bp.get('movement_db', 0):.1f} dB")
    except Exception as e:
        lines.append(f"mix comparison skipped ({type(e).__name__})")

    if r:
        if r.get("clicks"):
            problems.append(("glitch", f"GLITCHES - {r['clicks']} click(s)/pop(s) at "
                                       f"{', '.join(_mmss(t) for t in r['click_times'][:4])}."))
        if r.get("phase") is not None and r["phase"] < 0.15:
            problems.append(("phase", f"PHASEY - left/right partly cancel (correlation {r['phase']:.2f}); it thins out on phones."))
        tk = r.get("ticks") or {}
        if _clicky(tk):   # MooNxShaDoOW 17 Dec: the sound he hates most
            problems.append(("clicky", f"SHARP CLICKY TICKS - {tk.get('rate')} per second, {tk.get('spike_db')} dB above the rest of the "
                                       "high end; hats / crackle / rims tick instead of 'tss'."))
            tips.append("Mixer -> Volumes -> Hi-hats down, or Sound & feel -> Hi-hat rolls: Off")
        lift = r.get("hook_lift_db") if mode not in ("swap", "restyle") else None   # remixes: the song's own form
        if lift is not None and lift < (0.5 if mode == "beat" and r.get("composed") else 1.5):
            problems.append(("flat_hooks", f"HOOKS DON'T LIFT - only {lift:+.1f} dB over the verses; the hook doesn't feel special."))
    uc_ = (_STATE.get("user_choices") or {}) if mode == "beat" else {}
    if uc_:   # his Mixer settings: shown, never counted against the beat
        kept_ = []
        for t, txt in problems:
            if t in uc_:
                lines.append(f"{_chosen(uc_[t])}: {txt.split(' - ')[0].strip()} - not counted")
            else:
                kept_.append((t, txt))
        problems = kept_
    if mode == "beat" and _STATE.get("left"):                                 # so many parts were left out that hardly a beat remains
        import left_out as LEFT_
        gone_ = LEFT_.judge(_STATE["left"])
        problems += gone_
        if gone_:
            works = [w for w in works if not w.startswith("it clearly sounds like")]
            tips.insert(0, "Bring a part back: unmute it in the Mixer")
    score -= 0.15 * sum(problem_weight(t, mode) for t, _ in problems)
    verdict = verdict_of([t for t, _ in problems], mode)
    seen, uniq = set(), []
    for t in tips:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    # most important problems first: critical ones for this mode
    problems.sort(key=lambda p: (p[0] not in ("silent", "nearly_empty", "bare"), p[0] not in CRITICAL[mode],))
    ev = {"name": name, "mode": mode, "verdict": verdict, "score": round(float(score), 4), "problems": problems,
          "works": works, "lines": lines, "tips": uniq, "listened": emb is not None}
    m_ = next((re.search(r"similarity to the reference: (\d+)%", l_) for l_ in lines if l_.startswith("similarity to the reference")), None)
    if m_:
        ev["ref_similarity"] = int(m_.group(1))
        ev["ref_base_sim"] = _STATE.get("ref_base_sim")
    ev["score10"], ev["opinion"] = _producer_take(ev, r, mode)
    ev["mix"] = mix_seen
    ev["aspects"] = dict(asp) if emb is not None else {}
    try:
        ev["panel"] = _panel(ev, r, mode, name)
    except Exception:
        ev["panel"] = []
    return ev


def _clamp10(x):
    return int(max(1, min(10, round(x))))


def _dna_ref(r):
    """The genre's DNA (genre_dna.py) - the team's shared reference of what makes the genre itself."""
    d = (r or {}).get("dna") or {}
    try:
        import genre_dna as _gd
        if d.get("style"):
            import styles as _sty
            return dict(d, genre=d["style"]), _sty.dna(d.get("genre"), d["style"])
        D_ = _gd.GENRE_DNA.get(d.get("genre")) if d.get("genre") else None
        return d, (dict(D_, bpm=tuple(d["bpm"])) if D_ and d.get("bpm") else D_)   # (bpm: this beat's genre is wider now than its DNA says - pop from version 49)
    except Exception:
        return d, None


_NORMAL = {}


def normal_of(genre):
    """What is normal in a genre, from its own measured songs (logs/genre_library.json), so nobody on the team asks for more than the real records do.
      busy    the voice range (300 Hz - 3 kHz) is fuller than on the genre's fullest songs, and those have their singer in it
      still   less movement than this is flat for the genre          jumpy  more than this is uneven
      harsh   more top end than this is harsh for it
    A genre with too few songs gets the general numbers."""
    if genre in _NORMAL:
        return _NORMAL[genre]
    out = {"busy": 0.72, "still": 2.0, "jumpy": 9.0, "harsh": 0.06}
    try:
        import aims
        R = aims.refs(genre) if genre else []
        if len(R) >= 5:
            f = np.array(aims.BANDS, float)
            v = []
            for x in R:
                p = 10 ** (np.array(x["curve"], float) / 10) * f              # third octaves: the higher, the wider
                v.append(p[(f >= 315) & (f < 3000)].sum() / p.sum())
            m = [y["movement_db"] for y in (x.get("profile_beat") or x["profile"] for x in R) if isinstance(y.get("movement_db"), (int, float))]
            out["busy"] = float(np.clip(np.percentile(v, 90) + 0.08, 0.62, 0.82))
            out["harsh"] = float(np.clip(np.percentile([x["profile"]["high"] for x in R], 90) + 0.01, 0.06, 0.10))
            if len(m) >= 5:
                out["still"] = float(np.clip(0.7 * np.median(m), 0.8, 2.0))
                out["jumpy"] = float(max(9.0, np.percentile(m, 90)))
    except Exception:
        pass
    _NORMAL[genre] = out
    return out


def _voice_room(verse, hook, busy):
    """Room for the vocals, seen from both sides (Singer and Rapper): 'busy' = the beat fights the words, 'empty' = too little beat left under them, 'good'."""
    if verse > busy:
        return "busy"
    return "empty" if verse < 0.12 or (hook and verse < 0.30 and verse < 0.5 * hook) else "good"


def _panel(ev, r, mode, name):
    """The studio TEAM: seven professionals hear the same track, each judging what their job cares about, from the
    measured numbers and the listening model. Returns [(role, score/10, summary, [(kind, note)])]; kind is
    '+' works, '-' problem, '>' what to ask for. Thresholds are calibrated on real beats and pro songs."""
    r = r or {}
    remix = mode in ("swap", "restyle")   # 2A/2B: the ORIGINAL singer's vocal is in the track - nobody writes to it
    _STATE["mode"] = mode
    mix, asp = ev.get("mix") or {}, ev.get("aspects") or {}
    tags = {t for t, _ in ev.get("problems", [])}
    works = ev.get("works", [])
    lift, move = r.get("hook_lift_db"), mix.get("movement_db")
    mid, mid_v, mid_h = mix.get("mid"), mix.get("mid_verse"), mix.get("mid_hook")
    st, drums_stem = r.get("steadiness"), bool(r.get("drums_stem"))
    st_ok = (0.08 if mode == "beat" else 0.18) if r.get("composed") and drums_stem else 0.30 if drums_stem else 0.12
    m_ = re.search(r"_(\d{2,3})BPM_", name)
    bpm = int(m_.group(1)) if m_ else None
    felt = (bpm / 2 if bpm and bpm >= 105 else bpm) if bpm else None
    hooks = r.get("hooks") or []
    h1 = hooks[0] if hooks else None
    if remix:   # MooNxShaDoOW 16 Dec: a remix keeps the SONG's own chorus - Mode 1 hook rules (hook by 1:00, 16-bar verse,
        h1, lift = None, None   # hook markers, built-in hook lift) don't apply; the Arranger checks it follows the song
    intro, dur = r.get("intro_sec"), r.get("duration")
    close_ref = any(w.startswith("sounds close to the reference") for w in works)
    genre_ok = any(w.startswith("it clearly sounds like") for w in works)
    mixnote = next((l for l in ev.get("lines", []) if l.startswith("mix vs ")), "")
    def mm(t):
        t = int(round(float(t))); return f"{t // 60}:{t % 60:02d}"
    uc = (_STATE.get("user_choices") or {}) if mode == "beat" else {}   # his Mixer settings (19 Dec)

    def own(tag, note):
        """A complaint about something he set in the Mixer becomes a neutral note: his choice, not a fault."""
        if tag in uc and note[0] == "-":
            return ("+", f"{note[1]} - {_chosen(uc[tag])}", 0.0)
        return note
    clicky_ = _clicky(r.get("ticks") or {}) and "clicky" not in uc
    ticky_ = _ticky(r.get("ticks") or {}) and "clicky" not in uc

    def role(name_, base, notes, default):
        sc = base + sum(w for _, _, w in notes)
        good = [t for k, t, _ in notes if k == "+"]
        bad = [t for k, t, _ in notes if k == "-"]
        summ = (bad[0] if bad and sc < 7 else good[0] if good else bad[0] if bad else default)
        return (name_, _clamp10(sc), summ[:1].upper() + summ[1:] + ".", [(k, t) for k, t, _ in notes])
    team = []
    G_ = ((r.get("dna") or {}).get("genre") or "") if mode == "beat" else ""
    N_ = normal_of(G_)
    made = mode == "beat" and bool(r.get("composed"))   # written note by note: its hooks get fuller, not much louder, and that is right
    Dn_ = _dna_ref(r)[1] if mode == "beat" else None
    home = bool(bpm and Dn_ and Dn_.get("bpm") and any(Dn_["bpm"][0] - 2 <= x <= Dn_["bpm"][1] + 2 for x in (bpm, bpm * 2, bpm / 2)))   # a tempo its genre or style really has

    # PRODUCER - arrangement, sound choices, does it match the brief
    n = []
    if lift is not None:
        lw_ = float(_STATE.get("lift_want") or 3.0)   # this genre's target (khaleeji / jazz lift less than EDM)
        n.append(("+", f"the hooks are fuller than the verses without getting much louder ({lift:+.1f} dB)", 1.0) if made and 0.5 <= lift <= 5 else
                 ("-", f"the hooks jump out too loud ({lift:+.1f} dB)", -0.5) if made and lift > 5 else
                 own("flat_hooks", ("+", f"hooks are arranged to lift +{lift:.1f} dB over the verses", 1.0) if lift >= lw_ - 0.05 else
                 ("-", f"hooks barely lift (+{lift:.1f} dB) - the arrangement doesn't change enough", -1.5)))
    if close_ref:
        n.append(("+", "sounds like the song you linked", 1.0))
    if mode == "beat" and _STATE.get("drift"):   # his outside-the-genre sounds: said plainly, never counted
        n.append(("+", _STATE["drift"] + (" - the song's choice" if _STATE.get("outside_who") == "the song's" else " - your choice"), 0.0))
    elif genre_ok:
        n.append(("+", "clearly sits in the asked genre", 1.0))
    if "vibe" in tags:
        n.append(("-", "the new instruments don't come through clearly" if mode == "swap" else "doesn't deliver the asked sound/genre", -2.0))
        n.append((">", "Swap instruments again with the lead instrument picked first, or Another take" if mode == "swap" else
                       "Another take, or pick the genre's signature instruments in the remix" if mode == "restyle" else
                       "Another take, or set the genre's signature instruments to Always in the Mixer", 0))
    if asp.get("drums", 0.5) < 0.35 and "drums" in tags:
        n.append(("-", "drums lack punch for this style", -1.0))
    if mixnote and not remix:
        n.append(("-" if "mix_ref" in tags else "+", mixnote.replace("mix vs ", "compared with ").rstrip("."), -1.0 if "mix_ref" in tags else 0.0))
    if remix and mode == "swap":
        if "same" in tags:
            n.append(("-", "the new instruments changed the song too much - it no longer feels like the original", -2.0))
            n.append((">", "Another take (each one stays closer to or further from the original)", 0))
        else:
            n.append(("+", "still clearly the same song with new instruments", 1.0))
    if remix and mode == "restyle" and not ("vibe" in tags) and genre_ok:
        n.append(("+", "the new genre comes through while the song stays recognisable", 0.5))
    if ev.get("verdict") == "GOOD":
        n.append(("+", "nothing the critic would send back", 1.0))
    dres, D_ = _dna_ref(r)
    if D_ is not None and dres.get("n"):   # the producer checks the beat against the genre's DNA
        miss = dres.get("missing") or []
        if not miss:
            n.append(("+", f"carries the {dres['genre']} DNA ({dres['ok']}/{dres['n']} defining traits)", 0.8))
        for m_ in miss[:2]:
            n.append(("-", m_ if m_.startswith(("G-funk check: ", "Pop check: ")) else f"{dres['genre']} DNA missing: {m_}", -0.7))
        for p_ in dres.get("passed") or []:                                   # version 41: what g-funk is, checked on the notes (gfunk.py)
            if p_.startswith(("G-funk check: passed", "Pop check: passed")):
                n.append(("+", p_, 0.0))
    elif D_ is not None and not remix:
        n.append((">", f"{dres['genre']} DNA to aim for: {D_['traits'][1] if len(D_['traits']) > 1 else D_['traits'][0]}", 0))
    if clicky_:   # MooNxShaDoOW 17 Dec: what he hates most - every ear that would notice it says so
        n.append(("-", "the hats/ticks click instead of groove - it distracts from the beat", -1.5))
    team.append(role("Producer", 6.0, n, "solid remix" if remix else "solid production"))

    # LISTENER - an ordinary person on headphones
    n = []
    if lift is not None:
        n.append(("+", "I hear the hook come in, and I don't have to turn it down", 1.0) if made and 0.5 <= lift <= 5 else
                 ("-", f"the hook is so much louder that I reach for the volume ({lift:+.1f} dB)", -0.5) if made and lift > 5 else
                 own("flat_hooks", ("+", "the hook clearly hits when it comes in", 1.5) if lift >= 3 else
                 ("-", "I didn't notice when the hook started", -1.5) if lift < 1.5 else ("+", "the hook lifts a little", 0.3)))
    if asp.get("energy") is not None:
        ge_ = _STATE.get("genre_energy") if ev.get("mode") == "beat" else None   # (measured against the genre's own records when they're there)
        n.append(("+", "it has energy - head-nod material", 1.0) if asp["energy"] >= (0.6 if ge_ is None else ge_) else
                 ("-", "feels low-energy", -1.0) if asp["energy"] < (0.35 if ge_ is None else max(0.05, _STATE.get("genre_soft") or ge_ - 0.15)) else ("+", "steady energy", 0.0))
    if move is not None:
        n.append(own("energy" if "energy" in uc else "flat_hooks",
                     ("-", f"it stays the same all the way through (only {move:.1f} dB of movement)", -1.0) if move < N_["still"] else
                     ("+", "it moves - sections feel different", 0.5) if move >= 3.5 else ("+", "some variation between sections", 0.0)))
    if CLUB_.dj_intro(r):
        n.append(("+", "a DJ intro: drums first, on purpose", 0.0))
    elif intro is not None and h1 and 25 < intro < h1 - 4:
        n.append(("-", f"I wait {intro:.0f}s before it really starts", -1.5))
    if "glitch" in tags:
        n.append(("-", "I can hear clicks - that would make me skip", -2.0))
    if close_ref:
        n.append(("+", "reminds me of the song you showed me", 1.0))
    if clicky_:   # MooNxShaDoOW 17 Dec: what he hates most - every ear that would notice it says so
        n.append(("-", "that constant clicking gets annoying fast", -2.5))
    elif ticky_:
        n.append(("-", "the hats tick a lot - a bit tiring over 3 minutes", -1.0))
    team.append(role("Listener", 6.0, n, "easy to listen to"))

    # SINGER - room for a voice, a chorus to sing into, comfortable tempo
    n = []
    mv = mid_v if mid_v is not None else mid
    if mv is not None:
        where = f" in verse 1 ({mm(max(3, intro or 0))}-{mm(h1)})" if mid_v is not None and h1 else ""
        # calibrated: typical beats 46-69%, busiest generated beats 75-78% (share of the non-bass sound)
        room = _voice_room(mv, mid_h if mid_v is not None else None, N_["busy"]) if mode == "beat" else ""
        if room == "good":
            n.append(("+", f"clear room for my voice{where}, and the beat still stands on its own ({mv * 100:.0f}% in the vocal range)", 1.0))
        elif room == "empty":
            n.append(own("empty", ("-", f"the beat falls away under me{where} - only {mv * 100:.0f}% is left in the vocal range, I need something to sing on", -0.8)))
        elif mv < 0.30:
            n.append(("+", f"lots of space where my voice sits{where} - only {mv * 100:.0f}% of the non-bass sound is in 300 Hz-3 kHz", 1.5))
        elif mv > (N_["busy"] if room else 0.72):
            n.append(own("busy", ("-", f"the melody is busy where my voice sits{where} ({mv * 100:.0f}% of the non-bass sound) - we'd fight", -1.5)))
            if "busy" not in uc:
                n.append((">", "Change my last beat -> Emptier verses, or Mixer -> Sound & feel -> Melody: Sparse", 0))
        else:
            n.append(("+", f"normal space for a voice{where} ({mv * 100:.0f}% in the vocal range)", 0.3))
    if mid_v is not None and mid_h is not None and mid_h > mid_v + 0.05:
        n.append(("+", "the hook opens up behind the chorus while verses stay clear - ideal for a sung hook", 0.5))
    if lift is not None and lift >= (0.5 if made else 3):
        n.append(("+", f"a clear lift at {mm(h1)} to sing the chorus into" if h1 else "a clear chorus lift", 1.0))
    if felt:
        n.append(own("tempo", ("+", f"{felt:.0f} BPM is a comfortable singing tempo", 0.5) if 60 <= felt <= 110 or home else
                 ("-", f"{felt:.0f} BPM is awkward to sing over", -0.5)))
    if "muddy" in tags:
        n.append(("-", "the low end is muddy - it would mask my lower notes", -1.0))
    if remix:   # judge the KEPT vocal: is it clear over the new backing? (pro releases: +2..+11 dB, covered 11-40%)
        n = []
        vo, vm, vf = r.get("vocal_over_db"), r.get("vocal_masked"), r.get("vocal_fix_db")
        if vo is not None:
            if vo < 0 or (vm is not None and vm > 0.55):
                n.append(("-", f"my vocal is buried under the new instruments ({vo:+.1f} dB over the backing in the voice range, "
                               f"covered {(vm or 0) * 100:.0f}% of the time)", -2.0))
                n.append((">", "Another take, or pick fewer instruments for the remix", 0))
            elif vo < 2 or (vm is not None and vm > 0.45):
                n.append(("-", f"my vocal is a little low under the new instruments ({vo:+.1f} dB; releases sit at +2..+11 dB)", -0.7))
            elif vo > 14:
                n.append(("-", f"my vocal sits on top like a pasted acapella ({vo:+.0f} dB) - the new backing is too quiet", -1.0))
            else:
                n.append(("+", f"my vocal sits clearly over the new backing ({vo:+.1f} dB in the voice range, like a pro mix)", 1.5))
        if vf:
            n.append(("+", f"the Engineer moved my vocal {vf:+.1f} dB before delivery", 0.0))
        if "muddy" in tags:
            n.append(("-", "the new low end is muddy - it clouds my lower notes", -1.0))
        if "clarity" in tags:
            n.append(("-", "some smear in the top end around my voice (left over from splitting the song)", -0.5))
        team.append(role("Singer", 6.0, n, "the vocal sits fine"))
    else:
        team.append(role("Singer", 6.0, n, "workable for singing"))

    # RAPPER - the pocket, flow tempo, space, bars before the hook
    n = []
    if st is not None:
        if st >= st_ok + 0.1:
            n.append(("+", f"tight pocket - the drums sit on the grid (steadiness {st:.2f})", 1.5))
        elif "loose" in tags:
            n.append(("-", f"the drums drift (steadiness {st:.2f}) - hard to stay in the pocket", -1.5))
            n.append((">", "Mixer -> Sound & feel -> Drum moments: Strict, or Another take", 0))
        else:
            n.append(("+", "the pocket is loose but like the original - fine for a laid-back flow", 0.0))
    if felt:
        if 70 <= felt <= 100:
            n.append(("+", f"{felt:.0f} BPM felt - comfortable for most flows", 1.0))
        elif felt > 110 and home:
            n.append(("+", f"{felt:.0f} BPM felt - fast, as this style is", 0.0))
        elif felt > 110:
            n.append(own("tempo", ("-", f"{felt:.0f} BPM felt - needs a fast flow", -0.5)))
        else:
            n.append(("+", f"{felt:.0f} BPM felt - slow, room for a double-time flow", 0.3))
    kp = r.get("kick_pattern")
    if kp == "half-time":
        n.append(("+", "half-time bounce - the kick leaves space between hits", 0.5))
    elif kp == "every beat":
        if _STATE.get("style") in FLOOR_STYLES or G_ in ("house", "pop"):   # that IS the style he asked for
            n.append(("+", "kick on every beat - on purpose: that's what this style is", 0.0))
        else:
            n.append(("-", "kick on every beat - feels more like dance music than rap", -1.0))
    if mv is not None and mode == "beat":
        room = _voice_room(mv, mid_h if mid_v is not None else None, N_["busy"])
        if room == "good":
            n.append(("+", "room for the vocals without losing the groove", 0.5))
        elif room == "empty":
            n.append(own("empty", ("-", "the verse is too bare - there's no groove left to ride", -0.8)))
    if mv is not None and mv > (N_["busy"] if mode == "beat" else 0.72):
        n.append(own("busy", ("-", f"busy melody under the verses ({mv * 100:.0f}% in the vocal range) competes with the words", -1.0)))
    if WAYS_.kind(r):                                                         # version 49: the hook first, or no hook: what there is to write on
        plan_ = r["form_plan"]
        n.append(own("verse_len", ("+", (f"the hook opens the song, then {plan_.get('verse_bars')} bars for the verse" if WAYS_.kind(r) == "hook first" else
                                         f"no hook to wait for: {plan_.get('verse_bars')} bars to write on from the start"), 0.3) if 8 <= (plan_.get("verse_bars") or 0) <= 34 else
                     ("-", f"{plan_.get('verse_bars')} bars for the verse - {'a lot to write' if (plan_.get('verse_bars') or 0) > 34 else 'very short verse'}", -0.5)))
    elif h1 and felt and not CLUB_.club(r):                                   # (nobody writes a verse over a DJ intro and a breakdown)
        bars = int(round((h1 - max(0, intro or 0)) / (240.0 / felt)))
        n.append(own("verse_len", ("+", f"{bars} bars before the hook", 0.3) if 8 <= bars <= 20 else
                 ("-", f"{bars} bars before the hook - {'a lot to write' if bars > 20 else 'very short verse'}", -0.5)))
        if bars > 20 and "verse_len" not in uc:
            n.append((">", "Mixer -> Song rules -> Verse length: 8 bars", 0))
    if remix:   # judge the KEPT flow against the NEW drums
        n = []
        lk = r.get("vocal_lock")
        lk_ref = r.get("vocal_lock_ref")
        if r.get("drums_original"):
            n.append(("+", "the original drums are kept - the flow sits exactly as it was recorded", 1.5))
            lk = None
        elif lk is not None and lk_ref is not None:
            n.append(("+", f"the flow sits on the new drums like on the original (lock {lk:.3f} vs {lk_ref:.3f})", 1.5) if lk >= lk_ref - 0.006 else
                     ("-", f"the flow sits looser on the new drums than on the original (lock {lk:.3f} vs {lk_ref:.3f})", -1.5 if lk < lk_ref - 0.012 else -0.5))
            lk = None
        if lk is not None:
            if lk >= 0.028:
                n.append(("+", f"the original flow sits tight on the new drums (lock {lk:.3f})", 1.5))
            elif lk < 0.015:
                n.append(("-", f"the flow drifts against the new drums (lock {lk:.3f})", -2.0))
                n.append((">", "use Swap instruments (keeps the original drums) or Another take" if mode == "restyle" else "Another take", 0))
            else:
                n.append(("+", f"the flow mostly sits on the drums (lock {lk:.3f})", 0.3))
        if st is not None and "loose" in tags:
            n.append(("-", f"the new drums drift (steadiness {st:.2f})", -1.0))
        if kp == "every beat" and mode == "restyle":
            n.append(("+", "four-on-the-floor kick - the flow now rides a dance pulse", 0.0))
        team.append(role("Rapper", 6.0, n, "the flow still works"))
    else:
        dres, D_ = _dna_ref(r)
        if D_ is not None and D_.get("motif_notes") and not remix:
            pocket = next((t for t in D_["traits"] if "snare" in t or "hi-hat" in t), "")
            if pocket and (dres.get("n") and not dres.get("missing")):
                n.append(("+", f"the {dres['genre']} pocket I expect is there - {pocket.split(';')[0][:90]}", 0.4))
        team.append(role("Rapper", 6.0, n, "rappable"))

    # DJ - can it go in a set?
    n = []
    if st is not None and r.get("drums_original"):
        n.append(("+", "the original drums - the song's own pulse, as DJs know it", 0.5))
    elif st is not None:
        n.append(("+", "steady tempo - easy to beatmatch", 1.0) if st >= st_ok + 0.05 else
                 ("-", f"tempo pulse is loose (steadiness {st:.2f}) - beatmatching by ear will drift", -1.0))
    dj_fx = _STATE.get("dj_fx") or []
    plan_ = r.get("form_plan") or {}
    if CLUB_.club(r):                                                         # version 48: a form made for this chair
        n.append(("+", f"{plan_['intro']} bars of drums to mix in on", 0.5) if CLUB_.dj_intro(r) else ("-", "the intro isn't one to mix in on", -0.5))
    elif intro is not None:
        if intro >= 6:
            n.append(("+", f"{intro:.0f}s intro to mix in on", 0.5))
        elif intro >= 3 and mode == "beat":
            n.append(("+", f"a short intro ({intro:.0f}s) - enough to count in on", 0.2))
        elif remix:
            n.append(("+", "keeps the original's intro - DJs who play the song already know where it starts", 0.0))
        elif "intro filter" in dj_fx:
            n.append(("+", "filtered intro that opens up - something to mix in on", 0.3))
        elif "intro swell" in dj_fx:
            n.append(("+", "intro that swells up - something to mix in on", 0.3))
        else:
            n.append(own("intro_off", ("-", "starts at full power - no intro to mix in on", -0.5)))
    fd = r.get("fade_db")
    if CLUB_.club(r):
        n.append(("+", f"{plan_['outro']} bars of drums to mix out on", 0.5) if CLUB_.dj_outro(r) else ("-", "ends abruptly - hard to mix out", -0.5))
    elif fd is not None:
        n.append(own("outro_off", ("+", "clean outro to mix out of", 0.5) if (fd >= 4 or "outro filter" in dj_fx) else ("-", "ends abruptly - hard to mix out", -0.5)))
    if lift is not None:
        n.append(("+", "the hooks are easy to hear coming", 0.3) if made and lift >= 0.5 else own("flat_hooks", ("+", f"real drops at the hooks (+{lift:.1f} dB)", 1.0) if lift >= 4 else
                 ("-", "drops are small - the crowd won't feel the switch", -0.5) if lift < 2 else ("+", "noticeable drops", 0.3)))
    if move is not None:
        n.append(own("energy" if "energy" in uc else "flat_hooks", ("+", f"good energy curve ({move:.1f} dB from quiet to loud parts)", 0.5) if min(3.0, 1.5 * N_["still"]) <= move <= N_["jumpy"] else
                 ("-", "flat energy curve", -1.0) if move < N_["still"] else
                 ("+", f"modest energy curve ({move:.1f} dB)", 0.0) if move < 3 else ("-", f"energy jumps a lot ({move:.1f} dB)", -0.3)))
    dres, D_ = _dna_ref(r)
    if D_ is not None and bpm:
        lo_, hi_ = D_["bpm"]
        ok_ = any(lo_ - 2 <= x <= hi_ + 2 for x in (bpm, bpm * 2, bpm / 2))
        n.append(own("tempo", ("+", f"{bpm} BPM sits in {dres['genre']}'s range ({lo_}-{hi_}) - it mixes with other {dres['genre']} records", 0.3) if ok_ else
                 ("-", f"{bpm} BPM is outside {dres['genre']}'s range ({lo_}-{hi_}) - it won't mix with other {dres['genre']} records", -0.5)))
    team.append(role("DJ", 6.0, n, "mixable"))

    # ENGINEER - the technical master
    n = []
    lu, tp, lra = r.get("lufs"), r.get("true_peak"), r.get("lra")
    lo_lu = float(_STATE.get("level_lo") or r.get("level_lo") or -13.5)          # the level this beat was finished at on purpose
    if lu is not None:
        n.append(("+", f"loudness {lu:.1f} LUFS - right for streaming/club", 0.5) if lo_lu <= lu <= -8.5 else
                 ("-", f"loudness {lu:.1f} LUFS is off target ({lo_lu:.1f} to -8.5)", -2.0))
    if tp is not None:
        n.append(("+", f"no clipping (true peak {tp:.1f} dBTP)", 0.5) if tp <= -0.3 else ("-", f"peaks too hot ({tp:.1f} dBTP)", -2.0))
    for who_, by_ in (r.get("stands_out") or [])[:3]:                         # one instrument out of line spoils a beat (in_place.py)
        n.append(("-", f"the {who_} stands out too far (by {by_:g} dB)", -1.0 if by_ < 3 else -2.0))
    if r.get("clicks"):
        n.append(("-", f"{r['clicks']} click(s)/pop(s)", -3.0))
    else:
        n.append(("+", "no digital glitches (pops)", 0.3))
    ph = r.get("phase")
    if ph is not None:
        n.append(own("phase", ("+", f"mono-safe (phase {ph:.2f})", 0.3) if ph >= 0.3 else ("-", f"phase {ph:.2f} - parts cancel on phone speakers", -2.0)))
    if lra is not None:
        n.append(("+", f"dynamic range {lra:.0f} LU - steady, as a loop-based beat is", 0.0) if made and 2.5 <= lra < 4 else
                 ("+", f"dynamic range {lra:.0f} LU - breathes", 0.3) if 4 <= lra <= 14 else
                 ("-", f"dynamic range {lra:.0f} LU - {'squashed' if lra < 4 else 'very uneven levels'}", -0.5))
    hs = mix.get("high")
    if hs is not None and hs > N_["harsh"]:
        n.append(("-", f"top end may be harsh ({hs * 100:.1f}% above 4 kHz)", -0.5))
    if "clarity" in tags and _STATE.get("composed"):   # real samples, no AI audio: 'best quality' changes nothing here
        n.append(("-", "the top end sounds rough (bright hats / harsh highs) - the instruments' highs need taming", -0.5))
        n.append((">", "try another take (new kit + 808 variant)", 0))
    elif "clarity" in tags:
        if _STATE.get("quality_used"):
            n.append(("-", "some AI 'smear' in the top end even in best quality", -1.0))
            n.append((">", "try another take (a new seed) - best quality is already on", 0))
        else:
            n.append(("-", "AI 'smear' in the top end - a best-quality take would be cleaner", -1.0))
            n.append((">", "Change my last beat -> Make it better (best quality)", 0))
    if "muddy" in tags:
        n.append(("-", "low end too heavy for the mix", -1.0))
    if clicky_:   # MooNxShaDoOW 17 Dec: what he hates most - every ear that would notice it says so
        n.append(("-", "sharp clicky ticks in the top end", -2.0))
    elif ticky_:
        n.append(("-", "ticky top end - the hats could be softer", -0.5))
    team.append(role("Engineer", 7.5, n, "clean master"))

    # A&R - would it work out there?
    avg = float(np.mean([t_[1] for t_ in team]))
    n = []
    if remix and ("same" in tags if mode == "swap" else "vibe" in tags):
        n.append(("-", "the idea of the remix doesn't land yet", -1.0))
    elif remix:
        n.append(("+", "a remix people who know the original would replay", 1.0))
    if h1 and not remix and CLUB_.club(r):                                    # (a club record: the drop comes after the DJ's drums and the breakdown, nobody waits for a chorus)
        n.append(("+", f"the first drop at {mm(h1)}, after a DJ intro and a breakdown - how its records are built", 0.5))
    elif h1 and not remix:
        n.append(own("verse_len", ("+", f"hook arrives at {mm(h1)} - early enough for streaming", 1.0) if h1 <= 60 else
                 ("-", f"hook arrives late ({mm(h1)}) - listeners skip before the chorus", -1.0) if h1 > 75 else
                 ("+", f"hook at {mm(h1)}", 0.0)))
    if dur:
        n.append(own("length", ("+", f"{mm(dur)} - a radio-friendly length", 0.5) if 140 <= dur <= 220 else
                 ("+", f"{mm(dur)} - a club length", 0.0) if CLUB_.club(r) and dur <= 420 else ("-", f"{mm(dur)} long", -0.3)))
    if close_ref or genre_ok:
        n.append(("+", "fits its lane - fans of that sound will get it", 1.0))
    if ev.get("verdict") == "BAD":
        n.append(("-", "not release-ready yet", -1.5))
    dres, D_ = _dna_ref(r)
    if D_ is not None and dres.get("n") and not remix:   # A&R: will fans of the genre recognise it?
        k_, n_ = dres["ok"], dres["n"]
        n.append(("+", f"reads as {dres['genre']} on paper - {k_}/{n_} of its defining traits", 0.4) if k_ == n_ else
                 ("-", f"only {k_}/{n_} {dres['genre']} traits - fans will hear something else", -0.6))
    team.append(role("A&R", 5.0 + 0.5 * (avg - 5), n, "solid, needs a standout moment"))
    return team


def _clicky(t):
    """Sharp ticks that annoy (MooNxShaDoOW's ratings, 17 Dec): 4+ per second sticking out 27 dB+ of the high end, or loud ones."""
    return bool(t) and ((t.get("rate", 0) >= 4.0 and t.get("spike_db", 0) >= 27.0 and t.get("out_db", 0) >= -16.0) or t.get("out_db", -99) >= -7.0)


def _ticky(t):
    """Milder: steady ticks 6+/s sticking out 11 dB+ (MooNxShaDoOW 17 Dec heard 6.5/s at 12-13 dB in trap + r&b as 'the same
    clicking instrument in every beat'; the lo-fi (5/s) and the piano swap (8.6 dB) he liked stay below)."""
    return bool(t) and not _clicky(t) and t.get("rate", 0) >= 6.0 and t.get("spike_db", 0) >= 11.0 and t.get("out_db", 0) >= -20.0   # (heard at -12 to -17 dB; official trap instrumentals have theirs at -11 to -20: under that they are the genre)


def _team_verdict(team):
    """What the team agrees on: overall score, strengths, the most important fix (and who raised it), next step."""
    if not team:
        return ""
    w_ = _STATE.get("role_weights") or {}   # calibrate_team.py: members who hear like MooNxShaDoOW count more
    avg = float(sum(t[1] * float(w_.get(t[0], 1.0)) for t in team) / max(1e-9, sum(float(w_.get(t[0], 1.0)) for t in team)))
    fixes = {}
    for r_, _s, _summ, notes in team:
        for k, t in notes:
            if k == ">":
                fixes.setdefault(t, []).append(r_)
    lows = sorted(team, key=lambda t: t[1])[:2]
    top_fix = max(fixes.items(), key=lambda kv: len(kv[1])) if fixes else None
    out = f"TEAM VERDICT {avg:.1f}/10 - strongest: {', '.join(t[0] for t in sorted(team, key=lambda t: -t[1])[:2])}; "
    out += f"weakest: {', '.join(f'{t[0]} ({t[1]})' for t in lows)}"
    if top_fix:
        out += f". Next step (suggested by {' + '.join(top_fix[1])}): {top_fix[0]}"
        others = [f"{' + '.join(w)}: {t}" for t, w in fixes.items() if t != top_fix[0]]
        if others:
            out += ". Other suggestions - " + "; ".join(others[:3])
    elif avg >= 8:
        out += ". Next step (whole team): keep it" + ("" if _STATE.get("mode") in ("swap", "restyle") else " - write to it")
    return out


def _mmss(t):
    t = int(round(float(t)))
    return f"{t // 60}:{t % 60:02d}"


def _producer_take(ev, r, mode):
    """A short, human opinion: what a producer would say after one listen. Score out of 10."""
    tags = [t for t, _ in ev["problems"]]
    score = 10 - 1.5 * sum(problem_weight(t, mode) for t in tags)
    if ev["listened"] and any(w.startswith("it clearly sounds like") for w in ev["works"]):
        score += 0.5
    cap = {"GOOD": 10, "WEAK": 7, "BAD": 5}.get(ev.get("verdict"), 10)
    floor = {"GOOD": 8, "WEAK": 5, "BAD": 1}.get(ev.get("verdict"), 1)
    score = int(max(floor, min(cap, round(score))))
    what = {"beat": "beat", "swap": "remix", "restyle": "remix"}.get(mode, "track")
    s = []
    if score >= 8:
        s.append(f"Strong {what} - I'd keep it.")
    elif score >= 6:
        s.append(f"Decent {what} with a couple of things holding it back.")
    elif score >= 4:
        s.append("Usable idea, but it doesn't sound finished yet.")
    else:
        s.append(f"I wouldn't use this {what} as it is.")
    good = [w for w in ev["works"] if not w.startswith("hook ")][:2]
    if good:
        s.append("Good: " + "; ".join(good) + ".")
    if "vibe" in tags:
        s.append("Biggest issue: it doesn't sound like the genre you asked for.")
    elif "same" in tags:
        s.append("Biggest issue: it doesn't feel like the original song any more.")
    elif "offbeat" in tags:
        s.append("Biggest issue: the rap drifts against the drums - it'll feel off when you listen.")
    elif "muddy" in tags:
        s.append("Biggest issue: too much low end - the bass swallows the melody.")
    elif "thin" in tags:
        s.append("Biggest issue: no weight in the low end.")
    elif "glitch" in tags:
        s.append("Biggest issue: audible clicks - fixable, but they break the vibe.")
    elif "mix_ref" in tags:
        s.append("Biggest issue: the mix is off its target - " +
                 next(t for g_, t in ev["problems"] if g_ == "mix_ref").split(" - ", 1)[1])
    mixl = next((l for l in ev.get("lines", []) if l.startswith("mix vs ")), "")
    if mixl and "mix_ref" not in tags:
        s.append("Mix " + mixl[4:].replace(": ", ": ", 1) + ".")
    if r:
        intro = r.get("intro_sec")
        if intro is not None and mode == "beat":
            h1 = (r.get("hooks") or [999])[0]
            if CLUB_.dj_intro(r):
                pass
            elif WAYS_.kind(r) == "hook first" and h1 < 30:                   # version 49
                s.append(f"The hook comes first, {int(h1)}s in.")
            elif WAYS_.kind(r) == "no hook":
                s.append("There is no hook, on purpose: long verses, as many Detroit records have.")
            elif intro > 25 and intro < h1 - 4:   # an intro that runs straight into Hook 1 (>= 30 s by design) is not a fault
                s.append(f"The intro runs {intro}s before the beat really starts - long if you want to come in early.")
            elif intro <= 4:
                s.append("It starts straight away, no build-up.")
        lift = r.get("hook_lift_db")
        if lift is not None:
            s.append(f"The hooks {'clearly lift' if lift >= float(_STATE.get('lift_want') or 3.0) - 0.05 else 'lift a little' if lift >= 1.5 else 'barely lift'} "
                     f"over the verses ({lift:+.1f} dB).")
    return score, " ".join(s)


def format_critique(ev, full=True):
    panel = ev.get("panel") or []
    if not full:   # one line for take lists
        top = ev["problems"][0][1].split(" - ")[0] if ev["problems"] else "no problems found"
        pl = ("\npanel: " + " | ".join(f"{p_[0]} {p_[1]}/10 - {p_[2]}" for p_ in panel[1:])
              + "\n" + _team_verdict(panel)) if panel else ""
        return f"critique: {ev['verdict']} {ev.get('score10', '?')}/10 - {top}" + (f"\nproducer's take: {ev['opinion']}" if ev.get("opinion") else "") + pl
    out = [f"CRITIQUE {ev['verdict']} ({ev.get('score10', '?')}/10): {ev['name']}"]
    if ev.get("opinion"):
        out.append(f"Producer's take: {ev['opinion']}")
    if panel:
        out.append("THE TEAM (each hears it through their own job):")
        for p_ in panel:
            out.append(f"  {p_[0]} {p_[1]}/10 - {p_[2]}")
            out += [f"      {k} {t}" for k, t in p_[3]]
        out.append(_team_verdict(panel))
    if ev["problems"]:
        out.append("Why it may sound bad (most important first):")
        out += [f"  - {t}" for _, t in ev["problems"][:6]]
    if ev["works"]:
        out.append("What works:")
        out += [f"  + {w}" for w in ev["works"][:4]]
    if ev["lines"]:
        out.append("AI listening:")
        out += [f"  {l}" for l in ev["lines"]]
    if ev["tips"]:
        out.append("Try next:")
        out += [f"  > {t}" for t in ev["tips"][:3]]
    out.append("(AI impressions are approximate - your ears decide.)")
    return "\n".join(out)


def critique(path, numbers=None, genre_hint="", mode="check", ffmpeg="ffmpeg"):
    return format_critique(evaluate(path, numbers, genre_hint, mode, ffmpeg))


# ---------------------------------------------------------------- self-test
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--selftest":
    sys.path.insert(0, STUDIO_DIR)
    import trackcheck as tc
    ff = os.environ.get("FFMPEG", "ffmpeg")
    t0 = time.time()
    print("loading CLAP (first run downloads ~780 MB)...", flush=True)
    print("model ok" if available() else f"MODEL FAILED: {_STATE['error']}", f"({time.time() - t0:.0f}s)", flush=True)
    for f in sys.argv[2:]:
        t1 = time.time()
        r = tc.analyze_track(f, None, ff, os.environ.get("FFPROBE"))
        print("\n" + critique(f, r, ffmpeg=ff), f"\n[{time.time() - t1:.1f}s]", flush=True)


# ---------------------------------------------------------------- one-time setup (critic_setup.bat)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--setup":
    import glob
    sys.path.insert(0, STUDIO_DIR)
    import trackcheck as tc
    ff, fp_ = os.environ.get("FFMPEG", "ffmpeg"), os.environ.get("FFPROBE")
    try:
        import studio_paths as _sp_
        beats = _sp_.BEATS_DIR
    except Exception:
        beats = os.environ.get("BEATS_DIR", os.path.join(STUDIO_DIR, "beats"))
    t0 = time.time()
    print("Loading the AI critic (first time downloads ~780 MB, a few minutes)...", flush=True)
    if not available():
        print("FAILED:", _STATE["error"])
        sys.exit(1)
    print(f"model ready: {_STATE.get('model_id')} ({time.time() - t0:.0f}s)\n", flush=True)
    # MooNxShaDoOW's verdicts given in chat so far (his own words)
    seeds = [("Synthwave_Remix_v2.mp3", True, "best one"), ("Synthwave_Remix_v4.mp3", False, "poor"),
             ("Ether_Synthwave_Remix_v1.mp3", False, "didn't like any of the Ether synthwave remixes"),
             ("Ether_Synthwave_Remix_v2.mp3", False, "didn't like any of the Ether synthwave remixes"),
             ("Ether_Synthwave_Remix_v3.mp3", False, "didn't like any of the Ether synthwave remixes")]
    # (file names marked "good" are NOT used - a label doesn't mean MooNxShaDoOW likes the beat)
    taste = _taste(strict=True)   # re-seed from scratch (drops old wrong guesses, keeps real ratings)
    taste["tracks"] = {k: v for k, v in taste["tracks"].items()
                       if _same_model(v) and v.get("reason") not in ("marked good in the file name", "best one", "poor",
                                                  "didn't like any of the Ether synthwave remixes")}
    SF.write(TASTE_FILE, taste)
    for f, lk, why in seeds:
        p = os.path.join(beats, f)
        if os.path.exists(p):
            t1 = time.time()
            print(rate(p, lk, why, ff), f"[{time.time() - t1:.1f}s]", flush=True)
    print()
    for f in sorted(glob.glob(os.path.join(beats, "*.mp3")), key=os.path.getmtime)[-4:]:
        t1 = time.time()
        r = tc.analyze_track(f, None, ff, fp_)
        print(critique(f, r, ffmpeg=ff), f"\n[{time.time() - t1:.1f}s]\n", flush=True)
    print("SETUP DONE")

