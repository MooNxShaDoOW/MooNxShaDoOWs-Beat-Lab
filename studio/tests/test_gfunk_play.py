"""25 Dec, version 41: a g-funk beat is written like g-funk (gfunk_play.py) - the bass figure, the lead, its place, the room under a voice."""
import json
import os
import statistics
import sys
import unittest

import _setup  # noqa: F401
import composer as C
import gfunk as GF
import gfunk_play as GP
import instrument_book as IB

ALL = set(IB.BOOK) | {"gfunk_whistle", "talkbox", "moog_bass", "fm_bass"}
MEL = ("chords", "lead", "counter", "arp", "double", "pad")


def beat(seed, variety=41, words="", prefs=None, recent=(), genre="g-funk", **kw):
    return C.compose(genre, None, None, seed, words, None, 200.0, ALL, prefs=prefs or {}, recent=list(recent), variety=variety, **kw)


def entry(S):
    return {"bpm": S.bpm, "key": S.key, "inst": dict(S.inst), "bass": S.inst["bass"], "design": json.loads(json.dumps({"bass_riff": S.design.get("bass_riff"), "tune": S.design.get("tune")}))}


def inside(S, p, b0, nb):
    return [n for n in S.notes.get(p) or [] if b0 * S.bar_s - .03 <= n[0] < (b0 + nb) * S.bar_s - .03]


