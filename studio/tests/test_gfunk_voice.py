"""25 Dec: from version 41 the g-funk whistle is one player on a mono synth (gfunk_voice.py).
Everything is measured on the sound itself."""
import os
import unittest

import _setup  # noqa: F401
import scipy.signal  # noqa: F401
import numpy as np

import composer as C
import gfunk
import gfunk_voice as G
import instruments as I

SR = G.SR
AV = set(I.SPECS) | set(I.SYNTHS)
KINDS = [dict(G.BASE, name=n, mix=list(m[0]), width=0.27 if n == "narrow pulse" else 0.48, side=0.0 if n in ("one saw", "soft") else 0.4) for n, m in G.BLENDS.items()]
B = 60 / 94                                                                    # eight bars, for comparing whistles
TUNE = [((t + 16 * k) * B, m, d * B * (1.02 if d < 2.5 else 1.0), 0.62 + 0.03 * (i % 3)) for k in (0, 1) for i, (t, m, d) in enumerate(
    [(0, 77, 1.5), (1.5, 79, .5), (2, 81, 1), (3, 77, 1), (4, 74, 2.6), (8, 77, 1), (9, 79, .5), (9.5, 81, .5), (10, 84, 2), (12, 81, 2.5)])]


def chain(n, first=1):
    """n beats in a row, each knowing the ones before it."""
    out = []
    for s in range(first, first + n):
        out.append(G.design(s, 0, [{"design": {"whistle": w}} for w in out[::-1][:6]]))
    return out


def sung(how, notes=TUNE):
    y = np.zeros(int((notes[-1][0] + 4) * SR))
    for t, x in G.play(notes, how):
        i = int(round(max(0.0, t) * SR))
        y[i:i + len(x)] += x[:, 0]
    return y


def beat(seed, variety=41):
    return C.compose("g-funk", None, None, seed, "", None, 200.0, AV, prefs={}, recent=[], variety=variety)


def heard(y, lo=430.0, hi=900.0):
    """The pitch that sounds (midi, per sample): the fundamental on its own, how fast its phase turns."""
    F, f = np.fft.fft(y), np.fft.fftfreq(len(y), 1 / SR)
    z = np.fft.ifft(np.where((f > lo) & (f < hi), F, 0))
    inst = np.diff(np.unwrap(np.angle(z))) * SR / (2 * np.pi)
    return 69 + 12 * np.log2(np.maximum(np.convolve(inst, np.ones(221) / 221, "same"), 1.0) / 440)


def level(y, ms=12):
    w = int(ms * SR / 1000)
    return 10 * np.log10(np.convolve(y ** 2, np.ones(w) / w, "same") + 1e-12)


