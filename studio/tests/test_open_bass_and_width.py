"""Version 43: the bass keeps its strings and its growl in the master, sides that stay in mono, width up high, long rubs, recordings in tune."""
import os
import re
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import _setup  # noqa: E402,F401
import numpy as np  # noqa: E402

import aims as A  # noqa: E402
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import studio_mcp as M  # noqa: E402

SR = C.SR
AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, style="", v=43):
    return C.compose(g, None, None, seed, "", None, 100.0, AV, prefs={}, recent=[], style=style, variety=v)


def fake(v, bass="bass_guitar", **k):
    return types.SimpleNamespace(replay={"variety": v}, inst={"bass": bass}, seed=1, v16=True, **k)


class BassLane(unittest.TestCase):
    def test_only_new_beats_are_opened(self):
        for v in (1, 32, 41, 42):
            self.assertEqual(M._bass_top(fake(v)), 0)
        self.assertEqual(M._bass_top(fake(43, "808")), 1000)
        self.assertGreaterEqual(M._bass_top(fake(43)), 2500)
        self.assertEqual(M._bass_top(types.SimpleNamespace(replay=None, inst={"bass": "808"})), 0)

    def test_every_chain_is_opened_on_the_bass_alone(self):
        for fc in (M.ORIENTAL_FC, M.ORIENTAL_TRAP_FC, M.TRAP_FC, M.DEFAULT_FC):
            self.assertEqual(M._open_bass(fc, 0), fc)
            new = M._open_bass(fc, 3500)
            lanes, was = new.split(";"), fc.split(";")
            self.assertIn("lowpass=f=3500", lanes[1])
            self.assertEqual([lanes[0]] + lanes[2:], [was[0]] + was[2:])

    def test_gentler_compressors_change_nothing_else(self):
        for fc in (M.ORIENTAL_FC, M.ORIENTAL_TRAP_FC, M.TRAP_FC, M.DEFAULT_FC):
            was = M._punch(M._open_bass(fc, 3500))
            new = M._gentle(was)
            bare = lambda x: re.sub(r"threshold=[^:]*:ratio=[\d.]+", "", x)
            self.assertNotEqual(new, was)
            self.assertEqual(bare(new), bare(was))
            level = lambda x: [float(v) for v in re.findall(r"threshold=(-?[\d.]+)dB", x)]
            self.assertEqual(level(new), [v + 4 for v in level(was)])

    def test_the_tone_a_string_bass_aims_at_only_changes_when_asked(self):
        own = {"curve": [0.0] * len(A.BANDS)}
        self.assertEqual(A.target(own), own["curve"])
        self.assertEqual(A.target(own, "moog_bass"), own["curve"])
        self.assertGreater(A.target(own, "bass_guitar")[A.BANDS.index(500)], 1.5)


class BassManners(unittest.TestCase):
    def test_a_loud_bass_steps_back_where_a_voice_goes_and_keeps_its_body(self):
        t = np.arange(SR * 4) / SR
        two = lambda x: np.repeat(np.asarray(x, np.float32)[:, None], 2, 1)
        bass, rest = two(.3 * np.sin(2 * np.pi * 60 * t) + .1 * np.sin(2 * np.pi * 900 * t)), two(.1 * np.sin(2 * np.pi * 1100 * t))
        S = fake(43)
        out = C._bass_manners(S, rest * 0, bass, rest)
        at = lambda x, f: 20 * np.log10(np.abs(np.fft.rfft(x[:, 0]))[int(f * 4)])
        self.assertAlmostEqual(at(out, 900) - at(bass, 900), -6, delta=1)
        self.assertAlmostEqual(at(out, 60) - at(bass, 60), 0, delta=.3)
        self.assertIs(C._bass_manners(S, rest * 0, bass, rest * 20), bass)


class Mono(unittest.TestCase):
    def test_no_part_disappears_on_one_speaker(self):
        r = np.random.default_rng(1)
        m, s = r.standard_normal((2, SR * 3)).astype(np.float32) * .1
        for wide in (.1, .8, 3.0):
            mel = {k: np.stack([m + wide * s, m - wide * s], 1) for k in ("lead", "chords")}
            top = C._mono_safe(fake(43), mel)
            for k, most in (("lead", 1.0), ("chords", C.MONO_LOSS_REST + .2)):
                x = C._voice_pocket(None, mel[k])
                mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2 * top * C.MASTER_SIDES
                self.assertLess(10 * np.log10(1 + (side ** 2).mean() / (mid ** 2).mean()), most + .05)

    def test_the_kit_gets_a_room_that_is_gone_in_mono_and_no_louder(self):
        r = np.random.default_rng(1)
        drums = np.repeat((r.standard_normal(SR * 3) * .1).astype(np.float32)[:, None], 2, 1)
        out = C._kit_room(fake(43), drums, drums * 0, .4)
        P = lambda x: (np.abs(np.fft.rfft(x)) ** 2)[int(2500 * 3):int(8000 * 3)].sum()
        side, mid = (out[:, 0] - out[:, 1]) / 2, out.mean(1)
        self.assertAlmostEqual(np.sqrt(P(side) / P(mid)), .4, delta=.05)
        self.assertAlmostEqual(10 * np.log10((P(side) + P(mid)) / P(drums[:, 0])), 0, delta=.3)
        self.assertGreater(np.corrcoef(mid, drums[:, 0])[0, 1], .99)
        low = lambda x: (np.abs(np.fft.rfft(x)) ** 2)[:400 * 3].sum()
        self.assertLess(low(side), .01 * low(mid))


