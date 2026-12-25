"""23 Dec (variety 18): every beat writes its own groove, everything is played right, and his Mixer always counts."""
import collections
import os
import random
import unittest

import _setup  # noqa: F401
import composer as C
import maker_808  # noqa: F401  (loads scipy before another test puts a stand-in torch in place)
import instrument_book as IB
import instruments as I

C.HISTORY_FILE = os.path.join(os.environ["BEATLAB_DATA"], "beat_history.json")
AV = set(I.SPECS) | set(I.SYNTHS)


def make(g, sd, feel=None, **k):
    prefs = dict(k.pop("prefs", None) or {})
    if feel:
        prefs["feel"] = feel
    return C.compose(g, None, None, sd, "", None, 120.0, AV, prefs=prefs, recent=[], **k)


def key(S, *parts):
    return tuple(tuple((round(d[0], 3), d[1]) for d in S.drums if not parts or d[1] in parts) for _ in (0,)) + \
        tuple((p, tuple((round(n[0], 3), n[1], round(n[2], 2)) + tuple(n[4:5]) for n in S.notes.get(p) or [])) for p in sorted(S.notes))


class Variety(unittest.TestCase):
    def test_grooves_differ_from_beat_to_beat(self):
        for g in ("trap", "drill", "boom bap", "lo-fi", "pop", "r&b"):
            seen = {p: collections.Counter() for p in ("kick", "hat")}
            for sd in range(1, 17):
                S = make(g, sd)
                a = 8 * S.bar_s if S.n_bars > 12 else 0
                for p in seen:
                    seen[p][tuple(sorted({round((d[0] - a) / S.bar_s * 16) for d in S.drums if d[1] == p and a - 0.02 <= d[0] < a + 2 * S.bar_s - 0.02}))] += 1
            for p, c in seen.items():
                self.assertGreaterEqual(len(c), 5, (g, p, c.most_common(2)))
                self.assertLessEqual(c.most_common(1)[0][1], 9, (g, p))

    def test_old_beats_keep_theirs(self):
        S = make("trap", 5, variety=17)
        self.assertFalse(S.design.get("groove"))
        self.assertFalse(hasattr(S, "tidied"))


class PlayedRight(unittest.TestCase):
    def test_no_double_hits_no_dead_notes_no_rubbing(self):
        for g in C.GENRES:
            for i in range(6):
                S = make(g, random.Random(g + str(i)).randint(1, 2 ** 31 - 1))
                last = {}
                for t, p, *_ in sorted(S.drums, key=lambda d: d[0]):
                    self.assertGreaterEqual(t - last.get(p, -1), 0.012, (g, i, p, t))
                    last[p] = t
                bed = [n for q in ("chords", "pad") for n in S.notes.get(q) or []]
                for p, ns in S.notes.items():
                    self.assertTrue(all(n[2] > 0.02 and n[3] > 0 for n in ns or []), (g, i, p))
                    e = IB.entry(S.inst.get(p)) if p in ("lead", "counter") else None
                    oc = (S.design.get("oct") or {}).get(p, 0)
                    for n in ns or []:
                        if e:
                            self.assertTrue(e["lo"] - 3 <= n[1] + oc <= e["hi"] + 3, (g, i, p, S.inst[p], n[1] + oc))
                        if p in ("lead", "counter") and n[2] > 0.4 * S.bar_s / 4:
                            pcs = {b[1] % 12 for b in bed if b[0] <= n[0] + 0.1 and b[0] + b[2] > n[0] + 0.05}   # (a hand may roll its chord: its last note comes a little later)
                            self.assertFalse(pcs and n[1] % 12 not in pcs and any((n[1] - c) % 12 in (1, 11) for c in pcs), (g, i, p, n))


