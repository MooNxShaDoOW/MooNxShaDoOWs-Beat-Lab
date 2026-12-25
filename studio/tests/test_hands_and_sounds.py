"""Version 41: how the hands play (keys.py) and what a sound does at its end - and that nothing changes for a beat made before."""
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import maker_808 as M8  # noqa: E402
import styles as ST  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)
SR = C.SR
JOBS = [("trap", ""), ("drill", ""), ("boom bap", ""), ("hip hop", ""), ("r&b", ""), ("lo-fi", ""), ("pop", ""), ("phonk", ""), ("plugg", ""), ("rage", ""),
        ("r&b", "neo soul"), ("pop", "house"), ("boom bap", "jazz rap"), ("trap", "detroit")]
_MADE = {}


def beats():
    if not _MADE:
        for g, st in JOBS:
            for i in (3, 34):
                _MADE[g, st, i] = C.compose(g, None, None, i, "", None, 160.0, AV, prefs={}, recent=[], variety=41, **({"style": st} if st else {}))
    return _MADE


def loud(x):
    return 20 * np.log10(np.sqrt(np.mean(np.asarray(x, float) ** 2)) + 1e-9)


def pitch(x, a, b):
    y = x[int(a * SR):int(b * SR)]
    F, f = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR)
    k = (f > 25) & (f < 200)
    return 69 + 12 * np.log2(f[k][F[k].argmax()] / 440)


class Hands(unittest.TestCase):
    def test_the_styles_exist(self):
        for g, st in JOBS:
            self.assertTrue(not st or ST.STYLES[st]["parent"] == g, st)

    def test_no_mud(self):
        """Two notes of a chord part close together deep down is mud."""
        for k, S in beats().items():
            for p in ("chords", "pad", "double"):
                at = {}
                for n in S.notes.get(p) or []:
                    at.setdefault(round(n[0], 1), []).append(n[1])
                bad = sum(any(b - a < 5 and a < 45 for a, b in zip(sorted(m), sorted(m)[1:]) if b > a) for m in at.values())
                self.assertLessEqual(bad, .05 * max(1, len(at)) + 1, (k, p))

    def test_everything_can_be_played(self):
        for k, S in beats().items():
            for p, L in S.notes.items():
                self.assertTrue(all(n[2] > 0 and 0 < n[3] <= 1.6 and 12 <= n[1] <= 115 for n in L), (k, p))
                self.assertTrue(all(-.05 <= n[0] < S.n_bars * S.bar_s + .5 for n in L), (k, p))

    def test_hooks_are_the_same(self):
        for k, S in beats().items():
            H = [(b, nb) for n, b, nb in S.sections if n.startswith("hook")]
            if len(H) < 2:
                continue
            for p in ("lead", "chords", "bass"):
                T = S.bar_s
                w = [sorted((round((n[0] - b * T) / T * 16), n[1]) for n in S.notes.get(p) or [] if b * T - .01 <= n[0] < (b + min(nb, H[0][1]) - 1) * T - .05) for b, nb in H]
                self.assertEqual(w[0], w[1], (k, p))


class Sounds(unittest.TestCase):
    def test_a_slide_arrives(self):
        """An 808 that slides to a note gets there and is still heard there."""
        S = types.SimpleNamespace(v41=True, remix=False, bar_s=2.0, inst={"bass": "808"}, notes={"bass": [(0.0, 33, 1.0, .9, 40), (1.0, 33, .5, .9, None)]})
        hold = C._holds(S)[0.0]
        for q in range(4):
            x = M8.note(M8.design("drill", q), 33, 1.0, .9, 40, hold)
            self.assertLess(abs(pitch(x, .8, .98) - 40), .4, q)
            self.assertGreater(loud(x[int(.8 * SR):int(.98 * SR)]) - loud(x[:int(.3 * SR)]), -14, q)

    def test_strokes_differ(self):
        """A light hand on a drum is short, an open tone rings."""
        r = np.random.default_rng(1)
        x = (r.standard_normal(SR) * np.exp(-np.arange(SR) / SR * 9)).astype(np.float32)
        end = lambda y: float(np.argmax(np.cumsum(np.square(y)) > .95 * np.sum(np.square(y)))) / SR
        self.assertLess(end(C._stroke(x, .2)), end(C._stroke(x, .5)) - .02)

    def test_a_fall_falls(self):
        y = np.repeat(np.sin(2 * np.pi * 440 * np.arange(SR) / SR)[:, None], 2, 1).astype(np.float32)
        f = C._articulate(y, {"fall": (3.0, .2)})
        self.assertLess(loud(f[-1500:]), loud(f[2000:20000]) - 10)

    def test_a_beat_made_before_stays(self):
        S = types.SimpleNamespace(v41=False, remix=False, bar_s=2.0, inst={"bass": "808"}, notes={"bass": [(0.0, 33, 1.0, .9, 40), (1.0, 33, .5, .9, None)]})
        self.assertFalse(C._holds(S))


