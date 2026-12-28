"""Saved Mixer settings (19 Dec): named files in <beats>/Mixer Settings - save, load, defaults, undo, import a shared
file (checked, never trusted), and the judge counting his Mixer choices as choices, not faults."""
import json
import os
import shutil
import types
import unittest

import _setup
import composer as C


class SavedSettings(unittest.TestCase):
    def setUp(self):
        self.S = _setup.studio()
        self.S.mixer_settings(reset="all")
        shutil.rmtree(self.S._mx_dir(), ignore_errors=True)

    def test_save_load_default_undo(self):
        S = self.S
        S.mixer_settings(update={"genre": "drill", "volume": {"bass": 4}, "feel": {"width": "wide"}})
        r = S.mixer_presets("save", "My Drill!!")
        self.assertEqual(r["active"], "My Drill")
        self.assertTrue(os.path.isfile(os.path.join(S._mx_dir(), "My Drill.json")))
        self.assertFalse(r["changed"])
        S.mixer_settings(update={"genre": "trap", "volume": {"hats": -3}})
        self.assertTrue(S.mixer_presets()["changed"])
        r = S.mixer_presets("default")
        self.assertFalse(r["custom"])
        self.assertEqual(C.user_prefs("drill"), {})
        r = S.mixer_presets("undo")
        self.assertEqual(C.user_prefs("trap")["volume"], {"hats": -3.0})
        r = S.mixer_presets("load", "My Drill")
        self.assertEqual(C.user_prefs("drill")["volume"], {"bass": 4.0})
        self.assertNotIn("volume", C.user_prefs("trap") or {})
        self.assertEqual([p["name"] for p in r["presets"]], ["My Drill"])

    def test_import_is_checked(self):
        S = self.S
        bad = {"name": "../../evil", "genres": {"drill": {"volume": {"bass": "x", "lead": 50, "hats": -2}, "rules": {"hooks": 9}},
                                                "notagenre": {"volume": {"bass": 3}}}, "all": {"feel": {"width": "huge", "tone": "dark"}}}
        r = S.mixer_presets("import", "", json.dumps(bad))
        self.assertTrue(r["ok"])
        self.assertEqual(r["picked"], "evil")
        self.assertTrue(os.path.isfile(os.path.join(S._mx_dir(), "evil.json")))
        S.mixer_presets("load", "evil")
        P = C.user_prefs("drill")
        self.assertEqual(P["volume"], {"hats": -2.0})   # 50 dB is out of range: dropped
        self.assertEqual(P["feel"], {"tone": "dark"})
        self.assertNotIn("hooks", P.get("rules", {}))
        r2 = S.mixer_presets("import", "", json.dumps(bad))
        self.assertEqual(r2["picked"], "evil 2")   # never overwrites a file he has
        self.assertFalse(S.mixer_presets("import", "", "{not json")["ok"])
        self.assertFalse(S.mixer_presets("import", "", json.dumps({"x": 1}))["ok"])
        self.assertFalse(S.mixer_presets("load", "missing")["ok"])


class JudgeRespectsChoices(unittest.TestCase):
    def test_choices_map(self):
        S = types.SimpleNamespace(feel={"width": "narrow", "swing": "heavy"}, prefs={"volume": {"bass": 4}, "rules": {"hooks": 0}},
                                  mix_edit={"swapped": ["lead"]})
        u = C.user_choices(S)
        for t in ("narrow", "muddy", "groove", "flat_hooks", "vibe", "mix_ref"):
            self.assertIn(t, u)
        self.assertEqual(C.user_choices(types.SimpleNamespace()), {})


class TwoOrThreeHooks(unittest.TestCase):
    def test_half_and_half_and_replay_safe(self):
        import random
        from test_mixer import EVERYTHING
        n2 = n = 0
        for i in range(160):
            g = random.Random(i).choice(sorted(C.GENRES))
            S = C.compose(g, None, "", 500 + i, "", None, 210.0, EVERYTHING, recent=[])
            hooks = sum(1 for nm, _, _ in S.sections if nm.startswith("hook"))
            self.assertIn(hooks, (2, 3))
            n += 1
            n2 += hooks == 2
            if S.two_hooks and g != "pop":                                    # (plain pop ends on its last hook: test_pop_49.py)
                self.assertEqual(S.sections[-1][0], "outro")
                self.assertTrue(S.sections[-2][0].startswith(("verse", "bridge")))
            if i < 20:
                S2 = C.compose(g, None, "", 500 + i, "", None, 210.0, EVERYTHING, recent=[], alt=99,
                               form_hist=S.replay["form_hist"])
                self.assertEqual(S2.sections, S.sections, "a Mixer re-play must get the same form")
        self.assertTrue(0.38 <= n2 / n <= 0.65, n2 / n)

    def test_his_rule_wins(self):
        from test_mixer import EVERYTHING
        for i in range(30):
            S = C.compose("trap", None, "", 900 + i, "", None, 210.0, EVERYTHING, prefs={"rules": {"hooks": 3}}, recent=[])
            self.assertEqual(sum(1 for nm, _, _ in S.sections if nm.startswith("hook")), 3)


if __name__ == "__main__":
    unittest.main()
