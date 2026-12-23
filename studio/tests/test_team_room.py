"""23 Dec (MooNxShaDoOW: "i want team producer head of quality session player to know each genre and instruments in detail i want them
to be experts and perfect in the way they work together to produce high quality genre faithful and varied beats")."""
import random
import types
import unittest

import numpy as np

import _setup  # noqa: F401
import composer as C
import maker_808  # noqa: F401  (loads scipy before the studio puts a stand-in torch in place)
import instruments as I
import team_room as T

try:
    import studio_mcp as S
except Exception:
    S = None
AV = set(I.SPECS) | set(I.SYNTHS)


def make(g, sd, **k):
    return C.compose(g, None, None, sd, k.pop("words", ""), None, 180.0, AV, prefs=k.pop("prefs", {}), recent=k.pop("recent", []), **k)


class Experts(unittest.TestCase):
    def test_they_know_every_genre(self):
        for g in C.GENRES:
            self.assertIn(g, T.EXPERT)
            self.assertEqual(len(T.KNOWS[g]), 3, g)
            self.assertTrue(T.SOURCES.get(g), g)
            self.assertTrue(T.MUSTS.get(g), g)
            for k, (a, b) in T.EXPERT[g].items():
                self.assertLess(a, b, (g, k))
                self.assertIn(k, T.WORDS)
        for things in T.WHO.values():
            for k in things:
                self.assertIn(k, T.WORDS)

    def test_they_hear_what_is_wrong(self):
        """Break a good beat in ways a listener would notice: the right expert must mark it down."""
        for g in ("trap", "boom bap", "r&b", "drill"):
            s = make(g, 7)
            good = T.judge(s)
            keep = {k: list(v) for k, v in s.notes.items()}, list(s.drums), dict(s.inst)
            s.drums = [d for d in s.drums if d[1] not in ("snare", "clap")]
            bad = T.judge(s)
            self.assertIn("backbeat", bad["broken"], g)
            self.assertLess(bad["total"], good["total"] - 1, g)
            s.drums = keep[1]
            s.notes = dict(keep[0], bass=[(b * s.bar_s, 30, s.bar_s, 0.9, None) for b in range(s.n_bars)])
            self.assertLess(T.judge(s)["Producer"], good["Producer"], g)       # one endless low note
            s.notes = dict(keep[0], lead=[(i * s.bar_s / 8, 70 + (i * 7) % 24, 0.1, 0.7) for i in range(8 * s.n_bars)])
            self.assertLess(T.judge(s)["Head of Quality"], good["Head of Quality"], g)   # a restless melody that never comes back
            s.notes = keep[0]
            s.inst = dict(keep[2], lead="xylo", chords="supersaw_pad", counter="glock")
            if g != "trap" or True:
                self.assertIn("faithful", T.judge(s)["broken"], g)             # another genre's sounds

    def test_last_beats_count(self):
        s = make("trap", 3)
        me = {"inst": {k: v for k, v in s.inst.items() if k != "bass"}, "bass": s.inst["bass"], "shape": s.form, "prog": s.prog, "bpm": s.bpm, "key": s.key,
              "design": dict(s.design)}
        self.assertLess(T.judge(s, [me])["marks"]["fresh"], 0.2)
        self.assertGreater(T.judge(s, [])["marks"]["fresh"], 0.7)

    def test_the_meeting_beats_the_first_draft(self):
        for g in C.GENRES:
            r = random.Random(3)
            first = [T.judge(make(g, r.randint(1, 10 ** 9)))["total"] for _ in range(8)]
            met = [T.meeting(lambda sd: make(g, sd), drafts=12, new_seed=lambda: r.randint(1, 10 ** 9))[0] for _ in range(3)]   # (one draw is luck)
            s, seed, v = met[0]
            self.assertGreater(sum(m[2]["total"] for m in met) / len(met), sum(first) / len(first), g)
            self.assertFalse([m[2]["broken"] for m in met if m[2]["broken"]], g)
            again = make(g, seed)
            self.assertEqual((again.notes, again.drums), (s.notes, s.drums), g)   # the winner re-plays from its seed
            self.assertTrue(any("drafts" in t for _, t in s.checks))
            self.assertTrue(all(any(t.startswith(who) for _, t in s.checks) for who in T.WHO))

    def test_not_always_the_same_taste(self):
        r, leads = random.Random(8), []
        for _ in range(10):
            leads.append(T.meeting(lambda sd: make("hip hop", sd), drafts=8, new_seed=lambda: r.randint(1, 10 ** 9))[0][0].inst["lead"])
        self.assertGreater(len(set(leads)), 3, leads)