class NothingJumpsOut(unittest.TestCase):
    """The snare rolls were 6 dB over the beat and faster than hands go; a scratch shouted over the snare."""
    def test_a_roll_is_played_by_hands(self):
        beat = 0.7
        roll = [(10 + i * beat / 16, "snare", 0.35 + 0.07 * i) for i in range(8)]
        out = C._hand_rolls(roll + [(10.0, "kick", 0.9), (4.0, "snare", 1.0)], beat)
        sn = [d for d in out if d[1] == "snare" and d[0] > 9]
        self.assertGreaterEqual(min(b[0] - a[0] for a, b in zip(sn, sn[1:])), 0.067)
        self.assertLessEqual(sum(d[2] ** 2 for d in sn), 1.0)
        self.assertAlmostEqual(sn[-1][0], roll[-1][0])
        self.assertIn((4.0, "snare", 1.0), out)
        self.assertIn((10.0, "kick", 0.9), out)

    def test_one_loud_moment_is_held_the_rest_untouched(self):
        import numpy as np
        r = np.random.default_rng(1)
        x = (r.standard_normal((C.SR * 20, 2)) * 0.05).astype(np.float32)
        self.assertIsNone(C._no_bursts(x))
        x[C.SR * 10: C.SR * 10 + C.SR // 2] *= 4
        g = C._no_bursts(x)
        self.assertLess(float(g[int(C.SR * 10.25), 0]), 0.5)
        self.assertGreater(float(g[C.SR * 5, 0]), 0.99)
        self.assertGreater(float(g[C.SR * 15, 0]), 0.99)


class HisMixerCounts(unittest.TestCase):
    PLAYED = ("voice", "swing", "drums", "melody", "chords", "scale", "player", "skips", "hook_drop", "hat_rolls", "groove")

    def test_every_option_changes_what_is_played(self):
        for g in ("trap", "boom bap"):
            for k in self.PLAYED:
                if g == "boom bap" and k in ("hat_rolls",):
                    continue
                kinds = {key(make(g, sd, {k: o}))for o in C.FEEL_OPTS[k] for sd in (7,)} | {key(make(g, 8, {k: o})) for o in C.FEEL_OPTS[k]}
                self.assertGreaterEqual(len(kinds), 3, (g, k))              # two seeds: more than just the two beats

    def test_slides_count_for_a_bass_guitar_too(self):
        n = {o: sum(1 for sd in range(6) for x in make("boom bap", sd, {"slides": o}).notes["bass"] if len(x) > 4 and x[4] is not None) for o in ("none", "few", "many")}
        self.assertEqual(n["none"], 0)
        self.assertLess(n["few"], n["many"])
        self.assertGreater(n["few"], 0)

    def test_room_for_a_voice(self):
        n = {o: sum(len(make("r&b", sd, {"voice": o}).notes["lead"]) for sd in range(8)) for o in C.FEEL_OPTS["voice"]}
        self.assertGreater(n["off"], n["less"])
        self.assertGreater(n["less"], n["more"])

    def test_timekeeper(self):
        for o in C.FEEL_OPTS["keeper"]:
            import timekeeper as TK
            for sd in range(3):
                self.assertIn(make("trap", sd, {"keeper": o}).design["hat_kind"], TK.HIS[o])

    def test_strict_and_no_rolls_mean_it(self):
        for sd in range(6):
            for f in ({"hat_rolls": "off"}, {"drums": "strict"}):
                S = make("trap", sd, f)
                h = sorted(d[0] for d in S.drums if d[1] == "hat")
                self.assertFalse([1 for a, b in zip(h, h[1:]) if b - a < S.bar_s / 16 * 0.7], (sd, f))

    def test_a_named_instrument_plays_every_time(self):
        for part, inst in (("lead", "organ"), ("chords", "rhodes"), ("counter", "flute"), ("bass", "moog_bass")):
            if inst not in AV:
                continue
            for g in ("trap", "lo-fi", "r&b"):
                for sd in range(4):
                    S = make(g, sd, prefs={"inst": {part: {inst: 100}}})
                    self.assertIn(inst, set(S.inst.values()), (g, sd, part, inst))

    def test_a_swapped_instrument_keeps_the_melody(self):
        S = make("rage", 5)
        S.notes["lead"] = [(i * 0.5, 65 + (i % 11), 0.4, 0.8) for i in range(40)]
        S.design.setdefault("oct", {})["lead"] = 0
        S.inst["lead"] = "tuba"
        self.assertEqual(C.fit_swap(S, "lead"), -24)
        self.assertEqual([n[1] for n in S.notes["lead"]], [65 + (i % 11) - 24 for i in range(40)])
        self.assertEqual(C.fit_swap(S, "lead"), 0)                            # already where it plays

    def test_an_extreme_mix_is_said(self):
        S = make("trap", 5)
        self.assertEqual(C.extreme_mix(S), [])
        S.notes["lead"] = S.notes.get("lead") or [(1.0, 70, 0.5, 0.8)]
        S.mix_edit = {"volume": {"lead": 12, "snare": -30}}
        t = " ".join(C.extreme_mix(S))
        self.assertIn("lead far above", t)
        self.assertIn("snare can hardly", t)


class NoHooks(unittest.TestCase):
    """23 Dec: "a youtuber dont want hooks and maybe max duration" - 5 minutes without a hook were one verse and a 4-minute bridge."""
    def test_long_music_without_hooks_keeps_going(self):
        for g in ("lo-fi", "trap", "pop"):
            for rules in ({}, {"bridge": False}, {"intro": False, "outro": False, "bridge": False, "verse_bars": 16}):
                for L in (120, 300):
                    S = make(g, 5, prefs={"rules": dict(rules, hooks=0, length=L)}) if L == 120 else \
                        C.compose(g, None, None, 5, "", None, float(L), AV, prefs={"rules": dict(rules, hooks=0, length=L)}, recent=[])
                    names = [n.rstrip("0123456789") for n, _, _ in S.sections]
                    self.assertNotIn("hook", names)
                    self.assertAlmostEqual(S.n_bars * S.bar_s, L, delta=60 if "verse_bars" in rules else 12)   # (his verse length stays exact)
                    for n, _, k in S.sections:
                        if not n.startswith("verse"):
                            self.assertLessEqual(k * S.bar_s, 25, (g, rules, L, S.sections))
                    self.assertGreaterEqual(names.count("verse"), 2)
                    if "bridge" in rules:
                        self.assertNotIn("bridge", names)

    def test_the_named_instrument_plays_without_a_hook(self):
        for g in ("lo-fi", "trap", "r&b"):
            for sd in range(5):
                S = C.compose(g, None, None, sd + 1, "electric piano, nylon guitar, chill", None, 210.0, AV, prefs={"rules": {"hooks": 0}}, recent=[])
                for w in ("epiano", "nylon_guitar"):
                    self.assertTrue(any(S.notes.get(p) for p, i in S.inst.items() if i == w), (g, sd, w, S.inst))

    def test_an_older_beat_keeps_its_form(self):
        old = C.compose("lo-fi", None, None, 5, "", None, 300.0, AV, prefs={"rules": {"hooks": 0, "length": 300}}, recent=[], variety=18)
        self.assertEqual([n.rstrip("0123456789") for n, _, _ in old.sections], ["intro", "verse", "bridge", "outro"])


class HatsOfTheSlowerGenres(unittest.TestCase):
    """Version 41: boom bap, hip hop, lo-fi and neo soul ride plain eighths. The strokes between them, and hip hop's rolls, belong to a trap hand."""

    def hats(self, genre, seed, version, style="", feel=None):
        import composer as C
        S = C.compose(genre, None, None, seed, "", None, 100.0, None, prefs={"feel": feel or {}}, recent=[], variety=version, style=style)
        return S, sum(d[1] in ("hat", "ohat") for d in S.drums) / S.n_bars

    def test_fewer_hats_than_before(self):
        for genre, style in (("boom bap", ""), ("hip hop", ""), ("lo-fi", ""), ("r&b", "neo soul")):
            old = [self.hats(genre, s, 40, style)[1] for s in range(5, 13)]
            new = [self.hats(genre, s, 41, style)[1] for s in range(5, 13)]
            self.assertLess(sum(new), sum(old), genre + " " + style)

    def test_no_rolls_in_hip_hop_unless_chosen(self):
        for s in range(5, 11):
            self.assertFalse(self.hats("hip hop", s, 41)[0].design["groove"]["rolls"])
            self.assertTrue(self.hats("hip hop", s, 41, feel={"hat_rolls": "on"})[0].design["groove"]["rolls"])


if __name__ == "__main__":
    unittest.main()