class OnePlayer(unittest.TestCase):
    def test_a_joined_step_glides_and_settles(self):
        for how in KINDS:
            y = G.phrase([(0.0, 72, 0.4, 0.7), (0.4, 77, 0.4, 0.7)], how)
            p = heard(y)
            at = lambda s: p[int(s * SR)]
            self.assertLess(abs(at(0.38) - 72), 0.05)                          # the old note until the new one starts
            self.assertLess(at(0.405), 74.0)
            self.assertGreater(at(0.4 + 0.5 * how["glide_ms"] / 1000), 74.5)
            self.assertGreater(at(0.4 + how["glide_ms"] / 1000), 76.6)         # there after the glide time
            g = p[int(0.39 * SR):int(0.75 * SR)]
            self.assertLess(g.max(), 77.06)                                    # never past the new note, never below the old one
            self.assertGreater(g.min(), 71.94)
            self.assertGreater(np.diff(g[:int(how["glide_ms"] / 1000 * SR)][::200]).min(), -0.02)   # one way only

    def test_a_quick_flick_still_reaches_its_pitch(self):
        ns = [(0.0, 77, 0.6, 0.7), (0.6, 79, 0.065, 0.6), (0.665, 77, 0.065, 0.6), (0.73, 79, 0.065, 0.6), (0.795, 77, 0.6, 0.7)]
        for how in (dict(G.BASE, glide_ms=95.0), dict(G.BASE, glide_ms=45.0)):
            P = G.hand(ns, how)
            self.assertEqual(sum(x > 0 for x in P["lift"][1:]), sum(x > 0 for x in P["lift"][1:2]))   # the finger never lifts inside the flick
            p, at = G.pitch_curve(ns, how, int(1.6 * SR), dict(P, bend=None, fall=None, vib=[None] * 5))
            for i, m in ((1, 79), (2, 77), (3, 79)):
                self.assertLess(abs(p[at[i + 1] - 1] - m), 0.15)
            e = level(G.phrase(ns, how, P=G._plain(ns, how)))
            self.assertLess(np.ptp(e[int(0.5 * SR):int(0.95 * SR)]), 3.0)

    def test_a_note_after_a_rest_starts_on_its_pitch(self):
        out = list(G.play([(0.0, 72, 0.4, 0.7), (0.7, 77, 0.4, 0.7)], dict(KINDS[0], bend=0.0, fall=0.0)))
        self.assertEqual(len(out), 2)
        p = heard(out[1][1][:, 0].astype(float))
        self.assertLess(np.abs(p[int(0.015 * SR):int(0.35 * SR)] - 77).max(), 0.06)

    def test_no_new_attack_on_a_joined_note(self):
        for how in KINDS:
            y = G.phrase([(0.0, 72, 0.4, 0.6), (0.4, 77, 0.4, 0.8), (0.8, 74, 0.3, 0.5)], how)
            e = level(y)
            for t in (0.4, 0.8):
                here, near = e[int((t - 0.02) * SR):int((t + 0.06) * SR)], e[int((t - 0.1) * SR):int((t - 0.03) * SR)].mean()
                self.assertGreater(here.min(), near - 2.5, how["name"])
            self.assertLess(e[int(0.05 * SR):int(1.05 * SR)].max() - e[int(0.05 * SR):int(1.05 * SR)].min(), 6.0)

    def test_the_same_key_again_is_heard_but_the_voice_goes_on(self):
        e = level(G.phrase([(0.0, 76, 0.3, 0.7), (0.3, 76, 0.3, 0.7)], KINDS[0]))
        dip = e[int(0.2 * SR):int(0.26 * SR)].mean() - e[int(0.27 * SR):int(0.33 * SR)].min()
        self.assertTrue(1.0 < dip < 8.0, dip)

    def test_vibrato_only_on_held_notes_and_late(self):
        for how in KINDS:
            for v in (0.5, 0.6, 0.7, 0.8):
                p = heard(G.phrase([(0.0, 74, 1.8, v)], how)) - 74
                self.assertLess(np.abs(p[int(0.02 * SR):int(0.3 * SR)]).max(), 0.04)
                late = p[int(0.7 * SR):int(1.7 * SR)]
                self.assertTrue(0.085 < (late.max() - late.min()) / 2 < 0.18, (late.max() - late.min()) / 2)
                up = np.flatnonzero((late[:-1] < late.mean()) & (late[1:] >= late.mean()))
                up = up[np.insert(np.diff(up) > 0.1 * SR, 0, True)]
                self.assertTrue(4.8 < SR / np.diff(up).mean() < 6.0, SR / np.diff(up).mean())
            p = heard(G.phrase([(0.0, 74, 0.42, 0.7)], how)) - 74              # a short note stands still
            self.assertLess(np.abs(p[int(0.02 * SR):int(0.4 * SR)]).max(), 0.05)

    def test_warm_and_clean(self):
        for how in KINDS:
            for m in (69, 79, 89):
                y = G.phrase([(0.0, m, 1.0, 1.0)], how)
                F, f = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
                self.assertLess(10 * np.log10(F[f > 6000].sum() / F.sum()), -28, (how["name"], m))
                f0 = 440 * 2 ** ((m - 69) / 12)
                near = np.abs(f / f0 - np.round(f / f0)) * f0 < 0.02 * f + 12
                self.assertLess(10 * np.log10(F[~near].sum() / F.sum()), -50)  # nothing between the harmonics: no aliasing, no clicks
                self.assertGreater(10 * np.log10(F[f > 1.5 * f0].sum() / F.sum()), -22)   # and never a bare sine

    def test_as_loud_as_the_old_whistle(self):
        notes = [(0.0, 72, 0.3, 0.6), (0.31, 76, 0.2, 0.7), (0.52, 79, 0.6, 0.65), (1.6, 77, 0.2, 0.5), (2.2, 74, 0.8, 0.8)]
        for how in KINDS:
            a, b = np.zeros((4 * SR, 2), np.float32), np.zeros((4 * SR, 2), np.float32)
            for t, y in G.play(notes, how):
                self.assertEqual((y.ndim, y.shape[1], y.dtype), (2, 2, np.float32))
                C._place(a, y, t)
            old = I._Synth("gfunk_whistle")
            for t, m, d, v in notes:
                C._place(b, old.render(m, v, d), t)
            self.assertLess(abs(10 * np.log10(np.mean(a ** 2) / np.mean(b ** 2))), 1.0)

    def test_ends_and_starts_softly(self):
        for t, y in G.play([(0.0, 72, 0.3, 0.9), (0.38, 77, 0.3, 0.9)], KINDS[0]):
            self.assertLess(np.abs(y[[0, 1, -2, -1]]).max(), 0.01)

    def test_the_family(self):
        import json
        d = [G.design(s) for s in range(300)]
        self.assertEqual({x["name"] for x in d}, set(G.BLENDS))
        self.assertTrue(all(gfunk.GLIDE_MS[0] <= x["glide_ms"] <= gfunk.GLIDE_MS[1] and G.faithful(x) for x in d))
        self.assertEqual(G.design(7), G.design(7))
        self.assertNotEqual(G.design(7), G.design(7, 1))
        self.assertEqual(set(d[0]), set(G.BASE))                               # everything the sound needs is saved with the beat
        self.assertEqual(json.loads(json.dumps(d[0])), d[0])
        self.assertTrue(all(isinstance(G.say(x), str) for x in d[:9]))

    def test_a_doubled_melody_is_a_second_line(self):
        tune = [(0.0, 72, 0.41, 0.7), (0.4, 77, 0.41, 0.6), (0.8, 74, 0.5, 0.7)]
        quiet = [(t + 0.004, m + 12, d, v * 0.42) for t, m, d, v in tune]
        both = sorted(tune + quiet)
        self.assertEqual([[n[1] for n in x] for x in G.lines(both)], [[72, 77, 74], [84, 89, 86]])
        out, alone = list(G.play(both, KINDS[0])), list(G.play(tune, KINDS[0]))
        self.assertEqual((len(out), len(alone)), (2, 1))                       # two voices, each one breath
        self.assertTrue(np.array_equal(out[0][1], alone[0][1]))                # the tune itself is untouched
        self.assertLess(np.sqrt(np.mean(out[1][1] ** 2)), 0.6 * np.sqrt(np.mean(out[0][1] ** 2)))
        self.assertEqual(G.octave(both), 0)

    def test_overlapping_notes_and_his_short_notes(self):
        self.assertEqual([len(p) for p in G.phrases([(0.0, 72, 2.0, 0.7), (0.5, 76, 0.4, 0.7), (1.5, 74, 0.3, 0.7)])], [2, 1])
        self.assertEqual(len(list(G.play([(i * 0.4, 72 + i, 0.41, 0.7) for i in range(4)], KINDS[0], length=0.72))), 4)

    def test_the_whole_part_moves_never_one_note(self):
        notes = [(i * 0.5, m, 0.3, 0.6) for i, m in enumerate((88, 91, 95, 93, 86))]
        self.assertEqual(G.octave(notes), -12)
        self.assertEqual(G.octave([(0, m, 1, 1) for m in (72, 79, 84)]), 0)
        self.assertEqual(G.octave([(i, m, 1, 1) for i, m in enumerate((67, 72, 89))]), 0)   # what lies right stays exactly there


