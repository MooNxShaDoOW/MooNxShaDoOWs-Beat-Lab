"""23 Dec: a beat is compared with its own genre's records (without their singers), not with four songs of which two were the same hard rock song."""
import unittest
from unittest import mock

import _setup  # noqa: F401
import critic as CR


class FairEar(unittest.TestCase):
    def lib(self, n, **k):
        return {"r&b": {"refs": [dict({"title": str(i), "emb_beat": [float(i + 1), 1.0], "emb_model": CR.MODEL_IDS[0]}, **k) for i in range(n)]}}

    def base(self, lib, g="r&b"):
        CR.GENRE_BASE.clear()
        with mock.patch.object(CR, "_read_json", lambda *a: lib), mock.patch.object(CR, "aspect_scores", lambda e: {k: float(e[1]) for k in CR.RELEASE_SEED}):
            return CR.genre_base(g)

    def test_the_genres_own_songs(self):
        m, n, low = self.base(self.lib(8))
        self.assertEqual(n, 8)
        self.assertTrue(all(0 < low[k] <= m[k] <= 1 for k in m))

    def test_too_few_or_unusable_songs(self):
        for lib in (self.lib(4), self.lib(8, outlier=True), self.lib(8, emb_model="another"), {}):
            self.assertEqual(self.base(lib)[1], 0)
        self.assertEqual(self.base(self.lib(8), "polka")[1], 0)


if __name__ == "__main__":
    unittest.main()
