"""The genres and styles people type: one the Beat Lab makes is never called missing, a remix to a style goes to that style's own
genre (never a random one), and one it doesn't make gets a plain answer."""
import unittest

import _setup

S = _setup.studio()
import genre_styles as GS  # noqa: E402
import styles  # noqa: E402

LINK = "https://youtu.be/abcdefghijk"


def remix(text):
    """(the genres this remix is made in, how many the studio picks itself)"""
    r = S._route(text.replace("LINK", LINK))
    a = r["args"]
    if r["mode"] == "multiremix":
        return a["genres"], a["n"] - len(a["genres"])
    return ([a["target_genre_tags"]], 0) if r["mode"] == "restyle" else (r["mode"], 0)


class Asked(unittest.TestCase):
    def test_no_style_is_on_the_list_of_missing_genres(self):
        for n in GS.NOT_MADE:
            self.assertFalse(styles.find(n), n)

    def test_a_style_is_never_refused(self):
        for n in styles.STYLES:
            for m in (f"make a {n} beat", f"remix {LINK} to {n}"):
                self.assertEqual("", S._not_made_here(m), m)

    def test_a_missing_genre_gets_a_plain_answer(self):
        for m in ("make a techno beat", f"remix {LINK} to techno", "a dnb beat"):
            out = S._not_made_here(m)
            self.assertIn("doesn't make", out, m)
            self.assertIn("g-funk", out)
            for w in ("removed", "you rap", "your studio"):
                self.assertNotIn(w, out)

    def test_a_missing_instrument_gets_a_plain_answer(self):
        said = {n: S._removed_instrument_asked(f"a trap beat with {n}") for n in S.INSTRUMENT_PROFILES}
        said = {n: x for n, x in said.items() if x}
        self.assertTrue(said, "every known word is an instrument by now: this answer can go")
        for n, x in said.items():
            self.assertIn("doesn't play", x, n)
            self.assertNotIn("your studio", x)


class Remixes(unittest.TestCase):
    def test_every_style_goes_to_its_own_genre(self):
        for n, st in styles.STYLES.items():
            for m in (f"remix LINK to {n}", f"remix LINK {n}", f"make LINK a {n} remix", f"LINK in {n}"):
                got, picked = remix(m)
                self.assertEqual((1, 0), (len(got), picked), f"{m}: {got}")
                self.assertEqual(st["parent"], got[0].split(",")[0], m)

    def test_the_user_is_told(self):
        r = S._route(f"remix {LINK} to deep house")
        self.assertTrue(any("deep house" in n and "pop" in n for n in r["notes"]), r["notes"])

    def test_two_of_them(self):
        self.assertEqual((["drill", "trap"], 0), remix("remix LINK to drill and jersey club"))
        self.assertEqual((["drill", "pop"], 0), remix("remix LINK in 2 genres: drill, house"))

    def test_a_genre_named_beside_its_style(self):
        self.assertEqual((["trap"], 0), remix("remix LINK to detroit trap"))

    def test_a_name_in_the_song_title_is_not_the_wish(self):
        self.assertEqual((["drill"], 0), remix("remix LINK Swedish House Mafia to drill"))

    def test_plain_genres_as_before(self):
        self.assertEqual((["drill"], 0), remix("remix LINK to drill"))
        self.assertEqual(([], 1), remix("remix LINK"))


class Again(unittest.TestCase):
    def test_again_in_a_style(self):
        r = S._route("again but jersey club")
        self.assertEqual(("again", "jersey club"), (r["mode"], r["args"].get("genre")))

    def test_the_new_genre_takes_the_old_styles_place(self):
        self.assertEqual("make a beat drill", S._swap_genre("make a detroit beat", "drill"))
        self.assertEqual("make a beat jersey club", S._swap_genre("make a drill beat", "jersey club"))
        self.assertEqual("", S._style_in(S._swap_genre("make a uk drill beat", "trap"))[0])

    def test_a_song_title_stays_whole(self):
        self.assertIn("House Party", S._swap_genre("a beat like Someone - House Party", "drill"))


if __name__ == "__main__":
    unittest.main()
