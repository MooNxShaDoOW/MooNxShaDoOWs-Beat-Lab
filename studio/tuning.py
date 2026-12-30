"""The one place for the numbers (24 Dec 2026, MooNxShaDoOW: "Make it so when you modfiy there it gets modified in relevant code to make faster adjustments when needed").

tuning.json holds changes: {"key": what, "who": a genre, a style or "all", "since": version, "value": ..., "why": ...}. The code that makes beats and the Detail Check
(details.py) read the same value, so changing it there changes both. Nobody edits two files, and no rule is left behind that still expects the old number.

    dna.<x>     any trait of a genre or style (genre_dna.py, styles.py "dna"): dna.bpm, dna.swing, dna.lead_pref, dna.motif_notes ...
    style.<x>   any part of a style (styles.py): style.kick, style.ways, style.snares, style.chords_how, style.tone, style.kick_len ...
    team.<x>    what the team wants (team_room.EXPERT): team.lead, team.hats, team.kicks ...
    chords.<scale>   a genre's or style's page of chord loops (progressions.py)
    the KNOBS below: single numbers

Old beats: a beat remembers the version it was made with (its "variety"). It reads the values that were true then, so it re-plays exactly, whatever is changed later.
set_() writes a change for the version being worked on; once that version is out (lock()), the next change starts a new one."""
import json
import os
import threading

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tuning.json")
#  name: (value when nobody changed it, in plain words)
KNOBS = {                                                                     # ... , the least and the most it can be)
    "tune.eighths_from": (104.0, "from this tempo (as it is counted) a melody is written in eighths, not sixteenths", 60, 240),
    "kick.floor_fast":   (.55, "how many fast pop beats have a kick on every beat", 0, 1),
    "kick.floor_slow":   (.30, "how many slower pop beats have a kick on every beat", 0, 1),
    "hat.echo":          (True, "a faint hat may follow a loud one within a sixteenth", 0, 1),
    "hat.ring_ms":      (9999, "how long a closed hat may ring; longer is an open hat", 40, 9999),
    "tune.surprise":    (0.0, "in how many beats one thing happens, once, that nobody expects (theme.py)", 0, 1),
    "tune.run_s":       (0, "notes closer than this, three in a row, are more than anyone sings: the middle one goes (0 = leave them)", 0, .3),
    "clap.hands":        (4, "the most hands in a clap", 1, 7),
    "clap.spread_ms":    (30.0, "a clap from its first hand to its last", 1, 60),
    "clap.most_s":       (9.0, "the longest a clap may ring (s): a long one drags behind the snare", .03, 9),
    "snare.most_s":      (9.0, "the longest a snare may ring (s)", .03, 9),
    "clap.fizz_db":      (.5, "how much brighter than the recording a made clap or snare may be", -12, 12),
    "chord.ideas":       (200, "how many ways of playing the chords are tried for a beat; the one least like the last beats' stays", 1, 300),
    "chord.far":         (1.0, "how hard a beat's chords keep away from the last beats' (0 = not at all)", 0, 3),
    "chord.fit":         (1.0, "how much it counts that the chords go with the rest of the beat: its tune, its groove, how full and how quick it is (0 = not at all)", 0, 3),
    "chord.looks":       (1.0, "how often the chords' sound goes through something: a phaser, an old record, a pushed amp (0 = never)", 0, 1),
    "drum.ideas":       (24, "how many kicks, snares and claps are tried for a beat; the one least like the last beats' stays", 1, 60),
    "drum.real":        (1.0, "how much of a real, recorded stroke is inside a drum (0 none, 1 as usual)", 0, 2),
    "drum.body":        (1.0, "how much drumhead, air and shell a kick has (0 a clean one, 1 as usual)", 0, 2),
    "drum.peak":        (.85, "the top of a drum's attack next to the kit's own", .5, 1.15),
    "kick.long":        (1.0, "how long a kick rings (1 as usual)", .4, 2),
    "mix.ear_db":       (99, "how many dB louder an instrument may be in one ear than in the other (headsets)", 0, 99),
    "mix.dust":         (-1, "vinyl and tape on the whole beat: 0 none, 1 lo-fi; -1 = the genre's own", -1, 1),
    "mix.bass_room_db":  (6.0, "how far the master may turn a heavy low end down", 0, 12),
}
_here = threading.local()
_data = {"t": 0.0, "d": None}


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {"version": 37, "locked": False, "changes": []}


def forget():
    _data.update(d=None, t=0.0, file="")


def data():
    try:
        t = os.path.getmtime(FILE)
        if _data["d"] is None or t != _data["t"] or _data.get("file") != FILE:
            with open(FILE, encoding="utf-8") as fh:
                _data.update(d=json.load(fh), t=t, file=FILE)
    except Exception:
        if _data["d"] is None:
            _data["d"] = {"version": 37, "locked": False, "changes": []}
    return _data["d"]


def latest() -> int:
    return int(data()["version"])


def use(version=None):
    """This thread works on a beat of that version now (None: the newest)."""
    _here.v = version


def now() -> int:
    v = getattr(_here, "v", None)
    return latest() if v is None else int(v)


ERA = {"90s g-funk": 71}                                                      # styles.OLD: an earlier sound keeps the numbers of its time, whatever is set later


def of(replay) -> int:
    """The version whose numbers a beat plays with."""
    v = int(replay.get("variety") or 1)
    return min(v, ERA.get(replay.get("era"), v))


class as_of:
    """with as_of(version): the numbers of that version, then back to what it was."""
    def __init__(self, version):
        self.v = version

    def __enter__(self):
        self.old = getattr(_here, "v", None)
        _here.v = self.v

    def __exit__(self, *a):
        _here.v = self.old