class Memory(unittest.TestCase):
    def test_past_beats_leave_all_that_is_read(self):
        """The history keeps a part of a beat's design: with that part the next beat has to come out as it does with all of it."""
        import json
        for g, st in (("g-funk", ""), ("boom bap", ""), ("trap", ""), ("phonk", ""), ("drill", "uk drill"), ("pop", "house"), ("pop", "tech house"), ("r&b", "neo soul"), ("trap", "detroit")):
            full, few = [], []
            for i in range(4):
                A, B = (C.compose(g, None, None, i * 31 + 3, "", None, 160.0, AV, prefs={}, recent=r[:6], style=st, variety=41) for r in (full, json.loads(json.dumps(few))))
                self.assertEqual((A.inst, A.drums, A.notes), (B.inst, B.drums, B.notes), (g, st, i))
                row = {"prog": A.prog, "bpm": A.bpm, "key": A.key, "inst": dict(A.inst), "bass": A.inst.get("bass")}
                full.insert(0, dict(row, design=dict(A.design)))
                few.insert(0, dict(row, design={k: A.design.get(k) for k in C.REMEMBERED}))


class Counting(unittest.TestCase):
    def test_a_note_played_early_belongs_to_the_bar_it_opens(self):
        """A pad that comes in a hair before bar 8 is no extra part of the bars before it."""
        import team_room as TR
        S = C.compose("trap", None, None, 2, "", None, 180.0, AV, prefs={}, recent=[], variety=41)
        T, (_, b0, nb) = S.bar_s, next(x for x in S.sections if x[0].startswith("verse") and x[2] >= 16)
        S.sections = [x for x in S.sections if not x[0].startswith("verse")] + [("verse1", b0, 16)]
        for p in TR.MEL:
            S.notes[p] = [n for n in S.notes.get(p) or [] if not b0 * T - .1 <= n[0] < (b0 + 16) * T]
        S.notes["chords"] += [((b0 + b) * T, 60, T * .9, .5) for b in range(16)]
        S.notes["pad"] += [((b0 + 8 + b) * T - .02, 64, T * .9, .4) for b in range(8)]
        S.notes = {k: sorted(v) for k, v in S.notes.items()}
        self.assertAlmostEqual(TR.measure(S)["verse"], 1.5)

    def test_a_loud_hook_steps_back_in_every_genre(self):
        import inspect
        import numpy as np
        import trap_family as TF

        class S:
            bar_s, sections = 1.0, [("verse1", 0, 4), ("hook1", 4, 4)]
        x = np.random.default_rng(1).normal(0, .05, (8 * 8000, 2)).astype(np.float32)
        x[4 * 8000:] *= 10 ** (3 / 20)
        g = TF.hook_level(S, x, x * 0, x * 0, lambda y: y, 8000, 1.4)
        self.assertAlmostEqual(20 * np.log10(g[6 * 8000]), -1.6, delta=.2)
        self.assertEqual(g[2 * 8000], 1)
        S.sections = S.sections + [("hook2", 12, 4)]                          # only a part of the beat is made: the last hook is not there
        self.assertAlmostEqual(20 * np.log10(TF.hook_level(S, x, x * 0, x * 0, lambda y: y, 8000, 1.4)[6 * 8000]), -1.6, delta=.2)
        src = inspect.getsource(C.render)
        i = src.index("TF_.hook_level")
        self.assertIn('getattr(S, "v41", False)', src[i - 400:i])


if __name__ == "__main__":
    unittest.main()
