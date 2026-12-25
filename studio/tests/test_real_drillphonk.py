"""Drill and phonk of version 41 (drillphonk.py): kick lines, tempo, hats, the cowbell, and verses and hooks that keep moving."""
import json
import os
import random
import re
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composer as C  # noqa: E402
import drillphonk as DP  # noqa: E402
import instruments as I  # noqa: E402
import styles as STY  # noqa: E402
import tuning as T  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS) | {"cowbell808", "dist_lead", "reese", "moog_bass"}
ALL = [("drill", ""), ("drill", "uk drill"), ("drill", "ny drill"), ("drill", "chicago drill"), ("drill", "jersey drill"), ("drill", "jerk drill"),
       ("phonk", ""), ("phonk", "drift phonk"), ("phonk", "memphis rap"), ("phonk", "brazilian phonk")]
BEATS = {}


def beat(g, st, i, words="", prefs=None, variety=41, recent=()):
    return C.compose(g, None, None, 500 + i * 41, words, None, 170.0, AV, prefs=prefs or {}, recent=list(recent), style=st, variety=variety)


def beats(g, st, n=8):
    """A row of beats, each knowing the ones before it."""
    if (g, st) not in BEATS:
        rec, out = [], []
        for i in range(n):
            S = beat(g, st, i, recent=rec)
            rec = [{"genre": g, "design": dict(S.design), "inst": dict(S.inst), "bpm": S.bpm, "key": S.key, "prog": S.prog}] + rec[:5]
            out.append(S)
        BEATS[(g, st)] = out
    return BEATS[(g, st)]


def parts(S, b):
    return sum(DP._has(S, p, b, b + 1) for p in DP.MEL)


class Kicks(unittest.TestCase):
    def lines(self, g, st, n=60, snare=(8, 28)):
        return [DP.kicks({}, g, st, s, snare) for s in range(1, n)]

    def test_uk_drill_does_not_march(self):
        for G in self.lines("drill", "uk drill"):
            self.assertFalse({4, 12} <= set(G["kick"]), G["kick"])
        self.assertFalse(any({0, 4, 12, 16} <= set(S.design["groove"]["kick"]) for S in beats("drill", "uk drill")))

    def test_lines_of_a_style(self):
        for G in self.lines("drill", "ny drill"):
            self.assertTrue({0, 24} <= set(G["kick"]))
        self.assertGreater(sum(12 in G["kick"] for G in self.lines("drill", "chicago drill", snare=(8, 24))), 40)
        for G in self.lines("drill", "chicago drill", snare=(8, 24)):
            self.assertNotIn(24, G["kick"])                                   # that is the snare's
        for G in self.lines("drill", "jersey drill"):
            self.assertEqual(G["kick"][:5], (0, 4, 8, 11, 14))
        for G in self.lines("phonk", "drift phonk"):
            self.assertTrue(set(DP.FLOOR) <= set(G["kick"]) and set(DP.FLOOR) <= set(G["kick_verse"]))
        n = sum(set(DP.FLOOR) <= set(G["kick"]) for G in self.lines("phonk", "brazilian phonk", 200))
        self.assertTrue(70 < n < 130, n)                                      # about half of the beats

    def test_a_foot_can_play_them(self):
        for g, st in ALL:
            for G in self.lines(g, st):
                for k in ("kick", "kick_verse", "kick_turn", "verse_turn"):
                    x = G.get(k) or ()
                    self.assertEqual(tuple(sorted(set(x))), tuple(x))
                    self.assertFalse(any((a + 1) % 32 in x and (a + 2) % 32 in x for a in x), (st, k, x))

    def test_away_from_the_last_beats(self):
        for g, st in ALL[:4] + [("phonk", "memphis rap")]:
            L = [tuple(S.design["groove"]["kick"]) for S in beats(g, st)]
            self.assertGreaterEqual(len(set(L)), 7, (st, L))
            self.assertTrue(all(a != b for a, b in zip(L, L[1:])))

    def test_strict_drums_and_a_line_set_by_hand(self):
        G = DP.kicks({"kick_turn": (0,)}, "drill", "uk drill", 5, (8, 28), strict=True)
        self.assertEqual(G["kick"], G["kick_verse"])
        self.assertNotIn("kick_turn", G)
        old = T.data
        try:
            d = json.loads(json.dumps(old()))
            d["changes"].append({"key": "style.kick", "who": "uk drill", "since": 41, "value": [[0, 10, 16, 26]], "why": ""})
            T.data = lambda: d
            self.assertEqual(DP.kicks({"kick": (0, 10, 16, 26)}, "drill", "uk drill", 5, (8, 28))["kick"], (0, 10, 16, 26))
        finally:
            T.data = old


