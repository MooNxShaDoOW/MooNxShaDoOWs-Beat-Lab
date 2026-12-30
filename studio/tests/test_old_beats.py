"""A beat that was made once is written the same way for ever: the Mixer plays it again from its recipe, years later.

old_beats.json holds a fingerprint of every kind of beat: each tuning version, genre and style, plus the special ways to ask for one.
A line here goes red when a change reaches beats that are already on somebody's PC. New ways of composing belong behind a new tuning
version (tuning.py); then the old lines stay as they are and new ones are added:

    python tests/test_old_beats.py add      fingerprints for beats that have none yet (it never changes a line that is there)

The sound itself (the samples, the mix) isn't checked here: that needs all the instruments.
"""
import hashlib
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import aims  # noqa: E402
import composer as C  # noqa: E402
import styles as STY  # noqa: E402

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "old_beats.json")
AV = sorted({"piano", "grand_piano", "epiano", "epiano_soft", "epiano_bell", "wurli", "rhodes", "strings", "synth_pad", "bell", "pluck", "guitar",
             "acoustic_guitar", "nylon", "flute", "harp", "organ", "organ_soft", "choir", "glock", "square_lead", "saw_lead", "synth_lead", "sub_bass",
             "808", "bass_guitar", "upright_bass", "moog_bass", "reese", "fm_bass", "brass", "vibes", "marimba", "music_box", "cello", "violin",
             "cowbell808", "gfunk_whistle", "talkbox", "dist_lead", "chip_lead"})   # written down here: a new instrument must not change this list
GENRES = ("trap", "drill", "phonk", "rage", "plugg", "g-funk", "boom bap", "lo-fi", "hip hop", "r&b", "pop")
aims.LIB = C.REF_LIB = os.path.join(_setup._TMP, "none.json")   # what this PC has learned from songs grows: the beat's recipe keeps its own aim
PARENT = {"jersey club": "trap", "jersey drill": "drill", "detroit": "trap", "milwaukee": "trap", "chicago drill": "drill", "jerk drill": "drill",
          "jerk": "plugg", "memphis rap": "phonk", "modern west coast": "hip hop", "crunk": "trap", "uk drill": "drill", "ny drill": "drill",
          "drift phonk": "phonk", "brazilian phonk": "phonk", "pluggnb": "plugg", "dark plugg": "plugg", "jazz rap": "boom bap", "jazzhop": "lo-fi",
          "new orleans bounce": "hip hop", "neo soul": "r&b", "trap soul": "r&b", "new jack swing": "r&b", "synth-pop": "pop", "dance pop": "pop", "house": "pop",
          "deep house": "pop", "tech house": "pop", "afro house": "pop", "90s g-funk": "g-funk"}
# the special ways to ask: {name: what compose() gets}
WAYS = {"long": dict(duration=330.0), "short": dict(duration=95.0), "early hook": dict(verse_bars=8), "his key and tempo": dict(bpm=94.0, key="Am"),
        "instrumental": dict(prefs={"feel": {"voice": "off"}}), "own rules": dict(prefs={"rules": {"hooks": 1, "outro": False}}), "second take": dict(alt=777), "a mood": dict(words="a sad beat")}


def plain(x):
    """The same value on every PC: no set order, no last digits of a calculation."""
    if isinstance(x, dict):
        return sorted(([str(k), plain(v)] for k, v in x.items()), key=lambda p: p[0])
    if isinstance(x, (set, frozenset)):
        return sorted((plain(v) for v in x), key=repr)
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, bool) or x is None or isinstance(x, (int, str)):
        return x
    try:
        return round(float(x), 4) + 0.0
    except (TypeError, ValueError):
        return type(x).__name__


def mark(x) -> str:
    return hashlib.sha256(json.dumps(plain(x), ensure_ascii=False).encode()).hexdigest()[:12]


def beat(version, genre, style="", way=""):
    kw = dict(seed=1000 + version * 7 + len(genre) + len(style), duration=150.0, available=AV, prefs={}, recent=[], variety=version, style=style, words="",
              form_hist={"all1": [], "g3": [], "seen": []})
    kw.update(WAYS.get(way) or {})
    S = C.compose(genre, **kw)
    return {"notes": mark(S.notes), "drums": mark(S.drums), "instruments": mark(S.inst), "playing": mark(getattr(S, "art", None)), "sections": mark(S.sections), "tempo, key": mark([S.bpm, S.key]),
            "design": mark(getattr(S, "design", None))}


def wanted(newest):
    """Every version with four of the genres (they take turns), every style and every special way with the versions that knew them."""
    out = []
    for v in range(1, newest + 1):
        out += [(v, GENRES[(v * 4 + i) % len(GENRES)], "", "") for i in range(4)]
    for v in sorted({37, 41, 44, 46, 49, newest}):
        out += [(v, g, "", "") for g in GENRES] + [(v, PARENT[s], s, "") for s in STY.STYLES if s in PARENT]
    for v in sorted({30, 46, newest}):
        out += [(v, g, "", w) for w in WAYS for g in ("trap", "g-funk", "r&b")]
    return list(dict.fromkeys(out))


def name(b) -> str:
    return " | ".join([f"{b[0]:02d}"] + [x for x in b[1:]])


def load() -> dict:
    with open(FILE, encoding="utf-8") as fh:
        return json.load(fh)


class Same:
    PART, PARTS = 0, 4

    def same(self):
        old = load()
        mine = sorted(old)[self.PART::self.PARTS]
        self.assertGreater(len(mine), 50)
        bad = []
        for k in mine:
            v, g, s, w = [x.strip() for x in k.split("|")]
            new = beat(int(v), g, s, w)
            if new != old[k]:
                bad.append(f"{k}: " + ", ".join(p for p in new if new[p] != old[k].get(p)))
        self.assertFalse(bad, f"{len(bad)} of {len(mine)} old beats would change (what changed is named):\n" + "\n".join(bad[:20]))


class Part1(Same, unittest.TestCase):
    PART = 0

    def test_old_beats_are_written_the_same(self):
        self.same()

    def test_every_kind_has_a_fingerprint(self):
        miss = [name(b) for b in wanted(C.TUNE_.latest()) if name(b) not in load()]
        self.assertFalse(miss, "no fingerprint yet - run: python tests/test_old_beats.py add\n" + "\n".join(miss[:20]))
        self.assertFalse([s for s, d in STY.STYLES.items() if PARENT.get(s) != d["parent"]], "a style without its genre in PARENT")


class Part2(Same, unittest.TestCase):
    PART = 1

    def test_old_beats_are_written_the_same(self):
        self.same()


class Part3(Same, unittest.TestCase):
    PART = 2

    def test_old_beats_are_written_the_same(self):
        self.same()


class Part4(Same, unittest.TestCase):
    PART = 3

    def test_old_beats_are_written_the_same(self):
        self.same()


if __name__ == "__main__":
    if sys.argv[1:] == ["add"]:
        have = load() if os.path.exists(FILE) else {}
        new = {name(b): beat(*b) for b in wanted(C.TUNE_.latest()) if name(b) not in have}
        have.update(new)
        with open(FILE + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
            fh.write("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(have[k])}" for k in sorted(have)) + "\n}\n")
        os.replace(FILE + ".tmp", FILE)
        print(f"{len(new)} added, {len(have)} in all")
    else:
        unittest.main()
