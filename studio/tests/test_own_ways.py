"""24 Dec, variety 29: one real record's balance per beat, each genre's own volumes, drums that rest, melodies written the genre's way."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aims  # noqa: E402
import composer as C  # noqa: E402
import genre_dna as GD  # noqa: E402
import instruments as I  # noqa: E402
import melodist as ML  # noqa: E402
import session_player as SP  # noqa: E402

AV = sorted(set(I.SPECS) | set(I.SYNTHS))
G = list(C.GENRES)


def beat(g, i, **k):
    k = {"prefs": {}, "recent": [], **k}
    return C.compose(g, None, None, i, "", None, 200.0, AV, **k)


class Aim(unittest.TestCase):
    def test_one_real_song_not_the_average(self):
        for g in G:
            a = [aims.pick(g, i) for i in range(30)]
            self.assertGreaterEqual(len({x["song"] for x in a}), 5, g)
            self.assertGreater(np.std([x["bass"] for x in a]), 0.02, g)
            self.assertTrue(all(x["width"] >= 0.17 and len(x["curve"]) == 19 for x in a), g)

    def test_not_the_same_song_again(self):
        for i in range(20):
            a = aims.pick("trap", i)
            self.assertNotEqual(aims.pick("trap", i, [{"song": a["song"]}])["song"], a["song"])

    def test_unknown_genre_keeps_the_old_way(self):
        self.assertIsNone(aims.pick("polka", 1))

    def test_kept_in_the_replay(self):
        S = beat("trap", 5)
        a = dict(S.replay["aim"], bass=0.61)                                  # a library that grew can't change a finished beat
        T = C.compose(**dict(S.replay, aim=a))
        self.assertEqual(T.own_aim["bass"], 0.61)
        self.assertEqual(T.notes, S.notes)

    def test_gentle_and_the_singers_place_stays_free(self):
        x = np.random.default_rng(1).normal(0, .1, (44100 * 12, 2)).astype(np.float32)
        m = aims.moves(x, aims.pick("lo-fi", 3)["curve"], 44100)
        self.assertIn("melody", m)
        for k, g in m.items():
            self.assertTrue(all(-3.6 <= v <= 3.1 for v in g))
            self.assertTrue(all(v <= 0.8 for f, v in zip(aims.BANDS, g) if 630 <= f <= 2500))
        self.assertLessEqual(max(m.get("drums", [0])), 1.5)

    def test_tone_filter(self):
        t = np.arange(44100 * 2) / 44100
        x = np.stack([np.sin(2 * np.pi * 1000 * t)] * 2, 1).astype(np.float32) * .1
        g = [0.0] * 19
        np.testing.assert_allclose(aims.shape(x, g, 44100)[5000:-5000], x[5000:-5000], atol=2e-3)

    def test_a_beat_like_a_song_has_its_own_aim(self):
        S = beat("trap", 5, follow={"like": {"aim": {"bass": .6, "width": .2, "punch_db": 9}}})
        self.assertIsNone(getattr(S, "own_aim", None))


class Levels(unittest.TestCase):
    def test_genres_differ(self):
        L = {g: SP.producer29(g, seed=4)["levels"] for g in G}
        self.assertGreater(L["rage"]["pad"], L["drill"]["pad"])
        self.assertGreater(L["phonk"]["counter"], L["trap"]["counter"])
        self.assertGreater(L["plugg"]["arp"], L["trap"]["arp"])

    def test_beats_differ_a_little(self):
        v = [SP.producer29("trap", seed=i)["levels"]["pad"] for i in range(30)]
        self.assertTrue(0.3 < np.std(v) < 1.5)


class Rests(unittest.TestCase):
    def test_no_endless_hats(self):
        for g in G:
            for i in (3, 14, 25, 36):
                S = beat(g, i)
                on = {int(t / S.bar_s + .03) for t, p, _ in S.drums if p in ("hat", "ohat")}
                run = m = 0
                for b in range(S.n_bars):
                    run = run + 1 if b in on else 0
                    m = max(m, run)
                self.assertLess(m * S.bar_s, 75, (g, i))

    def test_a_hook_starts_whole_and_hooks_are_the_same(self):
        for g in ("trap", "boom bap", "g-funk", "phonk"):
            for i in (2, 9, 16):
                S = beat(g, i)
                self.assertFalse(set((S.design.get("rests") or {}).get("kick") or ()) & {b for n, b, _ in S.sections if n.startswith("hook")})
                hs = [(b, n) for k, b, n in S.sections if k.startswith("hook")]
                if len(hs) > 1:
                    f = lambda h, n: [(round(t - h * S.bar_s, 2), p) for t, p, _ in S.drums if h * S.bar_s - .03 <= t < (h + n) * S.bar_s - .03]
                    n = min(x[1] for x in hs)
                    self.assertEqual(len(f(hs[0][0], n)), len(f(hs[1][0], n)), (g, i))

    def test_the_snare_stays(self):
        for g in ("trap", "boom bap"):
            S = beat(g, 7)
            sn = {int(t / S.bar_s + .03) for t, p, _ in S.drums if p in ("snare", "clap", "rim")}
            self.assertTrue(set(S.design["rests"]["hats"]) <= sn | {b + 1 for b in sn} | {b - 1 for b in sn})

    def test_his_choice_wins(self):
        S = beat("trap", 7, prefs={"feel": {"drums": "strict"}})
        self.assertFalse((S.design.get("rests") or {}).get("hats"))


class Melodies(unittest.TestCase):
    def many(self, g, own):
        return [ML.write(g, i * 7 + 3, GD.dna(g)["motif_notes"]["hook"], 16, True, (), own=own) for i in range(40)]

    def test_a_genre_writes_its_own_way(self):
        size = lambda ts: np.mean([max(n[2] for p in t["parts"] for n in p) - min(n[2] for p in t["parts"] for n in p) for t in ts])
        same = lambda ts: np.mean([p == t["parts"][0] for t in ts for p in t["parts"][1:]])
        ring = lambda ts: np.mean([n[1] for t in ts for p in t["parts"] for n in p])
        W = {g: self.many(g, True) for g in G}
        self.assertLess(size(W["rage"]) + 2, size(W["pop"]))
        self.assertGreater(same(W["drill"]), same(W["r&b"]) + .3)
        self.assertGreater(ring(W["g-funk"]), 2 * ring(W["phonk"]))

    def test_playable(self):
        for g in G:
            for t in self.many(g, True):
                self.assertEqual(len(t["parts"]), 4)
                for p in t["parts"]:
                    self.assertTrue(p and all(0 <= o < 16 and d >= 1 for o, d, _ in p))
                    self.assertEqual([n[0] for n in p], sorted({n[0] for n in p}))
                self.assertIn("Melodist", ML.say(t))


class WavePicture(unittest.TestCase):
    def test_the_same_hook_is_drawn_the_same(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "studio_app.py"), encoding="utf-8").read()
        ns = {}
        i = src.index("def wave_shape")
        exec(src[i:src.index("def peaks(")], ns)
        sr, rng = 2000, np.random.default_rng(2)
        beat_ = np.concatenate([np.exp(-np.arange(int(sr * .79)) / 200) * rng.normal(0, 1, int(sr * .79)) for _ in range(32)])
        x = np.concatenate([beat_ * .3, beat_, beat_[:sr * 7] * .3, beat_, beat_ * .2])
        v = ns["wave_shape"](x, sr, 480)
        at = lambda t0: np.interp((t0 + np.linspace(1, 24, 50)) / (len(x) / sr) * 480 - .5, np.arange(480), v)
        a = len(beat_) / sr
        self.assertLess(np.abs(at(a) - at(2 * a + 7)).max(), 0.06)
        self.assertGreater(at(a).mean(), 1.8 * at(0).mean())                  # and a quiet part still looks quiet


if __name__ == "__main__":
    unittest.main()
