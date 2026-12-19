"""Song forms: every beat has an intro, at most 3 hooks of the same length, Hook 1 between 0:30 and 1:02, bridges and
outros of sane lengths, no 1-bar sections, and the bars add up to the length asked for - at every tempo."""
import collections
import random
import unittest

import _setup  # noqa: F401  (paths + stand-ins)
import composer as C

CASES = [("trap", "trap", True), ("r&b", "rnb", False), ("boom bap", "boombap", False), ("drill", "drill", True),
         ("lo-fi", "lofi", False), ("rage", "trap", False)]


class Form(unittest.TestCase):
    def test_forms(self):
        bad, sigs = [], set()
        for g, drums, half in CASES:
            for bpm in range(60, 165, 4):
                fb = 240 / bpm
                for sd in range(40):
                    secs = C._form({"half": half, "drums": drums}, fb, 210, None, random.Random(sd), g)
                    t, hooks = 0, []
                    for n, b in secs:
                        if n.startswith("hook"):
                            hooks.append((t * fb, b))
                        t += b
                    out = [b for n, b in secs if n == "outro"]
                    errs = []
                    if t != round(210 / fb):
                        errs.append("length")
                    if not 30 <= hooks[0][0] <= 62:
                        errs.append(f"hook 1 at {hooks[0][0]:.0f}s")
                    if len(hooks) > 3:
                        errs.append(f"{len(hooks)} hooks")
                    if hooks[1][0] - hooks[0][0] < 40:
                        errs.append("hooks too close")
                    if len({b for _, b in hooks}) > 1:
                        errs.append("hooks differ in length")
                    if not out or out[0] * fb > 17.6:
                        errs.append("outro")
                    if secs[0][0] != "intro" or secs[0][1] * fb > 16.1:
                        errs.append("intro")
                    if any(n == "bridge" and b * fb > 24 for n, b in secs):
                        errs.append("long bridge")
                    if any(b == 1 and n != "outro" for n, b in secs) or any(b < 1 for _, b in secs):
                        errs.append("1-bar section")
                    sigs.add(tuple(secs))
                    if errs:
                        bad.append((g, bpm, sd, errs))
        self.assertEqual(bad[:10], [])
        self.assertGreater(len(sigs), 300, "forms should vary")


if __name__ == "__main__":
    unittest.main()
