"""Version 48: house for a DJ. The club form (club_form.py) has drums first, the bass around bar 17, breakdowns without a kick, drops with everything, and drums at the end;
every judge reads the form that was meant (S.form_plan), so a real club beat isn't marked down for it and a wrong one still is."""
import copy
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import club_form as CF  # noqa: E402
import composer as C  # noqa: E402
import critic as CR  # noqa: E402
import house as H  # noqa: E402
import instruments as I  # noqa: E402
import progressions as PG  # noqa: E402
import team_room as TR  # noqa: E402
import trackcheck as TC  # noqa: E402
import tuning as T  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)
_KEPT = {}


def beat(style, seed, words="", duration=210.0, prefs=None, **k):
    key = (style, seed, words, duration, repr(prefs), repr(sorted(k.items())))
    if key not in _KEPT:
        _KEPT[key] = C.compose("pop", None, None, seed, words, k.pop("verse_bars", None), duration, AV, prefs=prefs or {}, recent=k.pop("recent", []), style=style, variety=k.pop("variety", 48), **k)
    return copy.deepcopy(_KEPT[key])


def club(style, seed=1, **k):
    return beat(style, seed, "extended", **k)


def first(S, *parts):
    return min(int(n[0] / S.bar_s + .03) for p in parts for n in S.notes.get(p) or [])


def hits(S, a, b, *parts):
    return sum(p in parts and a <= int(t / S.bar_s + .03) < b for t, p, _ in S.drums)


def wrong(S):
    S.form_plan = CF.plan_of(S)
    return [k for k, ok, _ in CF.lines(S) if not ok]


class Form(unittest.TestCase):
    def test_who_comes_in_when(self):
        for st in H.STYLES:
            for seed in range(1, 6):
                S = club(st, seed)
                self.assertEqual(S.form, "club")
                self.assertEqual(wrong(S), [], (st, seed))
                self.assertEqual({nb % 8 for _, _, nb in S.sections}, {0})
                self.assertEqual(S.n_bars, 120)
                self.assertGreater(hits(S, 0, 1, "kick"), 3)
                self.assertGreaterEqual(first(S, "lead"), 32, "the tune is first heard in the breakdown")
                self.assertGreaterEqual(first(S, "chords"), 16)
                self.assertIn(first(S, "bass"), range(8, 16) if st == "tech house" else range(16, 18))
                self.assertGreater(hits(S, S.n_bars - 8, S.n_bars, "kick"), 24)
                for k, b, n in S.sections:
                    if k == "bridge":
                        self.assertEqual(hits(S, b, b + n, "kick"), 0)
                        self.assertFalse([x for x in S.notes["bass"] if b <= x[0] / S.bar_s + .03 < b + n])
                    elif k.startswith("hook"):
                        self.assertGreater(hits(S, b, b + n, "kick"), 3.4 * n)

    def test_something_changes_every_eight_bars(self):
        for st in H.STYLES:
            for seed in range(1, 6):
                S = club(st, seed)

                def who(a):
                    on = [p for p in S.notes for n in S.notes[p] if a <= int(n[0] / S.bar_s + .03) < a + 8] + [p for t, p, _ in S.drums if a <= int(t / S.bar_s + .03) < a + 8]
                    return {p for p in on if on.count(p) > 1}
                for a in range(0, S.n_bars - 8, 8):
                    self.assertNotEqual(who(a), who(a + 8), (st, seed, a))

    def test_every_drop_is_the_same_drop_and_the_second_has_one_new_thing(self):
        for st in H.STYLES:
            for seed in range(1, 6):
                S = club(st, seed)
                (a, n), (b, m) = S.form_plan["drops"]
                self.assertEqual(n, m)
                T_ = S.bar_s
                cut = lambda ns, x: sorted((round(q[0] - x * T_, 2),) + tuple(q[1:3]) for q in ns if x * T_ - .03 <= q[0] < (x + n) * T_ - .03)
                for p in ("lead", "chords", "counter", "arp"):
                    self.assertEqual([q[:2] for q in cut(S.notes.get(p) or [], a)], [q[:2] for q in cut(S.notes.get(p) or [], b)], (st, seed, p))
                kick = lambda x: sum((x * T_ - .03 <= t < (x + n) * T_ - .03) * v * v for t, _, v in S.drums)
                more = len(cut(S.notes["bass"], b)) - len(cut(S.notes["bass"], a)) + hits(S, b, b + n, "rim") - hits(S, a, a + n, "rim")
                self.assertGreater(more, 0, (st, seed))
                self.assertLess(kick(b), 1.12 * kick(a), "one new thing, not a louder drop")

    def test_beats_of_their_own(self):
        for st in H.STYLES:
            tunes = {tuple(round(n[0], 1) for n in club(st, s).notes["bass"][:24]) for s in range(1, 6)}
            self.assertEqual(len(tunes), 5)


