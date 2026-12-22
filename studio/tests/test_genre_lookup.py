"""22 Dec (MooNxShaDoOW: "thats g funk why it went with hip hop?" - Still D.R.E. came out hip hop;
"we need to make sure it can look up a song's genre correctly")."""
import os
import unittest

import _setup  # noqa: F401

try:
    import studio_mcp as S
except Exception as e:  # pragma: no cover - the studio needs its audio libraries
    S, ERR = None, e

WT = """{{Infobox song
| name = Still D.R.E.
| artist = [[Dr. Dre]] featuring [[Snoop Dogg]]
| genre = {{flatlist|
* [[G-funk]]
* [[West Coast hip hop]]
}}
| length = 4:30
}}"""


@unittest.skipIf(S is None, "studio not importable here")
class GenreLookup(unittest.TestCase):
    def setUp(self):
        self.old = (S._web_json, S._yt_info, S._cr)

    def tearDown(self):
        S._web_json, S._yt_info, S._cr = self.old

    def test_hip_hop_is_broad(self):
        self.assertTrue(S._gs_broad("hip hop"))
        self.assertFalse(S._gs_broad("g-funk"))

    def test_wikipedia_infobox_genres(self):
        def fake(u, timeout=8):
            if "list=search" in u:
                return {"query": {"search": [{"title": "Still D.R.E."}]}}
            return {"parse": {"wikitext": {"*": WT}}}
        S._web_json = fake
        self.assertEqual(S._wiki_song_genres("Dr. Dre", "Still D.R.E.")[0], "g-funk")

    def test_wrong_artist_article_is_skipped(self):
        def fake(u, timeout=8):
            if "list=search" in u:
                return {"query": {"search": [{"title": "Still D.R.E."}]}}
            return {"parse": {"wikitext": {"*": WT.replace("Dr. Dre", "Someone Else")}}}
        S._web_json = fake
        self.assertEqual(S._wiki_song_genres("Dr. Dre", "Still D.R.E."), [])

    def test_still_dre_comes_out_g_funk(self):
        """MusicBrainz says 'hip hop' (most votes) and 'g-funk'; the ear agrees with both -> the exact one wins."""
        S._yt_info = lambda url: {}
        S._web_genres_orig = S._web_genres
        try:
            S._web_genres = lambda t, u="": (["hip hop", "g-funk"], "MusicBrainz")

            class Ear:
                @staticmethod
                def embed_audio(p, f):
                    return [0.0]

                @staticmethod
                def genre_scores(e):
                    return {"hip hop": 0.5, "boom bap": 0.2, "g-funk": 0.1}
            S._cr = Ear
            g, how = S._detect_genre("Dr. Dre - Still D.R.E. ft. Snoop Dogg", os.path.abspath(__file__))
        finally:
            S._web_genres = S._web_genres_orig
        self.assertEqual(g, "g-funk", how)


@unittest.skipIf(S is None, "studio not importable here")
class SongInstruments(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "i didnt hear piano like original !")."""
    def setUp(self):
        self.old = (S._cached_split, S._cr, dict(S._RESEARCH))

    def tearDown(self):
        S._cached_split, S._cr = self.old[0], self.old[1]
        S._RESEARCH.clear()
        S._RESEARCH.update(self.old[2])

    def test_read_and_heard(self):
        S._RESEARCH.update(thread=None, song={"instruments": ["keyboard", "bass guitar"]})
        S._cached_split = lambda p: {"harmony_all": p}

        class Ear:
            @staticmethod
            def instruments_of(p, ff, top=6):
                return {"piano": 2.0, "strings": 1.1, "808 bass": 1.0}
        S._cr = Ear
        words, how = S._song_instruments(__file__, genre="g-funk")
        self.assertEqual(words[:2], ["strings", "piano"], how)   # piano (the song's main one) plays the lead
        self.assertIn("piano (read + heard)", how)

    def test_heard_only_must_fit_the_genre(self):
        S._RESEARCH.update(thread=None, song={"instruments": ["keyboard"]})
        S._cached_split = lambda p: {"harmony_all": p}

        class Ear:
            @staticmethod
            def instruments_of(p, ff, top=6):
                return {"banjo": 2.0}
        S._cr = Ear
        words, how = S._song_instruments(__file__, genre="g-funk")
        self.assertEqual(words, ["piano"], how)

    def test_beat_like_a_song_uses_them_unless_he_named_some(self):
        src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studio_parts", "07_beats.py"),
                   encoding="utf-8").read()
        self.assertIn("if song_src_ and not _comp.asked_instruments(words_):", src)


@unittest.skipIf(S is None, "studio not importable here")
class SongMatchJudge(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "a song like should be judged by how similar to the real deal it is")."""
    def test_wired(self):
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        b = open(os.path.join(here, "studio_parts", "07_beats.py"), encoding="utf-8").read()
        t = open(os.path.join(here, "studio_parts", "05_team_listening.py"), encoding="utf-8").read()
        self.assertIn("song_ref=song_ref_ if like_ else None", b)
        self.assertIn('_STAGE["song_match"] = {', b)
        self.assertIn("grade = 0.5 * float(sm_[\"score\"]) + 0.25 * sc + 0.25 * team", t)

    def test_instrumental_sums_the_stems(self):
        import tempfile
        import numpy as np
        try:
            import soundfile as sf
            d = tempfile.mkdtemp()
            for k, v in (("drums", 0.1), ("bass", 0.2), ("harmony_all", 0.3), ("vocals", 0.9)):
                sf.write(os.path.join(d, k + ".wav"), np.full((1000, 2), v, dtype=np.float32), 44100, subtype="FLOAT")
            y0 = sf.read(os.path.join(d, "drums.wav"))[0]
        except Exception:
            self.skipTest("no audio writing here")
        if not len(y0):
            self.skipTest("no audio reading here")
        old = S._cached_split
        S._cached_split = lambda p: {k: os.path.join(d, k + ".wav") for k in ("drums", "bass", "harmony_all", "vocals")}
        try:
            out = S._song_instrumental("x")
        finally:
            S._cached_split = old
        y, _ = sf.read(out, dtype="float32")
        self.assertAlmostEqual(float(y[0, 0]), 0.6, places=3)   # drums + bass + melody, no vocals


class LikeASongNoAddOns(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "vocal chops dont help in making it similar it sounds slop")."""
    LIKE = {"like": {"solo": True, "extras": []}}

    def make(self, sd, follow, words="piano"):
        import composer as C
        import instruments as I
        return C.compose("g-funk", 94, "Fm", sd, words, None, 150.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[], follow=follow)

    def test_piano_leads_and_nothing_sings_or_scratches(self):
        import composer as C
        for sd in range(1, 25):
            S = self.make(sd, self.LIKE)
            self.assertEqual(S.inst["lead"], "piano")
            self.assertFalse(set(S.inst.values()) & set(C.VOICE_LIKE), S.inst)
            self.assertFalse({p for _, p, _ in S.drums} & {"scratch", "chop"})
            self.assertTrue(S.notes["lead"])

    def test_the_songs_own_scratches_stay(self):
        got = [any(p == "scratch" for _, p, _ in self.make(sd, {"like": {"solo": True, "extras": ["scratch"]}}).drums) for sd in range(1, 8)]
        self.assertTrue(any(got))

    def test_a_normal_beat_keeps_its_genre_sounds(self):
        leads = {self.make(sd, None, "").inst["lead"] for sd in range(1, 25)}
        self.assertIn("gfunk_whistle", leads)


if __name__ == "__main__":
    unittest.main()
