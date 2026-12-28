"""What was measured on real songs comes with every copy (style_songs.json), with the fingerprints the style judge listens with. A new user has no songs of their own."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aims  # noqa: E402
import judged_as as J  # noqa: E402
import style_refs as SR  # noqa: E402
import styles as SY  # noqa: E402
import test_judged_as_itself as T  # noqa: E402


class NewUser(T.Itself):
    """The same judging as with a studio that measured songs itself."""
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.TemporaryDirectory()
        cls.p = [mock.patch.object(aims, "LIB", os.path.join(cls.d.name, "genre_library.json")), mock.patch.object(aims, "_REFS", {})]
        for p in cls.p:
            p.start()

    @classmethod
    def tearDownClass(cls):
        for p in cls.p:
            p.stop()
        cls.d.cleanup()

    def test_nearly_every_style_has_songs_to_be_measured_against(self):
        few = [k for k in SY.STYLES if len(J._songs(k)) < J.FEW]
        self.assertLessEqual(len(few), 3, few)


class Packed(unittest.TestCase):
    def test_a_packed_fingerprint_comes_back_the_same(self):
        e = [(-1) ** i * i / 5000 for i in range(512)]
        self.assertLess(max(abs(a - b) for a, b in zip(e, SR.unpack(SR.pack(e)))), 1e-4)
        self.assertEqual(SR.unpack("not a fingerprint!"), [])

    def test_songs_measured_here_keep_their_own_numbers(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "style_library.json")
            q = SR._read(SR.SHIPPED)["house"]["refs"][0]["q"]
            with open(f, "w", encoding="utf-8") as fh:
                fh.write('{"house": {"refs": [{"q": %s, "bpm": 1, "emb": [1.0]}]}}' % __import__("json").dumps(q))
            r = [x for x in SR.load(f)["house"]["refs"] if x["q"] == q]
            self.assertEqual((len(r), r[0]["emb"]), (1, [1.0]))


if __name__ == "__main__":
    unittest.main()