class GfunkPlay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beats = [beat(i * 37 + 4) for i in range(24)]

    def test_the_bass_says_one_figure_and_rests(self):
        for S in self.beats:
            f, T = S.design["bass_riff"], S.bar_s
            for b in f["bars"]:
                self.assertEqual(b[0][0], 0)
                self.assertEqual(b[0][2], "R")
                self.assertGreaterEqual(GP._rest(b), 4)                       # a beat of silence
            self.assertNotEqual(*[[x[:3] for x in b] for b in f["bars"]])
            B, n, sound, same = S.notes["bass"], 0, 0.0, []
            for name, b0, nb in S.sections:
                for b in range(b0, b0 + nb):
                    g = inside(S, "bass", b, 1)
                    if name.startswith("verse") and b < b0 + nb - 2 and g:    # (a drop leaves a bar out)
                        want = [x[0] for x in f["bars"][(b - b0) % 2]]
                        at = [round((x[0] / T - b) * 16) for x in sorted(g)]
                        self.assertLessEqual(set(at), set(want), (S.seed, name, b))
                        same.append(at == want)
                    if g:
                        n, sound = n + 1, sound + sum(x[2] for x in g)
            self.assertGreater(sum(same), .85 * len(same))
            self.assertTrue(3 <= len(B) / n <= 6, len(B) / n)
            self.assertTrue(GF.BASS_SOUNDS[0] <= sound / n / T <= GF.BASS_SOUNDS[1], sound / n / T)
            for x in B:
                deg, sc = S.chords[min(int((x[0] + .03) / T), S.n_bars - 1)]
                self.assertIn((x[1] - S.tonic) % 12, {q % 12 for q in sc})
                self.assertTrue(28 <= x[1] <= 55, x[1])

    def test_the_figure_fits_every_chord(self):
        f = {"bars": [[[0, 1, "R", .9], [4, 1, "5", .7], [8, 1, "8", .7], [12, 1, "7", .7]], [[0, 1, "R", .9]]], "more": None}
        dorian = C.SCALES["dorian"]
        for deg, want in ((0, (0, 7, 12, 10)), (3, (0, 7, 12, 10)), (6, (0, 7, 12, 11))):   # i7, IV7, VIImaj7
            g = GP.bass_bar(f, 0, False, dorian, deg, (9 + dorian[deg]) % 12)
            self.assertEqual(tuple(x[2] - g[0][2] for x in g), want)
            self.assertEqual(g[0][2] % 12, (9 + dorian[deg]) % 12)

    def test_no_two_beats_share_a_figure(self):
        last, seen, leads = [], [], []
        for i in range(24):
            S = beat(i * 13 + 2, recent=last[:6])
            last.insert(0, entry(S))
            seen.append(json.dumps(S.design["bass_riff"]["bars"]))
            leads.append(S.inst["lead"])
        self.assertEqual(len(set(seen)), 24)
        self.assertEqual(set(leads), set(GF.LEADS))
        self.assertTrue(7 <= leads.count("gfunk_whistle") <= 17, leads)

    def test_the_lead_and_who_is_beside_it(self):
        for S in self.beats:
            self.assertIn(S.inst["lead"], GF.LEADS)
            for p in ("counter", "double", "arp", "pad"):
                if S.notes.get(p):
                    self.assertIn(S.inst[p], tuple(GP.VOICES) if p == "counter" and S.design.get("voices") else GP.WARM[p])

    def test_the_tune_lies_where_it_is_sung(self):
        for S in self.beats:
            (m0, m1), (lo, hi) = GP.PLACE[S.inst["lead"]]
            ms = [n[1] for n in S.notes["lead"]]
            self.assertEqual(S.design["oct"]["lead"], 0)
            self.assertTrue(m0 <= statistics.median(ms) <= m1, (S.seed, S.inst["lead"], statistics.median(ms)))
            self.assertTrue(lo <= min(ms) and max(ms) <= hi, (S.seed, S.inst["lead"], min(ms), max(ms)))

    def test_a_note_that_sticks_out_goes_to_a_near_one(self):
        S = beat(4)
        S.inst["lead"] = "gfunk_whistle"
        S.notes["lead"] = [(i * .5, m, .4, .6) for i, m in enumerate((74, 76, 79, 81, 91, 79, 76, 74, 76, 79))]
        GP.keep_place(S)
        ms = [n[1] for n in S.notes["lead"]]
        self.assertEqual(ms[:4], [74, 76, 79, 81])
        self.assertTrue(84 <= ms[4] <= 89, ms)

    def test_its_notes_lean_into_each_other_and_leave_the_singer_alone(self):
        for S in self.beats:
            L, beat_, (way, a, b) = sorted(S.notes["lead"]), S.bar_s / 4, C._voice_window(S.feel, S.seed)
            gaps = [y[0] - x[0] - x[2] for x, y in zip(L, L[1:])]
            self.assertFalse([g for g in gaps if .045 < g < GP.JOIN - .02], S.seed)   # (a hook's copy may leave 40 ms at its edge)
            self.assertLess(max(-g for g in gaps), .1)
            for name, b0, nb in S.sections:
                if name.startswith(("hook", "verse")):
                    for n in inside(S, "lead", b0, nb):
                        x = (n[0] / S.bar_s - b0 + .015) / 2
                        self.assertTrue(a - .03 <= x % 1 <= b + .03)
                        self.assertLessEqual(n[0] + n[2], (b0 + 2 * (int(x) + b)) * S.bar_s + .05)

    def test_room_under_the_voice(self):
        for S in self.beats:
            on = lambda a, n: sum(bool(inside(S, p, a, n)) for p in MEL)
            v = [on(a, min(4, b0 + nb - a)) for k, b0, nb in S.sections if k.startswith("verse") for a in range(b0, b0 + nb, 4)]
            h = [on(b0, nb) for k, b0, nb in S.sections if k.startswith("hook")]
            self.assertLessEqual(max(v), GF.VERSE_PARTS)
            self.assertGreater(min(h), statistics.mean(v))
            for k, b0, nb in S.sections:
                if k.startswith("verse"):
                    for a in range(b0, b0 + nb, 4):
                        self.assertFalse(inside(S, "lead", a, min(2, b0 + nb - a)))

    def test_the_hook_is_the_same_hook(self):
        for S in self.beats:
            H = [(b0, nb) for k, b0, nb in S.sections if k.startswith("hook")]
            see = lambda b0, n: {p: [(round(x[0] - b0 * S.bar_s, 3), x[1], round(x[2], 3)) for x in sorted(inside(S, p, b0, n))] for p in S.notes}
            for b0, nb in H[1:]:
                n = min(nb, H[0][1])
                self.assertEqual(see(H[0][0], n), see(b0, n))

    def test_his_choices_win(self):
        S = beat(11, words="trumpet and piano")
        self.assertEqual((S.inst["lead"], S.inst["chords"]), ("trumpet", "piano"))
        self.assertEqual(beat(11, prefs={"inst": {"lead": {"flute": 100}}}).inst["lead"], "flute")
        self.assertEqual(beat(12, words="talk box lead").inst["lead"], "talkbox")
        self.assertEqual(beat(12, prefs={"inst": {"bass": {"upright_bass": 100}}}).inst["bass"], "upright_bass")
        for i in range(12):
            self.assertNotEqual(beat(i, prefs={"inst": {"lead": {"gfunk_whistle": 0}}}).inst["lead"], "gfunk_whistle")

    def test_an_808_he_asked_for_plays_as_an_808(self):
        S = beat(9, prefs={"inst": {"bass": {"808": 100}}})
        self.assertEqual(S.inst["bass"], "808")
        self.assertNotIn("bass_riff", S.design)
        self.assertNotIn("own_bass", S.design)

    def test_the_intro_has_the_lead(self):
        for S in self.beats:
            self.assertEqual(bool(inside(S, "lead", 0, S.sections[0][2])), S.design["lead_plan"]["role"] != "saved", S.seed)

    def test_the_lead_comes_in_for_a_reason_and_leaves_again(self):
        for S in self.beats:
            p, T = S.design["lead_plan"], S.bar_s
            at = [[n for n in S.notes["lead"] if x[1] * T - .05 <= n[0] < (x[1] + x[2]) * T - .05] for x in p["at"]]
            self.assertEqual(sum(map(len, at)), len(S.notes["lead"]))         # nothing that isn't planned
            self.assertGreaterEqual(min(map(len, at)), 2)                     # never one lonely note
            self.assertTrue({x[3] for x in p["at"]} <= set(GP.WHY))
            self.assertTrue(.1 < p["share"] < GP.SHARE[1], (S.seed, p["share"]))
            self.assertGreaterEqual(p["returns"], 1)
            hooks = [k for k, _, _ in S.sections if k.startswith("hook")]
            self.assertTrue(set(hooks) <= {x[0] for x in p["at"]})
            free = 0
            for k, b0, nb in S.sections:
                if k.startswith("verse"):
                    on = [b0 - 1] + [b for b in range(b0, b0 + nb) if inside(S, "lead", b, 1)] + [b0 + nb]
                    free = max(free, max(b - a - 1 for a, b in zip(on, on[1:])))
                    for a in range(b0, b0 + nb, 4):
                        self.assertLessEqual(sum(x[3] == "answer" and a <= x[1] < a + 4 for x in p["at"]), 1)
            self.assertGreaterEqual(free, GP.FREE - 1, S.seed)
            self.assertIn("returns", GP.say(S))

    def test_an_answer_is_the_same_figure_when_it_returns(self):
        seen = 0
        for S in self.beats:
            A = [sorted(inside(S, "lead", x[1], x[2])) for x in S.design["lead_plan"]["at"] if x[3] == "answer"]
            if len(A) > 1 and not S.design["lead_plan"]["flick"]:
                b0 = [x[1] for x in S.design["lead_plan"]["at"] if x[3] == "answer"]
                w = [[round((n[0] / S.bar_s - b) * 16) for n in g] for g, b in zip(A, b0)]
                self.assertTrue(all(x == w[0] for x in w), S.seed)
                seen += 1
        self.assertGreater(seen, 2)

    def test_plans_differ(self):
        last, plans = [], []
        for i in range(16):
            S = beat(i * 19 + 3, recent=last[:6])
            e = entry(S)
            e["design"]["lead_plan"] = json.loads(json.dumps(S.design["lead_plan"]))
            last.insert(0, e)
            plans.append({k: v for k, v in S.design["lead_plan"].items() if k in ("role", "opens", "late", "every", "since", "words", "bridge", "closes")})
        for i, x in enumerate(plans):
            self.assertNotIn(x, plans[max(0, i - 4):i])

    def test_his_mixer_and_short_songs_do_not_break_it(self):
        for feel in ({"voice": "off"}, {"melody": "busy"}, {"melody": "sparse", "chords": "simple"}, {"drums": "strict"}, {"slides": "many"}, {"hook_drop": "off"}):
            S = beat(21, prefs={"feel": feel})
            lo, hi = GP.PLACE[S.inst["lead"]][1]
            self.assertTrue(all(lo <= n[1] <= hi for n in S.notes["lead"]), feel)
        self.assertTrue(beat(21, prefs={"rules": {"hooks": 0}}).notes["lead"])
        self.assertTrue(beat(21, alt=2).notes["lead"])

    def test_only_from_version_41_and_only_g_funk(self):
        for kw in (dict(variety=40), dict(genre="boom bap"), dict(genre="r&b"), dict(style="modern west coast", genre="hip hop")):
            S = beat(7, **kw)
            self.assertFalse(S.gf)
            self.assertNotIn("bass_riff", S.design)

    def test_version_43_plays_plain_eighths_on_few_chords(self):
        """The hats of real g-funk are eighths with a 16th now and then, and no loop has four chords."""
        def between(S):
            at = [round((t / S.bar_s % 1) * 16) % 16 for t, p, _ in S.drums if p in ("hat", "ohat")]
            return sum(q % 2 for q in at) / len(at)
        old, new = [[beat(sd, v) for sd in range(300, 312)] for v in (42, 43)]
        self.assertLess(sum(map(between, new)), .5 * sum(map(between, old)))
        self.assertGreater(max(map(between, new)), .05)                       # (now and then, not never)
        for S in new:
            self.assertLessEqual(len(set(S.design["loop"].split())), 3)

    def test_the_same_seed_is_the_same_beat(self):
        a, b = beat(5), beat(5)
        self.assertEqual((a.notes, a.drums, a.inst), (b.notes, b.drums, b.inst))
        for s in range(8):
            a, b = beat(s), beat(s, alt=9)                                    # a new take: the same band, another tune
            self.assertEqual((a.inst, a.sections, a.chords), (b.inst, b.sections, b.chords))
            self.assertNotEqual(a.notes["lead"], b.notes["lead"])


