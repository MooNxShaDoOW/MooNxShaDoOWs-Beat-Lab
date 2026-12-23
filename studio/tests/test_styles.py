"""23 Dec: styles inside the genres, drums built for each beat, and a snare / hat line of its own for every beat."""
import collections
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composer as C  # noqa: E402
import grooves as G  # noqa: E402
import instruments as I  # noqa: E402
import maker_drums as M  # noqa: E402
import styles as ST  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, recent=(), **k):
    return C.compose(g, None, None, seed, "", None, 200.0, AV, prefs=k.pop("prefs", {}), recent=list(recent), **k)


def row(S):
    return {"design": S.design, "inst": S.inst, "bpm": S.bpm, "key": S.key, "prog": S.prog}


class Styles(unittest.TestCase):
    def tearDown(self):
        C.WISHES = {}

    def test_every_style_is_complete(self):
        for n, s in ST.STYLES.items():
            self.assertIn(s["parent"], C.GENRES)
            self.assertEqual(ST.find(f"make a {n} beat"), n)
            self.assertTrue(s["sources"] and s["say"])
            self.assertIn(n, M.FOR)
            for k in s.get("kick") or ():
                self.assertTrue(k[0] == 0 and all(0 <= x < 32 for x in k))

    def test_names(self):
        for t, want in (("jerk drill beat", "jerk drill"), ("jersey drill", "jersey drill"), ("detroit trap beat", "detroit"), ("a hoodtrap beat", "jerk"), ("make a mustard type beat", "modern west coast"),
                        ("west coast beat", ""), ("uk drill beat", "uk drill"), ("a brooklyn drill beat", "ny drill"), ("plugg n b", "pluggnb"), ("dark plugg", "dark plugg"), ("automotivo", "brazilian phonk"),
                        ("jazzy lofi beat", "jazzhop"), ("jazzy hip hop beat", "jazz rap"), ("nola bounce", "new orleans bounce"), ("synthwave beat", "synth-pop"), ("a bouncy trap beat", ""), ("a dark drill beat", ""), ("a beat like https://youtu.be/detroit1234", ""), ("a jerky rhythm", ""), ("make a trap beat", "")):
            self.assertEqual(ST.find(t), want, t)

    def test_a_style_plays_its_own_way(self):
        for i in range(5):
            S = beat("trap", i, style="jersey club")
            b = next(b0 for n, b0, _ in S.sections if n == "hook1") + 4
            k = {round((t / S.bar_s - b) * 16) for t, p, _ in S.drums if p == "kick" and b - .01 <= t / S.bar_s < b + .99}
            self.assertGreaterEqual(len(k & {0, 4, 8, 11, 14}), 4)
            self.assertTrue(130 <= S.bpm <= 142)
            S = beat("drill", i, style="chicago drill")
            self.assertTrue(122 <= S.bpm <= 140)
            self.assertEqual(S.dna["snare"], {"bar1": [24], "bar2": [24]})
            self.assertTrue(176 <= beat("trap", i, style="detroit").bpm <= 200)

    def test_many_kicks_stay_clean(self):
        """23 Dec: a half-second kick five times a bar, over an 808 aimed at trap's 74%, drowned a Jersey club beat."""
        for n, s_ in ST.STYLES.items():
            busy = s_.get("kick") and min(map(len, s_["kick"])) >= 7
            if busy and s_["parent"] in ("trap", "drill", "phonk"):
                self.assertTrue(0 < ST.low(n) <= .7 and s_["kick_len"] <= .25, n)
            if s_.get("kick_len"):
                self.assertTrue(all(M.design(s_["parent"], i, 5, (), n)["kick"]["len"] <= s_["kick_len"] for i in range(12)), n)

    def test_three_snares_a_bar_are_enough(self):
        self.assertEqual(beat("hip hop", 6, style="new orleans bounce").design["snares"]["name"], "plain")

    def test_the_bass_of_a_style(self):
        self.assertEqual(beat("boom bap", 4, style="jazz rap").inst["bass"], "upright_bass")
        self.assertIn(beat("r&b", 4, style="new jack swing").inst["bass"], ("fm_bass", "moog_bass"))
        self.assertEqual(beat("r&b", 4, style="trap soul").inst["bass"], "808")

    def test_another_genre_or_an_old_beat_is_not_touched(self):
        self.assertEqual(beat("lo-fi", 3, style="detroit").design.get("style"), "")
        self.assertNotIn("drumkit", beat("trap", 3, variety=20).design)
        self.assertNotIn("snares", beat("trap", 3, variety=20).design)

    def test_a_beat_can_be_played_again_exactly(self):
        S = beat("plugg", 11, style="jerk")
        rp = S.replay
        C.WISHES = {"style": "detroit"}                                       # another request's words must not leak in
        T = C.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"], rp["available"], prefs=rp["prefs"], recent=rp["recent"],
                      variety=rp["variety"], style=rp["style"])
        self.assertEqual((S.notes, S.drums), (T.notes, T.drums))

    def test_requests(self):
        import _setup
        S = _setup.studio()
        real, got = S.generate_Instrumental_Track, []
        S.generate_Instrumental_Track = lambda **a: got.append((a, dict(S._comp.WISHES))) or "x"
        rs, S._research_style = S._research_style, lambda m: {"notes": [], "genre": "", "sounds": []}
        try:
            for t, g, st in (("make a detroit beat", "trap", "detroit"), ("jersey club beat", "trap", "jersey club"), ("make a memphis rap beat", "phonk", "memphis rap"),
                             ("make a trap beat", "trap", None), ("make a griselda beat", "boom bap", None), ("make a sad chicago drill beat with piano", "drill", "chicago drill")):
                S._studio_sync(t)
                self.assertEqual((got[-1][0].get("genre"), got[-1][1].get("style")), (g, st), t)
            S._studio_sync("make 3 beats: detroit, jerk, lo-fi")
            self.assertEqual((got[-1][0]["take_genres"], got[-1][1]["styles"]), (["trap", "plugg", "lo-fi"], ["detroit", "jerk", ""]))
        finally:
            S.generate_Instrumental_Track, S._research_style = real, rs