class HooksAndVerses(unittest.TestCase):
    def test_the_hook_is_the_same_hook(self):
        """23 Dec (MooNxShaDoOW: "hooks chorus must be the same on a given beat")."""
        for g in C.GENRES:
            for sd in range(1, 5):
                s = make(g, sd)
                hk = [(b0, nb) for n, b0, nb in s.sections if n.startswith("hook")]
                for b0, nb in hk[1:]:
                    n = min(nb, hk[0][1])
                    part = lambda b: sorted((p, round(x[0] - b * s.bar_s, 6)) + tuple(x[1:2]) + (round(x[2] if p != "drums" else 0, 6),)
                                            for p, ns in dict(s.notes, drums=s.drums).items() for x in ns or [] if b * s.bar_s - 0.03 <= x[0] < (b + n) * s.bar_s - 0.03)
                    self.assertEqual(part(hk[0][0]), part(b0), (g, sd))
                    self.assertEqual(s.chords[hk[0][0]:hk[0][0] + n], s.chords[b0:b0 + n])

    def test_every_hook_leaves_room_for_a_voice(self):
        for g in C.GENRES:
            for sd in range(1, 6):
                s = make(g, sd)
                if s.notes.get("lead"):
                    self.assertGreater(T.measure(s)["space"], 0.45, (g, sd))
                self.assertTrue(s.notes.get("chords") or s.notes.get("pad"), (g, sd))

    def test_older_beats_keep_their_own_way(self):
        s = make("trap", 3, variety=15)
        self.assertFalse(getattr(s, "voice", None))
        self.assertNotIn("timekeeper", s.design)

    def test_sections_are_even(self):
        s = make("trap", 2)
        n = int(s.duration * C.SR)
        t = np.arange(n) / C.SR
        tone = lambda f, a: np.repeat((a * np.sin(2 * np.pi * f * t))[:, None], 2, 1).astype(np.float32)
        mel = tone(900, 0.1)
        for k, b0, nb in s.sections:
            if k.startswith("hook"):
                mel[int(b0 * s.bar_s * C.SR):int((b0 + nb) * s.bar_s * C.SR)] *= 1.4
        out = C._even_sections(s, tone(300, 0.03), tone(60, 0.05), mel)
        lev = lambda kind: np.mean([10 * np.log10(np.mean((out + tone(300, 0.03))[int((b0 + 1) * s.bar_s * C.SR):int((b0 + nb - 1) * s.bar_s * C.SR), 0] ** 2))
                                    for k, b0, nb in s.sections if k.startswith(kind)])
        self.assertAlmostEqual(lev("hook") - lev("verse"), C.HOOK_OVER_VERSE, delta=0.5)

    def test_verses_leave_room(self):
        for g in C.GENRES:
            for sd in range(1, 5):
                b = make(g, sd)
                M = T.measure(b)
                self.assertLessEqual(M["verse"], T.EXPERT[g]["verse"][1] + (1.1 if b.density == "lush" else 0.6), (g, sd))   # lush = fuller on purpose
                self.assertGreater(M["hook"], M["verse"], (g, sd))

    def test_the_hooks_lift_in_the_mix(self):
        s = make("trap", 2)
        n = int(s.duration * C.SR)
        flat = np.repeat((0.1 * np.sin(np.arange(n) * 0.05))[:, None], 2, 1).astype(np.float32)
        g = C._lift_hooks(s, flat, flat * 0, flat * 0)
        v = next(b0 + nb // 2 for k, b0, nb in s.sections if k.startswith("verse")) * s.bar_s
        h = next(b0 + nb // 2 for k, b0, nb in s.sections if k.startswith("hook")) * s.bar_s
        self.assertAlmostEqual(20 * np.log10(g[int(v * C.SR)]), -2.5, places=1)   # never more than 2.5 dB
        self.assertAlmostEqual(float(g[int(h * C.SR)]), 1.0, places=3)


class _StopHere(Exception):
    pass


@unittest.skipIf(S is None, "studio not importable here")
class TheStudioHoldsTheMeeting(unittest.TestCase):
    def run_it(self, n_aud, scores=(1.0, 1.0, 1.0)):
        import sys
        try:
            import soundfile  # noqa: F401
        except Exception:
            sys.modules["soundfile"] = types.SimpleNamespace(write=lambda *a, **k: None)
            self.addCleanup(sys.modules.pop, "soundfile", None)
        played, kept, it = [], [], iter(scores)

        def render(Sg, *a):
            played.append(Sg)
            z = np.zeros((100, 2), dtype=np.float32)
            return {"mix": z, "drums": z, "bass": z, "melody": z, "used": {}}

        def stop(*a, **k):
            raise _StopHere()
        new = {"_cr": types.SimpleNamespace(audition_score=lambda *a, **k: (next(it), 0.5), _STATE={}), "_slib": lambda: None, "_example_anchors": lambda: {},
               "_speed_plan": lambda: {"workers": 1}, "stem_and_master": stop, "_tone_fix": lambda *a, **k: None, "_rp": None,
               "_ins": types.SimpleNamespace(available=lambda *a: AV), "_genre_profile": lambda g: {}}
        old = {k: getattr(S, k) for k in new}
        old_r, old_m = S._comp.render, S._comp.remember
        for k, v in new.items():
            setattr(S, k, v)
        S._comp.render, S._comp.remember = render, kept.append
        S._WARNINGS.clear()
        try:
            with self.assertRaises(_StopHere):
                S._composed_beat_run("trap", "trap", None, "", None, 150.0, n_aud=n_aud)
        finally:
            for k, v in old.items():
                setattr(S, k, v)
            S._comp.render, S._comp.remember = old_r, old_m
        self.assertEqual([w for w in S._WARNINGS if "meeting" in str(w)], [])
        return played, kept

    def test_one_take_is_the_winner_of_many_drafts(self):
        played, kept = self.run_it(1)
        self.assertEqual(len(played), 1)
        self.assertEqual(played[0].team["drafts"], T.DRAFTS)
        self.assertIs(kept[0], played[0])

    def test_best_quality_lets_the_ears_choose(self):
        played, kept = self.run_it(3, (0.4, 1.4, 0.6))
        self.assertEqual(len(played), 3)
        self.assertIs(kept[0], played[1])
        self.assertEqual(len({x.seed for x in played}), 3)

    def test_quiet_genres_are_not_called_too_quiet(self):
        self.assertLessEqual(S._genre_level_lo("boom bap"), -13.5)
        self.assertGreaterEqual(S._genre_level_lo("boom bap"), -16.0)
        self.assertEqual(S._genre_level_lo("no such genre"), -13.5)


if __name__ == "__main__":
    unittest.main()