class Sound(unittest.TestCase):
    def test_tempo(self):
        for (g, st), (lo, hi) in {("drill", "ny drill"): (138, 148), ("drill", "jersey drill"): (140, 160), ("phonk", ""): (120, 150), ("phonk", "drift phonk"): (114, 122),
                                  ("phonk", "memphis rap"): (124, 156), ("phonk", "brazilian phonk"): (116, 134)}.items():
            for S in beats(g, st):
                self.assertTrue(lo <= S.bpm <= hi, (st, S.bpm))

    def test_drift_hats_play_between_the_kicks(self):
        for S in beats("phonk", "drift phonk"):
            self.assertFalse(getattr(S, "hat16", False))
            at = [int(round(t / S.bar_s * 16)) for t, p, _ in S.drums if p in ("hat", "ohat")]
            self.assertGreaterEqual(np.mean([x % 4 == 2 for x in at]), .95)
            hook = [b for n, b0, nb in S.sections if n.startswith("hook") for b in range(b0, b0 + nb)]
            for p in (2, 6, 10, 14):
                self.assertGreaterEqual(np.mean([b * 16 + p in at for b in hook]), .8)

    def test_no_runs_of_claps(self):
        for g, st in ALL:
            for S in beats(g, st):
                sn = sorted(t for t, p, _ in S.drums if p == "snare")
                n = [int(a / S.bar_s) for a, b in zip(sn, sn[1:]) if b - a < DP.RUN]
                self.assertLessEqual(len(set(n)), S.n_bars / 8 + 1, (st, n))

    def test_the_turns_belong_to_the_genre(self):
        for g, st in ALL:
            for S in beats(g, st):
                self.assertIn(S.design["groove"]["fill"], DP._turns(g, st)[1])
                self.assertFalse([m for m in S.moves if m.startswith(("perc", "snare stutter", "kick flip"))], S.moves)
        self.assertEqual(DP.moments(beat("trap", "", 1), ["fill", "flip"]), ["fill", "flip"])

    def test_styles_that_stand_on_the_808(self):
        for st in DP.ONLY_808:
            for S in beats(STY.STYLES[st]["parent"], st):
                self.assertEqual(S.inst["bass"], "808")
        self.assertEqual(beat("drill", "uk drill", 2, prefs={"inst": {"bass": {"reese": 100}}}).inst["bass"], "reese")

    def test_no_second_drummer_behind_the_hat(self):
        for g, st in ALL:
            for S in beats(g, st):
                h = sorted((t, v) for t, p, v in S.drums if p == "hat")
                n = sum(b[0] - a[0] < .13 and b[1] < .45 * a[1] for a, b in zip(h, h[1:]))
                self.assertLessEqual(n, .03 * len(h), (st, n, len(h)))

    def test_two_hands(self):
        for g, st in ALL:
            for S in beats(g, st):
                D = sorted(S.drums)
                for i, d in enumerate(D):
                    near = {("snare" if x[1] == "clap" else x[1]) for x in D[i:i + 6] if x[0] - d[0] < .02} & {"snare", "hat", "ohat", "rim", "perc", "crash"}
                    self.assertLess(len(near), 3, (st, near))

    def test_the_cowbell_is_low_and_takes_turns(self):
        lead = [S for S in beats("phonk", "") + beats("phonk", "drift phonk")]
        bell = [S for S in lead if S.inst["lead"] == "cowbell808"]
        self.assertTrue(.35 <= len(bell) / len(lead) <= .8, len(bell))
        for S in bell:
            m = [n[1] + S.design["oct"].get("lead", 0) for n in S.notes["lead"]]
            self.assertLessEqual(max(m), 80)
            self.assertLess(np.median(m), 76)
            self.assertFalse([d for d in S.drums if d[1] == "cowbell"], "one cowbell at a time")

    def test_the_cowbell_is_softer(self):
        def look(x, note):
            """-> (the sound, its middle in Hz, the share of the second, clashing tone, when it has faded by 20 dB)"""
            y = x.render(note, .8, .3, random.Random(1))[:, 0]
            f = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 16)) ** 2
            w, f1 = np.fft.rfftfreq(1 << 16, 1 / I.SR), 440 * 2 ** ((note - 69) / 12)
            k = int(.01 * I.SR)
            env = np.convolve(y ** 2, np.ones(k) / k, "same")
            return y, float((f * w).sum() / f.sum()), float(sum(f[abs(w - f1 * 1.48 * i) < 25].sum() for i in range(1, 12)) / f.sum()), np.where(env > env.max() * .01)[0][-1] / I.SR
        _, mid, clash, ring = look(I._Synth("cowbell808"), 75)                                  # as it was, and where it played
        for s in range(5):
            new, m, c, r = look(DP.Bell(s), 67)
            self.assertTrue(np.isfinite(new).all())
            self.assertLess(m, .8 * mid)
            self.assertLess(c, .9 * clash)
            self.assertLess(r, .8 * ring)
            self.assertLess(abs(new[0]), .01)
            self.assertLess(abs(new[-1]), .01)
        self.assertGreater(len({json.dumps(DP.bell(s)) for s in range(10)}), 8)

    def test_the_bell_and_the_bare_snare_as_drums(self):
        for s in range(6):
            y = DP.tick(s)
            self.assertTrue(np.isfinite(y).all() and abs(np.abs(y).max() - 1) < 1e-3 and abs(y[0]) < .01)
            w, f = np.fft.rfftfreq(len(y), 1 / DP.SR), np.abs(np.fft.rfft(y)) ** 2
            self.assertLess(f[w > 4000].sum() / f.sum(), .01)                  # no top: a tap, not a ring
        x = np.random.RandomState(1).randn(4000).astype(np.float32) * np.exp(-np.arange(4000) / 700)
        self.assertAlmostEqual(float(np.abs(DP.alone(x, np.ones(10) * .7)).max()), .7, places=4)

    def test_no_choir_unless_it_is_asked_for(self):
        for g, st in ALL:
            for S in beats(g, st):
                self.assertFalse({"choir", "choir_aah"} & {S.inst.get(p) for p in DP.MEL if S.notes.get(p)}, st)
        self.assertIn("choir", beat("drill", "", 3, "drill beat with choir").inst.values())
        self.assertIn("choir", beat("phonk", "", 3, prefs={"inst": {"pad": {"choir": 100}}}).inst.values())


