"""Version 64: what was asked for is what comes out - a length, a verse - and what can't be had is said."""
import json
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import agent_connector as A  # noqa: E402
import aims  # noqa: E402
import composer as C  # noqa: E402
import genre_ways as GW  # noqa: E402
import left_out as L  # noqa: E402
import story  # noqa: E402


def beat(g, dur=210.0, rules=None, seed=5, **k):
    return C.compose(g, seed=seed, duration=float(dur), prefs={"rules": rules} if rules else {}, recent=[], **dict({"variety": 64}, **k))


def bars(S):
    pf = max(1, round(S.bpm / S.felt))
    return [(k.rstrip("0123456789"), n // pf) for k, _, n in S.sections]


class AskedFor(unittest.TestCase):
    def test_a_length_is_kept(self):
        for i, (g, d) in enumerate((("trap", 120), ("r&b", 180), ("pop", 180), ("g-funk", 240), ("lo-fi", 160), ("drill", 300), ("rage", 420), ("boom bap", 600), ("plugg", 145), ("phonk", 200))):
            for seed in (3 + i, 40 + i):
                S = beat(g, d, seed=seed)
                self.assertLessEqual(abs(S.duration - d), 10.0, (g, d, seed, S.sections))
                self.assertEqual([x for x in S.not_done if "not " in x and " long" in x and x.startswith("The beat")], [])

    def test_slow_beats_too(self):
        self.assertLessEqual(abs(beat("r&b", 180, style="trap soul", bpm=65, verse_bars=16, rules={"hooks": 0}).duration - 180), 10.0)

    def test_a_verse_keeps_its_bars_and_hooks_their_number(self):
        for g, v, h in (("trap", 8, 2), ("boom bap", 16, 2), ("drill", 16, 1), ("hip hop", 12, 3), ("plugg", 8, 3)):
            B = bars(beat(g, 200, rules={"hooks": h}, verse_bars=v))
            self.assertEqual({n for k, n in B if k == "verse"}, {v}, (g, B))
            self.assertEqual(sum(k == "hook" for k, _ in B), h, (g, B))
            self.assertEqual(len({n for k, n in B if k == "hook"}), 1, (g, B))

    def test_every_verse_even_when_no_length_was_asked(self):
        for g, st, v in (("plugg", "dark plugg", 8), ("r&b", "neo soul", 12), ("g-funk", "modern west coast", 16), ("pop", "afro house", 8)):
            for seed in (1, 2):
                self.assertEqual({n for k, n in bars(beat(g, seed=seed, style=st, verse_bars=v)) if k == "verse"}, {v}, (st, seed))

    def test_parts_of_the_song_that_were_switched_off_stay_off(self):
        for d in (150, 200, 280):
            B = [k for k, _ in bars(beat("trap", d, rules={"bridge": False, "intro": False, "outro": False}))]
            self.assertFalse({"bridge", "intro", "outro"} & set(B), (d, B))
            self.assertIn("bridge", [k for k, _ in bars(beat("trap", d, rules={"bridge": True}))])

    def test_an_early_hook_stays_early(self):
        at = lambda S: next(b for k, b, _ in S.sections if k.startswith("hook")) * S.bar_s
        for g, d in (("trap", 160), ("r&b", 190), ("rage", 240), ("pop", 150), ("drill", 280)):
            self.assertLessEqual(at(beat(g, d, verse_bars=8)), at(beat(g, d, verse_bars=8, variety=63)) + 4.1, (g, d))

    def test_a_long_beat_of_short_verses(self):
        for g, st, d in (("r&b", "new jack swing", 263), ("r&b", "new jack swing", 290), ("pop", "dance pop", 280), ("trap", "crunk", 270), ("hip hop", None, 295)):
            for seed in (4, 9):
                S = beat(g, d, seed=seed, verse_bars=8, variety=65, **({"style": st} if st else {}))
                self.assertLessEqual(abs(S.duration - d), 10.0, (st or g, d, seed, S.sections))

    def test_no_break_after_a_break(self):
        for seed in range(12):
            K = [k for k, _ in bars(beat(("trap", "r&b", "pop", "lo-fi")[seed % 4], 170 + 25 * seed, seed=seed))]
            self.assertFalse(any(a == b == "bridge" for a, b in zip(K, K[1:])), K)

    def test_the_length_wins_over_hooks_that_cannot_fit(self):
        for g, st, d, v, h, bpm in (("drill", None, 120, 16, 4, 100), ("r&b", "trap soul", 210, 24, 4, None), ("lo-fi", None, 150, 16, 4, None), ("trap", "milwaukee", 120, 24, 3, 180)):
            S = beat(g, d, rules={"hooks": h, "length": float(d)}, verse_bars=v, bpm=bpm, variety=66, **({"style": st} if st else {}))
            B = bars(S); got = sum(k == "hook" for k, _ in B)
            self.assertLessEqual(abs(S.duration - d), max(30, .25 * d), (g, d, S.sections))
            self.assertEqual({n for k, n in B if k == "verse"}, {v}, (g, B))
            self.assertGreaterEqual(got, 1, (g, B))
            self.assertIn(story.hooks_say(got, h, d), S.not_done, (g, S.not_done))
        for g, v, h in (("drill", 16, 4), ("phonk", 24, 4), ("lo-fi", 16, 4)):
            S = beat(g, 210, rules={"hooks": h}, verse_bars=v, variety=66)
            self.assertEqual(sum(k == "hook" for k, _ in bars(S)), h, (g, "no length was asked for: every hook stays"))
        for g in ("g-funk", "trap", "drill"):
            K = [k for k, _ in bars(beat(g, 120, rules={"hooks": 2, "length": 120.0, "bridge": True, "outro": False}, verse_bars=24, variety=66))]
            self.assertIn("bridge", K, (g, "a break that was asked for stays"))
            self.assertNotEqual(K[-1], "bridge", (g, K))
        S = beat("trap", 180, rules={"hooks": 3, "length": 180.0}, verse_bars=8, variety=66)
        self.assertEqual([x for x in S.not_done if x.startswith("Hooks:")], [], "three hooks fit: nothing to say")

    def test_the_hooks_line_is_translated(self):
        js = open(os.path.join(os.path.dirname(C.__file__), "app", "ui", "i18n.js"), encoding="utf-8").read()
        self.assertEqual(js.count("Hooks: {0}, not {1} - more don't fit in {2} with verses this long."), 2)

    def test_a_left_out_bass_is_not_missed(self):
        import studio_mcp as M
        self.assertEqual(M._in_lineup(["808 bass", "piano"], ["piano"], False), ["piano"])
        self.assertEqual(M._in_lineup(["808 bass", "piano"], ["piano"]), ["808 bass", "piano"])
        with open(os.path.join(os.path.dirname(C.__file__), "studio_parts", "07_beats.py"), encoding="utf-8") as fh:
            self.assertIn('"bass" not in off_', fh.read())

    def test_a_part_keeps_its_side(self):
        r = np.random.default_rng(1)
        x = r.normal(0, .1, (44100, 2)).astype(np.float32)
        lean = lambda y: 10 * np.log10(np.mean(y[:, 0] ** 2) / np.mean(y[:, 1] ** 2))
        y = C._side_by_side(x * np.array([1.6, 1.0], np.float32), 0.0)
        self.assertLess(abs(lean(y)), .05)
        self.assertAlmostEqual(float(np.mean(y ** 2) / np.mean((x * [1.6, 1.0]) ** 2)), 1.0, 3)
        self.assertGreater(lean(C._side_by_side(x, -.35)), 2.0, "a part that belongs to one side stays there")
        S = beat("trap", 120, variety=66)
        m = x.mean(1, keepdims=True)
        mel = {"lead": (np.repeat(m, 2, 1) * [1.0, 1.085] + .1 * x).astype(np.float32)}
        was = lean(mel["lead"])
        C._mono_safe(S, mel)
        self.assertLess(abs(lean(mel["lead"]) - was), .1, "opened up, not moved to one ear")

    def test_what_cannot_be_had_is_said(self):
        self.assertIn(story.NO_HOOKS_SAYS, beat("rage", 420, rules={"hooks": 3}).not_done)
        self.assertNotIn(story.NO_HOOKS_SAYS, beat("rage", 420, rules={"hooks": 0}).not_done)
        self.assertEqual(beat("rage", 250).not_done, [])
        S = beat("boom bap", 200, rules={"hooks": 4}, verse_bars=24)          # four long verses: it can't be 3:20
        self.assertTrue(any(x.startswith("The beat is ") for x in S.not_done), S.not_done)

    def test_nobody_asked_or_an_older_beat_stays_as_it_was(self):
        for g in ("trap", "r&b", "g-funk"):
            self.assertEqual(beat(g).sections, beat(g, variety=63).sections)
            self.assertEqual(beat(g, 170, variety=63).not_done, [])

    def test_the_ai_app_hears_it_at_once(self):
        from unittest import mock
        with mock.patch.object(A, "_choices", return_value={"genres": ["trap"], "styles": {}}), mock.patch.object(A, "_send", return_value={"state": "started"}):
            say = lambda **k: json.loads(A.make_beat("trap", **k)).get("good_to_know", "")
            self.assertIn("no hooks", say(length_seconds=400, hooks=3))
            self.assertIn("no hooks", say(length_seconds=400, hook_early=True))
            self.assertEqual(say(length_seconds=400), "")
            self.assertEqual(say(length_seconds=250, hooks=3), "")


class Balance(unittest.TestCase):
    def test_left_out_parts_give_the_master_an_aim(self):
        S = C.compose("drill", seed=3, style="uk drill", prefs={"mute": ["chords", "double"]}, variety=64)
        self.assertTrue(.42 <= L.master_aim(S) <= .70)
        for p, v in (({}, 64), ({"mute": ["bass"]}, 64), ({"mute": ["chords"], "volume": {"bass": 3}}, 64), ({"mute": ["chords", "double"]}, 63)):
            self.assertIsNone(L.master_aim(C.compose("drill", seed=3, style="uk drill", prefs=p, variety=v)), (p, v))

    def test_the_highs_aim(self):
        S = C.compose("trap", seed=3, prefs={}, variety=64)
        S.own_aim = {"high": .04}
        self.assertAlmostEqual(aims.top_aim(S), .03)
        S.own_aim = {"high": .2}
        self.assertAlmostEqual(aims.top_aim(S), .0375)
        S.feel = {"tone": "dark"}                                             # (asked for dark: it stays dark)
        self.assertIsNone(aims.top_aim(S))

    def test_ny_drill_and_jerk_lead_with_struck_sounds(self):
        import instruments as I
        av = set(I.SPECS) | set(I.SYNTHS)
        for g, st in (("drill", "ny drill"), ("plugg", "jerk")):
            n = {v: sum(C.compose(g, seed=s, prefs={}, recent=[], style=st, variety=v, available=av).inst["lead"] == "synth_lead" for s in range(24)) for v in (63, 64)}
            self.assertLess(n[64], max(3, n[63]), (st, n))

    def test_only_the_two_that_gained_are_pushed(self):
        push = lambda g, st, v: GW.tape(C.compose(g, seed=4, prefs={}, recent=[], variety=v, **({"style": st} if st else {})))
        for g, st in (("drill", "ny drill"), ("trap", "jersey club")):
            self.assertEqual(push(g, st, 64), 0.0)
            self.assertTrue(2.7 <= push(g, st, 65) <= 3.3)
        for g in ("trap", "rage", "g-funk", "hip hop"):
            self.assertEqual(push(g, None, 65), 0.0)

    def test_house_leads_with_its_drums(self):
        for st, db in GW.BACK_64.items():
            g = __import__("styles").STYLES[st]["parent"] if st != "house" else "house"
            S = C.Song()
            S.genre, S.replay = g, {"variety": 64, "style": st}
            self.assertAlmostEqual(GW.behind(S), 10 ** (-db / 20))
            S.replay["variety"] = 63
            self.assertEqual(GW.behind(S), 1.0)


if __name__ == "__main__":
    unittest.main()
