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


class _StopHere(Exception):
    pass


@unittest.skipIf(S is None, "studio not importable here")
class LikeASongSearch(unittest.TestCase):
    """22 Dec: the mix aims at the song, takes vary in fullness / drums / sounds, retried while under 5/10."""
    LIKE = {"solo": True, "extras": [], "aim": {"bass": 0.4, "width": 0.3, "punch_db": 11.0},
            "tone": {"bass": 0.4, "high": 0.05, "width": 0.3, "punch_db": 11.0}, "curve": [0.0] * 5}

    def run_it(self, sims, slow=0.0):
        import types
        import numpy as np
        try:
            import soundfile  # noqa: F401
        except Exception:
            import sys
            sys.modules["soundfile"] = types.SimpleNamespace(write=lambda *a, **k: None)
            self.addCleanup(sys.modules.pop, "soundfile", None)
        import instruments as I
        made, it = [], iter(sims)

        def emb(path, ff):
            if path == "song":
                return np.array([1.0, 0.0])
            c = next(it)
            return np.array([c, (1 - c * c) ** 0.5])

        def render(Sg, *a):
            made.append(Sg)
            z = np.zeros((100, 2), dtype=np.float32)
            return {"mix": z, "drums": z, "bass": z, "melody": z, "used": {}}

        clock = [0.0]

        class T:
            def __getattr__(self, n):
                return getattr(__import__("time"), n)

            def time(self):
                clock[0] += slow
                return clock[0]

        def stop(*a, **k):
            raise _StopHere()
        new = {"_cr": types.SimpleNamespace(embed_audio=emb, _STATE={}), "_slib": lambda: None, "_example_anchors": lambda: {},
               "_speed_plan": lambda: {"workers": 1}, "stem_and_master": stop, "_tone_fix": lambda *a, **k: None,
               "_ins": types.SimpleNamespace(available=lambda *a: set(I.SPECS) | set(I.SYNTHS)), "_rp": None, "time": T(),
               "_genre_profile": lambda g: {"bass": 0.8, "lufs": -11.0}}
        old = {k: getattr(S, k) for k in new}
        old_r, old_m = S._comp.render, S._comp.remember
        for k, v in new.items():
            setattr(S, k, v)
        S._comp.render, S._comp.remember = render, lambda *a: None
        try:
            with self.assertRaises(_StopHere):
                S._composed_beat_run("g-funk", "piano", 94, "Fm", None, 150.0, like=True, song_ref="song", follow={"like": dict(self.LIKE)})
        finally:
            for k, v in old.items():
                setattr(S, k, v)
            S._comp.render, S._comp.remember = old_r, old_m
        return made, dict(S._STAGE), dict(S._TONE_REF)

    def test_close_enough_stops_after_one_round(self):
        made, st, tone = self.run_it([0.5, 0.7, 0.4, 0.3])
        self.assertEqual(len(made), 4)
        self.assertEqual({x.density for x in made}, {"sparse", "light", "medium", "full"})
        self.assertEqual(st["song_match"]["kept"], 2)
        self.assertEqual(st["song_curve"], [0.0] * 5)
        self.assertEqual(tone["bass"], 0.4)            # the song's, not g-funk's 0.8
        self.assertEqual(tone["lufs"], -11.0)          # the genre's loudness stays

    def test_too_far_retries_near_the_best(self):
        made, st, _ = self.run_it([0.3, 0.5, 0.2, 0.1, 0.4, 0.4, 0.55, 0.3, 0.3, 0.58])
        self.assertEqual(len(made), 10)
        self.assertEqual(made[4].inst, made[1].inst)
        self.assertEqual(made[4].density, made[1].density)
        self.assertNotEqual(made[6].density, made[1].density)
        self.assertEqual(st["song_match"]["kept"], 10)

    def test_time_limit(self):
        made, _, _ = self.run_it([0.3] * 10, slow=130.0)
        self.assertEqual(len(made), 4)

    def test_replay_is_the_same(self):
        import composer as C
        made, _, _ = self.run_it([0.3, 0.5, 0.2, 0.1, 0.4, 0.4, 0.55, 0.3, 0.3, 0.58])
        import json
        a = made[-1]
        rp = json.loads(json.dumps(a.replay))
        b = C.compose(rp["genre"], rp["bpm"], rp["key"], rp["seed"], rp["words"], rp["verse_bars"], rp["duration"], rp["available"],
                      felt_bpm=rp["felt_bpm"], freedom=rp["freedom"], prefs=rp["prefs"], recent=rp["recent"], follow=rp["follow"],
                      hooks_pick=rp["hooks_pick"], variety=rp["variety"])
        self.assertEqual((a.inst, a.notes, a.drums, a.like_aim), (b.inst, b.notes, b.drums, b.like_aim))