class When(unittest.TestCase):
    def test_words(self):
        for t in ("an extended house beat", "house club mix", "deep house, DJ-friendly", "house beat for a DJ", "tech house dj"):
            self.assertTrue(CF.asked(t), t)
        for t in ("dj mustard type house", "house beat no dj effects", "house, not extended", "jersey club beat", "club house", "house beat like https://x.y/extended"):
            self.assertFalse(CF.asked(t), t)

    def test_three_in_ten_and_all_drafts_alike(self):
        n = sum(bool(CF.choose("house", s, "", 210.0, None, {}, 1.93)) for s in range(2000)) / 2000
        self.assertAlmostEqual(n, .3, delta=.04)
        for k in range(8):
            self.assertEqual(len({bool(CF.choose("house", s, "", 210.0, None, {}, 1.93, [{"seed": k}], {})) for s in range(16)}), 1)

    def test_what_somebody_set_wins(self):
        for kw in (dict(duration=150.0), dict(prefs={"rules": {"length": 180}}), dict(prefs={"rules": {"hooks": 3}}), dict(prefs={"rules": {"hooks": 1}}), dict(verse_bars=8),
                   dict(prefs={"rules": {"verse_bars": 8}}), dict(prefs={"rules": {"intro": False}}), dict(prefs={"rules": {"outro": False}}), dict(prefs={"rules": {"bridge": False}})):
            S = club("house", 3, **kw)
            self.assertNotEqual(S.form, "club", kw)
            self.assertEqual(S.form_plan["kind"], "song")
        S = club("house", 3, prefs={"rules": {"length": 270}})
        self.assertEqual(S.form, "club")
        self.assertLess(abs(S.duration - 270), 27)

    def test_only_house_and_only_from_48(self):
        self.assertNotEqual(club("house", 3, variety=47).form, "club")
        self.assertFalse(hasattr(club("house", 3, variety=47), "form_plan"))
        for g, st in (("trap", "jersey club"), ("pop", "dance pop"), ("trap", "")):
            a, b = (C.compose(g, None, None, 5, w, None, 210.0, AV, prefs={}, recent=[], style=st, variety=48) for w in ("extended dj", ""))
            self.assertEqual((a.notes, a.drums, a.sections), (b.notes, b.drums, b.sections), (g, st))

    def test_past_five_minutes_there_are_no_hooks_and_still_drops(self):
        for st in H.STYLES:
            S = club(st, 2, duration=330.0)
            self.assertEqual(S.form, "club")
            self.assertFalse([k for k, _, _ in S.sections if k.startswith("hook")])
            self.assertLess(abs(S.duration - 330), 33)
            self.assertGreaterEqual(len(S.form_plan["drops"]), 2)
            self.assertEqual(wrong(S), [])
            self.assertEqual([t for ok, t in S.checks if not ok], [])

    def test_played_again_it_is_the_same(self):
        S = club("afro house", 4)
        R = C.compose(S.replay["genre"], **{k: v for k, v in S.replay.items() if k != "genre"})
        self.assertEqual((S.notes, S.drums, S.sections), (R.notes, R.drums, R.sections))

    def test_the_typed_words_reach_the_composer(self):
        import studio_mcp as M
        seen = {}
        with mock.patch.object(M, "generate_Instrumental_Track", lambda **a: seen.update(rules=dict((C.WISHES or {}).get("rules") or {}), style=(C.WISHES or {}).get("style")) or "ok"), \
                mock.patch.object(M, "_research_style", lambda m: {"notes": [], "genre": "", "sounds": []}):
            for text, want in (("make an extended deep house beat", True), ("make a deep house beat", None), ("make an extended jersey club beat", None)):
                seen.clear()
                M._studio_run(text)
                self.assertEqual(seen["rules"].get("club"), want, text)


