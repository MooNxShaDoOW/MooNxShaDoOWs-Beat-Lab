"""Version 60: a beat like a song keeps the style it was asked for, and gets the same balance and quiet hits as every other beat."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aims
import backbeat as B
import composer as C
import instruments as I

AV = set(I.SPECS) | set(I.SYNTHS)
LIKE = {"like": {"solo": False, "extras": []}}


def like(style, v, genre="pop", seed=77):
    return C.compose(genre, 124, "A minor", seed, "", None, 120.0, AV, prefs={}, recent=[], variety=v, style=style, follow=LIKE)


class Like(unittest.TestCase):
    def test_house_like_a_song_is_house(self):
        for style in ("house", "deep house", "afro house"):
            S = like(style, 60)
            self.assertEqual(S.design.get("style"), style)
            hook = next((b, n) for k, b, n in S.sections if k.startswith("hook"))
            beats = {round((t / S.bar_s - hook[0]) * 4, 1) for t, p, _ in S.drums if p == "kick" and hook[0] <= t / S.bar_s + .01 < hook[0] + 1}
            self.assertTrue({0.0, 1.0, 2.0, 3.0} <= beats, (style, beats))
        self.assertFalse(like("house", 59).design.get("style"))

    def test_balance_and_quiet_hits_from_60(self):
        for g in ("trap", "hip hop", "g-funk", "pop"):
            new, old = like("", 60, g), like("", 59, g)
            self.assertEqual((B.on(new), B.on(old)), (True, False))
            self.assertIsNotNone(aims.low_balance(new))
            self.assertIsNone(aims.low_balance(old))


if __name__ == "__main__":
    unittest.main()