@unittest.skipIf(S is None, "studio not importable here")
class PlayedLikeTheSong(unittest.TestCase):
    """22 Dec (MooNxShaDoOW: "check piano not similar"): short repeated chords, not one held for 2.5 s."""
    @staticmethod
    def song(per, dfrac, mids, bars=16, bpm=94, pad=0.0):
        import numpy as np
        sr, bar = 44100, 240.0 / bpm
        x = np.zeros(int(bars * bar * sr) + 3 * sr)
        for b in range(bars):
            for k in range(per):
                d = bar / per * dfrac
                t = np.arange(int((d + 0.05) * sr)) / sr
                for m in mids:
                    f = 440 * 2 ** ((m - 69) / 12)
                    y = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1 + 0.4 * h) / 2) / h for h in range(1, 12))
                    y = y * np.minimum(1, t / 0.004) * np.where(t > d, np.exp(-(t - d) / 0.02), 1)
                    i = int((b + k / per) * bar * sr)
                    x[i:i + len(y)] += y
        t = np.arange(len(x)) / sr
        x += pad * sum(np.sin(2 * np.pi * 220 * h * t) / h for h in range(1, 5))
        return (x / np.abs(x).max() * 0.5).astype(np.float32)

    def measure(self, *a, **k):
        import remix_composer as R
        x, old = self.song(*a, **k), R._mono
        R._mono = lambda p, sr_want=44100: x
        try:
            return R.playing_style("x", 94, 60)
        finally:
            R._mono = old

    def test_measured(self):
        import json
        a = self.measure(8, 0.4, (69, 72, 77), pad=0.2)
        self.assertEqual((a["style"], a["per_bar"], a["oct"], a["bright"]), ("pulse", 8.0, 12, True))
        self.assertLess(a["short"], 0.6)
        json.dumps(a)
        self.assertGreater(self.measure(8, 1.0, (69, 72, 77))["short"], 0.8)
        b = self.measure(1, 0.98, (53, 57, 60))
        self.assertEqual((b["style"], b["oct"]), ("held", 0))

    def test_composed_and_not_pedalled(self):
        import statistics
        import composer as C
        import instruments as I
        play = {"style": "pulse", "per_bar": 8.0, "bpm": 94.0, "short": 0.42, "oct": 12, "bright": True}
        for sd in range(1, 8):
            Sg = C.compose("g-funk", 94, "Fm", sd, "piano", None, 150.0, set(I.SPECS) | set(I.SYNTHS), prefs={}, recent=[],
                           follow={"like": {"solo": True, "extras": [], "play": play}})
            ch = Sg.notes["chords"]
            self.assertLess(statistics.median(n[2] for n in ch), 0.2)
            hits = len({round(n[0] / Sg.bar_s * 8) for n in ch}) / Sg.n_bars
            self.assertGreater(hits, 7)
            self.assertEqual(Sg.design["tone"]["chords"], "open")
            self.assertFalse(any("damp" in a for a in ((getattr(Sg, "art", None) or {}).get("chords") or {}).values()))


if __name__ == "__main__":
    unittest.main()
