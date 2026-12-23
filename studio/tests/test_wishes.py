"""23 Dec: words that leave something out or fix the length are followed ("no drums", "no piano", "2 minutes")."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import composer as C  # noqa: E402
import instruments as I  # noqa: E402
import wishes as W  # noqa: E402

AV = set(I.SPECS) | set(I.SYNTHS)


def read(t):
    return W.read(t, C.WORDS)


class Wishes(unittest.TestCase):
    def tearDown(self):
        C.WISHES = {}

    def test_what_is_left_out(self):
        r = read("make a chill trap beat with piano, no drums")
        self.assertEqual((r["prefs"], r["text"]), ({"mute": W.DRUMS}, "make a chill trap beat with piano"))
        self.assertEqual(read("a drumless lo-fi beat")["prefs"]["mute"], W.DRUMS)
        self.assertEqual(read("trap beat no drums, bass or piano")["said"], ["no drums", "no bass", "no piano"])
        self.assertEqual(read("make a drill beat, no drums, piano")["text"], "make a drill beat, piano")
        self.assertTrue(read("lo-fi without tag")["prefs"]["no_tag"])

    def test_length_and_hooks(self):
        for t, s in (("a trap beat, 2 minutes long", 120), ("3 min lo-fi", 180), ("a 2:45 long drill beat", 165), ("2 and a half minute pop beat", 150),
                     ("trap beat 90 seconds", 120), ("two minutes of lo-fi", 120)):
            self.assertEqual(read(t)["prefs"]["rules"]["length"], s, t)
        self.assertEqual(read("trap beat without hooks")["prefs"]["rules"], {"hooks": 0})
        self.assertEqual(read("trap beat with 2 hooks")["prefs"]["rules"], {"hooks": 2})

    def test_ordinary_requests_stay_as_they_are(self):
        for t in ("make a trap beat", "3 beats: drill, trap, phonk", "make a trap beat 140 bpm in F minor", "2 versions of a trap beat", "no cap make a hard trap beat",
                  "trap beat with long 808s", "make a beat like https://youtu.be/no-drums", "make a trap beat with no vocals", "hook in 30 seconds trap beat"):
            r = read(t)
            self.assertEqual((r["prefs"], r["text"]), ({}, t))

    def test_the_beat_follows_them(self):
        C.WISHES = read("no piano, no hooks, no 808")["prefs"]
        for g in C.GENRES:
            for s in range(6):
                S = C.compose(g, None, None, s + 1, "", None, 150.0, AV, recent=[])
                self.assertFalse([x for x in S.inst.values() if x in W.FAMILY["piano"]], g)
                self.assertFalse([n for n, _, _ in S.sections if n.startswith("hook")], g)
                self.assertNotEqual(S.inst["bass"], "808")

    def test_the_whole_request_and_a_clean_start_for_the_next_one(self):
        import _setup
        S = _setup.studio()
        real, got = S.generate_Instrumental_Track, []
        S.generate_Instrumental_Track = lambda **a: got.append((a, dict(S._comp.WISHES))) or "x"
        try:
            S._studio_run("make a pop beat with no piano, no arp")
            S._studio_run("make a pop beat with piano")
            self.assertIn("nothing was deleted", S._studio_run("delete my last beat"))
        finally:
            S.generate_Instrumental_Track = real
        self.assertNotIn("piano", str(got[0][0].get("prompt_tags")))
        self.assertEqual(got[0][1]["mute"], ["arp"])
        self.assertIn("piano", str(got[1][0].get("prompt_tags")))
        self.assertEqual(got[1][1], {})


if __name__ == "__main__":
    unittest.main()