class OneDrummer(unittest.TestCase):
    def test_two_hands_and_a_figure_that_stays(self):
        import composer as C
        import instruments as I
        for sd in range(1, 9):
            S = C.compose("g-funk", None, None, sd * 91, "", None, 160.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[], variety=41)
            D = sorted(S.drums)
            for i, (t, _, _) in enumerate(D):
                P = {("snare" if p == "clap" else p) for x, p, _ in D[i:i + 8] if x - t < .015} & {"snare", "hat", "ohat", "rim", "perc", "crash"}
                self.assertLessEqual(len(P), 2, (sd, t, P))
            if S.design.get("figure"):
                self.assertNotEqual(S.design.get("hook_sound"), "arp")
                b0 = next(b for n, b, _ in S.sections if n == "hook1")
                self.assertTrue([n for n in S.notes["arp"] if b0 * S.bar_s - .05 <= n[0] < (b0 + 2) * S.bar_s], sd)   # it doesn't stop just as the hook starts


class TheBand(unittest.TestCase):
    """A small funk band: one small figure with a hole in it, over keys that ring or hold, and a synth bass with its own knobs."""

    def test_the_figure_has_holes_and_differs(self):
        last = []
        for seed in range(40):
            for x in GP.FIGURE:
                f = GP.figure(seed, x)
                for b in f["bars"]:
                    on = [q[0] for q in b]
                    self.assertGreaterEqual(max(z - a for a, z in zip(on, on[1:] + [on[0] + 16])), 4)
                    self.assertTrue(3 <= len(b) <= 7)
            f = GP.figure(seed, "clavinet", None, last[:5])
            self.assertTrue(all(GP._like(f, q) < .8 for q in last[:5]))
            last.insert(0, f)

    def test_the_bass_is_set_differently_every_time(self):
        last = []
        for seed in range(30):
            p = GP.bass_patch(seed, last)
            self.assertNotIn(p["name"], [x["name"] for x in last[:3]])
            last.insert(0, p)
        self.assertEqual(len({str(x) for x in last}), 30)