class LongRubs(unittest.TestCase):
    def song(self, lead, chords, bar=2.0):
        return types.SimpleNamespace(bar_s=bar, tonic=0, design={"oct": {}}, chords=[(0, [0, 2, 4, 5, 7, 9, 11])] * 8, notes={"lead": lead, "chords": chords})

    def test_a_long_root_over_the_major_seventh_moves(self):
        ch = [(0.0, m, 2.0, .5) for m in (52, 55, 59)]
        S = self.song([(0.0, 72, 1.5, .6), (1.6, 72, .2, .6)], ch)
        self.assertEqual(C._no_held_rub(S), 1)
        self.assertIn(S.notes["lead"][0][1] % 12, (4, 7, 11))
        self.assertEqual(S.notes["lead"][1][1], 72)                          # a short one is colour

    def test_it_lets_go_when_the_chord_changes_under_it(self):
        S = self.song([(0.0, 65, 3.0, .6)], [(0.0, 53, 2.0, .5), (2.0, 52, 2.0, .5)])
        C._no_held_rub(S)
        self.assertEqual(S.notes["lead"][0][1], 65)
        self.assertLess(S.notes["lead"][0][2], 2.0)

    def test_nothing_changes_for_older_beats_and_hooks_stay_the_same(self):
        for g, k in (("r&b", ""), ("lo-fi", "jazzhop"), ("trap", "")):
            self.assertIsNone(getattr(beat(g, 7, k, 42), "held_rubs", None))
            S = beat(g, 7, k)
            H = [(b, n) for x, b, n in S.sections if x.startswith("hook")]
            for p, ns in S.notes.items():
                h = [[(round(x[0] - b * S.bar_s, 2), x[1]) for x in ns if b * S.bar_s - .03 <= x[0] < (b + min(n, H[0][1])) * S.bar_s - .03] for b, n in H if n >= H[0][1]]
                self.assertTrue(all(x == h[0] for x in h), (g, p))


class InTune(unittest.TestCase):
    def test_a_flat_string_is_heard_as_flat(self):
        for midi, off in ((33, -20), (48, 15), (84, 12), (60, 0)):
            f, t = 440 * 2 ** ((midi - 69 + off / 100) / 12), np.arange(int(1.5 * I.SR)) / I.SR
            x = sum(np.sin(2 * np.pi * f * h * t) / h for h in (1, 2, 3)) * np.exp(-t) * .3
            with mock.patch.object(I, "_decode", return_value=x[:, None]):
                self.assertAlmostEqual(100 * (I.true_pitch("x", midi) - midi), off, delta=2)

    def test_hidden_and_reached_only_by_new_beats(self):
        for k, x in I.UPGRADE43.items():
            self.assertIn(x, I.SPECS)
            self.assertIn(x, I.ARTICULATIONS)
            self.assertEqual(I.SPECS[k], I.SPECS[x])


class MonoRecordings(unittest.TestCase):
    """Version 45."""
    def parts(self):
        import numpy as np
        r = np.random.default_rng(1)
        t = np.arange(C.SR * 12) / C.SR
        tune = sum(np.sin(2 * np.pi * f * t + f) * (.6 + .4 * np.sin(t * k)) for k, f in ((3, 330), (5, 440), (7, 660), (9, 990))) * .1
        both = lambda x: np.stack([x, x], 1).astype(np.float32)
        return both(r.normal(0, .02, len(t))), both(np.sin(2 * np.pi * 55 * t) * .2), both(tune)

    def test_a_mono_tune_gets_a_room_and_one_speaker_plays_it_as_it_was(self):
        import numpy as np
        from types import SimpleNamespace as NS
        d, b, m = self.parts()
        S = NS(seed=3)
        out = C._melody_room(S, d, b, m, .2)
        side = lambda x: float(np.sqrt((((x[:, 0] - x[:, 1]) / 2) ** 2).mean() / (x.mean(1) ** 2).mean()))
        self.assertGreater(side(out), .15)
        self.assertLess(side(out), C.MELODY_SIDES + .03)
        k = float((out.mean(1) * m.mean(1)).sum() / (m.mean(1) ** 2).sum())
        self.assertLess(float(np.abs(out.mean(1) - k * m.mean(1)).max()), 1e-3)   # the same tune, only a touch softer
        self.assertGreater(k, .9)
        self.assertAlmostEqual(float((out ** 2).mean() / (m ** 2).mean()), 1, delta=.03)   # and no louder

    def test_a_wide_one_is_left_alone(self):
        import numpy as np
        from types import SimpleNamespace as NS
        d, b, m = self.parts()
        x = np.roll(m[:, 0], 400)
        w = np.stack([m[:, 0] + x, m[:, 0] - x], 1).astype(np.float32)
        self.assertTrue(np.array_equal(C._melody_room(NS(seed=3), d, b, w, .2), w))