class Drums(unittest.TestCase):
    def test_a_kick_snare_and_clap_for_every_beat(self):
        r = np.random.default_rng(1)
        t = np.arange(20000) / 44100
        real = {"kick": np.sin(2 * np.pi * 60 * t) * np.exp(-t / .08), "snare": r.standard_normal(20000) * np.exp(-t / .05), "clap": r.standard_normal(20000) * np.exp(-t / .04),
                "ohat": r.standard_normal(20000) * np.exp(-t / .1)}
        for g in M.FOR:
            last, seen = [], []
            for i in range(4):
                d = M.design(g, i, 5, last, g)
                self.assertNotIn(d["kick"]["name"], [x["kick"]["name"] for x in last[:2]])
                last.insert(0, d)
                for p, x in real.items():
                    y = getattr(M, p)(d[p], x)
                    self.assertTrue(np.isfinite(y).all() and .2 < np.abs(y).max() <= 1.2 * np.abs(x).max(), (g, p))
                    if p == "kick":
                        seen.append(y[:3000])
                    np.testing.assert_array_equal(y, getattr(M, p)(d[p], x))
            for a, b in zip(seen, seen[1:]):
                self.assertGreater(float(np.abs(a - b).max()), .05)

    def test_snare_and_hat_lines_change_and_the_backbeat_stays(self):
        for g in C.GENRES:
            hist, sn, hats = [], collections.Counter(), set()
            for i in range(8):
                S = beat(g, i * 13 + 1, hist[:6])
                hist.insert(0, row(S))
                sn[S.design["snares"]["name"]] += 1
                hats.add(str(S.design["groove"].get("drill") or S.design["groove"]["hats"]))
                main = S.dna.get("snare") or {"bar1": [12, 36], "bar2": [12, 36]}
                b = next(b0 for n, b0, _ in S.sections if n == "hook1") + 4
                at = {round((t / S.bar_s - b) * 48) for t, p, _ in S.drums if p in ("snare", "clap") and b - .01 <= t / S.bar_s < b + .99}
                for m in main["bar1"]:
                    self.assertTrue(any(abs(m - x) <= 2 for x in at), (g, i, m, at))
            self.assertGreaterEqual(len(sn), 3, g)
            self.assertGreaterEqual(len(hats), 5, g)

    def test_hooks_grow_the_same_way_every_time(self):
        grown = 0
        for g in C.GENRES:
            for i in range(4):
                S = beat(g, i * 17 + 2)
                grown += bool(S.design.get("hook_grows"))
                h = [(b0, nb) for n, b0, nb in S.sections if n.startswith("hook")]
                sig = [sorted((p, round(x[0] - b0 * S.bar_s, 2), x[1]) for p in ("lead", "counter", "arp", "pad", "double") for x in S.notes.get(p) or []
                              if b0 * S.bar_s - .02 <= x[0] < (b0 + min(k for _, k in h)) * S.bar_s - .02) for b0, nb in h]
                for x in sig[1:]:
                    self.assertEqual(x, sig[0], (g, i))
        self.assertGreater(grown, 35)

    def test_strict_drums_are_plain(self):
        self.assertEqual(G.snares("trap", 4, [[24], [24]], {"drums": "strict"})["adds"], {})


if __name__ == "__main__":
    unittest.main()