class EveryBeatItsOwn(unittest.TestCase):
    """Each beat has a whistle of its own, and every one of them is a g-funk whistle."""
    @classmethod
    def setUpClass(cls):
        cls.row = chain(24)

    def test_neighbours_differ_and_all_stay_g_funk(self):
        d = [G.distance(a, b) for a, b in zip(self.row, self.row[1:])]
        self.assertGreater(min(d), 3.0)                                        # (1 = just noticeable)
        blind = np.median([G.distance(G.design(s), G.design(s + 1)) for s in range(100, 160)])
        self.assertGreater(np.median(d), blind)                                # knowing the last beats helps
        self.assertTrue(all(a["name"] != b["name"] for a, b in zip(self.row, self.row[1:])))
        self.assertGreaterEqual(len({x["name"] for x in self.row}), 5)
        self.assertLessEqual(sum(x["sub"] > 0 for x in self.row), 8)
        self.assertTrue(all(G.faithful(x) for x in self.row))

    def test_in_the_sound_too(self):
        cen, rms, hs = [], [], []
        for how in self.row[:12]:
            y = sung(how)
            F, f = np.abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / SR)
            cen.append((F * f).sum() / F.sum())
            rms.append(10 * np.log10(np.mean(y ** 2)))
            self.assertLess(10 * np.log10(F[f > 6000].sum() / F.sum()), -28)
            one = G.phrase([(0.0, 77, 1.5, 0.7)], how)[int(0.4 * SR):int(1.4 * SR)]
            F, f = np.abs(np.fft.rfft(one * np.hanning(len(one)))) ** 2, np.fft.rfftfreq(len(one), 1 / SR)
            e = [F[np.abs(f - k * 698.46) < 40].sum() for k in range(1, 6)]
            hs.append([max(-40.0, 10 * np.log10(x / e[0])) for x in e[1:]])
            self.assertTrue(-17 < 10 * np.log10(sum(e[1:]) / e[0]) < -1, how["name"])   # never a bare sine, the note itself always on top
        self.assertLess(np.ptp(rms), 0.5)                                      # equally loud
        self.assertTrue(780 < min(cen) and max(cen) < 1500, (min(cen), max(cen)))
        self.assertGreater(max(cen) / min(cen), 1.15)
        self.assertGreater(min(np.sqrt(np.mean((np.array(a) - b) ** 2)) for a, b in zip(hs, hs[1:])), 2.5)   # dB, over harmonics 2-5


