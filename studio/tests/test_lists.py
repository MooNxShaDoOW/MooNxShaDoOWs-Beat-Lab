"""The user's lists are never lost: a file another program holds open, a crossed save, a full disk, a damaged file."""
import builtins
import glob
import importlib
import json
import os
import sys
import tempfile
import threading
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(os.path.dirname(HERE), "app"), os.path.dirname(HERE), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
from _setup import studio  # noqa: E402
import composer as C  # noqa: E402
import critic as CR  # noqa: E402
import my_sounds as MS  # noqa: E402

REAL = builtins.open


class busy:
    """Another program has the file open: reading is refused, `times` times (or always)."""
    def __init__(self, path, times=10 ** 9):
        self.path, self.left = os.path.normcase(os.path.abspath(path)), times

    def __enter__(self):
        def opened(f, mode="r", *a, **k):
            if isinstance(f, (str, os.PathLike)) and os.path.normcase(os.path.abspath(f)) == self.path and self.left > 0:
                self.left -= 1
                raise PermissionError(13, "Permission denied", str(f))
            return REAL(f, mode, *a, **k)
        self.m = [mock.patch.object(builtins, "open", opened), mock.patch("time.sleep")]
        [m.start() for m in self.m]

    def __exit__(self, *a):
        [m.stop() for m in self.m]


def disk_full(*a, **k):
    raise OSError(28, "No space left on device")


def put(path, d):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with REAL(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh)


def got(path):
    with REAL(path, encoding="utf-8") as fh:
        return json.load(fh)


def together(jobs):
    bad = []

    def run(f):
        try:
            f()
        except Exception as e:
            bad.append(repr(e))
    ts = [threading.Thread(target=run, args=(f,)) for f in jobs]
    [t.start() for t in ts], [t.join() for t in ts]
    return bad


