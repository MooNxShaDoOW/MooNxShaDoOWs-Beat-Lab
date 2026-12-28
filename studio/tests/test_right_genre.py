"""Whatever else a request says, the genre or style it names is the one that is made. "make a new jack swing beat, hook early" became hip hop: a word was looked up online."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401
import styles as SY  # noqa: E402
import wishes  # noqa: E402
try:
    import studio_mcp as M
except Exception:
    M = None

TAILS = (" beat", " beat, hook early, 263 seconds long", " beat, in Bbm, hook early, 263 seconds long", " beat, 8 bar verses, no pad", " beat with saxophone, 95 bpm, 2 hooks",
         " beat, no hooks, no drums, 150 seconds long", " beat, 180 bpm, in F minor, 4 hooks, 300 seconds long, no intro, best quality")
MOODS = ("", "dark ", "sad dark ", "hype bouncy ", "epic cinematic ", "melodic emotional ")
PAGE = {"extract": "Early hip hop is a music genre of the early years. It is long.", "title": "Early hip hop"}


@unittest.skipIf(M is None, "studio not importable here")
class RightGenre(unittest.TestCase):
    def test_every_name_in_every_sentence(self):
        want = {**{g: ("", g) for g in M._comp.GENRES}, **{k: (k, v["parent"]) for k, v in SY.STYLES.items()}}
        wrong = []
        with mock.patch.object(M, "_wiki_titles", return_value=["Early hip hop"]), mock.patch.object(M, "_web_json", return_value=PAGE):   # (the worst page a word can lead to)
            for name, (style, genre) in want.items():
                for mood in MOODS:
                    for tail in TAILS:
                        msg = f"make a {mood}{name}{tail}"
                        w = wishes.read(msg) or {}
                        st, text = M._style_in(w["text"] if w.get("said") else msg)
                        found = "" if st else M._research_style(text)["genre"]
                        got = found or M._route(text)["args"].get("genre", "")
                        if (st, M._comp.genre_of(got) if got else "") != (style or st if name in SY.STYLES else st, genre) or name in SY.STYLES and st != name:
                            wrong.append((msg, st, got))
        self.assertEqual(wrong[:12], [])

    def test_a_word_it_does_not_know_is_still_looked_up(self):
        with mock.patch.object(M, "_wiki_titles", return_value=["Zorblax"]) as t, \
                mock.patch.object(M, "_web_json", return_value={"extract": "Zorblax is a music genre of drill music from nowhere.", "title": "Zorblax"}):
            self.assertEqual(M._research_style("make a zorblax beat")["genre"], "drill")
            self.assertTrue(t.called)


if __name__ == "__main__":
    unittest.main()