class AHumanHand(unittest.TestCase):
    def hands(self, n=150):
        for s in range(n):
            how = G.design(s)
            for run in G.phrases(TUNE):
                ns = [(x[0] - run[0][0],) + x[1:] for x in run]
                yield ns, how, G.hand(ns, how)

    def test_a_person_plays(self):
        late, lifted, joins, bends, falls, n = [], 0, 0, 0, 0, 0
        for ns, how, P in self.hands():
            late += P["late"]
            lifted, joins, n = lifted + sum(x > 0 for x in P["lift"]), joins + len(ns) - 1, n + 1
            bends, falls = bends + bool(P["bend"]), falls + bool(P["fall"])
        self.assertTrue(0.0015 < np.mean(late) < 0.0045 and np.std(late) > 0.0008)   # a little behind, never even
        self.assertLessEqual(max(np.abs(late)), G.LATE_MAX)                    # and never away from the MIDI file
        self.assertTrue(0.04 < lifted / joins < 0.25, lifted / joins)          # most notes glide, some start anew
        self.assertTrue(0.03 < bends / n < 0.2 and 0.02 < falls / n < 0.15, (bends / n, falls / n))   # sparse

    def test_the_wheel_differs_on_every_held_note(self):
        P = G.hand([(i * 1.0, 74 + i, 1.02, 0.7) for i in range(8)], dict(G.BASE, hand=5))
        v = [x for x in P["vib"] if x]
        self.assertGreaterEqual(len(v), 5)
        self.assertEqual(len({round(x[0], 4) for x in v}), len(v))
        self.assertTrue(all(0.03 < x[0] <= 0.17 and 4.5 < x[1] < 6.3 and x[2] >= 0.2 for x in v))

    def test_the_same_phrase_later_is_played_the_same(self):
        how = G.design(3)
        twice = TUNE + [(t + 57.3, m, d, v) for t, m, d, v in TUNE]
        out = list(G.play(twice, how))
        h = len(out) // 2
        for (t, a), (u, b) in zip(out[:h - 1], out[h:]):                       # (the last phrase before the pause has more room to ring)
            self.assertLess(abs(u - t - 57.3), 1e-6)
            self.assertTrue(np.array_equal(a, b))

    def test_a_hook_is_a_fresh_breath(self):
        before = [(0.0, 79, 0.52, 0.6), (0.5, 76, 0.52, 0.6)]
        hook = [(1.0, 72, 0.52, 0.7), (1.5, 76, 0.52, 0.7), (2.0, 74, 0.8, 0.7)]
        a, b = list(G.play(before + hook, G.BASE, breaks=[0.97])), list(G.play(hook, G.BASE, breaks=[0.97]))
        self.assertEqual((len(a), len(b)), (2, 1))
        self.assertTrue(np.array_equal(a[1][1], b[0][1]))


class InTheBeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.whistle = next(S for S in (beat(s) for s in range(1, 60)) if S.inst.get("lead") == "gfunk_whistle")

    def test_no_second_slide(self):
        S = self.whistle
        self.assertFalse([a for a in (S.art.get("lead") or {}).values() if "glide" in a])
        self.assertIn(S.design["whistle"]["name"], G.BLENDS)
        old = next(S for S in (beat(s, 40) for s in range(1, 60)) if S.inst.get("lead") == "gfunk_whistle")
        self.assertTrue([a for a in (old.art.get("lead") or {}).values() if "glide" in a])
        self.assertNotIn("whistle", old.design)

    def test_every_hook_is_played_the_same(self):
        import copy
        S = copy.deepcopy(self.whistle)
        hooks = [(b0 * S.bar_s, nb) for n, b0, nb in S.sections if n.startswith("hook")]
        new = [x for t, nb in hooks for x in (t - 0.03, t + nb * S.bar_s - 0.03)]
        out = list(G.play(S.notes["lead"], S.design["whistle"], breaks=new))
        inside = lambda t, nb: [(u - t, y) for u, y in out if t - 0.035 <= u < t + nb * S.bar_s - 0.035]
        a, b = inside(*hooks[0]), inside(*hooks[1])
        n = min(len(a), len(b))
        self.assertGreater(n, 1)
        for (t, x), (u, y) in list(zip(a, b))[:n - 1]:                         # (what follows the hook decides how long its last note rings)
            self.assertLess(abs(t - u), 1e-6)
            self.assertTrue(np.array_equal(x, y))

    def test_the_next_beat_knows_this_whistle(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d, mock.patch.object(C, "HISTORY_FILE", os.path.join(d, "beat_history.json")):   # (never the studio's own memory)
            C.remember(self.whistle)
            last = C.recent_beats("g-funk", 1)[0]
        self.assertEqual(last["design"]["whistle"], self.whistle.design["whistle"])
        S = C.compose("g-funk", None, None, 977, "", None, 200.0, AV, prefs={"inst": {"lead": {"gfunk_whistle": 100}}}, recent=[last], variety=41)
        if S.inst.get("lead") == "gfunk_whistle":
            self.assertEqual(S.design["whistle"], G.design(977, 0, [last]))
            self.assertGreater(G.distance(S.design["whistle"], self.whistle.design["whistle"]), 3.0)

    def only_lead(self, S):
        S.notes = {"lead": [n for n in S.notes["lead"] if n[0] < 70], "bass": []}
        S.drums, S.duration = [], 70.0
        return C.render(S, os.path.join(os.environ["BEATLAB_DATA"], "none"), stems=True)

    def test_render_uses_it_and_repeats_itself(self):
        import copy
        S, calls, real = self.whistle, [], I._Synth.render
        I._Synth.render = lambda self_, *a, **k: calls.append(self_.name) or real(self_, *a, **k)
        try:
            a, b = self.only_lead(copy.deepcopy(S)), self.only_lead(copy.deepcopy(S))
        finally:
            I._Synth.render = real
        self.assertNotIn("gfunk_whistle", calls)
        self.assertGreater(np.abs(a["melody"]).max(), 0.01)
        self.assertTrue(np.array_equal(a["melody"], b["melody"]))
        self.assertTrue(a["parts"])

    def test_a_swapped_part_and_an_older_or_remixed_beat(self):
        import copy
        S = copy.deepcopy(self.whistle)                                       # a saved beat whose other lead was swapped for the whistle in the Mixer
        S.design.pop("whistle")
        S.notes["lead"] = [(1.0, 48, 0.5, 0.7), (1.0, 55, 0.5, 0.6), (1.0, 60, 0.5, 0.5), (1.5, 50, 0.5, 0.7)]
        S.art = {"lead": {1.0: {"cut": 0.2, "damp": True}}}
        oct0 = dict(S.design.get("oct") or {})
        self.assertGreater(np.abs(self.only_lead(S)["melody"]).max(), 0.01)
        self.assertEqual(oct0, S.design.get("oct") or {})                     # the height belongs to the writing side
        for change in (lambda s: setattr(s, "replay", None), lambda s: s.replay.update(variety=40), lambda s: setattr(s, "remix", True)):
            s = copy.deepcopy(self.whistle)
            change(s)
            self.assertFalse(C.gfunk_on(s))
            self.assertGreater(np.abs(self.only_lead(s)["melody"]).max(), 0.01)

    def test_the_talk_box_starts_clean_after_a_rest(self):
        import copy
        S = copy.deepcopy(self.whistle)
        S.inst["lead"] = "talkbox"
        S.notes["lead"] = [(1.0, 64, 0.3, 0.7), (1.3, 67, 0.3, 0.7), (2.5, 65, 0.3, 0.7)]
        S.art = {}
        seen, real = [], I._Synth.render
        I._Synth.render = lambda self_, *a, **k: seen.append(self_.last) or real(self_, *a, **k)
        try:
            self.only_lead(S)
        finally:
            I._Synth.render = real
        self.assertEqual([x is None for x in seen], [True, False, True])


if __name__ == "__main__":
    unittest.main()