class JudgedByItsOwn(unittest.TestCase):
    def test_house_is_compared_with_house(self):
        import aims
        import critic as CR
        old = CR._STATE.get("style")
        try:
            CR._STATE["style"] = ""
            pop = CR.genre_mix_target("pop")
            CR._STATE["style"] = "house"
            own, R = CR.genre_mix_target("pop"), aims.style_refs("house")
            if pop is None or len(R) < 5:
                self.skipTest("no song library here")
            self.assertEqual(own["of"], "house")
            self.assertGreater(own["bass"], pop["bass"])
            CR._STATE["style"] = "drift phonk"                                # a style of another genre changes nothing
            self.assertEqual(CR.genre_mix_target("pop"), pop)
        finally:
            CR._STATE["style"] = old or ""

    def test_a_wide_record_may_open_a_mono_tune_further(self):
        import numpy as np
        from types import SimpleNamespace as NS
        d, b, m = MonoRecordings.parts(self)
        d, b = d * 6, b * 2
        side = lambda x: float(np.sqrt((((x[:, 0] - x[:, 1]) / 2) ** 2).mean() / (x.mean(1) ** 2).mean()))
        a, c = (side(C._melody_room(NS(seed=3, replay={"variety": v}), d, b, m, .28)) for v in (45, 46))
        self.assertGreater(c, a + .08)
        self.assertLess(c, .64)


class PlayedTwice(unittest.TestCase):
    @staticmethod
    def beat(**k):
        from types import SimpleNamespace as NS
        d = dict(genre="pop", style="", seed=7, bar_s=2.0, inst={"chords": "guitar"}, replay={"variety": 46}, remix=False,
                 sections=[("verse1", 0, 4), ("hook1", 4, 4), ("verse2", 8, 4), ("hook2", 12, 4)])
        return NS(**{**d, **k})

    def test_only_a_pop_guitar_and_only_from_46(self):
        import twice as W
        self.assertEqual(W.part(self.beat()), "chords")
        for k in ({"replay": {"variety": 45}}, {"genre": "r&b"}, {"style": "house"}, {"inst": {"chords": "piano"}}, {"remix": True}):
            self.assertEqual(W.part(self.beat(**k)), "", k)

    def test_a_quiet_pop_mix_is_lifted_a_loud_one_is_not(self):
        import numpy as np
        import twice as W
        x = np.ones((1000, 2), np.float32)
        self.assertAlmostEqual(W.even_db(self.beat(), x * 10 ** (-23 / 20)), 5.0, places=1)
        self.assertEqual(W.even_db(self.beat(), x * 10 ** (-15 / 20)), 0.0)
        self.assertEqual(W.even_db(self.beat(), x * 0), 8.0)
        for k in ({"replay": {"variety": 45}}, {"genre": "trap"}, {"style": "house"}):
            self.assertEqual(W.even_db(self.beat(**k), x * .05), 0.0, k)

    def test_what_was_set_by_hand_stays(self):
        import twice as W
        self.assertEqual(W.wide_aim(self.beat(own_aim={"width": .28})), .28)
        self.assertEqual(W.wide_aim(self.beat(own_aim={"width": .6})), .35)
        for k in ({"feel": {"width": "narrow"}}, {"mix_used": {"lead": 2.0}}, {"replay": {"variety": 45}}, {"genre": "drill"}):
            self.assertEqual(W.wide_aim(self.beat(own_aim={"width": .28}, **k)), 0.0, k)

    def test_two_takes_of_one_player(self):
        import twice as W
        N = [(b * 2.0 + s, m, .9, .6) for b in range(16) for s in (0.0, 1.0) for m in (52, 56, 59)]
        T = W.takes(self.beat(), N)
        self.assertEqual(len(T), len(N))
        for i, (a, b) in enumerate(T):
            self.assertEqual(a[0], -b[0])                                      # as far left as right
            self.assertTrue(.003 <= abs(b[1]) <= .018 and .85 < b[2] < 1.15 and 3 <= abs(b[3]) <= 6, b)
            self.assertEqual(b[1:], T[i - i % 3][1][1:])                       # the strings of a strum stay together
        self.assertGreater(len({b[1] for a, b in T}), 12)                      # no two strums alike
        self.assertEqual(T[24:48], T[72:96])                                   # but every hook is
        self.assertGreater(T[24][1][0], T[0][1][0])                            # and the hooks open up


if __name__ == "__main__":
    unittest.main()