class Movement(unittest.TestCase):
    def test_nothing_stands_still_for_more_than_eight_bars(self):
        worst = []
        for g, st in ALL:
            for S in beats(g, st):
                mx = 0
                for n, b0, nb in S.sections:
                    if n.startswith(("verse", "hook")):
                        run = 0
                        for a in range(b0 + 4, b0 + nb, 4):
                            run = run + 4 if DP._picture(S, a - 4, a) == DP._picture(S, a, min(b0 + nb, a + 4)) else 0
                            mx = max(mx, run)
                worst.append(mx + 4)
        self.assertLessEqual(sum(x > 8 for x in worst), 4, worst)
        self.assertLessEqual(max(worst), 12)

    def test_verses_keep_two_parts_and_leave_room(self):
        for g, st in ALL:
            for S in beats(g, st):
                n = [parts(S, b) for k, b0, nb in S.sections if k.startswith("verse") for b in range(b0, b0 + nb)]
                self.assertLessEqual(np.mean([x < 2 for x in n]), .25, st)
                self.assertLessEqual(np.mean([x > 3 for x in n]), .25, st)

    def test_the_small_drums_stay_rare(self):
        for g, st in ALL:
            n = [len({int(t / S.bar_s + .02) for t, p, _ in S.drums if p in ("rim", "perc", "cowbell")}) / S.n_bars for S in beats(g, st)]
            self.assertLess(np.mean(n), .35, st)

    def test_the_hook_is_fuller_and_always_the_same(self):
        for g, st in ALL:
            for S in beats(g, st):
                n = {k: np.mean([parts(S, b) for q, b0, nb in S.sections if q.startswith(k) for b in range(b0, b0 + nb)]) for k in ("verse", "hook")}
                self.assertGreater(n["hook"], n["verse"], st)
                H = [(b0, nb) for k, b0, nb in S.sections if k.startswith("hook")]
                see = lambda b0, nb: sorted((round(t - b0 * S.bar_s, 2), p) for t, p, _ in S.drums if b0 * S.bar_s - .03 <= t < (b0 + nb) * S.bar_s - .03)
                for b0, nb in H[1:]:
                    if nb == H[0][1]:
                        self.assertEqual(see(b0, nb), see(*H[0]))

    def test_an_instrument_that_was_asked_for_stays(self):
        S = beat("drill", "", 2, "drill beat with flute and piano")
        self.assertIn("flute", S.inst.values())
        self.assertTrue(S.notes[next(p for p in DP.MEL if S.inst.get(p) == "flute")])

    def test_the_mixer_wins(self):
        S = beat("phonk", "", 4, prefs={"feel": {"cowbell": "more"}})
        self.assertTrue([d for d in S.drums if d[1] == "cowbell"])
        S = beat("drill", "", 4, prefs={"feel": {"drums": "strict"}})
        self.assertEqual(S.design["moves41"]["drums"], 0)
        self.assertEqual(S.design["groove"]["kick"], S.design["groove"]["kick_verse"])
        S = beat("drill", "uk drill", 4, prefs={"rules": {"bpm": [120, 120]}})
        self.assertEqual(round(S.bpm), 120)


