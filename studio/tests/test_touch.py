"""23 Dec: "Refine everything take time insure quality and human feel" - the last touch (touch.py, variety 22)."""
import os
import random
import statistics
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scipy.signal  # noqa: E402,F401
import scipy.stats  # noqa: E402,F401
import numpy as np  # noqa: E402
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import touch as T  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def beat(g, seed, **k):
    k.setdefault("prefs", {})
    return C.compose(g, None, None, seed, "", None, 170.0, AV, recent=[], **k)


class Touch(unittest.TestCase):
    def test_every_hook_is_played_with_the_same_technique(self):
        for g in ("lo-fi", "r&b", "trap", "boom bap"):
            S = beat(g, 8)
            hk = [(b0 * S.bar_s - .03, (b0 + nb) * S.bar_s - .03) for n, b0, nb in S.sections if n.startswith("hook")]
            for p, a in S.art.items():
                share = [statistics.mean([round(x[0], 3) in a for x in S.notes[p] if s <= x[0] < e] or [0]) for s, e in hk]
                self.assertTrue(all(abs(s - share[0]) < .15 for s in share), (g, p, share))

    def test_drift_carries_on_and_slips_do_not(self):
        x = T.pink(random.Random(3), 4000)
        m = statistics.mean(x)
        near = sum((a - m) * (b - m) for a, b in zip(x, x[1:])) / sum((a - m) ** 2 for a in x)
        far = sum((a - m) * (b - m) for a, b in zip(x, x[16:])) / sum((a - m) ** 2 for a in x)
        self.assertGreater(near, .7)
        self.assertGreater(far, .2)

    def test_programmed_genres_stay_tight(self):
        for g in ("trap", "drill", "rage"):
            a, b = beat(g, 5, variety=21), beat(g, 5, variety=22)   # (the same notes: only the touch is new)
            ka, kb = ([t for t, p, _ in S.drums if p == "kick"] for S in (a, b))
            self.assertEqual(len(ka), len(kb))
            self.assertLess(max(abs(x - y) for x, y in zip(ka, kb)), .006, g)

    def test_the_foot_has_weight_and_the_bass_sits_on_it(self):
        S = beat("trap", 11)
        v = [v for _, p, v in S.drums if p == "kick"]
        self.assertGreater(statistics.pstdev(v) / statistics.mean(v), .08)
        kicks = [t for t, p, _ in S.drums if p == "kick"]
        near = [min(abs(t - n[0]) for t in kicks) for n in S.notes["bass"]]
        self.assertGreater(sum(d < .002 for d in near) / max(1, sum(d < .02 for d in near)), .9)

    def test_human_feel_in_the_mixer_scales_it(self):
        self.assertLess(beat("lo-fi", 4, prefs={"feel": {"player": "tight"}}).touch["band_ms"], beat("lo-fi", 4, prefs={"feel": {"player": "loose"}}).touch["band_ms"])

    def test_phrases_turn_around(self):
        n = sum(any("bass turns" in x for x in S.touch["turns"]) or bool(S.design.get("bass_way")) for S in (beat(g, i) for g in ("trap", "pop", "boom bap", "phonk") for i in range(1, 6)))   # (a bass with its own figure, bass_ways.py, steps into the next bar by itself)
        self.assertGreater(n, 14)

    def test_the_sound_opens_toward_the_hook_without_getting_louder(self):
        S = beat("trap", 7)
        y = np.random.default_rng(1).normal(0, .1, (int(S.bar_s * S.n_bars * 44100), 2)).astype(np.float32)
        z = T.open_up(S, y, C._onepole, 44100)
        h = next(s for s in S.sections if s[0] == "hook1")
        a, b = int((h[1] + 1) * S.bar_s * 44100), int((h[1] + h[2] - 1) * S.bar_s * 44100)
        np.testing.assert_allclose(z[a:b], y[a:b], atol=1e-5)
        v = next(s for s in S.sections if s[0] == "verse1")
        a, b = int((v[1] + .5) * S.bar_s * 44100), int((v[1] + 2) * S.bar_s * 44100)
        self.assertLess(z[a:b].std(), y[a:b].std())

    def test_a_new_take_of_a_part_drifts_with_the_same_band(self):
        """The Mixer's New button puts another take of one part into the beat: it has to sit on the same drift."""
        a, b = beat("boom bap", 6), beat("boom bap", 6, alt=77)
        self.assertEqual(a.sections, b.sections)
        ka, kb = ([t for t, p, _ in S.drums if p == "kick"] for S in (a, b))
        near = [min(abs(x - y) for y in kb) for x in ka]
        self.assertGreater(sum(d < .002 for d in near) / len(near), .5)
        self.assertTrue(b.art.get("lead") or b.art.get("chords"))

    def test_a_long_song_has_no_endless_parts(self):
        for rules in ({"length": 420, "hooks": 1}, {"length": 420, "hooks": 1, "verse_bars": 8}, {"length": 300}, {"length": 420, "hooks": 3, "bridge": False}):
            for g in ("trap", "boom bap", "pop"):
                S = C.compose(g, None, None, 9, "", None, float(rules["length"]), AV, recent=[], prefs={"rules": rules})
                for n, _, nb in S.sections:
                    self.assertLess(nb * S.bar_s, 24 if n == "outro" else 70, (g, rules, S.sections))

    def test_old_beats_are_not_touched(self):
        self.assertFalse(getattr(beat("trap", 3, variety=21), "touch", None))


if __name__ == "__main__":
    unittest.main()