class AnswersAndLicks(unittest.TestCase):
    """Voices in the hook, a lick that ends eight bars, long verses that grow (version 41)."""

    @classmethod
    def setUpClass(cls):
        import instruments as I
        av, rec, cls.B = set(I.SPECS) | set(I.SYNTHS), [], []
        for i in range(16):
            S = C.compose("g-funk", None, None, i * 31 + 3, "", None, 190.0, av, prefs={}, recent=rec[:6], variety=41)
            rec.insert(0, {"prog": S.prog, "bpm": S.bpm, "key": S.key, "inst": dict(S.inst), "design": dict(S.design)})
            cls.B.append(S)

    def test_voices_answer_and_never_talk_over_the_lead(self):
        got = [S for S in self.B if (S.design.get("voices") or {}).get("on")]
        self.assertTrue(3 <= len(got) <= 13, len(got))                        # an idea of some beats, not of all
        for S in got:
            hooks = [(b * S.bar_s, (b + n) * S.bar_s) for k, b, n in S.sections if k.startswith("hook")]
            for n in S.notes["counter"]:
                self.assertTrue(any(a - .05 <= n[0] < z for a, z in hooks))
                self.assertFalse(any(x[0] < n[0] + n[2] - .02 and x[0] + x[2] > n[0] + .02 for x in S.notes["lead"]), n)
                self.assertTrue(50 <= n[1] <= 76, n)
            self.assertNotIn("choir", S.inst["counter"])

    def test_licks_leave_the_lead_alone(self):
        got = [S for S in self.B if S.design.get("lick")]
        self.assertGreaterEqual(len(got), 6)
        self.assertGreaterEqual(len({str(S.design["lick"]) for S in got}), .8 * len(got))   # every beat its own

    def test_no_long_verse_stays_the_same(self):
        flat = 0
        for S in self.B:
            on = lambda p, b: any(b * S.bar_s - .03 <= n[0] < (b + 1) * S.bar_s - .03 or n[0] < b * S.bar_s and n[0] + n[2] > b * S.bar_s + .1 for n in S.notes.get(p) or [])
            for k, b0, nb in S.sections:
                if k.startswith("verse") and nb >= 12:
                    x = [{p for p in ("chords", "counter", "arp", "double", "pad") if sum(on(p, b) for b in range(a, min(a + 4, b0 + nb))) >= 2} for a in range(b0, b0 + nb, 4)]
                    sung = any(b0 * S.bar_s <= n[0] < (b0 + nb) * S.bar_s for n in S.notes["lead"])   # (with the lead's answers it is three parts: all a voice leaves room for)
                    flat += len(x[0]) + sung <= 2 and all(y == x[0] for y in x)
        self.assertLessEqual(flat, 1)

    def test_a_beat_made_before_has_none(self):
        import instruments as I
        S = C.compose("g-funk", None, None, 96, "", None, 190.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[], variety=40)
        self.assertFalse(S.design.get("voices") or S.design.get("lick"))


if __name__ == "__main__":
    unittest.main()
