"""23 Dec (MooNxShaDoOW, drill 0:11: "it sound uneven bugged" / "make it in a way a human would play on a beat")."""
import unittest

import _setup  # noqa: F401
import maker_808  # noqa: F401  (loads scipy before the studio puts a stand-in torch in place)
import composer as C
import gfunk_play as GP
import instruments as I

AV = set(I.SPECS) | set(I.SYNTHS)
SMALL = ("rim", "perc", "cowbell")


def make(g, sd, **k):
    return C.compose(g, None, None, sd, "", None, 200.0, AV, prefs=k.pop("prefs", {}), recent=[], **k)


class Drummer(unittest.TestCase):
    def beats(self, n=8):
        for g in C.GENRES:
            for sd in range(1, n + 1):
                yield g, sd, make(g, sd)

    def test_the_lopsided_rim_is_gone(self):
        bars_of = lambda s, ps: {int(t / s.bar_s + 0.02) for t, p, _ in s.drums if p in ps}
        for g in C.GENRES:
            share, alone, n = 0.0, 0, 0
            for sd in range(1, 13):
                s = make(g, sd)
                even = s.design.get("hand") if g == "g-funk" else None         # a steady tambourine or shaker (version 41) is no odd hit: checked below
                small, hats = bars_of(s, [p for p in SMALL if not (even and p == "perc")]), bars_of(s, ("hat", "ohat") + (("perc",) if even == "shaker" else ()))   # (steady eighths on a shaker keep the time as well)
                share += len(small) / s.n_bars / 12
                alone, n = alone + len(small - hats), n + len(small)
            self.assertLess(share, 0.35, g)
            self.assertLess(alone / max(1, n), 0.2, g)
        old = make("drill", 3, variety=16)                                     # what he heard: nearly every bar - and it still re-plays like that
        self.assertGreater(len(bars_of(old, ("rim",))) / old.n_bars, 0.7)

    def test_a_steady_hand_is_steady(self):
        """The tambourine only with the clap, the shaker only on eighths, the conga (version 48) only in its own two bars, and nearly the same number in every bar it plays."""
        seen = set()
        for sd in range(1, 17):
            s = make("g-funk", sd)
            kind = s.design.get("hand")
            if not kind:
                continue
            seen.add(kind)
            steps = {4, 12} if kind == "tambourine" else {p for bar in GP.CONGAS for p, _ in bar} if kind == "conga" else set(range(0, 16, 2))
            most = max(len(bar) for bar in GP.CONGAS) if kind == "conga" else len(steps)
            bars = {}
            for t, p, _ in s.drums:
                if p == "perc":
                    x = t / s.bar_s * 16
                    self.assertLess(abs(x - round(x)), .2, (sd, kind))
                    self.assertIn(round(x) % 16, steps, (sd, kind))
                    bars[round(x) // 16] = bars.get(round(x) // 16, 0) + 1
            if kind == "conga":
                self.assertFalse(steps & {4, 12})                              # the snare's places stay free
            full = sum(n >= most - 1 for n in bars.values())
            self.assertGreaterEqual(full / len(bars), .9, (sd, kind))
        self.assertEqual(seen, {"tambourine", "shaker", "conga"})

    def test_two_hands(self):
        for g, sd, s in self.beats(5):
            at = lambda *ps: sorted(t for t, p, _ in s.drums if p in ps)
            hats, opens, crash = at("hat"), at("ohat"), at("crash")
            clash = sum(any(abs(h - x) < 0.02 for x in opens + crash) for h in hats)
            self.assertLessEqual(clash, 0.02 * len(hats) + 2, (g, sd))
            self.assertEqual(s.drums, sorted(s.drums, key=lambda n: n[0]))

    def test_the_time_hand_never_leaves_for_long(self):
        for g, sd, s in self.beats(6):
            pf = max(1, round(s.bpm / s.felt))
            on = {int(t / s.bar_s + 0.02) for t, p, _ in s.drums if p in ("hat", "ohat")}
            for name, b0, nb in s.sections:
                if name.startswith("verse"):
                    run = longest = 0
                    for b in range(b0, b0 + nb):
                        run = 0 if b in on else run + 1
                        longest = max(longest, run)
                    self.assertLessEqual(longest, 4 * pf, (g, sd, name, s.design["timekeeper"]["place"]))

    def test_heavy_hits_sit_still_and_light_ones_breathe(self):
        s = make("trap", 4)
        off = lambda ps: [abs((t % s.bar_s) / s.bar_s * 16 - round((t % s.bar_s) / s.bar_s * 16)) * s.bar_s / 16 for t, p, v in s.drums if p in ps]
        self.assertLess(sorted(off(("kick",)))[int(0.8 * len(off(("kick",))))], 0.002)
        h = [x for x in off(("hat",)) if x < 0.012]
        self.assertLess(max(h), 0.009)
        self.assertGreater(len({round(x, 5) for x in h}), 20)

    def test_on_the_beat_is_stronger(self):
        s = make("trap", 6)
        v = {True: [], False: []}
        for t, p, x in s.drums:
            q = (t % s.bar_s) / s.bar_s * 48
            if p == "hat" and abs(q - round(q)) < 0.3 and round(q) % 6 == 0:
                v[round(q) % 12 == 0].append(x)
        self.assertGreater(sum(v[True]) / len(v[True]), sum(v[False]) / len(v[False]))

    def test_genre_rules_and_his_mixer(self):
        for g, sd, s in self.beats(6):
            self.assertFalse([t for ok, t in s.checks if not ok], (g, sd))
        for sd in range(1, 9):
            self.assertIn("no extra", make("trap", sd, prefs={"feel": {"groove": "off"}}).drummer)
        self.assertGreater(sum("answers" in make("trap", sd, prefs={"feel": {"groove": "more"}}).drummer for sd in range(1, 9)), 6)


if __name__ == "__main__":
    unittest.main()
