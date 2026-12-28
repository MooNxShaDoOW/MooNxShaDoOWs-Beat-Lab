"""24 Dec: real songs for the styles (style_refs.py): the list is sane, the ears read a known rhythm, only numbers are kept."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import style_refs as R  # noqa: E402
import styles as S  # noqa: E402


def drums(bpm, kick, snare, hats, secs=60, off=.37):
    r, sr = np.random.default_rng(3), R.SR
    x = np.zeros(int(secs * sr))
    t = np.arange(int(.12 * sr)) / sr
    K = np.sin(2 * np.pi * 60 * t) * np.exp(-t / .05)
    N = r.standard_normal(len(t))
    H = np.diff(np.diff(N, prepend=0), prepend=0) * np.exp(-t / .01) * .12
    W = np.convolve(N, np.ones(6) / 6, "same")
    W = (W - np.convolve(W, np.ones(200) / 200, "same")) * np.exp(-t / .03) * .8        # (a snare has no rumble under 150 Hz)
    two = 480 / bpm
    for b in range(int((secs - 1) / two)):
        for at, y, m in [(k, K, 32) for k in kick] + [(k, W, 32) for k in snare] + [(k, H, 96) for k in hats]:
            i = int((off + (b + at / m) * two) * sr)
            x[i:i + len(y)] += y[: len(x) - i]
    return x


class Ears(unittest.TestCase):
    def test_a_known_rhythm_is_read_back(self):
        k, s, h = (0, 7, 16, 22, 26), (4, 12, 20, 28), tuple(range(0, 96, 6))
        got = R.rhythm(drums(88, k, s, h), 80, 98, s)
        self.assertAlmostEqual(got["bpm"], 88, delta=.1)
        self.assertEqual({i for i, v in enumerate(got["kick"]) if v > .45}, set(k))
        self.assertEqual({i for i, v in enumerate(got["snare"]) if v > .45}, set(s))

    def test_the_middle_of_three_songs(self):
        a = {"rhythm": {"kick": [1.0] + [0] * 31, "snare": [0] * 4 + [1.0] + [0] * 27, "hats": [0.0] * 96}}
        b = {"rhythm": {"kick": [0] * 16 + [1.0] + [0] * 15, "snare": [0] * 20 + [1.0] + [0] * 11, "hats": [0.0] * 96}}   # the same bars, read from the other half
        self.assertEqual(R.middle([a, b, a], "kick")[0], 1.0)
        self.assertIsNone(R.middle([a, b], "kick"))


class Songs(unittest.TestCase):
    def test_the_list(self):
        for st, songs in R.SONGS.items():
            self.assertIn(st, S.STYLES)
            self.assertGreaterEqual(len(songs), 3, st)
            self.assertEqual(len(songs), len(set(songs)))
            lo, hi = R.felt_range(st)
            self.assertTrue(50 < lo < hi < 150, (st, lo, hi))
            self.assertTrue(all(0 <= x < 32 for x in R.backbeat(st)))

    def test_no_song_twice_and_no_long_lists(self):
        import re
        seen = {}
        for st, songs in {**R.GENRES, **R.SONGS}.items():
            self.assertLessEqual(len(songs), 9, st)
            for q in songs:
                k = re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)", "", q).lower())
                self.assertNotIn(k, seen, (q, st, seen.get(k)))
                seen[k] = st

    def test_what_is_left(self):
        st = "uk drill"
        q = R.SONGS[st]
        lib = {st: {"refs": [{"q": q[0], "rhythm": {"v": 2, "bands": {"kick": [0]}}}], "failed": {q[1]: {"n": 2}, q[2]: {"n": 1}}}}
        left = [x for s, x in R.todo(lib) if s == st]
        self.assertNotIn(q[0], left)
        self.assertNotIn(q[1], left)
        self.assertIn(q[2], left)

    def test_the_biggest_gaps_come_first(self):
        song = lambda q: {"q": q, "title": q, "bpm": 95.0, "rhythm": {"v": 2, "bpm": 95.0, "sure": 30, "again": .9, "next": [], "bands": {"kick": [0], "low": [0]}}}
        lib = {"trap soul": {"refs": [song(q) for q in R.SONGS["trap soul"][:2]]}, "uk drill": {"refs": [song(q) for q in R.SONGS["uk drill"][:4]]},
               "g-funk": {"refs": [song(q) for q in R.GENRES["g-funk"][:6]]}}
        self.assertEqual([R.gap(lib, x) for x in ("house", "trap soul", "trap", "uk drill", "g-funk")], [0, 1, 2, 3, 3])
        left = R.todo(lib)
        g = [R.gap(lib, s) for s, _q in left]
        self.assertEqual(g, sorted(g))
        self.assertEqual([q for s, q in left if s == "house"], R.SONGS["house"])          # nothing lost, in the list's own order


class MainGenres(unittest.TestCase):
    """25 Dec: the eleven main genres learn their drums from real songs too, not only the styles."""
    def test_every_genre_has_songs(self):
        import composer as C
        import style_refs as R
        self.assertEqual(set(R.GENRES), set(C.GENRES))
        for g, songs in R.GENRES.items():
            self.assertGreaterEqual(len(songs), 8, g)
            self.assertEqual(len(songs), len(set(songs)))
            self.assertTrue(R.felt_range(g)[0] < R.felt_range(g)[1] and R.backbeat(g))

    def test_an_808_is_a_kick_where_it_is_one(self):
        import numpy as np
        import style_refs as R
        n = 60 * R.SR
        t = np.arange(int(.2 * R.SR)) / R.SR
        x, low, beat = np.zeros(n + R.SR, np.float32), np.zeros(n + R.SR, np.float32), 60 / 72
        clap, sub = np.random.default_rng(1).normal(size=len(t)) * np.exp(-t * 40), np.sin(2 * np.pi * 50 * t) * np.exp(-t * 9)
        for bar in range(int(60 / (4 * beat))):
            for s in (4, 12):
                k = int((bar * 4 + s / 4) * beat * R.SR)
                x[k:k + len(t)] += clap.astype(np.float32)
            for s in (0, 3, 10):                                              # the kicks are only in the bass track
                k = int((bar * 4 + s / 4) * beat * R.SR)
                low[k:k + len(t)] += sub.astype(np.float32)
        r = R.rhythm(x[:n], 60, 84, R.backbeat("trap"), low=low[:n], eight=True)
        hit = [i for i, v in enumerate(r["kick"]) if v > .5]
        self.assertEqual(hit, [0, 3, 10, 16, 19, 26])


class WestCoast(unittest.TestCase):
    """25 Dec, MooNxShaDoOW on a g-funk whose lead was a pluck: "i dont feel Dree or ice cube"."""
    def test_g_funk_is_led_by_its_whine(self):
        import collections
        import composer as C
        import instruments as I
        import tuning as T
        if T.latest() < 40:
            self.skipTest("version 40")
        av, rec, seen, high, whine = set(I.SPECS) | set(I.SYNTHS), [], collections.Counter(), [], 0
        for s in range(30):                                                    # (the snare the clap lies on is a fat one)
            S = C.compose("g-funk", None, None, s * 31 + 2, "", None, 180.0, av, prefs={}, recent=rec[:6])
            rec.insert(0, {"inst": dict(S.inst), "genre": "g-funk"})
            seen[S.inst["lead"]] += 1
            whine += bool({"gfunk_whistle", "talkbox", "synth_lead", "square_lead"} & {S.inst["lead"], S.inst.get("counter")})
            self.assertIn(S.design["drumkit"]["snare"]["name"], ("fat", "crack", "tight", "dry"))
            self.assertNotIn(S.inst.get("arp"), ("gfunk_whistle", "talkbox"))
            if S.inst["lead"] == "gfunk_whistle" and S.notes["lead"]:
                high.append(sum(n[1] for n in S.notes["lead"]) / len(S.notes["lead"]))
        self.assertEqual(whine, 30, seen)                                      # one of them is in every beat (version 48: keys or a guitar may lead while it answers)
        self.assertGreaterEqual(seen["gfunk_whistle"] + seen["talkbox"] + seen["synth_lead"] + seen["square_lead"], 20, seen)
        self.assertGreaterEqual(seen["gfunk_whistle"], 8, seen)
        self.assertGreaterEqual(min(high), 73)
        named = C.compose("g-funk", None, None, 5, "", None, 180.0, av, prefs={"inst": {"lead": {"piano": 100}}}, recent=[])
        self.assertIsNotNone(named.inst["lead"])


class ByItself(unittest.TestCase):
    """24 Dec: the song proves its own tempo, also when the style expects another one (Take On Me: 126 instead of 169)."""
    def test_outside_the_expected_range(self):
        import numpy as np
        import style_refs as R
        r, bpm, n = np.random.default_rng(3), 112.0, 60 * R.SR
        x, beat = np.zeros(n + R.SR, np.float32), 60 / 112.0
        hit = lambda lo, ms, a: a * np.convolve(r.normal(size=int(ms * 44.1)) * np.exp(-np.arange(int(ms * 44.1)) / (ms * 9)), np.ones(lo) / lo, "same")
        for b in range(int(60 / beat)):
            for off, a in ((0, 1.0 if b % 4 in (0, 2) else .8), (.5, .3), (.75, .25 if b % 8 == 3 else 0)):
                if a:
                    k = int((b + off) * beat * R.SR)
                    h = hit(90 if b % 2 == 0 and off == 0 else 2, 60, a)
                    x[k:k + len(h)] += h
        for lo, hi in ((100, 125), (75, 92), (135, 160)):
            self.assertAlmostEqual(R.fold(x[:n], lo, hi)["bpm"], bpm, delta=.5)


class Tempo(unittest.TestCase):
    def test_a_misread_tempo_is_left_out(self):
        import style_refs as R
        for a, b, sure, ok in ((126.35, 83.4, 10.6, False), (106.88, 86.1, 19.5, False), (130.49, 117.5, 16.9, False), (110.25, 73.8, 15.6, False),   # Take On Me, Blinding Lights ...
                               (112.8, 112.3, 12, True), (72.0, 143.6, 12, True), (72.5, 95.7, 18.1, True), (66.0, 184.6, 28, True)):   # agree; half time; the known habit; found clearly
            self.assertEqual(R.same_tempo({"bpm": b, "rhythm": {"bpm": a, "sure": sure}}), ok, a)

class ShippedSongs(unittest.TestCase):
    """The measured songs come with the studio, and what it learns itself is kept beside them."""

    def test_known_without_a_library_of_its_own(self):
        lib = R.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "no_such_file.json"))
        self.assertGreaterEqual(sum(len(v["refs"]) for v in lib.values()), 280)
        few = [st for st in R.SONGS if st != "dark plugg" and len(R.songs(lib, st)) < 3]
        self.assertEqual(few, [])

    def test_its_own_songs_come_first(self):
        import json
        import tempfile
        st = next(iter(R.SONGS))
        q = R._read(R.SHIPPED)[st]["refs"][0]["q"]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "own.json")
            with open(p, "w", encoding="utf-8") as fh:
                json.dump({st: {"refs": [{"q": q, "mark": 1}, {"q": "Someone - New Song"}]}}, fh)
            got = [r for r in R.load(p)[st]["refs"] if r["q"] in (q, "Someone - New Song")]
        self.assertEqual([r.get("mark") for r in got], [1, None])

    def test_two_real_speeds(self):
        lib = R.load("")
        self.assertTrue(any(a < 60 < b for a, b in R.speeds(lib, "trap soul", R.songs(lib, "trap soul"))))

    def test_a_kick_is_no_snare(self):
        lib = R.load("")
        heard = {st: R.snare_heard(R.middle(R.songs(lib, st), "snare"), st) for st in ("trap", "boom bap", "jersey club", "jersey drill")}
        self.assertEqual(heard, {"trap": True, "boom bap": True, "jersey club": True, "jersey drill": False})


class LaterSongs(unittest.TestCase):
    def test_a_later_song_does_not_change_an_older_beat(self):
        import aims
        import style_refs as R
        import tuning
        lib = {"x": {"refs": [{"q": "a"}, {"q": "b", "since": 43}]}}
        self.assertEqual([r["q"] for r in R.as_known(lib, 42)["x"]["refs"]], ["a"])
        self.assertEqual(len(R.as_known(lib, 43)["x"]["refs"]), 2)
        with tuning.as_of(42):
            self.assertLess(len(aims.style_refs("dark plugg")), 5)            # (so it aims at the records of its genre, as it did)
        self.assertGreaterEqual(len(aims.style_refs("dark plugg")), 5)


if __name__ == "__main__":
    unittest.main()