class Old(unittest.TestCase):
    def test_version_40_never_comes_here(self):
        for g, st in ALL:
            S = beat(g, st, 1, variety=40)
            self.assertNotIn("moves41", S.design)
        with T.as_of(40):
            self.assertEqual(tuple(STY.dna("drill", "ny drill")["bpm"]), (141, 150))
            self.assertTrue(STY.at("uk drill", "drill")["kick"])
        self.assertFalse(DP.on(40, "drill"))
        self.assertFalse(DP.on(41, "trap") or DP.on(41, "drill", {"any": 1}) or DP.on(41, "drill", None, {"like": 1}))

    def test_the_same_seed_is_the_same_beat(self):
        a, b = beat("phonk", "drift phonk", 6), beat("phonk", "drift phonk", 6)
        self.assertEqual(a.drums, b.drums)
        self.assertEqual(a.notes, b.notes)

    def test_the_settings_say_why(self):
        rows = [c for c in T.data()["changes"] if c["since"] == 41 and re.search("drill|phonk|memphis", c["who"])]
        self.assertGreater(len(rows), 20)
        for c in rows:
            self.assertGreater(len(c["why"]), 15)


class UkDrill43(unittest.TestCase):
    """Version 43: its own kick places and quiet counter-snares."""

    def test_kick_places(self):
        with T.as_of(43):
            L = [DP.kicks({}, "drill", "uk drill", s, (8, 28))["kick"] for s in range(1, 200)]
            ny = [DP.kicks({}, "drill", "ny drill", s, (8, 28))["kick"] for s in range(1, 200)]
        self.assertTrue(all(0 in k and 4 <= len(k) <= 6 and not {8, 28} & set(k) for k in L))
        self.assertFalse(any({4, 12} & set(k) for k in L))
        self.assertGreater(sum(16 in k for k in L), 70)                       # what New York never does
        self.assertFalse(any(16 in k for k in ny))
        with T.as_of(42):
            self.assertNotEqual(L[:20], [DP.kicks({}, "drill", "uk drill", s, (8, 28))["kick"] for s in range(1, 21)])

    def test_counter_snares(self):
        n = 0
        for i in range(8):
            S = beat("drill", "uk drill", i, variety=43)
            G, s = S.design["groove"], S.design["snares"]
            foot = set(G["kick"]) | set(G.get("kick_turn") or ())
            for b, hits in s["adds"].items():
                for x, v in hits:
                    n += 1
                    self.assertLess(v, .55)                                   # always under the backbeat
                    self.assertNotIn(x // 3 + 16 * (b % 2), foot)             # and never lost under a kick
                    self.assertFalse(b % 2 and 18 < x < 36)                   # beat 3 of the second bar stays free
        self.assertGreater(n, 6)
        import grooves as GV
        with T.as_of(43):                                                     # a kick on every place: only the backbeat is left
            self.assertEqual(GV.snares("drill", 3, [[24], [36]], {}, style="uk drill", kick=range(32))["adds"], {})
            self.assertFalse(GV.snares("drill", 3, [[24], [36]], style="ny drill")["name"].startswith("counter"))


if __name__ == "__main__":
    unittest.main()