class Harmony(unittest.TestCase):
    def test_one_chord_and_the_rare_ones(self):
        with T.as_of(48):
            got = [PG.pick("pop", "minor", s, (), False, "tech house")[0] for s in range(800)]
            self.assertAlmostEqual(got.count("i i i i") / 800, .6, delta=.06)
            got = [PG.pick("pop", "minor", s, (), False, "afro house")[0] for s in range(800)]
            for x in ("i IV i IV", "i VII VI VII", "i i i i"):
                self.assertTrue(0 < got.count(x) / 800 < .12, x)
        with T.as_of(47):
            self.assertNotIn("i IV i IV", {PG.pick("pop", "minor", s, (), False, "afro house")[0] for s in range(300)})

    def test_one_bass_note_is_enough_for_tech_house(self):
        with T.as_of(48):
            self.assertEqual(tuple(TR.expert("pop", "tech house")["low"]), (1, 8))
        with T.as_of(47):
            self.assertEqual(tuple(TR.expert("pop", "tech house")["low"]), (2, 8))


class Judges(unittest.TestCase):
    """A right one passes, a wrong one loses."""

    def test_the_producer(self):
        for st in H.STYLES:
            for seed in range(1, 6):
                self.assertEqual([t for ok, t in club(st, seed).checks if not ok], [], (st, seed))

    def test_a_long_intro_in_a_short_beat(self):
        S = beat("house", 7, duration=180.0)
        self.assertEqual(S.form_plan["kind"], "song")
        self.assertEqual([t for ok, t in S.checks if not ok], [])
        name, b, n = S.sections[0]
        S.sections = [(name, 0, 32)] + [(k, x + 32 - n, y) for k, x, y in S.sections[1:]]
        S.hook1 = int(S.hook1 + (32 - n) * S.bar_s)
        S.form_plan = CF.plan_of(S)
        self.assertTrue([t for ok, t in C.producer_review(S) if not ok and t.startswith("intro ")])

    def test_wrong_club_forms(self):
        def tune(S):
            S.notes["lead"] = [(b * S.bar_s, 72, .3, .6) for b in range(0, 16)] + S.notes["lead"]

        def pads(S):
            S.notes["pad"] = [(b * S.bar_s, 60, S.bar_s, .4) for b in range(0, 16)] + (S.notes.get("pad") or [])

        def late(S):
            S.drums = [d for d in S.drums if d[0] > 12 * S.bar_s]

        def no_kick(S):
            b, n = S.form_plan["drops"][1]
            S.drums = [d for d in S.drums if not (d[1] == "kick" and b * S.bar_s - .03 <= d[0] < (b + n) * S.bar_s - .03)]

        def no_kick_at_all(S):
            S.drums = [d for d in S.drums if d[1] != "kick"]

        def busy_breakdown(S):
            b, n = next((b, n) for k, b, n in S.sections if k == "bridge")
            S.drums += [((b + i / 4) * S.bar_s, "kick", .9) for i in range(4 * n)]

        def sung_to_the_end(S):
            S.notes["lead"] = S.notes["lead"] + [((S.n_bars - 4) * S.bar_s, 72, .3, .6)]
        for st in H.STYLES:
            good = club(st, 3)
            top = TR.judge(good)["total"]
            for spoil, what in ((tune, "intro"), (pads, "intro"), (late, "intro"), (no_kick, "drops"), (no_kick_at_all, "drops"), (busy_breakdown, "breakdown"), (sung_to_the_end, "outro")):
                S = club(st, 3)
                spoil(S)
                self.assertIn(what, wrong(S), (st, spoil.__name__))
                S.checks = C.producer_review(S)
                self.assertTrue([t for ok, t in S.checks if not ok])
                self.assertLess(TR.judge(S)["total"], top - .4, (st, spoil.__name__))

    def test_the_team_reads_the_form(self):
        for st in H.STYLES:
            S = club(st, 2)
            J = TR.judge(S)
            self.assertAlmostEqual(J["measured"]["kicks"], 4, delta=.7)
            self.assertFalse(J["broken"])
            self.assertGreater(J["total"], 7.4)

    def panel(self, S, **r):
        h = [int(round(b * S.bar_s)) for k, b, _ in S.sections if k.startswith("hook")]
        r = {**dict(composed=True, drums_stem=True, steadiness=.4, hooks=tuple(h[:2]), intro_sec=0, duration=S.duration, fade_db=0.0, hook_lift_db=1.5, dna={"genre": "pop", "style": S.replay["style"]},
                    form_plan=S.form_plan, kick_pattern="every beat"), **r}
        P = CR._panel({"problems": [], "works": [], "mix": {}, "aspects": {}, "mode": "beat"}, r, "beat", "House_124BPM_Am.mp3")
        return {x[0]: (x[1], " / ".join(t for _, t in x[3])) for x in P}

    def test_the_listeners(self):
        S = club("house", 2)
        P = self.panel(S, intro_sec=31)
        self.assertIn("bars of drums to mix in on", P["DJ"][1])
        self.assertIn("bars of drums to mix out on", P["DJ"][1])
        self.assertNotIn("wait", P["Listener"][1])
        self.assertNotIn("a lot to write", P["Rapper"][1])
        self.assertNotIn("Verse length", P["Rapper"][1])
        W = club("house", 2)                                                  # the same form, spoiled: a tune over its intro
        W.notes["lead"] = [(b * W.bar_s, 72, .3, .6) for b in range(16)] + W.notes["lead"]
        W.form_plan = CF.plan_of(W)
        Q = self.panel(W, intro_sec=31)
        self.assertIn("I wait 31s", Q["Listener"][1])
        self.assertIn("isn't one to mix in on", Q["DJ"][1])
        self.assertLess(Q["DJ"][0], P["DJ"][0])
        song = beat("house", 7, duration=180.0)                               # a short beat keeps the old rules
        self.assertIn("starts at full power", self.panel(song)["DJ"][1])
        self.assertIn("I wait 40s", self.panel(song, intro_sec=40, hooks=(60, 110))["Listener"][1])

    def test_the_hook_rule_in_its_own_words(self):
        r = dict(kbps=320, lufs=-14, true_peak=-1, dropouts=0, name="x", steadiness=.4, bpm=124, duration=235.0, fade_db=9, hooks=(93, 171), bass_share=.5, high_share=.03, width=.4, composed=True)
        S = club("house", 2)
        self.assertIn(("PASS", "drops at 93s and 171s, club form"), TC._verdicts(dict(r, form_plan=S.form_plan)))
        self.assertIn("WARN", [k for k, t in TC._verdicts(dict(r, hooks=(12, 171), form_plan=S.form_plan)) if t.startswith("drops")])
        self.assertTrue([t for _, t in TC._verdicts(r) if t.startswith("hooks at 93s")])

    def test_a_drop_is_measured_over_its_own_bars(self):
        import numpy as np
        S = club("deep house", 2)
        P = S.form_plan
        sr, y = 44100, np.zeros((int(S.duration * 44100), 2), np.float32)
        y += .02                                                              # breakdowns, intro: quiet
        for spans, v in ((P["grooves"], .10), (P["drops"], .12)):
            for b, n in spans:
                y[int(b * S.bar_s * sr):int((b + n) * S.bar_s * sr)] = v
        with mock.patch.object(TC, "_decode_stereo", lambda *a: y):
            r = TC.follow_plan({"hook_lift_db": 9.0}, P, "x")
            self.assertAlmostEqual(r["hook_lift_db"], 1.6, delta=.3)
            self.assertEqual(TC.follow_plan({"hook_lift_db": 9.0}, {"kind": "song"}, "x")["hook_lift_db"], 9.0)


class Air(unittest.TestCase):
    """The hats of a house beat are never lost."""
    def parts(self, top):
        import numpy as np
        t = np.arange(44100 * 12) / 44100
        low, high = np.sin(2 * np.pi * 60 * t), np.sin(2 * np.pi * 8000 * t) * top
        return tuple(np.repeat(x[:, None], 2, 1).astype(np.float32) for x in (high, low))

    def test_only_a_dark_beat_is_lifted_and_never_far(self):
        import aims
        drums, rest = self.parts(.02)
        out, db = aims.house_air(drums, rest, .019, 44100)
        self.assertEqual(db, 5.0)
        self.assertGreater(float(abs(out).max()), float(abs(drums).max()) * 1.6)
        drums, rest = self.parts(.2)
        out, db = aims.house_air(drums, rest, .019, 44100)
        self.assertEqual(db, 0.0)
        self.assertIs(out, drums)


if __name__ == "__main__":
    unittest.main()
