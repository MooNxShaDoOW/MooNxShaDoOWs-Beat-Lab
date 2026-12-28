"""The producer's character (character.py): each one leans a beat its own way inside its genre, off changes nothing, and the judges know it."""
import pickle
import statistics
import unittest

import _setup
import character as CH
import composer as C
import critic as CR
import instruments as I
import styles as STY
import team_room as TR

AV = sorted(set(I.SPECS) | set(I.SYNTHS))
PAGES = [(g, "") for g in C.GENRES] + [(v["parent"], k) for k, v in STY.STYLES.items()]


def make(genre, seed, me=None, style="", variety=49, **feel):
    prefs = {"feel": {**feel, **({"character": me} if me else {})}}
    return C.compose(genre, None, None, seed, "", None, 210.0, AV, prefs=prefs, recent=[], style=style, variety=variety, form_hist={"all1": [], "g3": [], "seen": []})


def music(S):
    return S.bpm, S.key, S.sections, S.inst, S.notes, S.drums, S.checks, S.density, S.texture


def mean(beats, what):
    return statistics.mean(TR.measure(S)[what] for S in beats)


class Character(unittest.TestCase):
    def test_off_is_the_same_beat(self):
        for g in ("trap", "g-funk", "boom bap", "pop"):
            a, b = make(g, 11), make(g, 11, "off")
            self.assertEqual(music(a), music(b), g)
            self.assertFalse(hasattr(b, "character"))

    def test_an_older_version_never_has_one(self):
        self.assertEqual(music(make("trap", 5, variety=48)), music(make("trap", 5, "minimal", variety=48)))

    def test_each_one_leans_its_own_way(self):
        for g in ("trap", "hip hop"):
            beats = {me: [make(g, s, me) for s in range(1, 9)] for me in ("", "minimal", "melodic", "hard")}
            off = beats[""]
            self.assertLess(mean(beats["minimal"], "hook"), mean(off, "hook") - .2, g)
            self.assertLess(mean(beats["minimal"], "lead"), mean(off, "lead"), g)
            self.assertLess(mean(beats["minimal"], "kicks"), mean(off, "kicks"), g)
            self.assertGreater(mean(beats["melodic"], "hook"), mean(off, "hook") + .2, g)
            self.assertGreater(mean(beats["melodic"], "lead"), mean(off, "lead"), g)
            self.assertGreater(mean(beats["hard"], "kicks"), mean(off, "kicks"), g)
            self.assertEqual({S.feel.get("punch") for S in beats["hard"]}, {"hard"})
        old = lambda me: sum(x in CH.OLD["boom bap"] for s in range(1, 13) for x in make("boom bap", s, me).inst.values())
        self.assertGreater(old("oldschool"), old(None))

    def test_it_only_uses_what_the_genre_has(self):
        for g, st in PAGES:
            for me, why in CH.basis(g, st).items():
                if why:
                    continue
                S = make(g, 7, me, st)
                self.assertEqual(S.character, me)
                self.assertIn(S.density, CH._allowed(g, st), (st or g, me))
                self.assertEqual(TR.judge(S)["broken"], TR.judge(make(g, 7, None, st))["broken"], (st or g, me))

    def test_where_the_genre_has_no_basis_it_is_not_used(self):
        self.assertTrue(CH.basis("g-funk")["hard"])
        self.assertTrue(CH.basis("pop", "dance pop")["minimal"])
        self.assertTrue(CH.basis("trap")["oldschool"])
        a, b = make("g-funk", 3, "hard"), make("g-funk", 3)
        self.assertEqual((a.notes, a.drums, a.inst), (b.notes, b.drums, b.inst))
        self.assertTrue(any("isn't offered for g-funk" in t for _, t in a.checks))
        for x in set(CH.SOFT + CH.SHORT + CH.ALREADY) | set(CH.OLD):
            self.assertIn(x, [st or g for g, st in PAGES])
        for shapes in CH.FORMS.values():
            self.assertLessEqual(set(shapes), set(C.FORM_SHAPES))

    def test_the_mixer_wins(self):
        self.assertEqual(make("trap", 4, "hard", punch="soft").feel["punch"], "soft")
        a, b = make("trap", 4, "minimal", drums="wild"), make("trap", 4, drums="wild")
        self.assertEqual(a.design["groove"]["kick"], b.design["groove"]["kick"])
        S = C.compose("trap", None, None, 4, "", None, 210.0, AV, prefs={"feel": {"character": "hard"}, "inst": {"lead": {"flute": 100}}}, recent=[], variety=49)
        self.assertEqual(S.inst["lead"], "flute")

    def test_it_is_saved_and_replays(self):
        S = pickle.loads(pickle.dumps(make("trap", 9, "minimal")))
        T = C.compose(**{**S.replay, "available": AV})
        self.assertEqual(T.character, "minimal")
        self.assertEqual((T.notes, T.drums, T.inst, T.sections), (S.notes, S.drums, S.inst, S.sections))

    def test_the_judges_and_the_report_know_it(self):
        S = make("trap", 9, "minimal")
        self.assertTrue(any(t.startswith("producer character: minimal") for _, t in S.checks))
        self.assertIn("empty", C.user_choices(S))
        self.assertNotIn("empty", C.user_choices(make("trap", 9)))
        m = CH.excused(S, {"hook": .2, "verse": .2}, {"hook": 1, "verse": 9}, {"hook": (3, 5), "verse": (2, 4)})
        self.assertEqual(m, {"hook": .8, "verse": .2})                        # few parts are fine, too many still aren't
        ev = {"mix": {"mid_verse": .05, "mid_hook": .4, "mid": .2}, "aspects": {}, "problems": [], "works": []}
        said = {}
        for uc in ({}, {"empty": "character: minimal"}):
            CR._STATE["user_choices"] = uc
            self.addCleanup(CR._STATE.pop, "user_choices", None)
            said[bool(uc)] = [k for _, _, _, ns in CR._panel(ev, {"genre": "trap", "duration": 200, "intro_sec": 8}, "beat", "x_140BPM_.mp3") for k, t in ns if "falls away under me" in t]
        self.assertEqual(said, {False: ["-"], True: ["+"]})

    def test_the_mixer_page_knows_what_is_offered(self):
        S = _setup.studio()
        self.assertEqual(S.mixer_defaults("g-funk")["character"], CH.basis("g-funk"))
        self.assertEqual(S.mixer_defaults("dance pop")["character"], CH.basis("pop", "dance pop"))
        with open(_setup.STUDIO + "/app/ui/i18n.js", encoding="utf-8") as fh:
            js = fh.read()
        for why in CH.WHY.values():
            self.assertIn(f'"{why}": [', js)


if __name__ == "__main__":
    unittest.main()