def of_its_time(fn):
    """A function whose first argument is a beat (or None): it reads the numbers that beat was made with."""
    import functools

    @functools.wraps(fn)
    def run(S, *a, **k):
        with as_of(None if getattr(S, "replay", None) is None else of(S.replay)):
            return fn(S, *a, **k)
    return run


def _find(key, who):
    v, best = now(), None
    for w in tuple(who) + ("all",):
        for c in data()["changes"]:
            if c["key"] == key and c["who"] == w and c["since"] <= v and (best is None or c["since"] >= best["since"]):
                best = c
        if best is not None:
            return best
    return None


def get(key, *who):
    """A knob's value for this style, else this genre, else everybody."""
    c = _find(key, [w for w in who if w])
    return c["value"] if c else KNOBS[key][0]


def changed(key, *who) -> bool:
    """Was this set here, for this style or genre?"""
    v = now()
    return any(c["key"] == key and c["who"] in who and c["who"] and c["since"] <= v for c in data()["changes"])


def off_the_never_list(D, *who):
    """A sound that was set for a genre is not on the list of sounds it never uses."""
    keys = [k for k in ("lead_pref", "chords_pref", "double_pref", "arp_pref", "lead_force") if changed("dna." + k, *who)]
    if not keys or changed("dna.not_inst", *who):
        return D
    mine = {x for k in keys for x in ([D.get(k)] if isinstance(D.get(k), str) else D.get(k) or [])}
    return dict(D, not_inst=[x for x in D.get("not_inst") or [] if x not in mine])


def over(area, who, base):
    """base with every change of that area laid on top; base itself when there is none (it is never altered)."""
    p, v, got = area + ".", now(), {}
    for c in data()["changes"]:
        if c["who"] == who and c["key"].startswith(p) and c["since"] <= v:
            k = c["key"][len(p):]
            if k not in got or c["since"] >= got[k][0]:
                got[k] = (c["since"], c["value"])
    if not got:
        return base
    return {**(base or {}), **{k: _like(x[1], (base or {}).get(k)) for k, x in got.items()}}


def count(x, r):
    """A whole number of things for this beat. 2.5 is 2 for some beats and 3 for others, so the average is what was asked. (A whole number costs no dice: old beats stay.)"""
    x = float(x)
    if x == int(x):
        return int(x)
    return int(x // 1) + (r.random() < x - x // 1)


def between(rng, lo, hi):
    """A number of a range: whole ends as always, else to the tenth."""
    if float(lo) == int(lo) and float(hi) == int(hi):
        return float(rng.randint(int(lo), int(hi)))
    return round(rng.uniform(float(lo), float(hi)), 1)


def per_beat(D, seed):
    """The parts of a genre's DNA that are counted in whole things, settled for this one beat."""
    import random
    mn, bs = D.get("motif_notes"), D.get("bass")
    cut = lambda v: any(float(x) != int(x) for x in v)
    if mn and any(cut(v) for v in mn.values()):
        r = random.Random(f"{seed or 1}:notes")
        D = dict(D, motif_notes={k: tuple(sorted(count(x, r) for x in v)) for k, v in mn.items()})
    if bs and cut([bs.get("slides_per_8_bars") or 0]):
        D = dict(D, bass=dict(bs, slides_per_8_bars=count(bs["slides_per_8_bars"], random.Random(f"{seed or 1}:slides"))))
    return D


def _like(x, old):
    """JSON has only lists: ranges and lines are tuples in the code."""
    if isinstance(x, list) and x and all(isinstance(y, list) for y in x):
        return [tuple(y) for y in x]
    return tuple(x) if isinstance(x, list) and isinstance(old, tuple) else x


def set_(key, who, value, why=""):
    """Saves a change once it is understood and possible (tuning_rules.clean); raises tuning_rules.Refused with the reason when it isn't.
    Only for changing the music rules while developing: tuning_rules.py is in the repository, not in the download, and the app never calls this."""
    import tuning_rules as R
    key, who, value, _notes = R.clean(key, who, value)
    return put(key, who, value, why)


def put(key, who, value, why=""):
    """Saves a value that went through tuning_rules.clean() already."""
    d = json.loads(json.dumps(data()))
    if d.get("locked"):
        d["version"], d["locked"] = d["version"] + 1, False
    v = d["version"]
    d["changes"] = [c for c in d["changes"] if not (c["key"] == key and c["who"] == who and c["since"] == v)] + [{"key": key, "who": who, "since": v, "value": value, "why": why}]
    _save(d)
    return v


def undo(key, who):
    """Takes back a change of the version being worked on (never one that beats were made with)."""
    d = json.loads(json.dumps(data()))
    if d.get("locked"):
        return False
    n = len(d["changes"])
    d["changes"] = [c for c in d["changes"] if not (c["key"] == key and c["who"] == who and c["since"] == d["version"])]
    _save(d)
    return len(d["changes"]) < n


def lock():
    """This version goes out: beats will be made with it, so it never changes again."""
    d = json.loads(json.dumps(data()))
    d["locked"] = True
    _save(d)
    return d["version"]


def _save(d):
    tmp = FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write('{"version": %d, "locked": %s, "changes": [\n' % (d["version"], json.dumps(bool(d.get("locked")))))
        fh.write(",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in sorted(d["changes"], key=lambda c: (c["since"], c["who"], c["key"]))))
        fh.write("\n]}\n")
    os.replace(tmp, FILE)
    forget()                                                                  # (two saves can fall into one tick of the clock)
    _data["d"] = None
