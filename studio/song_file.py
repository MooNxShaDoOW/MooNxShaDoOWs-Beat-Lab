"""A song from the PC instead of a link. The app keeps a copy (logs/songs) and gives it a link of its own, so everything that takes a song link takes the file too:
beat like a song, remix, swap, check a song and "another take".

The link never goes online: names under .invalid lead nowhere, by the internet's own rules (RFC 2606), and the studio takes the copy before anything is asked.
Only the song's name is looked up, to find its genre. The picked file itself is read once and never touched."""
import hashlib
import json
import os
import re
import subprocess
import tempfile

HOST = "https://song.invalid/"
LINK = re.compile(r"https://song\.invalid/([0-9a-f]{12})(?![\w-])")
EXT = (".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aif", ".aiff")
MAX_MB, SHORT, LONG, KEEP = 200, 30, 600, 12                                  # MB, seconds, seconds, songs
NOT_A_SONG = "That isn't a song file. Pick an MP3, WAV, FLAC, M4A, OGG or AIFF."
TOO_BIG = "That file is over 200 MB. Pick a smaller one."
TOO_SHORT = "That song is too short. Pick one of at least 30 seconds."
TOO_LONG = "That song is over 10 minutes. Pick a shorter one."
SILENT = "There is no sound in that file. Pick another one."
GONE = "That song file isn't in Beat Lab any more. Pick it again."
ALL = (NOT_A_SONG, TOO_BIG, TOO_SHORT, TOO_LONG, SILENT, GONE)
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class SongError(ValueError):
    pass


def _folder(log_dir):
    return os.path.join(log_dir, "songs")


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300, creationflags=_NO_WINDOW)


def _clean(s, n=120):
    s = re.sub(r"[\x00-\x1f\x7f<>{}\"]+", " ", str(s or ""))
    return re.sub(r"\s+", " ", s).strip()[:n]


def _named(tags, fname):
    """(title, artist, track): the file's own tags when both are there, else its name ("Artist - Song.mp3")."""
    t = {str(k).lower(): _clean(v) for k, v in (tags or {}).items()}
    if t.get("artist") and t.get("title"):
        return f"{t['artist']} - {t['title']}"[:160], t["artist"], t["title"]
    stem = _clean(os.path.splitext(os.path.basename(str(fname).replace("\\", "/")))[0].replace("_", " "), 160)
    stem = re.sub(r"^\d{1,2}\s*[.)-]\s+(?=\S)", "", stem)                     # "03 - Song": the track's number on its album
    m = re.match(r"(.+?)\s+[-\u2013]\s+(.+)", stem)
    return stem or "Song", m.group(1) if m else "", m.group(2) if m else ""


def seconds(path, ffmpeg):
    """How long this sound file is; 0 when it can't be told."""
    probe = os.path.join(os.path.dirname(ffmpeg), "ffprobe" + os.path.splitext(ffmpeg)[1])
    try:
        return float(_run([probe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout.strip() or 0)
    except (ValueError, OSError, subprocess.SubprocessError):
        return 0.0


def add(path, fname, log_dir, ffmpeg):
    """Keeps the song at `path` (the app's own temporary copy) under the name it was picked with -> {"link", "title", "secs"}."""
    if os.path.splitext(str(fname))[1].lower() not in EXT:
        raise SongError(NOT_A_SONG)
    probe = os.path.join(os.path.dirname(ffmpeg), "ffprobe" + os.path.splitext(ffmpeg)[1])
    only = ["-protocol_whitelist", "file"]                                    # a playlist that calls itself .mp3 can't fetch anything
    r = _run([probe, "-v", "error", *only, "-select_streams", "a:0", "-show_entries", "stream=codec_type:stream_tags:format=duration:format_tags", "-of", "json", path])
    try:
        d = json.loads(r.stdout or "{}")
        secs = float((d.get("format") or {}).get("duration") or 0)
    except ValueError:
        d, secs = {}, 0.0
    if not d.get("streams") or secs <= 0:
        raise SongError(NOT_A_SONG)
    if secs < SHORT:
        raise SongError(TOO_SHORT)
    if secs > LONG:
        raise SongError(TOO_LONG)
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for part in iter(lambda: fh.read(1 << 20), b""):
            h.update(part)
    sid, folder = h.hexdigest()[:12], _folder(log_dir)
    title, artist, track = _named({**(d["streams"][0].get("tags") or {}), **((d.get("format") or {}).get("tags") or {})}, fname)
    os.makedirs(folder, exist_ok=True)
    song = os.path.join(folder, sid + ".mp3")
    if not os.path.isfile(song):
        part = song + ".part"
        try:
            r = _run([ffmpeg, "-nostdin", "-y", "-hide_banner", *only, "-i", path, "-map", "0:a:0", "-map_metadata", "-1", "-af", "volumedetect", "-ar", "44100", "-ac", "2",
                      "-c:a", "libmp3lame", "-b:a", "320k", "-f", "mp3", part])
            loud = re.search(r"max_volume: (-?[\d.]+|-inf) dB", r.stderr or "")
            if r.returncode or not loud:
                raise SongError(NOT_A_SONG)
            if loud.group(1) == "-inf" or float(loud.group(1)) < -60:
                raise SongError(SILENT)
            os.replace(part, song)
        finally:
            if os.path.exists(part):
                os.remove(part)
    os.utime(song)                                                            # picked again: it counts as new
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".part")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump({"title": title, "artist": artist, "track": track, "secs": round(secs, 1)}, fh, ensure_ascii=False)
    os.replace(tmp, os.path.join(folder, sid + ".json"))
    _tidy(folder)
    return {"link": HOST + sid, "title": title, "secs": round(secs, 1)}


def _tidy(folder):
    """The newest KEEP songs stay. Only copies the app made itself are here."""
    ids = sorted((f[:-4] for f in os.listdir(folder) if re.fullmatch(r"[0-9a-f]{12}\.mp3", f)), key=lambda s: os.path.getmtime(os.path.join(folder, s + ".mp3")), reverse=True)
    for sid in ids[KEEP:]:
        for ext in (".mp3", ".json"):
            try:
                os.remove(os.path.join(folder, sid + ext))
            except OSError:
                pass                                                          # still being read: the next song takes it away


def find(link, log_dir):
    """The kept song behind a link: {"path", "title", "artist", "track", "secs"}, or None when it isn't the app's own link. SongError: it isn't there any more."""
    m = LINK.match(str(link or "").strip())
    if not m:
        return None
    song = os.path.join(_folder(log_dir), m.group(1) + ".mp3")
    try:
        with open(song[:-4] + ".json", encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        d = None
    if not isinstance(d, dict) or not os.path.isfile(song):
        raise SongError(GONE)
    return {"path": song, "title": str(d.get("title") or "Song"), "artist": str(d.get("artist") or ""), "track": str(d.get("track") or ""), "secs": float(d.get("secs") or 0)}


def info(link, log_dir):
    """What a link's page would have said about the song, or None when it isn't the app's own link."""
    try:
        s = find(link, log_dir)
    except SongError:
        return {}
    return None if s is None else {"title": s["title"], "artist": s["artist"], "track": s["track"], "uploader": "", "release_year": None, "upload_date": None,
                                   "duration": s["secs"], "tags": [], "description": ""}


def words(text, log_dir):
    """A text for people: the song's name instead of the app's own link."""
    def name(m):
        try:
            return "\u201c" + find(m.group(0), log_dir)["title"] + "\u201d"
        except SongError:
            return "a song file"
    return LINK.sub(name, str(text or ""))
