"""backbeat.py: the hit on 2 and 4 cracks, falls away and is played by a hand (version 53)."""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import backbeat as B
import composer as C
import instruments as I

AV, SR = set(I.SPECS) | set(I.SYNTHS), 44100


def beat(g, seed, v=53, **k):
    return C.compose(g, None, None, seed, "", None, 210.0, AV, prefs=k, recent=[], variety=v, form_hist={"all1": [], "g3": [], "seen": []})


def flat(ms=110):
    r, n = np.random.default_rng(3), int(.3 * SR)
    t = np.arange(n) / SR
    return (r.standard_normal(n) * np.where(t < ms / 1000, 1, np.exp(-(t - ms / 1000) / .03)) * .3).astype(np.float32)


class Shape(unittest.TestCase):
    def test_a_flat_burst_becomes_a_stroke(self):
        for g in B.WAYS:
            x = flat()
            y = B.shape(x, g, "", 5)
            e = lambda z, a, b: 10 * np.log10(np.mean(z[int(a * SR): int(b * SR)] ** 2) + 1e-12)
            drop = lambda z: e(z, 0, .012) - e(z, .03, .08)
            self.assertGreater(drop(y), drop(x) + 3, g)
            self.assertLessEqual(float(np.abs(y).max()), float(np.abs(x).max()) * 1.05, g)
            self.assertGreater(e(y, 0, .008), e(x, 0, .008) - 1.5, g)         # (the crack itself stays)

    def test_nothing_to_do_for_silence_and_short_ticks(self):
        for x in (np.zeros(5000, np.float32), np.ones(300, np.float32)):
            np.testing.assert_array_equal(B.shape(x, "trap"), x)


class Hand(unittest.TestCase):
    def test_no_two_bars_alike_and_never_louder(self):
        for g in ("boom bap", "g-funk", "r&b", "trap"):
            a, b = beat(g, 7, 52), beat(g, 7)
            s = lambda S: [x[2] for x in S.drums if x[1] == "snare" and x[2] > .7]
            self.assertGreater(len({round(q, 3) for q in s(b)}), 12, g)
            self.assertGreater(np.std(20 * np.log10(s(b))), np.std(20 * np.log10(s(a))), g)
            self.assertGreater(min(s(b)), .7, g)
            self.assertLessEqual(max(s(b)), 1.0, g)

    def test_hooks_get_the_same_hand(self):
        S = beat("boom bap", 7)
        h = [(b * S.bar_s, n * S.bar_s) for k, b, n in S.sections if k.startswith("hook")]
        v = [[round(x[2], 2) for x in S.drums if x[1] == "snare" and x[2] > .7 and a - .05 <= x[0] < a + n - S.bar_s] for a, n in h]
        k = min(len(q) for q in v)
        self.assertGreater(k, 4)
        self.assertTrue(all(np.allclose(v[0][:k], q[:k], atol=.03) for q in v))


class Seat(unittest.TestCase):
    def test_a_hit_that_stands_too_far_out_comes_down_and_nothing_else_does(self):
        n = 20 * SR
        t = np.arange(n) / SR
        rest = np.repeat((.1 * np.sin(2 * np.pi * 220 * t))[:, None], 2, 1).astype(np.float32)
        hits = [i + .5 for i in range(1, 19)]
        def go(much, kick=False, **k):
            d = np.zeros((n, 2), np.float32)
            for h in hits:
                i = int(h * SR)
                d[i:i + 3000] += much * (np.sin(np.arange(3000) / 6) * np.exp(-np.arange(3000) / 900))[:, None]
            S = type("S", (), dict(drums=[(h, "snare", .95) for h in hits] + [(h, "kick", .9) for h in hits if kick], genre="boom bap", design={}, feel={}))()
            return B.seat(S, d, rest, **k)
        g = go(.8)
        self.assertLess(g.min(), .75)
        self.assertGreaterEqual(g.min(), 10 ** (-5.01 / 20))
        self.assertEqual(float(g[int(3.0 * SR)][0]), 1.0)                      # between the hits
        self.assertIsNone(go(.1))
        self.assertGreater(go(.8, by_hand=2.5).min(), g.min())
        self.assertIsNone(go(.8, kick=True))