class Lists(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name

    def at(self, thing, name, file):
        """thing.name points at a file of this test."""
        p = os.path.join(self.d, file)
        m = mock.patch.object(thing, name, p)
        m.start(), self.addCleanup(m.stop)
        return p

    # ---- the user's own sounds
    def sounds(self, n=3):
        p = os.path.join(self.d, MS.MINE, MS.FILE)
        put(p, {"version": 1, "sounds": {f"my_{i}": {"name": f"sound {i}", "type": "variant", "base": "piano", "recipe": {}} for i in range(n)}})
        return p

    def test_sounds_a_busy_list_is_never_replaced(self):
        for do in (lambda: MS.save_variant(self.d, "piano", "new", {}), lambda: MS.save_drum(self.d, "kick", "trap", "new", {}),
                   lambda: MS.rename(self.d, "my_1", "other"), lambda: MS.remove(self.d, "my_1")):
            p = self.sounds()
            before = got(p)
            with busy(p):
                r = do()
            self.assertFalse(r["ok"])
            self.assertIn("try again", r.get("why", ""))
            self.assertEqual(got(p), before)

    def test_sounds_a_short_wait_is_enough(self):
        p = self.sounds()
        with busy(p, 3):
            self.assertTrue(MS.save_variant(self.d, "piano", "new", {})["ok"])
        self.assertEqual(len(got(p)["sounds"]), 4)

    def test_sounds_saved_together_all_stay(self):
        p = self.sounds()
        ids = []
        self.assertEqual(together([lambda i=i: ids.append(MS.save_variant(self.d, "piano", f"n{i % 4}", {})["id"]) for i in range(16)]), [])
        self.assertEqual(len(set(ids)), 16)
        names = [s["name"] for s in got(p)["sounds"].values()]
        self.assertEqual((len(names), len(set(names))), (19, 19))

    def test_sounds_a_full_disk_leaves_everything_as_it_was(self):
        p = self.sounds()
        folder = os.path.join(self.d, MS.MINE, "my_1")
        os.makedirs(folder)
        before = got(p)
        with mock.patch("json.dump", disk_full):
            r = MS.remove(self.d, "my_1")
        self.assertFalse(r["ok"])
        self.assertEqual(got(p), before)
        self.assertTrue(os.path.isdir(folder))                              # still in the list: its files are where they were
        self.assertEqual(glob.glob(p + "*.tmp"), [])

    def test_sounds_a_damaged_list_is_kept_aside(self):
        p = self.sounds()
        with REAL(p, "w") as fh:
            fh.write('{"version": 1, "sounds": {"my_0": {"na')
        self.assertEqual(MS.load(self.d)["sounds"], {})                     # to show: empty, and the file stays
        self.assertTrue(os.path.exists(p))
        self.assertTrue(MS.save_variant(self.d, "piano", "new", {})["ok"])
        self.assertEqual(len(got(p)["sounds"]), 1)
        with REAL(glob.glob(p + ".damaged-*")[0]) as fh:
            self.assertIn("my_0", fh.read())

    def test_sounds_an_import_that_cannot_be_listed_leaves_nothing_behind(self):
        import numpy as np
        p = self.sounds()
        f = os.path.join(self.d, "mine.wav")
        with REAL(f, "wb") as fh:
            fh.write(b"x")
        tone = np.sin(np.arange(44100) * 2 * np.pi * 220 / 44100)[:, None].astype("float32") * .5
        before, listed = got(p), sorted(os.listdir(os.path.dirname(p)))
        with busy(p):
            r = MS.import_files(self.d, [f], "tone", measure=lambda x: 57.0, decode=lambda p_: tone)
        self.assertFalse(r["ok"])
        self.assertIn("try again", r["why"])
        self.assertEqual((got(p), sorted(os.listdir(os.path.dirname(p)))), (before, listed))
        r = MS.import_files(self.d, [f], "tone", measure=lambda x: 57.0, decode=lambda p_: tone)
        self.assertTrue(r["ok"], r)
        self.assertEqual(got(p)["sounds"][r["id"]]["files"], 1)
        self.assertTrue(os.path.exists(f))

    # ---- the app
    def app(self):
        return importlib.import_module("studio_app")

    def test_settings_a_busy_file_at_the_start_loses_nothing(self):
        A = self.app()
        p = self.at(A, "SETTINGS_FILE", "s.json")
        put(p, {"nickname": "Someone", "theme": "daylight", "beats_dir": "X:/beats"})
        with busy(p):
            s = A.load_settings()
        self.assertEqual(s["nickname"], "")
        s["accent"] = "red"
        A.save_settings(s)
        self.assertEqual({k: got(p)[k] for k in ("nickname", "theme", "beats_dir", "accent")},
                         {"nickname": "Someone", "theme": "daylight", "beats_dir": "X:/beats", "accent": "red"})
        self.assertEqual(s["nickname"], "Someone")
        s["nickname"] = ""                                                  # only once: from now on an emptied field stays empty
        A.save_settings(s)
        self.assertEqual(got(p)["nickname"], "")

    def test_settings_a_damaged_file_is_kept_aside(self):
        A = self.app()
        p = self.at(A, "SETTINGS_FILE", "s.json")
        with REAL(p, "w") as fh:
            fh.write('{"nickname": "Some')
        self.assertEqual(A.load_settings(), A.DEFAULTS)
        A.save_settings(dict(A.DEFAULTS))
        self.assertEqual(len(glob.glob(p + ".damaged-*")), 1)

    def test_albums_and_history_a_busy_file_is_never_replaced(self):
        A = self.app()
        al, h = self.at(A, "ALBUMS_FILE", "a.json"), self.at(A, "HISTORY_FILE", "h.json")
        put(al, {"One.mp3": "First"}), put(h, [{"request": "one"}])
        with busy(al):
            self.assertEqual(A.load_albums(), {})
            with mock.patch.object(A, "retag", lambda n, a: True), self.assertRaises(OSError):
                A.set_album(["Two.mp3"], "Second")
        with busy(h):
            A._history_add("two", None)
        self.assertEqual((got(al), len(got(h))), ({"One.mp3": "First"}, 1))
        A._history_add("two", None)
        self.assertEqual(len(got(h)), 2)

    # ---- the critic's and the composer's memory
    def test_ratings_a_busy_file_is_never_replaced(self):
        p = self.at(CR, "TASTE_FILE", "taste.json")
        put(p, {"tracks": {"One.mp3": {"liked": True}}})
        with mock.patch.object(CR, "embed_audio", lambda *a: [0.1, 0.2]), mock.patch.object(CR, "aspect_scores", lambda e: {}):
            with busy(p):
                self.assertIn("not saved", CR.rate("Two.mp3", False))
            self.assertEqual(list(got(p)["tracks"]), ["One.mp3"])
            self.assertIn("saved: DISLIKED", CR.rate("Two.mp3", False))
        self.assertEqual(list(got(p)["tracks"]), ["One.mp3", "Two.mp3"])

    def test_the_songs_behind_the_remixes(self):
        p = self.at(CR, "SOURCES_FILE", "src.json")
        put(p, {"Old.mp3": {"emb": [1]}, "Other.mp3": {"emb": [2]}})
        with busy(p):
            CR.rename_source("Old.mp3", "New.mp3")
            with mock.patch.object(CR, "embed_audio", lambda *a: [0.1]):
                CR.remember_source("Third.mp3", "x.mp3")
        self.assertEqual(sorted(got(p)), ["Old.mp3", "Other.mp3"])
        CR.rename_source("Old.mp3", "New.mp3")
        self.assertEqual(sorted(got(p)), ["New.mp3", "Other.mp3"])
        r = self.at(CR, "RELEASES_FILE", "rel.json")
        put(r, {"Song": {"aspects": {}, "t": 1}})
        with busy(r):
            CR.remember_release("Song 2", {"clean": .5})
        self.assertEqual(list(got(r)), ["Song"])

    def test_the_last_beats_stay_remembered(self):
        p = self.at(C, "HISTORY_FILE", "beat_history.json")
        put(p, [{"genre": "trap"}] * 5)
        S = C.compose("trap", seed=5, duration=60, available=None, prefs={}, recent=[])
        with busy(p):
            C.remember(S)
        self.assertEqual(len(got(p)), 5)
        C.remember(S)
        self.assertEqual(len(got(p)), 6)

    # ---- songs learned on this PC
    def test_learned_songs_a_busy_library_is_never_replaced(self):
        S = studio()
        p, q = self.at(S, "GENRE_LIB_FILE", "genre_library.json"), self.at(S, "STYLE_LIB_FILE", "style_library.json")
        put(p, {"trap": {"refs": [{"q": "A - B"}]}}), put(q, {"drill": {"refs": [{"q": "C - D"}], "failed": {}}})
        with busy(q), self.assertRaises(OSError):
            S._style_lib_save("drill", "E - F", {"q": "E - F"})
        self.assertEqual(got(q)["drill"]["refs"], [{"q": "C - D"}])
        g = "zz test"
        S._CALIB.setdefault("errors", [])
        with mock.patch.dict(S.GENRE_SEEDS, {g: ["G - H"]}), mock.patch.object(S, "_download_yt_audio", lambda *a, **k: ("x.mp3", "G - H long title")), \
                mock.patch.object(S, "_measure_ref", lambda path, q_, title: {"q": q_, "title": title}), mock.patch.object(S, "_flag_outliers", lambda *a: []):
            with busy(p):
                S._calibrate_genre(g)
            self.assertEqual(list(got(p)), ["trap"])
            with mock.patch("json.dump", disk_full):
                S._calibrate_genre(g)
            self.assertEqual(list(got(p)), ["trap"])
            S._calibrate_genre(g)
        self.assertEqual(sorted(got(p)), ["trap", g])


if __name__ == "__main__":
    unittest.main()