class AfterTheMix(unittest.TestCase):
    """Compressors that lift the hit are answered in the finished mix; the parts beside it stay as they are."""
    def go(self, lift, kick=False, genre="boom bap", variety=55):
        n = 20 * SR
        rest = np.repeat((.1 * np.sin(2 * np.pi * 220 * np.arange(n) / SR))[:, None], 2, 1).astype(np.float32)
        hits, d = [i + .5 for i in range(1, 19)], np.zeros((n, 2), np.float32)
        for h in hits:
            i = int(h * SR)
            d[i:i + 3000] += lift * (np.sin(np.arange(3000) / 6) * np.exp(-np.arange(3000) / 900))[:, None]
        S = type("S", (), dict(drums=[(h, "snare", .95) for h in hits] + [(h, "kick", .9) for h in hits if kick], genre=genre, design={}, feel={}, replay={"variety": variety}))()
        box = {"drums": d, "bass": rest * .5, "melody": rest * .5}
        def write(y, sr):
            box["new"] = y
            return "new"
        got = B.after_mix(S, ["drums", "bass", "melody"], lambda f: box.update(mix=sum(box[q] for q in f)) or "mix", lambda q: (box[q], SR), write)
        m = (d + rest if "mix" not in box else box["mix"]).mean(1)[:n // 176 * 176].reshape(-1, 176)
        e = (m ** 2).mean(1)
        self.stood = float(10 * np.log10(np.median([e[int(h * SR / 176) - 2:int(h * SR / 176) + 12].max() for h in hits]) / e[e > 1e-3 * e.mean()].mean()))
        return got

    def test_a_lifted_hit_goes_back(self):
        before, after, db = self.go(.35)
        self.assertGreater(before, B.STANDS["boom bap"] + .4)
        self.assertLessEqual(after, B.STANDS["boom bap"] + .5)
        self.assertTrue(-6 <= db < -.4)

    def test_what_sits_and_what_the_foot_plays_with_stays(self):
        self.assertIsNone(self.go(.08))
        self.assertIsNone(self.go(.35, kick=True))


class Box(unittest.TestCase):
    """Version 56: the kick's middle no longer knocks like a hand on a box."""
    def kick(self, knock):
        i = np.arange(SR // 3) / SR
        return ((np.sin(2 * np.pi * 55 * i) * np.exp(-i / .12) + knock * np.sin(2 * np.pi * 380 * i) * np.exp(-i / .03)) * np.minimum(1, i / .002) * .6).astype(np.float32)

    def test_the_knock_goes_the_thump_stays(self):
        x = self.kick(.8)
        y = B.unbox(x, "g-funk", 4)
        self.assertLess(B.box(y), B.box(x) - 4)
        low = lambda z: np.sqrt(np.mean(np.convolve(z, np.ones(400) / 400, "same") ** 2))
        self.assertLess(abs(20 * np.log10(low(y) / low(x))), .8)

    def test_a_round_kick_is_left_alone_and_beats_differ(self):
        x = self.kick(.03)
        self.assertTrue(np.array_equal(B.unbox(x, "trap", 4), x))
        self.assertGreater(len({round(B.box(B.unbox(self.kick(.6), "trap", s)), 1) for s in range(1, 9)}), 4)


class EveryKick(unittest.TestCase):
    """Whatever kick the studio makes for a beat, it leaves without the box."""
    def test_made_kicks_of_all_genres(self):
        import maker_drums as MD
        import tuning as T
        t = np.arange(int(.3 * SR)) / SR
        real, over, n = (.9 * np.sin(2 * np.pi * 55 * t) * np.exp(-t / .09)).astype(np.float32), [], 0
        for g in ("trap", "drill", "g-funk", "hip hop", "boom bap", "r&b", "pop", "lo-fi", "phonk", "rage", "plugg"):
            for seed in range(1, 9):
                with T.as_of(56):
                    x = MD.kick(MD.design(g, seed)["kick"], real)
                b, n = B.box(B.unbox(x, g, seed, most=B.BOX_57)), n + 1
                if b > -4:
                    over.append((g, seed, round(B.box(x), 1), round(b, 1)))
        self.assertLessEqual(len(over), n // 20, over)


class Together(unittest.TestCase):
    """Version 57: hit and thump are one stroke, as on records; not "tock", then "boom"."""
    def kick(self, wait):
        t, n = np.arange(int(.5 * SR)) / SR, int(wait * SR)
        body = .5 * np.sin(2 * np.pi * 320 * t) * np.exp(-t / .02)
        low = np.concatenate([np.zeros(n), np.sin(2 * np.pi * 50 * t) * np.minimum(1, t / .004) * np.exp(-t / .12)])[:len(t)]
        return (body + .8 * low).astype(np.float32)

    def test_a_late_thump_is_moved_up(self):
        for wait in (.04, .06, .08):
            x = self.kick(wait)
            self.assertGreater(B.late(x), .03)
            y = B.together(x)
            self.assertLessEqual(B.late(y), .03)
            self.assertEqual(len(y), len(x))
            self.assertLess(np.abs(np.diff(y)).max(), 1.5 * np.abs(np.diff(x)).max())      # (no click where it was cut)

    def test_a_good_kick_and_older_beats_stay(self):
        x = self.kick(0.0)
        np.testing.assert_array_equal(B.together(x), x)
        z = self.kick(.06)
        self.assertGreater(B.late(B.unbox(z, "pop", 1)), .03)


class Unknock(unittest.TestCase):
    """What the mix lifts at the kick is read in the finished mix and taken back from the drums only."""
    def go(self, knock, other=0.0):
        n, one = 20 * SR, Box().kick(knock)
        d, hits = np.zeros((n, 2), np.float32), [i + .25 for i in range(1, 19)]
        for h in hits:
            d[int(h * SR):int(h * SR) + len(one)] += one[:, None]
        m = np.zeros((n, 2), np.float32)
        for h in hits:
            m[int(h * SR):int(h * SR) + len(one)] += other * Box().kick(1.0)[:, None]
        S = type("S", (), dict(drums=[(h, "kick", .9) for h in hits] + [(h + .5, "snare", .9) for h in hits], seed=3, genre="g-funk"))()
        box = {"drums": d, "melody": m}
        def write(y, sr):
            box["new"] = y
            return "new"
        return B.unknock(S, ["drums", "melody"], lambda f: box.update(mix=sum(box[q] for q in f)) or "mix", lambda q: (box[q], SR), write), box

    def test_a_boxy_kick_comes_down(self):
        got, box = self.go(1.2)
        self.assertLess(got[1], got[0] - 3)
        self.assertLessEqual(got[2], B.FINAL_MOST)
        self.assertTrue(np.array_equal(box["mix"][: SR], box["drums"][: SR]))    # before the first kick nothing moves

    def test_a_round_one_stays(self):
        self.assertIsNone(self.go(.05)[0])


class Calm(unittest.TestCase):
    """Version 56: a step quieter everywhere, and the drum's body doesn't ring on."""
    def test_quieter_wherever_it_stands(self):
        T = AfterTheMix()
        for lift in (.35, .12):
            for v in (55, 56):
                got = T.go(lift, variety=v)
                if v == 55:
                    was = got[1] if got else T.stood
                else:
                    self.assertLess(T.stood, was - .8)
                    self.assertGreater(T.stood, B.LEAST - .5)

    def test_the_body_goes_with_the_crack(self):
        S = beat("g-funk", 3)
        S.replay["variety"] = 55
        self.assertEqual(B.fall(S), {"tight": 1.0})
        a = B.level(S)["snare"]
        S.replay["variety"] = 56
        self.assertLess(B.level(S)["snare"], a)
        self.assertEqual(B.fall(S, 1.7)["tight"], 1.7 * 1.3)
        i = np.arange(SR // 3) / SR
        x = ((np.sin(2 * np.pi * 190 * i) + np.random.default_rng(2).normal(size=len(i)) * .5) * np.exp(-i / .12) * .4).astype(np.float32)
        old, new = B.shape(x, "g-funk", seed=5), B.shape(x, "g-funk", seed=5, **B.fall(S))
        e = lambda y, s, u: 20 * np.log10(np.sqrt(np.mean(y[int(s * SR):int(u * SR)] ** 2)) + 1e-9)
        self.assertLess(abs(e(new, 0, .015) - e(old, 0, .015)), 1.5)            # the crack
        self.assertLess(e(new, .06, .2), e(old, .06, .2) - 2)                   # what follows it


class Level(unittest.TestCase):
    def test_older_beats_and_songs_keep_theirs(self):
        S = beat("trap", 3)
        self.assertLess(B.level(S)["snare"], .85)
        S.replay["variety"] = 52
        self.assertEqual(B.level(S), {})
        S.replay.update(variety=53, follow={"like": "x"})
        self.assertEqual(B.level(S), {})

    def test_the_mixers_punch_is_heard(self):
        S = beat("hip hop", 3)
        S.feel = {"punch": "hard"}
        a = B.level(S)["snare"]
        S.feel = {"punch": "soft"}
        self.assertGreater(a, B.level(S)["snare"] * 1.2)

    def test_a_clap_lies_under_the_snare(self):
        for s in range(20):
            S = type("S", (), dict(seed=s, genre="phonk"))()
            g, n = B.beside(S)
            self.assertTrue(.44 < g < .67 and 170 < n < 400)


if __name__ == "__main__":
    unittest.main()
